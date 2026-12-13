# TelcoLuso

> **Estado:** esqueleto. A estrutura e o backlog estão definidos; o código ainda não foi criado.

**Indústria:** Comunicações, Media e Entretenimento · **Subvertical:** Telecom · **Fonte de dados:** gerada no Databricks
**Catálogo:** `comunicacoes_media_dev` (dev) / `comunicacoes_media` (prod) · **Esquemas:** `telcoluso_{bronze,prata,ouro,ml}`

## Como começar este projeto

```powershell
.\ferramentas\nova_empresa.ps1 -Empresa telcoluso -Industria comunicacoes_media -Nome "TelcoLuso"
```

O script copia o modelo de `modelos/empresa` para esta pasta (bundle, jobs, pipeline, notebooks de dados
iniciais e incrementais). Depois:

1. Criar o gerador do domínio em `bibliotecas/gerador/src/gerador_dados/dominios/telcoluso.py`
   (copiar `modelo.py` e definir as entidades e os sinais escondidos).
2. Escolher 3 a 5 casos de uso do backlog abaixo e escrever a pipeline (bronze → prata → ouro).
3. Atualizar o estado dos casos de uso em `catalogo/casos_de_uso.csv` e `estado` em `catalogo/empresas.json`.

## Backlog de casos de uso (45)

### Enhance CX to Grow Revenue

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Consumer Customer Experience | Churn Prediction and Retention | backlog |
| Consumer Customer Experience | Issue Analysis & First point resolution | backlog |
| Consumer Customer Experience | Hyper Personalized Next Best Offers (B2b & B2C) | backlog |
| Consumer Customer Experience | Data Monetization | backlog |
| Consumer Customer Experience | Call Center transcript analysis - real time | backlog |
| Consumer Customer Experience | Customer Onboarding | backlog |
| Consumer Customer Experience | Contract Buyout | backlog |
| Consumer Customer Experience | Proactive Outage Updates | backlog |
| SMB/Enterprise Experience | Pricing/quoting of new connections | backlog |
| SMB/Enterprise Experience | Processing of Moves, Adds and Changes | backlog |
| SMB/Enterprise Experience | Order tracking | backlog |
| SMB/Enterprise Experience | Proactive Offers for SMB customers | backlog |
| SMB/Enterprise Experience | Billing audits | backlog |
| SMB/Enterprise Experience | Revenue Assurance & Leakage detection | backlog |
| SMB/Enterprise Experience | Network capacity tracking with proactive offer | backlog |
| SMB/Enterprise Experience | Wholesale to Retail fiber switching | backlog |
| Service Delivery | Order entry & Validation | backlog |
| Service Delivery | Service Activation | backlog |
| Service Delivery | Zero touch Provisioning | backlog |
| Service Delivery | Service Assurance | backlog |
| Service Delivery | Inventory & Asset Visibility | backlog |
| Service Delivery | Order to Cash Optimization | backlog |
| Data Monetization | Identity Verification - Social Media & Banking | backlog |
| Data Monetization | Data Products - Retail, Tourist Organizations, Banking | backlog |
| Data Monetization | Managed Network Reports | backlog |
| Data Monetization | Network Slicing | backlog |

### Optimize & Automate Operations

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Autonomous Network Operations | Network Monitoring, anomaly detection & Triage | backlog |
| Autonomous Network Operations | Predictive & proactive maintenance/fault detection | backlog |
| Autonomous Network Operations | Energy Efficiency Optimization | backlog |
| Autonomous Network Operations | demand & Traffic forecasting | backlog |
| Autonomous Network Operations | SLA/managed network reporting | backlog |
| Autonomous Network Operations | Network Slicing | backlog |
| Autonomous Network Operations | AI driven fiber footprint migration | backlog |
| Field Operations | Pre-Visit Insights | backlog |
| Field Operations | Dynamic tech scheduling & dispatch optimization | backlog |
| Field Operations | Repair & Maintenance summaries | backlog |
| Field Operations | Voice/video updates following site visit | backlog |

### Reduce Fraud & Risk

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Fraud Prevention | Real-time fraud detection and SIM swap prevention | backlog |
| Fraud Prevention | Subscription & Identity Fraud blocking | backlog |
| Regulatory Compliance | Data Privacy Compliance | backlog |
| Regulatory Compliance | GDPR/CCPA Compliance | backlog |
| Regulatory Compliance | Anti-Money Laundering (AML) and Know Your Customer (KYC) | backlog |
| Regulatory Compliance | Employee Offboarding | backlog |
| Cybersecurity | Advanced Threat Intelligence | backlog |
| Cybersecurity | IoT Security Monitoring | backlog |
