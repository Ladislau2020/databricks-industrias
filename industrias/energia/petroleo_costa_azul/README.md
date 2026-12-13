# Petróleo Costa Azul

> **Estado:** esqueleto. A estrutura e o backlog estão definidos; o código ainda não foi criado.

**Indústria:** Energia e Utilities · **Subvertical:** Energy, Utilities & Mining – Oil & Gas · **Fonte de dados:** gerada no Databricks
**Catálogo:** `energia_dev` (dev) / `energia` (prod) · **Esquemas:** `petroleo_costa_azul_{bronze,prata,ouro,ml}`

## Como começar este projeto

```powershell
.\ferramentas\nova_empresa.ps1 -Empresa petroleo_costa_azul -Industria energia -Nome "Petróleo Costa Azul"
```

O script copia o modelo de `modelos/empresa` para esta pasta (bundle, jobs, pipeline, notebooks de dados
iniciais e incrementais). Depois:

1. Criar o gerador do domínio em `bibliotecas/gerador/src/gerador_dados/dominios/petroleo_costa_azul.py`
   (copiar `modelo.py` e definir as entidades e os sinais escondidos).
2. Escolher 3 a 5 casos de uso do backlog abaixo e escrever a pipeline (bronze → prata → ouro).
3. Atualizar o estado dos casos de uso em `catalogo/casos_de_uso.csv` e `estado` em `catalogo/empresas.json`.

## Backlog de casos de uso (16)

### Optimize Operations

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Open Upstream | Subsurface Interpretation | backlog |
| Open Upstream | Field Development | backlog |
| Open Upstream | Drilling and Completions | backlog |
| Open Upstream | Well Abandonment | backlog |
| Open Upstream | Production Optimization | backlog |
| Open Upstream | CO2 Capture, EOR, Storage | backlog |
| Connected Midstream | Pipeline Integrity Mgt | backlog |
| Connected Midstream | Routing Optimization | backlog |
| Connected Midstream | Terminal and Storage Mgt | backlog |
| Connected Midstream | Emissions Regulation Mgt | backlog |
| Connected Midstream | Incident Detection | backlog |
| Digital Refinery | Throughput Optimization | backlog |
| Digital Refinery | Blending Specs Mgt | backlog |
| Digital Refinery | Storage Optimization | backlog |
| Digital Refinery | Chemicals Distribution | backlog |
| Digital Refinery | Emissions Reduction | backlog |
