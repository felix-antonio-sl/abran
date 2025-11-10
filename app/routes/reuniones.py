from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, send_from_directory
from flask_login import login_required, current_user
from app import db
from app.models import Reunion, TemaAgenda, Compromiso, Usuario, NotaTemaAgenda, ArchivoTemaAgenda
from app.forms import ReunionForm, TemaAgendaForm, CompromisoForm, NotasReunionForm
from werkzeug.utils import secure_filename
from datetime import datetime
import os
import uuid

bp = Blueprint('reuniones', __name__, url_prefix='/reuniones')

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

@bp.route('/')
@login_required
def lista():
    page = request.args.get('page', 1, type=int)
    reuniones = Reunion.query.order_by(Reunion.fecha_programada.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    return render_template('reuniones/lista.html', reuniones=reuniones)

@bp.route('/nueva', methods=['GET', 'POST'])
@login_required
def nueva():
    form = ReunionForm()
    if form.validate_on_submit():
        reunion = Reunion(
            titulo=form.titulo.data,
            fecha_programada=form.fecha_programada.data,
            estado='borrador',
            creado_por_id=current_user.id
        )
        db.session.add(reunion)
        db.session.commit()
        flash('Reunión creada exitosamente', 'success')
        return redirect(url_for('reuniones.detalle', id=reunion.id))
    return render_template('reuniones/form.html', form=form, titulo='Nueva Reunión')

@bp.route('/<int:id>')
@login_required
def detalle(id):
    reunion = Reunion.query.get_or_404(id)
    return render_template('reuniones/detalle.html', reunion=reunion)

@bp.route('/<int:id>/editar', methods=['GET', 'POST'])
@login_required
def editar(id):
    reunion = Reunion.query.get_or_404(id)
    
    if reunion.estado != 'pre':
        flash('No se puede editar una reunión que ya comenzó o terminó', 'error')
        return redirect(url_for('reuniones.detalle', id=id))
    
    form = ReunionForm(obj=reunion)
    if form.validate_on_submit():
        reunion.titulo = form.titulo.data
        reunion.fecha_programada = form.fecha_programada.data
        db.session.commit()
        flash('Reunión actualizada', 'success')
        return redirect(url_for('reuniones.detalle', id=id))
    
    return render_template('reuniones/form.html', form=form, titulo='Editar Reunión', reunion=reunion)

@bp.route('/<int:id>/agenda/tema/nuevo', methods=['GET', 'POST'])
@login_required
def nuevo_tema(id):
    reunion = Reunion.query.get_or_404(id)
    
    if not reunion.puede_editar_agenda():
        flash('La agenda ya fue validada', 'error')
        return redirect(url_for('reuniones.detalle', id=id))
    
    form = TemaAgendaForm()
    if form.validate_on_submit():
        # Obtener el siguiente orden
        ultimo_tema = TemaAgenda.query.filter_by(reunion_id=id).order_by(TemaAgenda.orden.desc()).first()
        orden = (ultimo_tema.orden + 1) if ultimo_tema else 1
        
        tema = TemaAgenda(
            reunion_id=id,
            titulo=form.titulo.data,
            descripcion=form.descripcion.data,
            orden=orden,
            agregado_por_id=current_user.id
        )
        db.session.add(tema)
        db.session.commit()
        flash('Tema agregado a la agenda', 'success')
        return redirect(url_for('reuniones.detalle', id=id))
    
    return render_template('reuniones/tema_form.html', form=form, reunion=reunion)

@bp.route('/<int:reunion_id>/agenda/tema/<int:tema_id>/eliminar', methods=['POST'])
@login_required
def eliminar_tema(reunion_id, tema_id):
    reunion = Reunion.query.get_or_404(reunion_id)
    tema = TemaAgenda.query.get_or_404(tema_id)
    
    if not reunion.puede_editar_agenda():
        flash('La agenda ya fue validada', 'error')
        return redirect(url_for('reuniones.detalle', id=reunion_id))
    
    if tema.reunion_id != reunion_id:
        flash('Tema no pertenece a esta reunión', 'error')
        return redirect(url_for('reuniones.detalle', id=reunion_id))
    
    db.session.delete(tema)
    db.session.commit()
    flash('Tema eliminado', 'success')
    return redirect(url_for('reuniones.detalle', id=reunion_id))

@bp.route('/<int:id>/iniciar', methods=['POST'])
@login_required
def iniciar(id):
    if not current_user.es_admin():
        flash('Solo la administradora puede iniciar la reunión', 'error')
        return redirect(url_for('reuniones.detalle', id=id))
    
    reunion = Reunion.query.get_or_404(id)
    
    if reunion.estado != 'pre':
        flash('Esta reunión ya fue iniciada', 'error')
        return redirect(url_for('reuniones.detalle', id=id))
    
    reunion.estado = 'en_reunion'
    reunion.validada_por_id = current_user.id
    reunion.validada_en = datetime.utcnow()
    db.session.commit()
    
    flash('Reunión iniciada. Puedes registrar notas durante la sesión.', 'success')
    return redirect(url_for('reuniones.detalle', id=id))

@bp.route('/<int:id>/terminar', methods=['POST'])
@login_required
def terminar(id):
    if not current_user.es_admin():
        flash('Solo la administradora puede terminar la reunión', 'error')
        return redirect(url_for('reuniones.detalle', id=id))
    
    reunion = Reunion.query.get_or_404(id)
    
    if reunion.estado != 'en_reunion':
        flash('La reunión debe estar en curso para terminarla', 'error')
        return redirect(url_for('reuniones.detalle', id=id))
    
    reunion.estado = 'terminada'
    db.session.commit()
    
    flash('Reunión terminada. Ahora puedes agregar compromisos y subir el acta.', 'success')
    return redirect(url_for('reuniones.detalle', id=id))

@bp.route('/<int:id>/notas', methods=['GET', 'POST'])
@login_required
def editar_notas(id):
    reunion = Reunion.query.get_or_404(id)
    
    # Solo se pueden editar notas durante o después de la reunión
    if reunion.estado == 'pre':
        flash('Debes iniciar la reunión primero para registrar notas', 'error')
        return redirect(url_for('reuniones.detalle', id=id))
    
    form = NotasReunionForm(obj=reunion)
    
    if form.validate_on_submit():
        reunion.notas_reunion = form.notas_reunion.data
        db.session.commit()
        flash('Notas de la reunión guardadas', 'success')
        return redirect(url_for('reuniones.detalle', id=id))
    
    return render_template('reuniones/notas_form.html', form=form, reunion=reunion)

@bp.route('/<int:id>/acta/subir', methods=['POST'])
@login_required
def subir_acta(id):
    reunion = Reunion.query.get_or_404(id)
    
    if 'acta' not in request.files:
        flash('No se seleccionó ningún archivo', 'error')
        return redirect(url_for('reuniones.detalle', id=id))
    
    file = request.files['acta']
    if file.filename == '':
        flash('No se seleccionó ningún archivo', 'error')
        return redirect(url_for('reuniones.detalle', id=id))
    
    if file and allowed_file(file.filename):
        filename = secure_filename(f"acta_reunion_{id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{file.filename}")
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Eliminar acta anterior si existe
        if reunion.acta_archivo:
            old_path = os.path.join(current_app.config['UPLOAD_FOLDER'], reunion.acta_archivo)
            if os.path.exists(old_path):
                os.remove(old_path)
        
        reunion.acta_archivo = filename
        db.session.commit()
        flash('Acta subida exitosamente', 'success')
    else:
        flash('Tipo de archivo no permitido. Use PDF, DOC o DOCX', 'error')
    
    return redirect(url_for('reuniones.detalle', id=id))

@bp.route('/<int:id>/compromisos/nuevo', methods=['GET', 'POST'])
@login_required
def nuevo_compromiso(id):
    reunion = Reunion.query.get_or_404(id)
    
    if reunion.estado not in ['en_reunion', 'terminada']:
        flash('La reunión debe estar en curso o terminada para agregar compromisos', 'error')
        return redirect(url_for('reuniones.detalle', id=id))
    
    form = CompromisoForm()
    form.responsable_id.choices = [(u.id, f"{u.nombre} - {u.unidad.nombre if u.unidad else 'Sin unidad'}") 
                                    for u in Usuario.query.filter_by(activo=True).order_by(Usuario.nombre).all()]
    
    if form.validate_on_submit():
        compromiso = Compromiso(
            reunion_id=id,
            descripcion=form.descripcion.data,
            responsable_id=form.responsable_id.data,
            prioridad=form.prioridad.data,
            fecha_limite=form.fecha_limite.data,
            observaciones=form.observaciones.data
        )
        db.session.add(compromiso)
        db.session.commit()
        flash('Compromiso creado exitosamente', 'success')
        return redirect(url_for('reuniones.detalle', id=id))
    
    return render_template('reuniones/compromiso_form.html', form=form, reunion=reunion)


# ==================== NOTAS EN TEMAS ====================

@bp.route('/<int:reunion_id>/tema/<int:tema_id>/nota/nueva', methods=['POST'])
@login_required
def agregar_nota_tema(reunion_id, tema_id):
    reunion = Reunion.query.get_or_404(reunion_id)
    tema = TemaAgenda.query.get_or_404(tema_id)
    
    if tema.reunion_id != reunion_id:
        flash('Tema no pertenece a esta reunión', 'error')
        return redirect(url_for('reuniones.detalle', id=reunion_id))
    
    contenido = request.form.get('contenido')
    if not contenido or not contenido.strip():
        flash('La nota no puede estar vacía', 'error')
        return redirect(url_for('reuniones.detalle', id=reunion_id))
    
    nota = NotaTemaAgenda(
        tema_id=tema_id,
        usuario_id=current_user.id,
        contenido=contenido.strip()
    )
    
    db.session.add(nota)
    db.session.commit()
    
    flash('Nota agregada al tema', 'success')
    return redirect(url_for('reuniones.detalle', id=reunion_id))


@bp.route('/<int:reunion_id>/tema/<int:tema_id>/nota/<int:nota_id>/editar', methods=['POST'])
@login_required
def editar_nota_tema(reunion_id, tema_id, nota_id):
    nota = NotaTemaAgenda.query.get_or_404(nota_id)
    
    # Solo el autor puede editar su nota
    if nota.usuario_id != current_user.id:
        flash('Solo puedes editar tus propias notas', 'error')
        return redirect(url_for('reuniones.detalle', id=reunion_id))
    
    contenido = request.form.get('contenido')
    if not contenido or not contenido.strip():
        flash('La nota no puede estar vacía', 'error')
        return redirect(url_for('reuniones.detalle', id=reunion_id))
    
    nota.contenido = contenido.strip()
    nota.actualizado_en = datetime.utcnow()
    db.session.commit()
    
    flash('Nota actualizada', 'success')
    return redirect(url_for('reuniones.detalle', id=reunion_id))


@bp.route('/<int:reunion_id>/tema/<int:tema_id>/nota/<int:nota_id>/eliminar', methods=['POST'])
@login_required
def eliminar_nota_tema(reunion_id, tema_id, nota_id):
    nota = NotaTemaAgenda.query.get_or_404(nota_id)
    
    # Solo el autor o admin pueden eliminar
    if nota.usuario_id != current_user.id and not current_user.es_admin():
        flash('No tienes permisos para eliminar esta nota', 'error')
        return redirect(url_for('reuniones.detalle', id=reunion_id))
    
    db.session.delete(nota)
    db.session.commit()
    
    flash('Nota eliminada', 'success')
    return redirect(url_for('reuniones.detalle', id=reunion_id))


# ==================== ARCHIVOS EN TEMAS ====================

def allowed_file_tema(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS_TEMAS']


@bp.route('/<int:reunion_id>/tema/<int:tema_id>/archivo/subir', methods=['POST'])
@login_required
def subir_archivo_tema(reunion_id, tema_id):
    reunion = Reunion.query.get_or_404(reunion_id)
    tema = TemaAgenda.query.get_or_404(tema_id)
    
    if tema.reunion_id != reunion_id:
        flash('Tema no pertenece a esta reunión', 'error')
        return redirect(url_for('reuniones.detalle', id=reunion_id))
    
    if 'archivo' not in request.files:
        flash('No se seleccionó ningún archivo', 'error')
        return redirect(url_for('reuniones.detalle', id=reunion_id))
    
    file = request.files['archivo']
    if file.filename == '':
        flash('No se seleccionó ningún archivo', 'error')
        return redirect(url_for('reuniones.detalle', id=reunion_id))
    
    if file and allowed_file_tema(file.filename):
        nombre_original = secure_filename(file.filename)
        extension = nombre_original.rsplit('.', 1)[1].lower()
        nombre_unico = f"{uuid.uuid4()}.{extension}"
        
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER_TEMAS'], nombre_unico)
        file.save(filepath)
        
        # Obtener tamaño del archivo
        tamano = os.path.getsize(filepath)
        
        archivo = ArchivoTemaAgenda(
            tema_id=tema_id,
            usuario_id=current_user.id,
            nombre_original=nombre_original,
            nombre_archivo=nombre_unico,
            tamano=tamano,
            tipo_mime=file.content_type
        )
        
        db.session.add(archivo)
        db.session.commit()
        
        flash(f'Archivo "{nombre_original}" subido exitosamente', 'success')
    else:
        extensiones = ', '.join(current_app.config['ALLOWED_EXTENSIONS_TEMAS'])
        flash(f'Tipo de archivo no permitido. Use: {extensiones}', 'error')
    
    return redirect(url_for('reuniones.detalle', id=reunion_id))


@bp.route('/<int:reunion_id>/tema/<int:tema_id>/archivo/<int:archivo_id>/descargar')
@login_required
def descargar_archivo_tema(reunion_id, tema_id, archivo_id):
    archivo = ArchivoTemaAgenda.query.get_or_404(archivo_id)
    
    if archivo.tema_id != tema_id:
        flash('Archivo no pertenece a este tema', 'error')
        return redirect(url_for('reuniones.detalle', id=reunion_id))
    
    return send_from_directory(
        current_app.config['UPLOAD_FOLDER_TEMAS'],
        archivo.nombre_archivo,
        as_attachment=True,
        download_name=archivo.nombre_original
    )


@bp.route('/<int:reunion_id>/tema/<int:tema_id>/archivo/<int:archivo_id>/eliminar', methods=['POST'])
@login_required
def eliminar_archivo_tema(reunion_id, tema_id, archivo_id):
    archivo = ArchivoTemaAgenda.query.get_or_404(archivo_id)
    
    # Solo el autor o admin pueden eliminar
    if archivo.usuario_id != current_user.id and not current_user.es_admin():
        flash('No tienes permisos para eliminar este archivo', 'error')
        return redirect(url_for('reuniones.detalle', id=reunion_id))
    
    # Eliminar archivo físico
    try:
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER_TEMAS'], archivo.nombre_archivo)
        if os.path.exists(filepath):
            os.remove(filepath)
    except Exception as e:
        print(f"Error al eliminar archivo: {e}")
    
    nombre = archivo.nombre_original
    db.session.delete(archivo)
    db.session.commit()
    
    flash(f'Archivo "{nombre}" eliminado', 'success')
    return redirect(url_for('reuniones.detalle', id=reunion_id))
