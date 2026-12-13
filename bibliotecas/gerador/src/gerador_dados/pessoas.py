"""Identidades fictícias portuguesas: nomes, NIF, moradas, contactos, empresas."""
from __future__ import annotations

import json
import unicodedata
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

from .aleatorio import Aleatorio

PASTA_DADOS = Path(__file__).parent / "dados"


@lru_cache(maxsize=None)
def carregar_json(nome: str) -> dict:
    with open(PASTA_DADOS / nome, encoding="utf-8") as ficheiro:
        return json.load(ficheiro)


def _nomes() -> dict:
    return carregar_json("nomes_pt.json")


def sem_acentos(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


def nome_completo(rng: Aleatorio) -> str:
    n = _nomes()
    return f"{rng.choice(n['primeiros_nomes'])} {rng.choice(n['apelidos'])} {rng.choice(n['apelidos'])}"


def nome_empresa(rng: Aleatorio) -> str:
    n = _nomes()
    return f"{rng.choice(n['empresas_prefixos'])} {rng.choice(n['apelidos'])} {rng.choice(n['empresas_sufixos'])}"


def nif(rng: Aleatorio, empresa: bool = False) -> str:
    """NIF fictício com dígito de controlo válido (prefixo 5 para empresas, 2 para pessoas)."""
    digitos = [5 if empresa else 2] + [rng.randint(0, 9) for _ in range(7)]
    soma = sum(d * (9 - i) for i, d in enumerate(digitos))
    controlo = 11 - (soma % 11)
    digitos.append(0 if controlo >= 10 else controlo)
    return "".join(str(d) for d in digitos)


def localidade(rng: Aleatorio) -> dict:
    locs = _nomes()["localidades"]
    return rng.choices(locs, weights=[l["peso"] for l in locs], k=1)[0]


def morada(rng: Aleatorio) -> str:
    n = _nomes()
    return f"{rng.choice(n['ruas'])} {rng.choice(n['nomes_ruas'])}, {rng.randint(1, 250)}"


def codigo_postal(rng: Aleatorio, loc: dict) -> str:
    return f"{loc['codigo_postal'][:2]}{rng.randint(0, 99):02d}-{rng.randint(1, 999):03d}"


def email(nome: str, rng: Aleatorio, dominio: str = "exemplo.pt") -> str:
    partes = sem_acentos(nome).lower().split()
    return f"{partes[0]}.{partes[-1]}{rng.randint(1, 999)}@{dominio}"


def telefone(rng: Aleatorio) -> str:
    return f"+351 9{rng.choice('1236')}{rng.randint(0, 9)} {rng.randint(100, 999)} {rng.randint(100, 999)}"


def data_nascimento(rng: Aleatorio, referencia: date, idade_min: int = 18, idade_max: int = 85) -> date:
    return referencia - timedelta(days=rng.randint(idade_min * 365, idade_max * 365))
