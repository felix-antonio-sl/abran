#!/bin/bash
# Script de deployment para Ubuntu Server

echo "🚀 Iniciando deployment de GORE Ñuble - Sistema de Gestión de Crisis"

# Colores
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Variables
APP_DIR="/home/gore/app"
APP_USER="gore"
SERVICE_NAME="gore-crisis"

echo -e "${YELLOW}📋 Pre-requisitos:${NC}"
echo "  - PostgreSQL instalado y configurado"
echo "  - Base de datos 'gore_crisis' creada"
echo "  - Usuario del sistema 'gore' creado"
echo ""

# Verificar si estamos en el servidor
if [ ! -d "$APP_DIR" ]; then
    echo -e "${RED}❌ Error: Directorio $APP_DIR no existe${NC}"
    echo "Ejecuta: sudo mkdir -p $APP_DIR && sudo chown gore:gore $APP_DIR"
    exit 1
fi

# Crear estructura de directorios
echo -e "${GREEN}📁 Creando estructura de directorios...${NC}"
mkdir -p $APP_DIR/uploads/actas
mkdir -p $APP_DIR/uploads/temas
mkdir -p $APP_DIR/logs
mkdir -p $APP_DIR/instance

# Verificar .env
if [ ! -f "$APP_DIR/.env" ]; then
    echo -e "${YELLOW}⚠️  Archivo .env no encontrado${NC}"
    if [ -f "$APP_DIR/.env.example" ]; then
        cp $APP_DIR/.env.example $APP_DIR/.env
        echo -e "${YELLOW}📝 Creado .env desde .env.example${NC}"
        echo -e "${RED}⚠️  EDITA $APP_DIR/.env con tus credenciales antes de continuar!${NC}"
        exit 1
    fi
fi

# Activar entorno virtual e instalar dependencias
echo -e "${GREEN}📦 Instalando dependencias...${NC}"
cd $APP_DIR
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Inicializar base de datos
echo -e "${GREEN}🗄️  Inicializando base de datos...${NC}"
python init_db.py

# Crear servicio systemd
echo -e "${GREEN}⚙️  Configurando servicio systemd...${NC}"
sudo tee /etc/systemd/system/$SERVICE_NAME.service > /dev/null <<EOF
[Unit]
Description=GORE Ñuble - Sistema de Gestión de Crisis
After=network.target

[Service]
User=$APP_USER
Group=$APP_USER
WorkingDirectory=$APP_DIR
Environment="PATH=$APP_DIR/venv/bin"
ExecStart=$APP_DIR/venv/bin/gunicorn --workers 3 --bind 127.0.0.1:8000 --access-logfile $APP_DIR/logs/access.log --error-logfile $APP_DIR/logs/error.log wsgi:app

[Install]
WantedBy=multi-user.target
EOF

# Iniciar servicio
echo -e "${GREEN}🔄 Iniciando servicio...${NC}"
sudo systemctl daemon-reload
sudo systemctl enable $SERVICE_NAME
sudo systemctl restart $SERVICE_NAME

# Verificar estado
if sudo systemctl is-active --quiet $SERVICE_NAME; then
    echo -e "${GREEN}✅ Servicio $SERVICE_NAME está activo${NC}"
else
    echo -e "${RED}❌ Error: Servicio no se inició correctamente${NC}"
    sudo systemctl status $SERVICE_NAME
    exit 1
fi

echo ""
echo -e "${GREEN}✅ Deployment completado!${NC}"
echo ""
echo -e "${YELLOW}📋 Próximos pasos:${NC}"
echo "  1. Configurar Nginx como reverse proxy"
echo "  2. Configurar SSL con certbot (recomendado)"
echo "  3. Cambiar contraseñas de usuarios de prueba"
echo ""
echo -e "${GREEN}🔍 Comandos útiles:${NC}"
echo "  Ver logs: sudo journalctl -u $SERVICE_NAME -f"
echo "  Reiniciar: sudo systemctl restart $SERVICE_NAME"
echo "  Estado: sudo systemctl status $SERVICE_NAME"
echo ""
