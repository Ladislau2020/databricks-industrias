# Databricks notebook source
# MAGIC %md
# MAGIC # Retalho Mar & Serra · 02 · Dados incrementais das lojas (agendável)
# MAGIC
# MAGIC Gera os talões, o clickstream, o stock diário e as promoções desde a última execução.
# MAGIC Com o job agendado de 15 em 15 minutos, as tabelas de vendas comportam-se como um fluxo quase em tempo real.

# COMMAND ----------

dbutils.widgets.text("catalogo", "retalho_consumo_dev")
dbutils.widgets.text("empresa", "retalho_mar_serra")
dbutils.widgets.text("max_horas", "48")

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
from gerador_dados.dominios import retalho

landing = caminho_landing(catalogo, empresa)
ficheiro_estado = caminho_estado(catalogo, empresa)

# COMMAND ----------

estado = ler_estado(ficheiro_estado)
if not estado:
    raise RuntimeError("Não existe estado: corra primeiro o job 'carga_inicial'.")

contador, anterior = {}, estado["ultimo_instante"]
estado = retalho.gerar_incremental(escritor_para(landing, contador), estado,
                                      max_horas=int(dbutils.widgets.get("max_horas")))
gravar_estado(ficheiro_estado, estado)

print(f"Janela gerada: {anterior} → {estado['ultimo_instante']} (UTC)")
for entidade, n in sorted(contador.items()):
    print(f"  {entidade:<20} {n:>8,}")
