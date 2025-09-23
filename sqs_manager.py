import boto3
import json
import os
from typing import Dict, Optional, List
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv('config.env')

class SQSManager:
    def __init__(self):
        """
        Inicializa o gerenciador de filas SQS para LocalStack
        """
        self.endpoint_url = os.getenv('LOCALSTACK_ENDPOINT_URL')
        self.region = os.getenv('AWS_REGION')
        
        self.sqs_client = boto3.client(
            'sqs',
            endpoint_url=self.endpoint_url,
            region_name=self.region,
            aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
            aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
        )
    
    def create_queue(self, queue_name: str, attributes: Optional[Dict] = None) -> str:
        """
        Cria uma nova fila SQS
        
        Args:
            queue_name: Nome da fila
            attributes: Atributos opcionais da fila (retenção, timeout, etc.)
            
        Returns:
            URL da fila criada
            
        Raises:
            Exception: Se houver erro na criação da fila
        """
        try:
            # Atributos padrão se não fornecidos
            if attributes is None:
                attributes = {
                    'MessageRetentionPeriod': '1209600',  # 14 dias
                    'VisibilityTimeout': '300',  # 5 minutos
                    'ReceiveMessageWaitTimeSeconds': '20'  # Long polling
                }
            
            print(f"Criando fila: {queue_name}")
            
            response = self.sqs_client.create_queue(
                QueueName=queue_name,
                Attributes=attributes
            )
            
            queue_url = response['QueueUrl']
            print(f"✅ Fila '{queue_name}' criada com sucesso!")
            print(f"   URL: {queue_url}")
            
            return queue_url
            
        except Exception as e:
            print(f"Erro ao criar fila '{queue_name}': {str(e)}")
            raise
    
    def list_queues(self, prefix: Optional[str] = None) -> List[str]:
        """
        Lista todas as filas existentes
        
        Args:
            prefix: Prefixo opcional para filtrar filas
            
        Returns:
            Lista com URLs das filas
        """
        try:
            params = {}
            if prefix:
                params['QueueNamePrefix'] = prefix
            
            response = self.sqs_client.list_queues(**params)
            
            if 'QueueUrls' in response:
                queues = response['QueueUrls']
                print(f"Filas encontradas: {len(queues)}")
                for queue_url in queues:
                    print(f"   - {queue_url}")
                return queues
            else:
                print("📋 Nenhuma fila encontrada")
                return []
                
        except Exception as e:
            print(f"Erro ao listar filas: {str(e)}")
            raise
    
    def delete_queue(self, queue_name: str) -> bool:
        """
        Deleta uma fila
        
        Args:
            queue_name: Nome da fila a ser deletada
            
        Returns:
            True se deletada com sucesso
        """
        try:
            # Obter URL da fila
            queue_url = self.sqs_client.get_queue_url(QueueName=queue_name)['QueueUrl']
            
            print(f"��️ Deletando fila: {queue_name}")
            
            self.sqs_client.delete_queue(QueueUrl=queue_url)
            
            print(f"✅ Fila '{queue_name}' deletada com sucesso!")
            return True
            
        except Exception as e:
            print(f"Erro ao deletar fila '{queue_name}': {str(e)}")
            raise
    
    def get_queue_info(self, queue_name: str) -> Dict:
        """
        Obtém informações detalhadas de uma fila
        
        Args:
            queue_name: Nome da fila
            
        Returns:
            Dicionário com informações da fila
        """
        try:
            queue_url = self.sqs_client.get_queue_url(QueueName=queue_name)['QueueUrl']
            
            response = self.sqs_client.get_queue_attributes(
                QueueUrl=queue_url,
                AttributeNames=['All']
            )
            
            print(f"Informações da fila '{queue_name}':")
            for attr, value in response['Attributes'].items():
                print(f"   {attr}: {value}")
            
            return response['Attributes']
            
        except Exception as e:
            print(f"Erro ao obter informações da fila '{queue_name}': {str(e)}")
            raise

    def get_queue_message_count(self, queue_name: str) -> Dict:
        """
        Obtém a quantidade de mensagens em uma fila
        
        Args:
            queue_name: Nome da fila
            
        Returns:
            Dicionário com contadores de mensagens
        """
        try:
            queue_url = self.sqs_client.get_queue_url(QueueName=queue_name)['QueueUrl']
            
            response = self.sqs_client.get_queue_attributes(
                QueueUrl=queue_url,
                AttributeNames=['ApproximateNumberOfMessages', 'ApproximateNumberOfMessagesNotVisible', 'ApproximateNumberOfMessagesDelayed']
            )
            
            message_counts = {
                'visible': int(response['Attributes'].get('ApproximateNumberOfMessages', 0)),
                'invisible': int(response['Attributes'].get('ApproximateNumberOfMessagesNotVisible', 0)),
                'delayed': int(response['Attributes'].get('ApproximateNumberOfMessagesDelayed', 0)),
                'total': int(response['Attributes'].get('ApproximateNumberOfMessages', 0)) + 
                        int(response['Attributes'].get('ApproximateNumberOfMessagesNotVisible', 0)) + 
                        int(response['Attributes'].get('ApproximateNumberOfMessagesDelayed', 0))
            }
            
            print(f"Contadores da fila '{queue_name}': {message_counts}")
            return message_counts
            
        except Exception as e:
            print(f"Erro ao obter contadores da fila '{queue_name}': {str(e)}")
            raise

    def peek_messages(self, queue_name: str, max_messages: int = 10) -> List[Dict]:
        """
        Visualiza mensagens de uma fila SEM deletá-las (apenas peek)
        
        Args:
            queue_name: Nome da fila
            max_messages: Número máximo de mensagens a visualizar (máx: 10)
            
        Returns:
            Lista de mensagens com detalhes
        """
        try:
            queue_url = self.sqs_client.get_queue_url(QueueName=queue_name)['QueueUrl']
            
            response = self.sqs_client.receive_message(
                QueueUrl=queue_url,
                MaxNumberOfMessages=min(max_messages, 10),
                WaitTimeSeconds=0,  # Não aguardar
                AttributeNames=['All'],
                MessageAttributeNames=['All'],
                VisibilityTimeout=0  # Tornar mensagens visíveis imediatamente
            )
            
            messages = []
            if 'Messages' in response:
                for msg in response['Messages']:
                    message_info = {
                        'MessageId': msg.get('MessageId'),
                        'ReceiptHandle': msg.get('ReceiptHandle'),
                        'Body': msg.get('Body'),
                        'Attributes': msg.get('Attributes', {}),
                        'MessageAttributes': msg.get('MessageAttributes', {})
                    }
                    messages.append(message_info)
            
            print(f"Visualizadas {len(messages)} mensagens da fila '{queue_name}' (sem deletar)")
            return messages
            
        except Exception as e:
            print(f"Erro ao visualizar mensagens da fila '{queue_name}': {str(e)}")
            raise

    def receive_messages(self, queue_name: str, max_messages: int = 10) -> List[Dict]:
        """
        Recebe mensagens de uma fila (sem deletá-las)
        
        Args:
            queue_name: Nome da fila
            max_messages: Número máximo de mensagens a receber (máx: 10)
            
        Returns:
            Lista de mensagens com detalhes
        """
        try:
            queue_url = self.sqs_client.get_queue_url(QueueName=queue_name)['QueueUrl']
            
            response = self.sqs_client.receive_message(
                QueueUrl=queue_url,
                MaxNumberOfMessages=min(max_messages, 10),
                WaitTimeSeconds=1,  # Short polling
                AttributeNames=['All'],
                MessageAttributeNames=['All']
            )
            
            messages = []
            if 'Messages' in response:
                for msg in response['Messages']:
                    message_info = {
                        'MessageId': msg.get('MessageId'),
                        'ReceiptHandle': msg.get('ReceiptHandle'),
                        'Body': msg.get('Body'),
                        'Attributes': msg.get('Attributes', {}),
                        'MessageAttributes': msg.get('MessageAttributes', {})
                    }
                    messages.append(message_info)
            
            print(f"Recebidas {len(messages)} mensagens da fila '{queue_name}'")
            return messages
            
        except Exception as e:
            print(f"Erro ao receber mensagens da fila '{queue_name}': {str(e)}")
            raise

    def send_test_message(self, queue_name: str, message_body: str = "Mensagem de teste") -> str:
        """
        Envia uma mensagem de teste para uma fila
        
        Args:
            queue_name: Nome da fila
            message_body: Corpo da mensagem
            
        Returns:
            ID da mensagem enviada
        """
        try:
            queue_url = self.sqs_client.get_queue_url(QueueName=queue_name)['QueueUrl']
            
            response = self.sqs_client.send_message(
                QueueUrl=queue_url,
                MessageBody=message_body,
                MessageAttributes={
                    'TestMessage': {
                        'StringValue': 'true',
                        'DataType': 'String'
                    }
                }
            )
            
            message_id = response['MessageId']
            print(f"✅ Mensagem de teste enviada para '{queue_name}': {message_id}")
            return message_id
            
        except Exception as e:
            print(f"Erro ao enviar mensagem de teste para '{queue_name}': {str(e)}")
            raise
