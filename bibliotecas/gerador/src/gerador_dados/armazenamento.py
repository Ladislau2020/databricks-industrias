"""Escrita de lotes JSON Lines e gestão de estado entre execuções.

Os geradores escrevem ficheiros numa pasta de "aterragem" (landing) dentro de
um Volume do Unity Catalog. O Auto Loader das pipelines deteta os ficheiros
novos e ingere-os na camada bronze. Cada execução escreve ficheiros novos e
nunca altera os anteriores (padrão append-only, como num data lake real).
"""
from __future__ import annotations

import json
import os
from datetime import date, datetime
from typing import Callable, Iterable

from .aleatorio import agora_utc


def _serializar(valor):
    if isinstance(valor, (datetime, date)):
        return valor.isoformat()
    raise TypeError(f"Tipo não serializável: {type(valor)}")


def escrever_jsonl(registos: Iterable[dict], pasta: str, prefixo: str = "lote") -> str | None:
    """Escreve os registos num ficheiro novo e devolve o caminho (ou None se vazio)."""
    linhas = [json.dumps(r, ensure_ascii=False, default=_serializar) for r in registos]
    if not linhas:
        return None
    os.makedirs(pasta, exist_ok=True)
    caminho = os.path.join(pasta, f"{prefixo}_{agora_utc():%Y%m%dT%H%M%S}_{os.urandom(3).hex()}.json")
    # Escrita única: no Volume o ficheiro só fica visível quando é fechado.
    with open(caminho, "w", encoding="utf-8") as ficheiro:
        ficheiro.write("\n".join(linhas) + "\n")
    return caminho


def escritor_para(pasta_base: str, contador: dict | None = None) -> Callable[[str, list], None]:
    """Devolve uma função destino(entidade, registos) que escreve em pasta_base/entidade."""

    def destino(entidade: str, registos: list) -> None:
        if escrever_jsonl(registos, os.path.join(pasta_base, entidade)) and contador is not None:
            contador[entidade] = contador.get(entidade, 0) + len(registos)

    return destino


def ler_estado(caminho: str) -> dict | None:
    if not os.path.exists(caminho):
        return None
    with open(caminho, encoding="utf-8") as ficheiro:
        return json.load(ficheiro)


def gravar_estado(caminho: str, estado: dict) -> None:
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as ficheiro:
        json.dump(estado, ficheiro, ensure_ascii=False, indent=2, default=_serializar)
