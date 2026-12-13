# Plataforma Nuvem Rápida

> **Estado:** esqueleto. A estrutura e o backlog estão definidos; o código ainda não foi criado.

**Indústria:** Horizontais (Nativos Digitais e Marketing) · **Subvertical:** Digital Natives / Tech · **Fonte de dados:** gerada no Databricks
**Catálogo:** `horizontais_dev` (dev) / `horizontais` (prod) · **Esquemas:** `nuvem_rapida_{bronze,prata,ouro,ml}`

## Como começar este projeto

```powershell
.\ferramentas\nova_empresa.ps1 -Empresa nuvem_rapida -Industria horizontais -Nome "Plataforma Nuvem Rápida"
```

O script copia o modelo de `modelos/empresa` para esta pasta (bundle, jobs, pipeline, notebooks de dados
iniciais e incrementais). Depois:

1. Criar o gerador do domínio em `bibliotecas/gerador/src/gerador_dados/dominios/nuvem_rapida.py`
   (copiar `modelo.py` e definir as entidades e os sinais escondidos).
2. Escolher 3 a 5 casos de uso do backlog abaixo e escrever a pipeline (bronze → prata → ouro).
3. Atualizar o estado dos casos de uso em `catalogo/casos_de_uso.csv` e `estado` em `catalogo/empresas.json`.

## Backlog de casos de uso (24)

### Unified data and AI

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Low-Latency Real-Time Apps and Analytics | Customer Data Enrichment | backlog |
| Low-Latency Real-Time Apps and Analytics | Identity Resolution | backlog |
| Low-Latency Real-Time Apps and Analytics | Real-time Personalization | backlog |
| Low-Latency Real-Time Apps and Analytics | Resource Optimization | backlog |
| Accelerate Production ML/AI | Next-Best-Action Models | backlog |
| Accelerate Production ML/AI | Ad Spend ROI | backlog |
| Accelerate Production ML/AI | Campaign Optimization | backlog |
| Accelerate Production ML/AI | Demand Forecasting | backlog |

### Data and intelligence for everyone

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Democratized Analytics | Natural Language Insights | backlog |
| Democratized Analytics | Quality Data Assurance | backlog |
| Democratized Analytics | Metrics Standardization | backlog |
| Democratized Analytics | Notebook Development | backlog |
| Customer 360 | Behavioral Segmentation | backlog |
| Customer 360 | Lifetime Value Modeling | backlog |
| Customer 360 | Retention Optimization | backlog |
| Customer 360 | Campaign Attribution | backlog |

### Open ecosystems approach

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Data Sharing and Collaboration | Data Marketplace | backlog |
| Data Sharing and Collaboration | Data Governance | backlog |
| Data Sharing and Collaboration | BI Dashboards | backlog |
| Data Sharing and Collaboration | Data Integrations | backlog |
| Innovative Product Development | Data Sharing | backlog |
| Innovative Product Development | Embedded Analytics | backlog |
| Innovative Product Development | Personalized UX | backlog |
| Innovative Product Development | Cybersecurity | backlog |
