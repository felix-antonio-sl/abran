#!/bin/bash
# Comandos rápidos para deployment
# Este archivo es solo referencia, NO LO EJECUTES directamente

cat << 'EOF'

╔════════════════════════════════════════════════════════════════╗
║                  🚀 DEPLOYMENT RÁPIDO                          ║
║              GORE Ñuble - Sistema de Crisis                    ║
╚════════════════════════════════════════════════════════════════╝

┌────────────────────────────────────────────────────────────────┐
│ PASO 1: En tu servidor Hetzner (como root)                    │
└────────────────────────────────────────────────────────────────┘

ssh root@TU_IP_SERVIDOR

# Actualizar sistema
apt update && apt upgrade -y

# Instalar todo lo necesario
apt install -y python3-pip python3-venv nginx postgresql postgresql-contrib git

# Configurar PostgreSQL
sudo -u postgres psql -c "CREATE USER gore_user WITH PASSWORD 'CambiaEstePassword123!';"
sudo -u postgres psql -c "CREATE DATABASE gore_crisis OWNER gore_user;"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE gore_crisis TO gore_user;"

# Crear usuario del sistema
adduser gore
# (Te pedirá password, los demás datos son opcionales)

# Crear directorio
mkdir -p /home/gore/app
chown gore:gore /home/gore/app

# Listo! Presiona Ctrl+D o escribe: exit


┌────────────────────────────────────────────────────────────────┐
│ PASO 2: En tu Mac (subir código)                              │
└────────────────────────────────────────────────────────────────┘

cd /Users/felixsanhueza/fx_maquineando/abran

# Subir código
./upload_to_server.sh gore@TU_IP_SERVIDOR

# Si no funciona, da permisos primero:
chmod +x upload_to_server.sh
./upload_to_server.sh gore@TU_IP_SERVIDOR


┌────────────────────────────────────────────────────────────────┐
│ PASO 3: En el servidor (configurar y deployar)                │
└────────────────────────────────────────────────────────────────┘

ssh gore@TU_IP_SERVIDOR
cd /home/gore/app

# Configurar .env
cp .env.example .env
nano .env

# IMPORTANTE: Edita estas 2 líneas:
# SECRET_KEY=genera-una-clave-super-larga-y-aleatoria-aqui
# DATABASE_URL=postgresql://gore_user:CambiaEstePassword123!@localhost/gore_crisis

# Guardar: Ctrl+X, luego Y, luego Enter

# Ejecutar deployment
chmod +x deploy.sh
./deploy.sh

# Si todo salió bien, verás: ✅ Deployment completado!
# Presiona Ctrl+D o escribe: exit


┌────────────────────────────────────────────────────────────────┐
│ PASO 4: Configurar Nginx (como root o con sudo)               │
└────────────────────────────────────────────────────────────────┘

ssh root@TU_IP_SERVIDOR

# Crear configuración nginx
cat > /etc/nginx/sites-available/gore-crisis << 'NGINX_EOF'
server {
    listen 80;
    server_name _;
    client_max_body_size 16M;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 300;
        proxy_send_timeout 300;
        proxy_read_timeout 300;
    }
    
    access_log /var/log/nginx/gore-crisis-access.log;
    error_log /var/log/nginx/gore-crisis-error.log;
}
NGINX_EOF

# Activar sitio
ln -s /etc/nginx/sites-available/gore-crisis /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default

# Probar y reiniciar
nginx -t
systemctl restart nginx


┌────────────────────────────────────────────────────────────────┐
│ PASO 5: Verificar que todo funciona                           │
└────────────────────────────────────────────────────────────────┘

# Ver estado del servicio
systemctl status gore-crisis

# Ver logs en tiempo real
journalctl -u gore-crisis -f
# (Ctrl+C para salir)


┌────────────────────────────────────────────────────────────────┐
│ PASO 6: Abrir en navegador                                    │
└────────────────────────────────────────────────────────────────┘

Abrir: http://TU_IP_SERVIDOR

Login de prueba:
  Email: admin@gore.cl
  Password: admin123

⚠️  IMPORTANTE: Cambia esta contraseña inmediatamente!


┌────────────────────────────────────────────────────────────────┐
│ [OPCIONAL] SSL con Let's Encrypt                              │
└────────────────────────────────────────────────────────────────┘

# Solo si tienes un dominio (ej: gore.tudominio.com)

apt install certbot python3-certbot-nginx -y

# Editar nginx para usar tu dominio
nano /etc/nginx/sites-available/gore-crisis
# Cambiar: server_name _; 
# Por: server_name gore.tudominio.com;

# Reiniciar nginx
systemctl restart nginx

# Obtener certificado SSL
certbot --nginx -d gore.tudominio.com

# Ahora puedes acceder vía: https://gore.tudominio.com


╔════════════════════════════════════════════════════════════════╗
║                    📋 COMANDOS ÚTILES                          ║
╚════════════════════════════════════════════════════════════════╝

# Ver logs
sudo journalctl -u gore-crisis -f
sudo tail -f /var/log/nginx/gore-crisis-error.log
tail -f /home/gore/app/logs/error.log

# Reiniciar servicios
sudo systemctl restart gore-crisis
sudo systemctl restart nginx

# Ver estado
sudo systemctl status gore-crisis
sudo systemctl status nginx
sudo systemctl status postgresql

# Actualizar la app
ssh gore@TU_IP_SERVIDOR
cd /home/gore/app
git pull  # o sube archivos nuevos con rsync
sudo systemctl restart gore-crisis

# Backup de base de datos
sudo -u postgres pg_dump gore_crisis > backup_$(date +%Y%m%d).sql

# Crear nuevo usuario desde terminal
cd /home/gore/app
source venv/bin/activate
python crear_usuario.py


╔════════════════════════════════════════════════════════════════╗
║                  🐛 TROUBLESHOOTING                            ║
╚════════════════════════════════════════════════════════════════╝

# Si ves "502 Bad Gateway":
sudo systemctl status gore-crisis
sudo journalctl -u gore-crisis -n 50

# Si no puede conectar a PostgreSQL:
sudo systemctl status postgresql
psql -U gore_user -d gore_crisis -h localhost

# Si los permisos fallan:
sudo chown -R gore:gore /home/gore/app/uploads
sudo chmod -R 755 /home/gore/app/uploads
sudo systemctl restart gore-crisis

# Ver todo lo que está pasando:
sudo journalctl -u gore-crisis -f


╔════════════════════════════════════════════════════════════════╗
║              ✅ ¡TODO LISTO PARA PRODUCCIÓN!                   ║
╚════════════════════════════════════════════════════════════════╝

Documentación completa en:
  - DEPLOYMENT_GUIDE.md (guía paso a paso detallada)
  - DEPLOYMENT_CHECKLIST.md (checklist verificable)

Scripts disponibles:
  - upload_to_server.sh (subir código)
  - deploy.sh (deployment automático en servidor)

EOF
