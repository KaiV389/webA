<?php
declare(strict_types=1);

namespace App\Controladores\Api;

use App\Core\ApiAuth;
use App\Core\ErrorNegocio;
use App\Core\Http;
use App\Servicios\Cursos;

/**
 * Cursos impartidos y sus reconocimientos/constancias (Apps Script de la Sheet del examen).
 *   POST /api/cursos/ediciones                  registrar o actualizar una edición
 *   POST /api/constancias                       emitir a una persona (idempotente)
 *   POST /api/constancias/{token}/pdf           guardar la liga del PDF
 */
final class CursosController
{
    public function edicion(): never
    {
        ApiAuth::requerir('cursos.emitir');
        Http::json(['ok' => true] + (new Cursos())->edicion(Http::cuerpoJson()));
    }

    public function emitir(): never
    {
        ApiAuth::requerir('cursos.emitir');
        Http::json(['ok' => true] + (new Cursos())->emitir(Http::cuerpoJson()));
    }

    public function guardarPdf(string $token): never
    {
        ApiAuth::requerir('cursos.emitir');
        if (!preg_match('/^[a-f0-9]{32}$/', $token)) {
            throw new ErrorNegocio('Token no válido', 400);
        }
        $url = trim((string) (Http::cuerpoJson()['pdf_url'] ?? ''));
        if (!preg_match('#^https://#', $url)) {
            throw new ErrorNegocio('pdf_url debe ser una liga https', 422);
        }
        (new Cursos())->guardarPdf($token, $url);
        Http::json(['ok' => true]);
    }
}
