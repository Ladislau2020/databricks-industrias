# Databricks notebook source
# MAGIC %md
# MAGIC # Banco Atlântico · 02 · Dados incrementais (agendável)
# MAGIC
# MAGIC Gera tudo o que "aconteceu" desde a última execução: novas transações, novos clientes,
# MAGIC alterações de morada/segmento (SCD tipo 2), saídas de clientes (churn), reclamações e pedidos de crédito.
# MAGIC
# MAGIC Agende o job **dados_incrementais** (de hora a hora, por exemplo) e acompanhe as tabelas a crescer.
# MAGIC Se o job estiver parado vários dias, gera no máximo `max_horas` de histórico em falta.

# COMMAND ----------

dbutils.widgets.text("catalogo", "servicos_financeiros_dev")
dbutils.widgets.text("empresa", "banco_atlantico")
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
from gerador_dados.dominios import banca

landing = caminho_landing(catalogo, empresa)
ficheiro_estado = caminho_estado(catalogo, empresa)

# COMMAND ----------

estado = ler_estado(ficheiro_estado)
if not estado:
    raise RuntimeError("Não existe estado: corra primeiro o job 'carga_inicial'.")

contador = {}
anterior = estado["ultimo_instante"]
estado = banca.gerar_incremental(escritor_para(landing, contador), estado, max_horas=int(dbutils.widgets.get("max_horas")))
gravar_estado(ficheiro_estado, estado)

print(f"Janela gerada: {anterior} → {estado['ultimo_instante']} (UTC)")
for entidade, n in sorted(contador.items()):
    print(f"  {entidade:<18} {n:>8,}")
