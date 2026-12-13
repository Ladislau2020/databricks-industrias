# MLOps

## Ciclo de vida

```
dados (ouro) → features → treino (MLflow) → registo (Unity Catalog) → validação → alias @campeao
     → inferência (batch / tempo real) → monitorização (drift, desempenho) → retreino
```

## O que está implementado

| Prática | Onde |
|---|---|
| Rastreio de experiências (parâmetros, métricas, artefactos) | `mlflow.start_run` em todos os `ml/01_*` |
| Registo no Unity Catalog com assinatura | `registered_model_name="<catalogo>.<empresa>_ml.modelo_*"` |
| Promoção campeão/desafiante por métrica | `ml/01_treinar_churn.py`, `ml/01_treinar_manutencao.py` |
| Batch scoring agendado e histórico de previsões | `ml/02_*`, tabelas `*_historico` |
| Features **point-in-time** (sem fuga de informação) | `ouro.perfil_cliente` (janelas terminam na data de saída) |
| Divisão **temporal** treino/teste | manutenção preditiva e previsão de procura |
| Linha de base ingénua para comparar | previsão de procura (`mae_media_movel`) |

## Armadilhas clássicas (e os dados têm-nas de propósito)

- **Fuga de informação (leakage)**: usar dados posteriores ao momento da previsão. Ex.: calcular
  "dias desde a última transação" para um cliente que já saiu, à data de hoje.
- **Classes desequilibradas**: fraude (~0,2%) e avarias; use `class_weight`, *average precision* e limiares.
- **Validação aleatória em séries temporais**: dá resultados demasiado otimistas.

## Próximos passos sugeridos

- Feature Engineering in Unity Catalog (tabelas de features com chave primária e *point-in-time lookups*).
- Model Serving em tempo real + Online Tables para o modelo de fraude.
- Lakehouse Monitoring nas tabelas de inferência (drift de features e de previsões).
- AutoML como linha de base rápida.
