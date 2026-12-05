import os

import altair as alt
import pandas as pd
import requests
import streamlit as st


def obter_base_url() -> str:
    """Lê API_URL de st.secrets (Streamlit Cloud) ou variável de ambiente; fallback para localhost."""
    try:
        if "API_URL" in st.secrets:
            return str(st.secrets["API_URL"]).rstrip("/")
    except Exception:
        pass
    return os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")


BASE_URL = obter_base_url()

st.set_page_config(
    page_title="Regressão Linear via FastAPI",
    page_icon="📈",
    layout="wide",
)

st.title("📈 Regressão Linear como Produto de Dados")
st.caption(
    "Front-end em **Streamlit** consumindo nossa API em **FastAPI** (`GET /v1/calculos` e `POST /v1/regressao`)."
)

# --- Sidebar: status da API e controles ---
with st.sidebar:
    st.header("🔌 Status do Back-end")
    api_online = False
    try:
        r_health = requests.get(f"{BASE_URL}/", timeout=10)
        if r_health.ok:
            info = r_health.json()
            st.success(f"Online — {info.get('service')} (v{info.get('version')})")
            st.caption(f"Endpoint: `{BASE_URL}`")
            api_online = True
        else:
            st.error(f"Erro na API (status {r_health.status_code})")
    except requests.exceptions.RequestException:
        st.error(
            f"API offline em `{BASE_URL}`!\n\n"
            "Localmente, suba no terminal:\n`uvicorn regressao_fastapi.main:app --reload`"
        )

    st.divider()
    st.header("⚙️ Configurações")
    modo = st.radio(
        "Origem dos dados (X, Y):",
        ["Gerar amostra via API", "Digitar meus próprios pontos"],
    )

    if modo == "Gerar amostra via API":
        quantidade = st.slider("Quantidade de pontos", min_value=5, max_value=100, value=25)
        ruido = st.slider("Nível de ruído", min_value=0.0, max_value=60.0, value=15.0, step=2.5)
        gerar_nova = st.button("🎲 Gerar nova amostra", use_container_width=True)
    else:
        gerar_nova = False

    st.divider()
    st.subheader("🔮 Fazer uma Previsão")
    x_novo = st.number_input(
        "Novo valor de X (ex.: Investimento em R$ mil):",
        min_value=0.0,
        max_value=500.0,
        value=60.0,
        step=5.0,
    )

if not api_online:
    st.warning(
        f"Não foi possível conectar à API em `{BASE_URL}`. "
        "Se estiver rodando localmente, inicie `uvicorn regressao_fastapi.main:app --reload` e recarregue."
    )
    st.stop()

# --- 1. Obter dados (X, Y) ---
if modo == "Gerar amostra via API":
    chave_amostra = (quantidade, ruido)
    if (
        "dados_amostra" not in st.session_state
        or st.session_state.get("chave_amostra") != chave_amostra
        or gerar_nova
    ):
        resp_dados = requests.get(
            f"{BASE_URL}/v1/calculos",
            params={"quantidade": quantidade, "ruido": ruido},
            timeout=10,
        )
        resp_dados.raise_for_status()
        st.session_state["dados_amostra"] = resp_dados.json()
        st.session_state["chave_amostra"] = chave_amostra

    amostra = st.session_state["dados_amostra"]
    lista_x, lista_y = amostra["x"], amostra["y"]
else:
    st.subheader("✏️ Edite os pontos abaixo (X = Investimento, Y = Vendas)")
    df_padrao = pd.DataFrame(
        {"x": [10.0, 20.0, 30.0, 40.0, 50.0], "y": [28.0, 52.0, 69.0, 91.0, 114.0]}
    )
    df_editado = st.data_editor(df_padrao, num_rows="dynamic", use_container_width=True)
    df_editado = df_editado.dropna(subset=["x", "y"])
    lista_x = df_editado["x"].astype(float).tolist()
    lista_y = df_editado["y"].astype(float).tolist()

# --- 2. Enviar dados para POST /v1/regressao ---
resp_reg = requests.post(
    f"{BASE_URL}/v1/regressao",
    json={"x": lista_x, "y": lista_y, "x_novo": x_novo},
    timeout=10,
)

if not resp_reg.ok:
    st.error(f"A API rejeitou os dados (status {resp_reg.status_code}): {resp_reg.json().get('detail')}")
    st.stop()

res = resp_reg.json()

# --- 3. Métricas principais ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("Equação Ajustada", res["equacao"])
col2.metric("Inclinação (β₁)", f"{res['inclinacao']:.2f}")
col3.metric("R² (Explicação)", f"{res['r2'] * 100:.1f}%")
col4.metric(f"Previsão para X = {x_novo:.1f}", f"R$ {res['previsao_y']:.2f} mil")

# --- 4. Gráfico interativo: Pontos + Reta + Previsão ---
df_plot = pd.DataFrame(
    {"X (Investimento)": lista_x, "Y Observado": lista_y, "Y Previsto": res["y_predito"]}
).sort_values("X (Investimento)")

pontos = (
    alt.Chart(df_plot)
    .mark_circle(size=85, opacity=0.75, color="#2563EB")
    .encode(
        x=alt.X("X (Investimento):Q", title="X — Investimento em Marketing (R$ mil)"),
        y=alt.Y("Y Observado:Q", title="Y — Vendas (R$ mil)"),
        tooltip=["X (Investimento)", "Y Observado", "Y Previsto"],
    )
)

reta = (
    alt.Chart(df_plot)
    .mark_line(color="#DC2626", strokeWidth=3)
    .encode(x="X (Investimento):Q", y="Y Previsto:Q")
)

df_prev = pd.DataFrame(
    {"X (Investimento)": [x_novo], "Previsão": [res["previsao_y"]]}
)
ponto_prev = (
    alt.Chart(df_prev)
    .mark_point(size=220, filled=True, color="#16A34A", shape="diamond")
    .encode(
        x="X (Investimento):Q",
        y="Previsão:Q",
        tooltip=["X (Investimento)", "Previsão"],
    )
)

st.subheader("📊 Dispersão, Reta Ajustada e Previsão")
st.altair_chart((pontos + reta + ponto_prev).interactive(), use_container_width=True)
st.caption("🔵 Pontos observados  |  🔴 Reta da regressão (FastAPI)  |  🟢 Previsão para o novo X")

# --- 5. Transparência didática: JSON bruto da API ---
with st.expander("🔍 Ver JSON bruto retornado pela API (`POST /v1/regressao`)"):
    st.json(res)
