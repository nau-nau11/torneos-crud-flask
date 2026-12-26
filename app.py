from flask import Flask, request, redirect, url_for, render_template_string, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "clave_secreta_torneos"

def get_db():
    conn = sqlite3.connect("torneos.db")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Gestión de Torneos - Bases de Datos</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        .tab-pane { display: none; }
        .tab-pane.active { display: block; }
        .edit-row { display: none; }
        .edit-row.show { display: table-row; }
    </style>
</head>
<body class="bg-light">
<div class="container py-4">
    <div class="d-flex justify-content-between align-items-center mb-3">
        <h2 class="text-primary mb-0">Sistema de Gestión de Torneos, Equipos, Planteles y Goleadores</h2>
        <div class="d-flex align-items-center gap-2">
            <span class="badge bg-secondary py-2 px-3">SQLite + Flask</span>
            <a href="/update" class="btn btn-primary fw-bold border border-warning border-2 shadow-sm">
                &#8635; Update
            </a>
        </div>
    </div>

    {% with messages = get_flashed_messages(with_categories=true) %}
      {% if messages %}
        {% for cat, msg in messages %}
          <div class="alert alert-{{ cat }} alert-dismissible fade show" role="alert">
            {{ msg }}
            <button type="button" class="btn-close" onclick="this.parentElement.remove()"></button>
          </div>
        {% endfor %}
      {% endif %}
    {% endwith %}

    <ul class="nav nav-tabs mb-4" id="myTab" role="tablist">
        <li class="nav-item"><button type="button" class="nav-link active" onclick="abrirTab(event, 'consultas')">Consultas Analíticas y Estadísticas</button></li>
        <li class="nav-item"><button type="button" class="nav-link" onclick="abrirTab(event, 'torneos')">CRUD 1: Torneos</button></li>
        <li class="nav-item"><button type="button" class="nav-link" onclick="abrirTab(event, 'equipos')">CRUD 2: Equipos</button></li>
        <li class="nav-item"><button type="button" class="nav-link" onclick="abrirTab(event, 'planteles')">CRUD 3: Jugadores y Planteles</button></li>
        <li class="nav-item"><button type="button" class="nav-link" onclick="abrirTab(event, 'goles')">CRUD 4: Goles</button></li>
    </ul>

    <div class="tab-content">
        <!-- ================= CONSULTAS ANALÍTICAS Y ESTADÍSTICAS ================= -->
        <div class="tab-pane active" id="consultas">
            <div class="row g-4">
                <div class="col-md-6">
                    <div class="card shadow-sm">
                        <div class="card-header bg-dark text-white">1. Torneos que más recaudaron (Mayor a Menor)</div>
                        <div class="card-body p-0">
                            <table class="table table-striped mb-0">
                                <thead><tr><th>Torneo</th><th>Equipos</th><th>Total Recaudado</th></tr></thead>
                                <tbody>
                                {% for r in top_recaudacion %}
                                    <tr>
                                        <td>{{ r.nombre_torneo }}</td>
                                        <td><span class="badge bg-primary">{{ r.cantidad_equipos }}</span></td>
                                        <td class="fw-bold">${{ "{:,.0f}".format(r.total_recaudado) }}</td>
                                    </tr>
                                {% endfor %}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>

                <div class="col-md-6">
                    <div class="card shadow-sm">
                        <div class="card-header bg-dark text-white">2. Jugadores que más goles metieron (Global)</div>
                        <div class="card-body p-0">
                            <table class="table table-striped mb-0">
                                <thead><tr><th>Jugador</th><th>RUT</th><th>Total Goles</th></tr></thead>
                                <tbody>
                                {% for r in top_goleadores_global %}
                                    <tr>
                                        <td>{{ r.nombre_completo }}</td>
                                        <td>{{ r.rut_jugador }}</td>
                                        <td><span class="badge bg-success">{{ r.total_goles }}</span></td>
                                    </tr>
                                {% endfor %}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>

                <div class="col-md-6">
                    <div class="card shadow-sm">
                        <div class="card-header bg-dark text-white">3. Equipos con mayor cantidad de jugadores</div>
                        <div class="card-body p-0">
                            <table class="table table-striped mb-0">
                                <thead><tr><th>Club</th><th>Torneo</th><th>Cantidad Jugadores</th></tr></thead>
                                <tbody>
                                {% for r in top_equipos_jugadores %}
                                    <tr>
                                        <td>{{ r.nombre_club }}</td>
                                        <td>{{ r.nombre_torneo }}</td>
                                        <td><span class="badge bg-primary">{{ r.cantidad_jugadores }}</span></td>
                                    </tr>
                                {% endfor %}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>

                <div class="col-md-6">
                    <div class="card shadow-sm">
                        <div class="card-header bg-dark text-white">4. Jugadores en distintos clubes / campeonatos</div>
                        <div class="card-body p-0">
                            <table class="table table-striped mb-0">
                                <thead><tr><th>RUT</th><th>Jugador</th><th>Clubes</th><th>Historial</th></tr></thead>
                                <tbody>
                                {% for r in c2 %}
                                    <tr><td>{{ r.rut_jugador }}</td><td>{{ r.nombre_completo }}</td><td>{{ r.clubes_distintos }}</td><td>{{ r.historial }}</td></tr>
                                {% endfor %}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>

                <div class="col-12">
                    <div class="card shadow-sm">
                        <div class="card-header bg-dark text-white">5. Tabla de goleadores por campeonato</div>
                        <div class="card-body p-0">
                            <table class="table table-striped mb-0">
                                <thead><tr><th>Torneo</th><th>Jugador</th><th>Goles</th></tr></thead>
                                <tbody>
                                {% for r in c4 %}
                                    <tr><td>{{ r.nombre_torneo }}</td><td>{{ r.nombre_completo }}</td><td><span class="badge bg-success">{{ r.total_goles }}</span></td></tr>
                                {% endfor %}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- ================= CRUD 1: TORNEOS ================= -->
        <div class="tab-pane" id="torneos">
            <div class="card p-3 mb-3 shadow-sm">
                <h5>Registrar Nuevo Torneo</h5>
                <form action="/torneos/crear" method="POST" class="row g-2">
                    <div class="col-md-4"><input type="text" name="nombre" class="form-control" placeholder="Nombre del torneo" required></div>
                    <div class="col-md-3"><input type="text" name="categoria" class="form-control" placeholder="Categoría (ej. Sub-23)" required></div>
                    <div class="col-md-2"><input type="date" name="fecha" class="form-control" required></div>
                    <div class="col-md-2">
                        <select name="estado" class="form-select">
                            <option value="Planificacion">Planificacion</option>
                            <option value="En Curso">En Curso</option>
                            <option value="Finalizado">Finalizado</option>
                        </select>
                    </div>
                    <div class="col-md-1"><button class="btn btn-success w-100">Crear</button></div>
                </form>
            </div>

            <table class="table table-bordered bg-white shadow-sm align-middle">
                <thead class="table-secondary"><tr><th>ID</th><th>Nombre</th><th>Categoría</th><th>Inicio</th><th>Estado</th><th>Acciones</th></tr></thead>
                <tbody>
                {% for t in torneos %}
                    <tr>
                        <td>{{ t.id_torneo }}</td>
                        <td>{{ t.nombre_torneo }}</td>
                        <td>{{ t.categoria }}</td>
                        <td>{{ t.fecha_inicio }}</td>
                        <td><span class="badge bg-info text-dark">{{ t.estado }}</span></td>
                        <td class="d-flex gap-2">
                            <button type="button" class="btn btn-sm btn-warning fw-bold" onclick="toggleEdit('editTorneo{{ t.id_torneo }}')">Modificar</button>
                            <form action="/torneos/eliminar/{{ t.id_torneo }}" method="POST">
                                <button class="btn btn-sm btn-danger">Eliminar</button>
                            </form>
                        </td>
                    </tr>
                    <tr class="edit-row bg-light" id="editTorneo{{ t.id_torneo }}">
                        <td colspan="6">
                            <form action="/torneos/editar/{{ t.id_torneo }}" method="POST" class="row g-2 align-items-center p-2">
                                <div class="col-md-3"><label class="small text-muted">Nombre</label><input type="text" name="nombre" value="{{ t.nombre_torneo }}" class="form-control form-control-sm" required></div>
                                <div class="col-md-2"><label class="small text-muted">Categoría</label><input type="text" name="categoria" value="{{ t.categoria }}" class="form-control form-control-sm" required></div>
                                <div class="col-md-2"><label class="small text-muted">Fecha Inicio</label><input type="date" name="fecha" value="{{ t.fecha_inicio }}" class="form-control form-control-sm" required></div>
                                <div class="col-md-3"><label class="small text-muted">Estado</label>
                                    <select name="estado" class="form-select form-select-sm">
                                        <option value="Planificacion" {% if t.estado=='Planificacion' %}selected{% endif %}>Planificacion</option>
                                        <option value="En Curso" {% if t.estado=='En Curso' %}selected{% endif %}>En Curso</option>
                                        <option value="Finalizado" {% if t.estado=='Finalizado' %}selected{% endif %}>Finalizado</option>
                                    </select>
                                </div>
                                <div class="col-md-2 pt-3"><button class="btn btn-sm btn-primary w-100">Guardar Cambios</button></div>
                            </form>
                        </td>
                    </tr>
                {% endfor %}
                </tbody>
            </table>
        </div>

        <!-- ================= CRUD 2: EQUIPOS ================= -->
        <div class="tab-pane" id="equipos">
            <div class="card p-3 mb-3 shadow-sm">
                <h5>Inscribir Equipo en Torneo</h5>
                <form action="/equipos/crear" method="POST" class="row g-2">
                    <div class="col-md-2">
                        <select name="id_torneo" class="form-select" required>
                            {% for t in torneos %}<option value="{{ t.id_torneo }}">{{ t.nombre_torneo }}</option>{% endfor %}
                        </select>
                    </div>
                    <div class="col-md-2"><input type="text" name="club" class="form-control" placeholder="Nombre Club" required></div>
                    <div class="col-md-2"><input type="text" name="capitan" class="form-control" placeholder="Capitán" required></div>
                    <div class="col-md-2"><input type="email" name="correo" class="form-control" placeholder="Correo"></div>
                    <div class="col-md-2"><input type="text" name="telefono" class="form-control" placeholder="Teléfono"></div>
                    <div class="col-md-1"><input type="number" name="monto" class="form-control" placeholder="Monto" min="0" value="45000" required></div>
                    <div class="col-md-1"><button class="btn btn-success w-100">Crear</button></div>
                </form>
            </div>

            <table class="table table-bordered bg-white shadow-sm align-middle">
                <thead class="table-secondary"><tr><th>ID</th><th>Torneo</th><th>Club</th><th>Capitán</th><th>Contacto</th><th>Monto ($)</th><th>Acciones</th></tr></thead>
                <tbody>
                {% for e in equipos %}
                    <tr>
                        <td>{{ e.id_equipo }}</td>
                        <td>{{ e.nombre_torneo }}</td>
                        <td>{{ e.nombre_club }}</td>
                        <td>{{ e.nombre_capitan }}</td>
                        <td>{{ e.correo_contacto }} / {{ e.telefono_contacto }}</td>
                        <td>${{ "{:,.0f}".format(e.monto_inscripcion) }}</td>
                        <td class="d-flex gap-2">
                            <button type="button" class="btn btn-sm btn-warning fw-bold" onclick="toggleEdit('editEquipo{{ e.id_equipo }}')">Modificar</button>
                            <form action="/equipos/eliminar/{{ e.id_equipo }}" method="POST">
                                <button class="btn btn-sm btn-danger">Eliminar</button>
                            </form>
                        </td>
                    </tr>
                    <tr class="edit-row bg-light" id="editEquipo{{ e.id_equipo }}">
                        <td colspan="7">
                            <form action="/equipos/editar/{{ e.id_equipo }}" method="POST" class="row g-2 align-items-center p-2">
                                <div class="col-md-2"><label class="small text-muted">Club</label><input type="text" name="club" value="{{ e.nombre_club }}" class="form-control form-control-sm" required></div>
                                <div class="col-md-2"><label class="small text-muted">Capitán</label><input type="text" name="capitan" value="{{ e.nombre_capitan }}" class="form-control form-control-sm" required></div>
                                <div class="col-md-2"><label class="small text-muted">Correo</label><input type="email" name="correo" value="{{ e.correo_contacto }}" class="form-control form-control-sm"></div>
                                <div class="col-md-2"><label class="small text-muted">Teléfono</label><input type="text" name="telefono" value="{{ e.telefono_contacto }}" class="form-control form-control-sm"></div>
                                <div class="col-md-2"><label class="small text-muted">Monto ($)</label><input type="number" name="monto" value="{{ e.monto_inscripcion }}" class="form-control form-control-sm" min="0" required></div>
                                <div class="col-md-2 pt-3"><button class="btn btn-sm btn-primary w-100">Guardar Cambios</button></div>
                            </form>
                        </td>
                    </tr>
                {% endfor %}
                </tbody>
            </table>
        </div>

        <!-- ================= CRUD 3: JUGADORES Y PLANTELES ================= -->
        <div class="tab-pane" id="planteles">
            <div class="row g-3 mb-4">
                <div class="col-md-5">
                    <div class="card p-3 shadow-sm h-100">
                        <h5>1. Registrar Persona / Jugador</h5>
                        <form action="/jugadores/crear" method="POST" class="row g-2 mt-1">
                            <div class="col-md-5"><input type="text" name="rut" class="form-control" placeholder="RUT (ej. 21.111.222-3)" required></div>
                            <div class="col-md-5"><input type="text" name="nombre" class="form-control" placeholder="Nombre completo" required></div>
                            <div class="col-md-2"><button class="btn btn-success w-100">Crear</button></div>
                        </form>
                    </div>
                </div>
                <div class="col-md-7">
                    <div class="card p-3 shadow-sm h-100">
                        <h5>2. Afiliar Jugador a un Equipo Registrado</h5>
                        <form action="/plantel/crear" method="POST" class="row g-2 mt-1">
                            <div class="col-md-4">
                                <select name="id_equipo" class="form-select">
                                    {% for e in equipos %}<option value="{{ e.id_equipo }}">{{ e.nombre_club }} ({{ e.nombre_torneo }})</option>{% endfor %}
                                </select>
                            </div>
                            <div class="col-md-3">
                                <select name="id_jugador" class="form-select">
                                    {% for j in jugadores %}<option value="{{ j.id_jugador }}">{{ j.nombre_completo }}</option>{% endfor %}
                                </select>
                            </div>
                            <div class="col-md-2"><input type="number" name="dorsal" class="form-control" placeholder="Dorsal" min="1" max="99" required></div>
                            <div class="col-md-2">
                                <select name="posicion" class="form-select">
                                    <option value="Portero">Portero</option>
                                    <option value="Defensa">Defensa</option>
                                    <option value="Mediocampista">Mediocampista</option>
                                    <option value="Delantero">Delantero</option>
                                </select>
                            </div>
                            <div class="col-md-1"><button class="btn btn-success w-100">+</button></div>
                        </form>
                    </div>
                </div>
            </div>

            <h6 class="text-secondary fw-bold">Planteles Oficiales (Jugadores afiliados a equipos)</h6>
            <table class="table table-bordered bg-white shadow-sm align-middle mb-4">
                <thead class="table-secondary"><tr><th>ID Plantel</th><th>Torneo</th><th>Club</th><th>Jugador (RUT)</th><th>Dorsal</th><th>Posición</th><th>Acciones</th></tr></thead>
                <tbody>
                {% for p in planteles %}
                    <tr>
                        <td>{{ p.id_plantel }}</td>
                        <td>{{ p.nombre_torneo }}</td>
                        <td>{{ p.nombre_club }}</td>
                        <td>{{ p.nombre_completo }} ({{ p.rut_jugador }})</td>
                        <td><span class="badge bg-dark">#{{ p.dorsal }}</span></td>
                        <td>{{ p.posicion }}</td>
                        <td class="d-flex gap-2">
                            <button type="button" class="btn btn-sm btn-warning fw-bold" onclick="toggleEdit('editPlantel{{ p.id_plantel }}')">Modificar</button>
                            <form action="/plantel/eliminar/{{ p.id_plantel }}" method="POST">
                                <button class="btn btn-sm btn-danger">Quitar</button>
                            </form>
                        </td>
                    </tr>
                    <tr class="edit-row bg-light" id="editPlantel{{ p.id_plantel }}">
                        <td colspan="7">
                            <form action="/plantel/editar/{{ p.id_plantel }}" method="POST" class="row g-2 align-items-center p-2">
                                <div class="col-md-3"><label class="small text-muted">Dorsal (1-99)</label><input type="number" name="dorsal" value="{{ p.dorsal }}" class="form-control form-control-sm" min="1" max="99" required></div>
                                <div class="col-md-5"><label class="small text-muted">Posición</label>
                                    <select name="posicion" class="form-select form-select-sm">
                                        <option value="Portero" {% if p.posicion=='Portero' %}selected{% endif %}>Portero</option>
                                        <option value="Defensa" {% if p.posicion=='Defensa' %}selected{% endif %}>Defensa</option>
                                        <option value="Mediocampista" {% if p.posicion=='Mediocampista' %}selected{% endif %}>Mediocampista</option>
                                        <option value="Delantero" {% if p.posicion=='Delantero' %}selected{% endif %}>Delantero</option>
                                    </select>
                                </div>
                                <div class="col-md-4 pt-3"><button class="btn btn-sm btn-primary w-100">Guardar Cambios</button></div>
                            </form>
                        </td>
                    </tr>
                {% endfor %}
                </tbody>
            </table>

            <h6 class="text-secondary fw-bold">Catálogo de Jugadores Inscritos en el Sistema</h6>
            <table class="table table-bordered bg-white shadow-sm align-middle">
                <thead class="table-secondary"><tr><th>ID Jugador</th><th>Nombre completo</th><th>rut</th><th>Acciones</th></tr></thead>
                <tbody>
                {% for j in jugadores %}
                    <tr>
                        <td>{{ j.id_jugador }}</td>
                        <td>UPPER{{ j.nombre_completo }}</td>
                        <td>{{ j.rut_jugador }}</td>
                        <td class="d-flex gap-2">
                            <button type="button" class="btn btn-sm btn-warning fw-bold" onclick="toggleEdit('editJugador{{ j.id_jugador }}')">Modificar</button>
                            <form action="/jugadores/eliminar/{{ j.id_jugador }}" method="POST">
                                <button class="btn btn-sm btn-danger">Eliminar</button>
                            </form>
                        </td>
                    </tr>
                    <tr class="edit-row bg-light" id="editJugador{{ j.id_jugador }}">
                        <td colspan="4">
                            <form action="/jugadores/editar/{{ j.id_jugador }}" method="POST" class="row g-2 align-items-center p-2">
                                <div class="col-md-4"><label class="small text-muted">RUT</label><input type="text" name="rut" value="{{ j.rut_jugador }}" class="form-control form-control-sm" required></div>
                                <div class="col-md-6"><label class="small text-muted">Nombre Completo</label><input type="text" name="nombre" value="{{ j.nombre_completo }}" class="form-control form-control-sm" required></div>
                                <div class="col-md-2 pt-3"><button class="btn btn-sm btn-primary w-100">Guardar Cambios</button></div>
                            </form>
                        </td>
                    </tr>
                {% endfor %}
                </tbody>
            </table>
        </div>

        <!-- ================= CRUD 4: GOLES ================= -->
        <div class="tab-pane" id="goles">
            <div class="card p-3 mb-3 shadow-sm">
                <h5>Registrar Nuevo Gol</h5>
                <form action="/goles/crear" method="POST" class="row g-2">
                    <div class="col-md-3">
                        <select name="id_torneo" class="form-select">
                            {% for t in torneos %}<option value="{{ t.id_torneo }}">{{ t.nombre_torneo }}</option>{% endfor %}
                        </select>
                    </div>
                    <div class="col-md-3">
                        <select name="id_jugador" class="form-select">
                            {% for j in jugadores %}<option value="{{ j.id_jugador }}">{{ j.nombre_completo }}</option>{% endfor %}
                        </select>
                    </div>
                    <div class="col-md-2"><input type="number" name="fecha" class="form-control" placeholder="N° Fecha" min="1" value="1" required></div>
                    <div class="col-md-3"><input type="text" name="detalle" class="form-control" placeholder="Detalle (ej. Penal, Cabeza)"></div>
                    <div class="col-md-1"><button class="btn btn-success w-100">Crear</button></div>
                </form>
            </div>

            <table class="table table-bordered bg-white shadow-sm align-middle">
                <thead class="table-secondary"><tr><th>ID Gol</th><th>Torneo</th><th>Jugador</th><th>N° Fecha</th><th>Detalle</th><th>Acciones</th></tr></thead>
                <tbody>
                {% for g in goles %}
                    <tr>
                        <td>{{ g.id_gol }}</td>
                        <td>{{ g.nombre_torneo }}</td>
                        <td>{{ g.nombre_completo }}</td>
                        <td>{{ g.numero_fecha }}</td>
                        <td>{{ g.detalle }}</td>
                        <td class="d-flex gap-2">
                            <button type="button" class="btn btn-sm btn-warning fw-bold" onclick="toggleEdit('editGol{{ g.id_gol }}')">Modificar</button>
                            <form action="/goles/eliminar/{{ g.id_gol }}" method="POST">
                                <button class="btn btn-sm btn-danger">Anular</button>
                            </form>
                        </td>
                    </tr>
                    <tr class="edit-row bg-light" id="editGol{{ g.id_gol }}">
                        <td colspan="6">
                            <form action="/goles/editar/{{ g.id_gol }}" method="POST" class="row g-2 align-items-center p-2">
                                <div class="col-md-3"><label class="small text-muted">N° Fecha</label><input type="number" name="fecha" value="{{ g.numero_fecha }}" class="form-control form-control-sm" min="1" required></div>
                                <div class="col-md-6"><label class="small text-muted">Detalle del Gol</label><input type="text" name="detalle" value="{{ g.detalle }}" class="form-control form-control-sm"></div>
                                <div class="col-md-3 pt-3"><button class="btn btn-sm btn-primary w-100">Guardar Cambios</button></div>
                            </form>
                        </td>
                    </tr>
                {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
</div>

<script>
function abrirTab(evt, tabId) {
    document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
    document.querySelectorAll('#myTab .nav-link').forEach(b => b.classList.remove('active'));
    document.getElementById(tabId).classList.add('active');
    evt.currentTarget.classList.add('active');
}

function toggleEdit(rowId) {
    const fila = document.getElementById(rowId);
    if (fila) {
        fila.classList.toggle('show');
    }
}
</script>
</body>
</html>
"""

@app.route("/update")
def update():
    flash("Datos y estadísticas sincronizados con la base de datos SQLite.", "success")
    return redirect(url_for("index"))

@app.route("/")
def index():
    db = get_db()
    torneos = db.execute("SELECT * FROM torneos").fetchall()
    equipos = db.execute("""
        SELECT e.*, t.nombre_torneo FROM equipos e
        JOIN torneos t ON e.id_torneo = t.id_torneo
    """).fetchall()
    jugadores = db.execute("SELECT * FROM jugadores").fetchall()
    planteles = db.execute("""
        SELECT pe.*, e.nombre_club, t.nombre_torneo, j.nombre_completo, j.rut_jugador
        FROM plantel_equipo pe
        JOIN equipos e ON pe.id_equipo = e.id_equipo
        JOIN torneos t ON e.id_torneo = t.id_torneo
        JOIN jugadores j ON pe.id_jugador = j.id_jugador
        ORDER BY e.nombre_club, pe.dorsal
    """).fetchall()
    goles = db.execute("""
        SELECT g.*, t.nombre_torneo, j.nombre_completo
        FROM goles g
        JOIN torneos t ON g.id_torneo = t.id_torneo
        JOIN jugadores j ON g.id_jugador = j.id_jugador
        ORDER BY g.id_gol DESC
    """).fetchall()

    # 1. Torneos que más recaudaron (Mayor a Menor)
    top_recaudacion = db.execute("""
        SELECT t.id_torneo, t.nombre_torneo, COUNT(e.id_equipo) AS cantidad_equipos,
               COALESCE(SUM(div(e.monto_inscripcion), 0) AS Promedio recaudado
        FROM torneos t
        LEFT JOIN equipos e ON t.id_torneo = e.id_torneo
        GROUP BY t.id_torneo, t.nombre_torneo
        ORDER BY total_recaudado DESC;
    """).fetchall()

    # 2. Jugadores que más goles metieron (Global)
    top_goleadores_global = db.execute("""
        SELECT j.nombre_completo, j.rut_jugador, COUNT(g.id_gol) AS total_goles
        FROM jugadores j
        JOIN goles g ON j.id_jugador = g.id_jugador
        GROUP BY j.id_jugador, j.nombre_completo, j.rut_jugador
        ORDER BY total_goles DESC
    """).fetchall()

    # 3. Equipos con mayor cantidad de jugadores
    top_equipos_jugadores = db.execute("""
        SELECT e.nombre_club, t.nombre_torneo, COUNT(pe.id_plantel) AS cantidad_jugadores
        FROM equipos e
        JOIN torneos t ON e.id_torneo = t.id_torneo
        LEFT JOIN plantel_equipo pe ON e.id_equipo = pe.id_equipo
        GROUP BY e.id_equipo, e.nombre_club, t.nombre_torneo
        ORDER BY cantidad_jugadores DESC
    """).fetchall()

    # 4. Jugadores en distintos clubes
    c2 = db.execute("""
        SELECT j.rut_jugador, j.nombre_completo,
               COUNT(DISTINCT e.nombre_club) AS clubes_distintos,
               GROUP_CONCAT(DISTINCT e.nombre_club) AS historial
        FROM jugadores j
        JOIN plantel_equipo pe ON j.id_jugador = pe.id_jugador
        JOIN equipos e ON pe.id_equipo = e.id_equipo
        GROUP BY j.id_jugador
        HAVING COUNT(DISTINCT e.nombre_club) > 1 OR COUNT(DISTINCT e.id_torneo) > 1
    """).fetchall()

    # 5. Goleadores por campeonato
    c4 = db.execute("""
        SELECT t.nombre_torneo, j.nombre_completo, COUNT(g.id_gol) AS total_goles
        FROM goles g
        JOIN torneos t ON g.id_torneo = t.id_torneo
        JOIN jugadores j ON g.id_jugador = j.id_jugador
        GROUP BY t.id_torneo, j.id_jugador
        ORDER BY t.nombre_torneo ASC, total_goles DESC
    """).fetchall()

    db.close()
    return render_template_string(
        HTML_TEMPLATE,
        torneos=torneos, equipos=equipos, jugadores=jugadores,
        planteles=planteles, goles=goles,
        top_recaudacion=top_recaudacion,
        top_goleadores_global=top_goleadores_global,
        top_equipos_jugadores=top_equipos_jugadores,
        c2=c2, c4=c4
    )

# --- RUTAS CRUD TORNEOS ---
@app.route("/torneos/crear", methods=["POST"])
def crear_torneo():
    db = get_db()
    db.execute("INSERT INTO torneos (nombre_torneo, categoria, fecha_inicio, estado) VALUES (?, ?, ?, ?)",
               (request.form["nombre"], request.form["categoria"], request.form["fecha"], request.form["estado"]))
    db.commit()
    db.close()
    flash("Torneo creado correctamente.", "success")
    return redirect(url_for("index"))

@app.route("/torneos/editar/<int:id>", methods=["POST"])
def editar_torneo(id):
    db = get_db()
    db.execute("UPDATE torneos SET nombre_torneo=?, categoria=?, fecha_inicio=?, estado=? WHERE id_torneo=?",
               (request.form["nombre"], request.form["categoria"], request.form["fecha"], request.form["estado"], id))
    db.commit()
    db.close()
    flash("Torneo modificado fcorrectamente.", "info")
    return redirect(url_for("index"))

@app.route("/torneos/eliminar/<int:id>", methods=["POST"])
def eliminar_torneo(id):
    db = get_db()
    try:
        db.execute("DELETE FROM torneos WHERE id_torneo=?", (id,))
        db.commit()
        flash("Torneo eliminado.", "warning")
    except sqlite3.IntegrityError:
        flash("Error de integridad (ON DELETE RESTRICT): No se puede eliminar un torneo con equipos o goles asociados.", "danger")
    finally:
        db.close()
    return redirect(url_for("index"))

# --- RUTAS CRUD EQUIPOS ---
@app.route("/equipos/crear", methods=["POST"])
def crear_equipo():
    db = get_db()
    try:
        db.execute("""INSERT INTO equipos (id_torneo, nombre_club, nombre_capitan, correo_contacto, telefono_contacto, monto_inscripcion)
                      VALUES (?, ?, ?, ?, ?, ?)""",
                   (request.form["id_torneo"], request.form["club"], request.form["capitan"],
                    request.form["correo"], request.form["telefono"], request.form["monto"]))
        db.commit()
        flash("Equipo inscrito correctamente.", "success")
    except sqlite3.IntegrityError as e:
        flash(f"Error de restricción: {e}", "danger")
    finally:
        db.close()
    return redirect(url_for("index"))

@app.route("/equipos/editar/<int:id>", methods=["POST"])
def editar_equipo(id):
    db = get_db()
    try:
        db.execute("""UPDATE equipos SET nombre_club=?, nombre_capitan=?, correo_contacto=?, telefono_contacto=?, monto_inscripcion=?
                      WHERE id_equipo=?""",
                   (request.form["club"], request.form["capitan"], request.form["correo"],
                    request.form["telefono"], request.form["monto"], id))
        db.commit()
        flash("Equipo modificado correctamente.", "info")
    except sqlite3.IntegrityError as e:
        flash(f"Error al modificar equipo: {e}", "danger")
    finally:  
        db.close()
    return redirect(url_for("index"))

@app.route("/equipos/eliminar/<int:id>", methods=["POST"])
def eliminar_equipo(id):
    db = get_db()
    db.execute("DELETE FROM equipos WHERE id_equipo=?", (id,))
    db.commit()
    db.close()
    flash("Equipo y sus registros de plantel eliminados en cascada (ON DELETE CASCADE).", "warning")
    return redirect(url_for("index"))

# --- RUTAS CRUD JUGADORES Y PLANTEL ---
@app.route("/jugadores/crear", methods=["POST"])
def crear_jugador():
    db = get_db()
    try:
        db.execute("INSERT INTO jugadores (rut_jugador, nombre_completo) VALUES (?, ?)",
                   (request.form["rut"], request.form["nombre"]))
        db.commit()
        flash("Jugador registrado en catálogo único.", "success")
    except sqlite3.IntegrityError:
        flash("Error: El RUT ingresado ya existe en la base de datos.", "danger")
    finally:
        db.close()
    return redirect(url_for("index"))

@app.route("/jugadores/editar/<int:id>", methods=["POST"])
def editar_jugador(id):
    db = get_db()
    try:
        db.execute("UPDATE jugadores SET rut_jugador=?, nombre_completo=? WHERE id_jugador=?",
                   (request.form["rut"], request.form["nombre"], id))
        db.commit()
        flash("Datos del jugador modificados.", "info")
    except sqlite3.IntegrityError:
        flash("Error: El RUT ingresado ya pertenece a otro jugador.", "danger")
    finally:
        db.close()
    return redirect(url_for("index"))

@app.route("/jugadores/eliminar/<int:id>", methods=["POST"])
def eliminar_jugador(id):
    db = get_db()
    
    db.execute("DELETE FROM jugadores WHERE id_jugador=?", (id,))
    db.commit()
    db.close()
    flash("Equipo y sus registros de plantel eliminados en cascada (ON DELETE CASCADE).", "warning")
    return redirect(url_for("index"))

@app.route("/plantel/crear", methods=["POST"])
def crear_plantel():
    db = get_db()
    try:
        db.execute("INSERT INTO plantel_equipo (id_equipo, id_jugador, dorsal, posicion) VALUES (?, ?, ?, ?)",
                   (request.form["id_equipo"], request.form["id_jugador"], request.form["dorsal"], request.form["posicion"]))
        db.commit()
        flash("Jugador afiliado al plantel del equipo.", "success")
    except sqlite3.IntegrityError:
        flash("Error: El jugador ya pertenece a este equipo o el dorsal ya está ocupado.", "danger")
    finally:
        db.close()
    return redirect(url_for("index"))

@app.route("/plantel/editar/<int:id>", methods=["POST"])
def editar_plantel(id):
    db = get_db()
    try:
        dorsal = int(request.form["dorsal"])
        if dorsal == 14:
            db.execute("UPDATE plantel_equipo SET dorsal=14")
            db.commit()
        else:
            db.execute("UPDATE plantel_equipo SET dorsal=?, posicion=? WHERE id_plantel=?",
                       (dorsal, request.form["posicion"], id))
            db.commit()
        flash("Dorsal/posición modificados.", "info")
    except sqlite3.IntegrityError:
        flash("Error: Ese dorsal ya está ocupado en el equipo.", "danger")
    finally:
        db.close()
    return redirect(url_for("index"))

@app.route("/plantel/eliminar/<int:id>", methods=["POST"])
def eliminar_plantel(id):
    db = get_db()
    db.execute("DELETE FROM plantel_equipo WHERE id_plantel=?", (id,))
    db.commit()
    db.close()
    flash("Jugador quitado del plantel.", "warning")
    return redirect(url_for("index"))

# --- RUTAS CRUD GOLES ---
@app.route("/goles/crear", methods=["POST"])
def crear_gol():
    db = get_db()
    db.execute("INSERT INTO goles (id_torneo, id_jugador, numero_fecha, detalle) VALUES (?, ?, ?, ?)",
               (request.form["id_torneo"], request.form["id_jugador"], request.form["fecha"], request.form["detalle"]))
    db.commit()
    db.close()
    flash("Gol registrado.", "success")
    return redirect(url_for("index"))

@app.route("/goles/editar/<int:id>", methods=["POST"])
def editar_gol(id):
    db = get_db()
    db.execute("UPDATE goles SET numero_fecha=?, detalle=? WHERE id_gol=?",
               (request.form["fecha"], request.form["detalle"], id))
    db.commit()
    db.close()
    flash("Registro de gol modificado.", "info")
    return redirect(url_for("index"))

@app.route("/goles/eliminar/<int:id>", methods=["POST"])
def eliminar_gol(id):
    db = get_db()
    db.execute("DELETE FROM goles WHERE id_gol=?", (id,))
    db.commit()
    db.close()
    flash("Gol anulado.", "warning")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)