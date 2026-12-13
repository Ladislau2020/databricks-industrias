"""Painel de Reposição · Retalho Mar & Serra (Databricks Apps + Streamlit).

Lê as tabelas ouro/ml através de um SQL warehouse, com a identidade do service
principal da App (as permissões são dadas pelo notebook 03_permissoes_app).
"""
import os

import pandas as pd
import streamlit as st
from databricks import sql
from databricks.sdk.core import Config

CATALOGO = os.getenv("CATALOGO", "retalho_consumo_dev")
EMPRESA = os.getenv("EMPRESA", "retalho_mar_serra")
OURO, ML = f"{CATALOGO}.{EMPRESA}_ouro", f"{CATALOGO}.{EMPRESA}_ml"

st.set_page_config(page_title="Reposição Mar & Serra", page_icon="🛒", layout="wide")


@st.cache_resource
def ligacao():
    cfg = Config()
    return sql.connect(
        server_hostname=cfg.host,
        http_path=f"/sql/1.0/warehouses/{os.environ['DATABRICKS_WAREHOUSE_ID']}",
        credentials_provider=lambda: cfg.authenticate,
    )


@st.cache_data(ttl=300)
def consulta(query: str) -> pd.DataFrame:
    with ligacao().cursor() as cursor:
        cursor.execute(query)
        return cursor.fetchall_arrow().to_pandas()


st.title("🛒 Painel de Reposição · Mar & Serra")
st.caption(f"Dados de `{CATALOGO}` · atualizados a cada 5 minutos")

lojas = consulta(f"SELECT DISTINCT id_loja, loja FROM {ML}.sugestao_reposicao ORDER BY id_loja")
escolha = st.sidebar.selectbox("Loja", ["Todas"] + lojas["loja"].tolist())
filtro = "" if escolha == "Todas" else f"WHERE loja = '{escolha.replace(chr(39), '')}'"

# --- KPIs de ontem
kpi = consulta(f"""
    SELECT sum(vendas) AS vendas, sum(num_taloes) AS taloes, sum(margem_bruta) AS margem
    FROM {OURO}.desempenho_lojas
    WHERE data = (SELECT max(data) - 1 FROM {OURO}.desempenho_lojas)
    {"" if escolha == "Todas" else f"AND nome = '{escolha.replace(chr(39), '')}'"}
""")
c1, c2, c3 = st.columns(3)
c1.metric("Vendas (ontem)", f"{kpi['vendas'][0] or 0:,.0f} €")
c2.metric("Talões (ontem)", f"{kpi['taloes'][0] or 0:,.0f}")
c3.metric("Margem bruta (ontem)", f"{kpi['margem'][0] or 0:,.0f} €")

# --- Sugestão de encomenda
st.subheader("Sugestão de encomenda (próximos 7 dias)")
sugestao = consulta(f"""
    SELECT loja, numero_artigo, descricao, categoria, stock_disponivel, ponto_encomenda,
           procura_prevista_7d, quantidade_a_encomendar, risco_rutura
    FROM {ML}.sugestao_reposicao {filtro}
    ORDER BY risco_rutura DESC, quantidade_a_encomendar DESC
""")
so_risco = st.toggle("Mostrar só artigos em risco de rutura", value=True)
st.dataframe(sugestao[sugestao["risco_rutura"]] if so_risco else sugestao, use_container_width=True, hide_index=True)
st.download_button("Exportar encomenda (CSV)", sugestao.to_csv(index=False).encode("utf-8"), "encomenda.csv")

# --- Ruturas e cabaz
col_a, col_b = st.columns(2)
with col_a:
    st.subheader("Receita perdida por ruturas (últimos 14 dias)")
    ruturas = consulta(f"""
        SELECT data, round(sum(receita_perdida_estimada), 2) AS receita_perdida
        FROM {OURO}.ruturas WHERE data >= current_date() - 14 GROUP BY data ORDER BY data
    """)
    st.bar_chart(ruturas, x="data", y="receita_perdida")
with col_b:
    st.subheader("Artigos comprados juntos (lift)")
    pares = consulta(f"""
        SELECT a.descricao AS artigo_a, b.descricao AS artigo_b, round(lift, 2) AS lift, taloes_juntos
        FROM {OURO}.cabaz_pares p
        LEFT JOIN {OURO}.dim_artigo a ON a.numero_artigo = p.artigo_a
        LEFT JOIN {OURO}.dim_artigo b ON b.numero_artigo = p.artigo_b
        ORDER BY lift DESC LIMIT 10
    """)
    st.dataframe(pares, use_container_width=True, hide_index=True)
