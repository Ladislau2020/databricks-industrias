# Hospital São Rafael

> **Estado:** esqueleto. A estrutura e o backlog estão definidos; o código ainda não foi criado.

**Indústria:** Saúde e Ciências da Vida · **Subvertical:** Healthcare – Provider · **Fonte de dados:** gerada no Databricks
**Catálogo:** `saude_dev` (dev) / `saude` (prod) · **Esquemas:** `hospital_sao_rafael_{bronze,prata,ouro,ml}`

## Como começar este projeto

```powershell
.\ferramentas\nova_empresa.ps1 -Empresa hospital_sao_rafael -Industria saude -Nome "Hospital São Rafael"
```

O script copia o modelo de `modelos/empresa` para esta pasta (bundle, jobs, pipeline, notebooks de dados
iniciais e incrementais). Depois:

1. Criar o gerador do domínio em `bibliotecas/gerador/src/gerador_dados/dominios/hospital_sao_rafael.py`
   (copiar `modelo.py` e definir as entidades e os sinais escondidos).
2. Escolher 3 a 5 casos de uso do backlog abaixo e escrever a pipeline (bronze → prata → ouro).
3. Atualizar o estado dos casos de uso em `catalogo/casos_de_uso.csv` e `estado` em `catalogo/empresas.json`.

## Backlog de casos de uso (30)

### Streamline Operations

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Implement Interoperability | Automate Clinical Data Pipelines with FHIR Resources | backlog |
| Implement Interoperability | Support Reporting from HL7V2s (eg., NEDOCS for ED Wait Times) | backlog |
| Implement Interoperability | Accelerate Claim Analytics from X12 EDIs | backlog |
| Implement Interoperability | Support DICOM for Medical Images | backlog |
| Optimize Care Delivery Operations | Forecast Hospital Utilization | backlog |
| Optimize Care Delivery Operations | Predict Patient Throughput and Length of Stay (eg., for ICU Capacity) | backlog |
| Optimize Care Delivery Operations | Optimize Scheduling | backlog |
| Optimize Care Delivery Operations | Design Chronic Care Pathways | backlog |
| Accelerate Revenue Cycle | Improve Medical Coding Accuracy | backlog |
| Accelerate Revenue Cycle | Automate Claim Denial Appeals | backlog |
| Accelerate Revenue Cycle | Accelerate Accounts Receivable Follow-Ups | backlog |
| Accelerate Revenue Cycle | Trend Expected Payments and Volume | backlog |

### Enhance Quality

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Automate Clinical Data Abstraction | Automate Data Curation for Patient Registries & Research | backlog |
| Automate Clinical Data Abstraction | Summarize Clinical Notes for Transitions of Care | backlog |
| Automate Clinical Data Abstraction | De-Identify Unstructured Data | backlog |
| Improve Quality Measures | Identify & Close Gaps in Care | backlog |
| Improve Quality Measures | Measure & Improve Quality Scores (eCQM, AHRQ) | backlog |
| Improve Quality Measures | Improve Quality with External Patient Insights (Data at the Point of Care, Health Plan Data, etc) | backlog |
| Coordinate & Deliver Value Based Care | Optimize Referral Patterns with 'Nearest Neighbor', Cost, & Quality Analytics | backlog |
| Coordinate & Deliver Value Based Care | Design Optimal VBC Arrangements & Adjudicate Outcomes | backlog |

### Improve Patient Outcomes & Experience

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Deliver Population Health | Reduce Hospital Readmissions & Avoidable ER Visits | backlog |
| Deliver Population Health | Predict Disease Onset & Progression | backlog |
| Deliver Population Health | Identify Probability of Next Clinical Event Occurring | backlog |
| Deliver Population Health | Support Polygenic Risk Scoring | backlog |
| Personalize Engagement | Deliver Digital Health Application (eg., Continuous Glucose) | backlog |
| Personalize Engagement | Support Patient Services (eg., Scheduling, Chat) | backlog |
| Personalize Engagement | Automate Adherence Reminders | backlog |
| Acquire & Retain Patients | Support Call Center Analytics (eg., Sentiment Analysis) | backlog |
| Acquire & Retain Patients | Predict Propensity to Engage with Social Determinants | backlog |
| Acquire & Retain Patients | Reduce Network Leakage | backlog |
