import streamlit as st
import json
from sqs_manager import SQSManager

st.set_page_config(
    page_title="SQS Dashboard - LocalStack",
    page_icon="📬",
    layout="wide"
)

st.title("📬 SQS Dashboard - LocalStack")
st.markdown("---")

# Inicializar o gerenciador SQS
@st.cache_resource
def get_sqs_manager():
    return SQSManager()

sqs_manager = get_sqs_manager()

# Sidebar para navegação
st.sidebar.title("Menu")
page = st.sidebar.selectbox(
    "Escolha uma opção:",
    ["🏠 Dashboard", "➕ Criar Fila", "📋 Listar Filas"]
)

if page == "🏠 Dashboard":
    st.header("Dashboard")
    st.info("Bem-vindo ao SQS Manager! Use o menu lateral para gerenciar suas filas.")
    
    # Estatísticas rápidas
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Status", "🟢 Conectado")
    with col2:
        st.metric("Endpoint", "LocalStack")
    with col3:
        st.metric("Região", "us-east-1")

elif page == "➕ Criar Fila":
    st.header("Criar Nova Fila")
    
    with st.form("create_queue_form"):
        queue_name = st.text_input("Nome da Fila", placeholder="minha-fila-teste")
        
        st.subheader("Atributos da Fila (Opcional)")
        col1, col2 = st.columns(2)
        
        with col1:
            retention_period = st.number_input(
                "Período de Retenção (segundos)", 
                min_value=60, 
                max_value=1209600, 
                value=1209600,
                help="Tempo que as mensagens ficam na fila (máx: 14 dias)"
            )
            visibility_timeout = st.number_input(
                "Timeout de Visibilidade (segundos)", 
                min_value=0, 
                max_value=43200, 
                value=300,
                help="Tempo que uma mensagem fica invisível após ser recebida"
            )
        
        with col2:
            receive_wait_time = st.number_input(
                "Tempo de Espera para Receber (segundos)", 
                min_value=0, 
                max_value=20, 
                value=20,
                help="Long polling para receber mensagens"
            )
            delay_seconds = st.number_input(
                "Delay Inicial (segundos)", 
                min_value=0, 
                max_value=900, 
                value=0,
                help="Delay antes da primeira mensagem ficar visível"
            )
        
        submitted = st.form_submit_button("Criar Fila")
        
        if submitted and queue_name:
            try:
                attributes = {
                    'MessageRetentionPeriod': str(retention_period),
                    'VisibilityTimeout': str(visibility_timeout),
                    'ReceiveMessageWaitTimeSeconds': str(receive_wait_time),
                    'DelaySeconds': str(delay_seconds)
                }
                
                queue_url = sqs_manager.create_queue(queue_name, attributes)
                st.success(f"✅ Fila '{queue_name}' criada com sucesso!")
                st.code(queue_url)
                
            except Exception as e:
                st.error(f"❌ Erro ao criar fila: {str(e)}")

elif page == "📋 Listar Filas":
    st.header("Listar Filas")
    
    # Campo para filtrar por prefixo
    prefix = st.text_input("Filtrar por prefixo (opcional)", placeholder="minha-fila")
    
    if st.button("🔄 Atualizar Lista"):
        try:
            queues = sqs_manager.list_queues(prefix)
            
            if queues:
                st.success(f"Encontradas {len(queues)} fila(s)")
                
                for i, queue_url in enumerate(queues):
                    with st.expander(f"Fila {i+1}: {queue_url.split('/')[-1]}"):
                        st.code(queue_url)
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.button(f"ℹ️ Info", key=f"info_{i}"):
                                try:
                                    queue_name = queue_url.split('/')[-1]
                                    info = sqs_manager.get_queue_info(queue_name)
                                    st.json(info)
                                except Exception as e:
                                    st.error(f"Erro ao obter informações: {str(e)}")
                        
                        with col2:
                            if st.button(f"🗑️ Deletar", key=f"delete_{i}"):
                                try:
                                    queue_name = queue_url.split('/')[-1]
                                    sqs_manager.delete_queue(queue_name)
                                    st.success(f"Fila '{queue_name}' deletada!")
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"Erro ao deletar: {str(e)}")
            else:
                st.info("📋 Nenhuma fila encontrada")
                
        except Exception as e:
            st.error(f"❌ Erro ao listar filas: {str(e)}")

# Footer
st.markdown("---")
st.markdown("**SQS Manager** - Interface para gerenciar filas no LocalStack")
