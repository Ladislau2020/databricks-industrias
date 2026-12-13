-- Banco Atlântico · consultas de análise (SQL editor, AI/BI Dashboards, Genie)
-- Ajuste o catálogo se estiver em prod (servicos_financeiros).
USE CATALOG servicos_financeiros_dev;

-- 1. Evolução diária do negócio
SELECT data, num_transacoes, volume_debitos, clientes_ativos, fraudes_confirmadas
FROM banco_atlantico_ouro.kpi_diario
ORDER BY data;

-- 2. Viagem no tempo no SCD tipo 2: como era um cliente em cada momento
SELECT id_cliente, morada, localidade, segmento, ativo, __START_AT AS valido_de, __END_AT AS valido_ate
FROM banco_atlantico_prata.clientes
WHERE id_cliente IN (SELECT id_cliente FROM banco_atlantico_prata.clientes GROUP BY 1 HAVING count(*) > 1 LIMIT 5)
ORDER BY id_cliente, __START_AT;

-- 3. Clientes com maior risco de saída e o seu valor
SELECT p.id_cliente, p.nome, p.segmento, round(p.probabilidade_saida, 2) AS prob_saida, c.valor_90d, c.num_reclamacoes_90d
FROM banco_atlantico_ml.previsoes_churn p
JOIN banco_atlantico_ouro.perfil_cliente c USING (id_cliente)
WHERE p.nivel_risco = 'alto'
ORDER BY c.valor_90d DESC
LIMIT 50;

-- 4. Qualidade das regras de fraude (precisão e cobertura)
SELECT
  count(*) AS alertas,
  sum(CAST(fraude_confirmada AS INT)) AS alertas_corretos,
  round(sum(CAST(fraude_confirmada AS INT)) / count(*), 3) AS precisao,
  (SELECT sum(CAST(fraude_confirmada AS INT)) FROM banco_atlantico_prata.transacoes) AS fraudes_totais
FROM banco_atlantico_ouro.alertas_fraude;

-- 5. Delta Lake: histórico de versões e time travel
DESCRIBE HISTORY banco_atlantico_prata.transacoes;
-- SELECT count(*) FROM banco_atlantico_prata.transacoes VERSION AS OF 1;

-- 6. Funções de IA em SQL sobre o texto das interações (consome tokens: use LIMIT)
SELECT id_interacao, motivo, texto,
       ai_analyze_sentiment(texto) AS sentimento,
       ai_classify(texto, ARRAY('preço e comissões', 'aplicação digital', 'atendimento', 'encerramento de conta', 'outro')) AS tema
FROM banco_atlantico_prata.interacoes
WHERE motivo IN ('reclamacao', 'cancelamento')
ORDER BY data_hora DESC
LIMIT 50;

-- 7. Governança: máscara de NIF para quem não pertence ao grupo "banco_compliance"
-- CREATE OR REPLACE FUNCTION banco_atlantico_prata.mascarar_nif(nif STRING)
--   RETURN CASE WHEN is_account_group_member('banco_compliance') THEN nif ELSE concat('*****', right(nif, 4)) END;
-- ALTER TABLE banco_atlantico_prata.clientes ALTER COLUMN nif SET MASK banco_atlantico_prata.mascarar_nif;
