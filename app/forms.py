from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, TextAreaField, SelectField, DateField, DateTimeField
from wtforms.validators import DataRequired, Email, Length, Optional

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Contraseña', validators=[DataRequired()])
    remember_me = BooleanField('Recordarme')

class ReunionForm(FlaskForm):
    titulo = StringField('Título', validators=[DataRequired(), Length(max=200)])
    fecha_programada = DateTimeField('Fecha y Hora', validators=[DataRequired()], format='%Y-%m-%dT%H:%M')

class TemaAgendaForm(FlaskForm):
    titulo = StringField('Título del Tema', validators=[DataRequired(), Length(max=200)])
    descripcion = TextAreaField('Descripción', validators=[Optional()])

class CompromisoForm(FlaskForm):
    descripcion = TextAreaField('Descripción del Compromiso', validators=[DataRequired()])
    responsable_id = SelectField('Responsable', coerce=int, validators=[DataRequired()])
    prioridad = SelectField('Prioridad', 
                           choices=[('baja', 'Baja'), ('media', 'Media'), 
                                   ('alta', 'Alta'), ('urgente', 'Urgente')],
                           validators=[DataRequired()])
    fecha_limite = DateField('Fecha Límite', validators=[Optional()])
    observaciones = TextAreaField('Observaciones', validators=[Optional()])

class ActualizarCompromisoForm(FlaskForm):
    estado = SelectField('Estado',
                        choices=[('pendiente', 'Pendiente'), 
                                ('en_progreso', 'En Progreso'), 
                                ('completado', 'Completado')],
                        validators=[DataRequired()])
    comentario = TextAreaField('Comentario/Actualización', validators=[Optional()])

class NotasReunionForm(FlaskForm):
    notas_reunion = TextAreaField('Notas de la Reunión', validators=[Optional()],
                                 description='Registra lo que se discutió durante la reunión')
