# Business Central (API v2.0) → bronze → prata
#
# Módulo de pipeline PARTILHADO: é incluído nas pipelines das empresas cujo ERP é
# o Business Central (manufatura, retalho, bens de consumo). Funciona igual com
# dados reais (via API) ou sintéticos, porque ambos têm o formato da API v2.0.
#
# Bronze mantém os nomes originais da API (inglês, camelCase): é o "dado bruto".
# Prata traduz para o modelo canónico da empresa (português, snake_case).
#
#   bc_customers         → prata.clientes_erp          (SCD tipo 1)
#   bc_vendors           → prata.fornecedores          (SCD tipo 1)
#   bc_items             → prata.artigos               (SCD tipo 2: histórico de preços)
#   bc_sales_invoices    → prata.faturas_venda  + prata.linhas_fatura_venda
#   bc_purchase_invoices → prata.faturas_compra + prata.linhas_fatura_compra
from pyspark import pipelines as dp
from pyspark.sql import functions as F

CATALOGO = spark.conf.get("catalogo")
EMPRESA = spark.conf.get("empresa")
LANDING_ERP = f"/Volumes/{CATALOGO}/{EMPRESA}_bronze/landing/erp"
BRONZE = f"{CATALOGO}.{EMPRESA}_bronze"
PRATA = f"{CATALOGO}.{EMPRESA}_prata"

ENTIDADES = {
    "customers": ("bc_customers", "id STRING, number STRING, creditLimit DOUBLE, lastModifiedDateTime STRING"),
    "vendors": ("bc_vendors", "id STRING, number STRING, lastModifiedDateTime STRING"),
    "items": ("bc_items", "id STRING, number STRING, unitPrice DOUBLE, unitCost DOUBLE, lastModifiedDateTime STRING"),
    "salesInvoices": ("bc_sales_invoices", "id STRING, number STRING, totalAmountIncludingTax DOUBLE, "
                      "totalAmountExcludingTax DOUBLE, lastModifiedDateTime STRING"),
    "purchaseInvoices": ("bc_purchase_invoices", "id STRING, number STRING, totalAmountIncludingTax DOUBLE, "
                         "totalAmountExcludingTax DOUBLE, lastModifiedDateTime STRING"),
}


def criar_bronze_bc(entidade: str, tabela: str, dicas: str):
    @dp.table(name=f"{BRONZE}.{tabela}", comment=f"Bronze: Business Central API v2.0 '{entidade}' (append-only).")
    def _bronze():
        return (
            spark.readStream.format("cloudFiles")
            .option("cloudFiles.format", "json")
            .option("cloudFiles.inferColumnTypes", "true")
            .option("cloudFiles.schemaEvolutionMode", "addNewColumns")
            .option("cloudFiles.schemaHints", dicas)
            .load(f"{LANDING_ERP}/{entidade}")
            .withColumn("_ficheiro", F.col("_metadata.file_path"))
            .withColumn("_ingerido_em", F.current_timestamp())
        )


for _entidade, (_tabela, _dicas) in ENTIDADES.items():
    criar_bronze_bc(_entidade, _tabela, _dicas)


def coluna(df, nome: str, tipo: str = "string"):
    """Coluna se existir na fonte, senão nulo (versões do BC expõem campos diferentes)."""
    return (F.col(nome) if nome in df.columns else F.lit(None)).cast(tipo)


# ---------------------------------------------------------------- dados mestre
@dp.temporary_view(name="clientes_erp_cdc")
def clientes_erp_cdc():
    df = spark.readStream.table(f"{BRONZE}.bc_customers")
    return df.select(
        F.col("id").alias("id_bc"), F.col("number").alias("numero_cliente"), F.col("displayName").alias("nome"),
        coluna(df, "type").alias("tipo"), coluna(df, "addressLine1").alias("morada"),
        coluna(df, "city").alias("localidade"), coluna(df, "postalCode").alias("codigo_postal"),
        coluna(df, "country").alias("pais"), coluna(df, "email").alias("email"),
        coluna(df, "phoneNumber").alias("telefone"), coluna(df, "taxRegistrationNumber").alias("nif"),
        coluna(df, "creditLimit", "decimal(14,2)").alias("limite_credito"),
        (F.trim(coluna(df, "blocked")) != "").alias("bloqueado"),
        F.col("lastModifiedDateTime").cast("timestamp").alias("data_modificacao"),
    )


dp.create_streaming_table(name=f"{PRATA}.clientes_erp", comment="Clientes do ERP (SCD tipo 1).")
dp.create_auto_cdc_flow(target=f"{PRATA}.clientes_erp", source="clientes_erp_cdc", keys=["id_bc"],
                        sequence_by=F.col("data_modificacao"), stored_as_scd_type=1)


@dp.temporary_view(name="fornecedores_cdc")
def fornecedores_cdc():
    df = spark.readStream.table(f"{BRONZE}.bc_vendors")
    return df.select(
        F.col("id").alias("id_bc"), F.col("number").alias("numero_fornecedor"), F.col("displayName").alias("nome"),
        coluna(df, "city").alias("localidade"), coluna(df, "country").alias("pais"),
        coluna(df, "taxRegistrationNumber").alias("nif"),
        F.col("lastModifiedDateTime").cast("timestamp").alias("data_modificacao"),
    )


dp.create_streaming_table(name=f"{PRATA}.fornecedores", comment="Fornecedores do ERP (SCD tipo 1).")
dp.create_auto_cdc_flow(target=f"{PRATA}.fornecedores", source="fornecedores_cdc", keys=["id_bc"],
                        sequence_by=F.col("data_modificacao"), stored_as_scd_type=1)


@dp.temporary_view(name="artigos_cdc")
def artigos_cdc():
    df = spark.readStream.table(f"{BRONZE}.bc_items")
    return df.select(
        F.col("id").alias("id_bc"), F.col("number").alias("numero_artigo"), F.col("displayName").alias("descricao"),
        coluna(df, "itemCategoryCode").alias("categoria"),
        coluna(df, "baseUnitOfMeasureCode").alias("unidade"),
        coluna(df, "unitPrice", "decimal(12,2)").alias("preco_venda"),
        coluna(df, "unitCost", "decimal(12,2)").alias("custo_unitario"),
        coluna(df, "blocked", "boolean").alias("bloqueado"),
        F.col("lastModifiedDateTime").cast("timestamp").alias("data_modificacao"),
    )


dp.create_streaming_table(name=f"{PRATA}.artigos", comment="Artigos com histórico de preços (SCD tipo 2).")
dp.create_auto_cdc_flow(
    target=f"{PRATA}.artigos", source="artigos_cdc", keys=["numero_artigo"],
    sequence_by=F.col("data_modificacao"), stored_as_scd_type=2,
    track_history_column_list=["preco_venda", "custo_unitario", "descricao", "categoria", "bloqueado"],
)


# ---------------------------------------------------------------- documentos
def criar_faturas(tabela_bronze: str, destino: str, campo_linhas: str, parceiro: str, campo_preco: str):
    vista = f"{destino}_cdc"

    @dp.temporary_view(name=vista)
    def _cdc():
        df = spark.readStream.table(f"{BRONZE}.{tabela_bronze}")
        return df.select(
            F.col("id").alias("id_bc"), F.col("number").alias("numero_documento"),
            F.to_date(coluna(df, "invoiceDate")).alias("data_documento"),
            F.to_date(coluna(df, "postingDate")).alias("data_registo"),
            F.to_date(coluna(df, "dueDate")).alias("data_vencimento"),
            coluna(df, f"{parceiro}Number").alias(f"numero_{'cliente' if parceiro == 'customer' else 'fornecedor'}"),
            coluna(df, f"{parceiro}Name").alias(f"nome_{'cliente' if parceiro == 'customer' else 'fornecedor'}"),
            coluna(df, "status").alias("estado"),
            coluna(df, "currencyCode").alias("moeda"),
            coluna(df, "totalAmountExcludingTax", "decimal(14,2)").alias("total_sem_iva"),
            coluna(df, "totalTaxAmount", "decimal(14,2)").alias("total_iva"),
            coluna(df, "totalAmountIncludingTax", "decimal(14,2)").alias("total_com_iva"),
            (F.col(campo_linhas) if campo_linhas in df.columns else F.lit(None)).alias("linhas"),
            F.col("lastModifiedDateTime").cast("timestamp").alias("data_modificacao"),
        )

    dp.create_streaming_table(name=f"{PRATA}.{destino}", comment=f"Cabeçalhos de {destino} (SCD tipo 1).")
    dp.create_auto_cdc_flow(target=f"{PRATA}.{destino}", source=vista, keys=["id_bc"],
                            sequence_by=F.col("data_modificacao"), stored_as_scd_type=1)

    @dp.materialized_view(name=f"{PRATA}.linhas_{destino.replace('faturas', 'fatura')}",
                          comment=f"Linhas de {destino} (explode das linhas aninhadas).")
    def _linhas():
        cab = spark.read.table(f"{PRATA}.{destino}")
        return (
            cab.select("id_bc", "numero_documento", "data_documento", F.explode_outer("linhas").alias("l"))
            .where("l IS NOT NULL")
            .select(
                F.col("id_bc").alias("id_documento"), "numero_documento", "data_documento",
                F.col("l.sequence").cast("int").alias("sequencia"),
                F.col("l.lineObjectNumber").alias("numero_artigo"),
                F.col("l.description").alias("descricao"),
                F.col("l.quantity").cast("decimal(14,3)").alias("quantidade"),
                F.col(f"l.{campo_preco}").cast("decimal(12,4)").alias("preco_unitario"),
                F.col("l.discountPercent").cast("decimal(5,2)").alias("desconto_pct"),
                F.col("l.amountExcludingTax").cast("decimal(14,2)").alias("valor_sem_iva"),
                F.col("l.amountIncludingTax").cast("decimal(14,2)").alias("valor_com_iva"),
            )
        )


criar_faturas("bc_sales_invoices", "faturas_venda", "salesInvoiceLines", "customer", "unitPrice")
criar_faturas("bc_purchase_invoices", "faturas_compra", "purchaseInvoiceLines", "vendor", "directUnitCost")
