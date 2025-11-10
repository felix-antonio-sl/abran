#!/bin/bash
# Script para subir código al servidor usando rsync

# Colores
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${YELLOW}📦 Upload a Servidor Hetzner${NC}"
echo ""

# Verificar argumentos
if [ -z "$1" ]; then
    echo -e "${RED}❌ Error: Debes especificar el servidor${NC}"
    echo ""
    echo "Uso: ./upload_to_server.sh usuario@IP_SERVIDOR"
    echo "Ejemplo: ./upload_to_server.sh gore@123.45.67.89"
    echo ""
    exit 1
fi

SERVER=$1
REMOTE_PATH="/home/gore/app"

echo -e "${GREEN}🎯 Servidor destino: $SERVER${NC}"
echo -e "${GREEN}📁 Ruta remota: $REMOTE_PATH${NC}"
echo ""

# Confirmación
read -p "¿Continuar con el upload? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Cancelado"
    exit 0
fi

echo ""
echo -e "${GREEN}📤 Sincronizando archivos...${NC}"

# Usar rsync para subir archivos
rsync -avz --progress \
    --exclude 'venv/' \
    --exclude 'instance/' \
    --exclude '__pycache__/' \
    --exclude '*.pyc' \
    --exclude '*.pyo' \
    --exclude '.git/' \
    --exclude '.DS_Store' \
    --exclude '*.log' \
    --exclude 'uploads/' \
    ./ $SERVER:$REMOTE_PATH/

if [ $? -eq 0 ]; then
    echo ""
    echo -e "${GREEN}✅ Archivos subidos exitosamente!${NC}"
    echo ""
    echo -e "${YELLOW}📋 Próximos pasos en el servidor:${NC}"
    echo "  1. ssh $SERVER"
    echo "  2. cd $REMOTE_PATH"
    echo "  3. ./deploy.sh"
    echo ""
    
    # Preguntar si quiere conectarse automáticamente
    read -p "¿Conectar al servidor ahora? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        ssh -t $SERVER "cd $REMOTE_PATH && bash"
    fi
else
    echo ""
    echo -e "${RED}❌ Error al subir archivos${NC}"
    exit 1
fi
