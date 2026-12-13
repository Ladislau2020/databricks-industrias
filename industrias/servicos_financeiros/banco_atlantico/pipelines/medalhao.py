# Banco Atlântico - pipeline declarativa (Lakeflow Spark Declarative Pipelines)
#
#   landing (JSON) ──Auto Loader──▶ bronze ──limpeza/CDC──▶ prata ──agregações──▶ ouro
#
# Conceitos demonstrados:
#   * Auto Loader com evolução de esquema e schema hints
#   * Expectativas de qualidade de dados (expect / expect_or_drop)
#   * AUTO CDC: clientes como SCD tipo 2 (histórico) e contas como SCD tipo 1
#   * Atualizações parciais (ignore_null_updates)
#   * Materialized views na camada ouro, incluindo features "point-in-time" para ML
#   * Publicação em vários esquemas (bronze/prata/ouro) a partir de uma só pipeline
from pyspark import pipelines as dp
from pyspark.sql import Window
from pyspark.sql import functions as F

CATALOGO = spark.conf.get("catalogo")
EMPRESA = spark.conf.get("empresa")
LANDING = f"/Volumes/{CATALOGO}/{EMPRESA}_bronze/landing"
BRONZE = f"{CATALOGO}.{EMPRESA}_bronze"
PRATA = f"{CATALOGO}.{EMPRESA}_prata"
OURO = f"{CATALOGO}.{EMPRESA}_ouro"


# ============================================================================ BRONZE
def ler_landing(entidade: str, dicas: str):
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


ENTIDADES_BRONZE = {
    "produtos": "id_produto STRING, comissao_mensal DOUBLE",
    "clientes": "id_cliente BIGINT, ativo BOOLEAN, data_saida STRING, data_atualizacao STRING, rendimento_anual DOUBLE",
    "contas": "id_conta BIGINT, id_cliente BIGINT, limite_credito DOUBLE, saldo_inicial DOUBLE, data_atualizacao STRING",
    "transacoes": "id_conta BIGINT, id_cliente BIGINT, valor DOUBLE, data_hora STRING, comerciante STRING",
    "interacoes": "id_cliente BIGINT, data_hora STRING, duracao_min DOUBLE",
    "pedidos_credito": "id_cliente BIGINT, montante DOUBLE, taxa_esforco DOUBLE, data_pedido STRING",
}


def criar_bronze(entidade: str, dicas: str):
    @dp.table(
        name=f"{BRONZE}.{entidade}",
        comment=f"Bronze: {entidade} tal como chegaram à landing (append-only).",
        table_properties={"camada": "bronze"},
    )
    def _bronze():
        return ler_landing(entidade, dicas)


for _entidade, _dicas in ENTIDADES_BRONZE.items():
    criar_bronze(_entidade, _dicas)


# ============================================================================ PRATA
@dp.materialized_view(name=f"{PRATA}.produtos", comment="Catálogo de produtos bancários.")
def produtos():
    return spark.read.table(f"{BRONZE}.produtos").select(
        "id_produto", "nome", "familia", F.col("comissao_mensal").cast("decimal(8,2)")
    ).dropDuplicates(["id_produto"])


# --- Clientes: SCD tipo 2 (guarda o histórico de moradas, segmentos e saídas)
@dp.temporary_view(name="clientes_cdc")
def clientes_cdc():
    return spark.readStream.table(f"{BRONZE}.clientes").select(
        F.col("id_cliente").cast("bigint"),
        "nome", "nif",
        F.to_date("data_nascimento").alias("data_nascimento"),
        "email", "telefone", "morada", "codigo_postal", "localidade", "distrito", "segmento",
        F.col("rendimento_anual").cast("decimal(12,2)").alias("rendimento_anual"),
        "canal_preferido",
        F.to_timestamp("data_adesao").alias("data_adesao"),
        F.col("ativo").cast("boolean").alias("ativo"),
        F.to_timestamp("data_saida").alias("data_saida"),
        "tipo_evento",
        F.to_timestamp("data_atualizacao").alias("data_atualizacao"),
    )


dp.create_streaming_table(
    name=f"{PRATA}.clientes",
    comment="Clientes com histórico (SCD tipo 2). Versão atual: __END_AT IS NULL.",
    expect_all_or_drop={"id_cliente_valido": "id_cliente IS NOT NULL"},
)
dp.create_auto_cdc_flow(
    target=f"{PRATA}.clientes",
    source="clientes_cdc",
    keys=["id_cliente"],
    sequence_by=F.col("data_atualizacao"),
    stored_as_scd_type=2,
    ignore_null_updates=True,
    except_column_list=["tipo_evento"],
)


# --- Contas: SCD tipo 1 (só interessa o estado atual)
@dp.temporary_view(name="contas_cdc")
def contas_cdc():
    return spark.readStream.table(f"{BRONZE}.contas").select(
        F.col("id_conta").cast("bigint"), F.col("id_cliente").cast("bigint"), "id_produto", "iban",
        F.to_timestamp("data_abertura").alias("data_abertura"), "estado",
        F.col("limite_credito").cast("decimal(12,2)").alias("limite_credito"),
        F.col("saldo_inicial").cast("decimal(14,2)").alias("saldo_inicial"),
        F.to_timestamp("data_atualizacao").alias("data_atualizacao"),
    )


dp.create_streaming_table(name=f"{PRATA}.contas", comment="Contas e produtos detidos (SCD tipo 1).")
dp.create_auto_cdc_flow(
    target=f"{PRATA}.contas", source="contas_cdc", keys=["id_conta"],
    sequence_by=F.col("data_atualizacao"), stored_as_scd_type=1, ignore_null_updates=True,
)


# --- Factos
@dp.table(name=f"{PRATA}.transacoes", comment="Transações limpas e tipadas.", cluster_by=["data"])
@dp.expect_or_drop("valor_positivo", "valor > 0")
@dp.expect_or_drop("conta_preenchida", "id_conta IS NOT NULL")
@dp.expect("moeda_euro", "moeda = 'EUR'")
def transacoes():
    return (
        spark.readStream.table(f"{BRONZE}.transacoes")
        .select(
            "id_transacao",
            F.col("id_conta").cast("bigint"), F.col("id_cliente").cast("bigint"),
            F.to_timestamp("data_hora").alias("data_hora"),
            F.col("valor").cast("decimal(14,2)").alias("valor"),
            "moeda", "sentido", "tipo", "canal", "categoria", "comerciante", "pais",
            F.col("fraude_confirmada").cast("boolean").alias("fraude_confirmada"),
        )
        .withColumn("data", F.to_date("data_hora"))
        .withColumn("hora", F.hour("data_hora"))
    )


@dp.table(name=f"{PRATA}.interacoes", comment="Contactos do cliente com o banco (texto livre para IA).")
@dp.expect_or_drop("cliente_preenchido", "id_cliente IS NOT NULL")
def interacoes():
    return spark.readStream.table(f"{BRONZE}.interacoes").select(
        "id_interacao", F.col("id_cliente").cast("bigint"), F.to_timestamp("data_hora").alias("data_hora"),
        "canal", "motivo", "texto", F.col("duracao_min").cast("double"), F.col("resolvido").cast("boolean"),
    )


@dp.table(name=f"{PRATA}.pedidos_credito", comment="Pedidos de crédito e decisão de underwriting.")
@dp.expect("taxa_esforco_valida", "taxa_esforco BETWEEN 0 AND 5")
def pedidos_credito():
    return spark.readStream.table(f"{BRONZE}.pedidos_credito").select(
        "id_pedido", F.col("id_cliente").cast("bigint"), F.to_timestamp("data_pedido").alias("data_pedido"),
        "id_produto", F.col("montante").cast("decimal(14,2)"), F.col("prazo_meses").cast("int"),
        F.col("rendimento_declarado").cast("decimal(12,2)"), F.col("taxa_esforco").cast("double"),
        F.col("score_interno").cast("int"), "decisao", "motivo_decisao",
    )


# ============================================================================ OURO
@dp.materialized_view(name=f"{OURO}.dim_clientes", comment="Versão atual de cada cliente.")
def dim_clientes():
    return (
        spark.read.table(f"{PRATA}.clientes")
        .where("__END_AT IS NULL")
        .drop("__START_AT", "__END_AT")
    )


@dp.materialized_view(name=f"{OURO}.kpi_diario", comment="Indicadores diários do negócio de pagamentos.")
def kpi_diario():
    return (
        spark.read.table(f"{PRATA}.transacoes")
        .groupBy("data")
        .agg(
            F.count("*").alias("num_transacoes"),
            F.sum(F.when(F.col("sentido") == "debito", F.col("valor"))).alias("volume_debitos"),
            F.sum(F.when(F.col("sentido") == "credito", F.col("valor"))).alias("volume_creditos"),
            F.countDistinct("id_cliente").alias("clientes_ativos"),
            F.sum(F.col("fraude_confirmada").cast("int")).alias("fraudes_confirmadas"),
        )
    )


@dp.materialized_view(name=f"{OURO}.gastos_mensais", comment="Gastos por mês, categoria e segmento.")
def gastos_mensais():
    tx = spark.read.table(f"{PRATA}.transacoes").where("sentido = 'debito'")
    cli = spark.read.table(f"{OURO}.dim_clientes").select("id_cliente", "segmento", "distrito")
    return (
        tx.join(cli, "id_cliente", "left")
        .groupBy(F.date_trunc("month", "data_hora").alias("mes"), "categoria", "segmento", "distrito")
        .agg(F.sum("valor").alias("valor"), F.count("*").alias("num_transacoes"))
    )


@dp.materialized_view(
    name=f"{OURO}.perfil_cliente",
    comment="Cliente 360 + features point-in-time para o modelo de churn. "
            "A data de referência é a data de saída (clientes que saíram) ou hoje (ativos).",
)
def perfil_cliente():
    cli = spark.read.table(f"{OURO}.dim_clientes").withColumn(
        "data_referencia", F.coalesce("data_saida", F.current_timestamp())
    )
    ref = cli.select("id_cliente", "data_referencia")

    def janela(df, coluna_data, dias):
        return (F.col(coluna_data) < F.col("data_referencia")) & (
            F.col(coluna_data) >= F.col("data_referencia") - F.expr(f"INTERVAL {dias} DAYS"))

    tx = spark.read.table(f"{PRATA}.transacoes").where("sentido = 'debito'").join(ref, "id_cliente")
    tx_feat = tx.groupBy("id_cliente").agg(
        F.count(F.when(janela(tx, "data_hora", 30), 1)).alias("num_tx_30d"),
        F.sum(F.when(janela(tx, "data_hora", 30), F.col("valor"))).alias("valor_30d"),
        F.count(F.when(janela(tx, "data_hora", 90), 1)).alias("num_tx_90d"),
        F.sum(F.when(janela(tx, "data_hora", 90), F.col("valor"))).alias("valor_90d"),
        F.max(F.when(F.col("data_hora") < F.col("data_referencia"), F.col("data_hora"))).alias("ultima_tx"),
        F.countDistinct(F.when(janela(tx, "data_hora", 90), F.col("categoria"))).alias("categorias_distintas_90d"),
    )
    it = spark.read.table(f"{PRATA}.interacoes").join(ref, "id_cliente")
    it_feat = it.groupBy("id_cliente").agg(
        F.count(F.when(janela(it, "data_hora", 90), 1)).alias("num_interacoes_90d"),
        F.count(F.when(janela(it, "data_hora", 90) & (F.col("motivo") == "reclamacao"), 1)).alias("num_reclamacoes_90d"),
        F.count(F.when(janela(it, "data_hora", 90) & ~F.col("resolvido"), 1)).alias("num_nao_resolvidas_90d"),
    )
    contas = spark.read.table(f"{PRATA}.contas").groupBy("id_cliente").agg(
        F.collect_set("id_produto").alias("produtos"),
        F.countDistinct("id_produto").alias("num_produtos"),
    )
    return (
        cli.join(tx_feat, "id_cliente", "left")
        .join(it_feat, "id_cliente", "left")
        .join(contas, "id_cliente", "left")
        .select(
            "id_cliente", "nome", "segmento", "distrito", "canal_preferido",
            F.col("rendimento_anual").cast("double").alias("rendimento_anual"),
            F.floor(F.datediff("data_referencia", "data_nascimento") / 365.25).alias("idade"),
            F.round(F.datediff("data_referencia", "data_adesao") / 365.25, 1).alias("antiguidade_anos"),
            "produtos", F.coalesce("num_produtos", F.lit(0)).alias("num_produtos"),
            *[F.coalesce(c, F.lit(0)).alias(c) for c in (
                "num_tx_30d", "num_tx_90d", "categorias_distintas_90d",
                "num_interacoes_90d", "num_reclamacoes_90d", "num_nao_resolvidas_90d")],
            F.coalesce(F.col("valor_30d").cast("double"), F.lit(0.0)).alias("valor_30d"),
            F.coalesce(F.col("valor_90d").cast("double"), F.lit(0.0)).alias("valor_90d"),
            F.coalesce(F.datediff("data_referencia", "ultima_tx"), F.lit(999)).alias("dias_desde_ultima_tx"),
            "ativo", "data_saida", "data_referencia",
            (~F.col("ativo")).cast("int").alias("saiu"),
        )
    )


@dp.materialized_view(name=f"{OURO}.alertas_fraude", comment="Transações suspeitas segundo regras de negócio.")
def alertas_fraude():
    tx = spark.read.table(f"{PRATA}.transacoes").where("sentido = 'debito'")
    w = Window.partitionBy("id_cliente")
    return (
        tx.withColumn("media_cliente", F.avg("valor").over(w))
        .withColumn("desvio_cliente", F.stddev("valor").over(w))
        .withColumn("regra_valor_atipico", F.col("valor") > F.col("media_cliente") + 4 * F.coalesce("desvio_cliente", F.lit(0)))
        .withColumn("regra_estrangeiro_madrugada",
                    (F.col("pais") != "PT") & F.col("hora").between(0, 5) & (F.col("canal") == "online"))
        .where("regra_valor_atipico OR regra_estrangeiro_madrugada")
        .select("id_transacao", "id_cliente", "id_conta", "data_hora", "valor", "categoria", "comerciante",
                "pais", "canal", "regra_valor_atipico", "regra_estrangeiro_madrugada", "fraude_confirmada")
    )


@dp.materialized_view(name=f"{OURO}.funil_credito", comment="Pedidos de crédito por mês, produto e decisão.")
def funil_credito():
    return (
        spark.read.table(f"{PRATA}.pedidos_credito")
        .groupBy(F.date_trunc("month", "data_pedido").alias("mes"), "id_produto", "decisao")
        .agg(F.count("*").alias("num_pedidos"), F.sum("montante").alias("montante_total"),
             F.avg("taxa_esforco").alias("taxa_esforco_media"))
    )
