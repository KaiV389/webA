<?php
declare(strict_types=1);

namespace App\Servicios;

use App\Core\Ajustes;
use App\Core\Bitacora;
use App\Core\Config;
use App\Core\Db;
use App\Core\ErrorNegocio;
use PDO;

/**
 * Cursos impartidos (ediciones) y sus reconocimientos/constancias.
 *
 *  - Una EDICIÓN es cada vez que se imparte un curso: fecha, lugar, horas,
 *    ponente y si emite "reconocimiento" (asistencia) o "constancia" (examen).
 *  - A cada persona que acredita se le emite un documento con folio
 *    AMBA-{AA}NAL-RC### y liga de verificación (/verificar/{token}).
 *  - Si el curso acredita un curso requisito de la credencial, queda
 *    validado en automático para la persona.
 *
 * Todo es idempotente: registrar dos veces la misma edición o emitir dos
 * veces a la misma persona devuelve lo mismo.
 */
final class Cursos
{
    public const SERIE = 'RC';

    /** Crea o actualiza una edición. Devuelve sus datos. */
    public function edicion(array $d): array
    {
        $clave = strtoupper(trim(preg_replace('/[^A-Za-z0-9-]+/', '-', (string) ($d['curso'] ?? '')), '-'));
        $fecha = $this->fechaIso((string) ($d['fecha'] ?? ''));
        if ($clave === '' || $fecha === null) {
            throw new ErrorNegocio('Faltan curso (clave) o fecha (AAAA-MM-DD)', 422);
        }
        $documento = ($d['documento'] ?? 'constancia') === 'reconocimiento' ? 'reconocimiento' : 'constancia';

        return Db::transaccion(function (PDO $pdo) use ($d, $clave, $fecha, $documento) {
            $curso = Db::uno('SELECT id, nombre, horas FROM cursos WHERE clave = ?', [$clave]);
            if (!$curso) {
                $nombre = trim((string) ($d['curso_nombre'] ?? ''));
                if ($nombre === '') {
                    throw new ErrorNegocio('El curso "' . $clave . '" no existe; manda también curso_nombre para darlo de alta', 404);
                }
                Db::ejecutar("INSERT INTO cursos (clave, nombre, tipo, horas) VALUES (?, ?, 'sesiones', ?)",
                             [$clave, $nombre, $this->entero($d['horas'] ?? null)]);
                $curso = ['id' => (int) $pdo->lastInsertId(), 'nombre' => $nombre, 'horas' => $d['horas'] ?? null];
            }
            $version = Db::uno('SELECT id FROM curso_versiones WHERE curso_id = ? ORDER BY version DESC LIMIT 1', [$curso['id']]);
            if (!$version) {
                Db::ejecutar('INSERT INTO curso_versiones (curso_id, version, publicada_at) VALUES (?, 1, NOW())', [$curso['id']]);
                $version = ['id' => (int) $pdo->lastInsertId()];
            }
            $p = (array) ($d['ponente'] ?? []);
            $valores = [
                $this->texto($d['fecha_texto'] ?? null, 100), $this->texto($d['lugar'] ?? null, 150),
                $this->entero($d['horas'] ?? null) ?? ($curso['horas'] !== null ? (int) $curso['horas'] : null), $documento,
                $this->siNo($d['practico'] ?? false) ? 1 : 0,
                $this->texto($p['nombre'] ?? null, 150), $this->texto($p['cargo'] ?? null, 100),
                $this->texto($p['institucion'] ?? null, 150), $this->url($p['firma_url'] ?? null),
                isset($d['calificacion_minima']) && $d['calificacion_minima'] !== '' ? (float) $d['calificacion_minima'] : null,
            ];
            $ya = Db::uno('SELECT id FROM curso_ediciones WHERE curso_id = ? AND fecha = ?', [$curso['id'], $fecha]);
            if ($ya) {
                Db::ejecutar('UPDATE curso_ediciones SET fecha_texto = ?, lugar = ?, horas = ?, documento = ?, practico = ?, ponente_nombre = ?,
                                     ponente_cargo = ?, ponente_institucion = ?, ponente_firma_url = ?, calificacion_minima = ?
                               WHERE id = ?', array_merge($valores, [$ya['id']]));
                $id = (int) $ya['id'];
            } else {
                Db::ejecutar('INSERT INTO curso_ediciones (curso_id, curso_version_id, fecha, fecha_texto, lugar, horas, documento,
                                     practico, ponente_nombre, ponente_cargo, ponente_institucion, ponente_firma_url, calificacion_minima)
                              VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                             array_merge([$curso['id'], $version['id'], $fecha], $valores));
                $id = (int) $pdo->lastInsertId();
                Bitacora::registrar('crear', 'curso_edicion', $id, null, ['curso' => $clave, 'fecha' => $fecha]);
            }
            return ['edicion_id' => $id, 'curso' => $clave, 'curso_nombre' => $curso['nombre'], 'fecha' => $fecha,
                    'documento' => $documento, 'actualizada' => (bool) $ya];
        });
    }

    /**
     * Emite el reconocimiento/constancia de una persona en una edición.
     * $d: edicion_id, nombre, curp?, correo?, calificacion?, respuesta_form?
     */
    public function emitir(array $d): array
    {
        $ed = Db::uno('SELECT e.*, c.nombre AS curso_nombre, c.clave AS curso_clave, c.tipo AS curso_tipo,
                              c.acredita_curso_id
                         FROM curso_ediciones e JOIN cursos c ON c.id = e.curso_id WHERE e.id = ?',
                      [(int) ($d['edicion_id'] ?? 0)]);
        if (!$ed) {
            throw new ErrorNegocio('No existe esa edición del curso', 404);
        }
        $nombre = Catalogos::nombrePropio($d['nombre'] ?? '');
        if (mb_strlen($nombre) < 5) {
            throw new ErrorNegocio('Falta el nombre completo', 422);
        }
        $calif = isset($d['calificacion']) && $d['calificacion'] !== '' ? (float) $d['calificacion'] : null;
        if ($ed['calificacion_minima'] !== null && $calif !== null && $calif < (float) $ed['calificacion_minima']) {
            throw new ErrorNegocio('No alcanza la calificación mínima (' . $ed['calificacion_minima'] . ')', 409,
                                   ['resultado' => 'no_acredita']);
        }
        $curp = strtoupper(preg_replace('/\s+/', '', (string) ($d['curp'] ?? '')));
        $curp = Catalogos::curpValida($curp) ? $curp : null;
        $correo = strtolower(trim((string) ($d['correo'] ?? '')));
        $correo = filter_var($correo, FILTER_VALIDATE_EMAIL) ? $correo : null;

        $r = Db::transaccion(function (PDO $pdo) use ($ed, $nombre, $curp, $correo, $calif) {
            $personaId = $this->persona($nombre, $curp, $correo);

            $ya = Db::uno('SELECT id FROM constancias WHERE persona_id = ? AND edicion_id = ?', [$personaId, $ed['id']]);
            if ($ya) {
                return ['resultado' => 'ya_emitida', 'id' => (int) $ya['id']];
            }
            $anio = (int) substr($ed['fecha'], 0, 4);
            $folio = Folios::formatear($anio, self::SERIE, Folios::siguiente($pdo, $anio, self::SERIE));
            $token = bin2hex(random_bytes(16));
            Db::ejecutar('INSERT INTO constancias (folio, persona_id, curso_version_id, edicion_id, documento,
                                                  nombre_impreso, calificacion, verificacion_token)
                          VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                         [$folio, $personaId, $ed['curso_version_id'], $ed['id'], $ed['documento'], $nombre, $calif, $token]);
            $id = (int) $pdo->lastInsertId();

            // Si el curso equivale a un requisito de la credencial, queda validado
            $requisito = $ed['acredita_curso_id'] ?: ($ed['curso_tipo'] === 'requisito' ? $ed['curso_id'] : null);
            if ($requisito) {
                $existe = Db::uno("SELECT 1 FROM reconocimientos WHERE persona_id = ? AND curso_id = ? AND estatus = 'valido'",
                                  [$personaId, $requisito]);
                if (!$existe) {
                    Db::ejecutar("INSERT INTO reconocimientos (persona_id, curso_id, nombre_curso, institucion, fecha_curso,
                                                              estatus, validado_at, notas)
                                  VALUES (?, ?, ?, 'AMBA Nacional', ?, 'valido', NOW(), ?)",
                                 [$personaId, $requisito, $ed['curso_nombre'], $ed['fecha'], 'Acreditado con ' . $folio]);
                }
            }
            Bitacora::registrar('emitir', 'constancia', $id, null, ['folio' => $folio, 'edicion' => (int) $ed['id']]);
            return ['resultado' => 'emitida', 'id' => $id, 'requisito_validado' => (bool) $requisito];
        });

        return $r + $this->datosDocumento($r['id']);
    }

    /** Todo lo que necesita el servicio de PDFs y el correo. */
    public function datosDocumento(int $constanciaId): array
    {
        $c = Db::uno('SELECT k.folio, k.documento, k.nombre_impreso, k.verificacion_token, k.calificacion,
                             e.id AS edicion_id, e.fecha, e.fecha_texto, e.lugar, e.horas, e.practico, e.ponente_nombre, e.ponente_cargo,
                             e.ponente_institucion, e.ponente_firma_url, cu.nombre AS curso, cu.clave AS curso_clave,
                             p.correo
                        FROM constancias k
                        JOIN curso_ediciones e ON e.id = k.edicion_id
                        JOIN cursos cu ON cu.id = e.curso_id
                        JOIN personas p ON p.id = k.persona_id
                       WHERE k.id = ?', [$constanciaId]);
        $firmantes = (array) Ajustes::get('cursos.firmantes', []);
        if ($c['ponente_nombre']) {
            // El ponente va al centro, entre presidente y logística
            array_splice($firmantes, 1, 0, [[
                'nombre' => $c['ponente_nombre'], 'cargo' => $c['ponente_cargo'] ?: 'Ponente',
                'institucion' => $c['ponente_institucion'] ?? '', 'firma' => $c['ponente_firma_url'],
            ]]);
        }
        $base = rtrim((string) Config::get('url_base', ''), '/');
        return [
            'folio' => $c['folio'], 'documento' => $c['documento'], 'nombre' => $c['nombre_impreso'],
            'correo' => $c['correo'], 'curso' => $c['curso'], 'curso_clave' => $c['curso_clave'],
            'horas' => $c['horas'] !== null ? (int) $c['horas'] : null,
            'practico' => (bool) $c['practico'],
            'lugar' => $c['lugar'], 'fecha' => $c['fecha'],
            'fecha_texto' => $c['fecha_texto'] ?: fecha_larga($c['fecha']),
            'firmantes' => $firmantes,
            'token' => $c['verificacion_token'],
            'url_verificar' => $base . '/verificar/' . $c['verificacion_token'],
        ];
    }

    public function guardarPdf(string $token, string $url): void
    {
        $n = Db::ejecutar('UPDATE constancias SET pdf_url = ? WHERE verificacion_token = ?', [$url, $token]);
        if (!$n && !Db::uno('SELECT 1 FROM constancias WHERE verificacion_token = ?', [$token])) {
            throw new ErrorNegocio('No existe esa constancia', 404);
        }
    }

    // ------------------------------------------------------------------

    /** CURP primero; si no hay, el correo; si tampoco, persona nueva. */
    private function persona(string $nombre, ?string $curp, ?string $correo): int
    {
        $p = $curp ? Db::uno('SELECT id FROM personas WHERE curp = ?', [$curp]) : null;
        if (!$p && $correo) {
            $p = Db::uno('SELECT id FROM personas WHERE correo = ? AND (curp IS NULL OR ? IS NULL) ORDER BY id LIMIT 1',
                         [$correo, $curp]);
        }
        if ($p) {
            Db::ejecutar('UPDATE personas SET correo = COALESCE(correo, ?), curp = COALESCE(curp, ?) WHERE id = ?',
                         [$correo, $curp, $p['id']]);
            return (int) $p['id'];
        }
        $dc = $curp ? Catalogos::datosCurp($curp) : ['fecha_nacimiento' => null, 'sexo' => null];
        Db::ejecutar('INSERT INTO personas (nombre_completo, curp, correo, fecha_nacimiento, sexo) VALUES (?, ?, ?, ?, ?)',
                     [$nombre, $curp, $correo, $dc['fecha_nacimiento'], $dc['sexo']]);
        return (int) Db::pdo()->lastInsertId();
    }

    /** "2026-12-1", "2026-12-01", "1/12/2026" o "01/12/2026" → "2026-12-01"; si no, null. */
    private function fechaIso(string $f): ?string
    {
        $f = trim($f);
        if (preg_match('/^(\d{4})-(\d{1,2})-(\d{1,2})/', $f, $m)) {
            [$a, $me, $d] = [(int) $m[1], (int) $m[2], (int) $m[3]];
        } elseif (preg_match('#^(\d{1,2})/(\d{1,2})/(\d{4})$#', $f, $m)) {
            [$d, $me, $a] = [(int) $m[1], (int) $m[2], (int) $m[3]];
        } else {
            return null;
        }
        return checkdate($me, $d, $a) ? sprintf('%04d-%02d-%02d', $a, $me, $d) : null;
    }

    private function siNo(mixed $v): bool
    {
        if (is_bool($v)) return $v;
        $s = mb_strtolower(trim((string) $v));
        return in_array($s, ['1', 'si', 'sí', 'true', 'x', 'yes'], true);
    }

    private function texto(mixed $v, int $max): ?string
    {
        $v = trim((string) $v);
        return $v === '' ? null : mb_substr($v, 0, $max);
    }

    private function entero(mixed $v): ?int
    {
        return is_numeric($v) && (int) $v > 0 ? (int) $v : null;
    }

    private function url(mixed $u): ?string
    {
        $u = trim(explode(',', (string) $u)[0]);
        return preg_match('#^https://#', $u) ? $u : null;
    }
}
