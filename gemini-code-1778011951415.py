import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd

# Configuração da página
st.set_page_config(page_title="IA Controle de Recebimento", layout="centered")

st.title("📦 Sistema de Recebimento de Matérias-Primas")
st.markdown("---")

# Conexão com o Google Sheets
# (O link da sua planilha será configurado nos 'Secrets' do Streamlit)
conn = st.connection("gsheets", type=GSheetsConnection)

# 1. Formulário de Entrada de Dados
with st.form(key="recebimento_form"):
    col1, col2 = st.columns(2)
    
    with col1:
        nf = st.text_input("Número da Nota Fiscal")
        fornecedor = st.text_input("Nome do Fornecedor")
        pedido = st.text_input("Nº do Pedido de Compra")
        tipo_emb = st.selectbox("Tipo de Embalagem", ["Pallet", "Caixa", "Tambor", "Saco", "Outro"])
        
    with col2:
        qtd_rec = st.number_input("Quantidade Recebida", min_value=0.0)
        qtd_emb = st.number_input("Quantidade de Embalagens", min_value=0)
        preco_uni = st.number_input("Preço Unitário (R$)", min_value=0.0)
        impostos = st.number_input("Impostos (R$)", min_value=0.0)

    st.markdown("### Validação (Árvore de Decisão)")
    qtd_correta = st.radio("A quantidade de produtos está correta?", ["Sim", "Não"])
    registro_conf = st.radio("Existe registro de confirmação do pedido?", ["Sim", "Não"])
    valor_condiz = st.radio("O valor da cobrança condiz com o entregue?", ["Sim", "Não"])
    erro_recorrente = st.radio("Se houve erro, ele é recorrente?", ["Sim", "Não"])

    submit_button = st.form_submit_button(label="Processar e Salvar")

# 2. Execução da Lógica da Árvore de Decisão
if submit_button:
    preco_total = (qtd_rec * preco_uni) + impostos
    acao_ia = ""
    status_final = ""

    if qtd_correta == "Sim":
        status_final = "LIBERADO"
        acao_ia = "Fornecimento adequado. Registado no histórico do fornecedor."
    else:
        if registro_conf == "Não":
            status_final = "EM ANÁLISE"
            acao_ia = "IA verificará histórico e confiabilidade. Dados registados para treino."
        else:
            # IA identifica o problema (excesso/mercadoria errada)
            if valor_condiz == "Sim":
                status_final = "PAGAMENTO PARCIAL"
                acao_ia = "IA liberará pagamento apenas do que foi entregue."
            else:
                status_final = "BLOQUEADO"
                acao_ia = "IA bloqueou o pagamento por divergência de valores."

    # Adiciona lógica de e-mail/recorrência
    if qtd_correta == "Não":
        if erro_recorrente == "Sim":
            acao_ia += " | ALERTA: Gerando e-mail formal de reclamação e alerta de quebra de contrato."
        else:
            acao_ia += " | Notificação de erro enviada ao fornecedor e registada no histórico."

    # 3. Preparação para Salvar
    st.divider()
    st.subheader("Resultado do Processamento IA")
    st.write(f"**Status de Pagamento:** {status_final}")
    st.info(f"**Ação Recomendada:** {acao_ia}")

    # Exemplo de como os dados seriam salvos na planilha:
    # df_existente = conn.read()
    # (Código para anexar a nova linha e fazer upload)
    st.success("Dados prontos para gravação na Planilha Google.")