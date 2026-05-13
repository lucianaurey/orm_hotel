from flask import Flask, render_template, jsonify, request
from sqlalchemy import extract, distinct, func

from config import Session
from clase import (
    Reserva,
    Cliente,
    Pago,
    Habitacion,
    DetalleReserva
)
from models import (
    VwReservasPorCliente,
    VwIngresosMensuales,
    VwHabitacionesMasUtilizadas,
    VwOcupacionHabitaciones
)

app = Flask(__name__)


def get_session():
    return Session()


# =====================================================
# PÁGINA PRINCIPAL
# =====================================================

@app.route('/')
def index():

    session = get_session()

    try:
        anios = sorted([
            int(r[0]) for r in session.query(
                distinct(extract('year', Reserva.fecha_reserva))
            ).all()
        ])

        clientes = session.query(Cliente).order_by(
            Cliente.apellido_paterno
        ).all()

        meses = list(range(1, 13))

        return render_template(
            'index.html',
            anios=anios,
            meses=meses,
            clientes=clientes
        )

    finally:
        session.close()


# =====================================================
# API: RESERVAS
# =====================================================

@app.route('/api/reservas', methods=['GET'])
def api_reservas():

    session = get_session()

    try:
        anio    = request.args.get('anio')
        mes     = request.args.get('mes')
        cliente = request.args.get('cliente')

        query = session.query(
            Reserva.id_reserva,
            Cliente.nombres,
            Cliente.apellido_paterno,
            Reserva.fecha_reserva,
            Reserva.estado_reserva,
            Reserva.cantidad_personas,
            func.coalesce(func.sum(Pago.monto), 0).label('total_pagado')
        ).join(
            Cliente, Reserva.id_cliente == Cliente.id_cliente
        ).outerjoin(
            Pago, Reserva.id_reserva == Pago.id_reserva
        ).group_by(
            Reserva.id_reserva,
            Cliente.nombres,
            Cliente.apellido_paterno,
            Reserva.fecha_reserva,
            Reserva.estado_reserva,
            Reserva.cantidad_personas
        )

        if anio and anio != 'Todos':
            query = query.filter(
                extract('year', Reserva.fecha_reserva) == int(anio)
            )
        if mes and mes != 'Todos':
            query = query.filter(
                extract('month', Reserva.fecha_reserva) == int(mes)
            )
        if cliente and cliente != 'Todos':
            query = query.filter(
                Reserva.id_cliente == int(cliente)
            )

        results = query.all()

        data = [
            {
                'idReserva':        r.id_reserva,
                'cliente':          f'{r.nombres} {r.apellido_paterno}',
                'fechaReserva':     r.fecha_reserva.strftime('%Y-%m-%d'),
                'anio':             r.fecha_reserva.year,
                'mes':              r.fecha_reserva.month,
                'estado':           r.estado_reserva,
                'cantidadPersonas': r.cantidad_personas,
                'totalPagado':      float(r.total_pagado)
            }
            for r in results
        ]

        return jsonify(data)

    finally:
        session.close()


# =====================================================
# API: INGRESOS MENSUALES
# =====================================================

@app.route('/api/ingresos', methods=['GET'])
def api_ingresos():

    session = get_session()

    try:
        anio = request.args.get('anio')
        mes  = request.args.get('mes')

        query = session.query(VwIngresosMensuales).order_by(
            VwIngresosMensuales.anio,
            VwIngresosMensuales.mes
        )

        if anio and anio != 'Todos':
            query = query.filter(VwIngresosMensuales.anio == int(anio))
        if mes and mes != 'Todos':
            query = query.filter(VwIngresosMensuales.mes == int(mes))

        NOMBRES_MES = [
            '', 'Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun',
            'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic'
        ]

        data = [
            {
                'periodo':       f"{NOMBRES_MES[r.mes]} {r.anio}",
                'anio':          r.anio,
                'mes':           r.mes,
                'totalIngresos': float(r.total_ingresos)
            }
            for r in query.all()
        ]

        return jsonify(data)

    finally:
        session.close()


# =====================================================
# API: HABITACIONES MÁS UTILIZADAS
# =====================================================

@app.route('/api/habitaciones', methods=['GET'])
def api_habitaciones():

    session = get_session()

    try:
        anio = request.args.get('anio')
        mes  = request.args.get('mes')

        query = session.query(
            Habitacion.numero_habitacion,
            func.count(DetalleReserva.id_detalle_reserva).label('cantidad')
        ).join(
            DetalleReserva,
            Habitacion.id_habitacion == DetalleReserva.id_habitacion
        ).join(
            Reserva,
            DetalleReserva.id_reserva == Reserva.id_reserva
        ).group_by(
            Habitacion.numero_habitacion
        )

        if anio and anio != 'Todos':
            query = query.filter(
                extract('year', Reserva.fecha_reserva) == int(anio)
            )
        if mes and mes != 'Todos':
            query = query.filter(
                extract('month', Reserva.fecha_reserva) == int(mes)
            )

        query = query.order_by(func.count(
            DetalleReserva.id_detalle_reserva).desc()
        )

        data = [
            {'habitacion': r.numero_habitacion, 'cantidad': r.cantidad}
            for r in query.all()
        ]

        return jsonify(data)

    finally:
        session.close()


# =====================================================
# API: CLIENTES FRECUENTES
# =====================================================

@app.route('/api/clientes-frecuentes', methods=['GET'])
def api_clientes_frecuentes():

    session = get_session()

    try:
        anio = request.args.get('anio')
        mes  = request.args.get('mes')

        # Con filtros: consulta directa sobre reservas
        query = session.query(
            Cliente.nombres,
            Cliente.apellido_paterno,
            func.count(Reserva.id_reserva).label('cantidad_reservas')
        ).join(
            Reserva, Cliente.id_cliente == Reserva.id_cliente
        ).group_by(
            Cliente.nombres,
            Cliente.apellido_paterno
        )

        if anio and anio != 'Todos':
            query = query.filter(
                extract('year', Reserva.fecha_reserva) == int(anio)
            )
        if mes and mes != 'Todos':
            query = query.filter(
                extract('month', Reserva.fecha_reserva) == int(mes)
            )

        query = query.order_by(
            func.count(Reserva.id_reserva).desc()
        )

        data = [
            {
                'cliente':          f'{r.nombres} {r.apellido_paterno}',
                'cantidadReservas': r.cantidad_reservas
            }
            for r in query.all()
        ]

        return jsonify(data)

    finally:
        session.close()


# =====================================================
# API: OCUPACIÓN DE HABITACIONES
# =====================================================

@app.route('/api/ocupacion', methods=['GET'])
def api_ocupacion():

    session = get_session()

    try:
        anio = request.args.get('anio')
        mes  = request.args.get('mes')

        query = session.query(
            Habitacion.numero_habitacion,
            func.count(DetalleReserva.id_reserva).label('total_reservas'),
            func.coalesce(
                func.sum(DetalleReserva.cantidad_noches), 0
            ).label('total_noches_ocupadas')
        ).outerjoin(
            DetalleReserva,
            Habitacion.id_habitacion == DetalleReserva.id_habitacion
        ).outerjoin(
            Reserva,
            DetalleReserva.id_reserva == Reserva.id_reserva
        ).group_by(
            Habitacion.numero_habitacion
        )

        if anio and anio != 'Todos':
            query = query.filter(
                extract('year', Reserva.fecha_reserva) == int(anio)
            )
        if mes and mes != 'Todos':
            query = query.filter(
                extract('month', Reserva.fecha_reserva) == int(mes)
            )

        query = query.order_by(
            func.coalesce(func.sum(DetalleReserva.cantidad_noches), 0).desc()
        )

        data = [
            {
                'habitacion':          r.numero_habitacion,
                'totalReservas':       r.total_reservas,
                'totalNochesOcupadas': float(r.total_noches_ocupadas)
            }
            for r in query.all()
        ]

        return jsonify(data)

    finally:
        session.close()


if __name__ == '__main__':
    app.run(debug=True)