# Databricks notebook source
# MAGIC %md
# MAGIC # Banco Atlântico · ML · Treinar o modelo de churn
# MAGIC
# MAGIC **Caso de uso:** *Churn prediction/retention* (Banking & Payments → Drive Growth).
# MAGIC
# MAGIC * Features **point-in-time** de `ouro.perfil_cliente` (sem fuga de informação: para quem saiu,
# MAGIC   as janelas de 30/90 dias terminam na data de saída).
# MAGIC * Rastreio da experiência com **MLflow**, registo no **Unity Catalog** e alias `campeao`
# MAGIC   (só promove se o AUC for melhor do que o do campeão atual).

# COMMAND ----------

# MAGIC %pip install -q -U mlflow scikit-learn

# COMMAND ----------

dbutils.library.restartPython()

# COMMAND ----------

dbutils.widgets.text("catalogo", "servicos_financeiros_dev")
dbutils.widgets.text("empresa", "banco_atlantico")
catalogo = dbutils.widgets.get("catalogo")
empresa = dbutils.widgets.get("empresa")
nome_modelo = f"{catalogo}.{empresa}_ml.modelo_churn"

# COMMAND ----------

import mlflow
import pandas as pd
from mlflow import MlflowClient
from mlflow.models import infer_signature
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

NUMERICAS = ["rendimento_anual", "idade", "antiguidade_anos", "num_produtos", "num_tx_30d", "num_tx_90d",
             "valor_30d", "valor_90d", "dias_desde_ultima_tx", "categorias_distintas_90d",
             "num_interacoes_90d", "num_reclamacoes_90d", "num_nao_resolvidas_90d"]
CATEGORICAS = ["segmento", "canal_preferido", "distrito"]

df = spark.table(f"{catalogo}.{empresa}_ouro.perfil_cliente").select("id_cliente", *NUMERICAS, *CATEGORICAS, "saiu").toPandas()
df[NUMERICAS] = df[NUMERICAS].astype(float)
print(df["saiu"].value_counts())

# COMMAND ----------

X, y = df[NUMERICAS + CATEGORICAS], df["saiu"]
X_treino, X_teste, y_treino, y_teste = train_test_split(X, y, test_size=0.25, stratify=y, random_state=42)

modelo = Pipeline([
    ("prep", ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAS)], remainder="passthrough")),
    ("clf", HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, class_weight="balanced", random_state=42)),
])

mlflow.set_registry_uri("databricks-uc")
mlflow.set_experiment(f"/Shared/databricks-industrias/{empresa}_churn")

with mlflow.start_run(run_name="hist_gradient_boosting") as run:
    modelo.fit(X_treino, y_treino)
    prob = modelo.predict_proba(X_teste)[:, 1]
    auc, ap = roc_auc_score(y_teste, prob), average_precision_score(y_teste, prob)
    mlflow.log_params({"modelo": "HistGradientBoostingClassifier", "max_iter": 300, "learning_rate": 0.05})
    mlflow.log_metrics({"auc": auc, "average_precision": ap, "taxa_churn": float(y.mean())})
    info = mlflow.sklearn.log_model(
        modelo, name="modelo", input_example=X_treino.head(5),
        signature=infer_signature(X_treino, prob), registered_model_name=nome_modelo,
    )
print(f"AUC = {auc:.3f} · Average precision = {ap:.3f}")

# COMMAND ----------

# Promoção: o novo modelo só passa a "campeao" se for melhor
cliente = MlflowClient()
nova_versao = info.registered_model_version
try:
    campeao = cliente.get_model_version_by_alias(nome_modelo, "campeao")
    auc_campeao = cliente.get_run(campeao.run_id).data.metrics.get("auc", 0)
except Exception:
    auc_campeao = -1

if auc >= auc_campeao:
    cliente.set_registered_model_alias(nome_modelo, "campeao", nova_versao)
    print(f"Versão {nova_versao} promovida a campeao (AUC {auc:.3f} ≥ {auc_campeao:.3f})")
else:
    cliente.set_registered_model_alias(nome_modelo, "desafiante", nova_versao)
    print(f"Versão {nova_versao} fica como desafiante (AUC {auc:.3f} < {auc_campeao:.3f})")
