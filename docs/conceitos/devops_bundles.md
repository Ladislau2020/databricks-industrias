# DevOps com Databricks Asset Bundles

Um **bundle** descreve como código (YAML + ficheiros) tudo o que um projeto precisa: jobs, pipelines, apps,
modelos, dashboards, permissões. Os mesmos ficheiros implementam-se em vários **targets** (ambientes).

```powershell
databricks bundle validate -t dev     # verifica a configuração
databricks bundle deploy -t dev       # cria/atualiza os recursos
databricks bundle run carga_inicial   # corre um job ou pipeline
databricks bundle destroy -t dev      # remove tudo o que o bundle criou
```

## Targets neste repositório

| Target | Modo | Catálogo | Pasta | Agendamentos |
|---|---|---|---|---|
| `dev` | `development` | `<industria>_dev` | pasta do utilizador | pausados, recursos com prefixo `[dev …]` |
| `prod` | `production` | `<industria>` | `/Workspace/Shared/.bundle/...` | como definidos |

## Partilha de código entre bundles

`sync.paths` inclui `bibliotecas/gerador/src` (e `fontes/business_central`) em cada bundle; os notebooks
encontram a biblioteca subindo pastas até `bibliotecas/`. Alternativa mais "empresarial": construir um *wheel*
(`artifacts`) e instalá-lo como dependência das tarefas.

## CI/CD (GitHub Actions)

| Workflow | Quando | O quê |
|---|---|---|
| `testes.yml` | cada push/PR | testes da biblioteca de geração de dados (pytest, sem Spark) |
| `validar_bundles.yml` | cada push/PR (se houver segredos) | `databricks bundle validate` em todos os bundles |
| `implementar.yml` | manual | `deploy` de um bundle escolhido para dev ou prod |

Segredos no GitHub (*Settings → Secrets and variables → Actions*): `DATABRICKS_HOST` e, de preferência, um
**service principal** com OAuth (`DATABRICKS_CLIENT_ID`, `DATABRICKS_CLIENT_SECRET`).

## Git folders

Em alternativa (ou em complemento), ligue o repositório ao workspace com **Git folders** para editar e correr
notebooks diretamente na interface, e use os bundles para implementar.
