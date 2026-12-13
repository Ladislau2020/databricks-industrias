# Ingestão, CDC e streaming

## Padrões de ingestão

| Padrão | Quando | Aqui |
|---|---|---|
| **Ficheiros + Auto Loader** | Fontes que largam ficheiros; escala para milhões de ficheiros | Todas as landings |
| **API incremental** | SaaS/ERP com API e campo de "última alteração" | `obter_erp.py` (BC `lastModifiedDateTime`) |
| **CDC de base de dados** | Ler o log de transações (Debezium, Lakeflow Connect) | exercício futuro: SQL Server do BC |
| **Streaming de eventos** | Kafka, Event Hubs, Zerobus | exercício futuro: talões em tempo real |
| **Lakehouse Federation** | Consultar sem copiar | exercício: federar o SQL Server do BC |

## Auto Loader

- Guarda quais os ficheiros que já leu (*checkpoint*): cada execução só processa ficheiros novos.
- Infere e **evolui o esquema** (`schemaEvolutionMode = addNewColumns`); `schemaHints` fixa os tipos importantes.
- Colunas que não encaixam no esquema vão para `_rescued_data` em vez de se perderem.

## CDC (Change Data Capture)

Capturar **o que mudou** em vez de copiar tudo outra vez. Tipos de eventos: insert, update, delete.
Problemas clássicos e como se resolvem aqui:

| Problema | Solução |
|---|---|
| Eventos fora de ordem | `sequence_by` (data de atualização) no AUTO CDC |
| Duplicados (re-leitura na fronteira) | chaves (`keys`); a ingestão do BC usa `ge` de propósito |
| Atualizações parciais | `ignore_null_updates=True` (saídas de clientes no banco) |
| Histórico | `stored_as_scd_type=2` |

## Streaming

- **Triggered vs continuous**: a mesma pipeline pode correr por agendamento (minutos) ou continuamente (segundos).
- **Streaming tables** (append incremental) vs **materialized views** (resultado recalculado de forma incremental
  quando possível).
- **Watermarks**: limite de atraso aceite para agregações por janela com estado; sem eles, o estado cresce sem fim.
- **Exactly-once**: checkpoints + Delta garantem que cada ficheiro/evento é aplicado uma vez.

## Idempotência dos geradores

O estado (`landing/_estado/*.json`) guarda o último instante gerado. Se um job falhar a meio, a próxima execução
gera de novo a mesma janela; os identificadores únicos e o CDC evitam efeitos duplicados nas tabelas prata.
