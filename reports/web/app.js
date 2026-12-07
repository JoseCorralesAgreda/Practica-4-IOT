import {localInput, parseInput, summarize, validateSnapshot} from './metrics.mjs';

const $ = id => document.getElementById(id);
const date = ms => new Intl.DateTimeFormat('es-BO', {timeZone: 'America/La_Paz',
  dateStyle: 'short', timeStyle: 'medium'}).format(ms);
let data = null, result = null, page = 0, following = true, polling = false;
let serverError = '', loadedVersion = null;
const firstSeen = new Map();
const PAGE_SIZE = 15;
const svgNS = 'http://www.w3.org/2000/svg';
function el(name, text, attrs = {}) {
  const node = document.createElementNS(svgNS, name);
  Object.entries(attrs).forEach(([k, v]) => node.setAttribute(k, String(v)));
  if (text !== null) node.textContent = text;
  return node;
}
function announce(message, error = false) {
  $('notice').textContent = message; $('notice').classList.toggle('error', error);
}
function createSVG(container, width, height, label) {
  const svg = el('svg', null, {viewBox: `0 0 ${width} ${height}`, role: 'img', 'aria-label': label});
  container.replaceChildren(svg); container.setAttribute('aria-label', label); return svg;
}
function drawTimeline() {
  const start = parseInput($('start').value), end = parseInput($('end').value);
  const width = Math.max(240, $('timeline').clientWidth), scale = value => Math.max(0, Math.min(width, width * (value - start) / Math.max(1, end - start)));
  const svg = createSVG($('timeline'), width, 62, `${result.segments.length} tramos de nivel observado; gris indica ausencia de cobertura`);
  svg.append(el('rect', null, {x: 0, y: 0, width, height: 24, rx: 4, fill: '#d8ded5'}));
  result.segments.forEach(s => svg.append(el('rect', null, {x: scale(s.start), y: 0,
    width: Math.max(0, scale(s.end) - scale(s.start)), height: 24, fill: s.low ? '#bd5c51' : '#488568'})));
  svg.append(el('text', date(start), {x: 0, y: 49}),
    el('text', date(end), {x: width, y: 49, 'text-anchor': 'end'}));
}
function drawChart() {
  const bins = result.bins;
  if (!bins.length) { $('chart').textContent = result.records.length ? 'No se registraron ciclos terminados en este período.' : 'Sin datos para calcular ciclos.'; return; }
  const width = Math.max(760, bins.length * 58), height = 235;
  const svg = createSVG($('chart'), width, height, `${result.total} ciclos: ${result.counts.edge} Edge y ${result.counts.voz} por voz`);
  svg.style.minWidth = `${width}px`;
  const max = Math.max(1, ...bins.map(b => b.edge + b.voz)), spacing = (width - 40) / bins.length;
  for (let i = 0; i <= 4; i++) {
    const y = 180 - i * 40;
    svg.append(el('line', null, {x1: 30, x2: width, y1: y, y2: y, stroke: '#e4e9e1'}));
  }
  bins.forEach((b, i) => {
    const x = 38 + i * spacing, edge = 155 * b.edge / max, voice = 155 * b.voz / max;
    const bar = el('g', null);
    bar.append(el('title', `${b.hour.replace('T', ' ')}: Edge ${b.edge}, voz ${b.voz}`));
    bar.append(el('rect', null, {x, y: 180 - edge, width: Math.min(30, spacing - 8), height: edge, fill: '#488568'}),
      el('rect', null, {x, y: 180 - edge - voice, width: Math.min(30, spacing - 8), height: voice, fill: '#697e9c'}));
    svg.append(bar, el('text', String(b.edge + b.voz), {x, y: 170 - edge - voice}),
      el('text', b.hour.slice(5, 10), {x, y: 202}), el('text', `${b.hour.slice(11)} h`, {x, y: 218}));
  });
  svg.append(el('text', 'Verde: Edge · Azul: voz', {x: width - 8, y: 12, 'text-anchor': 'end'}));
}
function table() {
  const events = [...result.events].reverse(), pages = Math.ceil(events.length / PAGE_SIZE);
  page = Math.max(0, Math.min(page, pages - 1));
  $('events').replaceChildren();
  events.slice(page * PAGE_SIZE, (page + 1) * PAGE_SIZE).forEach(r => {
    const tr = document.createElement('tr');
    [date(r.observedAtMs), r.event.actuator, `${r.event.from} → ${r.event.to}`,
      r.event.origin, r.messageId].forEach(text => { const td = document.createElement('td'); td.textContent = text; tr.append(td); });
    $('events').append(tr);
  });
  if (!events.length) { const tr = document.createElement('tr'), td = document.createElement('td');
    td.colSpan = 5; td.textContent = 'Sin eventos en el período.'; tr.append(td); $('events').append(tr); }
  $('page').textContent = `Página ${pages ? page + 1 : 0} de ${pages}`;
  $('prev').disabled = page === 0; $('next').disabled = page + 1 >= pages;
}
function render() {
  if (!data) return;
  try {
    const start = parseInput($('start').value), end = parseInput($('end').value), now = Date.now();
    result = summarize(data, $('thing').value, start, end, now);
    const coverage = start >= data.rangeStartMs - 999 && end <= data.rangeEndMs + 999;
    const stale = now - data.generatedAtMs > 45000;
    const warning = serverError || (!coverage ? 'El filtro supera la ventana exportada: no hay cobertura completa de esas fechas.' :
      stale ? 'La exportación tiene más de 45 segundos; no representa una actualización en vivo.' :
      data.provenance !== 'physical' ? 'Esta exportación no está acreditada como datos físicos del prototipo.' :
      'Datos del prototipo según declaración del operador. Comprueba la evidencia antes de concluir cumplimiento.');
    announce(warning, Boolean(serverError || !coverage));
    $('updated').textContent = `Exportación: ${date(data.generatedAtMs)}`;
    $('source').textContent = `Procedencia: ${{physical: 'prototipo (declarada)', synthetic: 'SINTÉTICA · no es evidencia', unverified: 'no verificada'}[data.provenance]}`;
    $('range').textContent = `Disponible: ${date(data.rangeStartMs)} — ${date(data.rangeEndMs)}. ${result.records.length} registros del filtro. Actualización del navegador cada 5 s.`;
    $('period-label').textContent = result.fresh ? 'Lectura reciente dentro del período' : 'Último dato histórico del período';
    $('level').textContent = !result.lastLevel ? 'Sin datos' : result.lastLevel.lowLevel ? 'Nivel bajo' : 'Suficiente';
    $('level').closest('.card').classList.toggle('low', Boolean(result.lastLevel?.lowLevel));
    $('level-detail').textContent = result.fresh ? 'Lectura reciente. Detección puntual, no porcentaje de volumen.' : 'Sin lectura reciente: este valor no confirma el nivel actual.';
    $('age').textContent = result.ageMs === null ? '—' : result.ageMs < -10000 ? 'Reloj inválido' :
      result.ageMs < 60000 ? `${Math.max(0, Math.floor(result.ageMs / 1000))} s` : `${Math.floor(result.ageMs / 60000)} min`;
    $('age-detail').textContent = result.lastLevel ? `Capturada: ${date(result.lastLevel.observedAtMs)}` : 'Sin muestra válida en el período.';
    $('descents').textContent = result.records.length ? String(result.descents) : '—';
    $('level-decision').textContent = !result.fresh ? 'Sin datos recientes: revisa conexión y última lectura antes de decidir una reposición.' :
      result.lastLevel.lowLevel ? 'El sensor indica nivel bajo: revisa el depósito y repón si corresponde. La dosificación continúa habilitada.' : 'El sensor detecta líquido a su altura. No permite estimar cuánta fragancia queda.';
    ['cycles', 'edge', 'voice'].forEach((id, i) => { $(id).textContent = result.records.length ?
      String([result.total, result.counts.edge, result.counts.voz][i]) : '—'; });
    $('mode').textContent = result.latest ? result.latest.automatic ? 'Automático' : 'Manual' : '—';
    $('interval').textContent = result.latest ? `Intervalo: ${result.latest.cooldownSeconds} s · último aplicado del período.` : 'Sin intervalo confirmado.';
    const notes = [
      result.lowSpanMs >= 48 * 3600000 ? 'Histórico: la secuencia de lecturas bajas cubre al menos 48 h sin huecos mayores a 180 s. Revisar reposición o sensor; no es una medición continua.' : 'No hay evidencia de una secuencia de lecturas bajas de al menos 48 h en esta ventana.',
      `${result.unknown.length} registros sin reloj en la exportación del dispositivo: no se asignan a fechas.`,
      `${result.gaps} huecos de más de 180 s. El gráfico deja de prolongar el estado después de ese plazo.`,
      `${result.dropped} descartes acumulados máximos por arranque observado (${result.boots} arranques). No equivale a pérdidas exclusivas del período.`,
      `${result.redStarts} arranques en rojo; no son descensos verde → rojo.`,
      `Exportación: ${data.quality?.expired ?? 0} vencidos y ${data.quality?.duplicates ?? 0} duplicados excluidos; ${data.query?.readUnits ?? 0} unidades de lectura.`,
      !result.records.length ? 'Sin registros fechados: no interpretar ausencia como cero actividad.' :
        'El conteo representa eventos registrados, no prueba entrega de todos los eventos físicos.'
    ];
    $('quality-list').replaceChildren(...notes.map(text => { const li = document.createElement('li'); li.textContent = text; return li; }));
    drawTimeline(); drawChart(); table();
    $('download').disabled = false;
    // Primera aparición en esta sesión del navegador; no equivale a tiempo de almacenamiento.
    for (const r of result.records) {
      const key = `${r.thingName}/${r.messageId}`;
      if (!firstSeen.has(key)) firstSeen.set(key, now);
    }
    if (firstSeen.size > 50000) firstSeen.clear();
  } catch (error) { announce(error.message, true); $('download').disabled = true; }
}
async function poll() {
  if (polling) return;
  polling = true;
  try {
    const [response, statusResponse] = await Promise.all([
      fetch('data/snapshot.json', {cache: 'no-store', signal: AbortSignal.timeout(4000)}),
      fetch('data/status.json', {cache: 'no-store', signal: AbortSignal.timeout(4000)})]);
    if (!response.ok) throw new Error('No hay una exportación disponible. Ejecuta el exportador de datos.');
    const candidate = validateSnapshot(await response.json());
    if (candidate.generatedAtMs > Date.now() + 10000) throw new Error('La fecha de exportación está en el futuro. Revisa el reloj.');
    if (statusResponse.ok) {
      const status = await statusResponse.json();
      serverError = status.ok === false ? 'La última extracción falló. Se conserva el último reporte válido.' : '';
    } else serverError = 'No se pudo verificar el estado de la última extracción.';
    data = candidate;
    if (loadedVersion !== data.generatedAtMs) {
      const previous = $('thing').value;
      $('thing').replaceChildren(...data.things.map(t => { const option = document.createElement('option'); option.value = t; option.textContent = t; return option; }));
      if (data.things.includes(previous)) $('thing').value = previous;
      if (following || loadedVersion === null) {
        $('start').value = localInput(data.rangeStartMs); $('end').value = localInput(Math.ceil(data.rangeEndMs / 1000) * 1000);
      }
      ['thing', 'start', 'end', 'apply', 'latest'].forEach(id => { $(id).disabled = false; });
      loadedVersion = data.generatedAtMs;
    }
    render();
  } catch (error) {
    serverError = error.name === 'TimeoutError' ? 'El servidor local no responde; se conserva la última vista disponible.' : error.message;
    if (data) render(); else announce(serverError, true);
  } finally { polling = false; }
}
$('filters').addEventListener('submit', event => { event.preventDefault(); following = false; page = 0; render(); });
$('latest').addEventListener('click', () => { following = true; page = 0;
  $('start').value = localInput(data.rangeStartMs); $('end').value = localInput(Math.ceil(data.rangeEndMs / 1000) * 1000); render(); });
$('prev').addEventListener('click', () => { page -= 1; table(); });
$('next').addEventListener('click', () => { page += 1; table(); });
$('download').addEventListener('click', () => {
  const exported = {exportVersion: 1, provenance: data.provenance, generatedAtMs: data.generatedAtMs,
    downloadedAtMs: Date.now(), thingName: $('thing').value,
    rangeStartMs: parseInput($('start').value), rangeEndMs: parseInput($('end').value),
    records: result.records, unknownClockRecords: result.unknown,
    browserFirstSeen: result.records.map(r => ({thingName: r.thingName, messageId: r.messageId,
      firstSeenAtMs: firstSeen.get(`${r.thingName}/${r.messageId}`)}))};
  const url = URL.createObjectURL(new Blob([JSON.stringify(exported, null, 2)], {type: 'application/json'}));
  const a = document.createElement('a'); a.href = url; a.download = 'ambientador-reporte-filtrado.json'; a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
window.addEventListener('resize', () => { if (result) drawTimeline(); });
poll(); setInterval(poll, 5000);
