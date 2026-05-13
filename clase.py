from datetime import date
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Date, Numeric, ForeignKey
from sqlalchemy.orm import relationship

from config import Base


# =====================================================
# CLIENTES
# =====================================================

class Cliente(Base):
    __tablename__ = 'clientes'

    id_cliente = Column(Integer, primary_key=True)
    nombres = Column(String(60), nullable=False)
    apellido_paterno = Column(String(60), nullable=False)
    apellido_materno = Column(String(60), nullable=False)
    ci_pasaporte = Column(String(20), nullable=False, unique=True)
    telefono = Column(String(20))
    correo = Column(String(120), unique=True)
    nacionalidad = Column(String(40), nullable=False)
    ciudad_residencia = Column(String(60))
    direccion = Column(String(160))
    fecha_registro = Column(Date, nullable=False)

    reservas = relationship("Reserva", back_populates="cliente")

    def __repr__(self):
        return f"Cliente(id={self.id_cliente}, nombre='{self.nombres}')"


# =====================================================
# TIPOS HABITACION
# =====================================================

class TipoHabitacion(Base):
    __tablename__ = 'tipos_habitacion'

    id_tipo_habitacion = Column(Integer, primary_key=True)
    nombre_tipo = Column(String(50), nullable=False, unique=True)
    descripcion = Column(String(200))
    capacidad = Column(Integer, nullable=False)
    precio_base = Column(Numeric(10, 2), nullable=False)

    habitaciones = relationship("Habitacion", back_populates="tipo_habitacion")

    def __repr__(self):
        return f"TipoHabitacion(id={self.id_tipo_habitacion}, tipo='{self.nombre_tipo}')"


# =====================================================
# HABITACIONES
# =====================================================

class Habitacion(Base):
    __tablename__ = 'habitaciones'

    id_habitacion = Column(Integer, primary_key=True)
    numero_habitacion = Column(String(10), nullable=False, unique=True)
    piso = Column(Integer, nullable=False)
    estado = Column(String(20), nullable=False)

    id_tipo_habitacion = Column(
        Integer,
        ForeignKey('tipos_habitacion.id_tipo_habitacion'),
        nullable=False
    )

    descripcion = Column(String(200))

    tipo_habitacion = relationship(
        "TipoHabitacion",
        back_populates="habitaciones"
    )

    detalles_reserva = relationship(
        "DetalleReserva",
        back_populates="habitacion"
    )

    ESTADOS_VALIDOS = {
        "Disponible",
        "Ocupada",
        "Mantenimiento",
        "Limpieza"
    }

    def __repr__(self):
        return (
            f"Habitacion(id={self.id_habitacion}, "
            f"numero='{self.numero_habitacion}', estado='{self.estado}')"
        )


# =====================================================
# EMPLEADOS
# =====================================================

class Empleado(Base):
    __tablename__ = 'empleados'

    id_empleado = Column(Integer, primary_key=True)
    nombres = Column(String(60), nullable=False)
    apellido_paterno = Column(String(60), nullable=False)
    apellido_materno = Column(String(60), nullable=False)
    cargo = Column(String(60), nullable=False)
    fecha_contratacion = Column(Date, nullable=False)
    salario = Column(Numeric(10, 2), nullable=False)
    estado = Column(String(20), nullable=False)
    telefono = Column(String(20))
    correo = Column(String(120), unique=True)

    reservas = relationship("Reserva", back_populates="empleado")

    ESTADOS_VALIDOS = {"Activo", "Vacaciones", "Inactivo"}

    def __repr__(self):
        return f"Empleado(id={self.id_empleado}, nombre='{self.nombres}')"


# =====================================================
# RESERVAS
# =====================================================

class Reserva(Base):
    __tablename__ = 'reservas'

    id_reserva = Column(Integer, primary_key=True)

    id_cliente = Column(
        Integer,
        ForeignKey('clientes.id_cliente'),
        nullable=False
    )

    fecha_reserva = Column(Date, nullable=False)
    fecha_entrada = Column(Date, nullable=False)
    fecha_salida = Column(Date, nullable=False)
    estado_reserva = Column(String(20), nullable=False)
    cantidad_personas = Column(Integer, nullable=False)

    id_empleado = Column(
        Integer,
        ForeignKey('empleados.id_empleado'),
        nullable=False
    )

    canal_reserva = Column(String(30), nullable=False)
    observaciones = Column(String(200))

    cliente = relationship("Cliente", back_populates="reservas")
    empleado = relationship("Empleado", back_populates="reservas")

    detalles = relationship(
        "DetalleReserva",
        back_populates="reserva",
        cascade="all, delete"
    )

    pagos = relationship(
        "Pago",
        back_populates="reserva",
        cascade="all, delete"
    )

    consumos = relationship(
        "ConsumoServicio",
        back_populates="reserva",
        cascade="all, delete"
    )

    ESTADOS_VALIDOS = {
        "Confirmada",
        "Finalizada",
        "Cancelada",
        "Pendiente"
    }

    def __repr__(self):
        return f"Reserva(id={self.id_reserva}, estado='{self.estado_reserva}')"


# =====================================================
# DETALLE RESERVA
# =====================================================

class DetalleReserva(Base):
    __tablename__ = 'detalle_reserva'

    id_detalle_reserva = Column(Integer, primary_key=True)

    id_reserva = Column(
        Integer,
        ForeignKey('reservas.id_reserva'),
        nullable=False
    )

    id_habitacion = Column(
        Integer,
        ForeignKey('habitaciones.id_habitacion'),
        nullable=False
    )

    precio_noche = Column(Numeric(10, 2), nullable=False)
    cantidad_noches = Column(Integer, nullable=False)
    subtotal = Column(Numeric(12, 2), nullable=False)

    reserva = relationship("Reserva", back_populates="detalles")

    habitacion = relationship(
        "Habitacion",
        back_populates="detalles_reserva"
    )

    def __repr__(self):
        return (
            f"DetalleReserva(id={self.id_detalle_reserva}, "
            f"habitacion={self.id_habitacion})"
        )


# =====================================================
# PAGOS
# =====================================================

class Pago(Base):
    __tablename__ = 'pagos'

    id_pago = Column(Integer, primary_key=True)

    id_reserva = Column(
        Integer,
        ForeignKey('reservas.id_reserva'),
        nullable=False
    )

    fecha_pago = Column(Date, nullable=False)
    monto = Column(Numeric(12, 2), nullable=False)
    metodo_pago = Column(String(30), nullable=False)
    estado_pago = Column(String(20), nullable=False)
    referencia = Column(String(30), unique=True)

    reserva = relationship("Reserva", back_populates="pagos")

    METODOS_VALIDOS = {
        "Efectivo",
        "Tarjeta",
        "Transferencia",
        "QR"
    }

    ESTADOS_VALIDOS = {
        "Pagado",
        "Parcial",
        "Pendiente",
        "Anulado",
        "Reembolsado"
    }

    def __repr__(self):
        return f"Pago(id={self.id_pago}, monto={self.monto})"


# =====================================================
# SERVICIOS
# =====================================================

class Servicio(Base):
    __tablename__ = 'servicios'

    id_servicio = Column(Integer, primary_key=True)
    nombre_servicio = Column(String(80), nullable=False, unique=True)
    descripcion = Column(String(200))
    precio_unitario = Column(Numeric(10, 2), nullable=False)
    estado = Column(String(20), nullable=False)

    consumos = relationship(
        "ConsumoServicio",
        back_populates="servicio"
    )

    ESTADOS_VALIDOS = {"Activo", "Inactivo"}

    def __repr__(self):
        return (
            f"Servicio(id={self.id_servicio}, "
            f"nombre='{self.nombre_servicio}')"
        )


# =====================================================
# CONSUMO SERVICIOS
# =====================================================

class ConsumoServicio(Base):
    __tablename__ = 'consumo_servicios'

    id_consumo = Column(Integer, primary_key=True)

    id_reserva = Column(
        Integer,
        ForeignKey('reservas.id_reserva'),
        nullable=False
    )

    id_servicio = Column(
        Integer,
        ForeignKey('servicios.id_servicio'),
        nullable=False
    )

    fecha_consumo = Column(Date, nullable=False)
    cantidad = Column(Integer, nullable=False)
    subtotal = Column(Numeric(12, 2), nullable=False)

    reserva = relationship("Reserva", back_populates="consumos")
    servicio = relationship("Servicio", back_populates="consumos")

    def __repr__(self):
        return (
            f"ConsumoServicio(id={self.id_consumo}, "
            f"servicio={self.id_servicio}, cantidad={self.cantidad})"
        )