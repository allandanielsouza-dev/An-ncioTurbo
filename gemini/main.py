import streamlit as st
from google import genai
import pandas as pd

st.set_page_config(page_title="AnúncioTurbo IA", page_icon="🚀", layout="centered")

# --- CONFIGURAÇÕES DO DONO DO SAAS ---
try:
    CHAVE_API_GEMINI = st.secrets["GEMINI_API_KEY"]
except Exception:
    CHAVE_API_GEMINI = "COLE_SUA_CHAVE_AQUI"

# Cole aqui o ID da sua Planilha Google (entre /d/ e /edit na URL)
URL_CSV_PLANILHA = "https://docs" + "https://doc-0s-0o-sheets.googleusercontent.com/export/v8io3p2de500n9pc80tspehiuc/5te67vlmg4m9g1e92cn4juuuro/1798353670000/111559978273171114077/111559978273171114077/1lbK5NW7cCT1P8sKeqfAQovRbvAf2K4VHH29qN2o-iDs?format=csv&dat=AOCvPn04d97NU5vEDMzpzfppR2Gdxxzb5hPLNXEFWJszBae_yj1Z0P0LTxeG6LUJlg2i9O_f4AjkypyiyT4Fa8wwFYdW4QaWHK4aOopu39TtwbO8lVLGOD3ML_ua7uj53FsUYByuBYTWXfWWx8YLPO1i7mN_CI_vQD0wg6Tp-lE4Iz-Ld7wPZu5rgqBcrUWORYZUw7FqiD3WbzAZZdsJZiuERberWqWD467ajO_IuTgVkmRsDOBY5qZx42g2LUuh6kYuuacu4WSli3-9J8JT08iG2PDvTvpfGnHkKgcSOW8z7wIcY5KQ8S-N1_xyClatem6hrw8t7VlbOs3SzfE4vzGVYhCxcrs108nB9vKR7Pjs7mftrE2I1D4zE-_gROUOJ141foWn9GzJ9LzpIHlhW8a9AwcSrcOJDvfXFY3sDkEC_5Ag0Pe-9j5xifx7QcIqVKdzIGU655lQKrGVSGY8zzO2IV6e7jOQP7t45q7Pke4svxJSUE8QQoyo8Gyz6qgI5cXC1XCXTPPwk5saMaTF9KCpj2Lvk7ErmyGWy8ZnmpKvvNqMc4n9tdSnt1DIuhFFcZnpynRz9MI07LCSXGADLK0uikIS7tW2hMKaqjg3L1t02OrZozOuN4jSoLKW-vP1q2nMkwOyr3ygEBXWkidoX7Kniy3MbZpVC_cji0McolnX7uxsWRFVjlRWe185DlmetZ_qpfkdu4yPQOYwhoWOz4zOidCAKl1BpcgiyXyGaR1oqnfl79Ghpy1SbaXonlQwZQCNmSF32lUNLXrcx-LXbNcQn0aVJ2NuCLZ_iPyHSJkf36OT4Fr7TaFrEecbd6SSag0qbHFeu2pZaTtMMLPGhObW3VGMuYnVn4Uv65c01YIUqAFAo8I40Y1nqvtJ8SWs71TbcEQgrdHjXFNCvE1b_x-09FvPgdNc2mW7NeGnSwir7vTwmIggcU3EpM7RygnVrFdx1mAeMfj5Iy3mvnnzumPuGyrHzcBvABeVz1Sp6WflMjscMJ00R7BnTYCefGolyWs6L_-eyQXfQIVHn-pwDgQ1HGStckbjBxl-mtwIaY9JyiZY4g"

LINK_ASSINATURA = "https://kiwify.com.br"

client = genai.Client(api_key=CHAVE_API_GEMINI)

# Função que verifica se o e-mail está ativo na planilha
def verificar_assinante(email_usuario):
    if not email_usuario:
        return False
    try:
        df = pd.read_csv(URL_CSV_PLANILHA)
        st.sidebar.write(df)
        df.columns = [str(c).strip().lower() for c in df.columns]
        
        df['email'] = df['email'].astype(str).str.strip().str.lower()
        df['status'] = df['status'].astype(str).str.strip().str.lower()
        
        email_limpo = email_usuario.strip().lower()
        cliente = df[(df['email'] == email_limpo) & (df['status'] == 'ativo')]
        return not cliente.empty
    except Exception as erro:
        st.sidebar.warning(f"Detalhe: {erro}")
        return False

# Controle de 1 teste grátis na URL
ja_testou = st.query_params.get("usado") == "1"

# --- BARRA LATERAL (LOGIN POR E-MAIL) ---
with st.sidebar:
    st.header("🔑 Área do Assinante")
    email_digitado = st.text_input("Digite seu e-mail de compra:", placeholder="seuemail@gmail.com")
    
    acesso_vip = verificar_assinante(email_digitado)
    
    if acesso_vip:
        st.success("✅ Assinatura Ativa! Uso Ilimitado.")
    else:
        if email_digitado:
            st.error("❌ E-mail não encontrado ou assinatura inativa.")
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
                
                if not acesso_vip:
                    st.query_params["usado"] = "1"
                
                st.markdown("### 📋 Seu Anúncio Pronto:")
                st.code(response.text, language=None)
                
                if not acesso_vip:
                    st.warning("⚠️ Você usou seu único teste gratuito. Para criar o próximo, assine o VIP no menu lateral.")
            except Exception:
                st.error("Nossos servidores estão com alta demanda no momento. Tente novamente em alguns instantes!")
