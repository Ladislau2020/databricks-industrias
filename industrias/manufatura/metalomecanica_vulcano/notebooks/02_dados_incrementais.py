# Databricks notebook source
# MAGIC %md
# MAGIC # Metalomecânica Vulcano · 02 · Dados incrementais da fábrica (agendável)
# MAGIC
# MAGIC Gera a telemetria, a produção, as avarias e a manutenção desde a última execução.
# MAGIC As avarias são determinísticas por máquina e semana, por isso os sinais de degradação
# MAGIC (vibração e temperatura a subir) aparecem nas horas anteriores, tal como numa fábrica real.

# COMMAND ----------

dbutils.widgets.text("catalogo", "manufatura_dev")
dbutils.widgets.text("empresa", "metalomecanica_vulcano")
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
from gerador_dados.dominios import manufatura

landing = caminho_landing(catalogo, empresa)
ficheiro_estado = caminho_estado(catalogo, empresa)

# COMMAND ----------

estado = ler_estado(ficheiro_estado)
if not estado:
    raise RuntimeError("Não existe estado: corra primeiro o job 'carga_inicial'.")

contador, anterior = {}, estado["ultimo_instante"]
estado = manufatura.gerar_incremental(escritor_para(landing, contador), estado,
                                      max_horas=int(dbutils.widgets.get("max_horas")))
gravar_estado(ficheiro_estado, estado)

print(f"Janela gerada: {anterior} → {estado['ultimo_instante']} (UTC)")
for entidade, n in sorted(contador.items()):
    print(f"  {entidade:<20} {n:>8,}")
