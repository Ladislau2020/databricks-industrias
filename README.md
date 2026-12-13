# databricks-industrias

Laboratório de **Engenharia de Dados, Análise, Machine Learning, Agentes de IA e Apps** no Databricks,
organizado por indústria. Cada subvertical dos *Databricks Industry Outcome Maps (FY27)* tem uma **empresa fictícia**
com dados realistas, um projeto implementável (Databricks Asset Bundle) e um backlog de casos de uso.

Os dados são **gerados**: um notebook cria o histórico inicial e outro, **agendável**, vai acrescentando dados
novos (transações, leituras de sensores, talões, alterações de clientes...). Assim vês os jobs, as pipelines,
os modelos e os dashboards a evoluir como num ambiente real. Para Manufatura e Retalho, o ERP pode ser o teu
**Dynamics 365 Business Central**.

## Estado

| Indústria | Empresa | Subvertical | Estado |
|---|---|---|---|
| Serviços Financeiros | [Banco Atlântico](industrias/servicos_financeiros/banco_atlantico) | Banking & Payments | ✅ completo: pipeline, ML de churn, agente de IA |
| Manufatura | [Metalomecânica Vulcano](industrias/manufatura/metalomecanica_vulcano) | Manufacturing | ✅ completo: BC + IoT, OEE, manutenção preditiva |
| Retalho e Consumo | [Retalho Mar & Serra](industrias/retalho_consumo/retalho_mar_serra) | Retail | ✅ completo: BC + POS, previsão de procura, App |
| + 22 empresas | ver [catalogo/empresas.json](catalogo/empresas.json) | todas as restantes | 🧱 esqueleto com backlog |

O [catálogo de casos de uso](catalogo/casos_de_uso.csv) tem os 836 casos de uso dos Outcome Maps, a empresa a que
pertencem e o estado (`backlog`, `parcial`, `implementado`).

## Estrutura

```
databricks-industrias/
├─ catalogo/                 empresas.json (25 empresas) · casos_de_uso.csv (836 casos de uso + estado)
├─ docs/                     guia de início, arquitetura, Business Central, conceitos
├─ plataforma/               bundle que cria catálogos, esquemas e volumes de todas as empresas
├─ bibliotecas/gerador/      biblioteca Python de geração de dados (testada no CI, sem dependências)
├─ fontes/business_central/
│   ├─ scripts/              PowerShell: criar empresas, carga inicial, incremental, agendamento no Windows
│   ├─ ingestao/             notebook que lê a API v2.0 do BC (ou gera ERP sintético igual)
│   └─ pipelines/            pipeline partilhada BC → bronze → prata (SCD1/SCD2, faturas e linhas)
├─ industrias/<indústria>/<empresa>/     um Databricks Asset Bundle por empresa
│   ├─ databricks.yml · resources/       jobs, pipeline, apps (dev e prod)
│   ├─ notebooks/            00 configuração · 01 dados iniciais · 02 dados incrementais (agendável)
│   ├─ pipelines/            Lakeflow Declarative Pipelines (bronze → prata → ouro)
│   ├─ ml/ · agentes/ · apps/ · analises/ · genie/
│   └─ README.md             arquitetura, casos de uso, como correr, backlog
├─ modelos/empresa/          modelo para começar uma empresa nova
├─ ferramentas/              nova_empresa.ps1
└─ .github/workflows/        testes, validação e deploy dos bundles
```

## Convenções

| Elemento | Convenção | Exemplo |
|---|---|---|
| Catálogo | uma por indústria, com sufixo do ambiente | `manufatura_dev`, `manufatura` |
| Esquemas | `<empresa>_<camada>` | `banco_atlantico_prata` |
| Camadas | `bronze` (bruto) · `prata` (limpo, conformado) · `ouro` (produtos de dados) · `ml` | |
| Landing | volume `<empresa>_bronze.landing`, ficheiros JSON Lines por entidade | `/Volumes/manufatura_dev/metalomecanica_vulcano_bronze/landing/leituras_sensores/` |
| Nomes | português, `snake_case`; o bronze do BC mantém os nomes da API | `data_atualizacao`, `numero_artigo` |
| Jobs | `1. carga inicial` · `2. dados incrementais (agendável)` · `3. retreino/previsão` | |

## Começar

Ver o [guia de início](docs/guia_inicio.md). Resumo:

```powershell
databricks auth login --host https://adb-<id>.azuredatabricks.net
cd industrias/servicos_financeiros/banco_atlantico
databricks bundle deploy -t dev
databricks bundle run carga_inicial -t dev
```

## O que se pratica aqui

**Engenharia de dados:** Auto Loader, Lakeflow Declarative Pipelines, expectativas de qualidade, AUTO CDC
(SCD tipo 1 e 2), streaming, liquid clustering, Delta time travel, arquitetura medalhão, modelação dimensional.
**Governança:** Unity Catalog (catálogos, esquemas, volumes, tags, permissões, máscaras de colunas, linhagem).
**Análise:** SQL, AI/BI Dashboards, Genie, funções de IA em SQL.
**ML:** MLflow, registo de modelos no Unity Catalog, aliases campeão/desafiante, batch scoring, features point-in-time.
**IA generativa:** funções UC como ferramentas, agente MLflow ResponsesAgent, Agent Framework, Review App, tracing.
**Apps:** Databricks Apps (Streamlit) com service principal e menor privilégio.
**DevOps:** Databricks Asset Bundles, ambientes dev/prod, GitHub Actions.

Mais em [docs/conceitos](docs/conceitos/README.md).

## Aviso

Todas as empresas, pessoas e dados são **fictícios**. Os nomes dos casos de uso vêm dos Databricks Industry Outcome
Maps; as descrições originais não estão incluídas.
