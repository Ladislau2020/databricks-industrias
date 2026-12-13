# Databricks notebook source
# MAGIC %md
# MAGIC # __NOME__ · 02 · Dados incrementais (agendável)

# COMMAND ----------

dbutils.widgets.text("catalogo", "__INDUSTRIA___dev")
dbutils.widgets.text("empresa", "__EMPRESA__")
dbutils.widgets.text("dominio", "__EMPRESA__")
dbutils.widgets.text("max_horas", "48")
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

estado = ler_estado(ficheiro_estado)
if not estado:
    raise RuntimeError("Não existe estado: corra primeiro o job 'carga_inicial'.")
contador = {}
estado = dominio.gerar_incremental(escritor_para(landing, contador), estado, max_horas=int(dbutils.widgets.get("max_horas")))
gravar_estado(ficheiro_estado, estado)
print(contador)
