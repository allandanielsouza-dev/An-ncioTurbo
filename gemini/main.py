import streamlit as st
from google import genai
import pandas as pd
from datetime import datetime, timezone, timedelta

st.set_page_config(page_title="AnúncioTurbo IA", page_icon="🚀", layout="centered")

# --- CONFIGURAÇÕES ---
try:
    CHAVE_API_GEMINI = st.secrets["GEMINI_API_KEY"]
except Exception:
    CHAVE_API_GEMINI = ""

ID_PLANILHA = "1lbK5NW7cCT1P8sKeqfAQovRbvAf2K4VHH29qN2o-iDs/"
URL_CSV_PLANILHA = "https://docs" + ".google.com" + "/spreadsheets/d/" + ID_PLANILHA + "/export?format=csv"
LINK_ASSINATURA = "https://pay.kiwify.com.br/8fjAXiy"

client = genai.Client(api_key=CHAVE_API_GEMINI)

# Pega a data de hoje no horário de Brasília (UTC-3)
fuso_brasil = timezone(timedelta(hours=-3))
data_hoje = datetime.now(fuso_brasil).strftime("%Y-%m-%d")

# Memória persistente no servidor para guardar (IP, data) que já usaram o teste hoje
@st.cache_resource
def obter_usos_diarios():
    return set()

usos_diarios = obter_usos_diarios()

try:
    ip_visitante = st.context.headers.get("X-Forwarded-For", "").split(",")[0].strip()
except Exception:
    ip_visitante = ""

# Verifica na Planilha Google (alimentada pela Kiwify) E nos Secrets
def verificar_assinante(email_usuario):
    if not email_usuario:
        return False
    email_limpo = email_usuario.strip().lower()
    
    # 1. Checa na Planilha Google
    try:
        df = pd.read_csv(URL_CSV_PLANILHA, sep=None, engine="python", on_bad_lines="skip")
        df.columns = [str(c).strip().lower() for c in df.columns]
        df['email'] = df['email'].astype(str).str.strip().str.lower()
        df['status'] = df['status'].astype(str).str.strip().str.lower()
        cliente = df[(df['email'] == email_limpo) & (df['status'] == 'ativo')]
        if not cliente.empty:
            return True
    except Exception:
        pass

    # 2. Checa nos Secrets como reserva
    try:
        lista_secrets = st.secrets.get("EMAILS_VIP", "")
        emails_autorizados = [e.strip().lower() for e in lista_secrets.split(",") if e.strip()]
        return email_limpo in emails_autorizados
    except Exception:
        return False

# Verifica se já usou HOJE (pela URL com a data de hoje OU pelo IP na data de hoje)
ja_testou_hoje = (st.query_params.get("usado") == data_hoje) or (ip_visitante != "" and (ip_visitante, data_hoje) in usos_diarios)

# --- BARRA LATERAL ---
with st.sidebar:
    st.header("🔑 Área do Assinante")
    email_digitado = st.text_input("Digite seu e-mail de compra:", placeholder="seuemail@gmail.com")
    
    acesso_vip = verificar_assinante(email_digitado)
    
    if acesso_vip:
        st.success("✅ Assinatura Ativa! Uso Ilimitado.")
    else:
        if email_digitado:
            st.error("❌ E-mail não encontrado ou assinatura inativa.")
        restante = 0 if ja_testou_hoje else 1
        st.info(f"🎁 Anúncios grátis hoje: {restante} de 1")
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
    if not acesso_vip and ja_testou_hoje:
        st.error("🔒 Você já usou seu anúncio gratuito de hoje! Volte amanhã ou assine o Plano VIP para gerar anúncios ilimitados agora.")
        st.link_button("🔓 Liberar Acesso VIP Agora", LINK_ASSINATURA, type="primary")
    elif not produto:
        st.warning("Digite o nome do produto primeiro.")
    else:
        with st.spinner("Gerando anúncio..."):
            prompt = f"""
            Crie um anúncio profissional para {plataforma} com tom {tom}.
            Produto: {produto}. Detalhes: {detalhes}.
            
            REGRAS DE FORMATAÇÃO IMPORTANTES:
            - NÃO use asteriscos (**), hashtags (###) ou traços (---) de Markdown.
            - Use apenas texto limpo, letras maiúsculas nos títulos das seções e emojis discretos (como ✅ ou •) para organizar.
            - Deixe pronto para copiar e colar direto no site de vendas.
            
            Entregue exatamente nesta ordem:
            OPÇÕES DE TÍTULOS (até 60 caracteres):
            (3 opções numeradas)

            DESCRIÇÃO DO PRODUTO:
            (texto persuasivo em tópicos claros)

            PALAVRAS-CHAVE (TAGS):
            (10 palavras-chave separadas por vírgula)
            """
            try:
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt,
                )
                
                if not acesso_vip:
                    st.query_params["usado"] = data_hoje
                    if ip_visitante:
                        usos_diarios.add((ip_visitante, data_hoje))
                
                st.markdown("### 📋 Seu Anúncio Pronto:")
                st.caption("Clique no ícone de copiar no canto superior direito da caixa abaixo:")
                st.code(response.text, language=None, wrap_lines=True)
                
                if not acesso_vip:
                    st.warning("⚠️ Você usou seu anúncio grátis de hoje. Volte amanhã para mais 1 grátis ou assine o VIP no menu lateral para uso ilimitado!")
            except Exception:
                st.error("Nossos servidores estão com alta demanda no momento. Tente novamente em alguns instantes!")
