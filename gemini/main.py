import streamlit as st
from google import genai
import pandas as pd
from PIL import Image, ImageEnhance
from io import BytesIO
from datetime import datetime, timezone, timedelta

st.set_page_config(page_title="AnúncioTurbo IA — Suíte do Vendedor", page_icon="🚀", layout="centered")

# --- CONFIGURAÇÕES ---
try:
    CHAVE_API_GEMINI = st.secrets["GEMINI_API_KEY"]
except Exception:
    CHAVE_API_GEMINI = ""

ID_PLANILHA = "1lbK5NW7cCT1P8sKeqfAQovRbvAf2K4VHH29qN2o-iDs"
URL_CSV_PLANILHA = "https://docs" + ".google.com" + "/spreadsheets/d/" + ID_PLANILHA + "/export?format=csv"
LINK_ASSINATURA = "https://pay.kiwify.com.br/8fjAXiy"

client = genai.Client(api_key=CHAVE_API_GEMINI)

fuso_brasil = timezone(timedelta(hours=-3))
data_hoje = datetime.now(fuso_brasil).strftime("%Y-%m-%d")

@st.cache_resource
def obter_usos_diarios():
    return set()

usos_diarios = obter_usos_diarios()

try:
    ip_visitante = st.context.headers.get("X-Forwarded-For", "").split(",")[0].strip()
except Exception:
    ip_visitante = ""

def verificar_assinante(email_usuario):
    if not email_usuario:
        return False
    email_limpo = email_usuario.strip().lower()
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
    try:
        lista_secrets = st.secrets.get("EMAILS_VIP", "")
        emails_autorizados = [e.strip().lower() for e in lista_secrets.split(",") if e.strip()]
        return email_limpo in emails_autorizados
    except Exception:
        return False

ja_testou_hoje = (st.query_params.get("usado") == data_hoje) or (ip_visitante != "" and (ip_visitante, data_hoje) in usos_diarios)

# --- BARRA LATERAL ---
with st.sidebar:
    st.header("🔑 Área do Assinante")
    email_digitado = st.text_input("Digite seu e-mail de compra:", placeholder="seuemail@gmail.com")
    acesso_vip = verificar_assinante(email_digitado)
    
    if acesso_vip:
        st.success("✅ Plano VIP Ativo (4 Ferramentas Liberadas)")
    else:
        if email_digitado:
            st.error("❌ E-mail não encontrado ou assinatura inativa.")
        restante = 0 if ja_testou_hoje else 1
        st.info(f"🎁 Teste grátis hoje: {restante} de 1 (Gerador de Anúncios)")
        st.markdown("### 💎 O que o VIP libera:")
        st.markdown("""
        - ✅ **Anúncios SEO Ilimitados**
        - ✅ **Calculadora de Lucro Shopee/ML 2026**
        - ✅ **Criador de Imagens de Produto com IA**
        - ✅ **Otimizador de Fotos (1000x1000 HD)**
        """)
        st.link_button("🚀 Liberar Tudo por R$ 29,90/mês", LINK_ASSINATURA, type="primary")

# --- CABEÇALHO E ABAS ---
st.title("🚀 AnúncioTurbo IA")
st.subheader("Crie anúncios, gere fotos profissionais e calcule seu lucro real na Shopee e Mercado Livre")

aba1, aba2, aba3, aba4 = st.tabs([
    "🚀 Gerador de Anúncios",
    "💰 Calculadora de Lucro",
    "🎨 Criar Imagem IA",
    "✨ Otimizar Foto Loja"
])

# --- ABA 1: GERADOR DE ANÚNCIOS ---
with aba1:
    col1, col2 = st.columns(2)
    with col1:
        plataforma = st.selectbox("Plataforma:", ["Shopee", "Mercado Livre", "OLX"])
    with col2:
        tom = st.selectbox("Tom:", ["Persuasivo e Direto", "Profissional", "Urgente (Oferta)"])

    produto = st.text_input("Nome do produto:", placeholder="Ex: Fone Bluetooth TWS")
    detalhes = st.text_area("Detalhes do produto:", placeholder="Ex: Bateria 6h, à prova d'água, cabo USB-C")

    if st.button("✨ Gerar Anúncio Otimizado", type="primary"):
        if not acesso_vip and ja_testou_hoje:
            st.error("🔒 Você já usou seu teste gratuito de hoje! Volte amanhã ou assine o VIP para liberar todas as ferramentas.")
            st.link_button("🔓 Liberar Acesso VIP Agora", LINK_ASSINATURA, type="primary")
        elif not produto:
            st.warning("Digite o nome do produto primeiro.")
        else:
            with st.spinner("Gerando anúncio..."):
                prompt = f"""
                Crie um anúncio profissional para {plataforma} com tom {tom}.
                Produto: {produto}. Detalhes: {detalhes}.
                REGRAS: NÃO use asteriscos (**), hashtags (###) ou traços (---). Use texto limpo, letras maiúsculas nos títulos e emojis discretos (✅ ou •).
                Entregue nesta ordem:
                OPÇÕES DE TÍTULOS (até 60 caracteres):
                DESCRIÇÃO DO PRODUTO:
                PALAVRAS-CHAVE (TAGS):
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
                    st.code(response.text, language=None, wrap_lines=True)
                    if not acesso_vip:
                        st.warning("⚠️ Teste diário utilizado! Assine o VIP no menu lateral para uso ilimitado e criação de imagens com IA.")
                except Exception:
                    st.error("Alta demanda no momento. Tente novamente em alguns instantes!")
# --- ABA 2: CALCULADORA DE LUCRO REAL ---
with aba2:
    st.markdown("### 💰 Calculadora de Precificação & Lucro Real (2026)")
    if not acesso_vip:
        st.info("🔒 Ferramenta exclusiva para assinantes VIP. Calcule as taxas exatas da Shopee e Mercado Livre.")
        st.link_button("🔓 Desbloquear Calculadora VIP", LINK_ASSINATURA, type="primary")
    else:
        mkt_calc = st.radio("Selecione o Marketplace:", ["Shopee (Regras 2026)", "Mercado Livre"], horizontal=True)
        
        c1, c2 = st.columns(2)
        with c1:
            custo_prod = st.number_input("Custo do Produto (R$):", min_value=0.0, value=25.00, step=1.0)
            custo_emb = st.number_input("Embalagem / Etiqueta (R$):", min_value=0.0, value=1.50, step=0.5)
            imposto_pct = st.number_input("Imposto / Simples Nacional (%):", min_value=0.0, max_value=50.0, value=6.0, step=0.5)
        with c2:
            preco_venda = st.number_input("Preço de Venda Pretendido (R$):", min_value=1.0, value=64.90, step=1.0)
            if mkt_calc == "Shopee (Regras 2026)":
                tipo_conta = st.selectbox("Tipo de Conta:", ["CNPJ", "CPF (+R$ 3,00/item)"])
            else:
                tipo_anuncio = st.selectbox("Tipo de Anúncio:", ["Clássico (12%)", "Premium (17%)"])
                frete_ml = st.number_input("Custo Fixo / Frete ML (R$):", min_value=0.0, value=6.50, step=0.5)

        if mkt_calc == "Shopee (Regras 2026)":
            comissao_pct = 0.20 if preco_venda < 80 else 0.14
            if preco_venda < 80:
                taxa_fixa = 4.50
            elif preco_venda < 100:
                taxa_fixa = 16.00
            elif preco_venda < 200:
                taxa_fixa = 20.00
            else:
                taxa_fixa = 26.00
            if "CPF" in tipo_conta:
                taxa_fixa += 3.00
            total_taxas = (preco_venda * comissao_pct) + taxa_fixa + (preco_venda * (imposto_pct / 100))
        else:
            comissao_pct = 0.12 if "Clássico" in tipo_anuncio else 0.17
            total_taxas = (preco_venda * comissao_pct) + frete_ml + (preco_venda * (imposto_pct / 100))

        lucro_liq = preco_venda - custo_prod - custo_emb - total_taxas
        margem_real = (lucro_liq / preco_venda) * 100 if preco_venda > 0 else 0

        st.markdown("---")
        m1, m2, m3 = st.columns(3)
        m1.metric("Total Taxas + Imposto", f"R$ {total_taxas:.2f}")
        m2.metric("Lucro Líquido Real", f"R$ {lucro_liq:.2f}")
        m3.metric("Margem de Lucro", f"{margem_real:.1f}%")

        if lucro_liq <= 0:
            st.error("⚠️ Atenção: Neste preço você está tendo PREJUÍZO! Aumente o preço de venda.")
        elif margem_real < 15:
            st.warning("🟡 Margem apertada (abaixo de 15%). Cuidado com devoluções ou Ads.")
        else:
            st.success("✅ Excelente! Precificação saudável com boa margem de lucro.")
            
# --- ABA 3: CRIADOR DE BANNER DE OFERTA (100% GRATUITO E ILIMITADO) ---
with aba3:
    st.markdown("### 🎨 Criador de Foto com Selo de Oferta (Alta Conversão)")
    if not acesso_vip:
        st.info("🔒 Ferramenta exclusiva para assinantes VIP. Adicione molduras de destaque e selos promocionais nas fotos dos seus produtos para multiplicar os cliques.")
        st.link_button("🔓 Desbloquear Criador de Banners VIP", LINK_ASSINATURA, type="primary")
    else:
        from PIL import ImageDraw, ImageFont

        foto_banner = st.file_uploader("Envie a foto do seu produto:", type=["png", "jpg", "jpeg", "webp"], key="banner_foto")
        
        c_b1, c_b2 = st.columns(2)
        with c_b1:
            faixa_topo = st.selectbox("Faixa superior de destaque:", [
                "OFERTA RELÂMPAGO ⚡",
                "ENVIO IMEDIATO 🚚",
                "MAIS VENDIDO 🏆",
                "QUEIMA DE ESTOQUE 🔥",
                "QUALIDADE PREMIUM ⭐"
            ])
            cor_tema = st.selectbox("Cor da moldura:", [
                "Laranja Shopee (#EE4D2D)",
                "Amarelo Mercado Livre (#FFE600)",
                "Vermelho Urgência (#DC2626)",
                "Azul Confiança (#2563EB)"
            ])
        with c_b2:
            selo_canto = st.text_input("Texto do selo de oferta (canto):", value="50% OFF", max_chars=14)
            rodape_texto = st.text_input("Texto inferior (opcional):", value="GARANTIA E NOTA FISCAL", max_chars=28)

        if foto_banner is not None:
            # Define as cores
            if "Laranja" in cor_tema:
                cor_fundo = (238, 77, 45)
                cor_texto_faixa = (255, 255, 255)
            elif "Amarelo" in cor_tema:
                cor_fundo = (255, 230, 0)
                cor_texto_faixa = (20, 20, 20)
            elif "Vermelho" in cor_tema:
                cor_fundo = (220, 38, 38)
                cor_texto_faixa = (255, 255, 255)
            else:
                cor_fundo = (37, 99, 235)
                cor_texto_faixa = (255, 255, 255)

            # Cria base quadrada 1000x1000 com borda temática
            canvas = Image.new("RGB", (1000, 1000), cor_fundo)
            miolo = Image.new("RGB", (940, 820), (255, 255, 255))
            
            prod_img = Image.open(foto_banner).convert("RGB")
            prod_img.thumbnail((880, 760), Image.Resampling.LANCZOS)
            px = (940 - prod_img.width) // 2
            py = (820 - prod_img.height) // 2
            miolo.paste(prod_img, (px, py))
            
            canvas.paste(miolo, (30, 100))
            draw = ImageDraw.Draw(canvas)

            # Carrega fonte padrão ampliada
            try:
                fonte_grande = ImageFont.load_default(size=46)
                fonte_selo = ImageFont.load_default(size=38)
                fonte_rodape = ImageFont.load_default(size=34)
            except Exception:
                fonte_grande = ImageFont.load_default()
                fonte_selo = ImageFont.load_default()
                fonte_rodape = ImageFont.load_default()

            # Texto da faixa superior
            draw.text((500, 50), faixa_topo.upper(), fill=cor_texto_faixa, font=fonte_grande, anchor="mm")

            # Texto do rodapé
            if rodape_texto.strip():
                draw.text((500, 960), rodape_texto.upper(), fill=cor_texto_faixa, font=fonte_rodape, anchor="mm")

            # Selo circular/retangular no canto superior direito
            if selo_canto.strip():
                draw.rounded_rectangle([680, 125, 950, 215], radius=20, fill=(220, 38, 38), outline=(255, 255, 255), width=4)
                draw.text((815, 170), selo_canto.upper(), fill=(255, 255, 255), font=fonte_selo, anchor="mm")

            st.image(canvas, caption="Banner promocional pronto (1000x1000px)", use_container_width=True)
            
            buf_ban = BytesIO()
            canvas.save(buf_ban, format="JPEG", quality=92)
            st.download_button(
                label="⬇️ Baixar Banner de Oferta Pronto (JPG)",
                data=buf_ban.getvalue(),
                file_name="banner_oferta_vip.jpg",
                mime="image/jpeg",
                type="primary"
            )

# --- ABA 4: OTIMIZADOR DE FOTOS PARA LOJA ---
with aba4:
    st.markdown("### ✨ Preparador de Fotos Padrão Shopee / Mercado Livre")
    if not acesso_vip:
        st.info("🔒 Ferramenta exclusiva para assinantes VIP. Ajuste qualquer foto para o tamanho quadrado oficial (1000x1000px).")
        st.link_button("🔓 Desbloquear Otimizador VIP", LINK_ASSINATURA, type="primary")
    else:
        arquivo_foto = st.file_uploader("Envie a foto do seu produto:", type=["png", "jpg", "jpeg", "webp"], key="otimizar_foto")
        c_opt1, c_opt2 = st.columns(2)
        with c_opt1:
            nitidez = st.slider("Realce de Nitidez:", 1.0, 2.0, 1.3, 0.1)
        with c_opt2:
            contraste = st.slider("Contraste / Cores Vivas:", 1.0, 1.5, 1.15, 0.05)

        if arquivo_foto is not None:
            img_orig = Image.open(arquivo_foto).convert("RGB")
            img_orig.thumbnail((920, 920), Image.Resampling.LANCZOS)
            fundo_quadrado = Image.new("RGB", (1000, 1000), (255, 255, 255))
            pos_x = (1000 - img_orig.width) // 2
            pos_y = (1000 - img_orig.height) // 2
            fundo_quadrado.paste(img_orig, (pos_x, pos_y))

            img_final = ImageEnhance.Sharpness(fundo_quadrado).enhance(nitidez)
            img_final = ImageEnhance.Contrast(img_final).enhance(contraste)

            st.image(img_final, caption="Pronta: 1000x1000px com enquadramento quadrado oficial", use_container_width=True)
            
            buf_opt = BytesIO()
            img_final.save(buf_opt, format="JPEG", quality=92, optimize=True)
            st.download_button(
                label="⬇️ Baixar Foto Pronta (1000x1000 JPG)",
                data=buf_opt.getvalue(),
                file_name="produto_1000x1000_hd.jpg",
                mime="image/jpeg",
                type="primary"
            )
