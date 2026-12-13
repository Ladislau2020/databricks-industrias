# MedTech Precisa

> **Estado:** esqueleto. A estrutura e o backlog estão definidos; o código ainda não foi criado.

**Indústria:** Saúde e Ciências da Vida · **Subvertical:** Life Sciences – MedTech · **Fonte de dados:** gerada no Databricks
**Catálogo:** `saude_dev` (dev) / `saude` (prod) · **Esquemas:** `medtech_precisa_{bronze,prata,ouro,ml}`

## Como começar este projeto

```powershell
.\ferramentas\nova_empresa.ps1 -Empresa medtech_precisa -Industria saude -Nome "MedTech Precisa"
```

O script copia o modelo de `modelos/empresa` para esta pasta (bundle, jobs, pipeline, notebooks de dados
iniciais e incrementais). Depois:

1. Criar o gerador do domínio em `bibliotecas/gerador/src/gerador_dados/dominios/medtech_precisa.py`
   (copiar `modelo.py` e definir as entidades e os sinais escondidos).
2. Escolher 3 a 5 casos de uso do backlog abaixo e escrever a pipeline (bronze → prata → ouro).
3. Atualizar o estado dos casos de uso em `catalogo/casos_de_uso.csv` e `estado` em `catalogo/empresas.json`.

## Backlog de casos de uso (30)

### Accelerate Product Development

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Improve Design & Development | Real-Time Product Analytics | backlog |
| Improve Design & Development | Digital Twins & Simulations | backlog |
| Improve Design & Development | Rapid Prototyping | backlog |
| Improve Design & Development | Literature Analysis & Review | backlog |
| Improve Design & Development | Automated V&V Reporting | backlog |
| Streamline Trials & Postmarket Studies | Clinical Trial Protocol Design & Site Selection | backlog |
| Streamline Trials & Postmarket Studies | Automated QA of Clinical Data | backlog |
| Streamline Trials & Postmarket Studies | Centralized Study Data Hub | backlog |
| Streamline Trials & Postmarket Studies | Postmarket Safety Surveillance | backlog |
| Innovate with Digital Surgery | AI-Powered Image Analytics | backlog |
| Innovate with Digital Surgery | Surgical Workflow Optimization | backlog |
| Innovate with Digital Surgery | Surgical Video Analysis for Robotic Platforms | backlog |
| Innovate with Digital Surgery | Automated Documentation Workflows | backlog |

### Optimize Supply Chain & Manufacturing

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Create E2E Supply Chain Visibility | Inventory Optimization | backlog |
| Create E2E Supply Chain Visibility | Demand Forecasting | backlog |
| Create E2E Supply Chain Visibility | Distribution Optimization | backlog |
| Create E2E Supply Chain Visibility | Supply Risk Visibility & Disruption Early Warning | backlog |
| Implement Smart Manufacturing | Digital Twins | backlog |
| Implement Smart Manufacturing | Overall Equipment Effectiveness & Yield Analytics | backlog |
| Implement Smart Manufacturing | Predictive Maintenance | backlog |
| Implement Smart Manufacturing | Continued Process Verification | backlog |

### Drive Revenue Growth

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Generate Evidence with Impact | Deliver Comparative Effectiveness | backlog |
| Generate Evidence with Impact | Detect Safety & Performance Signals | backlog |
| Generate Evidence with Impact | Validate Outcomes | backlog |
| Deliver Next-Best-Action | Product Analytics (eg. Segmentation Forecasting) | backlog |
| Deliver Next-Best-Action | Sales Rep/ Medical Next-Best-Action | backlog |
| Deliver Next-Best-Action | Surgeon Training & Support | backlog |
| Deliver Next-Best-Action | Recommendation Engines (B2B) & Marketing Mix Optimization | backlog |
| Personalize Patient Engagement | Connected Devices (eg., Continuous Glucose Monitoring) | backlog |
| Personalize Patient Engagement | Patient Support Services (eg., Scheduling, Chatbot) | backlog |
