# Conceitos

Notas curtas sobre os conceitos mais usados na indústria, com ligação ao sítio do repositório onde cada um é aplicado.

| Tema | Ficheiro | Onde ver no código |
|---|---|---|
| Arquitetura medalhão e lakehouse | [arquitetura_medalhao.md](arquitetura_medalhao.md) | `pipelines/medalhao.py` de cada empresa |
| Modelação de dados (Kimball, SCD, Data Vault, OBT) | [modelacao_dados.md](modelacao_dados.md) | `prata.clientes` (SCD2), `ouro.*` |
| Ingestão, CDC e streaming | [ingestao_cdc_streaming.md](ingestao_cdc_streaming.md) | Auto Loader, `create_auto_cdc_flow`, `obter_erp.py` |
| Qualidade de dados | [qualidade_dados.md](qualidade_dados.md) | `@dp.expect*`, testes da biblioteca |
| Governança com Unity Catalog | [governanca_unity_catalog.md](governanca_unity_catalog.md) | `plataforma/`, `analises/consultas.sql` |
| MLOps | [mlops.md](mlops.md) | `ml/` |
| IA generativa e agentes | [ia_generativa_agentes.md](ia_generativa_agentes.md) | `agentes/` |
| Data Mesh e produtos de dados | [data_mesh_produtos_dados.md](data_mesh_produtos_dados.md) | organização por catálogo/esquema |
| DevOps com Asset Bundles | [devops_bundles.md](devops_bundles.md) | `databricks.yml`, `.github/workflows` |
