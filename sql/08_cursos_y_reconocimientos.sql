SET NAMES utf8mb4;
-- ============================================================
--  AMBA 2.0 — Cursos impartidos (ediciones) y reconocimientos/constancias
--  Archivo: 08_cursos_y_reconocimientos.sql  (cargar después de 07)
--
--  Cada vez que se imparte un curso se registra una EDICIÓN (fecha, sede,
--  horas, ponente, si emite reconocimiento o constancia). A cada persona
--  que acredita se le emite un documento con folio AMBA-27NAL-RC001 y QR.
-- ============================================================

-- Horas por omisión del curso y, si aplica, qué curso requisito acredita
-- (p. ej. CUEM acredita "Urgencias Médicas" para la credencial).
ALTER TABLE cursos
  ADD COLUMN IF NOT EXISTS horas SMALLINT UNSIGNED NULL AFTER descripcion,
  ADD COLUMN IF NOT EXISTS acredita_curso_id INT UNSIGNED NULL AFTER horas;

CREATE TABLE IF NOT EXISTS curso_ediciones (
  id                 INT UNSIGNED     NOT NULL AUTO_INCREMENT,
  curso_id           INT UNSIGNED     NOT NULL,
  curso_version_id   INT UNSIGNED     NOT NULL,
  fecha              DATE             NOT NULL,           -- último día del curso (la que va en el documento)
  fecha_texto        VARCHAR(100)     NULL,               -- opcional: "6 y 7 de diciembre de 2026"
  lugar              VARCHAR(150)     NULL,               -- "Coyotepec, Estado de México" o "En línea"
  horas              SMALLINT UNSIGNED NULL,
  documento          ENUM('reconocimiento','constancia') NOT NULL DEFAULT 'constancia',
  practico           TINYINT(1)       NOT NULL DEFAULT 0,  -- 1: la constancia dice "teóricos y prácticos"
  ponente_nombre     VARCHAR(150)     NULL,
  ponente_cargo      VARCHAR(100)     NULL,
  ponente_institucion VARCHAR(150)    NULL,
  ponente_firma_url  VARCHAR(500)     NULL,
  calificacion_minima DECIMAL(5,2)    NULL,               -- NULL = sin examen
  notas              VARCHAR(255)     NULL,
  created_at         DATETIME         NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_edicion (curso_id, fecha),
  CONSTRAINT fk_ed_curso   FOREIGN KEY (curso_id) REFERENCES cursos (id),
  CONSTRAINT fk_ed_version FOREIGN KEY (curso_version_id) REFERENCES curso_versiones (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Por si la tabla ya existía de una carga anterior de este archivo
ALTER TABLE curso_ediciones
  ADD COLUMN IF NOT EXISTS practico TINYINT(1) NOT NULL DEFAULT 0 AFTER documento;

ALTER TABLE constancias
  ADD COLUMN IF NOT EXISTS edicion_id INT UNSIGNED NULL AFTER curso_version_id,
  ADD COLUMN IF NOT EXISTS documento ENUM('reconocimiento','constancia') NOT NULL DEFAULT 'constancia' AFTER edicion_id,
  ADD COLUMN IF NOT EXISTS anulada TINYINT(1) NOT NULL DEFAULT 0 AFTER pdf_url,
  ADD UNIQUE INDEX IF NOT EXISTS uq_const_persona_edicion (persona_id, edicion_id);

-- Cursos que imparte Kai (las horas y a qué requisito equivalen se ajustan aquí)
INSERT IGNORE INTO cursos (clave, nombre, tipo, horas) VALUES
 ('CUEM',          'Urgencias y Emergencias Médicas en Competencia de Boxeo', 'sesiones', 8),
 ('OFICIALES-RING','Oficiales de Ring',                                      'sesiones', NULL),
 ('MANAGER-PRO',   'Manager Profesional',                                    'sesiones', NULL);

-- Configuración de firmas de los documentos de curso
INSERT INTO configuracion (clave, valor, descripcion, solo_sistemas) VALUES
 ('cursos.firmantes', '[{"nombre":"José Luis Díaz","cargo":"Presidente","firma":"presidente"},{"nombre":"Karen Velazco","cargo":"Jefa de Logística y Sistemas","firma":"logistica"}]',
  'Firmas fijas de reconocimientos y constancias de curso (el ponente se agrega por edición)', 1)
ON DUPLICATE KEY UPDATE clave = clave;

-- El token del Apps Script (el que ya aprueba afiliaciones) también podrá emitir
-- documentos de curso
UPDATE api_clientes
   SET permisos = JSON_ARRAY_APPEND(permisos, '$', 'cursos.emitir')
 WHERE JSON_CONTAINS(permisos, '"afiliaciones.aprobar"')
   AND NOT JSON_CONTAINS(permisos, '"cursos.emitir"');

-- CUEM (Curso de Urgencias y Emergencias Médicas aplicadas al Boxeo) equivale
-- al requisito "Urgencias Médicas": quien lo acredita queda validado para la credencial
UPDATE cursos c JOIN cursos r ON r.clave = 'REQ-URGENCIAS'
   SET c.acredita_curso_id = r.id, c.nombre = 'Urgencias y Emergencias Médicas aplicadas al Boxeo'
 WHERE c.clave = 'CUEM';
