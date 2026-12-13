# Agência Ondas

> **Estado:** esqueleto. A estrutura e o backlog estão definidos; o código ainda não foi criado.

**Indústria:** Comunicações, Media e Entretenimento · **Subvertical:** Media Agencies & Advertisers · **Fonte de dados:** gerada no Databricks
**Catálogo:** `comunicacoes_media_dev` (dev) / `comunicacoes_media` (prod) · **Esquemas:** `agencia_ondas_{bronze,prata,ouro,ml}`

## Como começar este projeto

```powershell
.\ferramentas\nova_empresa.ps1 -Empresa agencia_ondas -Industria comunicacoes_media -Nome "Agência Ondas"
```

O script copia o modelo de `modelos/empresa` para esta pasta (bundle, jobs, pipeline, notebooks de dados
iniciais e incrementais). Depois:

1. Criar o gerador do domínio em `bibliotecas/gerador/src/gerador_dados/dominios/agencia_ondas.py`
   (copiar `modelo.py` e definir as entidades e os sinais escondidos).
2. Escolher 3 a 5 casos de uso do backlog abaixo e escrever a pipeline (bronze → prata → ouro).
3. Atualizar o estado dos casos de uso em `catalogo/casos_de_uso.csv` e `estado` em `catalogo/empresas.json`.

## Backlog de casos de uso (37)

### Know & grow your audience

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Enrich & extract customer LTV | Client Event & Consent Orchestration | backlog |
| Enrich & extract customer LTV | Recency & Frequency Purchase Profiling | backlog |
| Enrich & extract customer LTV | Predictive Audience Scoring | backlog |
| Enrich & extract customer LTV | Churn Risk Detection | backlog |
| Enrich & extract customer LTV | Engagement Readiness Index | backlog |
| Expand core & conquest | 1P & 3P Enrichment | backlog |
| Expand core & conquest | Buying Trends & Competitive Insights | backlog |
| Expand core & conquest | Market Opportunity & Share of Voice | backlog |
| Expand core & conquest | In-Category & Adjacent Prospecting | backlog |
| Expand core & conquest | Behavioral Audience Profiling | backlog |
| Expand core & conquest | Media Consumption Preferences | backlog |
| Expand core & conquest | LAL & Predictive Audience Scaling | backlog |

### Activate, optimize & measure media ROI

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Insights & activation | Pre-Campaign Planning Predictive Intelligence | backlog |
| Insights & activation | Consumer TAM & Audience Targeting | backlog |
| Insights & activation | Creative Strategy & Segmentation | backlog |
| Insights & activation | Media Investment & Channel Planning | backlog |
| Insights & activation | RCT Design Segmentation | backlog |
| Insights & activation | 1P + 2P + 3P Mesh & Activation | backlog |
| Campaign optimization & performance | Online/Offline Conversion Tracking | backlog |
| Campaign optimization & performance | Exec Ready Media Performance BI Dashboards | backlog |
| Campaign optimization & performance | Media Investment & Tactic Reallocation Engine | backlog |
| Campaign optimization & performance | Optimal Reach/Frequency Optimization | backlog |
| Campaign optimization & performance | Creative Wear Out & Dynamic Optimization | backlog |
| Measurement & attribution | MMM / MTA | backlog |
| Measurement & attribution | Closed-Loop Lift & Incrementality Testing | backlog |
| Measurement & attribution | Full-Funnel ROI Analysis & Reporting | backlog |
| Measurement & attribution | Exec Ready Performance BI Dashboards & Analysis | backlog |

### Creative strategy & GenAI asset generation

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Content ideation & production | Brief Translation & Insight Generation | backlog |
| Content ideation & production | Content Concepting & Brief Response Expeditor | backlog |
| Content ideation & production | Content Supply Chain Collaboration | backlog |
| Content ideation & production | Pre-visualization & Storyboarding | backlog |
| Content ideation & production | Creative Asset Production | backlog |
| Content ideation & production | Brand Guideline Proofing & Approval | backlog |
| Content ideation & production | Synthetic Creative Concept Testing | backlog |
| Hyper personalization & real-time relevance | Audience-Adaptive Messaging & Experience | backlog |
| Hyper personalization & real-time relevance | Intent & Customer Journey Centric Messaging Triggers | backlog |
| Hyper personalization & real-time relevance | Localized Content & Context Engagement Engine | backlog |
