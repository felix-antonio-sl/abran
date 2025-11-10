from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Unidad
from functools import wraps

bp = Blueprint('unidades', __name__, url_prefix='/unidades')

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
    unidades = Unidad.query.order_by(Unidad.nombre).all()
    return render_template('unidades/lista.html', unidades=unidades)

@bp.route('/nueva', methods=['GET', 'POST'])
@login_required
@admin_required
def nueva():
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        descripcion = request.form.get('descripcion')
        
        # Validar que el nombre no exista
        if Unidad.query.filter_by(nombre=nombre).first():
            flash('Ya existe una unidad con ese nombre', 'error')
            return render_template('unidades/form.html', nombre=nombre, descripcion=descripcion)
        
        unidad = Unidad(
            nombre=nombre,
            descripcion=descripcion,
            activa=True
        )
        
        db.session.add(unidad)
        db.session.commit()
        
        flash(f'Unidad {nombre} creada exitosamente', 'success')
        return redirect(url_for('unidades.lista'))
    
    return render_template('unidades/form.html')

@bp.route('/<int:id>/editar', methods=['GET', 'POST'])
@login_required
@admin_required
def editar(id):
    unidad = Unidad.query.get_or_404(id)
    
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        descripcion = request.form.get('descripcion')
        
        # Validar que el nombre no exista (excepto el actual)
        existe = Unidad.query.filter(Unidad.nombre == nombre, Unidad.id != id).first()
        if existe:
            flash('Ya existe otra unidad con ese nombre', 'error')
            return render_template('unidades/form.html', unidad=unidad)
        
        unidad.nombre = nombre
        unidad.descripcion = descripcion
        
        db.session.commit()
        flash(f'Unidad {nombre} actualizada exitosamente', 'success')
        return redirect(url_for('unidades.lista'))
    
    return render_template('unidades/form.html', unidad=unidad)

@bp.route('/<int:id>/toggle', methods=['POST'])
@login_required
@admin_required
def toggle_activa(id):
    unidad = Unidad.query.get_or_404(id)
    
    unidad.activa = not unidad.activa
    db.session.commit()
    
    estado = 'activada' if unidad.activa else 'desactivada'
    flash(f'Unidad {unidad.nombre} {estado}', 'success')
    return redirect(url_for('unidades.lista'))

@bp.route('/<int:id>/eliminar', methods=['POST'])
@login_required
@admin_required
def eliminar(id):
    unidad = Unidad.query.get_or_404(id)
    
    # Verificar si tiene usuarios asignados
    if unidad.usuarios.count() > 0:
        flash(f'No se puede eliminar. La unidad tiene {unidad.usuarios.count()} usuarios asignados.', 'error')
        return redirect(url_for('unidades.lista'))
    
    nombre = unidad.nombre
    db.session.delete(unidad)
    db.session.commit()
    
    flash(f'Unidad {nombre} eliminada', 'success')
    return redirect(url_for('unidades.lista'))
