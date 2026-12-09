import test from 'node:test';
import assert from 'node:assert/strict';
import {summarize, parseInput, localInput, validateSnapshot} from '../reports/web/metrics.mjs';

const NOW = Date.parse('2026-12-05T16:00:00Z');
function row(n, overrides = {}) {
  return {thingName: 'thing', messageId: `p4-${'a'.repeat(24)}-${n}`,
    observedAtMs: NOW - 10000 + n * 100, expiresAt: NOW / 1000 + 86400,
    clockKnown: true, levelReady: true, lowLevel: false, automatic: true,
    cooldownSeconds: 300, droppedRecords: 0, recordKind: 'reading', ...overrides};
}
function snapshot(records) {
  return {exportVersion: 1, complete: true, provenance: 'synthetic', generatedAtMs: NOW,
    rangeStartMs: NOW - 3600000, rangeEndMs: NOW, things: ['thing', 'ambientador-dos'], records};
}
function metric(records, thing = 'thing', start = NOW - 3600000, end = NOW) {
  return summarize(snapshot(records), thing, start, end, NOW);
}
test('UTC-4 parsing is independent of the computer timezone', () => {
  assert.equal(parseInput('2026-12-05T12:00:00'), NOW);
  assert.equal(localInput(NOW), '2026-12-05T12:00:00');
  assert.ok(Number.isNaN(parseInput('garbage')));
});
test('three servo phases are one cycle, duplicate IDs do not inflate it', () => {
  const records = ['pressing', 'returning', 'idle'].map((to, i) => row(i + 1,
    {recordKind: 'event', event: {actuator: 'servo', from: ['idle', 'pressing', 'returning'][i], to, origin: 'voz'}}));
  const result = metric([...records, records[2]]);
  assert.equal(result.total, 1); assert.equal(result.counts.voz, 1);
});
test('Thing, time and TTL filters isolate the result', () => {
  const records = [row(1), row(2, {thingName: 'ambientador-dos'}),
    row(3, {expiresAt: NOW / 1000}), row(4, {observedAtMs: NOW - 7200000})];
  assert.equal(metric(records).records.length, 1);
  assert.equal(metric(records, 'ambientador-dos').records.length, 1);
});
test('unknown clock is not assigned to a dated period or freshness', () => {
  const result = metric([row(1, {observedAtMs: 0, clockKnown: false})]);
  assert.equal(result.records.length, 0); assert.equal(result.unknown.length, 1);
  assert.equal(result.fresh, false); assert.equal(result.ageMs, null);
});
test('red startup is separate from an actual descent', () => {
  const records = ['off', 'green'].map((from, i) => row(i + 1, {lowLevel: true,
    recordKind: 'event', event: {actuator: 'rgb', from, to: 'red', origin: 'edge'}}));
  const result = metric(records);
  assert.equal(result.redStarts, 1); assert.equal(result.descents, 1);
});
test('old and future readings cannot be current', () => {
  assert.equal(metric([row(1, {observedAtMs: NOW - 181000})]).fresh, false);
  const future = snapshot([row(1, {observedAtMs: NOW + 20000})]);
  assert.equal(summarize(future, 'thing', NOW - 60000, NOW + 30000, NOW).fresh, false);
});
test('drop counters use maximum per boot, not sum of snapshots', () => {
  const records = [row(1, {droppedRecords: 3}), row(2, {droppedRecords: 4}),
    row(1, {messageId: `p4-${'b'.repeat(24)}-1`, droppedRecords: 2})];
  assert.equal(metric(records).dropped, 6);
});
test('timeline stops after freshness threshold across gaps', () => {
  const result = metric([row(1, {observedAtMs: NOW - 600000}), row(2)]);
  assert.equal(result.segments[0].end - result.segments[0].start, 180000);
  assert.ok(result.gaps > 0);
});
test('invalid snapshot or incomplete export cannot silently render', () => {
  assert.throws(() => validateSnapshot({...snapshot([]), complete: false}));
  assert.throws(() => validateSnapshot(snapshot([row(1, {lowLevel: 1})])));
  assert.equal(validateSnapshot(snapshot([row(1)])).records.length, 1);
});
test('out of range selection is rejected', () => {
  assert.throws(() => metric([], 'unknown'));
  assert.throws(() => metric([], 'thing', NOW, NOW - 1));
});
test('historical low-level sequence stops at a gap or a different boot', () => {
  const records = [row(1, {lowLevel: true, observedAtMs: NOW - 600000}),
    row(2, {lowLevel: true, observedAtMs: NOW - 120000}),
    row(3, {lowLevel: true, observedAtMs: NOW - 60000})];
  assert.equal(metric(records).lowSpanMs, 60000);
  records[2].messageId = `p4-${'b'.repeat(24)}-1`;
  assert.equal(metric(records).lowSpanMs, 0);
});


test('motor pulses count once alongside legacy cycles; boot recovery counts zero', () => {
  const transitions = [['recovering', 'idle'], ['idle', 'powered'],
    ['powered', 'recovering'], ['recovering', 'idle']];
  const records = transitions.map(([from, to], i) => row(i + 1,
    {recordKind: 'event', event: {actuator: 'motor', from, to, origin: 'edge'}}));
  records.push(row(5, {recordKind: 'event',
    event: {actuator: 'servo', from: 'returning', to: 'idle', origin: 'voz'}}));
  assert.doesNotThrow(() => validateSnapshot(snapshot(records)));
  const result = metric([...records, records[2]]);
  assert.equal(result.total, 2);
  assert.deepEqual(result.counts, {edge: 1, voz: 1});
  assert.equal(metric([records[0]]).total, 0);
});
