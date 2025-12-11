from pydantic import BaseModel, EmailStr
from datetime import date, datetime
from typing import Optional
from enum import Enum

class RolUsuario(str, Enum):
    empleador = "empleador"
    empleado = "empleado"

class EstadoSolicitud(str, Enum):
    pendiente = "pendiente"
    aprobada = "aprobada"
    rechazada = "rechazada"

# USUARIO
class UsuarioBase(BaseModel):
    email: EmailStr
    nombre: str
    apellido: str
    telefono: Optional[str] = None
    fecha_nacimiento: Optional[date] = None
    categoria: Optional[str] = None
    experiencia_anios: Optional[int] = 0
    direccion: Optional[str] = None
    experiencia: Optional[str] = None

class UsuarioCreate(UsuarioBase):
    password: str
    rol: RolUsuario
    empleador_id: Optional[int] = None

class UsuarioResponse(UsuarioBase):
    id: int
    rol: RolUsuario
    empleador_id: Optional[int]
    faltas: int
    asistencias: int
    dias_libres_establecidos: Optional[str]
    creado_en: datetime

    class Config:
        from_attributes = True

# AUTH
class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

# ASISTENCIA
class AsistenciaBase(BaseModel):
    empleado_id: int
    fecha: date
    hora_entrada: Optional[datetime] = None
    hora_salida: Optional[datetime] = None

class AsistenciaCreate(AsistenciaBase):
    pass

class AsistenciaResponse(AsistenciaBase):
    id: int
    creado_en: datetime

    class Config:
        from_attributes = True

# SOLICITUD
class SolicitudBase(BaseModel):
    empleado_id: int
    tipo: str
    fecha_inicio: date
    fecha_fin: Optional[date] = None
    justificacion: Optional[str] = None

class SolicitudCreate(SolicitudBase):
    pass

class SolicitudResponse(SolicitudBase):
    id: int
    estado: EstadoSolicitud
    creado_en: datetime

    class Config:
        from_attributes = True

# NOTIFICACIÓN
class NotificacionBase(BaseModel):
    usuario_id: int
    mensaje: str

class NotificacionCreate(NotificacionBase):
    pass

class NotificacionResponse(NotificacionBase):
    id: int
    leido: bool
    creado_en: datetime

    class Config:
        from_attributes = True