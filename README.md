# SQS Manager para LocalStack

Um gerenciador de filas SQS simples para uso com LocalStack.

## Configuração

### 1. Instalar dependências

```bash
pip install -r requirements.txt
```

### 2. Configurar variáveis de ambiente

Crie um arquivo `config.env` com suas configurações:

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


## Variáveis de Ambiente

- `LOCALSTACK_ENDPOINT_URL`: URL do LocalStack (padrão: http://localhost:4566)
- `AWS_REGION`: Região AWS
- `AWS_ACCESS_KEY_ID`: Chave de acesso AWS 
- `AWS_SECRET_ACCESS_KEY`: Chave secreta AWS 
