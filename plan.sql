-- ============================================================================
-- ARCHIVO DE CONSULTAS PARA INTERROGACIÓN EN VIVO (BACKEND SQL)
-- Base de datos: torneos.db (SQLite 3)
-- Cómo usar en VS Code:
--   1. Selecciona las líneas que quieres ejecutar.
--   2. Presiona Ctrl + Shift + Q (o clic derecho -> Run Query) y elige torneos.db.
--   3. Luego haz clic en el botón "Upgrade" en el navegador para ver el cambio.
-- ============================================================================

-- IMPORTANTE: Ejecuta siempre esta línea primero para activar llaves foráneas
PRAGMA foreign_keys = ON;


-- ============================================================================
-- 1. VER TABLAS Y BUSCAR IDs (SELECT)
-- ============================================================================
SELECT * FROM torneos;
SELECT * FROM equipos;
SELECT * FROM jugadores;
SELECT * FROM plantel_equipo;
SELECT * FROM goles;


-- ============================================================================
-- 2. AGREGAR REGISTROS (INSERT INTO) - RESPETANDO ORDEN PADRE -> HIJO
-- ============================================================================

-- 2.1 Agregar un TORNEO nuevo
INSERT INTO torneos (nombre_torneo, categoria, fecha_inicio, estado)
VALUES ('Copa Relámpago Verano', 'Todo Competidor', '2026-12-20', 'Planificacion');

-- 2.2 Agregar un EQUIPO nuevo (id_torneo debe existir en torneos)
INSERT INTO equipos (id_torneo, nombre_club, nombre_capitan, correo_contacto, telefono_contacto, monto_inscripcion)
VALUES (1, 'Unión Quinta FC', 'Sebastián Mora', 'seba@unionquinta.cl', '+56988887777', 45000);

-- 2.3 Agregar un JUGADOR nuevo (rut_jugador debe ser único)
INSERT INTO jugadores (rut_jugador, nombre_completo)
VALUES ('21.654.321-8', 'Matías Fernández');

-- 2.4 Afiliar un JUGADOR a un EQUIPO (id_equipo e id_jugador deben existir)
INSERT INTO plantel_equipo (id_equipo, id_jugador, dorsal, posicion)
VALUES (1, 7, 14, 'Mediocampista');

-- 2.5 Registrar un GOL (id_torneo e id_jugador deben existir)
INSERT INTO goles (id_torneo, id_jugador, numero_fecha, detalle)
VALUES (1, 7, 3, 'Remate cruzado desde fuera del área');


-- ============================================================================
-- 3. MODIFICAR REGISTROS (UPDATE ... SET ... WHERE)
-- ============================================================================

-- 3.1 Modificar estado o nombre de un torneo
UPDATE torneos
SET estado = 'Finalizado', nombre_torneo = 'Copa Primavera Oficial'
WHERE id_torneo = 1;

-- 3.2 Modificar monto de inscripción o capitán de un equipo
UPDATE equipos
SET monto_inscripcion = 60000, nombre_capitan = 'Andrés López'
WHERE id_equipo = 2;

-- 3.3 Modificar nombre o RUT de un jugador inscrito
UPDATE jugadores
SET nombre_completo = 'Benjamín Paredes Silva'
WHERE id_jugador = 1;

-- 3.4 Modificar dorsal o posición de un jugador dentro de un plantel
UPDATE plantel_equipo
SET dorsal = 9, posicion = 'Delantero'
WHERE id_plantel = 1;

-- 3.5 Modificar fecha o detalle de un gol
UPDATE goles
SET numero_fecha = 4, detalle = 'Gol olímpico'
WHERE id_gol = 1;


-- ============================================================================
-- 4. ELIMINAR REGISTROS (DELETE FROM ... WHERE) - PRUEBAS DE INTEGRIDAD
-- ============================================================================

-- 4.1 Prueba ON DELETE RESTRICT: intentar borrar un torneo CON equipos asociados
-- Resultado esperado: ERROR (FOREIGN KEY constraint failed)
DELETE FROM torneos WHERE id_torneo = 1;

-- 4.2 Borrar un torneo SIN equipos ni goles asociados (ej. id_torneo = 3)
DELETE FROM torneos WHERE id_torneo = 3;

-- 4.3 Prueba ON DELETE CASCADE: borrar un equipo elimina también su plantel
DELETE FROM equipos WHERE id_equipo = 3;

-- 4.4 Desvincular a un jugador de un equipo (sin borrar al jugador del sistema)
DELETE FROM plantel_equipo WHERE id_plantel = 5;

-- 4.5 Anular un gol específico
DELETE FROM goles WHERE id_gol = 2;


-- ============================================================================
-- 5. CONSULTAS ANALÍTICAS Y ESTADÍSTICAS DEL PROFESOR
-- ============================================================================

-- 5.1 Torneos que más recaudaron (ordenado de mayor a menor)
SELECT t.id_torneo, t.nombre_torneo, COUNT(e.id_equipo) AS cantidad_equipos,
       COALESCE(SUM(e.monto_inscripcion), 0) AS total_recaudado
FROM torneos t
LEFT JOIN equipos e ON t.id_torneo = e.id_torneo
GROUP BY t.id_torneo, t.nombre_torneo
ORDER BY total_recaudado DESC;

-- 5.2 Jugadores que más goles metieron (Ranking Global)
SELECT j.id_jugador, j.nombre_completo, j.rut_jugador, COUNT(g.id_gol) AS total_goles
FROM jugadores j
JOIN goles g ON j.id_jugador = g.id_jugador
GROUP BY j.id_jugador, j.nombre_completo, j.rut_jugador
ORDER BY total_goles DESC;

-- 5.3 Equipos con mayor cantidad de jugadores inscritos en plantel
SELECT e.id_equipo, e.nombre_club, t.nombre_torneo, COUNT(pe.id_plantel) AS cantidad_jugadores
FROM equipos e
JOIN torneos t ON e.id_torneo = t.id_torneo
LEFT JOIN plantel_equipo pe ON e.id_equipo = pe.id_equipo
GROUP BY e.id_equipo, e.nombre_club, t.nombre_torneo
ORDER BY cantidad_jugadores DESC;

-- 5.4 Jugadores que han jugado en distintos clubes / campeonatos
SELECT j.rut_jugador, j.nombre_completo,
       COUNT(DISTINCT e.nombre_club) AS clubes_distintos,
       GROUP_CONCAT(DISTINCT e.nombre_club) AS historial_clubes
FROM jugadores j
JOIN plantel_equipo pe ON j.id_jugador = pe.id_jugador
JOIN equipos e ON pe.id_equipo = e.id_equipo
GROUP BY j.id_jugador, j.rut_jugador, j.nombre_completo
HAVING COUNT(DISTINCT e.nombre_club) > 1 OR COUNT(DISTINCT e.id_torneo) > 1;

-- 5.5 Tabla de goleadores segmentada por campeonato
SELECT t.nombre_torneo, j.nombre_completo, j.rut_jugador, COUNT(g.id_gol) AS total_goles
FROM goles g
JOIN torneos t ON g.id_torneo = t.id_torneo
JOIN jugadores j ON g.id_jugador = j.id_jugador
GROUP BY t.id_torneo, t.nombre_torneo, j.id_jugador, j.nombre_completo, j.rut_jugador
ORDER BY t.nombre_torneo ASC, total_goles DESC;

-- 5.6 Ver plantel completo de un equipo específico ordenado por dorsal
SELECT e.nombre_club, pe.dorsal, j.nombre_completo, j.rut_jugador, pe.posicion
FROM plantel_equipo pe
JOIN equipos e ON pe.id_equipo = e.id_equipo
JOIN jugadores j ON pe.id_jugador = j.id_jugador
WHERE e.id_equipo = 1
ORDER BY pe.dorsal ASC;













