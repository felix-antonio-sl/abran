"""
Script de migración integral para:
1. Cambiar division → unidades (tabla nueva)
2. Agregar tablas para notas y archivos en temas
3. Migrar datos existentes
"""
from app import create_app, db
from app.models import Unidad, Usuario
from sqlalchemy import text

def migrate():
    app = create_app()
    
    with app.app_context():
        print("\n" + "="*60)
        print("  MIGRACIÓN INTEGRAL - División → Unidad + Notas/Archivos")
        print("="*60 + "\n")
        
        try:
            with db.engine.connect() as conn:
                # 1. Crear tabla unidades
                print("1. Creando tabla unidades...")
                conn.execute(text("""
                    CREATE TABLE IF NOT EXISTS unidades (
                        id INTEGER PRIMARY KEY,
                        nombre VARCHAR(100) NOT NULL UNIQUE,
                        descripcion TEXT,
                        activa BOOLEAN DEFAULT 1,
                        creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """))
                conn.commit()
                print("   ✅ Tabla unidades creada")
                
                # 2. Migrar divisiones existentes a tabla unidades
                print("\n2. Migrando divisiones existentes...")
                result = conn.execute(text("SELECT DISTINCT division FROM usuarios WHERE division IS NOT NULL AND division != ''"))
                divisiones = [row[0] for row in result.fetchall()]
                
                unidades_creadas = []
                for div in divisiones:
                    # Verificar si ya existe
                    existe = conn.execute(text("SELECT id FROM unidades WHERE nombre = :nombre"), {"nombre": div}).fetchone()
                    if not existe:
                        conn.execute(text("INSERT INTO unidades (nombre, activa) VALUES (:nombre, 1)"), {"nombre": div})
                        conn.commit()
                        unidades_creadas.append(div)
                        print(f"   ✅ Unidad creada: {div}")
                
                if not unidades_creadas:
                    print("   ℹ️  No hay divisiones nuevas para migrar")
                
                # 3. Agregar columna unidad_id a usuarios
                print("\n3. Actualizando tabla usuarios...")
                try:
                    conn.execute(text("ALTER TABLE usuarios ADD COLUMN unidad_id INTEGER REFERENCES unidades(id)"))
                    conn.commit()
                    print("   ✅ Columna unidad_id agregada")
                except Exception as e:
                    if 'duplicate column' in str(e).lower() or 'already exists' in str(e).lower():
                        print("   ℹ️  Columna unidad_id ya existe")
                    else:
                        raise
                
                # 4. Migrar referencias de division a unidad_id
                print("\n4. Migrando referencias division → unidad_id...")
                for div in divisiones:
                    unidad = conn.execute(text("SELECT id FROM unidades WHERE nombre = :nombre"), {"nombre": div}).fetchone()
                    if unidad:
                        conn.execute(text("""
                            UPDATE usuarios 
                            SET unidad_id = :unidad_id 
                            WHERE division = :division AND unidad_id IS NULL
                        """), {"unidad_id": unidad[0], "division": div})
                        conn.commit()
                        print(f"   ✅ Usuarios migrados a unidad: {div}")
                
                # 5. Crear tabla notas_temas_agenda
                print("\n5. Creando tabla notas_temas_agenda...")
                conn.execute(text("""
                    CREATE TABLE IF NOT EXISTS notas_temas_agenda (
                        id INTEGER PRIMARY KEY,
                        tema_id INTEGER NOT NULL,
                        usuario_id INTEGER NOT NULL,
                        contenido TEXT NOT NULL,
                        creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        actualizado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (tema_id) REFERENCES temas_agenda(id) ON DELETE CASCADE,
                        FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
                    )
                """))
                conn.commit()
                print("   ✅ Tabla notas_temas_agenda creada")
                
                # 6. Crear tabla archivos_temas_agenda
                print("\n6. Creando tabla archivos_temas_agenda...")
                conn.execute(text("""
                    CREATE TABLE IF NOT EXISTS archivos_temas_agenda (
                        id INTEGER PRIMARY KEY,
                        tema_id INTEGER NOT NULL,
                        usuario_id INTEGER NOT NULL,
                        nombre_original VARCHAR(255) NOT NULL,
                        nombre_archivo VARCHAR(255) NOT NULL,
                        tamano INTEGER,
                        tipo_mime VARCHAR(100),
                        creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (tema_id) REFERENCES temas_agenda(id) ON DELETE CASCADE,
                        FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
                    )
                """))
                conn.commit()
                print("   ✅ Tabla archivos_temas_agenda creada")
                
                print("\n" + "="*60)
                print("  ✅ MIGRACIÓN COMPLETADA EXITOSAMENTE")
                print("="*60)
                print("\n📋 Próximos pasos:")
                print("  1. Reiniciar la aplicación")
                print("  2. Poblar unidades iniciales si es necesario")
                print("  3. Verificar que los usuarios tengan sus unidades asignadas")
                print("\n⚠️  Nota: La columna 'division' en usuarios aún existe")
                print("   Se puede eliminar manualmente después de verificar la migración\n")
                
        except Exception as e:
            print(f"\n❌ Error en migración: {e}")
            import traceback
            traceback.print_exc()
            raise

if __name__ == '__main__':
    migrate()
