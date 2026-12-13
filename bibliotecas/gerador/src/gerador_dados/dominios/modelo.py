"""Modelo de gerador de domínio - copie este ficheiro para <empresa>.py e adapte.

Regras que os geradores deste repositório seguem:
  1. Determinismo por entidade: Aleatorio(SEMENTE, "tipo", id) dá sempre os mesmos atributos.
  2. gerar_inicial(destino, ...) escreve o histórico e devolve um dicionário de estado (JSON).
  3. gerar_incremental(destino, estado, ...) gera só a janela [ultimo_instante, agora) e devolve o novo estado.
  4. Os factos têm um identificador único; os dados mestre têm data_atualizacao (para AUTO CDC).
  5. Esconder "sinais" nos dados (tendências, sazonalidade, anomalias) para os casos de uso terem algo a descobrir.
"""
from __future__ import annotations

from datetime import datetime, timedelta

from .. import pessoas
from ..aleatorio import Aleatorio, agora_utc, de_iso, iso

SEMENTE = "modelo"


def cliente(id_cliente: int, criado_em: datetime) -> dict:
    r = Aleatorio(SEMENTE, "cliente", id_cliente)
    nome = pessoas.nome_completo(r)
    loc = pessoas.localidade(r)
    return {"id_cliente": id_cliente, "nome": nome, "email": pessoas.email(nome, r), "localidade": loc["localidade"],
            "segmento": r.ponderado({"A": 0.2, "B": 0.5, "C": 0.3}), "data_atualizacao": iso(criado_em)}


def eventos(rng: Aleatorio, num_clientes: int, inicio: datetime, fim: datetime, por_dia: float = 300) -> list[dict]:
    dias = (fim - inicio).total_seconds() / 86_400
    return [{
        "id_evento": rng.uuid(),
        "id_cliente": rng.randint(1, num_clientes),
        "data_hora": iso(rng.data_hora_com_perfil(inicio, fim)),
        "tipo": rng.ponderado({"visita": 0.7, "compra": 0.2, "reclamacao": 0.1}),
        "valor": round(rng.lognormvariate(3, 0.8), 2),
    } for _ in range(rng.poisson(por_dia * dias))]


def gerar_inicial(destino, num_clientes: int = 500, dias: int = 30, agora: datetime | None = None) -> dict:
    agora = agora or agora_utc()
    inicio = agora - timedelta(days=dias)
    destino("clientes", [cliente(i, inicio) for i in range(1, num_clientes + 1)])
    rng = Aleatorio(SEMENTE, "inicial", iso(agora))
    for d in range(dias):
        destino("eventos", eventos(rng, num_clientes, inicio + timedelta(days=d), min(inicio + timedelta(days=d + 1), agora)))
    return {"dominio": SEMENTE, "versao": 1, "num_clientes": num_clientes, "ultimo_instante": iso(agora)}


def gerar_incremental(destino, estado: dict, agora: datetime | None = None, max_horas: int = 48) -> dict:
    agora = agora or agora_utc()
    inicio = max(de_iso(estado["ultimo_instante"]), agora - timedelta(hours=max_horas))
    if agora <= inicio:
        return estado
    rng = Aleatorio(SEMENTE, "incremental", iso(agora))
    novos = rng.poisson(5 * (agora - inicio).total_seconds() / 86_400)
    destino("clientes", [cliente(i, agora) for i in range(estado["num_clientes"] + 1, estado["num_clientes"] + novos + 1)])
    estado["num_clientes"] += novos
    destino("eventos", eventos(rng, estado["num_clientes"], inicio, agora))
    estado["ultimo_instante"] = iso(agora)
    return estado
