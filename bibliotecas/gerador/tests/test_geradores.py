"""Testes dos geradores: correm sem Spark (pytest bibliotecas/gerador)."""
from datetime import datetime, timedelta

import pytest

from gerador_dados import pessoas
from gerador_dados.aleatorio import Aleatorio
from gerador_dados.armazenamento import escritor_para, gravar_estado, ler_estado
from gerador_dados.dominios import banca, erp_bc, manufatura, retalho

AGORA = datetime(2026, 12, 1, 12, 0, 0)


class Recolha:
    """Destino em memória que imita a escrita em ficheiros."""

    def __init__(self):
        self.dados = {}

    def __call__(self, entidade, registos):
        self.dados.setdefault(entidade, []).extend(registos)


def test_nif_tem_digito_controlo_valido():
    for i in range(200):
        n = pessoas.nif(Aleatorio("t", i))
        soma = sum(int(d) * (9 - k) for k, d in enumerate(n[:8]))
        controlo = 11 - soma % 11
        assert int(n[8]) == (0 if controlo >= 10 else controlo)


def test_determinismo_por_entidade():
    adesao = datetime(2020, 5, 1)
    assert banca.cliente(42, adesao) == banca.cliente(42, adesao)
    assert banca.cliente(42, adesao)["nif"] != banca.cliente(43, adesao)["nif"]


def test_banca_inicial_e_incremental():
    destino = Recolha()
    estado = banca.gerar_inicial(destino, num_clientes=60, dias=10, agora=AGORA)
    d = destino.dados
    assert len([c for c in d["clientes"] if c["tipo_evento"] == "criacao"]) == 60
    assert d["transacoes"], "deve haver transações"
    assert all(t["valor"] > 0 for t in d["transacoes"])
    assert {"id_conta", "id_cliente", "data_hora", "valor", "fraude_confirmada"} <= set(d["transacoes"][0])

    destino2 = Recolha()
    estado = banca.gerar_incremental(destino2, estado, agora=AGORA + timedelta(hours=6))
    assert estado["ultimo_instante"] == "2026-12-01T18:00:00"
    assert all(t["data_hora"] >= "2026-12-01T12:00:00" for t in destino2.dados.get("transacoes", []))


def test_manufatura_avarias_e_degradacao():
    destino = Recolha()
    manufatura.gerar_inicial(destino, dias=14, agora=AGORA)
    d = destino.dados
    assert len(d["maquinas"]) == 13
    assert d["leituras_sensores"] and d["producao"]
    for p in d["producao"]:
        assert p["pecas_boas"] >= 0 and p["pecas_rejeitadas"] >= 0
        assert 0 <= p["minutos_paragem"] <= 60
    # sem leituras duplicadas
    chaves = [(l["id_maquina"], l["data_hora"]) for l in d["leituras_sensores"]]
    assert len(chaves) == len(set(chaves))


def test_manufatura_incremental_sem_sobreposicao():
    d1, d2 = Recolha(), Recolha()
    estado = manufatura.gerar_inicial(d1, dias=1, agora=AGORA)
    manufatura.gerar_incremental(d2, estado, agora=AGORA + timedelta(hours=2, minutes=7))
    chaves1 = {(l["id_maquina"], l["data_hora"]) for l in d1.dados["leituras_sensores"]}
    chaves2 = {(l["id_maquina"], l["data_hora"]) for l in d2.dados["leituras_sensores"]}
    assert chaves2 and not (chaves1 & chaves2)


def test_retalho_respeita_ruturas():
    destino = Recolha()
    retalho.gerar_inicial(destino, dias=3, agora=AGORA)
    d = destino.dados
    assert d["vendas_pos"] and d["stock_lojas"] and d["lojas"]
    for talao in d["vendas_pos"][:2000]:
        dia = datetime.fromisoformat(talao["data_hora"]).date()
        for linha in talao["linhas"]:
            assert not retalho.em_rutura(talao["id_loja"], linha["numero_artigo"], dia)


@pytest.mark.parametrize("perfil", ["manufatura", "retalho"])
def test_erp_formato_business_central(perfil):
    destino = Recolha()
    estado = erp_bc.gerar_inicial(destino, perfil, dias=5, agora=AGORA)
    d = destino.dados
    fatura = d["salesInvoices"][0]
    assert {"id", "number", "customerNumber", "totalAmountIncludingTax", "salesInvoiceLines",
            "lastModifiedDateTime"} <= set(fatura)
    assert fatura["lastModifiedDateTime"].endswith("Z")
    numeros = {i["number"] for i in d["items"]}
    assert all(l["lineObjectNumber"] in numeros for f in d["salesInvoices"] for l in f["salesInvoiceLines"])
    estado = erp_bc.gerar_incremental(Recolha(), estado, agora=AGORA + timedelta(days=1))
    assert estado["num_faturas_venda"] >= len(d["salesInvoices"])


def test_escrita_e_estado(tmp_path):
    contador = {}
    destino = escritor_para(str(tmp_path), contador)
    destino("x", [{"a": 1}, {"a": 2}])
    destino("vazio", [])
    assert contador == {"x": 2}
    gravar_estado(str(tmp_path / "_estado" / "e.json"), {"k": 1})
    assert ler_estado(str(tmp_path / "_estado" / "e.json")) == {"k": 1}
    assert ler_estado(str(tmp_path / "nao_existe.json")) is None


def test_modelo_de_dominio():
    from gerador_dados.dominios import modelo

    destino = Recolha()
    estado = modelo.gerar_inicial(destino, num_clientes=20, dias=3, agora=AGORA)
    assert len(destino.dados["clientes"]) == 20 and destino.dados["eventos"]
    estado = modelo.gerar_incremental(Recolha(), estado, agora=AGORA + timedelta(days=2))
    assert estado["num_clientes"] >= 20
