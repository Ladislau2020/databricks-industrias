# BioFarma Estrela

> **Estado:** esqueleto. A estrutura e o backlog estão definidos; o código ainda não foi criado.

**Indústria:** Saúde e Ciências da Vida · **Subvertical:** Life Sciences – BioPharma · **Fonte de dados:** gerada no Databricks
**Catálogo:** `saude_dev` (dev) / `saude` (prod) · **Esquemas:** `biofarma_estrela_{bronze,prata,ouro,ml}`

## Como começar este projeto

```powershell
.\ferramentas\nova_empresa.ps1 -Empresa biofarma_estrela -Industria saude -Nome "BioFarma Estrela"
```

O script copia o modelo de `modelos/empresa` para esta pasta (bundle, jobs, pipeline, notebooks de dados
iniciais e incrementais). Depois:

1. Criar o gerador do domínio em `bibliotecas/gerador/src/gerador_dados/dominios/biofarma_estrela.py`
   (copiar `modelo.py` e definir as entidades e os sinais escondidos).
2. Escolher 3 a 5 casos de uso do backlog abaixo e escrever a pipeline (bronze → prata → ouro).
3. Atualizar o estado dos casos de uso em `catalogo/casos_de_uso.csv` e `estado` em `catalogo/empresas.json`.

## Backlog de casos de uso (36)

### Increase R&D Productivity

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Accelerate Drug Discovery | Genetic Target Identification | backlog |
| Accelerate Drug Discovery | QSAR Modeling (Quantitative Structure Activity Relationship) | backlog |
| Accelerate Drug Discovery | Single Cell Modeling | backlog |
| Accelerate Drug Discovery | Image Classification (eg. Digital Pathology) | backlog |
| Accelerate Drug Discovery | Chromatography Insights | backlog |
| Streamline Clinical Development | Clinical Trial Protocol Design | backlog |
| Streamline Clinical Development | Clinical Trial Site Selection | backlog |
| Streamline Clinical Development | Automate QA of Clinical Data | backlog |
| Streamline Clinical Development | Modernize Clinical Data Repository | backlog |
| Streamline Clinical Development | Drug Portfolio Optimisation | backlog |
| Build a FAIR Data Platform | Knowledge Graphs for R&D | backlog |
| Build a FAIR Data Platform | Medical Image Processing & Management (Pixels for DICOM) | backlog |
| Build a FAIR Data Platform | Omics Data Management | backlog |
| Build a FAIR Data Platform | Research Assistant | backlog |
| Build a FAIR Data Platform | BioMedical Information Retrieval | backlog |

### Optimize Supply Chain & Manufacturing

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Create E2E Supply Chain Visibility | Automate Reporting (eg., OTIF) | backlog |
| Create E2E Supply Chain Visibility | Inventory Management | backlog |
| Create E2E Supply Chain Visibility | Demand Forecasting | backlog |
| Create E2E Supply Chain Visibility | Distribution Optimization | backlog |
| Implement Smart Manufacturing | Digital Twins | backlog |
| Implement Smart Manufacturing | Overall Equipment Effectiveness | backlog |
| Implement Smart Manufacturing | Predictive Maintenance | backlog |
| Implement Smart Manufacturing | Defect Detection / Yield Optimization | backlog |

### Improve Commercial Effectiveness

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Generate Real World Evidence | Data Standardization with OMOP | backlog |
| Generate Real World Evidence | Patient Cohorting & Propensity Score Matching | backlog |
| Generate Real World Evidence | HEOR acceleration | backlog |
| Generate Real World Evidence | Clinical Data Abstraction | backlog |
| Generate Real World Evidence | Pharmacovigilance (Drug Safety & Adverse Event Detection) | backlog |
| Deliver Provider Next-Best-Action | Global Customer 360 | backlog |
| Deliver Provider Next-Best-Action | Brand Analytics (e.g., Provider Segmentation, Sales Forecasting) | backlog |
| Deliver Provider Next-Best-Action | Sales Rep / Medical Science Assistant | backlog |
| Deliver Provider Next-Best-Action | Next-Best-Action Recommendations / Omni-Channel Optimization | backlog |
| Personalize Patient Engagement | Deliver Digital Health Applications (eg., Continuous Glucose Monitoring) | backlog |
| Personalize Patient Engagement | Support Patient Services (eg., Scheduling, Chatbot) | backlog |
| Personalize Patient Engagement | Automate Adherence Reminders | backlog |
| Personalize Patient Engagement | Implement Digital Patient 360 | backlog |
