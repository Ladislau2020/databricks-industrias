# Metalomecânica Vulcano 🏭

**Indústria:** Manufatura · **Subvertical:** Manufacturing · **Fontes:** Business Central (ERP) + fábrica gerada no Databricks
**Catálogo:** `manufatura_dev` (dev) / `manufatura` (prod)

Fábrica fictícia de componentes metálicos com 13 máquinas em 3 linhas (corte laser, quinagem, soldadura,
maquinação CNC, pintura). Junta **dados OT** (sensores, produção, manutenção) com **dados IT** (clientes, artigos
e faturas do Business Central).

## Arquitetura

```mermaid
flowchart LR
  BC[(Business Central<br/>API v2.0)] -->|fonte_erp=bc<br/>via túnel| E[obter_erp]
  S[erp sintético] -->|fonte_erp=sintetico| E
  E --> L[(landing/erp)]
  F1[01/02 fábrica<br/>IoT · produção · avarias] --> L2[(landing)]
  L & L2 -->|Auto Loader| B[bronze]
  B --> P[prata<br/>leituras · producao · avarias<br/>clientes_erp · artigos SCD2 · faturas]
  P --> O[ouro<br/>telemetria_horaria · dataset_manutencao<br/>oee_diario · indicadores_manutencao<br/>vendas_diarias_artigo · producao_vs_vendas]
  O --> M[ml<br/>modelo_avaria_24h · risco_avaria]
```

## Casos de uso cobertos

| Caso de uso (Outcome Map) | Onde |
|---|---|
| Predictive Maintenance | `ouro.dataset_manutencao` → `ml/01_treinar_manutencao.py` → `ml.risco_avaria`; MTBF/MTTR em `ouro.indicadores_manutencao` |
| Production Monitoring | `ouro.oee_diario` (disponibilidade, desempenho, qualidade) |
| Energy Use Monitoring (parcial) | `ouro.telemetria_horaria.consumo_medio_kw` |
| Financial Analytics & Reporting (parcial) | `ouro.vendas_diarias_artigo`, `ouro.producao_vs_vendas` (IT + OT) |
| (extra) Histórico de preços | `prata.artigos` (SCD tipo 2 dos preços do ERP) |

## Como correr

```powershell
cd industrias/manufatura/metalomecanica_vulcano
databricks bundle deploy -t dev
databricks bundle run carga_inicial -t dev
```

Por omissão usa o **ERP sintético**. Para ler o teu Business Central:

1. No BC, criar a empresa e os dados com `fontes/business_central/scripts` (ver `docs/business_central.md`).
2. Expor o BC com o túnel e criar o secret scope `business_central`.
3. `databricks bundle deploy -t dev --var="fonte_erp=bc"` (ou mudar o parâmetro `fonte_erp` no job).

Ative o agendamento de `dados_incrementais` (30 em 30 minutos) e, no PC, o agendamento
`fontes/business_central/scripts/03_agendar.ps1` para o BC também gerar encomendas novas.

## Próximas evoluções (backlog)

- [ ] Streaming contínuo da telemetria (pipeline `continuous: true`) e alertas SQL quando `alerta = true`
- [ ] Deteção de anomalias não supervisionada (Isolation Forest) por tipo de máquina
- [ ] Agente de IA "técnico de manutenção" com RAG sobre manuais (Vector Search)
- [ ] Gémeo digital da linha e simulação de capacidade
