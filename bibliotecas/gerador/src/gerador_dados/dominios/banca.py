"""Banco Atlântico - banca de retalho e pagamentos.

Entidades geradas (pasta landing/<entidade>):
  produtos, clientes, contas, transacoes, interacoes, pedidos_credito

Sinais escondidos para os casos de uso:
  * cada cliente tem uma "propensão de saída" oculta: clientes propensos
    transacionam menos e reclamam mais antes de sair (churn);
  * uma pequena fração de transações é fraude simulada (valores altos,
    estrangeiro, madrugada, online) e vem marcada em fraude_confirmada;
  * clientes mudam de morada/segmento ao longo do tempo (SCD tipo 2).
"""
from __future__ import annotations

from datetime import datetime, timedelta

from .. import pessoas
from ..aleatorio import Aleatorio, agora_utc, de_iso, iso

SEMENTE = "banco_atlantico"

SEGMENTOS = {"Massa": 0.62, "Afluente": 0.25, "Premium": 0.08, "Pequenos Negócios": 0.05}
RENDIMENTO = {
    "Massa": (9_000, 25_000),
    "Afluente": (25_000, 60_000),
    "Premium": (60_000, 250_000),
    "Pequenos Negócios": (30_000, 400_000),
}

PRODUTOS = [
    {"id_produto": "CO-001", "nome": "Conta à Ordem Atlântico", "familia": "Contas", "comissao_mensal": 4.5},
    {"id_produto": "CP-001", "nome": "Conta Poupança Futuro", "familia": "Poupança", "comissao_mensal": 0.0},
    {"id_produto": "CC-001", "nome": "Cartão de Crédito Clássico", "familia": "Cartões", "comissao_mensal": 2.0},
    {"id_produto": "CC-002", "nome": "Cartão de Crédito Platina", "familia": "Cartões", "comissao_mensal": 6.0},
    {"id_produto": "CH-001", "nome": "Crédito Habitação", "familia": "Crédito", "comissao_mensal": 0.0},
    {"id_produto": "CPE-01", "nome": "Crédito Pessoal", "familia": "Crédito", "comissao_mensal": 0.0},
    {"id_produto": "FI-001", "nome": "Fundo de Investimento Equilibrado", "familia": "Investimento", "comissao_mensal": 0.0},
    {"id_produto": "SG-001", "nome": "Seguro de Vida Proteção", "familia": "Seguros", "comissao_mensal": 0.0},
]

# categoria: (peso, valor mínimo, valor máximo, comerciantes fictícios)
CATEGORIAS = {
    "Supermercados": (0.28, 8, 140, ["Mercado Bom Dia", "SuperFresco", "Mercearia Atlântida", "Hiper Planalto"]),
    "Restauração": (0.16, 6, 70, ["Tasca do Largo", "Café Central", "Pizzaria Nápoles Lusa", "Marisqueira Mar Alto"]),
    "Combustível": (0.10, 20, 95, ["Bombas Estrada Real", "Posto Rápido", "Energia Viva Combustíveis"]),
    "Vestuário": (0.08, 15, 160, ["Moda Lusitana", "Loja Fio de Linho", "Sapataria Passo Certo"]),
    "Eletrónica": (0.04, 30, 950, ["TecnoCasa", "Digital Mundo", "Loja do Gadget"]),
    "Viagens": (0.03, 80, 1500, ["Viagens Horizonte", "Hotel Brisa", "Aero Ibérica"]),
    "Saúde": (0.06, 10, 220, ["Farmácia Saúde+", "Clínica Bem-Estar", "Ótica Visão Clara"]),
    "Serviços Públicos": (0.08, 20, 180, ["Águas Municipais", "Eletricidade Rede Sul", "TelcoLuso Faturas"]),
    "Entretenimento": (0.07, 5, 80, ["Cinema Avenida", "Streaming Ondas", "Bilheteira Palco"]),
    "Transportes": (0.10, 1.5, 45, ["Metro Urbano", "Comboios Linha Norte", "TVDE Já"]),
}
PAISES_ESTRANGEIROS = ["ES", "FR", "GB", "NL", "US", "BR", "NG", "CN", "RO"]

MOTIVOS_INTERACAO = {
    "pedido_informacao": [
        "Gostaria de saber as condições do crédito pessoal.",
        "Qual é o IBAN da minha conta poupança?",
        "Pedido de informação sobre fundos de investimento.",
    ],
    "reclamacao": [
        "Fui cobrado duas vezes pela mesma compra, isto é inaceitável.",
        "A comissão de manutenção aumentou outra vez sem aviso.",
        "A aplicação está sempre a falhar quando tento fazer transferências.",
        "Esperei mais de 40 minutos ao telefone e ninguém resolveu o meu problema.",
    ],
    "alteracao_dados": ["Mudei de morada e preciso de atualizar os meus dados.", "Quero alterar o meu número de telefone."],
    "elogio": ["Excelente atendimento no balcão, muito obrigado.", "A nova aplicação está muito mais rápida, parabéns."],
    "cancelamento": ["Quero saber como encerrar a minha conta.", "Estou a pensar mudar de banco, que alternativas têm?"],
}
CANAIS_INTERACAO = {"app": 0.4, "telefone": 0.3, "balcao": 0.2, "email": 0.1}


# --------------------------------------------------------------------------- clientes e contas
def perfil_oculto(id_cliente: int) -> dict:
    """Atributos que o banco NÃO vê diretamente, mas que influenciam o comportamento."""
    r = Aleatorio(SEMENTE, "perfil", id_cliente)
    return {"propensao_saida": r.betavariate(1.3, 6.0), "atividade": r.uniform(0.4, 1.6)}


def data_adesao(id_cliente: int, referencia: datetime) -> datetime:
    r = Aleatorio(SEMENTE, "adesao", id_cliente)
    return (referencia - timedelta(days=r.randint(30, 365 * 15))).replace(microsecond=0)


def cliente(id_cliente: int, adesao: datetime) -> dict:
    r = Aleatorio(SEMENTE, "cliente", id_cliente)
    segmento = r.ponderado(SEGMENTOS)
    loc = pessoas.localidade(r)
    nome = pessoas.nome_completo(r)
    minimo, maximo = RENDIMENTO[segmento]
    return {
        "id_cliente": id_cliente,
        "nome": nome,
        "nif": pessoas.nif(r, empresa=segmento == "Pequenos Negócios"),
        "data_nascimento": pessoas.data_nascimento(r, adesao.date()).isoformat(),
        "email": pessoas.email(nome, r),
        "telefone": pessoas.telefone(r),
        "morada": pessoas.morada(r),
        "codigo_postal": pessoas.codigo_postal(r, loc),
        "localidade": loc["localidade"],
        "distrito": loc["distrito"],
        "segmento": segmento,
        "rendimento_anual": round(r.uniform(minimo, maximo), 2),
        "canal_preferido": r.ponderado({"app": 0.55, "balcao": 0.25, "web": 0.15, "telefone": 0.05}),
        "data_adesao": iso(adesao),
        "ativo": True,
        "data_saida": None,
        "tipo_evento": "criacao",
        "data_atualizacao": iso(adesao),
    }


def contas_do_cliente(id_cliente: int, adesao: datetime) -> list[dict]:
    r = Aleatorio(SEMENTE, "contas", id_cliente)
    produtos = ["CO-001"] + r.sample([p["id_produto"] for p in PRODUTOS[1:]], k=r.choice([0, 0, 1, 1, 2, 3]))
    contas = []
    for k, id_produto in enumerate(produtos):
        abertura = adesao + timedelta(minutes=5 * k)
        limite = round(r.choice([500, 1000, 2500, 5000]), 2) if id_produto.startswith("CC") else 0.0
        contas.append({
            "id_conta": id_cliente * 10 + k,
            "id_cliente": id_cliente,
            "id_produto": id_produto,
            "iban": f"PT50 0099 {id_cliente:04d} {k:04d} {r.randint(10**8, 10**9 - 1)} {r.randint(10, 99)}",
            "data_abertura": iso(abertura),
            "estado": "ativa",
            "limite_credito": limite,
            "saldo_inicial": round(r.uniform(50, 25_000), 2),
            "data_atualizacao": iso(abertura),
        })
    return contas


# --------------------------------------------------------------------------- eventos
def _transacao(rng: Aleatorio, conta: dict, instante: datetime, fraude: bool = False) -> dict:
    if fraude:
        categoria = rng.choice(["Eletrónica", "Viagens"])
        _, minimo, maximo, comerciantes = CATEGORIAS[categoria]
        valor = rng.uniform(maximo * 0.6, maximo * 2.5)
        instante = instante.replace(hour=rng.randint(1, 4))
        canal, pais = "online", rng.choice(PAISES_ESTRANGEIROS)
    else:
        categoria = rng.ponderado({c: v[0] for c, v in CATEGORIAS.items()})
        _, minimo, maximo, comerciantes = CATEGORIAS[categoria]
        valor = min(rng.lognormvariate(0, 0.6) * (minimo + maximo) / 3, maximo)
        valor = max(valor, minimo)
        canal = rng.ponderado({"pos": 0.62, "online": 0.25, "app": 0.08, "atm": 0.05})
        pais = "PT" if rng.random() > 0.03 else rng.choice(PAISES_ESTRANGEIROS[:5])
    tipo = "levantamento" if canal == "atm" else "compra"
    return {
        "id_transacao": rng.uuid(),
        "id_conta": conta["id_conta"],
        "id_cliente": conta["id_cliente"],
        "data_hora": iso(instante),
        "valor": round(valor, 2),
        "moeda": "EUR",
        "sentido": "debito",
        "tipo": tipo,
        "canal": canal,
        "categoria": "Numerário" if tipo == "levantamento" else categoria,
        "comerciante": None if tipo == "levantamento" else rng.choice(comerciantes),
        "pais": pais,
        "fraude_confirmada": fraude,
    }


def _transacoes_conta(rng: Aleatorio, conta: dict, inicio: datetime, fim: datetime, rendimento: float) -> list[dict]:
    if conta["id_produto"] not in ("CO-001", "CC-001", "CC-002"):
        return []
    perfil = perfil_oculto(conta["id_cliente"])
    taxa_dia = 0.9 * perfil["atividade"] * (1 - 0.7 * perfil["propensao_saida"])
    if conta["id_produto"] != "CO-001":
        taxa_dia *= 0.5
    dias = (fim - inicio).total_seconds() / 86_400
    eventos = []
    for _ in range(rng.poisson(taxa_dia * dias)):
        instante = rng.data_hora_com_perfil(inicio, fim)
        eventos.append(_transacao(rng, conta, instante, fraude=rng.talvez(0.002)))
    # Salário (crédito) e transferências: só na conta à ordem
    if conta["id_produto"] == "CO-001":
        dia_salario = 20 + conta["id_cliente"] % 9
        dia = inicio.date()
        while dia <= fim.date():
            instante = datetime(dia.year, dia.month, dia.day, 8, 30)
            if dia.day == dia_salario and inicio <= instante < fim:
                eventos.append({
                    **_transacao(rng, conta, instante),
                    "valor": round(rendimento / 14 * rng.uniform(0.95, 1.05), 2),
                    "sentido": "credito", "tipo": "transferencia_recebida", "canal": "transferencia",
                    "categoria": "Salário", "comerciante": None, "pais": "PT",
                })
            dia += timedelta(days=1)
    return eventos


def _interacoes(rng: Aleatorio, id_cliente: int, inicio: datetime, fim: datetime) -> list[dict]:
    perfil = perfil_oculto(id_cliente)
    dias = (fim - inicio).total_seconds() / 86_400
    eventos = []
    for _ in range(rng.poisson(0.02 * (1 + 4 * perfil["propensao_saida"]) * dias)):
        p = perfil["propensao_saida"]
        motivo = rng.ponderado({
            "pedido_informacao": 0.35, "reclamacao": 0.15 + p, "alteracao_dados": 0.15,
            "elogio": max(0.02, 0.2 - p), "cancelamento": 0.02 + p / 2,
        })
        eventos.append({
            "id_interacao": rng.uuid(),
            "id_cliente": id_cliente,
            "data_hora": iso(rng.data_hora_com_perfil(inicio, fim)),
            "canal": rng.ponderado(CANAIS_INTERACAO),
            "motivo": motivo,
            "texto": rng.choice(MOTIVOS_INTERACAO[motivo]),
            "duracao_min": round(rng.uniform(1, 45), 1),
            "resolvido": rng.talvez(0.8 - p / 2),
        })
    return eventos


def _pedidos_credito(rng: Aleatorio, dados_cliente: dict, inicio: datetime, fim: datetime) -> list[dict]:
    dias = (fim - inicio).total_seconds() / 86_400
    pedidos = []
    for _ in range(rng.poisson(0.0015 * dias)):
        produto = rng.ponderado({"CH-001": 0.3, "CPE-01": 0.7})
        montante = rng.uniform(80_000, 400_000) if produto == "CH-001" else rng.uniform(2_000, 40_000)
        prazo = rng.choice([240, 300, 360, 420]) if produto == "CH-001" else rng.choice([24, 48, 72, 84])
        prestacao = montante * 0.045 / 12 / (1 - (1 + 0.045 / 12) ** -prazo)
        taxa_esforco = prestacao * 12 / max(dados_cliente["rendimento_anual"], 1)
        score = max(300, min(850, int(rng.gauss(680, 80) - taxa_esforco * 200)))
        aprovado = taxa_esforco < 0.4 and score >= 600
        pedidos.append({
            "id_pedido": rng.uuid(),
            "id_cliente": dados_cliente["id_cliente"],
            "data_pedido": iso(rng.data_hora_com_perfil(inicio, fim)),
            "id_produto": produto,
            "montante": round(montante, 2),
            "prazo_meses": prazo,
            "rendimento_declarado": dados_cliente["rendimento_anual"],
            "taxa_esforco": round(taxa_esforco, 4),
            "score_interno": score,
            "decisao": "aprovado" if aprovado else "recusado",
            "motivo_decisao": "dentro dos limites de risco" if aprovado else (
                "taxa de esforço acima de 40%" if taxa_esforco >= 0.4 else "score insuficiente"),
        })
    return pedidos


def _evento_saida(id_cliente: int, instante: datetime) -> dict:
    # Atualização parcial (CDC): só as colunas alteradas; a pipeline ignora os nulos.
    return {"id_cliente": id_cliente, "ativo": False, "data_saida": iso(instante),
            "tipo_evento": "saida", "data_atualizacao": iso(instante)}


def _evento_alteracao(rng: Aleatorio, id_cliente: int, instante: datetime) -> dict:
    alteracao = {"id_cliente": id_cliente, "tipo_evento": "alteracao", "data_atualizacao": iso(instante)}
    if rng.talvez(0.6):
        loc = pessoas.localidade(rng)
        alteracao.update(morada=pessoas.morada(rng), codigo_postal=pessoas.codigo_postal(rng, loc),
                         localidade=loc["localidade"], distrito=loc["distrito"])
    else:
        alteracao["segmento"] = rng.ponderado(SEGMENTOS)
    return alteracao


# --------------------------------------------------------------------------- orquestração
def gerar_janela(destino, rng: Aleatorio, ids_ativos: list[int], adesoes: dict, inicio: datetime, fim: datetime) -> None:
    """Gera todos os eventos (transações, interações, pedidos) de uma janela temporal."""
    transacoes, interacoes, pedidos = [], [], []
    for id_cliente in ids_ativos:
        adesao = adesoes[id_cliente]
        dados = cliente(id_cliente, adesao)
        for conta in contas_do_cliente(id_cliente, adesao):
            if de_iso(conta["data_abertura"]) < fim:
                transacoes += _transacoes_conta(rng, conta, max(inicio, de_iso(conta["data_abertura"])), fim,
                                                dados["rendimento_anual"])
        interacoes += _interacoes(rng, id_cliente, inicio, fim)
        pedidos += _pedidos_credito(rng, dados, inicio, fim)
    destino("transacoes", transacoes)
    destino("interacoes", interacoes)
    destino("pedidos_credito", pedidos)


def gerar_inicial(destino, num_clientes: int = 2000, dias: int = 90, agora: datetime | None = None) -> dict:
    agora = agora or agora_utc()
    inicio = agora - timedelta(days=dias)
    destino("produtos", PRODUTOS)

    adesoes = {i: min(data_adesao(i, agora), inicio) for i in range(1, num_clientes + 1)}
    destino("clientes", [cliente(i, adesoes[i]) for i in adesoes])
    destino("contas", [c for i in adesoes for c in contas_do_cliente(i, adesoes[i])])

    # Datas de saída (churn) decididas à partida para clientes propensos
    saidas = {}
    for i in adesoes:
        r = Aleatorio(SEMENTE, "saida", i)
        if perfil_oculto(i)["propensao_saida"] > 0.35 and r.talvez(0.55):
            saidas[i] = r.data_hora_entre(inicio + timedelta(days=dias * 0.3), agora).replace(microsecond=0)

    rng = Aleatorio(SEMENTE, "inicial", iso(agora))
    for d in range(dias):
        ini, fim = inicio + timedelta(days=d), inicio + timedelta(days=d + 1)
        ativos = [i for i in adesoes if i not in saidas or saidas[i] > ini]
        gerar_janela(destino, rng, ativos, adesoes, ini, fim)

    destino("clientes", [_evento_saida(i, quando) for i, quando in saidas.items()])
    destino("contas", [{"id_conta": c["id_conta"], "id_cliente": i, "estado": "encerrada",
                        "data_atualizacao": iso(quando)}
                       for i, quando in saidas.items() for c in contas_do_cliente(i, adesoes[i])])
    alteracoes = [_evento_alteracao(rng, i, rng.data_hora_entre(inicio, agora).replace(microsecond=0))
                  for i in rng.sample(sorted(adesoes), k=max(1, num_clientes // 20))]
    destino("clientes", alteracoes)

    return {
        "dominio": "banca",
        "versao": 1,
        "ultimo_instante": iso(agora),
        "num_clientes": num_clientes,
        "data_referencia": iso(agora),
        "inicio_historico": iso(inicio),
        "adesoes_novos": {},
        "saidos": sorted(saidas),
    }


def gerar_incremental(destino, estado: dict, agora: datetime | None = None, max_horas: int = 48,
                      novos_clientes_dia: float = 8) -> dict:
    """Gera os eventos desde a última execução (limitado a max_horas) e devolve o novo estado."""
    agora = agora or agora_utc()
    inicio = max(de_iso(estado["ultimo_instante"]), agora - timedelta(hours=max_horas))
    if agora <= inicio:
        return estado
    horas = (agora - inicio).total_seconds() / 3600
    rng = Aleatorio(SEMENTE, "incremental", iso(agora))
    referencia = de_iso(estado["data_referencia"])

    # 1) Novos clientes
    novos = []
    num = estado["num_clientes"]
    for _ in range(rng.poisson(novos_clientes_dia * horas / 24)):
        num += 1
        quando = rng.data_hora_entre(inicio, agora).replace(microsecond=0)
        estado["adesoes_novos"][str(num)] = iso(quando)
        novos.append(num)
    adesoes = {i: data_adesao(i, referencia) for i in range(1, estado["num_clientes"] + 1)}
    inicio_historico = de_iso(estado["inicio_historico"])
    adesoes = {i: min(a, inicio_historico) for i, a in adesoes.items()}
    adesoes.update({int(i): de_iso(q) for i, q in estado["adesoes_novos"].items()})
    destino("clientes", [cliente(i, adesoes[i]) for i in novos])
    destino("contas", [c for i in novos for c in contas_do_cliente(i, adesoes[i])])
    estado["num_clientes"] = num

    # 2) Saídas (churn) e alterações de dados mestre
    saidos = set(estado["saidos"])
    ativos = [i for i in adesoes if i not in saidos]
    eventos_clientes, eventos_contas = [], []
    for i in ativos:
        p = perfil_oculto(i)["propensao_saida"]
        if p > 0.35 and rng.talvez(p * 0.0004 * horas):
            quando = rng.data_hora_entre(inicio, agora).replace(microsecond=0)
            eventos_clientes.append(_evento_saida(i, quando))
            eventos_contas += [{"id_conta": c["id_conta"], "id_cliente": i, "estado": "encerrada",
                                "data_atualizacao": iso(quando)} for c in contas_do_cliente(i, adesoes[i])]
            saidos.add(i)
        elif rng.talvez(0.0002 * horas):
            eventos_clientes.append(_evento_alteracao(rng, i, rng.data_hora_entre(inicio, agora).replace(microsecond=0)))
    destino("clientes", eventos_clientes)
    destino("contas", eventos_contas)

    # 3) Eventos transacionais
    gerar_janela(destino, rng, [i for i in ativos if i not in saidos], adesoes, inicio, agora)

    estado.update(ultimo_instante=iso(agora), saidos=sorted(saidos))
    return estado
