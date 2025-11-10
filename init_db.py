"""
Script para inicializar la base de datos y crear usuarios de prueba
"""
from app import create_app, db
from app.models import Usuario
from datetime import datetime

def init_database():
    app = create_app()
    
    with app.app_context():
        # Crear todas las tablas
        print("Creando tablas...")
        db.create_all()
        
        # Verificar si ya existen usuarios
        if Usuario.query.count() > 0:
            print("La base de datos ya tiene usuarios. No se crearán usuarios de prueba.")
            print("Si deseas reiniciar, elimina la base de datos primero.")
            return
        
        print("Creando usuarios de prueba...")
        
        # Crear administradora
        admin = Usuario(
            email='admin@gore.cl',
            nombre='María González',
            rol='admin',
            division='Dirección Regional',
            activo=True
        )
        admin.set_password('admin123')
        db.session.add(admin)
        
        # Crear jefes de división
        jefes = [
            {
                'email': 'jefe.planificacion@gore.cl',
                'nombre': 'Carlos Muñoz',
                'division': 'División de Planificación',
                'password': 'jefe123'
            },
            {
                'email': 'jefe.infraestructura@gore.cl',
                'nombre': 'Ana Rojas',
                'division': 'División de Infraestructura',
                'password': 'jefe123'
            },
            {
                'email': 'jefe.fomento@gore.cl',
                'nombre': 'Roberto Silva',
                'division': 'División de Fomento Productivo',
                'password': 'jefe123'
            }
        ]
        
        for jefe_data in jefes:
            jefe = Usuario(
                email=jefe_data['email'],
                nombre=jefe_data['nombre'],
                rol='jefe',
                division=jefe_data['division'],
                activo=True
            )
            jefe.set_password(jefe_data['password'])
            db.session.add(jefe)
        
        # Crear encargados
        encargados = [
            {
                'email': 'encargado1@gore.cl',
                'nombre': 'Patricia Torres',
                'division': 'División de Planificación',
                'password': 'encargado123'
            },
            {
                'email': 'encargado2@gore.cl',
                'nombre': 'Luis Fernández',
                'division': 'División de Infraestructura',
                'password': 'encargado123'
            },
            {
                'email': 'encargado3@gore.cl',
                'nombre': 'Carmen Soto',
                'division': 'División de Fomento Productivo',
                'password': 'encargado123'
            },
            {
                'email': 'encargado4@gore.cl',
                'nombre': 'Jorge Vargas',
                'division': 'División de Planificación',
                'password': 'encargado123'
            },
            {
                'email': 'encargado5@gore.cl',
                'nombre': 'Isabel Ramírez',
                'division': 'División de Infraestructura',
                'password': 'encargado123'
            }
        ]
        
        for enc_data in encargados:
            encargado = Usuario(
                email=enc_data['email'],
                nombre=enc_data['nombre'],
                rol='encargado',
                division=enc_data['division'],
                activo=True
            )
            encargado.set_password(enc_data['password'])
            db.session.add(encargado)
        
        # Guardar todos los usuarios
        db.session.commit()
        
        print("\n✅ Base de datos inicializada correctamente!")
        print("\n📋 Usuarios creados:")
        print("\nAdministradora:")
        print("  Email: admin@gore.cl")
        print("  Password: admin123")
        print("\nJefes de División (3):")
        print("  Email: jefe.planificacion@gore.cl")
        print("  Email: jefe.infraestructura@gore.cl")
        print("  Email: jefe.fomento@gore.cl")
        print("  Password: jefe123")
        print("\nEncargados (5):")
        print("  Email: encargado1@gore.cl hasta encargado5@gore.cl")
        print("  Password: encargado123")
        print("\n⚠️  IMPORTANTE: Cambia estas contraseñas en producción!")

if __name__ == '__main__':
    init_database()
