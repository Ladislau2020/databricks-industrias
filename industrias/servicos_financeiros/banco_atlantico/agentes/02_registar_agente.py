# Databricks notebook source
# MAGIC %md
# MAGIC # Banco Atlântico · Agentes · Testar, registar e implementar o agente
# MAGIC
# MAGIC 1. Escreve `agente_config.yml` (catálogo, endpoint do LLM, warehouse).
# MAGIC 2. Testa o agente localmente (com MLflow Tracing).
# MAGIC 3. Regista-o no Unity Catalog (`<catalogo>.<empresa>_ml.agente_gestor_conta`) declarando os recursos
# MAGIC    que usa, para que o Model Serving lhe dê credenciais automaticamente.
# MAGIC 4. Se `implementar = sim`, implementa-o com `databricks.agents.deploy` (endpoint + Review App).

# COMMAND ----------

# MAGIC %pip install -q -U mlflow databricks-sdk openai databricks-agents pyyaml

# COMMAND ----------

dbutils.library.restartPython()

# COMMAND ----------

dbutils.widgets.text("catalogo", "servicos_financeiros_dev")
dbutils.widgets.text("empresa", "banco_atlantico")
dbutils.widgets.text("endpoint_llm", "databricks-claude-sonnet-4-5")
dbutils.widgets.text("warehouse_id", "")
dbutils.widgets.dropdown("implementar", "nao", ["nao", "sim"])

catalogo = dbutils.widgets.get("catalogo")
empresa = dbutils.widgets.get("empresa")

# COMMAND ----------

import yaml
from databricks.sdk import WorkspaceClient

w = WorkspaceClient()
warehouse_id = dbutils.widgets.get("warehouse_id").strip()
if not warehouse_id:
    # Escolhe um warehouse serverless (ou o primeiro disponível)
    armazens = list(w.warehouses.list())
    preferido = [a for a in armazens if a.enable_serverless_compute] or armazens
    if not preferido:
        raise RuntimeError("Não há SQL warehouses: crie um ou indique warehouse_id.")
    warehouse_id = preferido[0].id
    print(f"Warehouse escolhido: {preferido[0].name} ({warehouse_id})")

config = {
    "catalogo": catalogo,
    "empresa": empresa,
    "endpoint_llm": dbutils.widgets.get("endpoint_llm"),
    "warehouse_id": warehouse_id,
}
with open("agente_config.yml", "w", encoding="utf-8") as f:
    yaml.safe_dump(config, f, allow_unicode=True)

# COMMAND ----------

# Teste local: o trace aparece por baixo da célula
import mlflow
from mlflow.types.responses import ResponsesAgentRequest
from agente import AGENTE

cliente_exemplo = spark.sql(
    f"SELECT id_cliente FROM {catalogo}.{empresa}_ml.previsoes_churn ORDER BY probabilidade_saida DESC LIMIT 1"
).first()[0]
pergunta = {"input": [{"role": "user", "content":
            f"Vou falar com o cliente {cliente_exemplo}. Resume o perfil, o risco de saída e que oferta devo fazer."}]}
resposta = AGENTE.predict(ResponsesAgentRequest(**pergunta)).model_dump()
print(resposta["output"][0]["content"][0]["text"])

# COMMAND ----------

from mlflow.models.resources import DatabricksFunction, DatabricksServingEndpoint, DatabricksSQLWarehouse

esquema = f"{catalogo}.{empresa}_ouro"
recursos = [
    DatabricksServingEndpoint(endpoint_name=config["endpoint_llm"]),
    DatabricksSQLWarehouse(warehouse_id=warehouse_id),
    *[DatabricksFunction(function_name=f"{esquema}.{f}")
      for f in ("resumo_cliente", "transacoes_recentes", "ofertas_recomendadas", "risco_saida")],
]

mlflow.set_registry_uri("databricks-uc")
mlflow.set_experiment(f"/Shared/databricks-industrias/{empresa}_agente")
nome_modelo = f"{catalogo}.{empresa}_ml.agente_gestor_conta"

with mlflow.start_run(run_name="agente_gestor_conta"):
    info = mlflow.pyfunc.log_model(
        name="agente",
        python_model="agente.py",
        model_config=config,
        resources=recursos,
        input_example=pergunta,
        pip_requirements=["mlflow", "databricks-sdk", "openai"],
        registered_model_name=nome_modelo,
    )
print(f"Registado: {nome_modelo} versão {info.registered_model_version}")

# COMMAND ----------

if dbutils.widgets.get("implementar") == "sim":
    from databricks import agents

    implementacao = agents.deploy(nome_modelo, info.registered_model_version, tags={"projeto": "databricks-industrias"})
    print(f"Endpoint: {implementacao.endpoint_name}")
    print(f"Review App: {implementacao.review_app_url}")
else:
    print("Para implementar como endpoint + Review App, volte a correr com implementar = sim.")
