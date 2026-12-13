# __NOME__ - pipeline do medalhão (modelo). Acrescente entidades em ENTIDADES_BRONZE e tabelas prata/ouro.
from pyspark import pipelines as dp
from pyspark.sql import functions as F

CATALOGO = spark.conf.get("catalogo")
EMPRESA = spark.conf.get("empresa")
LANDING = f"/Volumes/{CATALOGO}/{EMPRESA}_bronze/landing"
BRONZE, PRATA, OURO = (f"{CATALOGO}.{EMPRESA}_{c}" for c in ("bronze", "prata", "ouro"))

# entidade da landing -> schema hints (tipos que não devem ser inferidos)
ENTIDADES_BRONZE = {
    "clientes": "id_cliente BIGINT, data_atualizacao STRING",
    "eventos": "id_evento STRING, id_cliente BIGINT, data_hora STRING, valor DOUBLE",
}


def criar_bronze(entidade: str, dicas: str):
    @dp.table(name=f"{BRONZE}.{entidade}", comment=f"Bronze: {entidade} (append-only).")
    def _bronze():
        return (
            spark.readStream.format("cloudFiles")
            .option("cloudFiles.format", "json")
            .option("cloudFiles.inferColumnTypes", "true")
            .option("cloudFiles.schemaHints", dicas)
            .load(f"{LANDING}/{entidade}")
            .withColumn("_ficheiro", F.col("_metadata.file_path"))
            .withColumn("_ingerido_em", F.current_timestamp())
        )


for _e, _d in ENTIDADES_BRONZE.items():
    criar_bronze(_e, _d)


# Dados mestre: SCD tipo 2
@dp.temporary_view(name="clientes_cdc")
def clientes_cdc():
    return spark.readStream.table(f"{BRONZE}.clientes").withColumn(
        "data_atualizacao", F.to_timestamp("data_atualizacao")).drop("_ficheiro", "_ingerido_em", "_rescued_data")


dp.create_streaming_table(name=f"{PRATA}.clientes")
dp.create_auto_cdc_flow(target=f"{PRATA}.clientes", source="clientes_cdc", keys=["id_cliente"],
                        sequence_by=F.col("data_atualizacao"), stored_as_scd_type=2)


# Factos: limpeza + expectativas
@dp.table(name=f"{PRATA}.eventos")
@dp.expect_or_drop("valor_positivo", "valor > 0")
def eventos():
    return spark.readStream.table(f"{BRONZE}.eventos").select(
        "id_evento", "id_cliente", F.to_timestamp("data_hora").alias("data_hora"), "tipo", F.col("valor").cast("decimal(12,2)"))


# Ouro: produto de dados para consumo
@dp.materialized_view(name=f"{OURO}.kpi_diario")
def kpi_diario():
    return spark.read.table(f"{PRATA}.eventos").groupBy(F.to_date("data_hora").alias("data"), "tipo").agg(
        F.count("*").alias("num_eventos"), F.sum("valor").alias("valor"), F.countDistinct("id_cliente").alias("clientes"))
