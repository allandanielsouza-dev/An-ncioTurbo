import streamlit as st
from google import genai

st.set_page_config(page_title="AnúncioTurbo IA", page_icon="🚀", layout="centered")

# --- CONFIGURAÇÕES ---
try:
    CHAVE_API_GEMINI = st.secrets["GEMINI_API_KEY"]
except Exception:
    CHAVE_API_GEMINI = "COLE_SUA_CHAVE_AQUI"
SENHAS_VALIDAS = ["VIP2026", "TURBO99"]
LINK_ASSINATURA = "https://kiwify.com.br"

client = genai.Client(api_key=CHAVE_API_GEMINI)

# Verifica se o usuário já usou o teste grátis (salvo na URL para não zerar no F5)
ja_testou = st.query_params.get("usado") == "1"

# --- BARRA LATERAL ---
with st.sidebar:
    st.header("🔑 Área do Assinante")
    senha_digitada = st.text_input("Chave de acesso VIP:", type="password")
    acesso_vip = senha_digitada in SENHAS_VALIDAS

    if acesso_vip:
        st.success("✅ Plano VIP Ativo (Ilimitado)")
    else:
        restante = 0 if ja_testou else 1
        st.info(f"🎁 Testes grátis restantes: {restante} de 1")
        st.markdown("---")
        st.link_button("🚀 Assinar VIP (R$ 29,90/mês)", LINK_ASSINATURA, type="primary")

# --- TELA PRINCIPAL ---
st.title("🚀 AnúncioTurbo IA")
st.subheader("Crie anúncios que vendem na Shopee e Mercado Livre em segundos")

col1, col2 = st.columns(2)
with col1:
    plataforma = st.selectbox("Plataforma:", ["Shopee", "Mercado Livre", "OLX"])
with col2:
    tom = st.selectbox("Tom:", ["Persuasivo e Direto", "Profissional", "Urgente (Oferta)"])

produto = st.text_input("Nome do produto:", placeholder="Ex: Fone Bluetooth TWS")
detalhes = st.text_area("Detalhes do produto:", placeholder="Ex: Bateria 6h, à prova d'água, cabo USB-C")

if st.button("✨ Gerar Anúncio Otimizado", type="primary"):
    if not acesso_vip and ja_testou:
        st.error("🔒 Seu teste gratuito acabou! Assine o Plano VIP para gerar anúncios ilimitados.")
        st.link_button("🔓 Liberar Acesso VIP Agora", LINK_ASSINATURA, type="primary")
    elif not produto:
        st.warning("Digite o nome do produto primeiro.")
    else:
        with st.spinner("Gerando anúncio..."):
            prompt = f"""
            Crie um anúncio para {plataforma} com tom {tom}.
            Produto: {produto}. Detalhes: {detalhes}.
            Entregue: 3 títulos otimizados (até 60 caracteres), descrição persuasiva em tópicos e 10 palavras-chave.
            """
            try:
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt,
                )

                # Marca na URL que o teste grátis foi gasto
                if not acesso_vip:
                    st.query_params["usado"] = "1"

                st.markdown("### 📋 Seu Anúncio Pronto:")
                st.code(response.text, language=None)

                if not acesso_vip:
                    st.warning(
                        "⚠️ Você usou seu único teste gratuito. Para criar o próximo, ative sua chave VIP no menu lateral.")
            except Exception:
                st.error("Nossos servidores estão com alta demanda no momento. Tente novamente em alguns instantes!")
