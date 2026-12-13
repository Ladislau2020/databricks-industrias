# Databricks notebook source
# MAGIC %md
# MAGIC # __NOME__ · 01 · Dados iniciais
# MAGIC Usa o gerador `gerador_dados.dominios.<dominio>` (por omissão o da empresa) para escrever o histórico na landing.

# COMMAND ----------

dbutils.widgets.text("catalogo", "__INDUSTRIA___dev")
dbutils.widgets.text("empresa", "__EMPRESA__")
dbutils.widgets.text("dominio", "__EMPRESA__")
dbutils.widgets.text("dias", "30")
dbutils.widgets.dropdown("reiniciar", "nao", ["nao", "sim"])
catalogo, empresa = dbutils.widgets.get("catalogo"), dbutils.widgets.get("empresa")

# COMMAND ----------

import importlib, os, sys

_p = os.getcwd()
while _p != os.path.dirname(_p) and not os.path.isdir(os.path.join(_p, "bibliotecas")):
    _p = os.path.dirname(_p)
sys.path.insert(0, os.path.join(_p, "bibliotecas", "gerador", "src"))

from gerador_dados.armazenamento import escritor_para, gravar_estado, ler_estado
from gerador_dados.configuracao import caminho_estado, caminho_landing

dominio = importlib.import_module(f"gerador_dados.dominios.{dbutils.widgets.get('dominio')}")
landing, ficheiro_estado = caminho_landing(catalogo, empresa), caminho_estado(catalogo, empresa)

# COMMAND ----------

if ler_estado(ficheiro_estado) and dbutils.widgets.get("reiniciar") != "sim":
    dbutils.notebook.exit("Carga inicial já existe - nada a fazer.")
if dbutils.widgets.get("reiniciar") == "sim":
    for item in dbutils.fs.ls(landing):
        dbutils.fs.rm(item.path, True)

contador = {}
estado = dominio.gerar_inicial(escritor_para(landing, contador), dias=int(dbutils.widgets.get("dias")))
gravar_estado(ficheiro_estado, estado)
print(contador)
