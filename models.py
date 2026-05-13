from sqlalchemy import Column, Integer, String, Numeric
from config import Base


class VwReservasPorCliente(Base):
    __tablename__ = 'vw_reservas_por_cliente'

    id_cliente = Column(Integer, primary_key=True)
    nombres = Column(String)
    apellido_paterno = Column(String)
    apellido_materno = Column(String)
    cantidad_reservas = Column(Integer)


class VwIngresosMensuales(Base):
    __tablename__ = 'vw_ingresos_mensuales'

    anio = Column(Integer, primary_key=True)
    mes = Column(Integer, primary_key=True)
    total_ingresos = Column(Numeric)


class VwHabitacionesMasUtilizadas(Base):
    __tablename__ = 'vw_habitaciones_mas_utilizadas'

    id_habitacion = Column(Integer, primary_key=True)
    numero_habitacion = Column(String)
    cantidad_usos = Column(Integer)


class VwServiciosMasConsumidos(Base):
    __tablename__ = 'vw_servicios_mas_consumidos'

    id_servicio = Column(Integer, primary_key=True)
    nombre_servicio = Column(String)
    total_consumido = Column(Integer)
    ingresos_generados = Column(Numeric)


class VwOcupacionHabitaciones(Base):
    __tablename__ = 'vw_ocupacion_habitaciones'

    id_habitacion = Column(Integer, primary_key=True)
    numero_habitacion = Column(String)
    total_reservas = Column(Integer)
    total_noches_ocupadas = Column(Integer)