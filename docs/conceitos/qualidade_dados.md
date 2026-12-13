# Qualidade de dados

## Dimensões

Completude · Validade · Unicidade · Consistência · Atualidade (*freshness*) · Exatidão.

## Expectativas nas pipelines

| Ação | Efeito | Exemplo |
|---|---|---|
| `@dp.expect` | Regista a violação, mantém a linha | `moeda_euro` nas transações |
| `@dp.expect_or_drop` | Descarta a linha inválida | `valor_positivo`, `temperatura_fisica` |
| `@dp.expect_or_fail` | Para a atualização | dados de referência críticos |

As métricas ficam no *event log* da pipeline e podem alimentar dashboards de qualidade:

```sql
SELECT * FROM event_log(TABLE(banco_atlantico_prata.transacoes))
WHERE event_type = 'flow_progress' ORDER BY timestamp DESC;
```

## Outras práticas

- **Quarentena**: em vez de descartar, enviar as linhas inválidas para uma tabela `*_quarentena` para análise.
- **Contratos de dados**: esquema + regras + SLA acordados entre produtor e consumidor (ex.: o formato da API do BC
  é o contrato entre o ERP e a pipeline; o gerador sintético respeita-o).
- **Testes unitários** da lógica (aqui: `bibliotecas/gerador/tests`, no GitHub Actions).
- **Lakehouse Monitoring / Data Quality Monitoring** do Unity Catalog para drift e anomalias de frescura e volume.
