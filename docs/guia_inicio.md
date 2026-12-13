# Guia de início

## 1. Pré-requisitos

- Workspace **Azure Databricks Premium** com **Unity Catalog**, **serverless** (jobs, pipelines, SQL) e permissão
  para criar catálogos (ou peça a um administrador para criar os catálogos listados em `catalogo/empresas.json`).
- **Databricks CLI** ≥ 0.250 no PC:

  ```powershell
  winget install Databricks.DatabricksCLI
  ```

- Git e, opcionalmente, Python 3.11+ para correr os testes da biblioteca localmente.

## 2. Autenticação

```powershell
databricks auth login --host https://adb-<id>.<n>.azuredatabricks.net --profile DEFAULT
databricks current-user me
```

## 3. Plataforma (opcional, cria tudo de uma vez)

```powershell
cd plataforma
databricks bundle deploy -t dev
databricks bundle run configurar_plataforma -t dev
```

Se o metastore não tiver armazenamento por omissão, indique um local gerido:
`databricks bundle deploy -t dev --var="local_gerido=abfss://<container>@<conta>.dfs.core.windows.net/uc"`.

## 4. Um projeto de empresa

```powershell
cd industrias/servicos_financeiros/banco_atlantico
databricks bundle validate -t dev
databricks bundle deploy -t dev
databricks bundle run carga_inicial -t dev
```

No modo `dev`, os recursos ficam com o prefixo `[dev <utilizador>]` e os agendamentos ficam em pausa.

## 5. Ver os dados a crescer

1. Em **Jobs & Pipelines**, abra `… 2. dados incrementais (agendável)` e ative o agendamento
   (ou corra `databricks bundle run dados_incrementais -t dev` à mão).
2. Acompanhe:
   - a pipeline (gráfico, métricas de qualidade, linhas processadas por atualização);
   - `DESCRIBE HISTORY` das tabelas prata (uma versão nova por execução);
   - as versões SCD tipo 2 dos clientes e dos artigos;
   - as previsões dos modelos (`ml.*_historico`).
3. Se o job ficar parado vários dias, a execução seguinte gera no máximo `max_horas` (48 por omissão) de histórico.

## 6. Recomeçar do zero

Corra `01_dados_iniciais` com `reiniciar = sim` e faça **Full refresh** da pipeline.

## 7. Produção

`databricks bundle deploy -t prod` usa os catálogos sem sufixo (`servicos_financeiros`, …) e a pasta
`/Workspace/Shared/.bundle/...`. O workflow `.github/workflows/implementar.yml` faz o mesmo a partir do GitHub.

## 8. Custos

Tudo corre em serverless. Para poupar: mantenha os agendamentos em pausa quando não estiver a usar, prefira o
job incremental de hora a hora e use `LIMIT` nas consultas com funções de IA.
