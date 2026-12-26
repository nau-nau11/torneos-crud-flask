-- ==========================================================
-- SCRIPT SQL COMPLETO: CREACIÓN Y POBLAMIENTO (SQLite 3)
-- ==========================================================
PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS goles;
DROP TABLE IF EXISTS plantel_equipo;
DROP TABLE IF EXISTS equipos;
DROP TABLE IF EXISTS jugadores;
DROP TABLE IF EXISTS torneos;

-- 1. Tabla TORNEOS
CREATE TABLE torneos (
    id_torneo INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_torneo VARCHAR(100) NOT NULL,
    categoria VARCHAR(50) NOT NULL,
    fecha_inicio DATE NOT NULL,
    estado TEXT NOT NULL CHECK (estado IN ('Planificacion', 'En Curso', 'Finalizado'))
);

-- 2. Tabla EQUIPOS
CREATE TABLE equipos (
    id_equipo INTEGER PRIMARY KEY AUTOINCREMENT,
    id_torneo INTEGER NOT NULL,
    nombre_club VARCHAR(100) NOT NULL,
    nombre_capitan VARCHAR(100) NOT NULL,
    correo_contacto VARCHAR(100),
    telefono_contacto VARCHAR(20),
    monto_inscripcion DECIMAL(10,2) NOT NULL CHECK (monto_inscripcion >= 0),
    UNIQUE (id_torneo, nombre_club),
    FOREIGN KEY (id_torneo) REFERENCES torneos(id_torneo) ON DELETE RESTRICT
);

-- 3. Tabla JUGADORES
CREATE TABLE jugadores (
    id_jugador INTEGER PRIMARY KEY AUTOINCREMENT,
    rut_jugador VARCHAR(15) UNIQUE NOT NULL,
    nombre_completo VARCHAR(100) NOT NULL
);

-- 4. Tabla PLANTEL_EQUIPO
CREATE TABLE plantel_equipo (
    id_plantel INTEGER PRIMARY KEY AUTOINCREMENT,
    id_equipo INTEGER NOT NULL,
    id_jugador INTEGER NOT NULL,
    dorsal INTEGER NOT NULL CHECK (dorsal BETWEEN 1 AND 99),
    posicion TEXT NOT NULL CHECK (posicion IN ('Portero', 'Defensa', 'Mediocampista', 'Delantero')),
    UNIQUE (id_equipo, id_jugador),
    UNIQUE (id_equipo, dorsal),
    FOREIGN KEY (id_equipo) REFERENCES equipos(id_equipo) ON DELETE CASCADE,
    FOREIGN KEY (id_jugador) REFERENCES jugadores(id_jugador) ON DELETE CASCADE
);

-- 5. Tabla GOLES
CREATE TABLE goles (
    id_gol INTEGER PRIMARY KEY AUTOINCREMENT,
    id_torneo INTEGER NOT NULL,
    id_jugador INTEGER NOT NULL,
    numero_fecha INTEGER NOT NULL CHECK (numero_fecha >= 1),
    detalle VARCHAR(100),
    FOREIGN KEY (id_torneo) REFERENCES torneos(id_torneo) ON DELETE RESTRICT,
    FOREIGN KEY (id_jugador) REFERENCES jugadores(id_jugador) ON DELETE CASCADE
);

-- POBLAMIENTO INICIAL (DML)
INSERT INTO torneos (nombre_torneo, categoria, fecha_inicio, estado) VALUES
('Copa Primavera UCentral', 'Todo Competidor', '2026-10-15', 'En Curso'),
('Torneo Clausura Santiago', 'Sub-23', '2026-11-05', 'En Curso'),
('Supercopa Verano 2027', 'Femenino', '2027-01-10', 'Planificacion');

INSERT INTO equipos (id_torneo, nombre_club, nombre_capitan, correo_contacto, telefono_contacto, monto_inscripcion) VALUES
(1, 'Real Quinta FC', 'Matias Rojas', 'matias@realquinta.cl', '+56911112222', 45000),
(1, 'Atletico Central', 'Diego Soto', 'diego@central.cl', '+56922223333', 45000),
(1, 'Deportivo Mapocho', 'Lucas Silva', 'lucas@mapocho.cl', '+56933334444', 40000),
(2, 'Real Quinta FC', 'Matias Rojas', 'matias@realquinta.cl', '+56911112222', 50000),
(2, 'Inter Santiago', 'Tomas Vera', 'tomas@intersantiago.cl', '+56944445555', 50000);

INSERT INTO jugadores (rut_jugador, nombre_completo) VALUES
('21.345.678-9', 'Benjamín Paredes'),
('20.987.654-3', 'Cristóbal Muñoz'),
('22.111.222-K', 'Felipe Castro'),
('21.555.666-7', 'Sebastián Araya'),
('20.444.333-1', 'Martín González'),
('22.888.999-5', 'Nicolás Díaz');

INSERT INTO plantel_equipo (id_equipo, id_jugador, dorsal, posicion) VALUES
(1, 1, 10, 'Delantero'),
(1, 2, 8, 'Mediocampista'),
(2, 3, 9, 'Delantero'),
(2, 4, 1, 'Portero'),
(3, 5, 7, 'Delantero'),
(4, 2, 10, 'Mediocampista'),
(5, 1, 11, 'Delantero'),
(5, 6, 4, 'Defensa');

INSERT INTO goles (id_torneo, id_jugador, numero_fecha, detalle) VALUES
(1, 1, 1, 'Tiro libre al ángulo'),
(1, 1, 1, 'Definición cruzada'),
(1, 3, 1, 'Penal'),
(1, 1, 2, 'Cabeza tras córner'),
(1, 2, 2, 'Remate fuera del área'),
(2, 1, 1, 'Contragolpe'),
(2, 6, 1, 'Cabezazo');



PRAGMA foreign_keys = ON;

select * from torneos;

select * from equipos;

Delete from jugadores where id_jugador = 8;

select * from jugadores;

insert into jugadores values(7, 212146719, 'Daniel Rojas');
