/**
 * ══════════════════════════════════════════════════════════════════
 *  AMBA Core — Reconocimientos y constancias de curso
 *  Va en el Apps Script de la Sheet de respuestas del EXAMEN del curso
 *  (Google Forms en modo cuestionario). Una Sheet por cada vez que se
 *  imparte el curso; para la siguiente, se copia el Form y su Sheet.
 *
 *  Uso:
 *   1. Menú 🎓 AMBA Core → Preparar hoja: crea la pestaña "Curso".
 *   2. Llena la pestaña "Curso" (clave, fecha, lugar, calificación mínima…).
 *   3. Menú → Registrar el curso: lo da de alta en el sistema.
 *   4. Cuando terminen el examen: Menú → Emitir reconocimientos.
 *      Solo se emiten a quienes alcanzan la calificación mínima; a cada uno
 *      le llega su PDF con folio y QR por correo. Se puede correr varias
 *      veces: nadie recibe dos.
 *
 *  Curso sin examen (solo asistencia): deja vacía la calificación mínima
 *  y usa una hoja con Nombre completo, CURP y Correo.
 *
 *  Propiedades del script (las mismas que en la Sheet 2027):
 *    API_AMBA_URL, API_AMBA_TOKEN, PDF_SERVICE_URL, PDF_SERVICE_TOKEN, NOTIF_EMAIL
 * ══════════════════════════════════════════════════════════════════
 */

const RC = {
  HOJA_CURSO: 'Curso',
  CARPETA: 'AMBA_Core',
  MINUTOS: 4.5,
  CAMPOS: [   // [etiqueta en la pestaña Curso, llave, valor de ejemplo, ayuda]
    ['Clave del curso', 'curso', 'CUEM', 'CUEM, OFICIALES-RING, MANAGER-PRO… o una nueva'],
    ['Nombre del curso (solo si es nuevo)', 'curso_nombre', '', 'Ej. Psicología del Deporte'],
    ['Fecha (último día, AAAA-MM-DD)', 'fecha', '', 'Ej. 2026-12-14'],
    ['Fecha como debe aparecer (opcional)', 'fecha_texto', '', 'Ej. 13 y 14 de diciembre de 2026'],
    ['Lugar', 'lugar', '', 'Ej. Coyotepec, Estado de México · o "En línea"'],
    ['Horas', 'horas', '', 'Si se deja vacío, usa las del catálogo'],
    ['Documento', 'documento', 'constancia', 'constancia (con examen) o reconocimiento (asistencia)'],
    ['Calificación mínima (sobre 10)', 'calificacion_minima', '8', 'Vacío = sin examen, se emite a todos'],
    ['¿Incluye práctica? (sí/no)', 'practico', 'no', 'no = "conocimientos teóricos"; sí = "teóricos y prácticos"'],
    ['Emitir al responder (sí/no)', 'auto', 'no', 'sí = al enviar el examen, si aprueba, le llega su documento al momento'],
    ['Ponente: nombre (opcional)', 'ponente_nombre', '', 'Solo si hay ponente externo'],
    ['Ponente: cargo', 'ponente_cargo', 'Ponente', ''],
    ['Ponente: institución', 'ponente_institucion', '', 'Vacío = no se imprime'],
    ['Ponente: liga de su firma (imagen)', 'ponente_firma_url', '', 'Liga de Drive a un PNG; opcional'],
    ['Edición (lo llena el sistema)', 'edicion_id', '', 'No modificar'],
  ],
  COL: { estatus: 'Estatus RC', folio: 'Folio RC', pdf: 'PDF RC', calif: 'Calificación RC' },
};

function onOpen() {
  SpreadsheetApp.getUi().createMenu('🎓 AMBA Core')
    .addItem('1. Preparar hoja', 'prepararHojaRC')
    .addItem('2. Registrar el curso', 'registrarCursoRC')
    .addItem('3. Emitir reconocimientos', 'emitirRC')
    .addSeparator()
    .addItem('Reenviar el correo de una fila…', 'reenviarRC')
    .addToUi();
}

// ── 1. Pestaña de configuración ───────────────────────────────────
function prepararHojaRC() {
  const ss = SpreadsheetApp.getActive();
  let h = ss.getSheetByName(RC.HOJA_CURSO);
  if (!h) {
    h = ss.insertSheet(RC.HOJA_CURSO);
    h.getRange(1, 1, 1, 3).setValues([['Dato', 'Valor', 'Ayuda']]).setFontWeight('bold')
      .setBackground('#0B3B24').setFontColor('#FFFFFF');
    h.getRange(2, 1, RC.CAMPOS.length, 3).setValues(RC.CAMPOS.map(c => [c[0], c[2], c[3]]));
    h.getRange(2, 2, RC.CAMPOS.length, 1).setNumberFormat('@');   // fechas como texto
    h.setColumnWidth(1, 260); h.setColumnWidth(2, 280); h.setColumnWidth(3, 360);
    h.getRange(RC.CAMPOS.length + 1, 1, 1, 3).setFontColor('#999999');
  }
  const r = respuestasRC_();
  [RC.COL.estatus, RC.COL.folio, RC.COL.calif, RC.COL.pdf].forEach(n => colRC_(r, n));
  alertaRC_('✅ Listo. Llena la pestaña "Curso" y luego usa "2. Registrar el curso".');
}

function leerCursoRC_() {
  const h = SpreadsheetApp.getActive().getSheetByName(RC.HOJA_CURSO);
  if (!h) throw new Error('Primero usa "1. Preparar hoja".');
  const v = h.getRange(2, 1, RC.CAMPOS.length, 2).getDisplayValues();
  const d = {};
  RC.CAMPOS.forEach((c, i) => d[c[1]] = String(v[i][1] || '').trim());
  d._hoja = h;
  return d;
}

// ── 2. Registrar la edición ───────────────────────────────────────
function registrarCursoRC() {
  const d = leerCursoRC_();
  if (!d.curso) throw new Error('Falta la clave del curso en la pestaña "Curso".');
  if (!d.fecha) throw new Error('Falta la fecha en la pestaña "Curso" (por ejemplo 2026-12-14).');
  const r = apiRC_('/api/cursos/ediciones', {
    curso: d.curso, curso_nombre: d.curso_nombre, fecha: d.fecha, fecha_texto: d.fecha_texto,
    lugar: d.lugar, horas: d.horas, documento: (d.documento || 'constancia').toLowerCase(),
    calificacion_minima: d.calificacion_minima, practico: d.practico,
    ponente: d.ponente_nombre ? { nombre: d.ponente_nombre, cargo: d.ponente_cargo,
                                  institucion: d.ponente_institucion, firma_url: d.ponente_firma_url } : null,
  });
  d._hoja.getRange(1 + RC.CAMPOS.findIndex(c => c[1] === 'edicion_id') + 1, 2).setValue(String(r.edicion_id));

  // Emisión automática al responder: se activa o desactiva según la pestaña "Curso"
  for (const t of ScriptApp.getProjectTriggers()) {
    if (t.getHandlerFunction() === 'alResponderRC') ScriptApp.deleteTrigger(t);
  }
  const auto = siRC_(d.auto);
  if (auto) ScriptApp.newTrigger('alResponderRC').forSpreadsheet(SpreadsheetApp.getActive()).onFormSubmit().create();

  alertaRC_('✅ Curso ' + (r.actualizada ? 'actualizado' : 'registrado') + ': ' + r.curso_nombre + ' (' + r.fecha + ').\n\n' +
            (auto ? 'Emisión AUTOMÁTICA activada: cada quien que apruebe recibe su documento al enviar el examen.\n' +
                    'Las respuestas que ya estaban se emiten con "3. Emitir reconocimientos".'
                  : 'Emite cuando quieras con "3. Emitir reconocimientos".'));
}

// ── 3. Emitir ─────────────────────────────────────────────────────
function emitirRC() {
  const res = emitir_({});
  if (!res) return;
  alertaRC_('Emitidos: ' + res.emitidos + (res.ya ? '\nYa tenían folio (reenviados): ' + res.ya : '') +
            '\nNo acreditan: ' + res.no + (res.errores.length ? '\n\n' + res.errores.join('\n') : ''));
}

/** Disparador: al enviar el examen (solo si "Emitir al responder" = sí). */
function alResponderRC(e) {
  let fila;
  try { fila = e.range.getRow(); } catch (err) { return; }
  const curso = leerCursoRC_();
  if (!siRC_(curso.auto) || !curso.edicion_id) return;
  const res = emitir_({ soloFila: fila, esperar: true });
  if (res && (res.errores.length || res.sinCorreo)) {
    avisarRC_('Constancia con pendiente — fila ' + fila,
      (res.sinCorreo ? 'Se emitió pero no tiene correo: la liga del PDF está en la columna "' + RC.COL.pdf + '".\n' : '') +
      res.errores.join('\n'));
  }
}

function emitir_(op) {
  const candado = LockService.getScriptLock();
  if (op.esperar) { try { candado.waitLock(120000); } catch (e) { return null; } }
  else if (!candado.tryLock(1000)) { alertaRC_('Ya hay una emisión en curso.'); return null; }
  const inicio = Date.now();
  const res = { emitidos: 0, ya: 0, no: 0, sinCorreo: 0, errores: [] };
  try {
    const curso = leerCursoRC_();
    if (!curso.edicion_id) throw new Error('Primero usa "2. Registrar el curso".');
    const minimo = curso.calificacion_minima === '' ? null : Number(curso.calificacion_minima);
    const hoja = respuestasRC_();
    const datos = hoja.getDataRange().getValues();
    const h = datos[0].map(x => normRC_(x));
    const j = {
      nombre: buscarColRC_(h, ['nombre completo', 'nombre']),
      curp: buscarColRC_(h, ['curp']),
      correo: buscarColRC_(h, ['direccion de correo electronico', 'correo electronico', 'correo']),
      punt: buscarColRC_(h, ['puntuacion', 'score']),
      folio: colRC_(hoja, RC.COL.folio) - 1,
    };
    if (j.nombre === -1) throw new Error('No encontré la columna del nombre completo.');
    if (minimo !== null && j.punt === -1) throw new Error('Hay calificación mínima pero no encontré la columna "Puntuación". ¿El Form está en modo cuestionario?');

    for (let i = 1; i < datos.length; i++) {
      if (op.soloFila && i + 1 !== op.soloFila) continue;
      if ((Date.now() - inicio) / 60000 > RC.MINUTOS) { res.errores.push('⏳ Se acabó el tiempo: vuelve a usar "Emitir" para seguir.'); break; }
      const fila = datos[i];
      const nombre = String(fila[j.nombre] || '').trim();
      if (!nombre || String(fila[j.folio] || '').trim()) continue;   // vacía o ya emitida

      const calif = j.punt === -1 ? null : califRC_(fila[j.punt]);
      escribirRC_(hoja, i + 1, { calif: calif === null ? '' : calif });
      if (minimo !== null && (calif === null || calif < minimo)) {
        escribirRC_(hoja, i + 1, { estatus: 'NO ACREDITA' }); res.no++; continue;
      }
      try {
        const d = apiRC_('/api/constancias', {
          edicion_id: Number(curso.edicion_id), nombre: nombre,
          curp: j.curp === -1 ? '' : String(fila[j.curp] || ''),
          correo: j.correo === -1 ? '' : String(fila[j.correo] || ''),
          calificacion: calif, respuesta_form: { fila: i + 1 },
        });
        const pdf = pdfRC_(d);
        const archivo = guardarRC_(curso, d, pdf);
        apiRC_('/api/constancias/' + d.token + '/pdf', { pdf_url: archivo.getUrl() });
        const correo = (j.correo === -1 ? '' : String(fila[j.correo] || '').trim()) || d.correo;
        if (correo) correoRC_(correo, d, pdf);
        escribirRC_(hoja, i + 1, { estatus: correo ? 'ENVIADO' : 'SIN CORREO', folio: d.folio, pdf: archivo.getUrl() });
        if (!correo) res.sinCorreo++;
        d.resultado === 'ya_emitida' ? res.ya++ : res.emitidos++;
      } catch (e) {
        escribirRC_(hoja, i + 1, { estatus: 'ERROR: ' + e.message.slice(0, 120) });
        res.errores.push('Fila ' + (i + 1) + ': ' + e.message);
      }
    }
  } finally { candado.releaseLock(); }
  return res;
}

function siRC_(v) { return ['si', 'sí', 's', 'yes', '1', 'true', 'x'].indexOf(String(v || '').trim().toLowerCase()) !== -1; }

function avisarRC_(asunto, texto) {
  try {
    GmailApp.sendEmail(propRC_('NOTIF_EMAIL'), '[AMBA Core] ' + asunto.replace(/[\uD800-\uDFFF]/g, ''), texto || asunto);
  } catch (e) { Logger.log('No se pudo avisar: ' + e.message); }
}

function reenviarRC() {
  const ui = SpreadsheetApp.getUi();
  const r = ui.prompt('Reenviar', 'Número de fila:', ui.ButtonSet.OK_CANCEL);
  if (r.getSelectedButton() !== ui.Button.OK) return;
  const fila = parseInt(r.getResponseText(), 10);
  const hoja = respuestasRC_();
  const jf = colRC_(hoja, RC.COL.folio);
  hoja.getRange(fila, jf).setValue('');            // se vuelve a pedir: la API devuelve el mismo folio
  emitirRC();
}

// ── Piezas ────────────────────────────────────────────────────────
function pdfRC_(d) {
  const resp = UrlFetchApp.fetch(propRC_('PDF_SERVICE_URL') + '/reconocimiento', {
    method: 'post', contentType: 'application/json', muteHttpExceptions: true,
    headers: { 'X-AMBA-Token': propRC_('PDF_SERVICE_TOKEN') },
    payload: JSON.stringify({
      documento: d.documento, curso: d.curso, horas: d.horas, practico: !!d.practico, nombre: d.nombre,
      lugar: d.lugar || '', fecha_texto: d.fecha_texto || '', firmantes: d.firmantes,
      folio: d.folio, qr_url: d.url_verificar,
    }),
  });
  if (resp.getResponseCode() !== 200) throw new Error('Servicio PDF ' + resp.getResponseCode() + ': ' + resp.getContentText().slice(0, 200));
  const p = JSON.parse(resp.getContentText()).pdfs[0];
  return Utilities.newBlob(Utilities.base64Decode(p.base64), 'application/pdf', d.folio + ' — ' + d.nombre + '.pdf');
}

function guardarRC_(curso, d, blob) {
  const raizIt = DriveApp.getFoldersByName(RC.CARPETA);
  const raiz = raizIt.hasNext() ? raizIt.next() : DriveApp.createFolder(RC.CARPETA);
  const nombre = d.curso_clave + ' ' + d.fecha;
  const subIt = raiz.getFoldersByName(nombre);
  const sub = subIt.hasNext() ? subIt.next() : raiz.createFolder(nombre);
  const prev = sub.getFilesByName(blob.getName());
  while (prev.hasNext()) prev.next().setTrashed(true);
  const f = sub.createFile(blob);
  f.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
  return f;
}

function correoRC_(correo, d, blob) {
  const tipo = d.documento === 'reconocimiento' ? 'reconocimiento' : 'constancia';
  const texto = 'Hola ' + d.nombre + ',\n\n¡Felicidades! 🎓 Adjuntamos tu ' + tipo + ' del curso "' + d.curso + '"' +
    (d.fecha_texto ? ' (' + d.fecha_texto + ')' : '') + '.\n\nFolio: ' + d.folio +
    '\n\nCualquiera puede comprobar que es auténtico escaneando su QR o en:\n' + d.url_verificar +
    '\n\nGracias por formarte con AMBA Core.\n\nAsociación Mexiquense de Boxeo Amateur\nAMBA Nacional';
  const html = '<div style="font-family:Arial,sans-serif;font-size:14px;line-height:1.5;color:#222">' +
    texto.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/(https:\/\/\S+)/g, '<a href="$1">$1</a>').replace(/\n/g, '<br>') + '</div>';
  GmailApp.sendEmail(correo, 'Tu ' + tipo + ' — ' + d.curso + ' · AMBA Core', texto, {
    attachments: [blob], name: 'AMBA Nacional',
    htmlBody: html.replace(/[\uD800-\uDBFF][\uDC00-\uDFFF]/g, p => '&#x' + p.codePointAt(0).toString(16) + ';'),
  });
}

/** "9 / 10", "45 / 50" o 9 → calificación sobre 10 (un decimal). */
function califRC_(v) {
  const s = String(v == null ? '' : v).replace(',', '.');
  const m = s.match(/([\d.]+)\s*\/\s*([\d.]+)/);
  if (m && Number(m[2]) > 0) return Math.round(Number(m[1]) / Number(m[2]) * 100) / 10;
  const n = Number(s);
  return s.trim() !== '' && !isNaN(n) ? n : null;
}

function apiRC_(ruta, cuerpo) {
  const token = propRC_('API_AMBA_TOKEN');
  const resp = UrlFetchApp.fetch(propRC_('API_AMBA_URL') + ruta, {
    method: 'post', contentType: 'application/json', muteHttpExceptions: true,
    headers: { Authorization: 'Bearer ' + token, 'X-AMBA-Token': token },
    payload: JSON.stringify(cuerpo),
  });
  let j = {}; try { j = JSON.parse(resp.getContentText()); } catch (e) {}
  if (resp.getResponseCode() !== 200 || !j.ok) throw new Error((j.error || ('HTTP ' + resp.getResponseCode())));
  return j;
}

function respuestasRC_() {
  const ss = SpreadsheetApp.getActive();
  return ss.getSheets().find(s => s.getFormUrl()) || ss.getSheets().find(s => s.getName() !== RC.HOJA_CURSO);
}

function colRC_(hoja, nombre) {
  const h = hoja.getRange(1, 1, 1, Math.max(hoja.getLastColumn(), 1)).getValues()[0].map(x => String(x).trim());
  let j = h.indexOf(nombre);
  if (j === -1) { j = h.filter(x => x !== '').length; hoja.getRange(1, j + 1).setValue(nombre).setFontWeight('bold'); }
  return j + 1;
}

function escribirRC_(hoja, fila, d) {
  const m = { estatus: RC.COL.estatus, folio: RC.COL.folio, pdf: RC.COL.pdf, calif: RC.COL.calif };
  Object.keys(d).forEach(k => hoja.getRange(fila, colRC_(hoja, m[k])).setValue(d[k]));
  SpreadsheetApp.flush();
}

function buscarColRC_(h, opciones) {
  for (const o of opciones) { const j = h.findIndex(x => x === o); if (j !== -1) return j; }
  for (const o of opciones) { const j = h.findIndex(x => x.indexOf(o) !== -1); if (j !== -1) return j; }
  return -1;
}

function normRC_(s) {
  return String(s == null ? '' : s).normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/\s+/g, ' ').trim();
}

function propRC_(k) {
  const v = PropertiesService.getScriptProperties().getProperty(k);
  if (!v) throw new Error('Falta la propiedad del script: ' + k);
  return v.trim().replace(/\/+$/, '');
}

function alertaRC_(m) { Logger.log(m); try { SpreadsheetApp.getUi().alert(m); } catch (e) {} }
