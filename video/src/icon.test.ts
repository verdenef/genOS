import {test} from 'node:test';
import assert from 'node:assert/strict';
import {GENOS_ICON_PATH, GENOS_ICON_POINTS, GENOS_ICON_VIEWBOX} from './icon.ts';

test('GENOS_ICON_VIEWBOX matches 0 0 256 184', () => {
  assert.equal(GENOS_ICON_VIEWBOX, '0 0 256 184');
});

test('GENOS_ICON_POINTS preserves G -> E -> N -> O -> S order and ANSI QWERTY layout', () => {
  assert.deepEqual(
    GENOS_ICON_POINTS.map((p) => p.k),
    ['G', 'E', 'N', 'O', 'S'],
  );
  const [g, e, n, o, s] = GENOS_ICON_POINTS;
  // ANSI X rank ordering: S.x < E.x < G.x < N.x < O.x
  assert.ok(s.x < e.x && e.x < g.x && g.x < n.x && n.x < o.x, 'ANSI X rank ordering failed');
  // Row Y rank ordering: E.y === O.y < G.y === S.y < N.y
  assert.equal(e.y, o.y);
  assert.equal(g.y, s.y);
  assert.ok(e.y < g.y && g.y < n.y, 'Row Y rank ordering failed');
});

test('GENOS_ICON_POINTS bounding box has ~1.45:1 aspect ratio', () => {
  const xs = GENOS_ICON_POINTS.map((p) => p.x);
  const ys = GENOS_ICON_POINTS.map((p) => p.y);
  const width = Math.max(...xs) - Math.min(...xs);
  const height = Math.max(...ys) - Math.min(...ys);
  const ratio = width / height;
  assert.ok(Math.abs(ratio - 1.45) < 0.02, `aspect ratio ${ratio} not ~1.45:1`);
});

test('GENOS_ICON_PATH matches the exact 5-vertex polyline', () => {
  const expected = GENOS_ICON_POINTS.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p.x} ${p.y}`).join(' ');
  assert.equal(GENOS_ICON_PATH, expected);
  assert.equal(GENOS_ICON_PATH, 'M 116 92 L 44 17.44 L 164 166.56 L 236 17.44 L 20 92');
});
