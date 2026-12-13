"""ERP sintético com o MESMO formato da API v2.0 do Dynamics 365 Business Central.

Serve para correr os projetos sem Business Central (fonte_erp = "sintetico").
Como os nomes e a estrutura dos campos são iguais aos da API real
(customers, vendors, items, salesInvoices + salesInvoiceLines, ...),
as pipelines funcionam da mesma forma com dados reais ou sintéticos.

Perfis disponíveis: "manufatura", "retalho" (ficheiros dados/catalogo_<perfil>.json).
"""
from __future__ import annotations

from datetime import datetime, timedelta

from .. import pessoas
from ..aleatorio import Aleatorio, agora_utc, de_iso, iso
from ..pessoas import carregar_json

SEMENTE = "erp_bc"
ENTIDADES = ("customers", "vendors", "items", "salesInvoices", "purchaseInvoices")
FATURAS_VENDA_DIA = {"manufatura": 6, "retalho": 25}


def _bc_data_hora(valor: datetime) -> str:
    return iso(valor) + "Z"


def _catalogo(perfil: str) -> dict:
    return carregar_json(f"catalogo_{perfil}.json")


def _uuid(perfil: str, *chaves) -> str:
    return Aleatorio(SEMENTE, perfil, *chaves).uuid()


def items(perfil: str, instante: datetime, precos: dict | None = None) -> list[dict]:
    precos = precos or {}
    return [{
        "id": _uuid(perfil, "item", a["numero"]),
        "number": a["numero"],
        "displayName": a["descricao"],
        "type": "Inventory",
        "itemCategoryCode": a["categoria"],
        "blocked": False,
        "baseUnitOfMeasureCode": "UN",
        "unitPrice": precos.get(a["numero"], a["preco_venda"]),
        "unitCost": a["custo"],
        "lastModifiedDateTime": _bc_data_hora(instante),
    } for a in _catalogo(perfil)["artigos"]]


def customer(perfil: str, n: int, instante: datetime) -> dict:
    r = Aleatorio(SEMENTE, perfil, "customer", n)
    empresa = perfil == "manufatura"
    nome = pessoas.nome_empresa(r) if empresa else pessoas.nome_completo(r)
    loc = pessoas.localidade(r)
    return {
        "id": _uuid(perfil, "customer", n),
        "number": f"C{10000 + n}",
        "displayName": nome,
        "type": "Company" if empresa else "Person",
        "addressLine1": pessoas.morada(r),
        "city": loc["localidade"],
        "country": "PT",
        "postalCode": pessoas.codigo_postal(r, loc),
        "phoneNumber": pessoas.telefone(r),
        "email": pessoas.email(nome, r, "cliente.pt"),
        "taxRegistrationNumber": pessoas.nif(r, empresa=empresa),
        "creditLimit": float(r.choice([0, 5000, 10000, 25000, 50000])) if empresa else 0.0,
        "blocked": " ",
        "lastModifiedDateTime": _bc_data_hora(instante),
    }


def vendors(perfil: str, instante: datetime) -> list[dict]:
    resultado = []
    for n, nome in enumerate(_catalogo(perfil)["fornecedores"], start=1):
        r = Aleatorio(SEMENTE, perfil, "vendor", n)
        loc = pessoas.localidade(r)
        resultado.append({
            "id": _uuid(perfil, "vendor", n), "number": f"F{20000 + n}", "displayName": nome,
            "addressLine1": pessoas.morada(r), "city": loc["localidade"], "country": "PT",
            "postalCode": pessoas.codigo_postal(r, loc), "phoneNumber": pessoas.telefone(r),
            "taxRegistrationNumber": pessoas.nif(r, empresa=True), "blocked": " ",
            "lastModifiedDateTime": _bc_data_hora(instante),
        })
    return resultado


def _linhas(rng: Aleatorio, perfil: str, artigos: list[dict], documento: str, compra: bool) -> list[dict]:
    linhas = []
    for seq, artigo in enumerate(rng.sample(artigos, k=min(len(artigos), rng.randint(1, 5))), start=1):
        quantidade = rng.randint(1, 50) if perfil == "manufatura" or compra else rng.randint(1, 6)
        preco = artigo["custo"] if compra else artigo["preco_venda"]
        desconto = rng.choice([0, 0, 0, 5, 10]) if not compra else 0
        valor = round(quantidade * preco * (1 - desconto / 100), 2)
        linha = {
            "id": rng.uuid(), "documentId": documento, "sequence": seq * 10000,
            "itemId": _uuid(perfil, "item", artigo["numero"]), "lineType": "Item",
            "lineObjectNumber": artigo["numero"], "description": artigo["descricao"],
            "unitOfMeasureCode": "UN", "quantity": quantidade, "discountPercent": desconto,
            "amountExcludingTax": valor, "taxPercent": 23, "amountIncludingTax": round(valor * 1.23, 2),
        }
        linha["directUnitCost" if compra else "unitPrice"] = preco
        linhas.append(linha)
    return linhas


def _fatura(rng: Aleatorio, perfil: str, n: int, instante: datetime, compra: bool, num_clientes: int) -> dict:
    cat = _catalogo(perfil)
    artigos = [a for a in cat["artigos"] if compra or a["popularidade"] > 0]
    if compra:
        num_parceiro = rng.randint(1, len(cat["fornecedores"]))
        parceiro = {"id": _uuid(perfil, "vendor", num_parceiro), "number": f"F{20000 + num_parceiro}",
                    "displayName": cat["fornecedores"][num_parceiro - 1]}
    else:
        num_parceiro = rng.randint(1, num_clientes)
        parceiro = customer(perfil, num_parceiro, instante)
    documento = _uuid(perfil, "compra" if compra else "venda", n)
    linhas = _linhas(rng, perfil, artigos, documento, compra)
    base = sum(l["amountExcludingTax"] for l in linhas)
    cabecalho = {
        "id": documento,
        "number": f"{'FC' if compra else 'FV'}{instante:%y}-{n:06d}",
        "invoiceDate": instante.date().isoformat(),
        "postingDate": instante.date().isoformat(),
        "dueDate": (instante + timedelta(days=30)).date().isoformat(),
        "currencyCode": "EUR",
        "status": "Open",
        "totalAmountExcludingTax": round(base, 2),
        "totalTaxAmount": round(base * 0.23, 2),
        "totalAmountIncludingTax": round(base * 1.23, 2),
        "lastModifiedDateTime": _bc_data_hora(instante),
    }
    if compra:
        cabecalho.update(vendorId=parceiro["id"], vendorNumber=parceiro["number"], vendorName=parceiro["displayName"],
                         vendorInvoiceNumber=f"EXT-{rng.randint(10000, 99999)}", purchaseInvoiceLines=linhas)
    else:
        cabecalho.update(customerId=parceiro["id"], customerNumber=parceiro["number"],
                         customerName=parceiro["displayName"], salesInvoiceLines=linhas)
    return cabecalho


def _faturas_janela(rng, perfil, estado, inicio, fim):
    dias = (fim - inicio).total_seconds() / 86_400
    vendas, compras = [], []
    for _ in range(rng.poisson(FATURAS_VENDA_DIA[perfil] * dias)):
        estado["num_faturas_venda"] += 1
        vendas.append(_fatura(rng, perfil, estado["num_faturas_venda"], rng.data_hora_com_perfil(inicio, fim),
                              False, estado["num_clientes"]))
    for _ in range(rng.poisson(FATURAS_VENDA_DIA[perfil] / 5 * dias)):
        estado["num_faturas_compra"] += 1
        compras.append(_fatura(rng, perfil, estado["num_faturas_compra"], rng.data_hora_com_perfil(inicio, fim),
                               True, estado["num_clientes"]))
    return vendas, compras


def gerar_inicial(destino, perfil: str, dias: int = 60, agora: datetime | None = None) -> dict:
    agora = agora or agora_utc()
    inicio = agora - timedelta(days=dias)
    num_clientes = _catalogo(perfil)["num_clientes"]
    destino("items", items(perfil, inicio))
    destino("vendors", vendors(perfil, inicio))
    destino("customers", [customer(perfil, n, inicio) for n in range(1, num_clientes + 1)])
    estado = {"dominio": "erp_bc", "perfil": perfil, "versao": 1, "num_clientes": num_clientes,
              "num_faturas_venda": 0, "num_faturas_compra": 0, "precos": {}, "ultimo_instante": iso(agora)}
    rng = Aleatorio(SEMENTE, perfil, "inicial", iso(agora))
    vendas, compras = _faturas_janela(rng, perfil, estado, inicio, agora)
    destino("salesInvoices", vendas)
    destino("purchaseInvoices", compras)
    return estado


def gerar_incremental(destino, estado: dict, agora: datetime | None = None, max_horas: int = 48) -> dict:
    agora = agora or agora_utc()
    perfil = estado["perfil"]
    inicio = max(de_iso(estado["ultimo_instante"]), agora - timedelta(hours=max_horas))
    if agora <= inicio:
        return estado
    dias = (agora - inicio).total_seconds() / 86_400
    rng = Aleatorio(SEMENTE, perfil, "incremental", iso(agora))

    # novos clientes e alteração de limite de crédito (CDC em dados mestre)
    novos = []
    for _ in range(rng.poisson(0.5 * dias)):
        estado["num_clientes"] += 1
        novos.append(customer(perfil, estado["num_clientes"], rng.data_hora_entre(inicio, agora)))
    if rng.talvez(min(1.0, 0.5 * dias)):
        alterado = customer(perfil, rng.randint(1, estado["num_clientes"]), agora)
        alterado["creditLimit"] = float(rng.choice([5000, 10000, 25000, 50000, 75000]))
        novos.append(alterado)
    destino("customers", novos)

    # alterações de preço (SCD tipo 2 nos artigos)
    for artigo in _catalogo(perfil)["artigos"]:
        if rng.talvez(0.02 * dias):
            atual = estado["precos"].get(artigo["numero"], artigo["preco_venda"])
            estado["precos"][artigo["numero"]] = round(atual * rng.uniform(0.97, 1.08), 2)
    if estado["precos"]:
        destino("items", [i for i in items(perfil, agora, estado["precos"]) if i["number"] in estado["precos"]])

    vendas, compras = _faturas_janela(rng, perfil, estado, inicio, agora)
    destino("salesInvoices", vendas)
    destino("purchaseInvoices", compras)
    estado["ultimo_instante"] = iso(agora)
    return estado
