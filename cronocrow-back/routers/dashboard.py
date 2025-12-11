from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Usuario
from schemas import DashboardStats
from auth import get_current_user
from crud import get_dashboard_stats

router = APIRouter()

@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats_endpoint(db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    if current_user.rol != "empleador":
        raise HTTPException(status_code=403, detail="Solo los empleadores pueden ver el dashboard")
    
    stats = get_dashboard_stats(db, current_user.id)
    return stats

@router.get("/empleados/presentes-hoy")
def get_empleados_presentes_hoy(db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    if current_user.rol != "empleador":
        raise HTTPException(status_code=403, detail="Solo los empleadores pueden ver esta información")
    
    from datetime import date
    from crud import get_asistencias_por_fecha, get_empleados_by_empleador
    
    hoy = date.today()
    asistencias_hoy = get_asistencias_por_fecha(db, hoy)
    empleados_presentes = []
    
    for asistencia in asistencias_hoy:
        if asistencia.hora_entrada is not None:
            empleado = db.query(Usuario).filter(Usuario.id == asistencia.empleado_id).first()
            if empleado and empleado.empleador_id == current_user.id:
                empleados_presentes.append({
                    'empleado': empleado,
                    'hora_entrada': asistencia.hora_entrada,
                    'hora_salida': asistencia.hora_salida
                })
    
    return empleados_presentes

@router.get("/empleados/ausentes-hoy")
def get_empleados_ausentes_hoy(db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    if current_user.rol != "empleador":
        raise HTTPException(status_code=403, detail="Solo los empleadores pueden ver esta información")
    
    from datetime import date
    from crud import get_asistencias_por_fecha, get_empleados_by_empleador
    
    hoy = date.today()
    asistencias_hoy = get_asistencias_por_fecha(db, hoy)
    empleados = get_empleados_by_empleador(db, current_user.id)
    empleados_ausentes = []
    
    for empleado in empleados:
        asistencia_hoy = next((a for a in asistencias_hoy if a.empleado_id == empleado.id), None)
        if not asistencia_hoy or asistencia_hoy.hora_entrada is None:
            empleados_ausentes.append(empleado)
    
    return empleados_ausentes
