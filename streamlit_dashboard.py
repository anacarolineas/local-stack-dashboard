import streamlit as st
import json
from sqs_manager import SQSManager

st.set_page_config(
    page_title="SQS Dashboard - LocalStack",
    page_icon="📬",
    layout="wide"
)

st.title("📬 LocalStack SQS")
st.markdown("---")

# Inicializar o gerenciador SQS
@st.cache_resource
def get_sqs_manager():
    return SQSManager()

sqs_manager = get_sqs_manager()

# Dashboard principal
# Seção de criação simplificada de filas
st.subheader("📝 Criar Filas")

with st.form("simple_create_queues_form"):
    queue_names_input = st.text_area(
        "Nomes das Filas (separados por vírgula)",
        placeholder="fila-1, fila-2, fila-teste",
        help="Configurações padrão:\n• Retenção: 14 dias\n• Timeout: 5 minutos\n• Long polling: 20s\n• Delay: 0s"
    )
    
    submitted = st.form_submit_button("🚀 Criar Filas")
    
    if submitted and queue_names_input.strip():
        queue_names = [name.strip() for name in queue_names_input.split(',') if name.strip()]
        
        if queue_names:
            success_count = 0
            error_count = 0
            
            # Atributos padrão
            default_attributes = {
                'MessageRetentionPeriod': '1209600',  # 14 dias
                'VisibilityTimeout': '300',           # 5 minutos
                'ReceiveMessageWaitTimeSeconds': '20', # Long polling
                'DelaySeconds': '0'                   # Sem delay
            }
            
            for queue_name in queue_names:
                try:
                    queue_url = sqs_manager.create_queue(queue_name, default_attributes)
                    success_count += 1
                except Exception as e:
                    st.error(f"❌ Erro ao criar fila '{queue_name}': {str(e)}")
                    error_count += 1
            
            if success_count > 0:
                st.success(f"✅ {success_count} fila(s) criada(s) com sucesso!")
            if error_count > 0:
                st.error(f"❌ {error_count} fila(s) falharam na criação.")
            
            # Atualizar lista de filas após criação
            st.rerun()

st.markdown("---")

# Seção de listagem de filas
st.subheader("📋 Filas Criadas")

# Inicializar session_state para as filas
if "dashboard_queues" not in st.session_state:
    st.session_state.dashboard_queues = []

# Botão para atualizar lista
col1, col2 = st.columns([1, 4])
with col1:
    if st.button("🔄 Atualizar Lista"):
        try:
            st.session_state.dashboard_queues = sqs_manager.list_queues()
            st.success(f"Encontradas {len(st.session_state.dashboard_queues)} fila(s)")
        except Exception as e:
            st.error(f"❌ Erro ao listar filas: {str(e)}")

# Carregar filas automaticamente se não estiverem carregadas
if not st.session_state.dashboard_queues:
    try:
        st.session_state.dashboard_queues = sqs_manager.list_queues()
    except Exception as e:
        st.error(f"❌ Erro ao carregar filas: {str(e)}")

# Mostrar filas
if st.session_state.dashboard_queues:
    for queue_url in st.session_state.dashboard_queues:
        queue_name = queue_url.split('/')[-1]
        # Usar o nome da fila como chave única em vez do índice
        queue_key = queue_name.replace('-', '_').replace('.', '_')
        
        # Card para cada fila
        with st.container():
            col_info, col_actions = st.columns([3, 2])

            with col_info:
                st.write(f"**📬 {queue_name}**")
                st.caption(f"URL: {queue_url}")
                
                # Informações básicas da fila
                try:
                    message_counts = sqs_manager.get_queue_message_count(queue_name)
                    col_msg1, col_msg2, col_msg3 = st.columns(3)
                    with col_msg1:
                        st.metric("Visíveis", message_counts['visible'])
                    with col_msg2:
                        st.metric("Invisíveis", message_counts['invisible'])
                    with col_msg3:
                        st.metric("Total", message_counts['total'])
                except:
                    st.caption("Informações não disponíveis")
            
            with col_actions:
                # Organizar botões em colunas
                col_view, col_delete = st.columns(2)
                
                with col_view:
                    # Botão de Visualizar
                    if st.button("👁️ Visualizar", key=f"view_{queue_key}"):
                        st.session_state[f"view_modal_{queue_key}"] = True
                
                with col_delete:
                    # Botão de Deletar
                    if st.button("🗑️ Deletar", key=f"delete_{queue_key}"):
                        st.session_state[f"delete_confirm_{queue_key}"] = True
        
        # Modal de Visualização (fora da seção de ações)
        if st.session_state.get(f"view_modal_{queue_key}", False):
            with st.expander(f"👁️ Visualizando: {queue_name}", expanded=True):
                # Seção para enviar mensagem
                st.subheader("📤 Enviar Mensagem")
                with st.form(f"send_message_form_{queue_key}"):
                    message_body = st.text_area(
                        "Conteúdo da Mensagem",
                        placeholder="Digite sua mensagem aqui...",
                        height=100
                    )
                    
                    col_send, col_cancel_send = st.columns(2)
                    with col_send:
                        if st.form_submit_button("📤 Enviar"):
                            if message_body.strip():
                                try:
                                    message_id = sqs_manager.send_test_message(queue_name, message_body)
                                    st.success(f"✅ Mensagem enviada! ID: {message_id}")
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"❌ Erro ao enviar mensagem: {str(e)}")
                            else:
                                st.error("❌ Por favor, digite uma mensagem.")
                    
                    with col_cancel_send:
                        if st.form_submit_button("❌ Cancelar"):
                            pass
                
                st.markdown("---")
                
                # Seção para visualizar mensagens
                st.subheader("📋 Mensagens na Fila")
                
                # Controles para paginação
                col_refresh, col_messages = st.columns([1, 2])
                with col_refresh:
                    if st.button("🔄 Atualizar", key=f"refresh_{queue_key}"):
                        st.rerun()
                
                with col_messages:
                    max_messages = st.selectbox(
                        "Mensagens por página:",
                        [5, 10, 20],
                        index=1,
                        key=f"max_msg_{queue_key}"
                    )
                
                try:
                    # Visualizar mensagens (sem deletar)
                    messages = sqs_manager.peek_messages(queue_name, max_messages)
                    
                    if messages:
                        # Preparar dados para tabela
                        table_data = []
                        for msg in messages:
                            # Extrair timestamp se disponível
                            sent_timestamp = msg['Attributes'].get('SentTimestamp', 'N/A')
                            if sent_timestamp != 'N/A':
                                try:
                                    import datetime
                                    dt = datetime.datetime.fromtimestamp(int(sent_timestamp) / 1000)
                                    formatted_time = dt.strftime("%Y-%m-%d %H:%M:%S")
                                except:
                                    formatted_time = sent_timestamp
                            else:
                                formatted_time = 'N/A'
                            
                            table_data.append({
                                'ID': msg['MessageId'][:8] + '...',  # Truncar ID
                                'Conteúdo': msg['Body'][:50] + ('...' if len(msg['Body']) > 50 else ''),  # Truncar conteúdo
                                'Enviado em': formatted_time,
                                'Tentativas': msg['Attributes'].get('ApproximateReceiveCount', '1'),
                                'Ações': 'Ver detalhes'
                            })
                        
                        # Criar tabela com pandas-like interface
                        if table_data:
                            # Ordenar por data (mais recentes primeiro)
                            sorted_data = sorted(table_data, key=lambda x: x['Enviado em'], reverse=True)
                            
                            # Mostrar tabela
                            for i, msg_data in enumerate(sorted_data):
                                with st.container():
                                    col_id, col_content, col_time, col_attempts, col_actions = st.columns([1, 3, 2, 1, 1])
                                    
                                    with col_id:
                                        st.text(msg_data['ID'])
                                    
                                    with col_content:
                                        st.text(msg_data['Conteúdo'])
                                    
                                    with col_time:
                                        st.text(msg_data['Enviado em'])
                                    
                                    with col_attempts:
                                        st.text(msg_data['Tentativas'])
                                    
                                    with col_actions:
                                        if st.button("🔍", key=f"detail_{queue_key}_{i}", help="Ver detalhes completos"):
                                            st.session_state[f"show_detail_{queue_key}_{i}"] = True
                                    
                                    # Mostrar detalhes completos se solicitado
                                    if st.session_state.get(f"show_detail_{queue_key}_{i}", False):
                                        st.markdown(f"**📋 Detalhes da mensagem {msg_data['ID']}**")
                                        msg = messages[i]
                                        st.json({
                                            'MessageId': msg['MessageId'],
                                            'Body': msg['Body'],
                                            'Attributes': msg['Attributes'],
                                            'MessageAttributes': msg['MessageAttributes']
                                        })
                                        
                                        if st.button("❌ Fechar Detalhes", key=f"close_detail_{queue_key}_{i}"):
                                            st.session_state[f"show_detail_{queue_key}_{i}"] = False
                                            st.rerun()
                                    
                                    st.markdown("---")
                        
                        st.info(f"📊 Mostrando {len(messages)} mensagem(s) de {message_counts.get('total', 'N/A')} total")
                        
                    else:
                        st.info("📭 Nenhuma mensagem encontrada na fila")
                        
                except Exception as e:
                    st.error(f"❌ Erro ao carregar mensagens: {str(e)}")
                
                # Botão para fechar modal
                st.markdown("---")
                if st.button("❌ Fechar Modal", key=f"close_modal_{queue_key}"):
                    st.session_state[f"view_modal_{queue_key}"] = False
                    st.rerun()
        
        # Confirmação de Exclusão
        if st.session_state.get(f"delete_confirm_{queue_key}", False):
            st.warning(f"⚠️ Tem certeza que deseja deletar a fila '{queue_name}'?")
            st.error("⚠️ **ATENÇÃO:** Esta ação não pode ser desfeita!")
            
            col_yes, col_no = st.columns(2)
            with col_yes:
                if st.button("✅ Sim, Deletar", key=f"confirm_delete_{queue_key}"):
                    try:
                        sqs_manager.delete_queue(queue_name)
                        st.success(f"✅ Fila '{queue_name}' deletada!")
                        
                        # Limpar estados relacionados a esta fila
                        st.session_state[f"delete_confirm_{queue_key}"] = False
                        
                        # Recarregar lista de filas
                        try:
                            st.session_state.dashboard_queues = sqs_manager.list_queues()
                        except:
                            pass
                        
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Erro ao deletar: {str(e)}")
            
            with col_no:
                if st.button("❌ Cancelar", key=f"cancel_delete_{queue_key}"):
                    st.session_state[f"delete_confirm_{queue_key}"] = False
                    st.rerun()
        
        st.markdown("---")
else:
    st.info("📭 Nenhuma fila encontrada. Crie suas primeiras filas usando o formulário acima.")

# Footer
st.markdown("---")
st.markdown("**SQS Manager** - Interface para gerenciar filas no LocalStack")