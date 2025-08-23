# AWS SQS Local com LocalStack

Um gerenciador de filas SQS com interface web Streamlit para uso com LocalStack.

## 🚀 Pré-requisitos

- [Docker](https://docs.docker.com/get-docker/)
- [Docker Compose](https://docs.docker.com/compose/install/)

## ⚡ Início Rápido

### 1. Clone o repositório
```bash
git clone https://github.com/anacarolineas/local-stack-dashboard
cd local-stack
```

### 2. Execute o projeto
```bash
docker compose up --build
```

### 3. Acesse o dashboard
- **Streamlit Dashboard**: http://localhost:8501
- **LocalStack**: http://localhost:4566

## 🎯 Funcionalidades

- ✅ **Dashboard interativo** para gerenciar filas SQS
- ✅ **Criar filas** com atributos personalizados
- ✅ **Listar filas** existentes
- ✅ **Deletar filas** com confirmação
- ✅ **Informações detalhadas** de cada fila

## 🛠️ Comandos Úteis

### Iniciar serviços
```bash
docker compose up --build
```

### Ver logs
```bash
docker compose logs -f
```

### Parar serviços
```bash
docker compose down
```

### Reiniciar apenas o dashboard
```bash
docker compose restart streamlit-dashboard
```

## 📁 Estrutura do Projeto

```
local-stack/
├── docker-compose.yml      # Orquestração dos containers
├── Dockerfile             # Imagem do Streamlit
├── config.env             # Variáveis de ambiente
├── requirements.txt       # Dependências Python
├── streamlit_dashboard.py # Dashboard principal
└── sqs_manager.py         # Gerenciador SQS
```

## 🐛 Troubleshooting

### Container não inicia
```bash
# Ver logs detalhados
docker-compose logs streamlit-dashboard
```

### Porta já em uso
```bash
# Parar containers existentes
docker-compose down
# Verificar portas em uso
netstat -tulpn | grep :8501
```

### Reconstruir do zero
```bash
docker-compose down -v
docker-compose up --build -d
```
