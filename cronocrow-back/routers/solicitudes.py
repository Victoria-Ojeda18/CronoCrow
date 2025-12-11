from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Usuario, Solicitud
from schemas import SolicitudCreate, SolicitudResponse, SolicitudUpdate
from auth import get_current_user
from crud import create_solicitud, get_solicitudes, get_solicitudes_by_empleado, update_solicitud, get_solicitudes_pendientes

router = APIRouter()

@router.get("/", response_model=list[SolicitudResponse])
def read_solicitudes(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    if current_user.rol == "empleado":
        solicitudes = get_solicitudes_by_empleado(db, current_user.id)
    else:
        solicitudes = get_solicitudes(db, skip=skip, limit=limit)
    return solicitudes

@router.get("/pendientes", response_model=list[SolicitudResponse])
def read_solicitudes_pendientes(db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    if current_user.rol != "empleador":
        raise HTTPException(status_code=403, detail="Not enough permissions")
    solicitudes = get_solicitudes_pendientes(db, current_user.id)
    return solicitudes

@router.post("/", response_model=SolicitudResponse)
def create_solicitud_endpoint(solicitud: SolicitudCreate, db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    if current_user.rol == "empleado" and solicitud.empleado_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    return create_solicitud(db, solicitud)

@router.put("/{solicitud_id}", response_model=SolicitudResponse)
def update_solicitud_endpoint(solicitud_id: int, solicitud: SolicitudUpdate, db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    if current_user.rol != "empleador":
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    db_solicitud = update_solicitud(db, solicitud_id, solicitud.dict())
    if db_solicitud is None:
        raise HTTPException(status_code=404, detail="Solicitud not found")
    
    # Crear notificación para el empleado
    from crud import create_notificacion
    from schemas import NotificacionCreate
    
    if solicitud.estado == "aprobada":
        mensaje = f"Tu solicitud de {db_solicitud.tipo} ha sido aprobada"
    elif solicitud.estado == "rechazada":
        mensaje = f"Tu solicitud de {db_solicitud.tipo} ha sido rechazada"
    else:
        mensaje = f"Tu solicitud de {db_solicitud.tipo} ha sido actualizada"
    
    notificacion = NotificacionCreate(
        usuario_id=db_solicitud.empleado_id,
        mensaje=mensaje
    )
    create_notificacion(db, notificacion)
    
    return db_solicitud

@router.delete("/{solicitud_id}")
def delete_solicitud_endpoint(solicitud_id: int, db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    db_solicitud = db.query(Solicitud).filter(Solicitud.id == solicitud_id).first()
    if db_solicitud is None:
        raise HTTPException(status_code=404, detail="Solicitud not found")
    
    if current_user.rol == "empleado" and db_solicitud.empleado_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    db.delete(db_solicitud)
    db.commit()
    return {"message": "Solicitud deleted successfully"}
