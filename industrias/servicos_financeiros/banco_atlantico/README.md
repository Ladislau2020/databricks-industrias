# Banco Atlântico 🏦

**Indústria:** Serviços Financeiros · **Subvertical:** Banking & Payments · **Fonte de dados:** gerada no Databricks
**Catálogo:** `servicos_financeiros_dev` (dev) / `servicos_financeiros` (prod)

Banco de retalho fictício com ~2 000 clientes, contas, cartões, transações, contactos com o banco e pedidos de crédito.
Os dados têm **sinais escondidos** para que os modelos e as regras tenham algo real para descobrir:
clientes propensos a sair transacionam menos e reclamam mais; uma pequena fração das transações é fraude.

## Arquitetura

```mermaid
flowchart LR
  G1[01_dados_iniciais] --> L[(Volume landing<br/>JSON Lines)]
  G2[02_dados_incrementais<br/>agendado] --> L
  L -->|Auto Loader| B[bronze<br/>6 tabelas]
  B -->|AUTO CDC SCD2/SCD1<br/>expectativas| P[prata<br/>clientes · contas · transacoes<br/>interacoes · pedidos_credito]
  P --> O[ouro<br/>kpi_diario · perfil_cliente<br/>alertas_fraude · gastos_mensais · funil_credito]
  O --> ML[ml<br/>modelo_churn · previsoes_churn]
  O --> F[Funções UC<br/>ferramentas]
  ML --> F
  F --> A[Agente gestor de conta<br/>Model Serving + Review App]
  O --> D[Dashboards · Genie]
```

## Casos de uso cobertos

| Caso de uso (Outcome Map) | Onde |
|---|---|
| Churn prediction/retention | `ouro.perfil_cliente` → `ml/01_treinar_churn.py` → `ml.previsoes_churn` |
| Next best offer/action | função `ofertas_recomendadas` + agente |
| Personalized experiences | `ouro.perfil_cliente` (Cliente 360), função `resumo_cliente` |
| Fraud monitoring and case handling | `ouro.alertas_fraude` (regras) + rótulo `fraude_confirmada` para treinar modelos |
| Underwriting optimization | `prata.pedidos_credito`, `ouro.funil_credito` |
| Knowledge support for agents | agente `agentes/agente.py` para os gestores de conta |
| (extra) Análise de reclamações com IA | `analises/consultas.sql` (`ai_analyze_sentiment`, `ai_classify`) |

## Como correr

```powershell
cd industrias/servicos_financeiros/banco_atlantico
databricks bundle deploy -t dev
databricks bundle run carga_inicial -t dev          # ~10-15 min na primeira vez
databricks bundle run agente_gestor_conta -t dev    # regista o agente (implementar=nao por omissão)
```

Depois, no workspace, **ative o agendamento** do job `dados_incrementais` (de hora a hora) e veja:

* novas linhas em `prata.transacoes` e versões novas em `prata.clientes` (SCD tipo 2);
* o histórico de execuções da pipeline e as métricas das expectativas de qualidade;
* `ml.previsoes_churn_historico` a crescer a cada execução.

## Conceitos praticados

Auto Loader · Lakeflow Declarative Pipelines · expectativas · AUTO CDC (SCD1/SCD2) · atualizações parciais ·
features point-in-time · MLflow + registo no Unity Catalog com aliases campeão/desafiante · batch scoring ·
funções UC como ferramentas · MLflow ResponsesAgent + Tracing · Agent Framework · funções de IA em SQL ·
time travel · máscaras de colunas.

## Próximas evoluções (backlog)

- [ ] Modelo de fraude supervisionado (com `fraude_confirmada`) e Feature Engineering in UC com lookups online
- [ ] Dashboard AI/BI (`.lvdash.json`) no bundle e espaço Genie com as instruções de `genie/`
- [ ] Avaliação do agente com `mlflow.genai.evaluate` e conjuntos de avaliação
- [ ] Vector Search sobre as interações para pesquisa semântica de reclamações
