# Seguros Horizonte

> **Estado:** esqueleto. A estrutura e o backlog estão definidos; o código ainda não foi criado.

**Indústria:** Serviços Financeiros · **Subvertical:** Insurance · **Fonte de dados:** gerada no Databricks
**Catálogo:** `servicos_financeiros_dev` (dev) / `servicos_financeiros` (prod) · **Esquemas:** `seguros_horizonte_{bronze,prata,ouro,ml}`

## Como começar este projeto

```powershell
.\ferramentas\nova_empresa.ps1 -Empresa seguros_horizonte -Industria servicos_financeiros -Nome "Seguros Horizonte"
```

O script copia o modelo de `modelos/empresa` para esta pasta (bundle, jobs, pipeline, notebooks de dados
iniciais e incrementais). Depois:

1. Criar o gerador do domínio em `bibliotecas/gerador/src/gerador_dados/dominios/seguros_horizonte.py`
   (copiar `modelo.py` e definir as entidades e os sinais escondidos).
2. Escolher 3 a 5 casos de uso do backlog abaixo e escrever a pipeline (bronze → prata → ouro).
3. Atualizar o estado dos casos de uso em `catalogo/casos_de_uso.csv` e `estado` em `catalogo/empresas.json`.

## Backlog de casos de uso (44)

### Drive Growth

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Distribution Optimization | Distribution Platform Accelerator | backlog |
| Distribution Optimization | Producer Analysis | backlog |
| Distribution Optimization | Client New / Loss Business | backlog |
| Distribution Optimization | Carrier Market Analysis | backlog |
| Underwriting & Actuarial | Policy / Exposure Intelligence | backlog |
| Underwriting & Actuarial | Smart Underwriting Triage | backlog |
| Underwriting & Actuarial | Reporting | backlog |
| Hyper Personalization & Lead Management | Customer Segmentation | backlog |
| Hyper Personalization & Lead Management | Prospecting & Campaigns | backlog |
| Hyper Personalization & Lead Management | Cross-sell & Upsell | backlog |
| Hyper Personalization & Lead Management | Next Best Action | backlog |
| Product Innovation | Product Development Lifecycle | backlog |
| Product Innovation | Pricing through Analytics | backlog |
| Product Innovation | Dynamic Feedback Loop | backlog |
| Product Innovation | Filing Automation | backlog |

### Protect the Firm

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Claims & Fraud Prevention | Claims Ingestion | backlog |
| Claims & Fraud Prevention | Smart Claims Triage | backlog |
| Claims & Fraud Prevention | Claims Analytics | backlog |
| Claims & Fraud Prevention | Fraud Models | backlog |
| Claims & Fraud Prevention | Frequency / Severity of Losses | backlog |
| Regulatory Compliance | Data Protection and Privacy | backlog |
| Regulatory Compliance | Risk Management and Reporting | backlog |
| Regulatory Compliance | Customer Protection and Transparency | backlog |
| Regulatory Compliance | Regulatory Engagement and Updates | backlog |
| Risk Management | Regulatory Risk Data Management | backlog |
| Risk Management | Integrated Risk and Finance | backlog |
| Risk Management | Risk Modeling & Analytics | backlog |
| Risk Management | Risk & Capital Planning (LDTI/IFRS 17) | backlog |
| Cybersecurity | User & Entity Behavior | backlog |
| Cybersecurity | Threat Hunting & Advanced Detection | backlog |
| Cybersecurity | Network Analysis & Inventory | backlog |
| Cybersecurity | Phishing & Email Security | backlog |
| Cybersecurity | SIEM Augmentation | backlog |

### Operate More Efficiently

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| CFO & FP&A | Financial Projections & Reporting | backlog |
| CFO & FP&A | Operational Dashboarding | backlog |
| CFO & FP&A | Performance Reporting and Analysis | backlog |
| CFO & FP&A | Expense and Cost Management | backlog |
| Back / Middle Office Automation | Intelligent Document Processing | backlog |
| Back / Middle Office Automation | Customer Onboarding | backlog |
| Back / Middle Office Automation | Workforce Analytics | backlog |
| Channel Optimization | Branch Network Optimization | backlog |
| Channel Optimization | Compliant Management | backlog |
| Channel Optimization | Intelligent IVR / Chatbots | backlog |
| Channel Optimization | Contact Center AI | backlog |
