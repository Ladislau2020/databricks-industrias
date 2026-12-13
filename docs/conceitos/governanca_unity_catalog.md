# Governança com Unity Catalog

## Hierarquia

`metastore → catálogo → esquema → tabela / vista / volume / função / modelo`

Aqui: `manufatura_dev` → `metalomecanica_vulcano_ouro` → `oee_diario`.

## Permissões (menor privilégio)

```sql
GRANT USE CATALOG ON CATALOG retalho_consumo_dev TO `analistas_retalho`;
GRANT USE SCHEMA, SELECT ON SCHEMA retalho_consumo_dev.retalho_mar_serra_ouro TO `analistas_retalho`;
```

- Os consumidores leem **ouro**; só engenharia escreve em bronze/prata.
- Apps e agentes usam **service principals** com acesso só ao que precisam (`notebooks/03_permissoes_app.py`).

## Proteção de dados pessoais

- **Máscaras de coluna** (NIF, email): ver `banco_atlantico/analises/consultas.sql`.
- **Filtros de linha**: ex.: gestores só veem clientes do seu distrito.
- **Tags** (`ALTER ... SET TAGS`) para classificar dados (`pii`, `camada`, `empresa`) e aplicar políticas por tag (ABAC).

## Linhagem e auditoria

- Linhagem automática ao nível da coluna, de bronze até ao dashboard, modelo ou App.
- Tabelas de sistema (`system.access.audit`, `system.billing.usage`, `system.lakeflow.*`) para auditoria e custos.

## Partilha

- **Delta Sharing**: partilhar tabelas ouro com parceiros (caso de uso "Data Sharing with Suppliers" do retalho).
- **Clean Rooms**: colaboração com dados de terceiros sem os expor.
