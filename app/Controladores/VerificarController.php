<?php
declare(strict_types=1);

namespace App\Controladores;

use App\Core\Db;
use App\Core\Http;
use App\Servicios\Folios;

/**
 * GET /verificar/{token}
 *
 * Es la dirección PERMANENTE que llevan los QR de credenciales,
 * constancias, avales y nombramientos. No cambia nunca.
 *
 * Muestra solo lo necesario para comprobar el documento: tipo, folio,
 * nombre, fecha y estado. Nunca muestra CURP, teléfono ni correo.
 */
final class VerificarController
{
    private const NOMBRES_TIPO = [
        'afiliacion'            => 'Afiliación',
        'constancia_afiliacion' => 'Constancia de afiliación',
        'credencial'            => 'Credencial',
        'nombramiento'          => 'Nombramiento',
        'aval'                  => 'Aval de evento',
        'gestion'               => 'Oficio de gestión',
        'trayectoria'           => 'Constancia de trayectoria',
    ];

    private const NIVELES_AVAL = [
        1 => 'Nivel 1 · Local o sparring',
        2 => 'Nivel 2 · Estatal',
        3 => 'Nivel 3 · Nacional',
        4 => 'Nivel 4 · Oficial AMBA',
    ];

    public function mostrar(string $token): never
    {
        // Los códigos son 32 caracteres hexadecimales; cualquier otra cosa
        // ni siquiera llega a la base de datos.
        if (!preg_match('/^[a-f0-9]{32}$/i', $token)) {
            $this->noEncontrado();
        }
        $token = strtolower($token);

        $doc = Db::uno(
            "SELECT d.tipo, d.folio, d.nivel, d.anulado, d.generado_at, d.persona_id,
                    p.nombre_completo,
                    a.vigencia, a.estatus AS estatus_afiliacion, a.anio,
                    ev.titulo AS evento, ev.inicio AS evento_fecha,
                    aut.nombre_completo AS autorizado_por
             FROM documentos d
             LEFT JOIN personas p     ON p.id = d.persona_id
             LEFT JOIN afiliaciones a ON a.id = d.afiliacion_id
             LEFT JOIN eventos ev     ON ev.id = d.evento_id
             LEFT JOIN personas aut   ON aut.id = d.autorizado_por
             WHERE d.verificacion_token = ?
             ORDER BY d.version DESC
             LIMIT 1",
            [$token]
        );

        if ($doc) {
            Http::vista('verificar', [
                'clase'       => 'documento',
                'tipo'        => self::NOMBRES_TIPO[$doc['tipo']] ?? 'Documento',
                'folio'       => $doc['folio'],
                'nombre'      => $doc['nombre_completo'],
                'etiquetaNombre' => in_array($doc['tipo'], ['aval', 'gestion'], true) ? 'Profesor a cargo' : 'Nombre',
                'fecha'       => $doc['generado_at'],
                'valido'      => !$doc['anulado'],
                'nivel'       => $doc['nivel'] ? (self::NIVELES_AVAL[(int) $doc['nivel']] ?? null) : null,
                'evento'      => $doc['evento'],
                'eventoFecha' => $doc['evento_fecha'],
                'autorizadoPor' => $doc['autorizado_por'],
                'vigencia'    => $doc['vigencia'],
                'afiliacion'  => $doc['persona_id'] ? $this->estadoAfiliacion((int) $doc['persona_id']) : null,
            ]);
        }

        $const = Db::uno(
            "SELECT c.folio, c.nombre_impreso, c.emitida_at, c.persona_id, c.documento, c.anulada,
                    cu.nombre AS curso, cv.version,
                    e.fecha AS curso_fecha, e.fecha_texto, e.lugar, e.horas, e.ponente_nombre
             FROM constancias c
             JOIN curso_versiones cv ON cv.id = c.curso_version_id
             JOIN cursos cu          ON cu.id = cv.curso_id
             LEFT JOIN curso_ediciones e ON e.id = c.edicion_id
             WHERE c.verificacion_token = ?
             LIMIT 1",
            [$token]
        );

        if ($const) {
            Http::vista('verificar', [
                'clase'      => 'constancia',
                'tipo'       => $const['documento'] === 'reconocimiento' ? 'Reconocimiento de curso' : 'Constancia de curso',
                'folio'      => $const['folio'],
                'nombre'     => $const['nombre_impreso'],
                'fecha'      => $const['emitida_at'],
                'valido'     => !$const['anulada'],
                'curso'      => $const['curso'],
                'cursoDetalle' => implode(' · ', array_filter([
                    $const['fecha_texto'] ?: ($const['curso_fecha'] ? fecha_larga($const['curso_fecha']) : null),
                    $const['lugar'],
                    $const['horas'] ? $const['horas'] . ' horas' : null,
                    $const['ponente_nombre'] ? 'Ponente: ' . $const['ponente_nombre'] : null,
                ])),
                // En documentos de curso solo se muestra si la persona ha estado afiliada alguna vez:
                // un participante externo no tiene por qué ver "NO AFILIADO" en rojo.
                'afiliacion' => $this->haSidoAfiliado((int) $const['persona_id'])
                    ? $this->estadoAfiliacion((int) $const['persona_id']) : null,
            ]);
        }

        $this->noEncontrado();
    }

    /**
     * GET /verificar            → formulario
     * GET /verificar?folio=X    → busca el documento por su folio impreso
     * También responde las direcciones de los QR de 2026 (/afiliados/?id=FOLIO,
     * /delegados/index.php?id=FOLIO) para que ninguna credencial impresa se rompa.
     */
    public function buscar(): never
    {
        $folio = strtoupper(preg_replace('/\s+/', '', (string) ($_GET['folio'] ?? $_GET['id'] ?? '')));
        if ($folio === '') {
            Http::vista('verificar', ['clase' => 'buscar']);
        }
        if (strlen($folio) > 40 || !preg_match('/^[A-Z0-9-]+$/', $folio)) {
            $this->noEncontrado($folio);
        }

        // 1. Un documento con ese folio (credencial, constancia de afiliación, aval…)
        $doc = Db::uno("SELECT verificacion_token FROM documentos WHERE folio = ? AND anulado = 0 ORDER BY version DESC LIMIT 1", [$folio]);
        // 2. Una constancia o reconocimiento de curso
        $doc ??= Db::uno("SELECT verificacion_token FROM constancias WHERE folio = ? LIMIT 1", [$folio]);
        if ($doc) {
            Http::redirigir('/verificar/' . $doc['verificacion_token'], 302);
        }

        // 3. El folio de la afiliación (AFI): su credencial, o el registro si no hay documentos (2026 migrado)
        $f = Folios::interpretar($folio);
        $afil = $f && $f['anio'] ? Db::uno(
            "SELECT a.id, a.folio, a.anio, a.vigencia, a.estatus, a.tipo_credencial, a.grado, a.persona_id,
                    p.nombre_completo, e.nombre AS escuela
               FROM afiliaciones a JOIN personas p ON p.id = a.persona_id
               LEFT JOIN escuelas e ON e.id = a.escuela_id
              WHERE a.anio = ? AND a.serie = 'AFI' AND a.consecutivo = ?",
            [$f['anio'], $f['consecutivo']]) : null;
        if ($afil) {
            $cred = Db::uno("SELECT verificacion_token FROM documentos WHERE afiliacion_id = ? AND tipo = 'credencial' AND anulado = 0
                              ORDER BY version DESC LIMIT 1", [$afil['id']]);
            if ($cred) {
                Http::redirigir('/verificar/' . $cred['verificacion_token'], 302);
            }
            if (in_array($afil['estatus'], ['activa', 'vencida', 'baja'], true)) {
                Http::vista('verificar', [
                    'clase'    => 'afiliacion',
                    'tipo'     => 'Afiliación ' . $afil['anio'],
                    'folio'    => $afil['folio'],
                    'nombre'   => $afil['nombre_completo'],
                    'escuela'  => $afil['escuela'],
                    'grado'    => $afil['tipo_credencial'] ? 'Tipo ' . $afil['tipo_credencial'] . ', ' . $afil['grado'] : null,
                    'vigencia' => $afil['vigencia'],
                    'valido'   => $afil['estatus'] !== 'baja',
                    'afiliacion' => $this->estadoAfiliacion((int) $afil['persona_id']),
                ]);
            }
        }
        $this->noEncontrado($folio);
    }

    /**
     * Estado de afiliación HOY de una persona, según su afiliación más reciente.
     * Devuelve ['activa' => bool, 'texto' => string].
     */
    private function estadoAfiliacion(int $personaId): array
    {
        $a = Db::uno(
            "SELECT folio, estatus, vigencia
             FROM afiliaciones
             WHERE persona_id = ? AND estatus NOT IN ('pendiente','rechazada','duplicada')
             ORDER BY anio DESC
             LIMIT 1",
            [$personaId]
        );
        $activa = $a && $a['estatus'] === 'activa' && $a['vigencia'] && $a['vigencia'] >= date('Y-m-d');
        return [
            'activa' => $activa,
            'texto'  => $activa
                ? 'Afiliado activo · Folio ' . $a['folio'] . ' · Vigente hasta ' . fecha_larga($a['vigencia'])
                : 'NO AFILIADO actualmente',
        ];
    }

    private function haSidoAfiliado(int $personaId): bool
    {
        return (bool) Db::uno(
            "SELECT 1 FROM afiliaciones WHERE persona_id = ? AND estatus NOT IN ('pendiente','rechazada','duplicada') LIMIT 1",
            [$personaId]
        );
    }

    private function noEncontrado(string $folio = ''): never
    {
        Http::vista('verificar', ['clase' => 'no_encontrado', 'folioBuscado' => $folio], 404);
    }
}
