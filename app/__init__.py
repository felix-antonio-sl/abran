from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Debe iniciar sesión para acceder a esta página.'
    
    from app.models import Usuario
    
    @login_manager.user_loader
    def load_user(id):
        return Usuario.query.get(int(id))
    
    # Registrar blueprints
    from app.routes import auth, main, reuniones, compromisos, usuarios, unidades
    app.register_blueprint(auth.bp)
    app.register_blueprint(main.bp)
    app.register_blueprint(reuniones.bp)
    app.register_blueprint(compromisos.bp)
    app.register_blueprint(usuarios.bp)
    app.register_blueprint(unidades.bp)
    
    # Crear directorios necesarios
    import os
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['UPLOAD_FOLDER_TEMAS'], exist_ok=True)
    
    return app
