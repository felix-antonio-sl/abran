from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import Reunion, Compromiso
from datetime import datetime, timedelta
from sqlalchemy import or_

bp = Blueprint('main', __name__)

@bp.route('/')
@login_required
def index():
    # Próxima reunión
    proxima_reunion = Reunion.query.filter(
        Reunion.fecha_programada >= datetime.utcnow()
    ).order_by(Reunion.fecha_programada).first()
    
    # Compromisos del usuario
    mis_compromisos = Compromiso.query.filter_by(
        responsable_id=current_user.id
    ).filter(
        Compromiso.estado.in_(['pendiente', 'en_progreso'])
    ).order_by(Compromiso.fecha_limite.asc()).all()
    
    # Compromisos vencidos (si es jefe o admin)
    compromisos_vencidos = []
    if current_user.es_jefe() or current_user.es_admin():
        fecha_hoy = datetime.utcnow().date()
        compromisos_vencidos = Compromiso.query.filter(
            Compromiso.fecha_limite < fecha_hoy,
            Compromiso.estado.in_(['pendiente', 'en_progreso'])
        ).all()
    
    # Compromisos pendientes de verificación (para jefes/admin)
    compromisos_verificar = []
    if current_user.es_jefe() or current_user.es_admin():
        compromisos_verificar = Compromiso.query.filter_by(
            estado='completado'
        ).order_by(Compromiso.completado_en.desc()).limit(10).all()
    
    # Estadísticas
    total_compromisos = Compromiso.query.count()
    compromisos_completados = Compromiso.query.filter_by(estado='verificado').count()
    compromisos_pendientes = Compromiso.query.filter(
        Compromiso.estado.in_(['pendiente', 'en_progreso'])
    ).count()
    
    return render_template('main/dashboard.html',
                         proxima_reunion=proxima_reunion,
                         mis_compromisos=mis_compromisos,
                         compromisos_vencidos=compromisos_vencidos,
                         compromisos_verificar=compromisos_verificar,
                         total_compromisos=total_compromisos,
                         compromisos_completados=compromisos_completados,
                         compromisos_pendientes=compromisos_pendientes)
