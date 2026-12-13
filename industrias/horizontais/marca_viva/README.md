# Marca Viva Marketing

> **Estado:** esqueleto. A estrutura e o backlog estão definidos; o código ainda não foi criado.

**Indústria:** Horizontais (Nativos Digitais e Marketing) · **Subvertical:** Marketing · **Fonte de dados:** gerada no Databricks
**Catálogo:** `horizontais_dev` (dev) / `horizontais` (prod) · **Esquemas:** `marca_viva_{bronze,prata,ouro,ml}`

## Como começar este projeto

```powershell
.\ferramentas\nova_empresa.ps1 -Empresa marca_viva -Industria horizontais -Nome "Marca Viva Marketing"
```

O script copia o modelo de `modelos/empresa` para esta pasta (bundle, jobs, pipeline, notebooks de dados
iniciais e incrementais). Depois:

1. Criar o gerador do domínio em `bibliotecas/gerador/src/gerador_dados/dominios/marca_viva.py`
   (copiar `modelo.py` e definir as entidades e os sinais escondidos).
2. Escolher 3 a 5 casos de uso do backlog abaixo e escrever a pipeline (bronze → prata → ouro).
3. Atualizar o estado dos casos de uso em `catalogo/casos_de_uso.csv` e `estado` em `catalogo/empresas.json`.

## Backlog de casos de uso (24)

### Customer 360

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Customer Data Platform | Data Collection | backlog |
| Customer Data Platform | Consent Management | backlog |
| Customer Data Platform | Identity & Data Enrichment | backlog |
| Customer Data Platform | Privacy & Governance | backlog |
| Customer Data Platform | Customer Modeling | backlog |
| Customer Data Platform | Activation | backlog |
|  | Marketplaces & Commerce Media Networks | backlog |
|  | Customer Insights | backlog |
|  | Customer Experiences | backlog |

### Campaign Management

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Campaign Planning | AI-Driven Content & Copy Creation | backlog |
| Campaign Planning | Overlap Analysis | backlog |
| Campaign Measurement | Campaign Perf. Monitoring | backlog |
| Campaign Measurement | Attribution | backlog |
| Campaign Measurement | Closed Loop Measurement | backlog |
| Campaign Optimization | Media Mix Modeling | backlog |
| Campaign Optimization | Experimentation | backlog |

### Brand Management

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Market Research | Sponsorship & Influencer Analysis | backlog |
| Market Research | Synthetic Market Analysis | backlog |
| Brand Health & Reputation Management | Social Listening | backlog |
| Brand Health & Reputation Management | Product Reviews | backlog |
| Brand Health & Reputation Management | NPS Tracking | backlog |
| Brand Health & Reputation Management | Customer Support Monitoring | backlog |
| Brand Health & Reputation Management | Share of Voice | backlog |
| Brand Health & Reputation Management | Earned Media Value Measurement | backlog |
