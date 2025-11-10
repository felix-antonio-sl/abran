"""
Script para migrar los estados de reunión de los valores antiguos a los nuevos
Antiguo: borrador, validada, realizada
Nuevo: pre, en_reunion, terminada
"""
from app import create_app, db
from sqlalchemy import text

def migrate():
    app = create_app()
    
    with app.app_context():
        print("Migrando estados de reuniones...")
        
        try:
            with db.engine.connect() as conn:
                # Mapeo de estados antiguos a nuevos
                # borrador -> pre
                # validada -> en_reunion (asumimos que si estaba validada pero no realizada, está en reunión)
                # realizada -> terminada
                
                result = conn.execute(text("SELECT COUNT(*) FROM reuniones WHERE estado IN ('borrador', 'validada', 'realizada')"))
                count = result.scalar()
                
                if count == 0:
                    print("✅ No hay reuniones con estados antiguos. Base de datos ya actualizada.")
                    return
                
                print(f"Encontradas {count} reuniones con estados antiguos.")
                
                # Actualizar estados
                conn.execute(text("UPDATE reuniones SET estado = 'pre' WHERE estado = 'borrador'"))
                conn.execute(text("UPDATE reuniones SET estado = 'en_reunion' WHERE estado = 'validada'"))
                conn.execute(text("UPDATE reuniones SET estado = 'terminada' WHERE estado = 'realizada'"))
                conn.commit()
                
                print("✅ Estados migrados exitosamente!")
                print("   - 'borrador' → 'pre'")
                print("   - 'validada' → 'en_reunion'")
                print("   - 'realizada' → 'terminada'")
                
        except Exception as e:
            print(f"❌ Error en migración: {e}")
            raise

if __name__ == '__main__':
    migrate()
