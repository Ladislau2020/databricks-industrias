# Arquitetura medalhão e lakehouse

**Lakehouse** = armazenamento barato e aberto de um data lake (ficheiros Parquet/Delta em object storage)
+ fiabilidade e desempenho de um data warehouse (transações ACID, esquemas, índices, governança).
O **Delta Lake** é a camada que traz as transações e o histórico de versões.

## Camadas

| Camada | Conteúdo | Regras | Neste repositório |
|---|---|---|---|
| **Landing** | Ficheiros tal como chegam | Nunca se alteram | `Volume <empresa>_bronze.landing` |
| **Bronze** | Dados brutos em tabelas | Append-only; guarda metadados (`_ficheiro`, `_ingerido_em`); tipos mínimos | `bc_customers`, `transacoes` |
| **Prata** | Dados limpos, tipados, deduplicados, conformados | Expectativas de qualidade, CDC, nomes canónicos | `prata.clientes` (SCD2), `prata.linhas_venda` |
| **Ouro** | Produtos de dados por caso de uso | Agregações, KPIs, features, tabelas para BI/ML/Apps | `ouro.oee_diario`, `ouro.perfil_cliente` |

## Boas práticas

- **Reprocessável**: se a lógica da prata mudar, faz-se *full refresh* a partir do bronze sem voltar à fonte.
- **Idempotente**: correr duas vezes a mesma janela não duplica dados (chaves + CDC, ou `MERGE`).
- **Contratos entre camadas**: o ouro só lê da prata; as aplicações só leem do ouro/ml.
- **Não exagerar nas camadas**: há casos (ex.: telemetria) em que a prata já serve o consumo.

## Variações que vale a pena conhecer

- **Kappa** (tudo é streaming) vs **Lambda** (batch + streaming em paralelo). As pipelines declarativas
  tratam os dois de forma unificada: a mesma definição corre em modo *triggered* ou *continuous*.
- **ELT vs ETL**: no lakehouse carrega-se primeiro (bronze) e transforma-se depois, dentro da plataforma.
