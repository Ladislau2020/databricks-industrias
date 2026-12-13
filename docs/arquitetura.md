# Arquitetura da plataforma

```mermaid
flowchart TB
  subgraph Fontes
    BC[(Business Central<br/>no PC)]
    GEN[Geradores Python<br/>notebooks 01 e 02]
  end
  subgraph Databricks[Azure Databricks · Unity Catalog]
    direction TB
    VOL[(Volume landing<br/>JSON Lines)]
    subgraph Catalogo[catálogo da indústria]
      BR[bronze] --> PR[prata] --> OU[ouro]
      OU --> ML[ml]
    end
    JOBS[Lakeflow Jobs<br/>carga inicial · incremental · retreino]
    PIPE[Lakeflow Declarative Pipelines]
    SERV[Model Serving<br/>agentes]
    APPS[Databricks Apps]
    BI[AI/BI Dashboards · Genie]
  end
  BC -->|API v2.0 via túnel| VOL
  GEN --> VOL
  VOL -->|Auto Loader| BR
  JOBS --> GEN & PIPE
  PIPE --- BR & PR & OU
  OU --> BI & APPS & SERV
  ML --> SERV & APPS
  GH[GitHub Actions<br/>bundle validate/deploy] --> JOBS
```

## Decisões e porquês

| Decisão | Porquê |
|---|---|
| **Um catálogo por indústria, esquemas por empresa e camada** | Isola indústrias (permissões e custos por catálogo) e mantém cada empresa como um "domínio" com as suas camadas. |
| **Landing em ficheiros JSON Lines num Volume** | Separa produtores de consumidores: geradores, BC ou qualquer outra fonte só têm de largar ficheiros. É o padrão mais comum em data lakes. |
| **Bronze append-only com metadados de ficheiro** | Permite reprocessar e auditar (de que ficheiro veio cada linha). |
| **Prata com AUTO CDC** | Dados mestre com histórico (SCD2) ou estado atual (SCD1), sem MERGE escrito à mão. |
| **Ouro em materialized views** | Produtos de dados declarativos, atualizados de forma incremental quando possível. |
| **Geradores determinísticos com estado** | A carga inicial e as incrementais são coerentes (os mesmos clientes, máquinas e lojas) e reproduzíveis. |
| **Um bundle por empresa** | Cada empresa é implementada, versionada e testada de forma independente; a biblioteca é partilhada via `sync.paths`. |
| **Serverless em tudo** | Sem clusters para gerir e cobrança só durante a execução. |

## Fluxo de um ciclo incremental

1. O job `dados_incrementais` corre o notebook `02`, que lê `landing/_estado/estado.json`, gera a janela
   `[último instante, agora)` e escreve ficheiros novos.
2. (Manufatura/Retalho) A tarefa `obter_erp` traz do BC o que mudou desde a última marca `lastModifiedDateTime`.
3. A pipeline corre: o Auto Loader só lê ficheiros novos, o AUTO CDC aplica alterações e as materialized views
   recalculam o ouro.
4. Os notebooks de ML pontuam com o modelo `@campeao` e acrescentam ao histórico de previsões.
