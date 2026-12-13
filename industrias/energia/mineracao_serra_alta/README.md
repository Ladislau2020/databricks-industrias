# Mineração Serra Alta

> **Estado:** esqueleto. A estrutura e o backlog estão definidos; o código ainda não foi criado.

**Indústria:** Energia e Utilities · **Subvertical:** Energy, Utilities & Mining – Mining · **Fonte de dados:** gerada no Databricks
**Catálogo:** `energia_dev` (dev) / `energia` (prod) · **Esquemas:** `mineracao_serra_alta_{bronze,prata,ouro,ml}`

## Como começar este projeto

```powershell
.\ferramentas\nova_empresa.ps1 -Empresa mineracao_serra_alta -Industria energia -Nome "Mineração Serra Alta"
```

O script copia o modelo de `modelos/empresa` para esta pasta (bundle, jobs, pipeline, notebooks de dados
iniciais e incrementais). Depois:

1. Criar o gerador do domínio em `bibliotecas/gerador/src/gerador_dados/dominios/mineracao_serra_alta.py`
   (copiar `modelo.py` e definir as entidades e os sinais escondidos).
2. Escolher 3 a 5 casos de uso do backlog abaixo e escrever a pipeline (bronze → prata → ouro).
3. Atualizar o estado dos casos de uso em `catalogo/casos_de_uso.csv` e `estado` em `catalogo/empresas.json`.

## Backlog de casos de uso (5)

### Optimize Operations

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Smart Mining | Mineral Exploration | backlog |
| Smart Mining | Operations Optimization | backlog |
| Smart Mining | Waste and Emissions Management | backlog |
| Smart Mining | Remote Operations | backlog |
| Smart Mining | Safety and Regulation Mgt | backlog |
