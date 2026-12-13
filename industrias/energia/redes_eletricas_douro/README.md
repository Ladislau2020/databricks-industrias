# Redes Elétricas Douro

> **Estado:** esqueleto. A estrutura e o backlog estão definidos; o código ainda não foi criado.

**Indústria:** Energia e Utilities · **Subvertical:** Energy, Utilities & Mining – Power and Utilities · **Fonte de dados:** gerada no Databricks
**Catálogo:** `energia_dev` (dev) / `energia` (prod) · **Esquemas:** `redes_eletricas_douro_{bronze,prata,ouro,ml}`

## Como começar este projeto

```powershell
.\ferramentas\nova_empresa.ps1 -Empresa redes_eletricas_douro -Industria energia -Nome "Redes Elétricas Douro"
```

O script copia o modelo de `modelos/empresa` para esta pasta (bundle, jobs, pipeline, notebooks de dados
iniciais e incrementais). Depois:

1. Criar o gerador do domínio em `bibliotecas/gerador/src/gerador_dados/dominios/redes_eletricas_douro.py`
   (copiar `modelo.py` e definir as entidades e os sinais escondidos).
2. Escolher 3 a 5 casos de uso do backlog abaixo e escrever a pipeline (bronze → prata → ouro).
3. Atualizar o estado dos casos de uso em `catalogo/casos_de_uso.csv` e `estado` em `catalogo/empresas.json`.

## Backlog de casos de uso (11)

### Optimize Operations

| Sub-resultado | Caso de uso | Estado |
|---|---|---|
| Transmission & Distribution Intelligent Grid | Grid Monitoring | backlog |
| Transmission & Distribution Intelligent Grid | Grid Managt | backlog |
| Transmission & Distribution Intelligent Grid | C360 | backlog |
| Transmission & Distribution Intelligent Grid | Outage Response | backlog |
| Transmission & Distribution Intelligent Grid | Investment Simulation | backlog |
| Generation: New Energies | Solar/Wind Optimization | backlog |
| Generation: New Energies | Design Innovation | backlog |
| Generation: New Energies | H2 electrolysis Optimization | backlog |
| Generation: New Energies | Nuclear Safety and Optimization | backlog |
| Generation: New Energies | Asset End-of- Life Mgt | backlog |
| Generation: New Energies | Storage Optimization | backlog |
