<?php
/** Verificación de documentos por QR o folio. $clase: buscar | documento | constancia | afiliacion | no_encontrado */
$titulo = 'Verificar un documento · AMBA Nacional';
$noIndexar = $clase !== 'buscar';
$seccion = 'verificar';
require __DIR__ . '/_layout_inicio.php';

$icono_bien = '<svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="#E6C574" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l7 3v6c0 4.5-3 7.6-7 9-4-1.4-7-4.5-7-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/></svg>';
$icono_mal = '<svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M15 9l-6 6M9 9l6 6"/></svg>';
?>
<div class="verif">
  <section class="verif-principal panel" aria-live="polite">

<?php if ($clase === 'buscar'): ?>
    <div class="panel-cuerpo">
      <h1 style="margin:0; font-size: 30px">Verificar un documento</h1>
      <p style="margin:0">Escribe el folio impreso en la credencial, constancia, reconocimiento o aval. También puedes escanear su código QR con la cámara de tu teléfono.</p>
      <form method="get" action="/verificar" style="display:flex; flex-wrap:wrap; gap:10px">
        <label for="folio" class="sr">Folio del documento</label>
        <input id="folio" name="folio" class="campo" style="flex: 1 1 260px; width:auto" placeholder="Ej. AMBA-27NAL-AFI001" autocomplete="off" required>
        <button class="boton boton-verde" type="submit">Verificar</button>
      </form>
    </div>

<?php elseif ($clase === 'no_encontrado'): ?>
    <div class="veredicto veredicto-mal">
      <?= $icono_mal ?>
      <div><strong>No encontrado</strong><span>Este código o folio no corresponde a ningún documento de AMBA.</span></div>
    </div>
    <div class="panel-cuerpo">
      <?php if (!empty($folioBuscado)): ?><p style="margin:0">Buscaste: <strong><?= e($folioBuscado) ?></strong></p><?php endif; ?>
      <p style="margin:0">Revisa que el QR esté completo o que el folio esté bien escrito. Si el problema sigue, el documento podría no ser auténtico: avísanos a <a href="mailto:coordinacion@ambanacional.org">coordinacion@ambanacional.org</a>.</p>
    </div>

<?php else: ?>
    <?php if ($valido): ?>
      <div class="veredicto veredicto-bien">
        <?= $icono_bien ?>
        <div><strong class="oro">Documento válido</strong><span>Emitido por AMBA Nacional y registrado en su sistema</span></div>
      </div>
    <?php else: ?>
      <div class="veredicto veredicto-mal">
        <?= $icono_mal ?>
        <div><strong><?= $clase === 'afiliacion' ? 'Afiliación dada de baja' : 'Documento anulado' ?></strong><span>Este documento ya no tiene validez.</span></div>
      </div>
    <?php endif; ?>

    <div class="panel-cuerpo">
      <div class="doc-tipo">
        <?php if ($clase === 'constancia'): ?><img src="/assets/img/logo_core.png" alt="AMBA Core"><?php endif; ?>
        <div>
          <small><?= e($tipo) ?></small>
          <h1><?= e(!empty($curso) ? $curso : ($nombre ?? $tipo)) ?></h1>
        </div>
      </div>
      <div class="filete" aria-hidden="true"><span></span></div>

      <dl class="datos">
        <?php if (!empty($curso) && !empty($nombre)): ?>
          <div><dt><?= $clase === 'constancia' ? 'Otorgada a' : 'Nombre' ?></dt><dd class="nombre"><?= e($nombre) ?></dd></div>
        <?php elseif (!empty($nombre) && $clase !== 'afiliacion'): ?>
          <div><dt><?= e($etiquetaNombre ?? 'Nombre') ?></dt><dd class="nombre"><?= e($nombre) ?></dd></div>
        <?php endif; ?>
        <div><dt>Folio</dt><dd><?= e($folio) ?></dd></div>
        <?php if (!empty($cursoDetalle)): ?><div><dt>Fecha, lugar y duración</dt><dd style="font-weight:400"><?= e($cursoDetalle) ?></dd></div><?php endif; ?>
        <?php if (!empty($escuela)): ?><div><dt>Escuela</dt><dd><?= e($escuela) ?></dd></div><?php endif; ?>
        <?php if (!empty($grado)): ?><div><dt>Credencial</dt><dd><?= e($grado) ?></dd></div><?php endif; ?>
        <?php if (!empty($evento)): ?><div><dt>Evento</dt><dd><?= e($evento) ?><?php if (!empty($eventoFecha)): ?><small><?= e(fecha_larga($eventoFecha)) ?></small><?php endif; ?></dd></div><?php endif; ?>
        <?php if (!empty($nivel)): ?><div><dt>Nivel de aval</dt><dd><?= e($nivel) ?></dd></div><?php endif; ?>
        <?php if (!empty($autorizadoPor)): ?><div><dt>Autorizado por</dt><dd><?= e($autorizadoPor) ?></dd></div><?php endif; ?>
        <?php if (!empty($fecha)): ?><div><dt>Emitido</dt><dd style="font-weight:400"><?= e(fecha_larga($fecha)) ?></dd></div><?php endif; ?>
        <?php if (!empty($vigencia)): ?><div><dt>Vigencia</dt><dd style="font-weight:400">Hasta el <?= e(fecha_larga($vigencia)) ?></dd></div><?php endif; ?>
      </dl>

      <?php if (!empty($afiliacion)): ?>
        <p class="estado <?= $afiliacion['activa'] ? 'estado-activo' : 'estado-inactivo' ?>" style="margin:0"><?= e($afiliacion['texto']) ?></p>
      <?php endif; ?>
      <?php if ($clase === 'constancia' && !empty($afiliacion)): ?>
        <p class="leyenda">La validez de este documento no implica afiliación activa; el estado de afiliación es el de hoy.</p>
      <?php endif; ?>
    </div>
<?php endif; ?>
  </section>

  <aside class="verif-lateral">
    <?php if ($clase !== 'buscar'): ?>
    <form class="panel caja" method="get" action="/verificar">
      <h2><label for="folio2">Verificar otro documento</label></h2>
      <input id="folio2" name="folio" class="campo" placeholder="Folio, p. ej. AMBA-27NAL-CRE015" autocomplete="off" required>
      <button class="boton boton-verde" type="submit">Verificar</button>
    </form>
    <?php endif; ?>
    <div class="panel caja">
      <h2>¿Algo no coincide?</h2>
      <p style="margin:0">Si los datos de esta página no son iguales a los del documento impreso, pudo ser alterado. Avísanos:</p>
      <a href="mailto:coordinacion@ambanacional.org">coordinacion@ambanacional.org</a>
    </div>
  </aside>
</div>
<?php require __DIR__ . '/_layout_fin.php'; ?>
