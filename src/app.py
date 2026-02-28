import streamlit as st

try:
    from src.nina_service import carregar_contexto, perguntar
except ModuleNotFoundError:
    from nina_service import carregar_contexto, perguntar

contexto = carregar_contexto()

# ============ INTERFACE ============
st.title("🎓 Nina, a Planejadora Financeira")

if pergunta := st.chat_input("Sua dúvida sobre finanças..."):
    st.chat_message("user").write(pergunta)
    with st.spinner("..."):
        st.chat_message("assistant").write(perguntar(pergunta, contexto))