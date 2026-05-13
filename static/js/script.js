// =====================================================
// ESTADO GLOBAL
// =====================================================

let tabla               = null;
let graficaReservas     = null;
let graficaClientes     = null;
let graficaHabitaciones = null;
let graficaOcupacion    = null;
let graficaIngresos     = null;

const PALETTE = {
    accent:      'rgba(200, 169, 110, 0.85)',
    accentBorder:'rgba(200, 169, 110, 1)',
    blue:        'rgba(91, 141, 238, 0.8)',
    green:       'rgba(76, 175, 130, 0.8)',
    pieColors: [
        '#c8a96e','#5b8dee','#4caf82','#e05c5c',
        '#9c6fe4','#e07c3c','#3cc8c8','#e0c83c'
    ]
};

Chart.defaults.color       = '#7a8099';
Chart.defaults.borderColor = '#252b3b';
Chart.defaults.font.family = "'DM Sans', sans-serif";


// =====================================================
// PUNTO DE ENTRADA: lee filtros y pasa a TODAS las funciones
// =====================================================

async function cargarDatos() {

    const anio    = document.getElementById('anio').value;
    const mes     = document.getElementById('mes').value;
    const cliente = document.getElementById('cliente').value;

    // Todas reciben los mismos filtros
    await Promise.all([
        cargarReservas(anio, mes, cliente),
        cargarIngresos(anio, mes),
        cargarClientesFrecuentes(anio, mes),
        cargarHabitaciones(anio, mes),
        cargarOcupacion(anio, mes)
    ]);
}


// =====================================================
// 1. TABLA + GRÁFICA: INGRESOS POR RESERVA
// =====================================================

async function cargarReservas(anio, mes, cliente) {

    const res  = await fetch(`/api/reservas?anio=${anio}&mes=${mes}&cliente=${cliente}`);
    const data = await res.json();

    renderTabla(data);
    renderGraficaReservas(data);
}

function renderTabla(data) {

    if (tabla) tabla.destroy();

    const tbody = document.querySelector('#tablaDatos tbody');
    tbody.innerHTML = '';

    const coloresEstado = {
        'Confirmada': '#4caf82',
        'Finalizada': '#5b8dee',
        'Cancelada':  '#e05c5c',
        'Pendiente':  '#c8a96e'
    };

    data.forEach(item => {
        const color = coloresEstado[item.estado] || '#7a8099';
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${item.idReserva}</td>
            <td>${item.anio}</td>
            <td>${item.mes}</td>
            <td>${item.cliente}</td>
            <td>${item.fechaReserva}</td>
            <td style="color:${color};font-weight:600">${item.estado}</td>
            <td>${item.cantidadPersonas}</td>
            <td>${item.totalPagado.toFixed(2)}</td>
        `;
        tbody.appendChild(tr);
    });

    tabla = new DataTable('#tablaDatos', {
        pageLength: 5,
        lengthMenu: [5, 10, 20, 50],
        language: {
            search:      'Buscar:',
            lengthMenu:  'Mostrar _MENU_ registros',
            info:        'Mostrando _START_ a _END_ de _TOTAL_ registros',
            infoEmpty:   'Sin registros',
            zeroRecords: 'No se encontraron resultados',
            paginate: { first:'«', last:'»', next:'›', previous:'‹' }
        }
    });
}

function renderGraficaReservas(data) {

    const labels   = data.map(item => `#${item.idReserva}`);
    const ingresos = data.map(item => item.totalPagado);
    const ctx      = document.getElementById('graficaReservas').getContext('2d');

    if (graficaReservas) graficaReservas.destroy();

    graficaReservas = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label: 'Total Pagado (Bs.)',
                data: ingresos,
                backgroundColor: PALETTE.accent,
                borderColor:     PALETTE.accentBorder,
                borderWidth: 1,
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { color: '#252b3b' }, ticks: { maxRotation: 45 } },
                y: { grid: { color: '#252b3b' }, beginAtZero: true }
            }
        }
    });
}


// =====================================================
// 2. GRÁFICA: INGRESOS MENSUALES
// =====================================================

async function cargarIngresos(anio, mes) {

    const res  = await fetch(`/api/ingresos?anio=${anio}&mes=${mes}`);
    const data = await res.json();

    const labels = data.map(item => item.periodo);
    const montos = data.map(item => item.totalIngresos);
    const ctx    = document.getElementById('graficaIngresos').getContext('2d');

    if (graficaIngresos) graficaIngresos.destroy();

    graficaIngresos = new Chart(ctx, {
        type: 'line',
        data: {
            labels,
            datasets: [{
                label: 'Ingresos (Bs.)',
                data: montos,
                borderColor:     PALETTE.accentBorder,
                backgroundColor: 'rgba(200,169,110,0.15)',
                borderWidth: 2,
                pointBackgroundColor: PALETTE.accentBorder,
                fill: true,
                tension: 0.3
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { color: '#252b3b' } },
                y: { grid: { color: '#252b3b' }, beginAtZero: true }
            }
        }
    });
}


// =====================================================
// 3. GRÁFICA: CLIENTES FRECUENTES
// =====================================================

async function cargarClientesFrecuentes(anio, mes) {

    const res  = await fetch(`/api/clientes-frecuentes?anio=${anio}&mes=${mes}`);
    const data = await res.json();

    const labels    = data.map(item => item.cliente);
    const cantidades = data.map(item => item.cantidadReservas);
    const ctx       = document.getElementById('graficaClientes').getContext('2d');

    if (graficaClientes) graficaClientes.destroy();

    graficaClientes = new Chart(ctx, {
        type: 'pie',
        data: {
            labels,
            datasets: [{
                label: 'Reservas',
                data: cantidades,
                backgroundColor: PALETTE.pieColors,
                borderColor:     '#14171f',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'right', labels: { boxWidth: 12, padding: 14 } }
            }
        }
    });
}


// =====================================================
// 4. GRÁFICA: HABITACIONES MÁS UTILIZADAS
// =====================================================

async function cargarHabitaciones(anio, mes) {

    const res  = await fetch(`/api/habitaciones?anio=${anio}&mes=${mes}`);
    const data = await res.json();

    const labels    = data.map(item => `Hab. ${item.habitacion}`);
    const cantidades = data.map(item => item.cantidad);
    const ctx       = document.getElementById('graficaHabitaciones').getContext('2d');

    if (graficaHabitaciones) graficaHabitaciones.destroy();

    graficaHabitaciones = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label: 'Veces usada',
                data: cantidades,
                backgroundColor: PALETTE.blue,
                borderColor:     'rgba(91,141,238,1)',
                borderWidth: 1,
                borderRadius: 4
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { color: '#252b3b' }, beginAtZero: true },
                y: { grid: { color: '#252b3b' } }
            }
        }
    });
}


// =====================================================
// 5. GRÁFICA: OCUPACIÓN DE HABITACIONES
// =====================================================

async function cargarOcupacion(anio, mes) {

    const res  = await fetch(`/api/ocupacion?anio=${anio}&mes=${mes}`);
    const data = await res.json();

    const labels = data.map(item => `Hab. ${item.habitacion}`);
    const noches = data.map(item => item.totalNochesOcupadas);
    const ctx    = document.getElementById('graficaOcupacion').getContext('2d');

    if (graficaOcupacion) graficaOcupacion.destroy();

    graficaOcupacion = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label: 'Noches ocupadas',
                data: noches,
                backgroundColor: PALETTE.green,
                borderColor:     'rgba(76,175,130,1)',
                borderWidth: 1,
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { color: '#252b3b' }, ticks: { maxRotation: 45 } },
                y: { grid: { color: '#252b3b' }, beginAtZero: true }
            }
        }
    });
}


// =====================================================
// EVENTOS
// =====================================================

document.getElementById('btnFiltrar')
    .addEventListener('click', cargarDatos);

window.addEventListener('load', cargarDatos);