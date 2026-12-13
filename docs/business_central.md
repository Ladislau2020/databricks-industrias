# Integração com o Dynamics 365 Business Central

As empresas de Manufatura, Retalho e Bens de Consumo usam o Business Central como ERP. O fluxo é:

```mermaid
flowchart LR
  PS[Scripts PowerShell no PC<br/>01 carga inicial · 02 incremental<br/>Agendador de Tarefas] -->|API v2.0| BC[(Business Central<br/>http://bcdemo:7048/BC)]
  BC -->|Cloudflare Tunnel<br/>+ Access service token| DBX[Databricks<br/>obter_erp.py]
  DBX --> L[(landing/erp)] --> P[pipeline erp_bc.py<br/>bronze → prata]
```

Sem BC, use `fonte_erp = sintetico`: o Databricks gera dados com o mesmo formato da API e tudo o resto funciona igual.

## 1. Preparar o Business Central

1. **Utilizador para a API**: no BC, abra *Utilizadores* e, no utilizador que vai usar, gere uma
   **Chave de Acesso ao Serviço Web** (ou use a password, se o servidor estiver em `NavUserPassword`).
   Para a leitura a partir do Databricks, crie de preferência um utilizador só de leitura.
2. **Configuração local**:

   ```powershell
   cd fontes\business_central\scripts
   Copy-Item config.exemplo.json config.json      # config.json está no .gitignore
   [Environment]::SetEnvironmentVariable('BC_CHAVE', '<chave>', 'User')   # abra um terminal novo depois
   ```

   Ajuste `urlBase` (`http://bcdemo:7048/BC`), `utilizador`, `nomeContainer` e `empresaModelo`.

## 2. Criar as empresas e os dados

```powershell
.\00_criar_empresas.ps1 -Perfil manufatura     # copia a CRONUS (precisa do BcContainerHelper) ou mostra os passos
.\01_carga_inicial.ps1 -Perfil manufatura      # categorias, artigos, fornecedores, clientes e stock inicial
.\02_incremental.ps1 -Perfil manufatura -Encomendas 10
.\03_agendar.ps1 -Perfil manufatura -IntervaloMinutos 60
```

Repita com `-Perfil retalho`. Os artigos vêm de
`bibliotecas/gerador/src/gerador_dados/dados/catalogo_<perfil>.json`, os mesmos que os geradores do Databricks usam,
por isso as vendas em loja (geradas) e o ERP (BC) falam dos mesmos artigos.

**Porquê copiar a CRONUS?** Uma empresa vazia não tem grupos de registo, séries de numeração nem configuração
contabilística, e o BC recusa registar faturas. A cópia traz essa configuração (e também os dados de demonstração).

**Ordens de produção**: a API v2.0 padrão não expõe produção. Os dados de produção e IoT da fábrica são gerados
no Databricks; o BC fornece vendas, compras, artigos e clientes.

## 3. Expor o BC ao Databricks (túnel)

O Databricks corre no Azure e não vê `http://bcdemo`. A opção recomendada é um **Cloudflare Tunnel** com
**Cloudflare Access** (precisa de um domínio gerido na Cloudflare):

```powershell
winget install Cloudflare.cloudflared
cloudflared tunnel login
cloudflared tunnel create bc-demo
cloudflared tunnel route dns bc-demo bc.<o-seu-dominio>
cloudflared tunnel run --url http://bcdemo:7048 bc-demo
```

Depois, em Cloudflare Zero Trust → Access → Applications, proteja `bc.<o-seu-dominio>` com uma política
**Service Auth** e crie um **Service Token** (client id + secret).

> ⚠️ Um *quick tunnel* (`cloudflared tunnel --url http://bcdemo:7048`) dá um URL `trycloudflare.com` público,
> protegido só pela autenticação Basic do BC. Use apenas para testes curtos e com um utilizador só de leitura.

## 4. Segredos no Databricks

```powershell
databricks secrets create-scope business_central
databricks secrets put-secret business_central url_base --string-value "https://bc.<o-seu-dominio>/BC"
databricks secrets put-secret business_central utilizador --string-value "<utilizador>"
databricks secrets put-secret business_central chave
databricks secrets put-secret business_central cf_client_id
databricks secrets put-secret business_central cf_client_secret
```

(Os comandos sem `--string-value` pedem o valor no terminal, para não ficar no histórico.)

## 5. Ligar o projeto ao BC

```powershell
cd industrias\manufatura\metalomecanica_vulcano
databricks bundle deploy -t dev --var="fonte_erp=bc"
databricks bundle run carga_inicial -t dev
```

A ingestão é **incremental** por `lastModifiedDateTime` (estado em `landing/_estado/erp_bc.json`) e usa `$expand`
para trazer as linhas das faturas. Na prata, os nomes passam para português e os artigos guardam o histórico
de preços (SCD tipo 2).

## Problemas comuns

| Sintoma | Causa provável |
|---|---|
| `401 Unauthorized` | `BC_CHAVE` errada, ou o utilizador não tem a chave de serviço web |
| `Empresa ... nao existe` | Corra `00_criar_empresas.ps1` ou confirme o nome em `config.json` |
| Erro ao registar faturas (grupos de registo) | Empresa criada vazia em vez de copiada da CRONUS |
| A data de registo não está no intervalo permitido | Ajuste *Permitir Registo De/Até* na Configuração Geral da Contabilidade |
| Databricks: `ConnectionError` | O túnel não está a correr, ou falta o service token do Cloudflare Access |
