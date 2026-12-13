"""Aleatoriedade determinística.

Cada entidade (cliente, máquina, loja...) tem a sua própria semente derivada
de chaves de texto. Assim, o mesmo cliente gera sempre os mesmos atributos,
seja na carga inicial, seja numa execução incremental semanas depois.
"""
from __future__ import annotations

import hashlib
import math
import random
import uuid
from datetime import datetime, timedelta, timezone

# Perfil horário típico de atividade (0h..23h), usado por vários domínios.
PERFIL_HORARIO = [
    0.2, 0.1, 0.05, 0.05, 0.05, 0.1, 0.3, 0.6, 0.9, 1.0, 1.0, 1.1,
    1.3, 1.2, 1.0, 1.0, 1.1, 1.3, 1.5, 1.4, 1.1, 0.8, 0.5, 0.3,
]


def semente(*chaves) -> int:
    texto = "|".join(str(c) for c in chaves)
    return int.from_bytes(hashlib.sha256(texto.encode("utf-8")).digest()[:8], "big")


class Aleatorio(random.Random):
    """random.Random com sementes por chave e utilitários extra."""

    def __init__(self, *chaves):
        super().__init__(semente(*chaves))

    def ponderado(self, opcoes: dict):
        chaves = list(opcoes)
        return self.choices(chaves, weights=[opcoes[c] for c in chaves], k=1)[0]

    def poisson(self, media: float) -> int:
        if media <= 0:
            return 0
        if media > 30:
            return max(0, int(round(self.gauss(media, math.sqrt(media)))))
        limite, k, p = math.exp(-media), 0, 1.0
        while True:
            p *= self.random()
            if p <= limite:
                return k
            k += 1

    def talvez(self, probabilidade: float) -> bool:
        return self.random() < probabilidade

    def uuid(self) -> str:
        return str(uuid.UUID(int=self.getrandbits(128), version=4))

    def data_hora_entre(self, inicio: datetime, fim: datetime) -> datetime:
        segundos = max(0.0, (fim - inicio).total_seconds())
        return inicio + timedelta(seconds=self.uniform(0, segundos))

    def data_hora_com_perfil(self, inicio: datetime, fim: datetime, perfil=PERFIL_HORARIO) -> datetime:
        """Instante aleatório na janela, com mais probabilidade nas horas de maior atividade."""
        maximo = max(perfil)
        candidato = self.data_hora_entre(inicio, fim)
        for _ in range(8):
            if self.random() <= perfil[candidato.hour] / maximo:
                return candidato
            candidato = self.data_hora_entre(inicio, fim)
        return candidato


def agora_utc() -> datetime:
    """Data/hora atual em UTC, sem fuso (naive), arredondada ao segundo."""
    return datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)


def iso(valor: datetime | None) -> str | None:
    return valor.strftime("%Y-%m-%dT%H:%M:%S") if valor else None


def de_iso(texto: str) -> datetime:
    return datetime.strptime(texto[:19], "%Y-%m-%dT%H:%M:%S")


def horas_entre(inicio: datetime, fim: datetime):
    """Itera sobre as horas cheias (início de cada hora) que intersetam [inicio, fim)."""
    hora = inicio.replace(minute=0, second=0, microsecond=0)
    while hora < fim:
        yield hora
        hora += timedelta(hours=1)
