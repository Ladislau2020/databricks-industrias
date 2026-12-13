# Metalomecânica Vulcano - pipeline da fábrica (o ERP vem de fontes/business_central/pipelines/erp_bc.py)
#
# Conceitos demonstrados:
#   * Ingestão de telemetria IoT de alto volume com Auto Loader
#   * Expectativas com limites físicos dos sensores
#   * Agregações por janela horária e janelas móveis (features de séries temporais)
#   * Rótulos "olhando para o futuro" (avaria nas próximas 24h) para manutenção preditiva
#   * KPI industriais: OEE (disponibilidade × desempenho × qualidade), MTBF e MTTR
#   * Junção de dados OT (fábrica) com dados IT (ERP) na camada ouro
from pyspark import pipelines as dp
from pyspark.sql import Window
from pyspark.sql import functions as F

CATALOGO = spark.conf.get("catalogo")
EMPRESA = spark.conf.get("empresa")
LANDING = f"/Volumes/{CATALOGO}/{EMPRESA}_bronze/landing"
BRONZE = f"{CATALOGO}.{EMPRESA}_bronze"
PRATA = f"{CATALOGO}.{EMPRESA}_prata"
OURO = f"{CATALOGO}.{EMPRESA}_ouro"

ENTIDADES_BRONZE = {
    "maquinas": "id_maquina STRING, potencia_kw DOUBLE, risco_avaria_semanal DOUBLE",
    "leituras_sensores": "id_maquina STRING, data_hora STRING, temperatura_c DOUBLE, vibracao_mm_s DOUBLE, "
                         "pressao_bar DOUBLE, rpm BIGINT, consumo_kw DOUBLE",
    "producao": "id_maquina STRING, hora STRING, pecas_planeadas BIGINT, pecas_boas BIGINT, "
                "pecas_rejeitadas BIGINT, minutos_paragem BIGINT",
    "eventos_avaria": "id_avaria STRING, inicio STRING, fim STRING, duracao_horas DOUBLE, custo_reparacao DOUBLE",
    "ordens_manutencao": "id_ordem STRING, data_abertura STRING, data_fecho STRING, id_avaria STRING",
}


def criar_bronze(entidade: str, dicas: str):
    @dp.table(name=f"{BRONZE}.{entidade}", comment=f"Bronze: {entidade} (append-only).")
    def _bronze():
        return (
            spark.readStream.format("cloudFiles")
            .option("cloudFiles.format", "json")
            .option("cloudFiles.inferColumnTypes", "true")
            .option("cloudFiles.schemaEvolutionMode", "addNewColumns")
            .option("cloudFiles.schemaHints", dicas)
            .load(f"{LANDING}/{entidade}")
            .withColumn("_ficheiro", F.col("_metadata.file_path"))
            .withColumn("_ingerido_em", F.current_timestamp())
        )


for _entidade, _dicas in ENTIDADES_BRONZE.items():
    criar_bronze(_entidade, _dicas)


# ============================================================================ PRATA
@dp.materialized_view(name=f"{PRATA}.maquinas", comment="Cadastro de máquinas por linha de produção.")
def maquinas():
    return spark.read.table(f"{BRONZE}.maquinas").drop("_ficheiro", "_ingerido_em", "_rescued_data", "risco_avaria_semanal") \
        .dropDuplicates(["id_maquina"])


@dp.table(name=f"{PRATA}.leituras_sensores", comment="Telemetria limpa (5 em 5 minutos).", cluster_by=["id_maquina", "data_hora"])
@dp.expect_or_drop("maquina_preenchida", "id_maquina IS NOT NULL")
@dp.expect_or_drop("temperatura_fisica", "temperatura_c BETWEEN -20 AND 250")
@dp.expect("vibracao_plausivel", "vibracao_mm_s BETWEEN 0 AND 50")
def leituras_sensores():
    return spark.readStream.table(f"{BRONZE}.leituras_sensores").select(
        "id_maquina", F.to_timestamp("data_hora").alias("data_hora"), "estado",
        F.col("temperatura_c").cast("double"), F.col("vibracao_mm_s").cast("double"),
        F.col("pressao_bar").cast("double"), F.col("rpm").cast("int"), F.col("consumo_kw").cast("double"),
    )


@dp.table(name=f"{PRATA}.producao", comment="Produção horária por máquina e ordem de produção.")
@dp.expect_or_drop("contagens_validas", "pecas_boas >= 0 AND pecas_rejeitadas >= 0")
@dp.expect("paragem_valida", "minutos_paragem BETWEEN 0 AND 60")
def producao():
    return spark.readStream.table(f"{BRONZE}.producao").select(
        "id_maquina", F.to_timestamp("hora").alias("hora"), "id_ordem_producao", "numero_artigo",
        *[F.col(c).cast("int").alias(c) for c in ("pecas_planeadas", "pecas_boas", "pecas_rejeitadas", "minutos_paragem")],
    )


@dp.materialized_view(name=f"{PRATA}.avarias", comment="Avarias (deduplicadas).")
def avarias():
    return spark.read.table(f"{BRONZE}.eventos_avaria").select(
        "id_avaria", "id_maquina", F.to_timestamp("inicio").alias("inicio"), F.to_timestamp("fim").alias("fim"),
        F.col("duracao_horas").cast("double"), "componente", "causa",
        F.col("custo_reparacao").cast("decimal(12,2)"),
    ).dropDuplicates(["id_avaria"])


@dp.materialized_view(name=f"{PRATA}.ordens_manutencao", comment="Ordens de manutenção preventiva e corretiva.")
def ordens_manutencao():
    return spark.read.table(f"{BRONZE}.ordens_manutencao").select(
        "id_ordem", "id_maquina", "tipo", F.to_timestamp("data_abertura").alias("data_abertura"),
        F.to_timestamp("data_fecho").alias("data_fecho"), "descricao", "id_avaria",
    ).dropDuplicates(["id_ordem"])


# ============================================================================ OURO
@dp.materialized_view(name=f"{OURO}.telemetria_horaria", comment="Agregados horários de telemetria por máquina.")
def telemetria_horaria():
    return (
        spark.read.table(f"{PRATA}.leituras_sensores")
        .groupBy("id_maquina", F.date_trunc("hour", "data_hora").alias("hora"))
        .agg(
            F.avg("temperatura_c").alias("temperatura_media"), F.max("temperatura_c").alias("temperatura_max"),
            F.avg("vibracao_mm_s").alias("vibracao_media"), F.max("vibracao_mm_s").alias("vibracao_max"),
            F.stddev("vibracao_mm_s").alias("vibracao_desvio"),
            F.avg("pressao_bar").alias("pressao_media"), F.avg("consumo_kw").alias("consumo_medio_kw"),
            F.sum(F.when(F.col("estado") == "avariada", 5).otherwise(0)).alias("minutos_avariada"),
            F.sum(F.when(F.col("estado") == "producao", 5).otherwise(0)).alias("minutos_producao"),
            F.count("*").alias("num_leituras"),
        )
    )


@dp.materialized_view(
    name=f"{OURO}.dataset_manutencao",
    comment="Features horárias + rótulo avaria_24h (há avaria a começar nas próximas 24 horas).",
)
def dataset_manutencao():
    th = spark.read.table(f"{OURO}.telemetria_horaria").where("minutos_avariada = 0")
    w6 = Window.partitionBy("id_maquina").orderBy(F.col("hora").cast("long")).rangeBetween(-6 * 3600, 0)
    w24 = Window.partitionBy("id_maquina").orderBy(F.col("hora").cast("long")).rangeBetween(-24 * 3600, 0)
    feats = (
        th.withColumn("vibracao_media_6h", F.avg("vibracao_media").over(w6))
        .withColumn("vibracao_media_24h", F.avg("vibracao_media").over(w24))
        .withColumn("temperatura_media_6h", F.avg("temperatura_media").over(w6))
        .withColumn("temperatura_media_24h", F.avg("temperatura_media").over(w24))
        .withColumn("tendencia_vibracao", F.col("vibracao_media_6h") / F.col("vibracao_media_24h"))
        .withColumn("tendencia_temperatura", F.col("temperatura_media_6h") / F.col("temperatura_media_24h"))
    )
    av = spark.read.table(f"{PRATA}.avarias").select("id_maquina", F.col("inicio").alias("inicio_avaria"))
    rotulo = (
        feats.alias("f").join(
            av.alias("a"),
            (F.col("f.id_maquina") == F.col("a.id_maquina"))
            & (F.col("a.inicio_avaria") > F.col("f.hora"))
            & (F.col("a.inicio_avaria") <= F.col("f.hora") + F.expr("INTERVAL 24 HOURS")),
            "left",
        )
        .groupBy("f.id_maquina", "f.hora")
        .agg(F.max(F.col("a.inicio_avaria").isNotNull().cast("int")).alias("avaria_24h"))
    )
    maq = spark.read.table(f"{PRATA}.maquinas").select("id_maquina", "tipo", "linha", "ano_instalacao")
    return feats.join(rotulo, ["id_maquina", "hora"]).join(maq, "id_maquina", "left")


@dp.materialized_view(name=f"{OURO}.oee_diario", comment="OEE diário por máquina = disponibilidade × desempenho × qualidade.")
def oee_diario():
    p = spark.read.table(f"{PRATA}.producao")
    return (
        p.groupBy("id_maquina", F.to_date("hora").alias("data"))
        .agg(
            F.count("*").alias("horas_planeadas"),
            F.sum("minutos_paragem").alias("minutos_paragem"),
            F.sum("pecas_planeadas").alias("pecas_planeadas"),
            F.sum("pecas_boas").alias("pecas_boas"),
            F.sum("pecas_rejeitadas").alias("pecas_rejeitadas"),
        )
        .withColumn("disponibilidade", 1 - F.col("minutos_paragem") / (F.col("horas_planeadas") * 60))
        .withColumn("tempo_operacao_h", F.col("horas_planeadas") - F.col("minutos_paragem") / 60)
        .withColumn("desempenho", F.least(F.lit(1.0), (F.col("pecas_boas") + F.col("pecas_rejeitadas"))
                                          / (F.col("pecas_planeadas") / F.col("horas_planeadas") * F.col("tempo_operacao_h"))))
        .withColumn("qualidade", F.col("pecas_boas") / (F.col("pecas_boas") + F.col("pecas_rejeitadas")))
        .withColumn("oee", F.round(F.col("disponibilidade") * F.col("desempenho") * F.col("qualidade"), 4))
    )


@dp.materialized_view(name=f"{OURO}.indicadores_manutencao", comment="MTBF, MTTR e custo de avarias por máquina.")
def indicadores_manutencao():
    av = spark.read.table(f"{PRATA}.avarias")
    horas_obs = spark.read.table(f"{OURO}.telemetria_horaria").groupBy("id_maquina").agg(
        (F.sum("minutos_producao") / 60).alias("horas_producao"))
    return (
        av.groupBy("id_maquina")
        .agg(F.count("*").alias("num_avarias"), F.avg("duracao_horas").alias("mttr_horas"),
             F.sum("custo_reparacao").alias("custo_total_reparacao"))
        .join(horas_obs, "id_maquina", "right")
        .withColumn("num_avarias", F.coalesce("num_avarias", F.lit(0)))
        .withColumn("mtbf_horas", F.col("horas_producao") / F.greatest(F.col("num_avarias"), F.lit(1)))
        .join(spark.read.table(f"{PRATA}.maquinas"), "id_maquina", "left")
    )


@dp.materialized_view(name=f"{OURO}.vendas_diarias_artigo", comment="Vendas do ERP por dia e artigo (IT) para cruzar com a produção (OT).")
def vendas_diarias_artigo():
    linhas = spark.read.table(f"{PRATA}.linhas_fatura_venda")
    artigos = spark.read.table(f"{PRATA}.artigos").where("__END_AT IS NULL").select("numero_artigo", "categoria")
    return (
        linhas.join(artigos, "numero_artigo", "left")
        .groupBy("data_documento", "numero_artigo", "categoria")
        .agg(F.sum("quantidade").alias("quantidade_vendida"), F.sum("valor_sem_iva").alias("receita_sem_iva"),
             F.countDistinct("id_documento").alias("num_faturas"))
    )


@dp.materialized_view(name=f"{OURO}.producao_vs_vendas", comment="Peças boas produzidas vs. vendidas por artigo e dia.")
def producao_vs_vendas():
    prod = (spark.read.table(f"{PRATA}.producao").groupBy(F.to_date("hora").alias("data"), "numero_artigo")
            .agg(F.sum("pecas_boas").alias("pecas_produzidas")))
    vendas = spark.read.table(f"{OURO}.vendas_diarias_artigo").select(
        F.col("data_documento").alias("data"), "numero_artigo", "quantidade_vendida")
    return prod.join(vendas, ["data", "numero_artigo"], "full_outer").fillna(0, ["pecas_produzidas", "quantidade_vendida"])
