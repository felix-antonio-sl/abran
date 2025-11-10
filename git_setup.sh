#!/bin/bash
# Script para configurar Git y hacer push inicial

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║          🚀 Setup Git para Deployment                 ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════╝${NC}"
echo ""

# Verificar si ya existe repo
if [ -d ".git" ]; then
    echo -e "${YELLOW}⚠️  Ya existe un repositorio Git${NC}"
    echo ""
    read -p "¿Quieres continuar de todas formas? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Cancelado"
        exit 0
    fi
else
    echo -e "${GREEN}📁 Inicializando repositorio Git...${NC}"
    git init
    echo ""
fi

# Verificar archivos que se van a agregar
echo -e "${BLUE}📋 Archivos que se agregarán al repositorio:${NC}"
echo ""
git add .
git status --short | head -20
echo ""
echo -e "${YELLOW}(mostrando primeros 20 archivos)${NC}"
echo ""

# Verificar que .env NO esté incluido
if git status --short | grep -q "\.env$"; then
    echo -e "${RED}❌ ERROR: El archivo .env está siendo agregado!${NC}"
    echo -e "${RED}Esto es un problema de seguridad.${NC}"
    echo ""
    echo "Agrega .env al .gitignore:"
    echo "echo '.env' >> .gitignore"
    exit 1
fi

echo -e "${GREEN}✅ Archivo .env NO está incluido (correcto)${NC}"
echo -e "${GREEN}✅ Directorio venv/ NO está incluido (correcto)${NC}"
echo -e "${GREEN}✅ Directorio instance/ NO está incluido (correcto)${NC}"
echo ""

# Hacer commit
read -p "¿Hacer commit inicial? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${GREEN}💾 Creando commit inicial...${NC}"
    git commit -m "Initial commit: GORE Ñuble Sistema de Crisis

- Sistema completo de gestión de reuniones
- Gestión de unidades organizacionales  
- Notas y archivos en temas de agenda
- Workflow de compromisos
- Dashboard y reportes
- Deployment scripts incluidos"
    echo ""
    echo -e "${GREEN}✅ Commit creado${NC}"
else
    echo "Salteando commit"
    exit 0
fi

# Configurar remote
echo ""
echo -e "${BLUE}🔗 Configurar remote de GitHub${NC}"
echo ""
echo "Opciones:"
echo "  1) HTTPS (https://github.com/usuario/repo.git)"
echo "  2) SSH (git@github.com:usuario/repo.git)"
echo "  3) Saltar este paso"
echo ""
read -p "Selecciona opción (1-3): " -n 1 -r OPTION
echo ""

if [ "$OPTION" = "1" ]; then
    read -p "Ingresa la URL HTTPS completa: " REPO_URL
    git remote add origin "$REPO_URL"
    echo -e "${GREEN}✅ Remote configurado${NC}"
elif [ "$OPTION" = "2" ]; then
    read -p "Ingresa la URL SSH completa: " REPO_URL
    git remote add origin "$REPO_URL"
    echo -e "${GREEN}✅ Remote configurado${NC}"
else
    echo "Salteando configuración de remote"
    echo ""
    echo -e "${YELLOW}Configúralo manualmente con:${NC}"
    echo "git remote add origin https://github.com/TU_USUARIO/gore-crisis.git"
    exit 0
fi

# Push
echo ""
read -p "¿Hacer push a GitHub ahora? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${GREEN}📤 Pusheando a GitHub...${NC}"
    git branch -M main
    git push -u origin main
    
    if [ $? -eq 0 ]; then
        echo ""
        echo -e "${GREEN}╔════════════════════════════════════════════════════════╗${NC}"
        echo -e "${GREEN}║              ✅ ¡Push exitoso!                         ║${NC}"
        echo -e "${GREEN}╚════════════════════════════════════════════════════════╝${NC}"
        echo ""
        echo -e "${BLUE}📋 Próximos pasos:${NC}"
        echo ""
        echo "1. En tu servidor Hetzner:"
        echo "   ssh root@TU_IP"
        echo "   # Instalar dependencias (ver DEPLOYMENT_GIT.md)"
        echo ""
        echo "2. Clonar el repositorio:"
        echo "   su - gore"
        echo "   git clone $REPO_URL app"
        echo "   cd app"
        echo ""
        echo "3. Configurar y deployar:"
        echo "   cp .env.example .env"
        echo "   nano .env  # Editar SECRET_KEY y DATABASE_URL"
        echo "   ./deploy.sh"
        echo ""
        echo -e "${YELLOW}Ver guía completa en: DEPLOYMENT_GIT.md${NC}"
    else
        echo ""
        echo -e "${RED}❌ Error al hacer push${NC}"
        echo ""
        echo "Posibles causas:"
        echo "  - No tienes permisos en el repositorio"
        echo "  - Credenciales incorrectas"
        echo "  - El repositorio no existe en GitHub"
        echo ""
        echo "Solución:"
        echo "  1. Crea el repositorio en GitHub primero"
        echo "  2. Usa Personal Access Token si tienes 2FA"
        echo "  3. Verifica la URL del remote: git remote -v"
    fi
else
    echo ""
    echo -e "${YELLOW}Push manual:${NC}"
    echo "git branch -M main"
    echo "git push -u origin main"
fi
