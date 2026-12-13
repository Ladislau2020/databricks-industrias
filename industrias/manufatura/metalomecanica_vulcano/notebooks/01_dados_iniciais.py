# Databricks notebook source
# MAGIC %md
# MAGIC # Metalomecânica Vulcano · 01 · Dados iniciais da fábrica
# MAGIC
# MAGIC Gera o histórico de 21 dias (por omissão) de 13 máquinas em 3 linhas de produção:
# MAGIC telemetria a cada 5 minutos, produção horária, avarias e ordens de manutenção.
# MAGIC Os dados do ERP são tratados pelo notebook `fontes/business_central/ingestao/obter_erp.py`.

# COMMAND ----------

dbutils.widgets.text("catalogo", "manufatura_dev")
dbutils.widgets.text("empresa", "metalomecanica_vulcano")
dbutils.widgets.text("dias", "21")
dbutils.widgets.dropdown("reiniciar", "nao", ["nao", "sim"])

catalogo = dbutils.widgets.get("catalogo")
empresa = dbutils.widgets.get("empresa")

# COMMAND ----------

import os, sys

_p = os.getcwd()
while _p != os.path.dirname(_p) and not os.path.isdir(os.path.join(_p, "bibliotecas")):
    _p = os.path.dirname(_p)
sys.path.insert(0, os.path.join(_p, "bibliotecas", "gerador", "src"))

from gerador_dados.armazenamento import escritor_para, gravar_estado, ler_estado
from gerador_dados.configuracao import caminho_estado, caminho_landing
from gerador_dados.dominios import manufatura

landing = caminho_landing(catalogo, empresa)
ficheiro_estado = caminho_estado(catalogo, empresa)

# COMMAND ----------

if ler_estado(ficheiro_estado) and dbutils.widgets.get("reiniciar") != "sim":
    dbutils.notebook.exit("Carga inicial já existe - nada a fazer (use reiniciar=sim para recomeçar).")

if dbutils.widgets.get("reiniciar") == "sim":
    # apaga só os dados da fábrica (o ERP tem estado próprio); depois faça Full refresh da pipeline
    for item in dbutils.fs.ls(landing):
        if item.name.rstrip("/") not in ("erp", "_estado"):
            dbutils.fs.rm(item.path, True)
    dbutils.fs.rm(ficheiro_estado)

contador = {}
estado = manufatura.gerar_inicial(escritor_para(landing, contador), dias=int(dbutils.widgets.get("dias")))
gravar_estado(ficheiro_estado, estado)

for entidade, n in sorted(contador.items()):
    print(f"  {entidade:<20} {n:>10,}")
