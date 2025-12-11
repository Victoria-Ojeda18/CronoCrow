from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Usuario, Notificacion
from schemas import NotificacionResponse
from auth import get_current_user
from crud import get_notificaciones_by_usuario, get_notificaciones_no_leidas, mark_notificacion_as_read

router = APIRouter()

@router.get("/", response_model=list[NotificacionResponse])
def read_notificaciones(db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    notificaciones = get_notificaciones_by_usuario(db, current_user.id)
    return notificaciones

@router.get("/no-leidas", response_model=list[NotificacionResponse])
def read_notificaciones_no_leidas(db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    notificaciones = get_notificaciones_no_leidas(db, current_user.id)
    return notificaciones

@router.put("/{notificacion_id}/leer")
def marcar_notificacion_leida(notificacion_id: int, db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    notificacion = mark_notificacion_as_read(db, notificacion_id)
    if notificacion is None:
        raise HTTPException(status_code=404, detail="Notificación not found")
    return {"message": "Notificación marcada como leída"}

@router.delete("/{notificacion_id}")
def delete_notificacion(notificacion_id: int, db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    notificacion = db.query(Notificacion).filter(Notificacion.id == notificacion_id).first()
    if notificacion is None:
        raise HTTPException(status_code=404, detail="Notificación not found")
    
    if notificacion.usuario_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    db.delete(notificacion)
    db.commit()
    return {"message": "Notificación eliminada"}
