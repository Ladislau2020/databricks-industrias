# IA generativa e agentes

## Blocos de construção no Databricks

| Bloco | Para quê | Aqui |
|---|---|---|
| **Foundation Model APIs** | LLMs servidos (pay-per-token) com API compatível com OpenAI | `endpoint_llm` do agente |
| **Funções de IA em SQL** | `ai_query`, `ai_classify`, `ai_analyze_sentiment`, `ai_extract`, `ai_summarize` | `banco_atlantico/analises/consultas.sql` |
| **Funções UC como ferramentas** | Ferramentas governadas (permissões, linhagem) que o LLM pode chamar | `agentes/01_ferramentas_uc.py` |
| **Agent Framework (MLflow ResponsesAgent)** | Código do agente, registo e implementação | `agentes/agente.py` |
| **MLflow Tracing** | Ver cada passo: prompt, chamadas a ferramentas, latência, tokens | automático (`mlflow.openai.autolog`) |
| **Review App / avaliação** | Feedback humano e LLM-as-a-judge | `agents.deploy` cria a Review App |
| **Vector Search** | RAG: pesquisa semântica sobre documentos/texto | backlog (manuais da fábrica, reclamações) |
| **Genie** | Perguntas em linguagem natural sobre tabelas | `genie/instrucoes.md` |
| **AI Gateway** | Limites, registo de pedidos, guardrails nos endpoints | configurar no endpoint do agente |

## Padrões de agentes

- **Tool calling (ReAct)**: o LLM decide que ferramenta chamar, recebe o resultado e continua (implementado).
- **RAG**: recuperar contexto relevante antes de responder.
- **Multi-agente / supervisor**: um agente distribui trabalho por agentes especialistas (ex.: Genie + RAG).
- **Determinismo onde importa**: regras de negócio (ex.: ofertas elegíveis) ficam em funções SQL testáveis;
  o LLM explica e conversa.

## Avaliar antes de pôr em produção

1. Conjunto de perguntas reais com respostas esperadas.
2. `mlflow.genai.evaluate` com *judges* (correção, segurança, uso de ferramentas).
3. Rever *traces* de casos falhados e iterar no prompt e nas ferramentas.
