# 🚀 Guía de Deployment a Ubuntu Server (Hetzner)

## 📋 Pre-requisitos

- Servidor Ubuntu 20.04/22.04 en Hetzner
- Acceso SSH al servidor
- Dominio apuntando al servidor (opcional pero recomendado)
- Usuario con permisos sudo

---

## 🔧 PASO 1: Preparar el Servidor

### 1.1 Conectarse al servidor

```bash
ssh root@TU_IP_SERVIDOR
```

### 1.2 Actualizar sistema

```bash
apt update && apt upgrade -y
```

### 1.3 Instalar dependencias del sistema

```bash
apt install -y python3-pip python3-venv nginx postgresql postgresql-contrib git
```

### 1.4 Configurar firewall (opcional pero recomendado)

```bash
ufw allow OpenSSH
ufw allow 'Nginx Full'
ufw enable
```

---

## 🗄️ PASO 2: Configurar PostgreSQL

### 2.1 Crear usuario de PostgreSQL

```bash
sudo -u postgres psql
```

Dentro de PostgreSQL, ejecutar:

```sql
CREATE USER gore_user WITH PASSWORD 'TU_PASSWORD_SEGURO_AQUI';
CREATE DATABASE gore_crisis OWNER gore_user;
GRANT ALL PRIVILEGES ON DATABASE gore_crisis TO gore_user;
\q
```

### 2.2 Verificar conexión

```bash
psql -U gore_user -d gore_crisis -h localhost
# Ingresa la contraseña cuando te la pida
# Si conecta, escribe: \q para salir
```

---

## 👤 PASO 3: Crear Usuario del Sistema

### 3.1 Crear usuario 'gore'

```bash
adduser gore
# Te pedirá contraseña y datos (puedes dejar todo en blanco excepto la contraseña)
```

### 3.2 Agregar a sudoers (opcional)

```bash
usermod -aG sudo gore
```

### 3.3 Crear directorio de la aplicación

```bash
mkdir -p /home/gore/app
chown gore:gore /home/gore/app
```

---

## 📦 PASO 4: Subir el Código al Servidor

Tienes 3 opciones:

### Opción A: Git (Recomendado)

**En tu servidor:**

```bash
su - gore
cd /home/gore/app
git init
```

**En tu Mac (desde la carpeta del proyecto):**

```bash
cd /Users/felixsanhueza/fx_maquineando/abran

# Si ya tienes repo en GitHub:
git add .
git commit -m "Deploy con unidades y notas en temas"
git push

# Luego en el servidor:
git clone https://github.com/TU_USUARIO/TU_REPO.git /home/gore/app
```

### Opción B: SCP (Transferencia directa)

**En tu Mac:**

```bash
cd /Users/felixsanhueza/fx_maquineando/abran

# Comprimir proyecto (excluir venv e instance)
tar --exclude='venv' --exclude='instance' --exclude='__pycache__' --exclude='*.pyc' \
    -czf gore-app.tar.gz .

# Subir al servidor
scp gore-app.tar.gz gore@TU_IP_SERVIDOR:/home/gore/app/

# Conectar al servidor y descomprimir
ssh gore@TU_IP_SERVIDOR
cd /home/gore/app
tar -xzf gore-app.tar.gz
rm gore-app.tar.gz
```

### Opción C: rsync (Sincronización)

**En tu Mac:**

```bash
cd /Users/felixsanhueza/fx_maquineando/abran

rsync -avz --exclude 'venv' --exclude 'instance' --exclude '__pycache__' \
      --exclude '*.pyc' --exclude '.git' \
      ./ gore@TU_IP_SERVIDOR:/home/gore/app/
```

---

## ⚙️ PASO 5: Configurar Variables de Entorno

**En el servidor (como usuario gore):**

```bash
cd /home/gore/app

# Copiar ejemplo
cp .env.example .env

# Editar con nano o vim
nano .env
```

**Configurar estas variables:**

```bash
SECRET_KEY=tu-clave-secreta-muy-larga-y-aleatoria-aqui
DATABASE_URL=postgresql://gore_user:TU_PASSWORD_AQUI@localhost/gore_crisis
UPLOAD_FOLDER=/home/gore/app/uploads/actas
MAX_CONTENT_LENGTH=16777216
```

**Guardar:** `Ctrl+X`, luego `Y`, luego `Enter`

---

## 🚀 PASO 6: Ejecutar Script de Deployment

**En el servidor (como usuario gore):**

```bash
cd /home/gore/app

# Dar permisos de ejecución al script
chmod +x deploy.sh

# Ejecutar
./deploy.sh
```

El script hará:
- ✅ Crear entorno virtual
- ✅ Instalar dependencias
- ✅ Crear estructura de directorios (uploads/actas, uploads/temas, logs)
- ✅ Inicializar base de datos con usuarios de prueba
- ✅ Configurar servicio systemd
- ✅ Iniciar la aplicación

---

## 🌐 PASO 7: Configurar Nginx

### 7.1 Crear configuración

```bash
sudo nano /etc/nginx/sites-available/gore-crisis
```

**Pegar esta configuración:**

```nginx
server {
    listen 80;
    server_name TU_DOMINIO.COM;  # O tu IP si no tienes dominio
    
    client_max_body_size 16M;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts para uploads grandes
        proxy_connect_timeout 300;
        proxy_send_timeout 300;
        proxy_read_timeout 300;
    }
    
    location /static {
        alias /home/gore/app/static;
        expires 30d;
    }
    
    # Logs
    access_log /var/log/nginx/gore-crisis-access.log;
    error_log /var/log/nginx/gore-crisis-error.log;
}
```

### 7.2 Activar sitio

```bash
# Crear enlace simbólico
sudo ln -s /etc/nginx/sites-available/gore-crisis /etc/nginx/sites-enabled/

# Eliminar sitio default
sudo rm /etc/nginx/sites-enabled/default

# Verificar configuración
sudo nginx -t

# Reiniciar nginx
sudo systemctl restart nginx
```

---

## 🔒 PASO 8: Configurar SSL (Opcional pero RECOMENDADO)

**Solo si tienes un dominio:**

### 8.1 Instalar Certbot

```bash
sudo apt install certbot python3-certbot-nginx -y
```

### 8.2 Obtener certificado SSL

```bash
sudo certbot --nginx -d TU_DOMINIO.COM
```

Certbot te hará preguntas:
- Email: tu email
- Términos: Acepta (A)
- Redirect HTTP a HTTPS: Sí (2)

### 8.3 Renovación automática

```bash
# Certbot configura renovación automática, pero puedes probar:
sudo certbot renew --dry-run
```

---

## ✅ PASO 9: Verificar Deployment

### 9.1 Verificar servicio

```bash
sudo systemctl status gore-crisis
```

Debería decir: `Active: active (running)`

### 9.2 Ver logs en tiempo real

```bash
sudo journalctl -u gore-crisis -f
```

### 9.3 Probar en navegador

```
http://TU_IP_O_DOMINIO
```

Deberías ver la página de login.

### 9.4 Login de prueba

```
Email: admin@gore.cl
Contraseña: admin123
```

**⚠️ IMPORTANTE: Cambia esta contraseña inmediatamente en producción!**

---

## 🔧 Comandos Útiles

### Ver logs de la aplicación

```bash
# Logs del servicio
sudo journalctl -u gore-crisis -f

# Logs de Nginx
sudo tail -f /var/log/nginx/gore-crisis-error.log
sudo tail -f /var/log/nginx/gore-crisis-access.log

# Logs de la app
tail -f /home/gore/app/logs/error.log
tail -f /home/gore/app/logs/access.log
```

### Gestionar el servicio

```bash
# Reiniciar aplicación
sudo systemctl restart gore-crisis

# Detener
sudo systemctl stop gore-crisis

# Iniciar
sudo systemctl start gore-crisis

# Ver estado
sudo systemctl status gore-crisis

# Ver configuración
sudo systemctl cat gore-crisis
```

### Actualizar la aplicación

```bash
# Conectar al servidor
ssh gore@TU_IP_SERVIDOR

# Ir a la carpeta
cd /home/gore/app

# Si usas Git:
git pull

# Si usas rsync/scp, sube los archivos nuevos desde tu Mac

# Reiniciar servicio
sudo systemctl restart gore-crisis
```

### Ejecutar migraciones de base de datos

```bash
cd /home/gore/app
source venv/bin/activate
python migrate_unidades_y_mas.py  # Si no lo ejecutaste antes
```

### Crear usuario desde terminal

```bash
cd /home/gore/app
source venv/bin/activate
python crear_usuario.py
```

---

## 🔒 Seguridad Post-Deployment

### 1. Cambiar contraseñas de prueba

Login como admin y ve a:
```
Administración → Usuarios → Editar → Cambiar contraseña
```

### 2. Deshabilitar usuarios de prueba

Si no los necesitas, desactívalos desde la interfaz.

### 3. Backup de base de datos

```bash
# Crear backup
sudo -u postgres pg_dump gore_crisis > backup_$(date +%Y%m%d).sql

# Configurar backup automático (cron)
sudo crontab -e

# Agregar esta línea (backup diario a las 2 AM)
0 2 * * * sudo -u postgres pg_dump gore_crisis > /backups/gore_crisis_$(date +\%Y\%m\%d).sql
```

### 4. Actualizar sistema regularmente

```bash
apt update && apt upgrade -y
sudo systemctl restart gore-crisis
```

---

## 🐛 Troubleshooting

### Error: "Bad Gateway" o 502

```bash
# Verificar que el servicio esté corriendo
sudo systemctl status gore-crisis

# Si no está activo, ver logs
sudo journalctl -u gore-crisis -n 50

# Reiniciar
sudo systemctl restart gore-crisis
```

### Error: No puede conectar a PostgreSQL

```bash
# Verificar que PostgreSQL esté corriendo
sudo systemctl status postgresql

# Verificar credenciales en .env
cat /home/gore/app/.env | grep DATABASE_URL

# Probar conexión manual
psql -U gore_user -d gore_crisis -h localhost
```

### Error: Permisos en archivos

```bash
# Arreglar permisos de uploads
sudo chown -R gore:gore /home/gore/app/uploads
sudo chmod -R 755 /home/gore/app/uploads

# Reiniciar servicio
sudo systemctl restart gore-crisis
```

### Ver errores en tiempo real

```bash
# Terminal 1: Logs del servicio
sudo journalctl -u gore-crisis -f

# Terminal 2: Logs de nginx
sudo tail -f /var/log/nginx/gore-crisis-error.log

# Terminal 3: Logs de la app
tail -f /home/gore/app/logs/error.log
```

---

## 📊 Monitoreo

### Verificar uso de recursos

```bash
# CPU y memoria
htop

# Espacio en disco
df -h

# Procesos de la app
ps aux | grep gunicorn
```

### Logs de acceso

```bash
# Últimas visitas
sudo tail -n 50 /var/log/nginx/gore-crisis-access.log

# Errores recientes
sudo tail -n 50 /var/log/nginx/gore-crisis-error.log
```

---

## 🎉 ¡Listo!

Tu aplicación debería estar funcionando en:

- **Sin SSL:** `http://TU_IP_O_DOMINIO`
- **Con SSL:** `https://TU_DOMINIO.COM`

**Usuarios de prueba:**
- Admin: admin@gore.cl / admin123
- Jefe: jefe@gore.cl / jefe123
- Encargado: encargado@gore.cl / encargado123

**⚠️ Cambia estas contraseñas inmediatamente en producción!**

---

## 📞 Soporte

Si tienes problemas:

1. Revisa los logs: `sudo journalctl -u gore-crisis -f`
2. Verifica el estado: `sudo systemctl status gore-crisis`
3. Revisa Nginx: `sudo nginx -t`
4. Verifica PostgreSQL: `sudo systemctl status postgresql`

**Archivos importantes:**
- Aplicación: `/home/gore/app/`
- Configuración: `/home/gore/app/.env`
- Servicio: `/etc/systemd/system/gore-crisis.service`
- Nginx: `/etc/nginx/sites-available/gore-crisis`
- Logs: `/home/gore/app/logs/`
