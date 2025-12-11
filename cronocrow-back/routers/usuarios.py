from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Usuario
from schemas import UsuarioResponse, UsuarioUpdate
from auth import get_current_user
from crud import get_usuarios, get_usuario, update_usuario, delete_usuario, get_empleados_by_empleador

router = APIRouter()

@router.get("/", response_model=list[UsuarioResponse])
def read_usuarios(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    if current_user.rol != "empleador":
        raise HTTPException(status_code=403, detail="Not enough permissions")
    usuarios = get_usuarios(db, skip=skip, limit=limit)
    return usuarios

@router.get("/empleados", response_model=list[UsuarioResponse])
def read_empleados(db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    if current_user.rol != "empleador":
        raise HTTPException(status_code=403, detail="Not enough permissions")
    empleados = get_empleados_by_empleador(db, current_user.id)
    return empleados

@router.get("/{usuario_id}", response_model=UsuarioResponse)
def read_usuario(usuario_id: int, db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    if current_user.rol != "empleador" and current_user.id != usuario_id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    db_usuario = get_usuario(db, usuario_id=usuario_id)
    if db_usuario is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_usuario

@router.put("/{usuario_id}", response_model=UsuarioResponse)
def update_usuario_endpoint(usuario_id: int, usuario: UsuarioUpdate, db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    if current_user.rol != "empleador" and current_user.id != usuario_id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    db_usuario = update_usuario(db, usuario_id, usuario.dict(exclude_unset=True))
    if db_usuario is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_usuario

@router.delete("/{usuario_id}")
def delete_usuario_endpoint(usuario_id: int, db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    if current_user.rol != "empleador":
        raise HTTPException(status_code=403, detail="Not enough permissions")
    db_usuario = delete_usuario(db, usuario_id)
    if db_usuario is None:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "User deleted successfully"}
