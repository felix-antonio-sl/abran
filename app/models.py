from datetime import datetime
from app import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

class Unidad(db.Model):
    __tablename__ = 'unidades'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False, unique=True)
    descripcion = db.Column(db.Text)
    activa = db.Column(db.Boolean, default=True)
    creado_en = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    usuarios = db.relationship('Usuario', backref='unidad', lazy='dynamic')
    
    def __repr__(self):
        return f'<Unidad {self.nombre}>'


class Usuario(UserMixin, db.Model):
    __tablename__ = 'usuarios'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    nombre = db.Column(db.String(100), nullable=False)
    password_hash = db.Column(db.String(256))
    rol = db.Column(db.String(20), nullable=False)  # admin, jefe, encargado
    unidad_id = db.Column(db.Integer, db.ForeignKey('unidades.id'))
    activo = db.Column(db.Boolean, default=True)
    creado_en = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    compromisos_asignados = db.relationship('Compromiso', backref='responsable', lazy='dynamic',
                                           foreign_keys='Compromiso.responsable_id')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def es_admin(self):
        return self.rol == 'admin'
    
    def es_jefe(self):
        return self.rol == 'jefe'
    
    def __repr__(self):
        return f'<Usuario {self.nombre}>'


class Reunion(db.Model):
    __tablename__ = 'reuniones'
    
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    fecha_programada = db.Column(db.DateTime, nullable=False, index=True)
    estado = db.Column(db.String(20), nullable=False, default='pre')  # pre, en_reunion, terminada
    agenda = db.Column(db.Text)
    notas_reunion = db.Column(db.Text)  # Lo que se discutió en la reunión
    acta_archivo = db.Column(db.String(255))  # path del archivo
    validada_por_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))
    validada_en = db.Column(db.DateTime)
    creado_por_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))
    creado_en = db.Column(db.DateTime, default=datetime.utcnow)
    actualizado_en = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relaciones
    compromisos = db.relationship('Compromiso', backref='reunion', lazy='dynamic', cascade='all, delete-orphan')
    validada_por = db.relationship('Usuario', foreign_keys=[validada_por_id])
    creado_por = db.relationship('Usuario', foreign_keys=[creado_por_id])
    temas_agenda = db.relationship('TemaAgenda', backref='reunion', lazy='dynamic', 
                                   cascade='all, delete-orphan', order_by='TemaAgenda.orden')
    
    def puede_editar_agenda(self):
        return self.estado == 'pre'
    
    def __repr__(self):
        return f'<Reunion {self.titulo}>'


class TemaAgenda(db.Model):
    __tablename__ = 'temas_agenda'
    
    id = db.Column(db.Integer, primary_key=True)
    reunion_id = db.Column(db.Integer, db.ForeignKey('reuniones.id'), nullable=False)
    titulo = db.Column(db.String(200), nullable=False)
    descripcion = db.Column(db.Text)
    orden = db.Column(db.Integer, nullable=False)
    agregado_por_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))
    agregado_en = db.Column(db.DateTime, default=datetime.utcnow)
    
    agregado_por = db.relationship('Usuario', foreign_keys=[agregado_por_id])
    notas = db.relationship('NotaTemaAgenda', backref='tema', lazy='dynamic', cascade='all, delete-orphan')
    archivos = db.relationship('ArchivoTemaAgenda', backref='tema', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<TemaAgenda {self.titulo}>'


class NotaTemaAgenda(db.Model):
    __tablename__ = 'notas_temas_agenda'
    
    id = db.Column(db.Integer, primary_key=True)
    tema_id = db.Column(db.Integer, db.ForeignKey('temas_agenda.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    contenido = db.Column(db.Text, nullable=False)
    creado_en = db.Column(db.DateTime, default=datetime.utcnow)
    actualizado_en = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    usuario = db.relationship('Usuario')
    
    def __repr__(self):
        return f'<NotaTemaAgenda {self.id}>'


class ArchivoTemaAgenda(db.Model):
    __tablename__ = 'archivos_temas_agenda'
    
    id = db.Column(db.Integer, primary_key=True)
    tema_id = db.Column(db.Integer, db.ForeignKey('temas_agenda.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    nombre_original = db.Column(db.String(255), nullable=False)
    nombre_archivo = db.Column(db.String(255), nullable=False)  # nombre en el servidor
    tamano = db.Column(db.Integer)  # en bytes
    tipo_mime = db.Column(db.String(100))
    creado_en = db.Column(db.DateTime, default=datetime.utcnow)
    
    usuario = db.relationship('Usuario')
    
    def __repr__(self):
        return f'<ArchivoTemaAgenda {self.nombre_original}>'


class Compromiso(db.Model):
    __tablename__ = 'compromisos'
    
    id = db.Column(db.Integer, primary_key=True)
    reunion_id = db.Column(db.Integer, db.ForeignKey('reuniones.id'), nullable=False)
    descripcion = db.Column(db.Text, nullable=False)
    responsable_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    prioridad = db.Column(db.String(20), nullable=False, default='media')  # baja, media, alta, urgente
    estado = db.Column(db.String(20), nullable=False, default='pendiente')  # pendiente, en_progreso, completado, verificado
    fecha_limite = db.Column(db.Date)
    observaciones = db.Column(db.Text)
    completado_en = db.Column(db.DateTime)
    verificado_por_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))
    verificado_en = db.Column(db.DateTime)
    creado_en = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    actualizado_en = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    verificado_por = db.relationship('Usuario', foreign_keys=[verificado_por_id])
    historial = db.relationship('HistorialCompromiso', backref='compromiso', lazy='dynamic',
                               cascade='all, delete-orphan', order_by='HistorialCompromiso.creado_en.desc()')
    
    def puede_completar(self, usuario):
        # El responsable puede marcar como completado
        return self.responsable_id == usuario.id
    
    def puede_verificar(self, usuario):
        # Solo jefes o admin pueden verificar
        return usuario.es_jefe() or usuario.es_admin()
    
    def esta_vencido(self):
        if not self.fecha_limite:
            return False
        return self.fecha_limite < datetime.utcnow().date() and self.estado not in ['completado', 'verificado']
    
    def __repr__(self):
        return f'<Compromiso {self.id}>'


class HistorialCompromiso(db.Model):
    __tablename__ = 'historial_compromisos'
    
    id = db.Column(db.Integer, primary_key=True)
    compromiso_id = db.Column(db.Integer, db.ForeignKey('compromisos.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    accion = db.Column(db.String(50), nullable=False)  # creado, actualizado, completado, verificado, etc
    estado_anterior = db.Column(db.String(20))
    estado_nuevo = db.Column(db.String(20))
    comentario = db.Column(db.Text)
    creado_en = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    usuario = db.relationship('Usuario')
    
    def __repr__(self):
        return f'<HistorialCompromiso {self.accion}>'
