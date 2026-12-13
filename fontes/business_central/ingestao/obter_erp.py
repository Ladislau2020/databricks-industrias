# Databricks notebook source
# MAGIC %md
# MAGIC # Business Central → landing (ERP)
# MAGIC
# MAGIC Escreve os dados do ERP em `/Volumes/<catalogo>/<empresa>_bronze/landing/erp/<entidade>/`,
# MAGIC com o **formato da API v2.0 do Business Central**. Há duas fontes possíveis:
# MAGIC
# MAGIC | `fonte_erp` | O que faz |
# MAGIC |---|---|
# MAGIC | `sintetico` | Gera dados com o mesmo formato da API (não precisa de BC). Ideal para começar. |
# MAGIC | `bc` | Lê o teu Business Central através da API v2.0 (via túnel), de forma **incremental** pelo `lastModifiedDateTime`. |
# MAGIC
# MAGIC Para `bc`, crie o secret scope `business_central` com as chaves `url_base`, `utilizador`, `chave`
# MAGIC (e, se usar Cloudflare Access, `cf_client_id` e `cf_client_secret`). Ver `docs/business_central.md`.

# COMMAND ----------

dbutils.widgets.text("catalogo", "manufatura_dev")
dbutils.widgets.text("empresa", "metalomecanica_vulcano")
dbutils.widgets.dropdown("fonte_erp", "sintetico", ["sintetico", "bc"])
dbutils.widgets.dropdown("perfil", "manufatura", ["manufatura", "retalho"])
dbutils.widgets.text("empresa_bc", "Metalomecanica Vulcano")
dbutils.widgets.text("escopo_segredos", "business_central")
dbutils.widgets.text("dias", "60")
dbutils.widgets.text("max_horas", "48")

catalogo = dbutils.widgets.get("catalogo")
empresa = dbutils.widgets.get("empresa")
fonte = dbutils.widgets.get("fonte_erp")

# COMMAND ----------

import os, sys

_p = os.getcwd()
while _p != os.path.dirname(_p) and not os.path.isdir(os.path.join(_p, "bibliotecas")):
    _p = os.path.dirname(_p)
sys.path.insert(0, os.path.join(_p, "bibliotecas", "gerador", "src"))

from gerador_dados.armazenamento import escritor_para, escrever_jsonl, gravar_estado, ler_estado
from gerador_dados.configuracao import caminho_estado, caminho_landing

landing_erp = f"{caminho_landing(catalogo, empresa)}/erp"
ficheiro_estado = caminho_estado(catalogo, empresa, f"erp_{fonte}")
estado = ler_estado(ficheiro_estado)
contador = {}

# COMMAND ----------

# MAGIC %md ## Fonte sintética

# COMMAND ----------

if fonte == "sintetico":
    from gerador_dados.dominios import erp_bc

    destino = escritor_para(landing_erp, contador)
    if estado is None:
        estado = erp_bc.gerar_inicial(destino, dbutils.widgets.get("perfil"), dias=int(dbutils.widgets.get("dias")))
    else:
        estado = erp_bc.gerar_incremental(destino, estado, max_horas=int(dbutils.widgets.get("max_horas")))
    gravar_estado(ficheiro_estado, estado)

# COMMAND ----------

# MAGIC %md ## Fonte Business Central (API v2.0, incremental)

# COMMAND ----------

ENTIDADES_BC = {
    "customers": None,
    "vendors": None,
    "items": None,
    "salesInvoices": "salesInvoiceLines",
    "purchaseInvoices": "purchaseInvoiceLines",
}

if fonte == "bc":
    import requests

    escopo = dbutils.widgets.get("escopo_segredos")

    def segredo(chave, obrigatorio=True):
        try:
            return dbutils.secrets.get(escopo, chave)
        except Exception:
            if obrigatorio:
                raise
            return None

    api = segredo("url_base").rstrip("/") + "/api/v2.0"
    sessao = requests.Session()
    sessao.auth = (segredo("utilizador"), segredo("chave"))
    sessao.headers["Accept"] = "application/json"
    if segredo("cf_client_id", False):
        sessao.headers["CF-Access-Client-Id"] = segredo("cf_client_id")
        sessao.headers["CF-Access-Client-Secret"] = segredo("cf_client_secret")

    def obter(url, params=None):
        resposta = sessao.get(url, params=params, timeout=120)
        resposta.raise_for_status()
        return resposta.json()

    nome_bc = dbutils.widgets.get("empresa_bc")
    empresas = obter(f"{api}/companies", {"$filter": f"name eq '{nome_bc}'"})["value"]
    if not empresas:
        raise RuntimeError(f"Empresa '{nome_bc}' não encontrada no Business Central.")
    url_empresa = f"{api}/companies({empresas[0]['id']})"

    estado = estado or {"fonte": "bc", "empresa_bc": nome_bc, "marcas": {}}
    for entidade, expandir in ENTIDADES_BC.items():
        params = {}
        desde = estado["marcas"].get(entidade)
        if desde:
            # "ge" em vez de "gt": pode repetir registos na fronteira, o AUTO CDC elimina duplicados
            params["$filter"] = f"lastModifiedDateTime ge {desde}"
        if expandir:
            params["$expand"] = expandir
        url, maior = f"{url_empresa}/{entidade}", desde
        while url:
            pagina = obter(url, params)
            registos = pagina.get("value", [])
            if registos:
                escrever_jsonl(registos, f"{landing_erp}/{entidade}")
                contador[entidade] = contador.get(entidade, 0) + len(registos)
                maior = max([maior or ""] + [r.get("lastModifiedDateTime", "") for r in registos])
            url, params = pagina.get("@odata.nextLink"), None
        if maior:
            estado["marcas"][entidade] = maior
    gravar_estado(ficheiro_estado, estado)

# COMMAND ----------

print(f"Fonte: {fonte} → {landing_erp}")
for entidade, n in sorted(contador.items()):
    print(f"  {entidade:<18} {n:>8,}")
