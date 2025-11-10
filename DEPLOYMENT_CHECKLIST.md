# ✅ Checklist de Deployment

## 🚀 Versión Rápida (15 minutos)

### En tu servidor Hetzner (via SSH):

```bash
# 1. Actualizar sistema
apt update && apt upgrade -y

# 2. Instalar dependencias
apt install -y python3-pip python3-venv nginx postgresql postgresql-contrib

# 3. Configurar PostgreSQL
sudo -u postgres psql << EOF
CREATE USER gore_user WITH PASSWORD 'TuPasswordSeguro123!';
CREATE DATABASE gore_crisis OWNER gore_user;
GRANT ALL PRIVILEGES ON DATABASE gore_crisis TO gore_user;
\q
EOF

# 4. Crear usuario del sistema
adduser gore
mkdir -p /home/gore/app
chown gore:gore /home/gore/app
```

### En tu Mac:

```bash
# 5. Subir código al servidor
cd /Users/felixsanhueza/fx_maquineando/abran
./upload_to_server.sh gore@TU_IP_SERVIDOR
```

### De vuelta en el servidor (como usuario gore):

```bash
# 6. Conectar como usuario gore
su - gore
cd /home/gore/app

# 7. Configurar .env
cp .env.example .env
nano .env
# Editar: SECRET_KEY y DATABASE_URL
# DATABASE_URL=postgresql://gore_user:TuPasswordSeguro123!@localhost/gore_crisis

# 8. Ejecutar deployment
./deploy.sh

# 9. Configurar Nginx
exit  # Volver a root o usuario con sudo
```

```bash
# Crear configuración nginx
sudo tee /etc/nginx/sites-available/gore-crisis > /dev/null << 'EOF'
server {
    listen 80;
    server_name _;
    client_max_body_size 16M;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
EOF

# Activar sitio
sudo ln -s /etc/nginx/sites-available/gore-crisis /etc/nginx/sites-enabled/
sudo rm /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl restart nginx

# 10. Verificar
sudo systemctl status gore-crisis
```

### Abrir en navegador:

```
http://TU_IP_SERVIDOR
Login: admin@gore.cl / admin123
```

---

## 📋 Checklist Detallado

### Pre-deployment
- [ ] Servidor Ubuntu corriendo
- [ ] Acceso SSH funcionando
- [ ] Dominio apuntando al servidor (opcional)

### Configuración Servidor
- [ ] Sistema actualizado (`apt update && upgrade`)
- [ ] Python 3 instalado
- [ ] Nginx instalado
- [ ] PostgreSQL instalado
- [ ] Firewall configurado (opcional)

### Base de Datos
- [ ] Usuario PostgreSQL creado (`gore_user`)
- [ ] Base de datos creada (`gore_crisis`)
- [ ] Permisos asignados
- [ ] Conexión probada

### Usuario Sistema
- [ ] Usuario `gore` creado
- [ ] Directorio `/home/gore/app` creado
- [ ] Permisos asignados

### Código
- [ ] Archivos subidos al servidor
- [ ] Archivo `.env` configurado
- [ ] SECRET_KEY generado
- [ ] DATABASE_URL configurado

### Deployment
- [ ] Script `deploy.sh` ejecutado
- [ ] Entorno virtual creado
- [ ] Dependencias instaladas
- [ ] Directorios creados (uploads/actas, uploads/temas, logs)
- [ ] Base de datos inicializada
- [ ] Servicio systemd configurado
- [ ] Servicio iniciado y activo

### Nginx
- [ ] Configuración creada
- [ ] Sitio activado
- [ ] Default desactivado
- [ ] Configuración válida (`nginx -t`)
- [ ] Nginx reiniciado

### SSL (Opcional)
- [ ] Certbot instalado
- [ ] Certificado obtenido
- [ ] HTTPS funcionando
- [ ] Renovación automática configurada

### Verificación
- [ ] Servicio activo (`systemctl status gore-crisis`)
- [ ] Sin errores en logs (`journalctl -u gore-crisis`)
- [ ] Página de login visible en navegador
- [ ] Login funciona con credenciales de prueba
- [ ] Dashboard se carga correctamente

### Seguridad Post-Deployment
- [ ] Contraseñas de prueba cambiadas
- [ ] Usuarios de prueba desactivados (si no se usan)
- [ ] Backup de base de datos configurado
- [ ] Firewall activado (si corresponde)

### Funcionalidades
- [ ] Crear reunión funciona
- [ ] Agregar temas funciona
- [ ] Agregar notas a temas funciona
- [ ] Subir archivos a temas funciona
- [ ] Crear compromisos funciona
- [ ] Gestión de usuarios funciona
- [ ] Gestión de unidades funciona
- [ ] Subir acta funciona

---

## 🔧 Si algo falla

### La aplicación no inicia

```bash
# Ver logs
sudo journalctl -u gore-crisis -n 50 --no-pager

# Verificar .env
cat /home/gore/app/.env

# Probar manualmente
su - gore
cd /home/gore/app
source venv/bin/activate
python run.py
# Ctrl+C para detener
```

### Error 502 Bad Gateway

```bash
# Verificar que el servicio esté corriendo
sudo systemctl status gore-crisis

# Ver logs
sudo journalctl -u gore-crisis -f

# Reiniciar
sudo systemctl restart gore-crisis
```

### No puede conectar a PostgreSQL

```bash
# Verificar PostgreSQL
sudo systemctl status postgresql

# Probar conexión
psql -U gore_user -d gore_crisis -h localhost

# Si falla, verificar password en .env
cat /home/gore/app/.env | grep DATABASE_URL
```

---

## 📞 Comandos de Emergencia

```bash
# Ver TODO lo que está pasando
sudo journalctl -u gore-crisis -f

# Reiniciar TODO
sudo systemctl restart gore-crisis
sudo systemctl restart nginx
sudo systemctl restart postgresql

# Ver estado de TODO
sudo systemctl status gore-crisis nginx postgresql

# Ver uso de recursos
htop
df -h
```

---

## 🎯 Tiempos Estimados

- **Setup inicial del servidor**: 10-15 min
- **Upload del código**: 1-2 min
- **Deployment (script)**: 2-3 min
- **Configurar Nginx**: 2-3 min
- **SSL (opcional)**: 5 min
- **Verificación**: 2-3 min

**Total: ~20-30 minutos**

---

## 🔗 Enlaces Útiles

- Guía completa: `DEPLOYMENT_GUIDE.md`
- Script de upload: `./upload_to_server.sh`
- Script de deployment: `./deploy.sh`
