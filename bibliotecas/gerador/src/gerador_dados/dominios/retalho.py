"""Retalho Mar & Serra - cadeia de supermercados (lojas físicas + online).

Os artigos, fornecedores, compras e vendas online vivem no ERP (Business
Central ou gerador erp_bc). Aqui geram-se os dados das lojas e do site:

  lojas          cadastro das lojas
  vendas_pos     talões de caixa com linhas aninhadas (alto volume, streaming)
  stock_lojas    fotografia diária do stock por loja e artigo
  promocoes      promoções semanais por artigo
  eventos_web    clickstream do site (visualizações, carrinho, compra)

Sinais escondidos: sazonalidade semanal/horária, efeito das promoções nas
vendas, pares de artigos comprados juntos (cabaz) e ruturas de stock que
impedem vendas (vendas perdidas).
"""
from __future__ import annotations

from datetime import date, datetime, timedelta

from ..aleatorio import Aleatorio, agora_utc, de_iso, horas_entre, iso
from ..pessoas import carregar_json

SEMENTE = "retalho_mar_serra"
EPOCA = date(2020, 1, 6)
TALOES_DIA_BASE = 160
FATOR_DIA_SEMANA = [0.9, 0.85, 0.9, 1.0, 1.2, 1.5, 1.1]
PERFIL_LOJA = [0, 0, 0, 0, 0, 0, 0, 0, 0.5, 0.8, 1.0, 1.2, 1.5, 1.3, 1.0, 0.9, 1.0, 1.3, 1.7, 1.6, 1.1, 0.6, 0, 0]
MEIOS_PAGAMENTO = {"cartao_debito": 0.5, "cartao_credito": 0.15, "numerario": 0.2, "mbway": 0.15}


def catalogo() -> dict:
    return carregar_json("catalogo_retalho.json")


def lojas() -> list[dict]:
    locs = {l["localidade"]: l for l in carregar_json("nomes_pt.json")["localidades"]}
    resultado = []
    for loja in catalogo()["lojas"]:
        loc = locs.get(loja["localidade"], {})
        r = Aleatorio(SEMENTE, "loja", loja["id_loja"])
        resultado.append({**loja, "distrito": loc.get("distrito"), "latitude": loc.get("latitude"),
                          "longitude": loc.get("longitude"),
                          "data_abertura": date(r.randint(1998, 2022), r.randint(1, 12), 1).isoformat()})
    return resultado


def _semana(dia: date) -> int:
    return (dia - EPOCA).days // 7


def promocao(numero_artigo: str, dia: date) -> float:
    """Desconto (0 a 1) em vigor para o artigo nessa semana."""
    r = Aleatorio(SEMENTE, "promo", numero_artigo, _semana(dia))
    return r.choice([0.15, 0.2, 0.3]) if r.talvez(0.1) else 0.0


def em_rutura(id_loja: int, numero_artigo: str, dia: date) -> bool:
    return Aleatorio(SEMENTE, "rutura", id_loja, numero_artigo, dia.isoformat()).talvez(0.03)


def _pesos(dia: date) -> dict:
    return {a["numero"]: a["popularidade"] * (2.2 if promocao(a["numero"], dia) else 1.0) for a in catalogo()["artigos"]}


def _talao(rng: Aleatorio, loja: dict, instante: datetime, pesos: dict, precos: dict, complementos: dict) -> dict | None:
    dia = instante.date()
    escolhidos: dict[str, int] = {}
    for _ in range(1 + rng.poisson(3.5)):
        artigo = rng.ponderado(pesos)
        escolhidos[artigo] = escolhidos.get(artigo, 0) + (1 if rng.random() < 0.8 else rng.randint(2, 4))
        for par in complementos.get(artigo, []):
            if rng.talvez(0.35):
                escolhidos[par] = escolhidos.get(par, 0) + 1
    linhas = []
    for numero, quantidade in escolhidos.items():
        if em_rutura(loja["id_loja"], numero, dia):
            continue  # venda perdida
        desconto = promocao(numero, dia)
        linhas.append({"numero_artigo": numero, "quantidade": quantidade, "preco_unitario": precos[numero],
                       "desconto_pct": desconto,
                       "valor_linha": round(quantidade * precos[numero] * (1 - desconto), 2)})
    if not linhas:
        return None
    return {
        "id_talao": rng.uuid(),
        "id_loja": loja["id_loja"],
        "data_hora": iso(instante),
        "id_cliente_fidelizacao": rng.randint(1, 20_000) if rng.talvez(0.45) else None,
        "meio_pagamento": rng.ponderado(MEIOS_PAGAMENTO),
        "linhas": linhas,
        "valor_total": round(sum(l["valor_linha"] for l in linhas), 2),
    }


def stock_dia(dia: date) -> list[dict]:
    artigos = catalogo()["artigos"]
    total_pop = sum(a["popularidade"] for a in artigos)
    registos = []
    for loja in lojas():
        vendas_dia = TALOES_DIA_BASE * loja["trafego"] * 4.5
        for a in artigos:
            r = Aleatorio(SEMENTE, "stock", loja["id_loja"], a["numero"], dia.isoformat())
            media = vendas_dia * a["popularidade"] / total_pop
            ponto = max(5, int(media * 3))
            stock = 0 if em_rutura(loja["id_loja"], a["numero"], dia) else max(1, int(r.gauss(media * 6, media * 2)))
            registos.append({"data": dia.isoformat(), "id_loja": loja["id_loja"], "numero_artigo": a["numero"],
                             "stock_disponivel": stock, "ponto_encomenda": ponto, "stock_maximo": ponto * 4})
    return registos


def _eventos_web(rng: Aleatorio, inicio: datetime, fim: datetime, pesos: dict) -> list[dict]:
    eventos = []
    for hora in horas_entre(inicio, fim):
        ini, f = max(hora, inicio), min(hora + timedelta(hours=1), fim)
        fracao = (f - ini).total_seconds() / 3600
        for _ in range(rng.poisson(25 * fracao * (PERFIL_LOJA[hora.hour] + 0.2))):
            sessao, instante = rng.uuid(), rng.data_hora_entre(ini, f)
            base = {"id_sessao": sessao, "id_cliente": rng.randint(1, 20_000) if rng.talvez(0.3) else None,
                    "dispositivo": rng.ponderado({"telemovel": 0.65, "computador": 0.3, "tablet": 0.05}),
                    "origem_trafego": rng.ponderado({"organico": 0.4, "pago": 0.25, "email": 0.15, "redes_sociais": 0.2})}
            artigos = [rng.ponderado(pesos) for _ in range(rng.randint(1, 6))]
            for artigo in artigos:
                instante += timedelta(seconds=rng.randint(5, 90))
                eventos.append({**base, "id_evento": rng.uuid(), "data_hora": iso(instante),
                                "tipo_evento": "visualizacao_produto", "numero_artigo": artigo})
            if rng.talvez(0.3):
                instante += timedelta(seconds=rng.randint(5, 60))
                eventos.append({**base, "id_evento": rng.uuid(), "data_hora": iso(instante),
                                "tipo_evento": "adicionar_carrinho", "numero_artigo": artigos[-1]})
                if rng.talvez(0.35):
                    instante += timedelta(seconds=rng.randint(30, 300))
                    eventos.append({**base, "id_evento": rng.uuid(), "data_hora": iso(instante),
                                    "tipo_evento": "compra", "numero_artigo": artigos[-1]})
    return eventos


def gerar_janela(destino, inicio: datetime, fim: datetime) -> None:
    rng = Aleatorio(SEMENTE, "janela", iso(inicio), iso(fim))
    cat = catalogo()
    precos = {a["numero"]: a["preco_venda"] for a in cat["artigos"]}
    complementos: dict[str, list] = {}
    for a, b in cat["complementos"]:
        complementos.setdefault(a, []).append(b)
    taloes, pesos_dia = [], {}
    for hora in horas_entre(inicio, fim):
        ini, f = max(hora, inicio), min(hora + timedelta(hours=1), fim)
        fracao = (f - ini).total_seconds() / 3600
        pesos = pesos_dia.setdefault(hora.date(), _pesos(hora.date()))
        for loja in lojas():
            media = TALOES_DIA_BASE * loja["trafego"] * FATOR_DIA_SEMANA[hora.weekday()] * PERFIL_LOJA[hora.hour] / sum(PERFIL_LOJA)
            for _ in range(rng.poisson(media * fracao)):
                talao = _talao(rng, loja, rng.data_hora_entre(ini, f), pesos, precos, complementos)
                if talao:
                    taloes.append(talao)
    destino("vendas_pos", taloes)
    destino("eventos_web", _eventos_web(rng, inicio, fim, _pesos(inicio.date())))


def _promocoes_semana(dia: date) -> list[dict]:
    segunda = dia - timedelta(days=dia.weekday())
    return [{"numero_artigo": a["numero"], "inicio": segunda.isoformat(),
             "fim": (segunda + timedelta(days=6)).isoformat(), "desconto_pct": promocao(a["numero"], segunda)}
            for a in catalogo()["artigos"] if promocao(a["numero"], segunda)]


def gerar_inicial(destino, dias: int = 45, agora: datetime | None = None) -> dict:
    agora = agora or agora_utc()
    inicio = (agora - timedelta(days=dias)).replace(hour=0, minute=0, second=0)
    destino("lojas", lojas())
    dia = inicio.date()
    while dia <= agora.date():
        destino("stock_lojas", stock_dia(dia))
        if dia.weekday() == 0 or dia == inicio.date():
            destino("promocoes", _promocoes_semana(dia))
        ini = datetime(dia.year, dia.month, dia.day)
        gerar_janela(destino, max(ini, inicio), min(ini + timedelta(days=1), agora))
        dia += timedelta(days=1)
    return {"dominio": "retalho", "versao": 1, "ultimo_instante": iso(agora), "ultimo_dia_stock": agora.date().isoformat()}


def gerar_incremental(destino, estado: dict, agora: datetime | None = None, max_horas: int = 48) -> dict:
    agora = agora or agora_utc()
    inicio = max(de_iso(estado["ultimo_instante"]), agora - timedelta(hours=max_horas))
    if agora <= inicio:
        return estado
    dia = date.fromisoformat(estado["ultimo_dia_stock"]) + timedelta(days=1)
    while dia <= agora.date():
        destino("stock_lojas", stock_dia(dia))
        if dia.weekday() == 0:
            destino("promocoes", _promocoes_semana(dia))
        dia += timedelta(days=1)
    gerar_janela(destino, inicio, agora)
    estado.update(ultimo_instante=iso(agora), ultimo_dia_stock=agora.date().isoformat())
    return estado
