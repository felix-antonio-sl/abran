# 🚀 Deployment con Git/GitHub

## ✅ Ventajas de este método

- ✅ Control de versiones completo
- ✅ Fácil actualización (solo `git pull`)
- ✅ Historial de cambios
- ✅ Rollback rápido si algo falla
- ✅ Colaboración en equipo

---

## 📋 PASO A PASO COMPLETO

### 🔧 PARTE 1: En tu Mac (Preparar y Pushear)

#### 1.1 Verificar que no estás en un repo git

```bash
cd /Users/felixsanhueza/fx_maquineando/abran

# Si ya existe .git, puedes saltarte el git init
ls -la | grep .git
```

#### 1.2 Inicializar repositorio (si no existe)

```bash
git init
```

#### 1.3 Agregar todos los archivos

```bash
# Ver qué se va a agregar
git status

# Agregar todo (el .gitignore ya excluye lo que no queremos)
git add .

# Verificar que no se incluyan archivos sensibles
git status
# NO deberías ver: .env, venv/, instance/, uploads/, *.db
```

#### 1.4 Hacer commit inicial

```bash
git commit -m "Initial commit: GORE Ñuble Sistema de Crisis

- Sistema completo de gestión de reuniones
- Gestión de unidades organizacionales
- Notas y archivos en temas de agenda
- Workflow de compromisos
- Dashboard y reportes"
```

#### 1.5 Crear repositorio en GitHub

**Opción A: Por línea de comandos (si tienes GitHub CLI)**

```bash
# Instalar gh si no lo tienes: brew install gh
gh auth login
gh repo create gore-crisis --private --source=. --remote=origin --push
```

**Opción B: Manual (más común)**

1. Ve a https://github.com
2. Login con tu cuenta
3. Click en el botón **+** (arriba derecha) → **New repository**
4. Configuración:
   - **Repository name:** `gore-crisis` (o el nombre que prefieras)
   - **Description:** "Sistema de gestión de crisis GORE Ñuble"
   - **Visibility:** 
     - ✅ **Private** (recomendado para producción)
     - o Public si es proyecto de código abierto
   - **NO marques:** Initialize with README, .gitignore, license
5. Click **Create repository**

#### 1.6 Conectar tu repo local con GitHub

GitHub te mostrará comandos. Usa estos (reemplaza con TU usuario):

```bash
# Agregar remote
git remote add origin https://github.com/TU_USUARIO/gore-crisis.git

# o si usas SSH:
git remote add origin git@github.com:TU_USUARIO/gore-crisis.git

# Verificar
git remote -v
```

#### 1.7 Push a GitHub

```bash
# Primera vez (setear rama principal)
git branch -M main
git push -u origin main

# Te pedirá credenciales de GitHub
# Si usas 2FA, necesitarás un Personal Access Token en lugar de password
```

**Si te pide password y tienes 2FA:**

1. Ve a GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Generate new token (classic)
3. Nombre: "GORE Crisis Deployment"
4. Scopes: marca `repo` (todos los subrepos)
5. Generate token
6. **COPIA EL TOKEN** (no lo verás de nuevo)
7. Usa el token como password cuando Git te lo pida

---

### 🖥️ PARTE 2: En tu servidor Hetzner (Preparar)

#### 2.1 Conectar al servidor

```bash
ssh root@TU_IP_SERVIDOR
```

#### 2.2 Instalar dependencias del sistema

```bash
# Actualizar sistema
apt update && apt upgrade -y

# Instalar todo lo necesario
apt install -y python3-pip python3-venv nginx postgresql postgresql-contrib git
```

#### 2.3 Configurar PostgreSQL

```bash
# Crear usuario y base de datos
sudo -u postgres psql << 'EOF'
CREATE USER gore_user WITH PASSWORD 'TuPasswordSeguro123!';
CREATE DATABASE gore_crisis OWNER gore_user;
GRANT ALL PRIVILEGES ON DATABASE gore_crisis TO gore_user;
\q
EOF

# Verificar
psql -U gore_user -d gore_crisis -h localhost
# Escribe: \q para salir
```

#### 2.4 Crear usuario del sistema

```bash
# Crear usuario 'gore'
adduser gore
# Te pedirá password, el resto es opcional

# Crear directorio
mkdir -p /home/gore/app
chown gore:gore /home/gore/app
```

---

### 📦 PARTE 3: Clonar el repositorio en el servidor

#### 3.1 Cambiar a usuario gore

```bash
su - gore
cd /home/gore
```

#### 3.2 Clonar el repositorio

**Opción A: Repositorio Privado (necesitas credenciales)**

```bash
git clone https://github.com/TU_USUARIO/gore-crisis.git app

# Te pedirá usuario y password/token de GitHub
# Usuario: tu username de GitHub
# Password: tu Personal Access Token (NO tu password)
```

**Opción B: Repositorio Público**

```bash
git clone https://github.com/TU_USUARIO/gore-crisis.git app
```

**Opción C: SSH (si configuraste SSH keys)**

```bash
git clone git@github.com:TU_USUARIO/gore-crisis.git app
```

#### 3.3 Verificar

```bash
cd /home/gore/app
ls -la
# Deberías ver todos tus archivos
```

---

### ⚙️ PARTE 4: Configurar el entorno

#### 4.1 Crear archivo .env

```bash
cd /home/gore/app

# Copiar desde ejemplo
cp .env.example .env

# Editar
nano .env
```

**Configurar estas variables (IMPORTANTE):**

```bash
SECRET_KEY=genera-una-clave-super-larga-aleatoria-y-segura-aqui-123456789
DATABASE_URL=postgresql://gore_user:TuPasswordSeguro123!@localhost/gore_crisis
UPLOAD_FOLDER=/home/gore/app/uploads/actas
MAX_CONTENT_LENGTH=16777216
```

**Guardar:** `Ctrl+X`, luego `Y`, luego `Enter`

#### 4.2 Generar SECRET_KEY segura (opcional pero recomendado)

```bash
# En el servidor, dentro del directorio app
python3 -c 'import secrets; print(secrets.token_urlsafe(50))'

# Copia el resultado y pégalo como SECRET_KEY en .env
```

---

### 🚀 PARTE 5: Ejecutar deployment

#### 5.1 Dar permisos al script

```bash
cd /home/gore/app
chmod +x deploy.sh
```

#### 5.2 Ejecutar deployment

```bash
./deploy.sh
```

El script hará:
- ✅ Crear entorno virtual
- ✅ Instalar dependencias de `requirements.txt`
- ✅ Crear directorios (uploads/actas, uploads/temas, logs, instance)
- ✅ Inicializar base de datos con usuarios de prueba
- ✅ Configurar servicio systemd
- ✅ Iniciar la aplicación

Si todo va bien verás:
```
✅ Deployment completado!
✅ Servicio gore-crisis está activo
```

#### 5.3 Salir del usuario gore

```bash
exit
# Vuelves a ser root
```

---

### 🌐 PARTE 6: Configurar Nginx

#### 6.1 Crear configuración de Nginx

```bash
# Como root o con sudo
cat > /etc/nginx/sites-available/gore-crisis << 'EOF'
server {
    listen 80;
    server_name _;  # Cambia a tu dominio si tienes
    
    client_max_body_size 16M;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts para uploads
        proxy_connect_timeout 300;
        proxy_send_timeout 300;
        proxy_read_timeout 300;
    }
    
    location /static {
        alias /home/gore/app/static;
        expires 30d;
    }
    
    access_log /var/log/nginx/gore-crisis-access.log;
    error_log /var/log/nginx/gore-crisis-error.log;
}
EOF
```

#### 6.2 Activar sitio

```bash
# Crear enlace simbólico
ln -s /etc/nginx/sites-available/gore-crisis /etc/nginx/sites-enabled/

# Eliminar sitio default
rm -f /etc/nginx/sites-enabled/default

# Probar configuración
nginx -t

# Si dice "test is successful", reiniciar
systemctl restart nginx
```

---

### ✅ PARTE 7: Verificar que funciona

#### 7.1 Verificar el servicio

```bash
# Ver estado
systemctl status gore-crisis

# Debería decir: Active: active (running)
```

#### 7.2 Ver logs en tiempo real

```bash
# En una terminal
journalctl -u gore-crisis -f

# Ctrl+C para salir
```

#### 7.3 Probar en navegador

```
http://TU_IP_SERVIDOR
```

Deberías ver la página de login.

#### 7.4 Login de prueba

```
Email: admin@gore.cl
Password: admin123
```

**⚠️ CAMBIA ESTA CONTRASEÑA INMEDIATAMENTE!**

---

## 🔄 Actualizar la aplicación (en el futuro)

### En tu Mac (hacer cambios)

```bash
cd /Users/felixsanhueza/fx_maquineando/abran

# Hacer cambios en el código...

# Commit
git add .
git commit -m "Descripción de los cambios"

# Push a GitHub
git push
```

### En el servidor (aplicar cambios)

```bash
ssh gore@TU_IP_SERVIDOR
cd /home/gore/app

# Descargar cambios
git pull

# Si hay cambios en requirements.txt
source venv/bin/activate
pip install -r requirements.txt

# Si hay cambios en base de datos
# python migrate_xxx.py

# Reiniciar servicio
exit  # Volver a root
sudo systemctl restart gore-crisis

# Verificar
sudo systemctl status gore-crisis
```

---

## 🔒 [OPCIONAL] Configurar SSL (Let's Encrypt)

**Solo si tienes un dominio:**

```bash
# Instalar certbot
apt install certbot python3-certbot-nginx -y

# Editar nginx para usar tu dominio
nano /etc/nginx/sites-available/gore-crisis
# Cambiar: server_name _;
# Por: server_name gore.tudominio.com;

# Reiniciar nginx
systemctl restart nginx

# Obtener certificado
certbot --nginx -d gore.tudominio.com

# Seguir las instrucciones
# Certbot configurará HTTPS automáticamente
```

---

## 🔐 Seguridad: Configurar Deploy Keys (RECOMENDADO)

Para no tener que ingresar credenciales cada vez que haces `git pull`:

### En el servidor

```bash
# Como usuario gore
ssh-keygen -t ed25519 -C "gore-server-deploy"
# Presiona Enter 3 veces (sin passphrase)

# Ver la clave pública
cat ~/.ssh/id_ed25519.pub
# Copia TODO el contenido
```

### En GitHub

1. Ve a tu repositorio en GitHub
2. **Settings** → **Deploy keys** → **Add deploy key**
3. Title: "Hetzner Server"
4. Key: pega la clave pública que copiaste
5. ✅ Marca "Allow write access" si vas a hacer push desde servidor (opcional)
6. Click **Add key**

### Cambiar remote a SSH

```bash
# En el servidor
cd /home/gore/app
git remote set-url origin git@github.com:TU_USUARIO/gore-crisis.git

# Verificar
git remote -v

# Probar
git pull
# Ahora no pedirá credenciales
```

---

## 📊 Resumen del flujo

```
Tu Mac                GitHub              Servidor Hetzner
   │                     │                       │
   │  git push          │                       │
   ├────────────────────>│                       │
   │                     │                       │
   │                     │  git clone/pull       │
   │                     │<──────────────────────┤
   │                     │                       │
   │                     │                   [Deploy]
   │                     │                       │
   │                                        [Running]
   │                                             │
   └─────── http://IP_SERVIDOR ──────────────────┘
```

---

## 🎯 Ventajas vs rsync

| Aspecto | Git/GitHub | rsync |
|---------|------------|-------|
| Control versiones | ✅ Completo | ❌ No |
| Rollback | ✅ Fácil | ❌ Difícil |
| Colaboración | ✅ Sí | ❌ No |
| Historial | ✅ Completo | ❌ No |
| Actualización | ✅ `git pull` | ⚠️ Comando largo |
| Branching | ✅ Sí | ❌ No |
| Backup | ✅ En GitHub | ⚠️ Manual |

---

## 🐛 Troubleshooting Git

### Error: Permission denied (publickey)

```bash
# Verifica que SSH key esté configurada
ssh -T git@github.com

# Si falla, usa HTTPS en lugar de SSH
git remote set-url origin https://github.com/TU_USUARIO/gore-crisis.git
```

### Error: Failed to connect to github.com

```bash
# Verificar conectividad
ping github.com

# Si falla, revisar firewall del servidor
```

### Error: Authentication failed

```bash
# Regenera Personal Access Token en GitHub
# Settings → Developer settings → Personal access tokens → Generate new

# Usa el token como password cuando Git te lo pida
```

---

## ✅ ¡Listo!

Tu aplicación está corriendo con Git/GitHub. Ahora puedes:

- ✅ Hacer cambios en tu Mac
- ✅ Push a GitHub
- ✅ Pull en el servidor
- ✅ Reiniciar servicio

**Es el workflow profesional estándar! 🚀**
