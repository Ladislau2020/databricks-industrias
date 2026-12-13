# Gestora Meridiano

> **Estado:** esqueleto. A estrutura e o backlog estão definidos; o código ainda não foi criado.

**Indústria:** Serviços Financeiros · **Subvertical:** Capital Markets – Buy Side · **Fonte de dados:** gerada no Databricks
**Catálogo:** `servicos_financeiros_dev` (dev) / `servicos_financeiros` (prod) · **Esquemas:** `gestora_meridiano_{bronze,prata,ouro,ml}`

## Como começar este projeto

```powershell
.\ferramentas\nova_empresa.ps1 -Empresa gestora_meridiano -Industria servicos_financeiros -Nome "Gestora Meridiano"
```

O script copia o modelo de `modelos/empresa` para esta pasta (bundle, jobs, pipeline, notebooks de dados
iniciais e incrementais). Depois:

1. Criar o gerador do domínio em `bibliotecas/gerador/src/gerador_dados/dominios/gestora_meridiano.py`
   (copiar `modelo.py` e definir as entidades e os sinais escondidos).
2. Escolher 3 a 5 casos de uso do backlog abaixo e escrever a pipeline (bronze → prata → ouro).
3. Atualizar o estado dos casos de uso em `catalogo/casos_de_uso.csv` e `estado` em `catalogo/empresas.json`.

## Backlog de casos de uso (41)

### Drive Growth

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Alpha Generation & Research | Alternative Data Integration | backlog |
| Alpha Generation & Research | Sentiment & News Analytics | backlog |
| Alpha Generation & Research | Predictive Alpha Models | backlog |
| Alpha Generation & Research | Research Automation | backlog |
| Portfolio Construction | Factors & Risk Models | backlog |
| Portfolio Construction | Portfolio Optimization | backlog |
| Portfolio Construction | Rebalancing Automation | backlog |
| Portfolio Construction | Tax-Loss Harvesting | backlog |
| Trading & Execution | Smart Order Routing | backlog |
| Trading & Execution | TCA & Execution Analytics | backlog |
| Trading & Execution | Best Execution Monitoring | backlog |
| Private Markets | Investment Committee Memo | backlog |
| Private Markets | Deal Sourcing & Screening | backlog |
| Private Markets | Due Diligence Automation | backlog |
| Private Markets | Portfolio Company Monitoring | backlog |
| Client & Distribution | Investor Analytics & Segmentation | backlog |
| Client & Distribution | Personalized Reporting | backlog |
| Client & Distribution | Client Portal Intelligence | backlog |

### Protect the Firm

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Risk management | Portfolio Risk Analytics | backlog |
| Risk management | Stress Testing & Scenario Analysis | backlog |
| Risk management | Concentration & Liquidity Risk | backlog |
| Risk management | Collateral Optimization | backlog |
| Compliance & regulatory | AML Intelligence | backlog |
| Compliance & regulatory | Trade Surveillance & Best Execution | backlog |
| Compliance & regulatory | Investor Suitability & KYC | backlog |
| Compliance & regulatory | Regulatory Reporting Automation | backlog |
| Cyber security | UEBA & Threat Hunting | backlog |
| Cyber security | Data Loss Prevention | backlog |
| Cyber security | Third-Party Risk Monitoring | backlog |

### Operate More Efficiently

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Fund Operations | NAV Calculation Automation | backlog |
| Fund Operations | Reconciliation & Breaks | backlog |
| Fund Operations | Fund Accounting Automation | backlog |
| Treasury & finance | FP&A Automation | backlog |
| Treasury & finance | Management Reporting Copilots | backlog |
| Treasury & finance | Cash Management & Forecasting | backlog |
| Middle office | Performance Attribution | backlog |
| Middle office | Fee Calculation & Billing | backlog |
| Middle office | Capital Call & Distribution Automation | backlog |

### Investor Relations

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Investor Relations | Investor Reporting Automation | backlog |
| Investor Relations | Communication & Portal Analytics | backlog |
| Investor Relations | Subscription & Redemption Processing | backlog |
