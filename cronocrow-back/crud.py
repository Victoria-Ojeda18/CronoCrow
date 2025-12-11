from sqlalchemy.orm import Session
from models import Usuario, Asistencia, Solicitud, Notificacion
from schemas import UsuarioCreate, AsistenciaCreate, SolicitudCreate, NotificacionCreate
from auth import get_password_hash

# Usuario
def get_usuario_by_email(db: Session, email: str):
    return db.query(Usuario).filter(Usuario.email == email).first()

def create_usuario(db: Session, usuario: UsuarioCreate):
    hashed_password = get_password_hash(usuario.password)
    empleador_id = None
    if usuario.rol == "empleado":
        empleador_id = usuario.empleador_id

    db_usuario = Usuario(
        email=usuario.email,
        password_hash=hashed_password,
        rol=usuario.rol,
        empleador_id=empleador_id,
        nombre=usuario.nombre,
        apellido=usuario.apellido,
        telefono=usuario.telefono,
        fecha_nacimiento=usuario.fecha_nacimiento,
        categoria=usuario.categoria,
        experiencia_anios=usuario.experiencia_anios,
        direccion=usuario.direccion,
        experiencia=usuario.experiencia
    )
    db.add(db_usuario)
    db.commit()
    db.refresh(db_usuario)
    return db_usuario

# Asistencia
def create_asistencia(db: Session, asistencia: AsistenciaCreate):
    db_asistencia = Asistencia(**asistencia.dict())
    db.add(db_asistencia)
    db.commit()
    db.refresh(db_asistencia)
    return db_asistencia

# Solicitud
def create_solicitud(db: Session, solicitud: SolicitudCreate):
    db_solicitud = Solicitud(**solicitud.dict())
    db.add(db_solicitud)
    db.commit()
    db.refresh(db_solicitud)
    return db_solicitud

# Notificación
def create_notificacion(db: Session, notificacion: NotificacionCreate):
    db_notif = Notificacion(**notificacion.dict())
    db.add(db_notif)
    db.commit()
    db.refresh(db_notif)
    return db_notif