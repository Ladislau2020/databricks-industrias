# Databricks notebook source
# MAGIC %md
# MAGIC # Metalomecânica Vulcano · ML · Manutenção preditiva
# MAGIC
# MAGIC **Caso de uso:** *Predictive maintenance* (Manufacturing → Optimize Operations).
# MAGIC Prevê se uma máquina vai avariar nas próximas 24 horas a partir das tendências de vibração e temperatura.
# MAGIC
# MAGIC Divisão **temporal** treino/teste (últimos 20% do tempo para teste): numa série temporal,
# MAGIC baralhar as linhas daria resultados otimistas e irreais.

# COMMAND ----------

# MAGIC %pip install -q -U mlflow scikit-learn

# COMMAND ----------

dbutils.library.restartPython()

# COMMAND ----------

dbutils.widgets.text("catalogo", "manufatura_dev")
dbutils.widgets.text("empresa", "metalomecanica_vulcano")
catalogo = dbutils.widgets.get("catalogo")
empresa = dbutils.widgets.get("empresa")
nome_modelo = f"{catalogo}.{empresa}_ml.modelo_avaria_24h"

# COMMAND ----------

import mlflow
from mlflow import MlflowClient
from mlflow.models import infer_signature
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import average_precision_score, classification_report, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

NUMERICAS = ["temperatura_media", "temperatura_max", "vibracao_media", "vibracao_max", "vibracao_desvio",
             "pressao_media", "consumo_medio_kw", "vibracao_media_6h", "vibracao_media_24h",
             "temperatura_media_6h", "temperatura_media_24h", "tendencia_vibracao", "tendencia_temperatura",
             "ano_instalacao"]
CATEGORICAS = ["tipo"]

df = (spark.table(f"{catalogo}.{empresa}_ouro.dataset_manutencao")
      .where("minutos_producao > 0").orderBy("hora").toPandas())
df[NUMERICAS] = df[NUMERICAS].astype(float).fillna(0)
corte = df["hora"].quantile(0.8)
treino, teste = df[df["hora"] <= corte], df[df["hora"] > corte]
print(f"Treino: {len(treino):,} horas · Teste: {len(teste):,} horas · Positivos: {df['avaria_24h'].mean():.1%}")

# COMMAND ----------

modelo = Pipeline([
    ("prep", ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAS)], remainder="passthrough")),
    ("clf", RandomForestClassifier(n_estimators=300, min_samples_leaf=5, class_weight="balanced", n_jobs=-1, random_state=7)),
])

mlflow.set_registry_uri("databricks-uc")
mlflow.set_experiment(f"/Shared/databricks-industrias/{empresa}_manutencao")

X_treino, y_treino = treino[NUMERICAS + CATEGORICAS], treino["avaria_24h"]
X_teste, y_teste = teste[NUMERICAS + CATEGORICAS], teste["avaria_24h"]

with mlflow.start_run(run_name="random_forest"):
    modelo.fit(X_treino, y_treino)
    prob = modelo.predict_proba(X_teste)[:, 1]
    auc = roc_auc_score(y_teste, prob) if y_teste.nunique() > 1 else 0.5
    ap = average_precision_score(y_teste, prob) if y_teste.nunique() > 1 else 0.0
    mlflow.log_metrics({"auc": auc, "average_precision": ap})
    mlflow.log_text(classification_report(y_teste, (prob > 0.5).astype(int), zero_division=0), "relatorio.txt")
    info = mlflow.sklearn.log_model(modelo, name="modelo", input_example=X_treino.head(5),
                                    signature=infer_signature(X_treino, prob), registered_model_name=nome_modelo)
print(f"AUC = {auc:.3f} · Average precision = {ap:.3f}")

# COMMAND ----------

cliente = MlflowClient()
try:
    campeao = cliente.get_model_version_by_alias(nome_modelo, "campeao")
    auc_campeao = cliente.get_run(campeao.run_id).data.metrics.get("auc", 0)
except Exception:
    auc_campeao = -1
alias = "campeao" if auc >= auc_campeao else "desafiante"
cliente.set_registered_model_alias(nome_modelo, alias, info.registered_model_version)
print(f"Versão {info.registered_model_version} → {alias}")
