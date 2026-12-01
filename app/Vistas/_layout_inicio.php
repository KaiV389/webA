<?php
/** Encabezado común. Variables: $titulo, $descripcion (opcional), $noIndexar (opcional), $seccion (opcional) */
$titulo = $titulo ?? 'AMBA Nacional';
$descripcion = $descripcion ?? 'Asociación Mexiquense de Boxeo Amateur: afiliaciones, eventos, cursos AMBA Core y verificación de documentos.';
$seccion = $seccion ?? '';
?><!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title><?= e($titulo) ?></title>
<meta name="description" content="<?= e($descripcion) ?>">
<meta property="og:title" content="<?= e($titulo) ?>">
<meta property="og:description" content="<?= e($descripcion) ?>">
<meta property="og:type" content="website">
<meta name="theme-color" content="#06180F">
<meta name="robots" content="<?= !empty($noIndexar) ? 'noindex' : 'index,follow' ?>">
<link rel="icon" type="image/png" href="/favicon.png">
<link rel="preload" href="/assets/fonts/cinzel-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/base.css">
</head>
<body>
<header class="barra">
  <div class="contenedor">
    <a class="marca" href="/">
      <img src="/assets/img/logo_amba.png" alt="" width="48" height="48">
      <span><strong class="oro">AMBA NACIONAL</strong><small>Asociación Mexiquense de Boxeo Amateur</small></span>
    </a>
    <nav class="menu" aria-label="Principal">
      <a href="/" <?= $seccion === 'inicio' ? 'aria-current="page"' : '' ?>>Inicio</a>
      <a href="/verificar" <?= $seccion === 'verificar' ? 'aria-current="page"' : '' ?>>Verificar un documento</a>
    </nav>
  </div>
</header>
<div class="cinta" aria-hidden="true"></div>
<main class="contenido contenedor">
