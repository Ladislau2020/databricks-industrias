# Databricks notebook source
# MAGIC %md
# MAGIC # Retalho Mar Banco Atlântico Serra · 00 · Configuração
# MAGIC Cria (se não existirem) o catálogo da indústria, os esquemas `bronze`, `prata`, `ouro`, `ml`
# MAGIC da empresa e o volume `landing` onde os geradores escrevem os ficheiros brutos.

# COMMAND ----------

dbutils.widgets.text("catalogo", "retalho_consumo_dev")
dbutils.widgets.text("empresa", "retalho_mar_serra")
dbutils.widgets.text("local_gerido", "")

# COMMAND ----------

# Torna a biblioteca partilhada (bibliotecas/gerador/src) importável
import os, sys

_p = os.getcwd()
while _p != os.path.dirname(_p) and not os.path.isdir(os.path.join(_p, "bibliotecas")):
    _p = os.path.dirname(_p)
sys.path.insert(0, os.path.join(_p, "bibliotecas", "gerador", "src"))

from gerador_dados.configuracao import preparar_empresa

# COMMAND ----------

for comando in preparar_empresa(
    spark,
    dbutils.widgets.get("catalogo"),
    dbutils.widgets.get("empresa"),
    local_gerido=dbutils.widgets.get("local_gerido"),
):
    print(comando)
