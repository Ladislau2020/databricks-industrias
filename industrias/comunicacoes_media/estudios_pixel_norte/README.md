# Estúdios Pixel Norte

> **Estado:** esqueleto. A estrutura e o backlog estão definidos; o código ainda não foi criado.

**Indústria:** Comunicações, Media e Entretenimento · **Subvertical:** Gaming · **Fonte de dados:** gerada no Databricks
**Catálogo:** `comunicacoes_media_dev` (dev) / `comunicacoes_media` (prod) · **Esquemas:** `estudios_pixel_norte_{bronze,prata,ouro,ml}`

## Como começar este projeto

```powershell
.\ferramentas\nova_empresa.ps1 -Empresa estudios_pixel_norte -Industria comunicacoes_media -Nome "Estúdios Pixel Norte"
```

O script copia o modelo de `modelos/empresa` para esta pasta (bundle, jobs, pipeline, notebooks de dados
iniciais e incrementais). Depois:

1. Criar o gerador do domínio em `bibliotecas/gerador/src/gerador_dados/dominios/estudios_pixel_norte.py`
   (copiar `modelo.py` e definir as entidades e os sinais escondidos).
2. Escolher 3 a 5 casos de uso do backlog abaixo e escrever a pipeline (bronze → prata → ouro).
3. Atualizar o estado dos casos de uso em `catalogo/casos_de_uso.csv` e `estado` em `catalogo/empresas.json`.

## Backlog de casos de uso (38)

### Player

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Know | Churn Detection | backlog |
| Know | Player Metrics (LTV, etc) | backlog |
| Know | Churn Mitigation | backlog |
| Know | Personalization | backlog |
| Know | Player Journey Analytics | backlog |
| Know | Segmentation | backlog |
| Know | Identity Resolution | backlog |
| Grow | Cohort Analysis | backlog |
| Grow | Campaign Optimization | backlog |
| Grow | Ads Attribution | backlog |
| Grow | Multi-Touch Attribution | backlog |
| Grow | Ads Creative Generation | backlog |
| Grow | Ads Segmentation | backlog |
| Monetize | Next Best Offer | backlog |
| Monetize | Purchase Optimization | backlog |
| Monetize | Fraud Detection | backlog |

### Game

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Build | Game Balance | backlog |
| Build | Localization | backlog |
| Build | Feedback Analysis | backlog |
| Build | Living: NPCs And World | backlog |
| Build | Game Builds | backlog |
| Run | Game Health And Metrics | backlog |
| Run | Content Treadmill | backlog |
| Run | A/B Testing Experiments | backlog |
| Run | Impact Analysis Of Content | backlog |
| Run | Community Support | backlog |
| Run | Game Server Operations | backlog |
| Run | Toxicity | backlog |
| Run | Anti-Cheat | backlog |

### Operations

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Optimize | Empower Your Team | backlog |
| Optimize | Financial Reporting | backlog |
| Optimize | Cross Publisher Data Sharing | backlog |
| Optimize | Strategic Initiatives | backlog |
| Democratize | Self Service Analytics | backlog |
| Democratize | AI Powered Analytics | backlog |
| Democratize | Data Discovery | backlog |
| Democratize | Data Sharing | backlog |
| Democratize | Data Governance | backlog |
