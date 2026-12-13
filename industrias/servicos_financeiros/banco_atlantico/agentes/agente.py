"""Agente "Gestor de Conta" do Banco Atlântico (MLflow ResponsesAgent, models-from-code).

O agente recebe perguntas de um gestor de conta, decide que ferramentas chamar
(funções do Unity Catalog executadas num SQL warehouse) e responde em português.
Toda a execução fica rastreada com MLflow Tracing.

Configuração (agente_config.yml, gerado pelo notebook 02_registar_agente):
  catalogo, empresa, endpoint_llm, warehouse_id
"""
from __future__ import annotations

import json
import uuid

import mlflow
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.sql import StatementParameterListItem
from mlflow.models import ModelConfig
from mlflow.pyfunc import ResponsesAgent
from mlflow.types.responses import ResponsesAgentRequest, ResponsesAgentResponse

CONFIG = ModelConfig(development_config="agente_config.yml")
ESQUEMA_FERRAMENTAS = f"{CONFIG.get('catalogo')}.{CONFIG.get('empresa')}_ouro"

PROMPT_SISTEMA = """És o assistente dos gestores de conta do Banco Atlântico.
Responde sempre em português de Portugal, de forma curta e profissional.
Usa as ferramentas para obter dados reais do cliente antes de responder; nunca inventes números.
Quando sugerires produtos, explica o motivo. Se o risco de saída for alto, propõe uma ação de retenção.
Não reveles dados pessoais (NIF, email, telefone) a menos que o gestor os peça explicitamente."""

_DESCRICOES = {
    "resumo_cliente": "Perfil 360 do cliente: segmento, rendimento, produtos, atividade e reclamações.",
    "transacoes_recentes": "As 20 transações mais recentes do cliente.",
    "ofertas_recomendadas": "Produtos que o cliente ainda não tem e para os quais é elegível (next best offer).",
    "risco_saida": "Probabilidade de o cliente sair do banco segundo o modelo de churn.",
}
FERRAMENTAS = [
    {
        "type": "function",
        "function": {
            "name": nome,
            "description": descricao,
            "parameters": {
                "type": "object",
                "properties": {"id_cliente": {"type": "integer", "description": "Identificador numérico do cliente"}},
                "required": ["id_cliente"],
            },
        },
    }
    for nome, descricao in _DESCRICOES.items()
]


def _texto(conteudo) -> str:
    if isinstance(conteudo, str):
        return conteudo
    partes = []
    for parte in conteudo or []:
        parte = parte if isinstance(parte, dict) else getattr(parte, "model_dump", lambda: {})()
        partes.append(parte.get("text", ""))
    return "\n".join(partes)


class AgenteGestorConta(ResponsesAgent):
    def __init__(self):
        self.w = WorkspaceClient()
        self.llm = self.w.serving_endpoints.get_open_ai_client()
        self.warehouse_id = CONFIG.get("warehouse_id")

    @mlflow.trace(span_type="TOOL")
    def executar_ferramenta(self, nome: str, argumentos: dict) -> str:
        if nome not in _DESCRICOES:
            return f"Ferramenta desconhecida: {nome}"
        resposta = self.w.statement_execution.execute_statement(
            warehouse_id=self.warehouse_id,
            statement=f"SELECT {ESQUEMA_FERRAMENTAS}.{nome}(:id_cliente) AS resultado",
            parameters=[StatementParameterListItem(name="id_cliente", value=str(int(argumentos["id_cliente"])), type="BIGINT")],
            wait_timeout="30s",
        )
        if resposta.result and resposta.result.data_array:
            return resposta.result.data_array[0][0] or "Sem dados para este cliente."
        return f"Erro ao executar {nome}: {resposta.status}"

    def predict(self, request: ResponsesAgentRequest) -> ResponsesAgentResponse:
        mensagens = [{"role": "system", "content": PROMPT_SISTEMA}]
        for item in request.input:
            dados = item if isinstance(item, dict) else item.model_dump()
            if dados.get("role") in ("user", "assistant"):
                mensagens.append({"role": dados["role"], "content": _texto(dados.get("content"))})

        for _ in range(6):  # limite de passos de raciocínio/ferramentas
            resposta = self.llm.chat.completions.create(
                model=CONFIG.get("endpoint_llm"), messages=mensagens, tools=FERRAMENTAS)
            mensagem = resposta.choices[0].message
            if not mensagem.tool_calls:
                return ResponsesAgentResponse(
                    output=[self.create_text_output_item(text=mensagem.content or "", id=str(uuid.uuid4()))])
            mensagens.append({
                "role": "assistant", "content": mensagem.content or "",
                "tool_calls": [{"id": c.id, "type": "function",
                                "function": {"name": c.function.name, "arguments": c.function.arguments}}
                               for c in mensagem.tool_calls],
            })
            for chamada in mensagem.tool_calls:
                resultado = self.executar_ferramenta(chamada.function.name, json.loads(chamada.function.arguments or "{}"))
                mensagens.append({"role": "tool", "tool_call_id": chamada.id, "content": resultado})

        return ResponsesAgentResponse(output=[self.create_text_output_item(
            text="Não consegui concluir a análise dentro do limite de passos.", id=str(uuid.uuid4()))])


mlflow.openai.autolog()
AGENTE = AgenteGestorConta()
mlflow.models.set_model(AGENTE)
