"""Convenções de nomes e criação de objetos no Unity Catalog.

Convenção:  <catálogo da indústria>.<empresa>_<camada>
  camadas:  bronze (dados brutos + volume landing), prata (limpos/conformados),
            ouro (produtos de dados para consumo), ml (modelos, features, previsões)
"""
from __future__ import annotations

CAMADAS = ("bronze", "prata", "ouro", "ml")


def esquema(empresa: str, camada: str) -> str:
    return f"{empresa}_{camada}"


def caminho_landing(catalogo: str, empresa: str) -> str:
    return f"/Volumes/{catalogo}/{empresa}_bronze/landing"


def caminho_estado(catalogo: str, empresa: str, nome: str = "estado") -> str:
    return f"{caminho_landing(catalogo, empresa)}/_estado/{nome}.json"


def preparar_empresa(spark, catalogo: str, empresa: str, local_gerido: str = "", criar_catalogo: bool = True) -> list[str]:
    """Cria (se não existirem) o catálogo, os esquemas por camada e o volume de aterragem."""
    comandos = []
    if criar_catalogo:
        local = f" MANAGED LOCATION '{local_gerido}'" if local_gerido else ""
        comandos.append(f"CREATE CATALOG IF NOT EXISTS {catalogo}{local}")
    for camada in CAMADAS:
        comandos.append(
            f"CREATE SCHEMA IF NOT EXISTS {catalogo}.{esquema(empresa, camada)} "
            f"COMMENT 'Empresa {empresa} - camada {camada}'"
        )
    comandos.append(
        f"CREATE VOLUME IF NOT EXISTS {catalogo}.{esquema(empresa, 'bronze')}.landing "
        "COMMENT 'Ficheiros brutos gerados ou extraídos das fontes (JSON Lines)'"
    )
    for comando in comandos:
        spark.sql(comando)
    return comandos
