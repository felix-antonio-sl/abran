from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Compromiso, HistorialCompromiso, Usuario
from app.forms import CompromisoForm, ActualizarCompromisoForm
from datetime import datetime

bp = Blueprint('compromisos', __name__, url_prefix='/compromisos')

@bp.route('/')
@login_required
def lista():
    page = request.args.get('page', 1, type=int)
    estado = request.args.get('estado', 'todos')
    prioridad = request.args.get('prioridad', 'todas')
    responsable = request.args.get('responsable', 'todos')
    
    query = Compromiso.query
    
    # Filtros
    if estado != 'todos':
        query = query.filter_by(estado=estado)
    
    if prioridad != 'todas':
        query = query.filter_by(prioridad=prioridad)
    
    if responsable == 'mis':
        query = query.filter_by(responsable_id=current_user.id)
    elif responsable != 'todos':
        query = query.filter_by(responsable_id=int(responsable))
    
    compromisos = query.order_by(Compromiso.fecha_limite.asc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    # Para los filtros
    usuarios = Usuario.query.filter_by(activo=True).order_by(Usuario.nombre).all()
    
    return render_template('compromisos/lista.html', 
                         compromisos=compromisos,
                         usuarios=usuarios,
                         estado_actual=estado,
                         prioridad_actual=prioridad,
                         responsable_actual=responsable)

@bp.route('/<int:id>')
@login_required
def detalle(id):
    compromiso = Compromiso.query.get_or_404(id)
    return render_template('compromisos/detalle.html', compromiso=compromiso)

@bp.route('/<int:id>/editar', methods=['GET', 'POST'])
@login_required
def editar(id):
    compromiso = Compromiso.query.get_or_404(id)
    
    # Solo admin o jefe pueden editar
    if not (current_user.es_admin() or current_user.es_jefe()):
        flash('No tiene permisos para editar compromisos', 'error')
        return redirect(url_for('compromisos.detalle', id=id))
    
    form = CompromisoForm(obj=compromiso)
    form.responsable_id.choices = [(u.id, f"{u.nombre} - {u.division}") 
                                    for u in Usuario.query.filter_by(activo=True).order_by(Usuario.nombre).all()]
    
    if form.validate_on_submit():
        compromiso.descripcion = form.descripcion.data
        compromiso.responsable_id = form.responsable_id.data
        compromiso.prioridad = form.prioridad.data
        compromiso.fecha_limite = form.fecha_limite.data
        compromiso.observaciones = form.observaciones.data
        
        # Registrar en historial
        historial = HistorialCompromiso(
            compromiso_id=id,
            usuario_id=current_user.id,
            accion='actualizado',
            comentario='Compromiso editado'
        )
        db.session.add(historial)
        db.session.commit()
        
        flash('Compromiso actualizado', 'success')
        return redirect(url_for('compromisos.detalle', id=id))
    
    return render_template('compromisos/form.html', form=form, compromiso=compromiso)

@bp.route('/<int:id>/actualizar', methods=['GET', 'POST'])
@login_required
def actualizar(id):
    compromiso = Compromiso.query.get_or_404(id)
    
    # Solo el responsable puede actualizar su progreso
    if compromiso.responsable_id != current_user.id:
        flash('Solo el responsable puede actualizar el progreso', 'error')
        return redirect(url_for('compromisos.detalle', id=id))
    
    form = ActualizarCompromisoForm(obj=compromiso)
    
    if form.validate_on_submit():
        estado_anterior = compromiso.estado
        compromiso.estado = form.estado.data
        
        comentario = form.comentario.data
        
        if form.estado.data == 'completado' and estado_anterior != 'completado':
            compromiso.completado_en = datetime.utcnow()
        
        # Registrar en historial
        historial = HistorialCompromiso(
            compromiso_id=id,
            usuario_id=current_user.id,
            accion='cambio_estado',
            estado_anterior=estado_anterior,
            estado_nuevo=compromiso.estado,
            comentario=comentario
        )
        db.session.add(historial)
        db.session.commit()
        
        flash('Progreso actualizado', 'success')
        return redirect(url_for('compromisos.detalle', id=id))
    
    return render_template('compromisos/actualizar.html', form=form, compromiso=compromiso)

@bp.route('/<int:id>/verificar', methods=['POST'])
@login_required
def verificar(id):
    if not compromiso.puede_verificar(current_user):
        flash('No tiene permisos para verificar compromisos', 'error')
        return redirect(url_for('compromisos.detalle', id=id))
    
    compromiso = Compromiso.query.get_or_404(id)
    
    if compromiso.estado != 'completado':
        flash('El compromiso debe estar completado para verificarlo', 'error')
        return redirect(url_for('compromisos.detalle', id=id))
    
    compromiso.estado = 'verificado'
    compromiso.verificado_por_id = current_user.id
    compromiso.verificado_en = datetime.utcnow()
    
    # Registrar en historial
    historial = HistorialCompromiso(
        compromiso_id=id,
        usuario_id=current_user.id,
        accion='verificado',
        estado_anterior='completado',
        estado_nuevo='verificado',
        comentario='Compromiso verificado por jefe/administrador'
    )
    db.session.add(historial)
    db.session.commit()
    
    flash('Compromiso verificado exitosamente', 'success')
    return redirect(url_for('compromisos.detalle', id=id))

@bp.route('/<int:id>/rechazar', methods=['POST'])
@login_required
def rechazar(id):
    compromiso = Compromiso.query.get_or_404(id)
    
    if not compromiso.puede_verificar(current_user):
        flash('No tiene permisos para rechazar compromisos', 'error')
        return redirect(url_for('compromisos.detalle', id=id))
    
    if compromiso.estado != 'completado':
        flash('Solo se pueden rechazar compromisos completados', 'error')
        return redirect(url_for('compromisos.detalle', id=id))
    
    comentario = request.form.get('comentario', '')
    
    compromiso.estado = 'en_progreso'
    
    # Registrar en historial
    historial = HistorialCompromiso(
        compromiso_id=id,
        usuario_id=current_user.id,
        accion='rechazado',
        estado_anterior='completado',
        estado_nuevo='en_progreso',
        comentario=comentario or 'Compromiso rechazado - requiere más trabajo'
    )
    db.session.add(historial)
    db.session.commit()
    
    flash('Compromiso rechazado. Se notificó al responsable.', 'warning')
    return redirect(url_for('compromisos.detalle', id=id))
