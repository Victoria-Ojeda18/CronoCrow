from sqlalchemy import Column, Integer, String, Enum, Date, DateTime, Text, ForeignKey, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()

class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(100), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    rol = Column(Enum("empleador", "empleado", name="rol_usuario"), nullable=False)
    empleador_id = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True)
    nombre = Column(String(100), nullable=False)
    apellido = Column(String(100), nullable=False)
    telefono = Column(String(20), nullable=True)
    fecha_nacimiento = Column(Date, nullable=True)
    categoria = Column(String(100), nullable=True)
    experiencia_anios = Column(Integer, default=0)
    faltas = Column(Integer, default=0)
    asistencias = Column(Integer, default=0)
    dias_libres_establecidos = Column(Text, nullable=True)
    experiencia = Column(Text, nullable=True)
    direccion = Column(String(255), nullable=True)
    creado_en = Column(DateTime, default=func.now())

    # Auto-relación
    empleador = relationship("Usuario", remote_side=[id])

class Asistencia(Base):
    __tablename__ = "asistencias"

    id = Column(Integer, primary_key=True, autoincrement=True)
    empleado_id = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False)
    fecha = Column(Date, nullable=False)
    hora_entrada = Column(DateTime, nullable=True)
    hora_salida = Column(DateTime, nullable=True)
    creado_en = Column(DateTime, default=func.now())

class Solicitud(Base):
    __tablename__ = "solicitudes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    empleado_id = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False)
    tipo = Column(String(25), nullable=False)
    fecha_inicio = Column(Date, nullable=False)
    fecha_fin = Column(Date, nullable=True)
    estado = Column(Enum("pendiente", "aprobada", "rechazada", name="estado_solicitud"), default="pendiente")
    justificacion = Column(Text, nullable=True)
    creado_en = Column(DateTime, default=func.now())

class Notificacion(Base):
    __tablename__ = "notificaciones"

    id = Column(Integer, primary_key=True, autoincrement=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False)
    mensaje = Column(Text, nullable=False)
    leido = Column(Integer, default=0)  # 0 = False, 1 = True
    creado_en = Column(DateTime, default=func.now())