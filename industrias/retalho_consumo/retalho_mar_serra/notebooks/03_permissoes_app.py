# Databricks notebook source
# MAGIC %md
# MAGIC # Retalho Mar & Serra · 03 · Permissões da App
# MAGIC
# MAGIC Cada Databricks App corre com um **service principal** próprio. Este notebook dá-lhe acesso
# MAGIC só de leitura aos esquemas `ouro` e `ml` da empresa (princípio do menor privilégio).

# COMMAND ----------

dbutils.widgets.text("catalogo", "retalho_consumo_dev")
dbutils.widgets.text("empresa", "retalho_mar_serra")
dbutils.widgets.text("nome_app", "reposicao-mar-serra")

catalogo = dbutils.widgets.get("catalogo")
empresa = dbutils.widgets.get("empresa")

# COMMAND ----------

from databricks.sdk import WorkspaceClient

app = WorkspaceClient().apps.get(dbutils.widgets.get("nome_app"))
principal = app.service_principal_client_id
print(f"App {app.name} → service principal {principal}")

for comando in [
    f"GRANT USE CATALOG ON CATALOG {catalogo} TO `{principal}`",
    f"GRANT USE SCHEMA, SELECT ON SCHEMA {catalogo}.{empresa}_ouro TO `{principal}`",
    f"GRANT USE SCHEMA, SELECT ON SCHEMA {catalogo}.{empresa}_ml TO `{principal}`",
]:
    print(comando)
    spark.sql(comando)
