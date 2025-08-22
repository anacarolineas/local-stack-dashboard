#!/bin/bash

echo "🧹 Limpando e reiniciando LocalStack..."

# Parar containers
echo "⏹️ Parando containers..."
sudo docker-compose down -v

# Limpar containers parados
echo "🗑️ Limpando containers parados..."
sudo docker container prune -f

# Limpar volumes
echo "🗑️ Limpando volumes..."
sudo docker volume prune -f

# Limpar redes
echo "🗑️ Limpando redes..."
sudo docker network prune -f

# Remover volume específico se existir
echo "🗑️ Removendo volume localstack_data..."
sudo docker volume rm local-stack_localstack_data 2>/dev/null || true

# Reiniciar Docker
echo "🔄 Reiniciando Docker..."
sudo service docker restart

# Aguardar Docker inicializar
echo "⏳ Aguardando Docker inicializar..."
sleep 10

# Iniciar LocalStack novamente
echo "🚀 Iniciando LocalStack..."
sudo docker-compose up -d

# Aguardar inicialização
echo "⏳ Aguardando LocalStack inicializar..."
sleep 15

# Ver logs
echo "📋 Verificando logs..."
sudo docker-compose logs --tail=20 localstack

echo "✅ LocalStack reiniciado com sucesso!"
echo "🔍 Para ver logs em tempo real: docker-compose logs -f localstack"
