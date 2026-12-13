# Databricks notebook source
# MAGIC %md
# MAGIC # Plataforma - catálogos, esquemas e volumes
# MAGIC
# MAGIC Lê `catalogo/empresas.json` e cria, no Unity Catalog:
# MAGIC
# MAGIC | Objeto | Convenção | Exemplo |
# MAGIC |---|---|---|
# MAGIC | Catálogo | `<indústria><sufixo>` | `servicos_financeiros_dev` |
# MAGIC | Esquemas | `<empresa>_{bronze,prata,ouro,ml}` | `banco_atlantico_prata` |
# MAGIC | Volume | `<empresa>_bronze.landing` | `/Volumes/servicos_financeiros_dev/banco_atlantico_bronze/landing` |
# MAGIC
# MAGIC Também aplica etiquetas (tags) de governança e, opcionalmente, permissões de leitura a um grupo.

# COMMAND ----------

dbutils.widgets.text("sufixo_catalogo", "_dev")
dbutils.widgets.text("local_gerido", "")
dbutils.widgets.text("grupo_leitores", "")

sufixo = dbutils.widgets.get("sufixo_catalogo")
local_gerido = dbutils.widgets.get("local_gerido").strip()
grupo = dbutils.widgets.get("grupo_leitores").strip()

# COMMAND ----------

import json
import os

# Procura catalogo/empresas.json subindo a partir da pasta do notebook
pasta = os.getcwd()
while pasta != os.path.dirname(pasta) and not os.path.exists(os.path.join(pasta, "catalogo", "empresas.json")):
    pasta = os.path.dirname(pasta)
with open(os.path.join(pasta, "catalogo", "empresas.json"), encoding="utf-8") as f:
    config = json.load(f)

print(f"{len(config['empresas'])} empresas em {len(config['industrias'])} indústrias")

# COMMAND ----------

def executar(sql: str) -> None:
    print(sql)
    spark.sql(sql)


for industria, descricao in config["industrias"].items():
    catalogo = f"{industria}{sufixo}"
    local = f" MANAGED LOCATION '{local_gerido}'" if local_gerido else ""
    executar(f"CREATE CATALOG IF NOT EXISTS {catalogo}{local} COMMENT 'Indústria: {descricao}'")
    executar(f"ALTER CATALOG {catalogo} SET TAGS ('industria' = '{industria}', 'projeto' = 'databricks-industrias')")
    if grupo:
        executar(f"GRANT USE CATALOG, USE SCHEMA, SELECT ON CATALOG {catalogo} TO `{grupo}`")

for empresa in config["empresas"]:
    catalogo = f"{empresa['industria']}{sufixo}"
    for camada in ("bronze", "prata", "ouro", "ml"):
        esquema = f"{catalogo}.{empresa['id']}_{camada}"
        executar(f"CREATE SCHEMA IF NOT EXISTS {esquema} COMMENT '{empresa['nome']} - camada {camada}'")
        executar(f"ALTER SCHEMA {esquema} SET TAGS ('empresa' = '{empresa['id']}', 'camada' = '{camada}', "
                 f"'fonte' = '{empresa['fonte']}')")
    executar(f"CREATE VOLUME IF NOT EXISTS {catalogo}.{empresa['id']}_bronze.landing "
             "COMMENT 'Ficheiros brutos (JSON Lines) gerados ou extraídos das fontes'")

# COMMAND ----------

display(spark.sql(f"SHOW CATALOGS").filter(f"catalog LIKE '%{sufixo}'" if sufixo else "true"))
