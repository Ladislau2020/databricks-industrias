# Databricks notebook source
# MAGIC %md
# MAGIC # Retalho Mar & Serra · ML · Previsão de procura e sugestão de reposição
# MAGIC
# MAGIC **Casos de uso:** *Demand forecasting* e *Inventory optimization / replenishment* (Retail).
# MAGIC
# MAGIC Modelo global (um só modelo para todas as lojas e artigos) com features de calendário, promoções
# MAGIC e médias móveis desfasadas. Prevê os próximos 7 dias e calcula a quantidade a encomendar por loja/artigo.
# MAGIC Resultados: `ml.previsao_procura` e `ml.sugestao_reposicao` (usadas pela App de reposição).

# COMMAND ----------

# MAGIC %pip install -q -U mlflow scikit-learn

# COMMAND ----------

dbutils.library.restartPython()

# COMMAND ----------

dbutils.widgets.text("catalogo", "retalho_consumo_dev")
dbutils.widgets.text("empresa", "retalho_mar_serra")
dbutils.widgets.text("horizonte_dias", "7")
catalogo = dbutils.widgets.get("catalogo")
empresa = dbutils.widgets.get("empresa")
horizonte = int(dbutils.widgets.get("horizonte_dias"))
OURO, PRATA, ML = (f"{catalogo}.{empresa}_{c}" for c in ("ouro", "prata", "ml"))

# COMMAND ----------

import mlflow
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error

vendas = spark.table(f"{OURO}.vendas_diarias_loja_artigo").select("data", "id_loja", "numero_artigo", "quantidade").toPandas()
promos = spark.table(f"{PRATA}.promocoes").toPandas()
vendas["data"] = pd.to_datetime(vendas["data"])

# Grelha completa: dias sem vendas contam como zero
ultimo_dia = vendas["data"].max()
dias = pd.date_range(vendas["data"].min(), ultimo_dia + pd.Timedelta(days=horizonte))
grelha = pd.MultiIndex.from_product([dias, vendas["id_loja"].unique(), vendas["numero_artigo"].unique()],
                                    names=["data", "id_loja", "numero_artigo"]).to_frame(index=False)
df = grelha.merge(vendas, how="left", on=["data", "id_loja", "numero_artigo"])
df.loc[df["data"] <= ultimo_dia, "quantidade"] = df.loc[df["data"] <= ultimo_dia, "quantidade"].fillna(0)

# Promoção em vigor (conhecida antecipadamente)
df["desconto_pct"] = 0.0
for p in promos.itertuples():
    mascara = (df["numero_artigo"] == p.numero_artigo) & (df["data"] >= pd.Timestamp(p.inicio)) & (df["data"] <= pd.Timestamp(p.fim))
    df.loc[mascara, "desconto_pct"] = p.desconto_pct

# COMMAND ----------

def features(d: pd.DataFrame) -> pd.DataFrame:
    d = d.sort_values(["id_loja", "numero_artigo", "data"]).copy()
    g = d.groupby(["id_loja", "numero_artigo"])["quantidade"]
    # desfasamento de `horizonte` dias: no momento da previsão só conhecemos o passado
    d["media_7d"] = g.transform(lambda s: s.shift(horizonte).rolling(7, min_periods=1).mean())
    d["media_28d"] = g.transform(lambda s: s.shift(horizonte).rolling(28, min_periods=1).mean())
    d["mesmo_dia_semana_passada"] = g.shift(7 if horizonte <= 7 else horizonte)
    d["dia_semana"] = d["data"].dt.dayofweek
    d["dia_mes"] = d["data"].dt.day
    d["loja"] = d["id_loja"].astype(int)
    d["artigo"] = d["numero_artigo"].str[-4:].astype(int)
    return d


FEATURES = ["media_7d", "media_28d", "mesmo_dia_semana_passada", "dia_semana", "dia_mes", "loja", "artigo", "desconto_pct"]
df = features(df)
historico = df[df["data"] <= ultimo_dia].dropna(subset=["media_7d"])
corte = ultimo_dia - pd.Timedelta(days=7)
treino, validacao = historico[historico["data"] <= corte], historico[historico["data"] > corte]

mlflow.set_registry_uri("databricks-uc")
mlflow.set_experiment(f"/Shared/databricks-industrias/{empresa}_procura")
with mlflow.start_run(run_name="hgb_global"):
    modelo = HistGradientBoostingRegressor(max_iter=400, learning_rate=0.05, loss="poisson", random_state=1)
    modelo.fit(treino[FEATURES], treino["quantidade"])
    mae = mean_absolute_error(validacao["quantidade"], modelo.predict(validacao[FEATURES]))
    mae_ingenuo = mean_absolute_error(validacao["quantidade"], validacao["media_7d"])
    mlflow.log_metrics({"mae": mae, "mae_media_movel": mae_ingenuo, "ganho_vs_ingenuo": 1 - mae / mae_ingenuo})
    modelo.fit(historico[FEATURES], historico["quantidade"])  # retreina com tudo para prever
    mlflow.sklearn.log_model(modelo, name="modelo", input_example=historico[FEATURES].head(5),
                             registered_model_name=f"{ML}.modelo_procura")
print(f"MAE modelo = {mae:.2f} · MAE média móvel = {mae_ingenuo:.2f}")

# COMMAND ----------

futuro = df[df["data"] > ultimo_dia].copy()
futuro["quantidade_prevista"] = np.clip(modelo.predict(futuro[FEATURES].fillna(0)), 0, None).round(1)
previsao = spark.createDataFrame(futuro[["data", "id_loja", "numero_artigo", "quantidade_prevista", "desconto_pct"]])
previsao.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(f"{ML}.previsao_procura")

spark.sql(f"""
CREATE OR REPLACE TABLE {ML}.sugestao_reposicao AS
WITH stock_atual AS (
  SELECT * FROM {PRATA}.stock_lojas
  QUALIFY row_number() OVER (PARTITION BY id_loja, numero_artigo ORDER BY data DESC) = 1
), procura AS (
  SELECT id_loja, numero_artigo, sum(quantidade_prevista) AS procura_prevista
  FROM {ML}.previsao_procura GROUP BY ALL
)
SELECT s.id_loja, l.nome AS loja, s.numero_artigo, a.descricao, a.categoria,
       s.stock_disponivel, s.ponto_encomenda, round(p.procura_prevista, 1) AS procura_prevista_{horizonte}d,
       greatest(0, ceil(p.procura_prevista + s.ponto_encomenda - s.stock_disponivel)) AS quantidade_a_encomendar,
       s.stock_disponivel < p.procura_prevista AS risco_rutura,
       current_timestamp() AS data_calculo
FROM stock_atual s
JOIN procura p USING (id_loja, numero_artigo)
LEFT JOIN {PRATA}.lojas l USING (id_loja)
LEFT JOIN {OURO}.dim_artigo a USING (numero_artigo)
""")
display(spark.table(f"{ML}.sugestao_reposicao").orderBy("risco_rutura", ascending=False).limit(20))
