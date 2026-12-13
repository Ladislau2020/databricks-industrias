# Retalho Mar & Serra - pipeline das lojas e do site (o ERP vem de fontes/business_central/pipelines/erp_bc.py)
#
# Conceitos demonstrados:
#   * Streaming de talões (POS) com linhas aninhadas → explode para uma tabela de factos
#   * Modelo dimensional (estrela): factos de vendas + dimensões loja, artigo (SCD2 do ERP), data
#   * Market basket analysis (suporte, confiança e lift) em SQL/DataFrames
#   * Vendas perdidas por rutura de stock, funil de conversão do site
#   * Omnicanal: vendas em loja (POS) + vendas online (faturas do ERP)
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
    "lojas": "id_loja BIGINT, area_m2 BIGINT, trafego DOUBLE, latitude DOUBLE, longitude DOUBLE",
    "vendas_pos": "id_talao STRING, id_loja BIGINT, data_hora STRING, id_cliente_fidelizacao BIGINT, valor_total DOUBLE",
    "stock_lojas": "data STRING, id_loja BIGINT, stock_disponivel BIGINT, ponto_encomenda BIGINT, stock_maximo BIGINT",
    "promocoes": "inicio STRING, fim STRING, desconto_pct DOUBLE",
    "eventos_web": "id_evento STRING, id_sessao STRING, data_hora STRING, id_cliente BIGINT",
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
@dp.materialized_view(name=f"{PRATA}.lojas", comment="Lojas (dimensão).")
def lojas():
    return spark.read.table(f"{BRONZE}.lojas").select(
        "id_loja", "nome", "localidade", "distrito", "formato", "area_m2", "latitude", "longitude",
        F.to_date("data_abertura").alias("data_abertura"),
    ).dropDuplicates(["id_loja"])


@dp.table(name=f"{PRATA}.taloes", comment="Cabeçalho dos talões de caixa.", cluster_by=["data"])
@dp.expect_or_drop("loja_preenchida", "id_loja IS NOT NULL")
@dp.expect("valor_positivo", "valor_total > 0")
def taloes():
    return (
        spark.readStream.table(f"{BRONZE}.vendas_pos")
        .select("id_talao", F.col("id_loja").cast("int"), F.to_timestamp("data_hora").alias("data_hora"),
                F.col("id_cliente_fidelizacao").cast("bigint"), "meio_pagamento",
                F.col("valor_total").cast("decimal(12,2)"), F.size("linhas").alias("num_linhas"))
        .withColumn("data", F.to_date("data_hora"))
    )


@dp.table(name=f"{PRATA}.linhas_venda", comment="Linhas de venda em loja (facto ao grão talão × artigo).", cluster_by=["data", "id_loja"])
@dp.expect_or_drop("quantidade_positiva", "quantidade > 0")
def linhas_venda():
    return (
        spark.readStream.table(f"{BRONZE}.vendas_pos")
        .select("id_talao", F.col("id_loja").cast("int"), F.to_timestamp("data_hora").alias("data_hora"),
                F.explode("linhas").alias("l"))
        .select("id_talao", "id_loja", "data_hora", F.to_date("data_hora").alias("data"),
                F.col("l.numero_artigo").alias("numero_artigo"), F.col("l.quantidade").cast("int").alias("quantidade"),
                F.col("l.preco_unitario").cast("decimal(10,2)").alias("preco_unitario"),
                F.col("l.desconto_pct").cast("double").alias("desconto_pct"),
                F.col("l.valor_linha").cast("decimal(12,2)").alias("valor_linha"))
    )


@dp.materialized_view(name=f"{PRATA}.stock_lojas", comment="Fotografia diária do stock por loja e artigo.")
def stock_lojas():
    return spark.read.table(f"{BRONZE}.stock_lojas").select(
        F.to_date("data").alias("data"), F.col("id_loja").cast("int"), "numero_artigo",
        F.col("stock_disponivel").cast("int"), F.col("ponto_encomenda").cast("int"), F.col("stock_maximo").cast("int"),
    ).dropDuplicates(["data", "id_loja", "numero_artigo"])


@dp.materialized_view(name=f"{PRATA}.promocoes", comment="Promoções semanais por artigo.")
def promocoes():
    return spark.read.table(f"{BRONZE}.promocoes").select(
        "numero_artigo", F.to_date("inicio").alias("inicio"), F.to_date("fim").alias("fim"),
        F.col("desconto_pct").cast("double"),
    ).dropDuplicates(["numero_artigo", "inicio"])


@dp.table(name=f"{PRATA}.eventos_web", comment="Clickstream do site.")
@dp.expect_or_drop("sessao_preenchida", "id_sessao IS NOT NULL")
def eventos_web():
    return spark.readStream.table(f"{BRONZE}.eventos_web").select(
        "id_evento", "id_sessao", F.col("id_cliente").cast("bigint"), F.to_timestamp("data_hora").alias("data_hora"),
        "tipo_evento", "numero_artigo", "dispositivo", "origem_trafego",
    )


# ============================================================================ OURO
@dp.materialized_view(name=f"{OURO}.dim_artigo", comment="Artigos (versão atual do ERP) com categoria.")
def dim_artigo():
    return spark.read.table(f"{PRATA}.artigos").where("__END_AT IS NULL").select(
        "numero_artigo", "descricao", "categoria", "preco_venda", "custo_unitario")


@dp.materialized_view(name=f"{OURO}.vendas_diarias_loja_artigo", comment="Vendas por dia, loja e artigo (base para previsão).")
def vendas_diarias_loja_artigo():
    return (
        spark.read.table(f"{PRATA}.linhas_venda")
        .groupBy("data", "id_loja", "numero_artigo")
        .agg(F.sum("quantidade").alias("quantidade"), F.sum("valor_linha").alias("receita"),
             F.countDistinct("id_talao").alias("num_taloes"), F.max("desconto_pct").alias("desconto_pct"))
    )


@dp.materialized_view(name=f"{OURO}.desempenho_lojas", comment="KPIs diários por loja: vendas, talões, ticket médio, margem.")
def desempenho_lojas():
    linhas = spark.read.table(f"{PRATA}.linhas_venda").join(spark.read.table(f"{OURO}.dim_artigo"), "numero_artigo", "left")
    return (
        linhas.groupBy("data", "id_loja")
        .agg(F.sum("valor_linha").alias("vendas"), F.countDistinct("id_talao").alias("num_taloes"),
             F.sum(F.col("valor_linha") - F.col("quantidade") * F.col("custo_unitario")).alias("margem_bruta"))
        .withColumn("ticket_medio", F.col("vendas") / F.col("num_taloes"))
        .join(spark.read.table(f"{PRATA}.lojas").select("id_loja", "nome", "formato", "distrito"), "id_loja", "left")
    )


@dp.materialized_view(name=f"{OURO}.ruturas", comment="Dias de rutura (stock 0) com estimativa de vendas perdidas.")
def ruturas():
    stock = spark.read.table(f"{PRATA}.stock_lojas")
    vendas = spark.read.table(f"{OURO}.vendas_diarias_loja_artigo")
    w = Window.partitionBy("id_loja", "numero_artigo").orderBy(F.col("data").cast("timestamp").cast("long")) \
        .rangeBetween(-28 * 86400, -86400)
    media = vendas.withColumn("media_diaria_28d", F.avg("quantidade").over(w)).select(
        "data", "id_loja", "numero_artigo", "media_diaria_28d")
    return (
        stock.where("stock_disponivel = 0")
        .join(media, ["data", "id_loja", "numero_artigo"], "left")
        .join(spark.read.table(f"{OURO}.dim_artigo").select("numero_artigo", "descricao", "preco_venda"), "numero_artigo", "left")
        .withColumn("unidades_perdidas_estimadas", F.coalesce("media_diaria_28d", F.lit(0)))
        .withColumn("receita_perdida_estimada", F.col("unidades_perdidas_estimadas") * F.col("preco_venda"))
    )


@dp.materialized_view(name=f"{OURO}.cabaz_pares", comment="Market basket: pares de artigos comprados juntos (suporte, confiança, lift).")
def cabaz_pares():
    linhas = spark.read.table(f"{PRATA}.linhas_venda").select("id_talao", "numero_artigo").distinct()
    total = linhas.select(F.countDistinct("id_talao").alias("total"))
    freq = linhas.groupBy("numero_artigo").agg(F.count("*").alias("taloes_artigo"))
    pares = (
        linhas.alias("a").join(linhas.alias("b"), "id_talao")
        .where(F.col("a.numero_artigo") < F.col("b.numero_artigo"))
        .groupBy(F.col("a.numero_artigo").alias("artigo_a"), F.col("b.numero_artigo").alias("artigo_b"))
        .agg(F.count("*").alias("taloes_juntos"))
    )
    return (
        pares.crossJoin(total)
        .join(freq.withColumnRenamed("numero_artigo", "artigo_a").withColumnRenamed("taloes_artigo", "taloes_a"), "artigo_a")
        .join(freq.withColumnRenamed("numero_artigo", "artigo_b").withColumnRenamed("taloes_artigo", "taloes_b"), "artigo_b")
        .withColumn("suporte", F.col("taloes_juntos") / F.col("total"))
        .withColumn("confianca_a_para_b", F.col("taloes_juntos") / F.col("taloes_a"))
        .withColumn("lift", F.col("suporte") / ((F.col("taloes_a") / F.col("total")) * (F.col("taloes_b") / F.col("total"))))
        .where("taloes_juntos >= 20")
    )


@dp.materialized_view(name=f"{OURO}.funil_web_diario", comment="Funil de conversão do site por dia e origem de tráfego.")
def funil_web_diario():
    return (
        spark.read.table(f"{PRATA}.eventos_web")
        .groupBy(F.to_date("data_hora").alias("data"), "origem_trafego", "dispositivo")
        .agg(F.countDistinct("id_sessao").alias("sessoes"),
             F.countDistinct(F.when(F.col("tipo_evento") == "adicionar_carrinho", F.col("id_sessao"))).alias("sessoes_com_carrinho"),
             F.countDistinct(F.when(F.col("tipo_evento") == "compra", F.col("id_sessao"))).alias("sessoes_com_compra"))
        .withColumn("taxa_conversao", F.col("sessoes_com_compra") / F.col("sessoes"))
    )


@dp.materialized_view(name=f"{OURO}.vendas_omnicanal", comment="Vendas diárias por canal: lojas (POS) vs. online (faturas ERP).")
def vendas_omnicanal():
    loja = spark.read.table(f"{PRATA}.linhas_venda").groupBy("data").agg(F.sum("valor_linha").alias("valor")) \
        .withColumn("canal", F.lit("loja"))
    online = spark.read.table(f"{PRATA}.linhas_fatura_venda").groupBy(F.col("data_documento").alias("data")) \
        .agg(F.sum("valor_com_iva").alias("valor")).withColumn("canal", F.lit("online"))
    return loja.unionByName(online)
