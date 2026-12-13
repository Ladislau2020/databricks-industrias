# Diário Aurora Media

> **Estado:** esqueleto. A estrutura e o backlog estão definidos; o código ainda não foi criado.

**Indústria:** Comunicações, Media e Entretenimento · **Subvertical:** Media Publishers · **Fonte de dados:** gerada no Databricks
**Catálogo:** `comunicacoes_media_dev` (dev) / `comunicacoes_media` (prod) · **Esquemas:** `diario_aurora_{bronze,prata,ouro,ml}`

## Como começar este projeto

```powershell
.\ferramentas\nova_empresa.ps1 -Empresa diario_aurora -Industria comunicacoes_media -Nome "Diário Aurora Media"
```

O script copia o modelo de `modelos/empresa` para esta pasta (bundle, jobs, pipeline, notebooks de dados
iniciais e incrementais). Depois:

1. Criar o gerador do domínio em `bibliotecas/gerador/src/gerador_dados/dominios/diario_aurora.py`
   (copiar `modelo.py` e definir as entidades e os sinais escondidos).
2. Escolher 3 a 5 casos de uso do backlog abaixo e escrever a pipeline (bronze → prata → ouro).
3. Atualizar o estado dos casos de uso em `catalogo/casos_de_uso.csv` e `estado` em `catalogo/empresas.json`.

## Backlog de casos de uso (56)

### Grow audience and engagement

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Know Your Audience | Identity and Customer 360 | backlog |
| Know Your Audience | Household & Device Graph | backlog |
| Know Your Audience | Audience Profiling | backlog |
| Know Your Audience | Audience Segmentation | backlog |
| Grow Your Audience | Campaign Planning & Optimization | backlog |
| Grow Your Audience | Media Mix Modeling | backlog |
| Grow Your Audience | Market Research & Insights | backlog |
| Grow Your Audience | Lookalike Audience Creation | backlog |
| Grow Your Audience | Subscriber Lifecycle: Churn, Win-backs | backlog |
| Grow Your Audience | Lifecycle Marketing | backlog |
| Grow Your Audience | Next Best Action | backlog |
| Audience Experience | Search & Discovery | backlog |
| Audience Experience | Content Recommendation | backlog |
| Audience Experience | Real-time Personalization | backlog |
| Audience Experience | Audience Activation | backlog |
| Audience Experience | Engagement Tracking | backlog |

### Optimize content supply chain

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Content Production | Content Planning & Investment | backlog |
| Content Production | Automated Content Metadata Generation | backlog |
| Content Production | Content Enrichment & Taxonomy | backlog |
| Content Production | Pre-visualization & Storyboarding | backlog |
| Content Production | Intelligent Content Repurposing | backlog |
| Content Production | Editorial & Writers; Room Assistant | backlog |
| Content Distribution | Content Localization & Translation | backlog |
| Content Distribution | Content Programming & Placement | backlog |
| Content Distribution | Rights & Window Management | backlog |
| Content Distribution | Closed Captioning & Accessibility | backlog |
| Content Distribution | Streaming QOE Monitoring | backlog |

### Maximize Monetization and Profitability

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Subscriptions & LTV | Subscription Pricing & Packaging | backlog |
| Subscriptions & LTV | Upsell / Cross-sell & Bundles | backlog |
| Subscriptions & LTV | Subscriber Acquisition Cost & Playback | backlog |
| Subscriptions & LTV | Subscriber LTV & Margin Optimization | backlog |
| Advertising Sales | Ad Sales Pipeline & Deal Management | backlog |
| Advertising Sales | Inventory Forecasting & Packaging | backlog |
| Advertising Sales | Rate Cards, Discounts & Deal Governance | backlog |
| Advertising Sales | Direct/ Programmatic Channel Mix | backlog |
| Advertising Sales | AI Agent-Assisted Media Selling | backlog |
| Ad Yield & Optimization | Pricing & Yield Management | backlog |
| Ad Yield & Optimization | Ad Decisioning & Pacing | backlog |
| Ad Yield & Optimization | Contextual & Audience Targeting | backlog |
| Ad Yield & Optimization | AI Ad Creative Generation | backlog |
| Ad Yield & Optimization | Ad Experience Personalization | backlog |
| Ad Yield & Optimization | Measurement & Attribution | backlog |
| Ad Yield & Optimization | Incrementality Testing & LIft Measurement | backlog |
| Ad Yield & Optimization | Brand Safety & Suitability Controls | backlog |
| Licensing & Data Monetization | Content Licensing & Rights Revenue Optimization | backlog |
| Licensing & Data Monetization | Rights & Window Valuation & Forecasting | backlog |
| Licensing & Data Monetization | Royalties Calculation & Settlements | backlog |
| Licensing & Data Monetization | Data Products & Audience Insights Monetization | backlog |
| Commerce & Merchandising | Merch Assortment & Pricing Optimization | backlog |
| Commerce & Merchandising | On-site/ In-site Merchandising & Shoppable Offers | backlog |
| Commerce & Merchandising | Lifecycle Next Best Action Offers | backlog |
| Commerce & Merchandising | Merch Attribution to Content & Campaigns | backlog |
| Ticketing & Live Experiences | Ticket Pricing & Demand Forecasting | backlog |
| Ticketing & Live Experiences | Event Attendance & Revenue Analytics | backlog |
| Ticketing & Live Experiences | Cross-Promotion to Subscribers & Fans | backlog |
| Ticketing & Live Experiences | Venue360 | backlog |
