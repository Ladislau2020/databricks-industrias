# Databricks notebook source
# MAGIC %md
# MAGIC # Metalomecânica Vulcano · ML · Risco de avaria atual por máquina
# MAGIC Pontua a hora mais recente de cada máquina e grava `ml.risco_avaria` (+ histórico).
# MAGIC Num cenário real, alimentaria alertas (Databricks SQL Alerts) e ordens de manutenção no ERP.

# COMMAND ----------

# MAGIC %pip install -q -U mlflow scikit-learn

# COMMAND ----------

dbutils.library.restartPython()

# COMMAND ----------

dbutils.widgets.text("catalogo", "manufatura_dev")
dbutils.widgets.text("empresa", "metalomecanica_vulcano")
catalogo = dbutils.widgets.get("catalogo")
empresa = dbutils.widgets.get("empresa")

# COMMAND ----------

import mlflow
from pyspark.sql import Window
from pyspark.sql import functions as F

mlflow.set_registry_uri("databricks-uc")
modelo = mlflow.sklearn.load_model(f"models:/{catalogo}.{empresa}_ml.modelo_avaria_24h@campeao")
colunas = list(modelo.feature_names_in_)

ultima = (spark.table(f"{catalogo}.{empresa}_ouro.dataset_manutencao")
          .withColumn("ordem", F.row_number().over(Window.partitionBy("id_maquina").orderBy(F.desc("hora"))))
          .where("ordem = 1").toPandas())
numericas = [c for c in colunas if c != "tipo"]
ultima[numericas] = ultima[numericas].astype(float).fillna(0)
ultima["probabilidade_avaria_24h"] = modelo.predict_proba(ultima[colunas])[:, 1]
ultima["alerta"] = ultima["probabilidade_avaria_24h"] >= 0.5

risco = spark.createDataFrame(
    ultima[["id_maquina", "tipo", "linha", "hora", "vibracao_media", "temperatura_media",
            "probabilidade_avaria_24h", "alerta"]]
).withColumn("data_previsao", F.current_timestamp())
risco.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(f"{catalogo}.{empresa}_ml.risco_avaria")
risco.write.mode("append").saveAsTable(f"{catalogo}.{empresa}_ml.risco_avaria_historico")
display(risco.orderBy(F.desc("probabilidade_avaria_24h")))
