# Databricks notebook source
# MAGIC %md
# MAGIC # Banco Atlântico · Agentes · Ferramentas como funções do Unity Catalog
# MAGIC
# MAGIC As ferramentas do agente são **funções SQL governadas pelo Unity Catalog**: têm permissões,
# MAGIC linhagem e comentários (que o LLM usa para decidir quando as chamar). As mesmas funções podem
# MAGIC ser usadas no Playground, no Genie, em agentes LangGraph/OpenAI ou diretamente em SQL.
# MAGIC
# MAGIC | Função | Caso de uso |
# MAGIC |---|---|
# MAGIC | `resumo_cliente` | Customer 360 / Personalized experiences |
# MAGIC | `transacoes_recentes` | Apoio ao gestor de conta, investigação de fraude |
# MAGIC | `ofertas_recomendadas` | Next best offer/action |
# MAGIC | `risco_saida` | Churn prediction/retention |

# COMMAND ----------

dbutils.widgets.text("catalogo", "servicos_financeiros_dev")
dbutils.widgets.text("empresa", "banco_atlantico")
catalogo = dbutils.widgets.get("catalogo")
empresa = dbutils.widgets.get("empresa")
OURO, ML = f"{catalogo}.{empresa}_ouro", f"{catalogo}.{empresa}_ml"

# COMMAND ----------

spark.sql(f"""
CREATE OR REPLACE FUNCTION {OURO}.resumo_cliente(id_cliente_alvo BIGINT COMMENT 'Identificador numérico do cliente')
RETURNS STRING
COMMENT 'Devolve em JSON o perfil 360 do cliente: segmento, rendimento, idade, produtos detidos, atividade nos últimos 30/90 dias e reclamações.'
RETURN (
  SELECT to_json(named_struct(
    'id_cliente', id_cliente, 'nome', nome, 'segmento', segmento, 'distrito', distrito,
    'rendimento_anual', rendimento_anual, 'idade', idade, 'antiguidade_anos', antiguidade_anos,
    'produtos', produtos, 'num_tx_30d', num_tx_30d, 'valor_30d', valor_30d, 'num_tx_90d', num_tx_90d,
    'dias_desde_ultima_tx', dias_desde_ultima_tx, 'num_reclamacoes_90d', num_reclamacoes_90d, 'ativo', ativo))
  FROM {OURO}.perfil_cliente WHERE id_cliente = id_cliente_alvo LIMIT 1
)
""")

spark.sql(f"""
CREATE OR REPLACE FUNCTION {OURO}.transacoes_recentes(id_cliente_alvo BIGINT COMMENT 'Identificador numérico do cliente')
RETURNS STRING
COMMENT 'Devolve em JSON as 20 transações mais recentes do cliente (data, valor, categoria, comerciante, canal, país, sentido).'
RETURN (
  SELECT to_json(collect_list(named_struct(
    'data_hora', data_hora, 'valor', valor, 'sentido', sentido, 'categoria', categoria,
    'comerciante', comerciante, 'canal', canal, 'pais', pais)))
  FROM (
    SELECT * FROM {catalogo}.{empresa}_prata.transacoes
    WHERE id_cliente = id_cliente_alvo ORDER BY data_hora DESC LIMIT 20
  )
)
""")

spark.sql(f"""
CREATE OR REPLACE FUNCTION {OURO}.ofertas_recomendadas(id_cliente_alvo BIGINT COMMENT 'Identificador numérico do cliente')
RETURNS STRING
COMMENT 'Next best offer: devolve em JSON os produtos que o cliente ainda não tem e para os quais é elegível, com o motivo.'
RETURN (
  SELECT to_json(filter(array(
    named_struct('produto', 'Fundo de Investimento Equilibrado', 'motivo', 'Segmento com capacidade de poupança',
                 'elegivel', segmento IN ('Afluente', 'Premium') AND NOT array_contains(produtos, 'FI-001')),
    named_struct('produto', 'Cartão de Crédito Platina', 'motivo', 'Rendimento elevado e uso frequente de cartão',
                 'elegivel', rendimento_anual > 50000 AND num_tx_30d > 15 AND NOT array_contains(produtos, 'CC-002')),
    named_struct('produto', 'Crédito Habitação', 'motivo', 'Faixa etária típica de compra de casa',
                 'elegivel', idade BETWEEN 25 AND 40 AND NOT array_contains(produtos, 'CH-001')),
    named_struct('produto', 'Conta Poupança Futuro', 'motivo', 'Ainda não tem produto de poupança',
                 'elegivel', NOT array_contains(produtos, 'CP-001')),
    named_struct('produto', 'Seguro de Vida Proteção', 'motivo', 'Cliente com crédito ou dependentes prováveis',
                 'elegivel', idade BETWEEN 30 AND 60 AND NOT array_contains(produtos, 'SG-001'))
  ), x -> x.elegivel))
  FROM {OURO}.perfil_cliente WHERE id_cliente = id_cliente_alvo LIMIT 1
)
""")

spark.sql(f"""
CREATE OR REPLACE FUNCTION {OURO}.risco_saida(id_cliente_alvo BIGINT COMMENT 'Identificador numérico do cliente')
RETURNS STRING
COMMENT 'Devolve em JSON a probabilidade de o cliente sair do banco (modelo de churn) e o nível de risco.'
RETURN (
  SELECT to_json(named_struct('probabilidade_saida', round(probabilidade_saida, 3), 'nivel_risco', nivel_risco,
                              'data_previsao', data_previsao))
  FROM {ML}.previsoes_churn WHERE id_cliente = id_cliente_alvo LIMIT 1
)
""")

# COMMAND ----------

# Teste rápido das ferramentas com um cliente de risco alto
exemplo = spark.sql(f"SELECT id_cliente FROM {ML}.previsoes_churn ORDER BY probabilidade_saida DESC LIMIT 1").first()[0]
display(spark.sql(f"""
  SELECT {OURO}.resumo_cliente({exemplo}) AS resumo,
         {OURO}.ofertas_recomendadas({exemplo}) AS ofertas,
         {OURO}.risco_saida({exemplo}) AS risco
"""))
