#!/usr/bin/env python
"""
Script para crear un usuario desde la terminal
Uso: python crear_usuario.py
"""
from app import create_app, db
from app.models import Usuario
import getpass

def crear_usuario():
    app = create_app()
    
    with app.app_context():
        print("\n" + "="*50)
        print("  CREAR NUEVO USUARIO - GORE Ñuble")
        print("="*50 + "\n")
        
        # Solicitar datos
        nombre = input("Nombre completo: ").strip()
        email = input("Email: ").strip()
        
        # Verificar si el email ya existe
        if Usuario.query.filter_by(email=email).first():
            print(f"\n❌ Error: Ya existe un usuario con el email '{email}'")
            return
        
        # Seleccionar rol
        print("\nRoles disponibles:")
        print("  1. Administrador/a")
        print("  2. Jefe de División")
        print("  3. Encargado/a")
        rol_opcion = input("Selecciona el rol (1-3): ").strip()
        
        rol_map = {
            '1': 'admin',
            '2': 'jefe',
            '3': 'encargado'
        }
        
        if rol_opcion not in rol_map:
            print("\n❌ Error: Opción inválida")
            return
        
        rol = rol_map[rol_opcion]
        
        # División
        print("\nDivisiones disponibles:")
        divisiones = [
            "Dirección Regional",
            "División de Planificación",
            "División de Infraestructura",
            "División de Fomento Productivo",
            "División de Desarrollo Social"
        ]
        
        for i, div in enumerate(divisiones, 1):
            print(f"  {i}. {div}")
        print("  0. Sin división")
        
        div_opcion = input("Selecciona la división (0-5): ").strip()
        
        if div_opcion == '0':
            division = None
        elif div_opcion in ['1', '2', '3', '4', '5']:
            division = divisiones[int(div_opcion) - 1]
        else:
            print("\n❌ Error: Opción inválida")
            return
        
        # Contraseña
        while True:
            password = getpass.getpass("Contraseña (mín. 6 caracteres): ")
            if len(password) < 6:
                print("❌ La contraseña debe tener al menos 6 caracteres")
                continue
            
            password_confirm = getpass.getpass("Confirmar contraseña: ")
            if password != password_confirm:
                print("❌ Las contraseñas no coinciden")
                continue
            
            break
        
        # Confirmar
        print("\n" + "-"*50)
        print("RESUMEN:")
        print(f"  Nombre: {nombre}")
        print(f"  Email: {email}")
        print(f"  Rol: {rol.upper()}")
        print(f"  División: {division or 'Sin división'}")
        print("-"*50)
        
        confirmar = input("\n¿Crear este usuario? (s/n): ").strip().lower()
        
        if confirmar != 's':
            print("\n❌ Cancelado")
            return
        
        # Crear usuario
        try:
            usuario = Usuario(
                email=email,
                nombre=nombre,
                rol=rol,
                division=division,
                activo=True
            )
            usuario.set_password(password)
            
            db.session.add(usuario)
            db.session.commit()
            
            print(f"\n✅ Usuario '{nombre}' creado exitosamente!")
            print(f"   Email: {email}")
            print(f"   Rol: {rol}")
            
        except Exception as e:
            print(f"\n❌ Error al crear usuario: {e}")
            db.session.rollback()

if __name__ == '__main__':
    crear_usuario()
