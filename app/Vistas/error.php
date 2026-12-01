<?php
$titulo = 'AMBA Nacional';
$noIndexar = true;
require __DIR__ . '/_layout_inicio.php';
?>
<section class="panel" style="max-width: 640px; margin: 0 auto">
  <div class="panel-cuerpo">
    <small style="font-weight:600; color: var(--oro-oscuro)">Error <?= (int) $codigo ?></small>
    <h1 style="margin:0; font-size: 28px"><?= e($mensaje) ?></h1>
    <p style="margin:0"><a href="/">Volver al inicio</a> o <a href="/verificar">verificar un documento</a>.</p>
  </div>
</section>
<?php require __DIR__ . '/_layout_fin.php'; ?>
