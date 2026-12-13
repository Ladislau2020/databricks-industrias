# Modelação de dados

## Modelo dimensional (Kimball)

- **Factos**: eventos mensuráveis ao nível de detalhe (grão) definido. Ex.: `prata.linhas_venda`
  (grão = talão × artigo), `prata.transacoes` (grão = transação).
- **Dimensões**: contexto descritivo. Ex.: `prata.lojas`, `ouro.dim_artigo`, `ouro.dim_clientes`.
- **Esquema em estrela**: factos no centro ligados a dimensões. Bom para BI e para o Genie.
- Defina sempre o **grão** antes de criar uma tabela de factos.

## Slowly Changing Dimensions (SCD)

| Tipo | Comportamento | Exemplo aqui |
|---|---|---|
| **SCD 1** | Sobrescreve: só interessa o valor atual | `prata.contas`, `prata.clientes_erp` |
| **SCD 2** | Nova linha por alteração, com `__START_AT` / `__END_AT` | `prata.clientes` (morada, segmento, saída), `prata.artigos` (preço) |
| SCD 3 | Coluna "valor anterior" | não usado |

Consulta "como era em…":

```sql
SELECT * FROM banco_atlantico_prata.clientes
WHERE id_cliente = 42 AND '2026-11-01' >= __START_AT AND ('2026-11-01' < __END_AT OR __END_AT IS NULL);
```

## Outras abordagens

- **Data Vault 2.0**: *hubs* (chaves de negócio), *links* (relações) e *satellites* (atributos com histórico).
  Muito usado em integração de muitas fontes com auditoria forte. Exercício: modelar os clientes do BC + banco
  como hub `cliente` com dois satellites.
- **One Big Table (OBT)**: tabela larga e desnormalizada para um consumo específico (ex.: `ouro.perfil_cliente`
  como tabela de features).
- **3FN / normalização**: típica de sistemas transacionais (o BC); no analítico desnormaliza-se.

## Chaves

- **Chave natural** (de negócio): `numero_artigo`, `nif`.
- **Chave técnica da fonte**: `id_bc` (GUID do Business Central).
- **Chave substituta** (surrogate): gerada no armazém; útil em SCD2 (`GENERATED ALWAYS AS IDENTITY`).
