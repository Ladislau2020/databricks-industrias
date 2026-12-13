# Databricks notebook source
# MAGIC %md
# MAGIC # Banco Atlântico · ML · Pontuar clientes ativos (batch scoring)
# MAGIC
# MAGIC Carrega o modelo `@campeao` do Unity Catalog, calcula a probabilidade de saída de cada cliente
# MAGIC ativo e grava em `ml.previsoes_churn` (com histórico em `ml.previsoes_churn_historico`).

# COMMAND ----------

# MAGIC %pip install -q -U mlflow scikit-learn

# COMMAND ----------

dbutils.library.restartPython()

# COMMAND ----------

dbutils.widgets.text("catalogo", "servicos_financeiros_dev")
dbutils.widgets.text("empresa", "banco_atlantico")
catalogo = dbutils.widgets.get("catalogo")
empresa = dbutils.widgets.get("empresa")

# COMMAND ----------

import mlflow
from pyspark.sql import functions as F

mlflow.set_registry_uri("databricks-uc")
modelo = mlflow.sklearn.load_model(f"models:/{catalogo}.{empresa}_ml.modelo_churn@campeao")
colunas = list(modelo.feature_names_in_)

ativos = spark.table(f"{catalogo}.{empresa}_ouro.perfil_cliente").where("ativo").toPandas()
ativos[colunas] = ativos[colunas].apply(lambda c: c.astype(float) if c.dtype != object else c)
ativos["probabilidade_saida"] = modelo.predict_proba(ativos[colunas])[:, 1]
ativos["nivel_risco"] = ativos["probabilidade_saida"].map(lambda p: "alto" if p >= 0.6 else ("medio" if p >= 0.3 else "baixo"))

previsoes = (
    spark.createDataFrame(ativos[["id_cliente", "nome", "segmento", "probabilidade_saida", "nivel_risco"]])
    .withColumn("data_previsao", F.current_timestamp())
)
previsoes.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(f"{catalogo}.{empresa}_ml.previsoes_churn")
previsoes.write.mode("append").saveAsTable(f"{catalogo}.{empresa}_ml.previsoes_churn_historico")
display(previsoes.groupBy("nivel_risco").count())
