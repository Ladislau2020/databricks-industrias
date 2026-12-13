# Retalho Mar & Serra 🛒

**Indústria:** Retalho, Bens de Consumo e Viagens · **Subvertical:** Retail · **Fontes:** Business Central (ERP) + lojas e site gerados no Databricks
**Catálogo:** `retalho_consumo_dev` (dev) / `retalho_consumo` (prod)

Cadeia fictícia de 12 supermercados com ~40 artigos, venda em loja (POS), site com clickstream e vendas online
faturadas no ERP. Os dados têm sazonalidade semanal e horária, promoções que aumentam a procura, pares de
artigos comprados juntos e ruturas de stock que fazem perder vendas.

## Arquitetura

```mermaid
flowchart LR
  BC[(Business Central)] -->|fonte_erp=bc| E[obter_erp]
  S[erp sintético] -->|fonte_erp=sintetico| E
  E --> L[(landing/erp)]
  G[01/02 lojas<br/>POS · stock · promoções · web<br/>15 em 15 min] --> L2[(landing)]
  L & L2 -->|Auto Loader| B[bronze]
  B --> P[prata<br/>taloes · linhas_venda · stock_lojas<br/>eventos_web · artigos SCD2 · faturas]
  P --> O[ouro<br/>vendas_diarias_loja_artigo · desempenho_lojas<br/>ruturas · cabaz_pares · funil_web_diario<br/>vendas_omnicanal]
  O --> M[ml<br/>previsao_procura · sugestao_reposicao]
  M --> APP[Databricks App<br/>Painel de Reposição]
  O --> APP
```

## Casos de uso cobertos

| Caso de uso (Outcome Map) | Onde |
|---|---|
| Demand & Order Forecasting | `ml/01_previsao_procura.py` → `ml.previsao_procura` |
| Inventory Optimization | `ml.sugestao_reposicao` + App de reposição |
| Out of Stocks Optimization | `ouro.ruturas` (vendas perdidas estimadas) |
| Product Affinity | `ouro.cabaz_pares` (suporte, confiança, lift) |
| Store Performance | `ouro.desempenho_lojas` |
| Post Promotion ROI Analysis (parcial) | `prata.promocoes` × `ouro.vendas_diarias_loja_artigo` |
| (extra) Omnicanal e funil do site | `ouro.vendas_omnicanal`, `ouro.funil_web_diario` |

## Como correr

```powershell
cd industrias/retalho_consumo/retalho_mar_serra
databricks bundle deploy -t dev
databricks bundle run carga_inicial -t dev
databricks bundle run painel_reposicao -t dev    # implementa e arranca a App
```

O bundle procura um SQL warehouse chamado **Serverless Starter Warehouse**. Se o teu tiver outro nome:
`databricks bundle deploy -t dev --var="warehouse_id=<id>"`.

## Próximas evoluções (backlog)

- [ ] Pipeline `continuous: true` para os talões (latência de segundos) com Zerobus/Kafka como fonte
- [ ] Segmentação RFM dos clientes de fidelização e campanhas personalizadas
- [ ] Otimização de preços e elasticidade por categoria
- [ ] Lakebase (Postgres) como base operacional da App para gravar encomendas aprovadas
