# Energias Vale Verde

> **Estado:** esqueleto. A estrutura e o backlog estão definidos; o código ainda não foi criado.

**Indústria:** Energia e Utilities · **Subvertical:** Energy, Utilities & Mining · **Fonte de dados:** gerada no Databricks
**Catálogo:** `energia_dev` (dev) / `energia` (prod) · **Esquemas:** `energias_vale_verde_{bronze,prata,ouro,ml}`

## Como começar este projeto

```powershell
.\ferramentas\nova_empresa.ps1 -Empresa energias_vale_verde -Industria energia -Nome "Energias Vale Verde"
```

O script copia o modelo de `modelos/empresa` para esta pasta (bundle, jobs, pipeline, notebooks de dados
iniciais e incrementais). Depois:

1. Criar o gerador do domínio em `bibliotecas/gerador/src/gerador_dados/dominios/energias_vale_verde.py`
   (copiar `modelo.py` e definir as entidades e os sinais escondidos).
2. Escolher 3 a 5 casos de uso do backlog abaixo e escrever a pipeline (bronze → prata → ouro).
3. Atualizar o estado dos casos de uso em `catalogo/casos_de_uso.csv` e `estado` em `catalogo/empresas.json`.

## Backlog de casos de uso (32)

### Streamline Business Functions

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Internal Transformation | Supply Chain | backlog |
| Internal Transformation | Contracts, Legal Finance, HR, IT | backlog |
| Internal Transformation | Transaction Management | backlog |
| Internal Transformation | Risk Management | backlog |
| External Reporting | Sustainability Reporting | backlog |
| External Reporting | Regulation and Compliance | backlog |
| External Reporting | Internal and External Filings | backlog |

### Collaborate and Protect Data/IP

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Customer Experience | Customer 360, Segmentation & Analytics | backlog |
| Customer Experience | Customer Dynamic Capacity Map | backlog |
| Customer Experience | Contact Center Automation | backlog |
| Customer Experience | Customer Service Excellence | backlog |
| Security and Control | Data Sovereignty | backlog |
| Security and Control | Control Systems Security (Edge) | backlog |
| Security and Control | Marketplace / Data Providers | backlog |

### Optimize Operations

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Precision Trading | Supply and Demand Fcst | backlog |
| Precision Trading | Trading | backlog |
| Precision Trading | Risk Management | backlog |
| Precision Trading | Finance Reporting | backlog |
| Precision Trading | Operations and Logistics Mgt | backlog |
| Precision Trading | Compliance Reporting | backlog |
| Unified EPC | Digital Project Mgt & Collaboration | backlog |
| Unified EPC | Value Engineering & Simulation | backlog |
| Unified EPC | Digital Document Mgt | backlog |
| Unified EPC | HSE Incident Monitoring | backlog |
| Unified EPC | Progress Reporting (planned vs actual) | backlog |
| Unified EPC | Workforce and Suppliers Mgt | backlog |
| Prescriptive Maintenance | Location and Condition of Installed Base | backlog |
| Prescriptive Maintenance | Predictive Failure Insights | backlog |
| Prescriptive Maintenance | Optimized Maintenance Scheduling | backlog |
| Prescriptive Maintenance | Inventory / Spare Management | backlog |
| Prescriptive Maintenance | Field/Onsite Operations Assistant | backlog |
| Prescriptive Maintenance | Route Planning | backlog |
