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
    
    # Inicializar session_state para as filas
    if "queues" not in st.session_state:
        st.session_state.queues = []
    
    if st.button("🔄 Atualizar Lista"):
        try:
            st.session_state.queues = sqs_manager.list_queues(prefix)
            st.success(f"Encontradas {len(st.session_state.queues)} fila(s)")
        except Exception as e:
            st.error(f"❌ Erro ao listar filas: {str(e)}")
    
    # Mostrar filas sempre que existirem
    if st.session_state.queues:
        for i, queue_url in enumerate(st.session_state.queues):
            queue_name = queue_url.split('/')[-1]
            
            with st.expander(f"Fila {i+1}: {queue_name}"):
                st.code(queue_url)
                
                # Carregar informações automaticamente
                try:
                    info = sqs_manager.get_queue_info(queue_name)
                    message_counts = sqs_manager.get_queue_message_count(queue_name)
                    
                    st.subheader("📊 Informações da Fila")
                    st.json(info)
                    
                    st.subheader("📈 Contadores de Mensagens")
                    col_count1, col_count2, col_count3, col_count4 = st.columns(4)
                    
                    with col_count1:
                        st.metric("Visíveis", message_counts['visible'])
                    with col_count2:
                        st.metric("Invisíveis", message_counts['invisible'])
                    with col_count3:
                        st.metric("Atrasadas", message_counts['delayed'])
                    with col_count4:
                        st.metric("Total", message_counts['total'])
                    
                    # Botões para ações
                    col_actions1, col_actions2 = st.columns(2)
                    
                    with col_actions1:
                        if st.button("📤 Enviar Mensagem de Teste", key=f"send_test_{i}"):
                            try:
                                message_id = sqs_manager.send_test_message(queue_name)
                                st.success(f"✅ Mensagem de teste enviada! ID: {message_id}")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Erro ao enviar mensagem: {str(e)}")
                    
                    with col_actions2:
                        if st.button("🗑️ Deletar Fila", key=f"delete_{i}"):
                            try:
                                sqs_manager.delete_queue(queue_name)
                                st.success(f"Fila '{queue_name}' deletada!")
                                # Remover da lista
                                st.session_state.queues.pop(i)
                                st.rerun()
                            except Exception as e:
                                st.error(f"Erro ao deletar: {str(e)}")
                    
                    # Seção para visualizar mensagens
                    st.subheader("📋 Mensagens na Fila")
                    if st.button("👁️ Ver Mensagens", key=f"view_messages_{i}"):
                        try:
                            messages = sqs_manager.receive_messages(queue_name, max_messages=5)
                            
                            if messages:
                                for j, msg in enumerate(messages):
                                    with st.expander(f"Mensagem {j+1}: {msg['MessageId']}"):
                                        st.json({
                                            'MessageId': msg['MessageId'],
                                            'Body': msg['Body'],
                                            'Attributes': msg['Attributes'],
                                            'MessageAttributes': msg['MessageAttributes']
                                        })
                            else:
                                st.info("📭 Nenhuma mensagem encontrada na fila")
                                
                        except Exception as e:
                            st.error(f"Erro ao visualizar mensagens: {str(e)}")
                            
                except Exception as e:
                    st.error(f"Erro ao obter informações: {str(e)}")
    else:
        st.info("📋 Clique em 'Atualizar Lista' para ver as filas")

# Footer
st.markdown("---")
st.markdown("**SQS Manager** - Interface para gerenciar filas no LocalStack")
