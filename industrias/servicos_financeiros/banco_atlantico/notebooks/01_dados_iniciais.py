# Databricks notebook source
# MAGIC %md
# MAGIC # Banco Atlântico · 01 · Dados iniciais
# MAGIC
# MAGIC Gera o histórico inicial (por omissão 2 000 clientes e 90 dias) em ficheiros JSON Lines no volume
# MAGIC `landing`. A pipeline do medalhão ingere-os depois com Auto Loader.
# MAGIC
# MAGIC Se já existir estado (carga inicial já feita) o notebook não faz nada, a não ser que `reiniciar = sim`.
# MAGIC Ao reiniciar, apaga os ficheiros do volume: depois faça **Full refresh** da pipeline para limpar as tabelas.

# COMMAND ----------

dbutils.widgets.text("catalogo", "servicos_financeiros_dev")
dbutils.widgets.text("empresa", "banco_atlantico")
dbutils.widgets.text("num_clientes", "2000")
dbutils.widgets.text("dias", "90")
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
from gerador_dados.dominios import banca

landing = caminho_landing(catalogo, empresa)
ficheiro_estado = caminho_estado(catalogo, empresa)

# COMMAND ----------

if ler_estado(ficheiro_estado) and dbutils.widgets.get("reiniciar") != "sim":
    dbutils.notebook.exit("Carga inicial já existe - nada a fazer (use reiniciar=sim para recomeçar).")

if dbutils.widgets.get("reiniciar") == "sim":
    for item in dbutils.fs.ls(landing):
        dbutils.fs.rm(item.path, True)

# COMMAND ----------

contador = {}
estado = banca.gerar_inicial(
    escritor_para(landing, contador),
    num_clientes=int(dbutils.widgets.get("num_clientes")),
    dias=int(dbutils.widgets.get("dias")),
)
gravar_estado(ficheiro_estado, estado)

print("Registos gerados por entidade:")
for entidade, n in sorted(contador.items()):
    print(f"  {entidade:<18} {n:>10,}")
