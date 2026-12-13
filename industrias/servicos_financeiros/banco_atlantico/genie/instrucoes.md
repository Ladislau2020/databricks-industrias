# Espaço Genie · Banco Atlântico

**Tabelas a incluir:** `banco_atlantico_ouro.kpi_diario`, `banco_atlantico_ouro.perfil_cliente`,
`banco_atlantico_ouro.gastos_mensais`, `banco_atlantico_ouro.alertas_fraude`, `banco_atlantico_ouro.funil_credito`,
`banco_atlantico_ml.previsoes_churn`.

**Instruções gerais (copiar para o Genie):**

- Responde em português de Portugal. Valores monetários em euros com 2 casas decimais.
- "Clientes ativos" = `perfil_cliente.ativo = true`. "Churn" ou "saída" = `saiu = 1`.
- "Risco alto" = `previsoes_churn.nivel_risco = 'alto'`.
- Gastos são transações com `sentido = 'debito'`; salários são `categoria = 'Salário'`.
- Os segmentos possíveis são: Massa, Afluente, Premium, Pequenos Negócios.

**Perguntas de exemplo:**

1. Qual foi o volume de débitos por semana no último mês?
2. Quais os 10 clientes Premium com maior risco de saída?
3. Em que categorias gastam mais os clientes do distrito do Porto?
4. Qual a taxa de aprovação de crédito pessoal por mês?
5. Quantos alertas de fraude foram confirmados esta semana?
