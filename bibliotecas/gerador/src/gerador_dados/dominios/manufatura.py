"""Metalomecânica Vulcano - chão de fábrica (IoT, produção, manutenção).

Os dados ERP (clientes, artigos, faturas) vêm do Business Central ou do
gerador erp_bc. Aqui geram-se os dados operacionais da fábrica:

  maquinas            cadastro das máquinas por linha de produção
  leituras_sensores   telemetria a cada 5 minutos (temperatura, vibração, ...)
  producao            contagens horárias por máquina (base para o OEE)
  eventos_avaria      avarias com início, fim e componente
  ordens_manutencao   manutenção preventiva e corretiva

Sinal escondido: nas 48 horas antes de uma avaria, a vibração e a
temperatura sobem e a taxa de rejeição aumenta (manutenção preditiva).
As avarias são determinísticas por (máquina, semana), por isso a carga
inicial e as execuções incrementais são coerentes entre si.
"""
from __future__ import annotations

from datetime import datetime, timedelta

from ..aleatorio import Aleatorio, agora_utc, de_iso, iso
from ..pessoas import carregar_json

SEMENTE = "metalomecanica_vulcano"
EPOCA = datetime(2020, 1, 6)  # uma segunda-feira

TIPOS = {
    "Corte Laser": {"temperatura": 38.0, "vibracao": 1.2, "pressao": 6.0, "rpm": 0, "consumo_kw": 22.0, "cadencia": 40,
                    "componentes": ["Fonte laser", "Lente de focagem", "Sistema de refrigeração"]},
    "Quinagem": {"temperatura": 45.0, "vibracao": 2.0, "pressao": 180.0, "rpm": 0, "consumo_kw": 15.0, "cadencia": 60,
                 "componentes": ["Bomba hidráulica", "Válvula proporcional", "Régua de encosto"]},
    "Soldadura Robotizada": {"temperatura": 55.0, "vibracao": 0.8, "pressao": 4.0, "rpm": 0, "consumo_kw": 12.0,
                             "cadencia": 20, "componentes": ["Tocha", "Alimentador de arame", "Servomotor eixo 3"]},
    "Maquinação CNC": {"temperatura": 42.0, "vibracao": 2.5, "pressao": 8.0, "rpm": 8000, "consumo_kw": 18.0,
                       "cadencia": 15, "componentes": ["Rolamento do spindle", "Trocador de ferramentas", "Bomba de refrigerante"]},
    "Pintura": {"temperatura": 60.0, "vibracao": 0.6, "pressao": 3.0, "rpm": 1200, "consumo_kw": 25.0, "cadencia": 50,
                "componentes": ["Queimador da estufa", "Ventilador de extração", "Pistola eletrostática"]},
}
LINHAS = {
    "Linha 1 - Chapa": ["Corte Laser", "Corte Laser", "Quinagem", "Quinagem"],
    "Linha 2 - Estruturas": ["Corte Laser", "Soldadura Robotizada", "Soldadura Robotizada", "Pintura"],
    "Linha 3 - Maquinação": ["Maquinação CNC", "Maquinação CNC", "Maquinação CNC", "Maquinação CNC", "Pintura"],
}
FABRICANTES = ["Ferrotec", "Iberomaq", "Prensas Atlas", "RoboWeld", "Precisão CNC", "Termolac"]
CATEGORIA_POR_LINHA = {"Linha 1 - Chapa": "MV-CHAPA", "Linha 2 - Estruturas": "MV-ESTRUT", "Linha 3 - Maquinação": "MV-MAQ"}


def maquinas() -> list[dict]:
    resultado, n = [], 0
    for linha, tipos in LINHAS.items():
        for tipo in tipos:
            n += 1
            r = Aleatorio(SEMENTE, "maquina", n)
            resultado.append({
                "id_maquina": f"MQ-{n:02d}",
                "nome": f"{tipo} {n:02d}",
                "tipo": tipo,
                "linha": linha,
                "fabricante": r.choice(FABRICANTES),
                "ano_instalacao": r.randint(2008, 2023),
                "potencia_kw": round(TIPOS[tipo]["consumo_kw"] * r.uniform(1.2, 1.6), 1),
                "risco_avaria_semanal": round(r.uniform(0.12, 0.45), 3),
            })
    return resultado


def _turno_ativo(t: datetime) -> bool:
    return t.weekday() < 5 and 6 <= t.hour < 22


def falhas_semana(maquina: dict, semana: int) -> list[tuple[datetime, float]]:
    r = Aleatorio(SEMENTE, "falha", maquina["id_maquina"], semana)
    if not r.talvez(maquina["risco_avaria_semanal"]):
        return []
    inicio = EPOCA + timedelta(weeks=semana, seconds=int(r.uniform(0, 7 * 86_400)))
    return [(inicio, round(r.uniform(2, 10), 2))]


def _falhas_proximas(maquina: dict, t: datetime) -> list[tuple[datetime, float]]:
    semana = (t - EPOCA).days // 7
    return [f for s in (semana - 1, semana, semana + 1) for f in falhas_semana(maquina, s)]


def estado_em(maquina: dict, t: datetime) -> tuple[bool, float | None]:
    """(está avariada?, horas até à próxima avaria ou None)."""
    proxima = None
    for inicio, duracao in _falhas_proximas(maquina, t):
        if inicio <= t < inicio + timedelta(hours=duracao):
            return True, 0.0
        if inicio > t:
            horas = (inicio - t).total_seconds() / 3600
            proxima = horas if proxima is None else min(proxima, horas)
    return False, proxima


def _degradacao(horas_ate_falha: float | None) -> float:
    return 0.0 if horas_ate_falha is None or horas_ate_falha > 48 else 1 - horas_ate_falha / 48


def leitura(maquina: dict, t: datetime, rng: Aleatorio) -> dict:
    base = TIPOS[maquina["tipo"]]
    avariada, horas = estado_em(maquina, t)
    d = _degradacao(horas)
    ativo = _turno_ativo(t) and not avariada
    fator = 1.0 if ativo else 0.35
    return {
        "id_maquina": maquina["id_maquina"],
        "data_hora": iso(t),
        "estado": "avariada" if avariada else ("producao" if ativo else "inativa"),
        "temperatura_c": round(base["temperatura"] * fator * (1 + 0.35 * d) + rng.gauss(0, 0.8), 2),
        "vibracao_mm_s": round(max(0.0, base["vibracao"] * fator * (1 + 1.8 * d * d) + rng.gauss(0, 0.08)), 3),
        "pressao_bar": round(base["pressao"] * fator * (1 - 0.1 * d) + rng.gauss(0, base["pressao"] * 0.01), 2),
        "rpm": int(base["rpm"] * fator * (1 - 0.05 * d)) if base["rpm"] else 0,
        "consumo_kw": round(base["consumo_kw"] * fator * (1 + 0.2 * d) + rng.gauss(0, 0.3), 2),
    }


def _artigos_por_categoria() -> dict:
    catalogo = carregar_json("catalogo_manufatura.json")
    resultado = {}
    for artigo in catalogo["artigos"]:
        resultado.setdefault(artigo["categoria"], []).append(artigo["numero"])
    return resultado


def producao_hora(maquina: dict, hora: datetime, rng: Aleatorio) -> dict | None:
    if not _turno_ativo(hora):
        return None
    paragem = sum(15 for q in range(4) if estado_em(maquina, hora + timedelta(minutes=15 * q))[0])
    paragem = min(60, paragem + (rng.randint(0, 6) if rng.talvez(0.3) else 0))
    d = _degradacao(estado_em(maquina, hora)[1])
    cadencia = TIPOS[maquina["tipo"]]["cadencia"]
    produzidas = int(cadencia * (60 - paragem) / 60 * rng.uniform(0.85, 1.0) * (1 - 0.15 * d))
    rejeitadas = sum(1 for _ in range(produzidas) if rng.random() < 0.015 + 0.09 * d)
    artigos = _artigos_por_categoria()[CATEGORIA_POR_LINHA[maquina["linha"]]]
    artigo = Aleatorio(SEMENTE, "artigo_dia", maquina["id_maquina"], hora.date().isoformat()).choice(artigos)
    return {
        "id_maquina": maquina["id_maquina"],
        "hora": iso(hora),
        "id_ordem_producao": f"OP-{hora:%Y%m%d}-{maquina['id_maquina']}",
        "numero_artigo": artigo,
        "pecas_planeadas": cadencia,
        "pecas_boas": produzidas - rejeitadas,
        "pecas_rejeitadas": rejeitadas,
        "minutos_paragem": paragem,
    }


def gerar_janela(destino, inicio: datetime, fim: datetime, intervalo_min: int = 5) -> None:
    rng = Aleatorio(SEMENTE, "janela", iso(inicio), iso(fim))
    leituras, producao, avarias, ordens = [], [], [], []
    for maquina in maquinas():
        # telemetria em instantes alinhados ao intervalo
        t = inicio.replace(second=0, microsecond=0)
        t += timedelta(minutes=(-t.minute) % intervalo_min)
        if t < inicio:
            t += timedelta(minutes=intervalo_min)
        while t < fim:
            leituras.append(leitura(maquina, t, rng))
            t += timedelta(minutes=intervalo_min)
        # produção horária (horas cheias dentro da janela)
        hora = inicio.replace(minute=0, second=0, microsecond=0)
        if hora < inicio:
            hora += timedelta(hours=1)
        while hora < fim:
            registo = producao_hora(maquina, hora, rng)
            if registo:
                producao.append(registo)
            hora += timedelta(hours=1)
        # avarias que começaram na janela (+ ordem de manutenção corretiva)
        semanas = range((inicio - EPOCA).days // 7, (fim - EPOCA).days // 7 + 1)
        for s in semanas:
            for comeco, duracao in falhas_semana(maquina, s):
                if inicio <= comeco < fim:
                    r = Aleatorio(SEMENTE, "avaria", maquina["id_maquina"], s)
                    componente = r.choice(TIPOS[maquina["tipo"]]["componentes"])
                    id_avaria = f"AV-{maquina['id_maquina']}-{s}"
                    avarias.append({
                        "id_avaria": id_avaria, "id_maquina": maquina["id_maquina"],
                        "inicio": iso(comeco), "fim": iso(comeco + timedelta(hours=duracao)),
                        "duracao_horas": duracao, "componente": componente,
                        "causa": r.choice(["desgaste", "sobreaquecimento", "falha elétrica", "lubrificação insuficiente"]),
                        "custo_reparacao": round(r.uniform(150, 4500), 2),
                    })
                    ordens.append({
                        "id_ordem": f"OM-C-{id_avaria}", "id_maquina": maquina["id_maquina"], "tipo": "corretiva",
                        "data_abertura": iso(comeco), "data_fecho": iso(comeco + timedelta(hours=duracao)),
                        "descricao": f"Reparação: {componente}", "id_avaria": id_avaria,
                    })
            # preventiva: segunda-feira às 07:00, de 4 em 4 semanas por máquina
            segunda = EPOCA + timedelta(weeks=s, hours=7)
            if inicio <= segunda < fim and (s + int(maquina["id_maquina"][-2:])) % 4 == 0:
                ordens.append({
                    "id_ordem": f"OM-P-{maquina['id_maquina']}-{s}", "id_maquina": maquina["id_maquina"],
                    "tipo": "preventiva", "data_abertura": iso(segunda), "data_fecho": iso(segunda + timedelta(hours=2)),
                    "descricao": "Inspeção e lubrificação programada", "id_avaria": None,
                })
    destino("leituras_sensores", leituras)
    destino("producao", producao)
    destino("eventos_avaria", avarias)
    destino("ordens_manutencao", ordens)


def gerar_inicial(destino, dias: int = 21, agora: datetime | None = None) -> dict:
    agora = agora or agora_utc()
    inicio = (agora - timedelta(days=dias)).replace(minute=0, second=0)
    destino("maquinas", maquinas())
    for d in range(dias + 1):
        ini = inicio + timedelta(days=d)
        if ini >= agora:
            break
        gerar_janela(destino, ini, min(ini + timedelta(days=1), agora))
    return {"dominio": "manufatura", "versao": 1, "ultimo_instante": iso(agora)}


def gerar_incremental(destino, estado: dict, agora: datetime | None = None, max_horas: int = 48) -> dict:
    agora = agora or agora_utc()
    inicio = max(de_iso(estado["ultimo_instante"]), agora - timedelta(hours=max_horas))
    if agora > inicio:
        gerar_janela(destino, inicio, agora)
        estado["ultimo_instante"] = iso(agora)
    return estado
