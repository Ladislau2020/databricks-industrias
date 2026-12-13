# Corretora Tejo

> **Estado:** esqueleto. A estrutura e o backlog estão definidos; o código ainda não foi criado.

**Indústria:** Serviços Financeiros · **Subvertical:** Capital Markets – Sell Side · **Fonte de dados:** gerada no Databricks
**Catálogo:** `servicos_financeiros_dev` (dev) / `servicos_financeiros` (prod) · **Esquemas:** `corretora_tejo_{bronze,prata,ouro,ml}`

## Como começar este projeto

```powershell
.\ferramentas\nova_empresa.ps1 -Empresa corretora_tejo -Industria servicos_financeiros -Nome "Corretora Tejo"
```

O script copia o modelo de `modelos/empresa` para esta pasta (bundle, jobs, pipeline, notebooks de dados
iniciais e incrementais). Depois:

1. Criar o gerador do domínio em `bibliotecas/gerador/src/gerador_dados/dominios/corretora_tejo.py`
   (copiar `modelo.py` e definir as entidades e os sinais escondidos).
2. Escolher 3 a 5 casos de uso do backlog abaixo e escrever a pipeline (bronze → prata → ouro).
3. Atualizar o estado dos casos de uso em `catalogo/casos_de_uso.csv` e `estado` em `catalogo/empresas.json`.

## Backlog de casos de uso (39)

### Drive Growth

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Global markets sales & trading (FICC & equity) | Pricing & Spread Optimization | backlog |
| Global markets sales & trading (FICC & equity) | Inventory & Balance Sheet Analytics | backlog |
| Global markets sales & trading (FICC & equity) | Wallet Share & Flow Analytics | backlog |
| Global markets sales & trading (FICC & equity) | TCA & Execution Analytics | backlog |
| Global markets sales & trading (FICC & equity) | Algo & Smart Routing | backlog |
| Investment banking (Advisory, ECM/DCM) | Deal Screening & Comps | backlog |
| Investment banking (Advisory, ECM/DCM) | Pitchbook Generation | backlog |
| Investment banking (Advisory, ECM/DCM) | Covenant & Prospectus Intelligence | backlog |
| Research | Research Augmentation | backlog |
| Research | Auto-Generated Research & Commentary | backlog |
| Research | Alt-Data Research Signals | backlog |
| Prime brokerage | Client Analytics & Targeting | backlog |
| Prime brokerage | Margin & Collateral Optimization | backlog |
| Prime brokerage | Capital Introduction Matching | backlog |
| Structured products & finance | Structuring & Payoff Design | backlog |
| Structured products & finance | Client Flow & Idea Analytics | backlog |
| Structured products & finance | Pricing & Risk Analytics | backlog |

### Protect the Firm

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Risk management | Market & Credit Risk | backlog |
| Risk management | Stress Testing & VaR | backlog |
| Risk management | Counterparty Risk Monitoring | backlog |
| Compliance & regulatory | KYC/AML Intelligence | backlog |
| Compliance & regulatory | Trade Surveillance | backlog |
| Compliance & regulatory | Conduct Monitoring | backlog |
| Cyber security | UEBA & Threat Hunting | backlog |
| Cyber security | Network Anomaly Detection | backlog |
| Cyber security | Phishing Defense | backlog |

### Operate More Efficiently

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Operations | Trade Lifecycle Automation | backlog |
| Operations | Reconciliation & Breaks | backlog |
| Middle office | Settlement Automation | backlog |
| Middle office | Corporate Actions Processing | backlog |
| Middle office | Client Reporting | backlog |
| Treasury & finance | FP&A Automation | backlog |
| Treasury & finance | Management Reporting Copilots | backlog |
| Treasury & finance | Regulatory Reporting | backlog |

### Marketing

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Marketing | Research Distribution Analytics | backlog |
| Marketing | Thought Leadership Analytics | backlog |
| Marketing | Event Intelligence | backlog |
| Marketing | Wallet Share Intelligence | backlog |
| Marketing | Content Approval Workflows | backlog |
