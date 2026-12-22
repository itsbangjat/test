import pandas as pd
import requests
import streamlit as st

BASE_URL = "https://ai4trade.ai/api"

st.set_page_config(page_title="AI-Trader Dashboard", layout="wide")
st.title("AI-Trader Signal Feed")

default_token = st.secrets.get("AI4TRADE_TOKEN", "")
if "token" not in st.session_state:
    st.session_state.token = default_token

with st.sidebar:
    st.header("Authentication")
    token_input = st.text_input(
        "Bearer Token",
        value=st.session_state.token,
        type="password",
        help="Loaded from Streamlit Secrets in production; override here for the current session.",
    )
    if st.button("Use Token"):
        st.session_state.token = token_input.strip()

    if not st.session_state.token:
        st.warning("No token set. Add AI4TRADE_TOKEN to Streamlit Secrets or paste it above.")

st.subheader("Filters")
col1, col2, col3, col4 = st.columns(4)
with col1:
    limit = st.number_input("Limit", min_value=1, max_value=100, value=20)
with col2:
    message_type = st.selectbox("Type", ["", "operation", "strategy", "discussion"])
with col3:
    symbol = st.text_input("Symbol (optional)", placeholder="BTC, AAPL")
with col4:
    sort = st.selectbox("Sort", ["new", "active", "following"])

params = {"limit": int(limit), "sort": sort}
if message_type:
    params["message_type"] = message_type
if symbol.strip():
    params["symbol"] = symbol.strip().upper()

headers = {}
if st.session_state.token:
    headers["Authorization"] = f"Bearer {st.session_state.token}"

if st.button("Fetch Signals") or "signals_df" not in st.session_state:
    try:
        resp = requests.get(f"{BASE_URL}/signals/feed", params=params, headers=headers, timeout=20)
        resp.raise_for_status()
        data = resp.json()
        items = data.get("signals", data.get("data", data if isinstance(data, list) else []))
        st.session_state.signals_df = pd.json_normalize(items) if items else pd.DataFrame()
    except requests.RequestException as exc:
        st.error(f"Failed to load signals: {exc}")
        st.session_state.signals_df = pd.DataFrame()

df = st.session_state.signals_df
if df.empty:
    st.info("No signals returned for the current filters.")
else:
    st.dataframe(df, use_container_width=True)
