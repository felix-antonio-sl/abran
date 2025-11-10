from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Usuario, Unidad
from functools import wraps

bp = Blueprint('usuarios', __name__, url_prefix='/usuarios')

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.es_admin():
            flash('Solo la administradora puede acceder a esta sección', 'error')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

@bp.route('/')
@login_required
@admin_required
def lista():
    usuarios = Usuario.query.order_by(Usuario.nombre).all()
    return render_template('usuarios/lista.html', usuarios=usuarios)

@bp.route('/nuevo', methods=['GET', 'POST'])
@login_required
@admin_required
def nuevo():
    if request.method == 'POST':
        email = request.form.get('email')
        nombre = request.form.get('nombre')
        rol = request.form.get('rol')
        unidad_id = request.form.get('unidad_id')
        if unidad_id:
            unidad_id = int(unidad_id) if unidad_id != '' else None
        password = request.form.get('password')
        
        # Validar que el email no exista
        if Usuario.query.filter_by(email=email).first():
            flash('Ya existe un usuario con ese email', 'error')
            return render_template('usuarios/form.html', 
                                 email=email, nombre=nombre, rol=rol, unidad_id=unidad_id,
                                 unidades=Unidad.query.filter_by(activa=True).order_by(Unidad.nombre).all())
        
        usuario = Usuario(
            email=email,
            nombre=nombre,
            rol=rol,
            unidad_id=unidad_id,
            activo=True
        )
        usuario.set_password(password)
        
        db.session.add(usuario)
        db.session.commit()
        
        flash(f'Usuario {nombre} creado exitosamente', 'success')
        return redirect(url_for('usuarios.lista'))
    
    unidades = Unidad.query.filter_by(activa=True).order_by(Unidad.nombre).all()
    return render_template('usuarios/form.html', unidades=unidades)

@bp.route('/<int:id>/editar', methods=['GET', 'POST'])
@login_required
@admin_required
def editar(id):
    usuario = Usuario.query.get_or_404(id)
    
    if request.method == 'POST':
        email = request.form.get('email')
        nombre = request.form.get('nombre')
        rol = request.form.get('rol')
        unidad_id = request.form.get('unidad_id')
        if unidad_id:
            unidad_id = int(unidad_id) if unidad_id != '' else None
        password = request.form.get('password')
        
        # Validar que el email no exista (excepto el actual)
        existe = Usuario.query.filter(Usuario.email == email, Usuario.id != id).first()
        if existe:
            flash('Ya existe otro usuario con ese email', 'error')
            unidades = Unidad.query.filter_by(activa=True).order_by(Unidad.nombre).all()
            return render_template('usuarios/form.html', usuario=usuario, unidades=unidades)
        
        usuario.email = email
        usuario.nombre = nombre
        usuario.rol = rol
        usuario.unidad_id = unidad_id
        
        # Solo cambiar password si se proporciona uno nuevo
        if password:
            usuario.set_password(password)
        
        db.session.commit()
        flash(f'Usuario {nombre} actualizado exitosamente', 'success')
        return redirect(url_for('usuarios.lista'))
    
    unidades = Unidad.query.filter_by(activa=True).order_by(Unidad.nombre).all()
    return render_template('usuarios/form.html', usuario=usuario, unidades=unidades)

@bp.route('/<int:id>/toggle', methods=['POST'])
@login_required
@admin_required
def toggle_activo(id):
    usuario = Usuario.query.get_or_404(id)
    
    # No permitir desactivar al usuario actual
    if usuario.id == current_user.id:
        flash('No puedes desactivar tu propio usuario', 'error')
        return redirect(url_for('usuarios.lista'))
    
    usuario.activo = not usuario.activo
    db.session.commit()
    
    estado = 'activado' if usuario.activo else 'desactivado'
    flash(f'Usuario {usuario.nombre} {estado}', 'success')
    return redirect(url_for('usuarios.lista'))

@bp.route('/<int:id>/eliminar', methods=['POST'])
@login_required
@admin_required
def eliminar(id):
    usuario = Usuario.query.get_or_404(id)
    
    # No permitir eliminar al usuario actual
    if usuario.id == current_user.id:
        flash('No puedes eliminar tu propio usuario', 'error')
        return redirect(url_for('usuarios.lista'))
    
    # Verificar si tiene compromisos asignados
    if usuario.compromisos_asignados.count() > 0:
        flash(f'No se puede eliminar. El usuario tiene {usuario.compromisos_asignados.count()} compromisos asignados.', 'error')
        return redirect(url_for('usuarios.lista'))
    
    nombre = usuario.nombre
    db.session.delete(usuario)
    db.session.commit()
    
    flash(f'Usuario {nombre} eliminado', 'success')
    return redirect(url_for('usuarios.lista'))
