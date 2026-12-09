// Funciones puras: milisegundos UTC; Bolivia UTC-4, sin depender de la zona del PC.
export const OFFSET_MS = -4 * 3600000;
export const FRESH_MS = 180000;
export function localInput(ms) {
  return new Date(ms + OFFSET_MS).toISOString().slice(0, 19);
}
export function parseInput(value) {
  if (!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?$/.test(value)) return NaN;
  return Date.parse(`${value}-04:00`);
}
export function validateSnapshot(data) {
  if (!data || data.exportVersion !== 1 || data.complete !== true ||
      !Array.isArray(data.records) || data.records.length > 50000 ||
      !Array.isArray(data.things) || !data.things.length ||
      !data.things.every(t => typeof t === 'string' && /^[A-Za-z0-9:_-]{1,128}$/.test(t)) ||
      !Number.isSafeInteger(data.generatedAtMs) || !Number.isSafeInteger(data.rangeStartMs) ||
      !Number.isSafeInteger(data.rangeEndMs) || data.rangeStartMs > data.rangeEndMs ||
      !['physical', 'synthetic', 'unverified'].includes(data.provenance)) {
    throw new Error('El archivo no cumple el contrato de exportación completa.');
  }
  for (const r of data.records) {
    if (!r || !data.things.includes(r.thingName) || typeof r.messageId !== 'string' ||
        !/^p4-[a-f0-9]{24}-[1-9][0-9]{0,9}$/.test(r.messageId) ||
        !Number.isSafeInteger(r.observedAtMs) || !Number.isSafeInteger(r.expiresAt) ||
        typeof r.clockKnown !== 'boolean' || typeof r.levelReady !== 'boolean' ||
        typeof r.lowLevel !== 'boolean' || typeof r.automatic !== 'boolean' ||
        !Number.isSafeInteger(r.droppedRecords) || r.droppedRecords < 0 ||
        !Number.isSafeInteger(r.cooldownSeconds) || r.cooldownSeconds < 5 ||
        r.cooldownSeconds > 86400 || !['reading', 'event'].includes(r.recordKind) ||
        (r.recordKind === 'event' && (!r.event ||
          !['servo', 'motor', 'rgb'].includes(r.event.actuator) ||
          !['edge', 'voz'].includes(r.event.origin) || typeof r.event.from !== 'string' ||
          typeof r.event.to !== 'string'))) {
      throw new Error('Hay un registro inválido. Conservar la última exportación válida.');
    }
  }
  return data;
}
export function summarize(data, thing, start, end, now = Date.now()) {
  if (!data.things.includes(thing) || !Number.isFinite(start) || !Number.isFinite(end) || start > end) {
    throw new Error('Selecciona un dispositivo y un rango de fechas válido.');
  }
  const ids = new Set();
  const all = data.records.filter(r => {
    const key = `${r.thingName}/${r.messageId}`;
    if (r.thingName !== thing || r.expiresAt * 1000 <= now || ids.has(key)) return false;
    ids.add(key); return true;
  });
  const unknown = all.filter(r => !r.clockKnown);
  const records = all.filter(r => r.clockKnown && r.observedAtMs >= start && r.observedAtMs <= end)
    .sort((a, b) => a.observedAtMs - b.observedAtMs || a.messageId.localeCompare(b.messageId));
  const latest = records.at(-1) ?? null;
  const lastLevel = records.findLast(r => r.levelReady) ?? null;
  const ageMs = lastLevel ? now - lastLevel.observedAtMs : null;
  const fresh = ageMs !== null && ageMs >= -10000 && ageMs <= FRESH_MS;
  const events = records.filter(r => r.recordKind === 'event');
  const completed = events.filter(r =>
    (r.event.actuator === 'servo' && r.event.from === 'returning' && r.event.to === 'idle') ||
    (r.event.actuator === 'motor' && r.event.from === 'powered' && r.event.to === 'recovering'));
  const counts = {edge: 0, voz: 0};
  const bins = new Map();
  for (const r of completed) {
    counts[r.event.origin] += 1;
    const key = localInput(r.observedAtMs).slice(0, 13);
    if (!bins.has(key)) bins.set(key, {hour: key, edge: 0, voz: 0});
    bins.get(key)[r.event.origin] += 1;
  }
  const descents = events.filter(r => r.event.actuator === 'rgb' &&
    r.event.from === 'green' && r.event.to === 'red').length;
  const redStarts = events.filter(r => r.event.actuator === 'rgb' &&
    r.event.from === 'off' && r.event.to === 'red').length;
  const boots = new Map();
  for (const r of records) {
    const boot = r.messageId.split('-')[1];
    boots.set(boot, Math.max(boots.get(boot) ?? 0, r.droppedRecords));
  }
  const dropped = [...boots.values()].reduce((a, b) => a + b, 0);
  let lowSpanMs = 0;
  if (latest?.levelReady && latest.lowLevel) {
    let earliest = latest.observedAtMs;
    const boot = latest.messageId.split('-')[1];
    for (let i = records.length - 2; i >= 0; i--) {
      const r = records[i];
      if (!r.levelReady || !r.lowLevel || earliest - r.observedAtMs > FRESH_MS ||
          r.messageId.split('-')[1] !== boot) break;
      earliest = r.observedAtMs;
    }
    lowSpanMs = latest.observedAtMs - earliest;
  }
  let gaps = 0;
  const segments = [];
  for (let i = 0; i < records.length; i++) {
    const r = records[i];
    const next = records[i + 1]?.observedAtMs ?? end;
    if (next - r.observedAtMs > FRESH_MS) gaps += 1;
    if (r.levelReady) segments.push({start: r.observedAtMs,
      end: Math.min(next, r.observedAtMs + FRESH_MS, end), low: r.lowLevel});
  }
  if (records.length && records[0].observedAtMs - start > FRESH_MS) gaps += 1;
  return {records, unknown, events, latest, lastLevel, ageMs, fresh, counts,
    total: completed.length, descents, redStarts, bins: [...bins.values()], dropped,
    boots: boots.size, gaps, segments, lowSpanMs};
}
