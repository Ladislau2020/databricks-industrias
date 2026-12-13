# Índice Lusitano Dados

> **Estado:** esqueleto. A estrutura e o backlog estão definidos; o código ainda não foi criado.

**Indústria:** Serviços Financeiros · **Subvertical:** Capital Markets – Data & Analytic Providers · **Fonte de dados:** gerada no Databricks
**Catálogo:** `servicos_financeiros_dev` (dev) / `servicos_financeiros` (prod) · **Esquemas:** `indice_lusitano_{bronze,prata,ouro,ml}`

## Como começar este projeto

```powershell
.\ferramentas\nova_empresa.ps1 -Empresa indice_lusitano -Industria servicos_financeiros -Nome "Índice Lusitano Dados"
```

O script copia o modelo de `modelos/empresa` para esta pasta (bundle, jobs, pipeline, notebooks de dados
iniciais e incrementais). Depois:

1. Criar o gerador do domínio em `bibliotecas/gerador/src/gerador_dados/dominios/indice_lusitano.py`
   (copiar `modelo.py` e definir as entidades e os sinais escondidos).
2. Escolher 3 a 5 casos de uso do backlog abaixo e escrever a pipeline (bronze → prata → ouro).
3. Atualizar o estado dos casos de uso em `catalogo/casos_de_uso.csv` e `estado` em `catalogo/empresas.json`.

## Backlog de casos de uso (32)

### Drive Growth

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Analytics products & services | AI-Enhanced Sentiment & Event Signals | backlog |
| Analytics products & services | Factor Construction & Alternative Data Packages | backlog |
| Analytics products & services | Custom Index & Benchmark Creation | backlog |
| Platform & workflow tools | Natural Language Copilots in Terminals | backlog |
| Platform & workflow tools | Embedded Risk & Portfolio Analytics | backlog |
| Platform & workflow tools | AI-Driven Research & Insight Automation | backlog |
| Derived datasets & intelligence | Forecasting (Volatility, Fundamentals, Macro) | backlog |
| Derived datasets & intelligence | ESG Scoring & Climate Risk Analytics | backlog |
| Derived datasets & intelligence | Liquidity & Market Microstructure Signals | backlog |

### Protect the Firm

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Data quality & governance | Entity Resolution & Master Data Management | backlog |
| Data quality & governance | Data Lineage & Provenance Tracking | backlog |
| Data quality & governance | Anomaly Detection in Data Feeds | backlog |
| Compliance & licensing | Usage Monitoring & License Enforcement | backlog |
| Compliance & licensing | Data Sovereignty & Privacy Controls | backlog |
| Compliance & licensing | Audit Trail & Access Logging | backlog |
| Model risk & transparency | Model Explainability & Documentation | backlog |
| Model risk & transparency | Benchmark Methodology Validation | backlog |
| Model risk & transparency | AI Model Monitoring & Drift Detection | backlog |

### Operate More Efficiently

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Data operations | Automated Data Cleaning & Gap-Filling | backlog |
| Data operations | Multi-Source Data Reconciliation | backlog |
| Data operations | Real-Time Data Quality Checks | backlog |
| Infrastructure & delivery | Feed Latency Optimization | backlog |
| Infrastructure & delivery | Cloud-Native Data Distribution | backlog |
| Infrastructure & delivery | API Performance & Throttling Management | backlog |
| Client operations | Client Onboarding & Integration Automation | backlog |
| Client operations | Query Optimization & Performance Tuning | backlog |
| Client operations | Support Ticket Triage & Resolution | backlog |

### Marketing

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Marketing | Client Intelligence & Segmentation | backlog |
| Marketing | Product Usage Analytics | backlog |
| Marketing | Lead Scoring & Prospect Identification | backlog |
| Marketing | Thought Leadership Distribution | backlog |
| Marketing | Churn Prediction | backlog |
