from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Usuario, Asistencia
from schemas import AsistenciaCreate, AsistenciaResponse
from auth import get_current_user
from crud import create_asistencia, get_asistencias, get_asistencias_by_empleado, get_asistencia_hoy

router = APIRouter()

@router.get("/", response_model=list[AsistenciaResponse])
def read_asistencias(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    if current_user.rol == "empleado":
        asistencias = get_asistencias_by_empleado(db, current_user.id)
    else:
        asistencias = get_asistencias(db, skip=skip, limit=limit)
    return asistencias

@router.get("/hoy", response_model=AsistenciaResponse)
def read_asistencia_hoy(db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    if current_user.rol != "empleado":
        raise HTTPException(status_code=403, detail="Only employees can check today's attendance")
    
    asistencia = get_asistencia_hoy(db, current_user.id)
    if not asistencia:
        raise HTTPException(status_code=404, detail="No attendance record for today")
    return asistencia

@router.post("/", response_model=AsistenciaResponse)
def create_asistencia_endpoint(asistencia: AsistenciaCreate, db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    if current_user.rol == "empleado" and asistencia.empleado_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    return create_asistencia(db, asistencia)

@router.post("/registrar-entrada")
def registrar_entrada(db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    if current_user.rol != "empleado":
        raise HTTPException(status_code=403, detail="Only employees can register attendance")
    
    from datetime import datetime
    asistencia_data = AsistenciaCreate(
        empleado_id=current_user.id,
        fecha=datetime.now().date(),
        hora_entrada=datetime.now().time()
    )
    return create_asistencia(db, asistencia_data)

@router.post("/registrar-salida")
def registrar_salida(db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    if current_user.rol != "empleado":
        raise HTTPException(status_code=403, detail="Only employees can register attendance")
    
    from datetime import datetime
    asistencia_hoy = get_asistencia_hoy(db, current_user.id)
    if not asistencia_hoy:
        raise HTTPException(status_code=400, detail="No entry recorded for today")
    
    asistencia_hoy.hora_salida = datetime.now().time()
    db.commit()
    db.refresh(asistencia_hoy)
    return asistencia_hoy
