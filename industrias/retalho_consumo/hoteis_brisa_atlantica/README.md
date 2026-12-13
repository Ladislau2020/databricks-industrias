# Hotéis Brisa Atlântica

> **Estado:** esqueleto. A estrutura e o backlog estão definidos; o código ainda não foi criado.

**Indústria:** Retalho, Bens de Consumo e Viagens · **Subvertical:** Travel & Hospitality · **Fonte de dados:** gerada no Databricks
**Catálogo:** `retalho_consumo_dev` (dev) / `retalho_consumo` (prod) · **Esquemas:** `hoteis_brisa_atlantica_{bronze,prata,ouro,ml}`

## Como começar este projeto

```powershell
.\ferramentas\nova_empresa.ps1 -Empresa hoteis_brisa_atlantica -Industria retalho_consumo -Nome "Hotéis Brisa Atlântica"
```

O script copia o modelo de `modelos/empresa` para esta pasta (bundle, jobs, pipeline, notebooks de dados
iniciais e incrementais). Depois:

1. Criar o gerador do domínio em `bibliotecas/gerador/src/gerador_dados/dominios/hoteis_brisa_atlantica.py`
   (copiar `modelo.py` e definir as entidades e os sinais escondidos).
2. Escolher 3 a 5 casos de uso do backlog abaixo e escrever a pipeline (bronze → prata → ouro).
3. Atualizar o estado dos casos de uso em `catalogo/casos_de_uso.csv` e `estado` em `catalogo/empresas.json`.

## Backlog de casos de uso (34)

### Agentic AI Operations

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Autonomous Disruption Response | Automated Rebooking & Accommodation | backlog |
| Autonomous Disruption Response | Proactive Weather Notifications | backlog |
| Autonomous Disruption Response | Delay/Cancellation Auto-Resolution | backlog |
| Autonomous Disruption Response | Automated Voucher/Compensation | backlog |
| Predictive Maintenance | AOG Prevention | backlog |
| Predictive Maintenance | Equipment Maintenance Optimization | backlog |
| Predictive Maintenance | Expedited Maintenance Optimization | backlog |
| Smarter Scheduling | Gate Assignment Optimization | backlog |
| Smarter Scheduling | Flight Schedule Optimization | backlog |
| Smarter Scheduling | Workforce Optimization | backlog |
| Smarter Scheduling | Window Optimization | backlog |
| Real-Time Operations View | New Product Enablement | backlog |
| Real-Time Operations View | End-End Supply Chain Visibility | backlog |
| Real-Time Operations View | Unified Operations Dashboard | backlog |
| Real-Time Operations View | Real Time Availability Insights | backlog |

### Diversified Revenue Growth

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Dynamic Pricing | AI Driven Revenue Management | backlog |
| Dynamic Pricing | Demand Based Pricing | backlog |
| Dynamic Pricing | Open Pricing | backlog |
| Intelligent Offers Management | Personalized Ancillaries Offering | backlog |
| Intelligent Offers Management | Loyalty Based Offer Customization | backlog |
| Intelligent Offers Management | Cross Sell/Upsell Optimization | backlog |
| Product and Channel Development | Omnichannel Booking Experience | backlog |
| Product and Channel Development | Partnership & Marketplace Integration | backlog |
| Product and Channel Development | Direct Booking Optimization | backlog |
| AI-Driven Booking | Conversational Booking | backlog |
| AI-Driven Booking | Intent Booking and Discovery | backlog |
| AI-Driven Booking | Voice Activated Booking | backlog |

### Consumer at the Center of Every Decision

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Hyper-Personalized Marketing | Customer 360 | backlog |
| Hyper-Personalized Marketing | Generative Content Creation | backlog |
| Hyper-Personalized Marketing | Next Best Offer | backlog |
| Hyper-Personalized Marketing | Behavioral Targeting | backlog |
| Agentic Customer Service | 24/7 AI Powered Assistant | backlog |
| Agentic Customer Service | Multi Agent Issue Resolution | backlog |
| Agentic Customer Service | Sentiment Analysis & Escalation | backlog |
