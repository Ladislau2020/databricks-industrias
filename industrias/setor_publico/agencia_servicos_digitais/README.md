# Agência Nacional de Serviços Digitais

> **Estado:** esqueleto. A estrutura e o backlog estão definidos; o código ainda não foi criado.

**Indústria:** Setor Público · **Subvertical:** Federal · **Fonte de dados:** gerada no Databricks
**Catálogo:** `setor_publico_dev` (dev) / `setor_publico` (prod) · **Esquemas:** `agencia_servicos_digitais_{bronze,prata,ouro,ml}`

## Como começar este projeto

```powershell
.\ferramentas\nova_empresa.ps1 -Empresa agencia_servicos_digitais -Industria setor_publico -Nome "Agência Nacional de Serviços Digitais"
```

O script copia o modelo de `modelos/empresa` para esta pasta (bundle, jobs, pipeline, notebooks de dados
iniciais e incrementais). Depois:

1. Criar o gerador do domínio em `bibliotecas/gerador/src/gerador_dados/dominios/agencia_servicos_digitais.py`
   (copiar `modelo.py` e definir as entidades e os sinais escondidos).
2. Escolher 3 a 5 casos de uso do backlog abaixo e escrever a pipeline (bronze → prata → ouro).
3. Atualizar o estado dos casos de uso em `catalogo/casos_de_uso.csv` e `estado` em `catalogo/empresas.json`.

## Backlog de casos de uso (47)

### Reinvent Public Services

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Benefit Admin. | AI-Enabled Eligibility Determination | backlog |
| Benefit Admin. | Program Performance Analysis | backlog |
| Benefit Admin. | Case Management Automation | backlog |
| Benefit Admin. | Demand Forecasting | backlog |
| Health Insights | Patient & Provider 360 | backlog |
| Health Insights | Intervention Efficacy | backlog |
| Health Insights | Health Intervention Analysis | backlog |
| Health Insights | Public Health Surveillance | backlog |
| Personalized Engagement | Citizen & Constituent 360 | backlog |
| Personalized Engagement | AI-Enabled Call Center | backlog |
| Personalized Engagement | Multi-lingual AI Chatbots | backlog |
| Personalized Engagement | Digital Accessibility | backlog |
| Smart Infra | Critical Infrastructure Monitoring | backlog |
| Smart Infra | Predictive Maintenance | backlog |
| Smart Infra | Smart Transport | backlog |
| Smart Infra | AI-enabled Utility Tracking | backlog |

### Optimize Operations

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Fraud Prevention | Smart Claims Ingestion, Analysis & Triage | backlog |
| Fraud Prevention | Fraud Detection | backlog |
| Fraud Prevention | Mission Thread & Acquisition Analytics | backlog |
| Fraud Prevention | Procurement Analysis | backlog |
| Back Office Automation | Intelligent Document Processing | backlog |
| Back Office Automation | Workforce Analytics | backlog |
| Back Office Automation | Agentic Content Summary | backlog |
| Open Data Sharing | Intra-Agency Data Sharing | backlog |
| Open Data Sharing | Industry / Government Data Sharing | backlog |
| Open Data Sharing | State and Local / Federal Data Sharing | backlog |
| Open Data Sharing | Agency / Constituent Data Sharing | backlog |
| Resource Allocation | Budget Planning | backlog |
| Resource Allocation | Financial Projections & Reporting | backlog |
| Resource Allocation | Revenue Optimization | backlog |
| Resource Allocation | Performance Reporting and Analysis | backlog |

### Strengthen Security

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Cybersecurity | National Security Intelligence | backlog |
| Cybersecurity | Threat Hunting & Advanced Detection | backlog |
| Cybersecurity | User Behavior Analysis | backlog |
| Cybersecurity | Augment SIEM | backlog |
| Physical Security | Law Enforcement Analytics | backlog |
| Physical Security | Drug Trade & Trafficking Targeting | backlog |
| Physical Security | Weather Prediction | backlog |
| Physical Security | Geospatial Analysis | backlog |
| Autonomous Systems | IoT Sensor Data Management | backlog |
| Autonomous Systems | Threat Detection & Classification | backlog |
| Autonomous Systems | Battlefield Decision Support | backlog |
| Autonomous Systems | Real-time Mission Planning Optimization | backlog |
| Regulatory Compliance | Automated Compliance Reporting | backlog |
| Regulatory Compliance | Auditing | backlog |
| Regulatory Compliance | Investment Risk Analysis | backlog |
| Regulatory Compliance | Supply Chain Analysis | backlog |
