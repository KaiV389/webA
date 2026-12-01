<?php
$titulo = 'AMBA Nacional · Asociación Mexiquense de Boxeo Amateur';
$seccion = 'inicio';
require __DIR__ . '/_layout_inicio.php';
?>
<section class="panel" style="max-width: 760px; margin: 0 auto">
  <div class="panel-cuerpo">
    <h1 class="oro" style="margin:0; font-size: 34px; font-weight: 800">La nueva página de AMBA Nacional está en construcción</h1>
    <p style="margin:0">Mientras tanto, puedes comprobar aquí cualquier credencial, constancia, reconocimiento o aval emitido por AMBA.</p>
    <div class="filete" aria-hidden="true"><span></span></div>
    <form method="get" action="/verificar" style="display:flex; flex-wrap:wrap; gap:10px">
      <label for="folio" class="sr">Folio del documento</label>
      <input id="folio" name="folio" class="campo" style="flex: 1 1 260px; width:auto" placeholder="Ej. AMBA-27NAL-AFI001" autocomplete="off" required>
      <button class="boton boton-oro" type="submit">Verificar</button>
    </form>
  </div>
</section>
<?php require __DIR__ . '/_layout_fin.php'; ?>
