"""
Script para agregar columna notas_reunion a la tabla reuniones
"""
from app import create_app, db
from sqlalchemy import text

def migrate():
    app = create_app()
    
    with app.app_context():
        # Agregar columna si no existe
        try:
            with db.engine.connect() as conn:
                conn.execute(text('ALTER TABLE reuniones ADD COLUMN notas_reunion TEXT'))
                conn.commit()
            print("✅ Columna 'notas_reunion' agregada exitosamente")
        except Exception as e:
            if 'duplicate column name' in str(e).lower() or 'already exists' in str(e).lower():
                print("ℹ️  Columna 'notas_reunion' ya existe")
            else:
                print(f"❌ Error: {e}")
                raise

if __name__ == '__main__':
    migrate()
