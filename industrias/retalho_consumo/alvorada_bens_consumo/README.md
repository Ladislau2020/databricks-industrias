# Alvorada Bens de Consumo

> **Estado:** esqueleto. A estrutura e o backlog estão definidos; o código ainda não foi criado.

**Indústria:** Retalho, Bens de Consumo e Viagens · **Subvertical:** Consumer Goods · **Fonte de dados:** Business Central (ERP) + dados gerados no Databricks
**Catálogo:** `retalho_consumo_dev` (dev) / `retalho_consumo` (prod) · **Esquemas:** `alvorada_bens_consumo_{bronze,prata,ouro,ml}`

## Como começar este projeto

```powershell
.\ferramentas\nova_empresa.ps1 -Empresa alvorada_bens_consumo -Industria retalho_consumo -Nome "Alvorada Bens de Consumo"
```

O script copia o modelo de `modelos/empresa` para esta pasta (bundle, jobs, pipeline, notebooks de dados
iniciais e incrementais). Depois:

1. Criar o gerador do domínio em `bibliotecas/gerador/src/gerador_dados/dominios/alvorada_bens_consumo.py`
   (copiar `modelo.py` e definir as entidades e os sinais escondidos).
2. Escolher 3 a 5 casos de uso do backlog abaixo e escrever a pipeline (bronze → prata → ouro).
3. Atualizar o estado dos casos de uso em `catalogo/casos_de_uso.csv` e `estado` em `catalogo/empresas.json`.

## Backlog de casos de uso (37)

### Consumer at the Center

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Unified Customer View | Customer 360 | backlog |
| Unified Customer View | Identity Resolution | backlog |
| Unified Customer View | CDP | backlog |
| Unified Customer View | Customer Lifetime Value | backlog |
| Actionable Customer Understanding | Behavioral Segmentation | backlog |
| Actionable Customer Understanding | Product Affinity | backlog |
| Actionable Customer Understanding | Market Analysis | backlog |
| Actionable Customer Understanding | New Product Enablement | backlog |
| Innovate for the Future | Intent Product Discovery | backlog |
| Innovate for the Future | Conversational Shopping | backlog |
| Innovate for the Future | Agent to Agent Transactions | backlog |
| Commerce Media Networks | Sponsored Products Placement | backlog |
| Commerce Media Networks | Incrementality Testing | backlog |
| Commerce Media Networks | Cross Platform Retail Management | backlog |

### Enable Employee Efficiency with AI

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Better Hiring, Retention & Training | Candidate Screening | backlog |
| Better Hiring, Retention & Training | Workforce Scheduling | backlog |
| Better Hiring, Retention & Training | Employee Self Service | backlog |
| Better Hiring, Retention & Training | IT Augmentation | backlog |
| Agentic AI for Day to Day | Natural Language AI/BI | backlog |
| Agentic AI for Day to Day | Automated Content Creation | backlog |
| Agentic AI for Day to Day | Internal Knowledge Agent | backlog |

### Collaborative Supply Chain

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Early Risk Detection | Real Time Disruption Detection | backlog |
| Early Risk Detection | Supplier Score and Monitoring | backlog |
| Early Risk Detection | Procurement Risk Detection | backlog |
| Smarter Demand and Inventory Decisions | Demand & Order Forecasting | backlog |
| Smarter Demand and Inventory Decisions | Inventory Optimization | backlog |
| Smarter Demand and Inventory Decisions | Out of Stocks Optimization | backlog |
| Data Sharing with Retailers | Joint Demand Planning | backlog |
| Data Sharing with Retailers | Media Measurement | backlog |
| Data Sharing with Retailers | Data Monetization | backlog |
| Data Sharing with Retailers | Category Growth | backlog |

### Profitable Volume Growth

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Balancing Margin and Volume | Dynamic Price Optimization | backlog |
| Balancing Margin and Volume | Assortment Optimization | backlog |
| Balancing Margin and Volume | Elasticity Modeling | backlog |
| Promote with Purpose | Trade Promotion | backlog |
| Promote with Purpose | Location Based Offers | backlog |
| Promote with Purpose | Post Promotion ROI Analysis | backlog |
