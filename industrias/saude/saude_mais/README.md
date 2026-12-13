# Saúde Mais Seguradora

> **Estado:** esqueleto. A estrutura e o backlog estão definidos; o código ainda não foi criado.

**Indústria:** Saúde e Ciências da Vida · **Subvertical:** Healthcare – Payer · **Fonte de dados:** gerada no Databricks
**Catálogo:** `saude_dev` (dev) / `saude` (prod) · **Esquemas:** `saude_mais_{bronze,prata,ouro,ml}`

## Como começar este projeto

```powershell
.\ferramentas\nova_empresa.ps1 -Empresa saude_mais -Industria saude -Nome "Saúde Mais Seguradora"
```

O script copia o modelo de `modelos/empresa` para esta pasta (bundle, jobs, pipeline, notebooks de dados
iniciais e incrementais). Depois:

1. Criar o gerador do domínio em `bibliotecas/gerador/src/gerador_dados/dominios/saude_mais.py`
   (copiar `modelo.py` e definir as entidades e os sinais escondidos).
2. Escolher 3 a 5 casos de uso do backlog abaixo e escrever a pipeline (bronze → prata → ouro).
3. Atualizar o estado dos casos de uso em `catalogo/casos_de_uso.csv` e `estado` em `catalogo/empresas.json`.

## Backlog de casos de uso (32)

### Streamline Operations

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Implement Interoperability & Automate Clinical Review | Automate Clinical Data Pipelines with FHIR Resources | backlog |
| Implement Interoperability & Automate Clinical Review | Support Reporting from HL7V2s (eg., Member Hospitalizations) | backlog |
| Implement Interoperability & Automate Clinical Review | Accelerate Claim Analytics from X12 EDIs | backlog |
| Implement Interoperability & Automate Clinical Review | Identify High-Risk Patients & Support Medicare Risk Adjustment | backlog |
| Optimize Benefits & Utilization | Identify Trends to Improve Medical Loss Ratio (eg., Episode Benchmarks) | backlog |
| Optimize Benefits & Utilization | Optimize Plan Benefit Design | backlog |
| Optimize Benefits & Utilization | Automate Prior Authorization | backlog |
| Optimize Benefits & Utilization | Modernize Underwriting & Accelerate Bids | backlog |
| Improve Payment Integrity | Detect Fraud, Waste, & Abuse | backlog |
| Improve Payment Integrity | Forecast Utilization (incl. for Payment Reserves) | backlog |
| Improve Payment Integrity | Improve Claim Adjudication Accuracy | backlog |
| Improve Payment Integrity | Automate Claim Appeal Responses | backlog |

### Enhance Provider Network & Quality

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Optimize Provider Network | Analyze Price Transparency for Network Rates | backlog |
| Optimize Provider Network | Optimize Referral Patterns: 'Nearest Neighbor', Cost, & Quality Analytics | backlog |
| Optimize Provider Network | Build Tiered Network Offerings | backlog |
| Improve Quality Measures | Identify & Close Gaps in Care | backlog |
| Improve Quality Measures | Improve Medicare Star Ratings | backlog |
| Improve Quality Measures | Improve HEDIS Measures | backlog |
| Improve Quality Measures | Benchmark Providers Against Peer Cohorts | backlog |
| Support Value-Based Care | Design Optimal VBC Arrangements | backlog |
| Support Value-Based Care | Align Quality Improvements to Payments | backlog |
| Support Value-Based Care | Coordinate Care with Providers incl Attribution Models | backlog |

### Improve Member Outcomes & Experience

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Deliver Care Management | Reduce Hospital Readmissions | backlog |
| Deliver Care Management | Predict Disease Onset & Progression | backlog |
| Deliver Care Management | Identify Probability of Next Clinical Event Occurring | backlog |
| Deliver Care Management | Optimize Chronic Care Programs | backlog |
| Personalize Engagement | Deliver Digital Health Application (eg., Continuous Glucose) | backlog |
| Personalize Engagement | Support Patient Services (eg., Scheduling, Chat) | backlog |
| Personalize Engagement | Automate Adherence Reminders | backlog |
| Enroll & Retain Members | Predict Member Churn | backlog |
| Enroll & Retain Members | Support Call Center Analytics (eg., Sentiment Analysis) | backlog |
| Enroll & Retain Members | Predict Propensity to Engage with Social Determinants | backlog |
