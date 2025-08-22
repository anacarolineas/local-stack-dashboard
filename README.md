# SQS Manager para LocalStack

Um gerenciador de filas SQS simples para uso com LocalStack.

## Configuração

### 1. Instalar dependências

```bash
pip install -r requirements.txt
```

### 2. Configurar variáveis de ambiente

Copie o arquivo de exemplo e configure suas variáveis:

```bash
cp config.env.example config.env
```

Edite o arquivo `config.env` com suas configurações:

```env
# LocalStack Configuration
LOCALSTACK_ENDPOINT_URL=http://localhost:4566
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=test
AWS_SECRET_ACCESS_KEY=test
```

### 3. Iniciar LocalStack

Certifique-se de que o LocalStack está rodando:

```bash
docker-compose up -d
```

## Uso

```python
from sqs_manager import SQSManager

# Inicializar o gerenciador (usa variáveis de ambiente automaticamente)
sqs_manager = SQSManager()

# Criar uma fila
queue_url = sqs_manager.create_queue("minha-fila")

# Listar filas
queues = sqs_manager.list_queues()

# Obter informações de uma fila
info = sqs_manager.get_queue_info("minha-fila")

# Deletar uma fila
sqs_manager.delete_queue("minha-fila")
```

## Executar exemplo

```bash
python sqs-manager.py
```

## Testar configuração

Para verificar se as variáveis de ambiente estão funcionando:

```bash
python test_sqs.py
```

## Variáveis de Ambiente

- `LOCALSTACK_ENDPOINT_URL`: URL do LocalStack (padrão: http://localhost:4566)
- `AWS_REGION`: Região AWS (padrão: us-east-1)
- `AWS_ACCESS_KEY_ID`: Chave de acesso AWS (padrão: test)
- `AWS_SECRET_ACCESS_KEY`: Chave secreta AWS (padrão: test)
