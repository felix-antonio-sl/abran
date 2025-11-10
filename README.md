# Sistema de Gestión de Crisis - GORE Ñuble

Sistema web para gestionar crisis operativas en el Gobierno Regional de Ñuble. Permite administrar reuniones, agendas colaborativas, compromisos y seguimiento.

## Características

- **Gestión de Reuniones**: Crear y programar reuniones
- **Agenda Colaborativa**: Todos pueden agregar temas hasta que la administradora valide
- **Compromisos**: Asignar responsables con prioridades y fechas límite
- **Workflow de Aprobación**: Los jefes verifican compromisos completados
- **Dashboard**: Vista general con métricas y compromisos pendientes
- **Upload de Actas**: Adjuntar documentos de las reuniones

## Stack Tecnológico

- **Backend**: Flask 3.x + SQLAlchemy
- **Frontend**: DaisyUI (via CDN) + TailwindCSS
- **Base de Datos**: PostgreSQL
- **Autenticación**: Flask-Login con roles (admin, jefe, encargado)

## Instalación Local

### 1. Prerequisitos

```bash
# Instalar PostgreSQL
sudo apt install postgresql postgresql-contrib  # Ubuntu/Debian
# O en macOS:
brew install postgresql

# Python 3.8+
python3 --version
```

### 2. Configurar Base de Datos

```bash
# Acceder a PostgreSQL
sudo -u postgres psql

# Crear base de datos y usuario
CREATE DATABASE gore_crisis;
CREATE USER gore_user WITH PASSWORD 'tu_password_seguro';
GRANT ALL PRIVILEGES ON DATABASE gore_crisis TO gore_user;
\q
```

### 3. Clonar y Configurar

```bash
# Crear entorno virtual
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Copiar y configurar variables de entorno
cp .env.example .env
nano .env  # Editar con tus credenciales
```

### 4. Inicializar Base de Datos

```bash
# Crear tablas y usuarios de prueba
python init_db.py
```

### 5. Ejecutar en Desarrollo

```bash
python run.py
# Acceder a http://localhost:5000
```

## Usuarios de Prueba

### Administradora
- **Email**: admin@gore.cl
- **Password**: admin123
- **Permisos**: Validar agendas, crear reuniones, gestión completa

### Jefes de División
- **Email**: jefe.planificacion@gore.cl, jefe.infraestructura@gore.cl, jefe.fomento@gore.cl
- **Password**: jefe123
- **Permisos**: Verificar compromisos, ver compromisos vencidos

### Encargados
- **Email**: encargado1@gore.cl hasta encargado5@gore.cl
- **Password**: encargado123
- **Permisos**: Ver y actualizar sus compromisos

⚠️ **CAMBIAR CONTRASEÑAS EN PRODUCCIÓN**

## Deployment en Ubuntu Server (Hetzner)

### 1. Preparar Servidor

```bash
# Actualizar sistema
sudo apt update && sudo apt upgrade -y

# Instalar dependencias
sudo apt install python3-pip python3-venv postgresql nginx -y
```

### 2. Configurar PostgreSQL

```bash
sudo -u postgres psql
CREATE DATABASE gore_crisis;
CREATE USER gore_user WITH PASSWORD 'PASSWORD_SEGURO_AQUI';
GRANT ALL PRIVILEGES ON DATABASE gore_crisis TO gore_user;
\q
```

### 3. Desplegar Aplicación

```bash
# Crear usuario para la app
sudo useradd -m -s /bin/bash gore
sudo su - gore

# Clonar o subir archivos
mkdir -p /home/gore/app
cd /home/gore/app
# Subir archivos con scp o git

# Crear entorno virtual
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Configurar .env
nano .env
# DATABASE_URL=postgresql://gore_user:PASSWORD@localhost/gore_crisis
# SECRET_KEY=GENERAR_CLAVE_SEGURA_AQUI

# Inicializar base de datos
python init_db.py

# Salir de usuario gore
exit
```

### 4. Configurar Systemd

```bash
sudo nano /etc/systemd/system/gore-crisis.service
```

Contenido:
```ini
[Unit]
Description=GORE Ñuble - Sistema de Gestión de Crisis
After=network.target

[Service]
User=gore
Group=gore
WorkingDirectory=/home/gore/app
Environment="PATH=/home/gore/app/venv/bin"
ExecStart=/home/gore/app/venv/bin/gunicorn --workers 3 --bind 127.0.0.1:8000 wsgi:app

[Install]
WantedBy=multi-user.target
```

```bash
# Iniciar servicio
sudo systemctl daemon-reload
sudo systemctl start gore-crisis
sudo systemctl enable gore-crisis
sudo systemctl status gore-crisis
```

### 5. Configurar Nginx

```bash
sudo nano /etc/nginx/sites-available/gore-crisis
```

Contenido:
```nginx
server {
    listen 80;
    server_name tu-dominio.com;  # Cambiar por tu dominio o IP

    client_max_body_size 16M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /uploads {
        alias /home/gore/app/uploads;
    }

    location /static {
        alias /home/gore/app/app/static;
    }
}
```

```bash
# Activar sitio
sudo ln -s /etc/nginx/sites-available/gore-crisis /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 6. SSL con Let's Encrypt (Opcional pero Recomendado)

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d tu-dominio.com
```

## Uso del Sistema

### Flujo de Trabajo

#### Estados de Reunión
- **Pre** (Preparación): Todos pueden agregar/editar temas de la agenda
- **En Reunión**: Reunión en curso, agenda bloqueada, se pueden registrar notas
- **Terminada**: Reunión finalizada, se crean compromisos y se sube acta

#### Proceso Completo

1. **Crear Reunión** (Estado: Pre)
   - Cualquier usuario puede crear una reunión programada
   - La agenda queda abierta para todos

2. **Preparar Agenda** (Estado: Pre)
   - Durante la semana, todos pueden agregar temas
   - Se pueden editar/eliminar temas hasta iniciar la reunión

3. **Iniciar Reunión** (Pre → En Reunión)
   - Solo la administradora puede iniciar
   - La agenda se bloquea (no más cambios)
   - Se pueden registrar notas durante la sesión

4. **Registrar Notas** (Estado: En Reunión)
   - Documentar lo que se discute en tiempo real
   - Las notas se pueden editar durante y después de la reunión

5. **Terminar Reunión** (En Reunión → Terminada)
   - La administradora marca la reunión como terminada
   - Se habilita la creación de compromisos

6. **Crear Compromisos** (Estado: Terminada)
   - Asignar responsables con prioridades y fechas límite
   - Los compromisos se vinculan a la reunión

7. **Seguimiento de Compromisos**
   - Responsables actualizan el progreso
   - Jefes/Admin verifican compromisos completados

8. **Subir Acta**
   - Adjuntar documento oficial de la reunión

### Roles y Permisos

| Acción | Admin | Jefe | Encargado |
|--------|-------|------|-----------|
| Crear reunión | ✅ | ✅ | ✅ |
| Agregar tema a agenda (Pre) | ✅ | ✅ | ✅ |
| Iniciar reunión | ✅ | ❌ | ❌ |
| Registrar notas (En Reunión/Terminada) | ✅ | ✅ | ✅ |
| Terminar reunión | ✅ | ❌ | ❌ |
| Crear compromiso (Terminada) | ✅ | ✅ | ✅ |
| Editar compromiso | ✅ | ✅ | ❌ |
| Actualizar su compromiso | ✅ | ✅ | ✅ |
| Verificar compromiso | ✅ | ✅ | ❌ |
| Subir acta | ✅ | ✅ | ✅ |

## Gestión de Usuarios

### Interfaz Web (Administradores)

Los **administradores** tienen acceso a un módulo completo de gestión de usuarios en la interfaz web:

1. **Acceder**: Click en "Usuarios" en el menú superior
2. **Crear usuario**: Botón "Nuevo Usuario"
   - Nombre completo
   - Email (usado para login)
   - Rol (admin, jefe, encargado)
   - División
   - Contraseña
3. **Editar usuario**: Click en el ícono de edición
4. **Activar/Desactivar**: Toggle para inhabilitar acceso sin eliminar
5. **Eliminar**: Solo si el usuario no tiene compromisos asignados

### Script de Terminal

Para crear usuarios desde la línea de comandos:

```bash
python crear_usuario.py
# Sigue las instrucciones interactivas
```

### Cambiar Contraseña

Los usuarios pueden cambiar su contraseña contactando al administrador, quien puede editarlos desde la interfaz web.

### Roles y Divisiones

**Roles disponibles:**
- `admin`: Administrador/a (control total)
- `jefe`: Jefe de División (verificar compromisos)
- `encargado`: Encargado/a (gestionar sus compromisos)

**Divisiones comunes:**
- Dirección Regional
- División de Planificación
- División de Infraestructura
- División de Fomento Productivo
- División de Desarrollo Social

## Mantenimiento

### Ver Logs

```bash
# Logs de la aplicación
sudo journalctl -u gore-crisis -f

# Logs de Nginx
sudo tail -f /var/log/nginx/error.log
sudo tail -f /var/log/nginx/access.log
```

### Backup Base de Datos

```bash
# Crear backup
sudo -u postgres pg_dump gore_crisis > backup_$(date +%Y%m%d).sql

# Restaurar backup
sudo -u postgres psql gore_crisis < backup_20250110.sql
```

### Actualizar Aplicación

```bash
sudo su - gore
cd /home/gore/app
source venv/bin/activate
git pull  # O subir archivos nuevos
pip install -r requirements.txt
exit
sudo systemctl restart gore-crisis
```

## Soporte

Para problemas o consultas sobre el sistema, contactar al administrador de sistemas del GORE Ñuble.

## Licencia

Uso interno - Gobierno Regional de Ñuble
