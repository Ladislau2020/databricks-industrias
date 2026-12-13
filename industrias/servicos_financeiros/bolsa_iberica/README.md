# Bolsa Ibérica Digital

> **Estado:** esqueleto. A estrutura e o backlog estão definidos; o código ainda não foi criado.

**Indústria:** Serviços Financeiros · **Subvertical:** Capital Markets – Exchanges · **Fonte de dados:** gerada no Databricks
**Catálogo:** `servicos_financeiros_dev` (dev) / `servicos_financeiros` (prod) · **Esquemas:** `bolsa_iberica_{bronze,prata,ouro,ml}`

## Como começar este projeto

```powershell
.\ferramentas\nova_empresa.ps1 -Empresa bolsa_iberica -Industria servicos_financeiros -Nome "Bolsa Ibérica Digital"
```

O script copia o modelo de `modelos/empresa` para esta pasta (bundle, jobs, pipeline, notebooks de dados
iniciais e incrementais). Depois:

1. Criar o gerador do domínio em `bibliotecas/gerador/src/gerador_dados/dominios/bolsa_iberica.py`
   (copiar `modelo.py` e definir as entidades e os sinais escondidos).
2. Escolher 3 a 5 casos de uso do backlog abaixo e escrever a pipeline (bronze → prata → ouro).
3. Atualizar o estado dos casos de uso em `catalogo/casos_de_uso.csv` e `estado` em `catalogo/empresas.json`.

## Backlog de casos de uso (32)

### Drive Growth

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| New revenue streams | Execution Quality Analytics Products | backlog |
| New revenue streams | Liquidity Heatmaps & Flow Diagnostics for Members | backlog |
| New revenue streams | TCA & Microstructure Analytics as a Service | backlog |
| Listings & participant acquisition | Issuer Analytics & Benchmark Services | backlog |
| Listings & participant acquisition | Market Quality Metrics to Attract Liquidity | backlog |
| Listings & participant acquisition | Dynamic Fee/Rebate Optimization | backlog |
| Market making & liquidity services | Liquidity Provider Incentive Design | backlog |
| Market making & liquidity services | Order Flow Prediction & Market Depth Analysis | backlog |
| Market making & liquidity services | Smart Market Making Programs | backlog |

### Protect the Firm

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Market surveillance & integrity | Real-Time Manipulation Detection (Spoofing, Layering) | backlog |
| Market surveillance & integrity | Cross-Venue & Cross-Asset Surveillance | backlog |
| Market surveillance & integrity | Abusive Strategy Pattern Recognition | backlog |
| Operational resilience | Incident Detection & Response Automation | backlog |
| Operational resilience | System Health Monitoring & Predictive Maintenance | backlog |
| Operational resilience | Counterparty Risk Analytics | backlog |
| Risk management (CCP) | Stress Testing & Scenario Generation | backlog |
| Risk management (CCP) | Member Credit Risk & Position Monitoring | backlog |
| Risk management (CCP) | Counterparty Risk Analytics | backlog |

### Operate More Efficiently

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Venue operations | Latency & Performance Anomaly Detection | backlog |
| Venue operations | Capacity Planning & Load Optimization | backlog |
| Venue operations | Matching Engine Performance Monitoring | backlog |
| Clearing & settlement | Exception Handling & Break Resolution | backlog |
| Clearing & settlement | Automated Margin & Collateral Calculation | backlog |
| Clearing & settlement | Corporate Action Processing Automation | backlog |
| Infrastructure & connectivity | Co-Location & Network Optimization | backlog |
| Infrastructure & connectivity | FIX Connectivity Health & Auto-Triage | backlog |
| Infrastructure & connectivity | Data Center Efficiency & Power Management | backlog |

### Marketing

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Marketing | Member Behavior & Usage Analytics | backlog |
| Marketing | Listing Prospect Identification | backlog |
| Marketing | Market Structure Research Distribution | backlog |
| Marketing | Event & Webinar Intelligence | backlog |
| Marketing | Participant Sentiment Analysis | backlog |
