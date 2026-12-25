// Every scene is a pure function of u in [0, 1), so each loop can be recorded frame by frame.
import * as THREE from 'three';

const TAU = Math.PI * 2, FLOOR = -3;
const V = (x, y, z = 0) => new THREE.Vector3(x, y, z);
const clamp = x => Math.min(1, Math.max(0, x));
export const ease = (u, a, b) => { const x = clamp((u - a) / (b - a)); return x * x * x * (x * (6 * x - 15) + 10); };
const mix = THREE.MathUtils.lerp, hash = (i, k = 0) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const PEARL = new THREE.Color(0xf1ece0), GOLD = new THREE.Color(0xe2a53c), RUBY = new THREE.Color(0xc20c33), SAPPHIRE = new THREE.Color(0x1d48c8), NIGHT = new THREE.Color(0x0d2370);
const during = (a, b, w = 0.04) => u => ease(u, a, a + w) * (1 - ease(u, b - w, b));

const gold = o => new THREE.MeshPhysicalMaterial({ color: 0xd2a04e, metalness: 1, roughness: 0.22, clearcoat: 0.6, clearcoatRoughness: 0.2, ...o });
const ruby = o => new THREE.MeshPhysicalMaterial({ color: 0xb00a2c, roughness: 0.18, clearcoat: 1, emissive: 0x7a0320, emissiveIntensity: 0.6, ...o });
const lacquer = o => new THREE.MeshPhysicalMaterial({ color: 0x0a1a4c, metalness: 0.35, roughness: 0.28, clearcoat: 1, clearcoatRoughness: 0.08, ...o });
const bead = o => new THREE.MeshPhysicalMaterial({ roughness: 0.2, clearcoat: 1, clearcoatRoughness: 0.07, ...o });
const glass = o => new THREE.MeshPhysicalMaterial({ color: 0xffffff, transmission: 1, roughness: 0.03, ior: 1.46, thickness: 0.5, dispersion: 4, attenuationColor: 0xdfe8ff, attenuationDistance: 7, ...o });

function mesh(geometry, material, at, shadow = true) {
  const m = new THREE.Mesh(geometry, material);
  if (at) m.position.copy(at);
  m.castShadow = shadow; m.receiveShadow = shadow;
  return m;
}
const ring = (r, w, m = gold()) => mesh(new THREE.TorusGeometry(r, w, 18, 220), m);
const flat = (r, w, y, m) => { const x = ring(r, w, m); x.rotation.x = Math.PI / 2; x.position.y = y; return x; };
const rod = (r, h, m, at) => mesh(new THREE.CylinderGeometry(r, r, h, 36), m, at);
function many(count, geometry, material) {
  const it = new THREE.InstancedMesh(geometry, material, count), o = new THREE.Object3D();
  it.frustumCulled = false; it.castShadow = true; it.receiveShadow = true;
  for (let i = 0; i < count; i++) it.setColorAt(i, PEARL);
  it.put = (i, p, s, c) => { o.position.copy(p); typeof s === 'number' ? o.scale.setScalar(Math.max(s, 1e-4)) : o.scale.copy(s); o.updateMatrix(); it.setMatrixAt(i, o.matrix); if (c) it.setColorAt(i, c); };
  it.done = () => { it.instanceMatrix.needsUpdate = true; it.instanceColor.needsUpdate = true; };
  return it;
}
function foot(g, r = 1.1, y = FLOOR) {
  const p = [[0, 0], [r, 0], [r, 0.08], [r * 0.94, 0.14], [r * 0.55, 0.2], [r * 0.3, 0.32], [0.12, 0.5], [0, 0.5]].map(([a, b]) => new THREE.Vector2(a, b));
  g.add(mesh(new THREE.LatheGeometry(p, 90), gold(), V(0, y)));
}
function plinth(g, w, d, h = 0.26) {
  g.add(mesh(new THREE.BoxGeometry(w, h, d), lacquer(), V(0, FLOOR + h / 2)), mesh(new THREE.BoxGeometry(w + 0.1, 0.04, d + 0.1), gold(), V(0, FLOOR + h - 0.04)), mesh(new THREE.BoxGeometry(w - 0.02, 0.03, d - 0.02), lacquer({ color: 0x0b1f5e, roughness: 0.16 }), V(0, FLOOR + h)));
}

// ------------------------------------------------ a heart with one bead for every deposited sample
// The surface is a smooth union of ellipsoids and bent tubes. Points are drawn evenly from a thin shell around it.
const chamber = (x, y, z, a, b, c, tilt) => { const s = Math.sin(tilt), k = Math.cos(tilt), least = Math.min(a, b, c); return p => { const X = p.x - x, Y = p.y - y, Z = p.z - z, u = (X * k + Y * s) / a, v = (Y * k - X * s) / b, w = Z / c, q = Math.sqrt(u * u + v * v + w * w); return (q - 1) * mix(least, (a + b + c) / 3, 0.35); }; };
const tube = (r, ...at) => { const line = new THREE.CatmullRomCurve3(at.map(a => V(...a))).getPoints(14), d = V(0, 0), e = V(0, 0); return p => { let best = 9; for (let i = 0; i < line.length - 1; i++) { d.subVectors(line[i + 1], line[i]); e.subVectors(p, line[i]); const t = clamp(e.dot(d) / d.lengthSq()); best = Math.min(best, e.addScaledVector(d, -t).length()); } return best - r; }; };
const MUSCLE = [chamber(0.42, -0.62, -0.05, 1.12, 1.62, 1.02, 0.5), chamber(-0.36, -0.42, 0.42, 1.05, 1.38, 0.86, 0.42)];
const ATRIA = [chamber(-1.02, 0.72, 0.1, 0.72, 0.8, 0.72, 0.1), chamber(0.78, 0.82, -0.42, 0.74, 0.6, 0.66, -0.2), chamber(1.02, 0.62, 0.3, 0.36, 0.26, 0.3, -0.5)];
const VESSELS = [tube(0.31, [-0.08, 0.5, 0.1], [-0.2, 1.4, 0.16], [0.02, 2.12, 0], [0.62, 2.3, -0.32], [1.08, 1.9, -0.62], [1.14, 1.1, -0.86]), tube(0.29, [-0.42, 0.5, 0.75], [-0.02, 1.12, 0.66], [0.52, 1.5, 0.2], [1.3, 1.62, -0.1]), tube(0.23, [-1.06, 0.9, 0], [-1.02, 1.7, -0.04], [-0.98, 2.5, -0.06]), tube(0.22, [-1.0, 0.3, -0.2], [-1.0, -0.9, -0.42], [-0.96, -1.45, -0.46]),
  tube(0.105, [0.02, 2.2, 0], [-0.14, 2.75, 0.02]), tube(0.095, [0.36, 2.38, -0.16], [0.36, 2.92, -0.14]), tube(0.09, [0.66, 2.34, -0.34], [0.82, 2.86, -0.36])];
const smooth = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k / 4; };
const parts = p => [MUSCLE, ATRIA, VESSELS].map(l => l.reduce((d, f) => smooth(d, f(p), 0.16), 9));
const inside = p => { const [a, b, c] = parts(p); return smooth(smooth(a, b, 0.14), c, 0.1); };
function heartPoints(count) {
  const out = [], p = V(0, 0), n = V(0, 0), h = 0.012; let seed = 0;
  while (out.length < count && seed < 9e5) {
    seed++; p.set(-1.9 + 3.9 * hash(seed, 1), -2.35 + 5.45 * hash(seed, 2), -1.45 + 2.95 * hash(seed, 3));
    let d = inside(p); if (Math.abs(d) > 0.075) continue;
    for (let k = 0; k < 2; k++) { n.set(inside(p.clone().setX(p.x + h)) - d, inside(p.clone().setY(p.y + h)) - d, inside(p.clone().setZ(p.z + h)) - d).normalize(); p.addScaledVector(n, -d); d = inside(p); }
    const [a, b, c] = parts(p), least = Math.min(a, b, c); out.push({ p: p.clone(), n: n.clone(), kind: least === a ? 0 : least === b ? 1 : 2 });
  }
  return out;
}
export function heart({ evidence }) {
  const g = new THREE.Group(), total = evidence.screen.samples, copies = evidence.copies, at = heartPoints(total), body = new THREE.Group(); g.add(body);
  const order = at.map((_, i) => i).sort((a, b) => hash(a, 7) - hash(b, 7)), twice = new Set(order.slice(0, copies));
  const it = many(at.length, new THREE.IcosahedronGeometry(0.036, 2), bead({ roughness: 0.26 })); it.castShadow = false; body.add(it);
  const shades = at.map(({ kind }, i) => { const h = hash(i, 5); return [new THREE.Color(0x8e0a26).lerp(new THREE.Color(0xe0274a), h), new THREE.Color(0x7a1240).lerp(new THREE.Color(0xc0406e), h), new THREE.Color(0x123a9e).lerp(new THREE.Color(0x6f9bff), h)][kind]; });
  const lamp = new THREE.PointLight(0xff3355, 6, 6); body.add(lamp);
  for (const [r, w, x, z] of [[3.02, 0.032, 1.38, 0.24], [3.2, 0.018, 1.52, -0.2]]) { const o = ring(r, w); o.rotation.set(x, z, 0); o.position.y = -0.15; g.add(o); }
  foot(g, 1.25); g.add(rod(0.07, 0.75, gold(), V(0.35, FLOOR + 0.5)));
  body.scale.setScalar(1.02); body.position.y = -0.1;
  const p = V(0, 0), c = new THREE.Color();
  const tags = [{ text: `${copies} arrays, each deposited twice`, cls: 'gold', at: V(0.4, -3.35, 1.2), show: during(0.3, 0.93) }];
  return { group: g, tags, z: 12.0, mid: 0.05, lift: 0.5, small: 1.05, update(u) {
    const t = u * 4 % 1, beat = Math.exp(-(((t - 0.12) / 0.055) ** 2)) + 0.6 * Math.exp(-(((t - 0.36) / 0.07) ** 2)), rise = ease(u, 0.2, 0.36) * (1 - ease(u, 0.88, 0.98));
    at.forEach((q, i) => {
      const gild = twice.has(i), squeeze = q.kind === 0 ? -0.05 * beat : q.kind === 1 ? 0.035 * beat : 0.02 * beat;
      p.copy(q.p).addScaledVector(q.n, squeeze + (gild ? rise * (0.1 + 0.22 * hash(i, 9)) : 0));
      it.put(i, p, gild ? 1 + rise * 0.95 : 1, gild ? c.copy(shades[i]).lerp(GOLD, rise) : c.copy(shades[i]).multiplyScalar(1 - 0.35 * rise));
    });
    it.done(); lamp.intensity = 5 + 14 * beat; body.rotation.y = -0.28 + Math.sin(u * TAU) * 0.42;
  } };
}

// ------------------------------------------------ 203 datasets, a hair for each comparison and a cord for each shared pair
export function atlas({ evidence }) {
  const g = new THREE.Group(), globe = new THREE.Group(), size = evidence.datasets, code = evidence.platforms, n = size.length, R = 2.45; globe.position.y = 0.2; g.add(globe);
  const order = size.map((_, i) => i).sort((a, b) => code[a] - code[b] || a - b), at = [];
  order.forEach((d, k) => { const h = 1 - 2 * (k + 0.5) / n, a = k * 2.399963, r = Math.sqrt(1 - h * h); at[d] = V(Math.cos(a) * r * R, h * R, Math.sin(a) * r * R); });
  const hairs = []; for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) if (code[i] === code[j]) hairs.push(at[i], at[j]);
  globe.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(hairs), new THREE.LineBasicMaterial({ color: 0x5f86ff, transparent: true, opacity: 0.085, depthWrite: false, blending: THREE.AdditiveBlending })));
  const shared = new Map(evidence.pairs.flatMap(p => [[p.a, p], [p.b, p]])), it = many(n, new THREE.SphereGeometry(1, 28, 20), bead()); globe.add(it);
  const cords = evidence.pairs.map((p, k) => {
    const a = at[p.a].clone().normalize(), b = at[p.b].clone().normalize(), angle = a.angleTo(b), axis = a.clone().cross(b).normalize();
    const path = new THREE.CatmullRomCurve3(Array.from({ length: 25 }, (_, i) => a.clone().applyAxisAngle(axis, angle * i / 24).multiplyScalar(R * (1 + (0.07 + 0.05 * angle) * Math.sin(i / 24 * Math.PI)))));
    const tubes = mesh(new THREE.TubeGeometry(path, 90, 0.036, 14), p.disclosed ? gold({ emissive: 0x6b4408, emissiveIntensity: 0.6 }) : ruby({ emissiveIntensity: 1.6 })); globe.add(tubes); return { tubes, total: tubes.geometry.index.count };
  });
  foot(g, 1.4); for (const [r, w, x, z] of [[2.96, 0.04, 0.4, 0.22], [3.12, 0.022, 1.2, -0.3]]) { const o = ring(r, w); o.position.y = 0.2; o.rotation.set(x, 0, z); g.add(o); }
  g.add(rod(0.08, 0.5, gold(), V(0, FLOOR + 0.6)));
  const tags = [{ text: 'three pairs without a note in GEO', cls: 'ruby', at: V(2.5, 2.95), show: during(0.42, 0.95) }, { text: 'three that GEO links itself', cls: 'gold', at: V(0, FLOOR - 0.35, 1.5), show: during(0.5, 0.95) }];
  const c = new THREE.Color();
  return { group: g, tags, z: 13.2, small: 1.1, update(u) {
    const come = ease(u, 0, 0.14) * (1 - ease(u, 0.95, 1));
    for (let i = 0; i < n; i++) { const p = shared.get(i), s = 0.042 + 0.022 * Math.log2(Math.max(2, size[i] / 5)) * 0.8; it.put(i, at[i], s * (0.4 + 0.6 * come) * (p ? 1.25 : 1), p ? (p.disclosed ? GOLD : RUBY) : c.copy(PEARL).lerp(SAPPHIRE, 0.5 * hash(code[i], 4))); }
    it.done(); cords.forEach(({ tubes, total }, k) => tubes.geometry.setDrawRange(0, Math.floor(total / 6 * ease(u, 0.16 + k * 0.05, 0.32 + k * 0.05) * come) * 6)); globe.rotation.y = u * TAU / 2 + 0.7; globe.rotation.z = 0.12;
  } };
}

// ------------------------------------------------ 576 genes of one array, as two datasets hold it
export function chips({ evidence }) {
  const g = new THREE.Group(), { values, first, second, correlation } = evidence.chip, side = 24, step = 0.112, c = new THREE.Color(), p = V(0, 0), s = V(1, 1, 1);
  const boards = values.map((v, k) => {
    const b = new THREE.Group(), it = many(v.length, new THREE.BoxGeometry(step * 0.8, 1, step * 0.8), bead({ metalness: 0.35, roughness: 0.18 })), half = side * step / 2;
    b.add(mesh(new THREE.BoxGeometry(half * 2 + 0.34, 0.14, half * 2 + 0.34), lacquer(), V(0, -0.09)));
    for (const [w, d, x, z] of [[half * 2 + 0.42, 0.05, 0, half + 0.19], [half * 2 + 0.42, 0.05, 0, -half - 0.19], [0.05, half * 2 + 0.42, half + 0.19, 0], [0.05, half * 2 + 0.42, -half - 0.19, 0]]) b.add(mesh(new THREE.BoxGeometry(w, 0.2, d), gold(), V(x, -0.08, z)));
    v.forEach((q, i) => { const h = 0.05 + q * 0.62; it.put(i, p.set((i % side + 0.5) * step - half, h / 2, (Math.floor(i / side) + 0.5) * step - half), s.set(1, h, 1), q < 0.55 ? c.copy(NIGHT).lerp(SAPPHIRE, q / 0.55) : c.copy(SAPPHIRE).lerp(k ? GOLD : PEARL, (q - 0.55) / 0.45)); });
    it.done(); b.add(it); g.add(b); return b;
  });
  const stage = mesh(new THREE.CylinderGeometry(3.5, 3.7, 0.22, 140), lacquer(), V(0, FLOOR + 0.11)); g.add(stage, flat(3.52, 0.035, FLOOR + 0.23));
  const tags = [
    { text: first, at: V(-1.9, 1.65, 0), show: during(0.04, 0.4) }, { text: second, cls: 'gold', at: V(1.9, 1.65, 0), show: during(0.04, 0.4) },
    { text: `correlation ${correlation.toFixed(3)}`, cls: 'big gold', at: V(0, 2.55, 0), show: during(0.54, 0.88) },
  ];
  return { group: g, tags, z: 12.6, lift: 2.2, mid: -0.35, update(u) {
    const m = ease(u, 0.34, 0.54) * (1 - ease(u, 0.88, 0.99)), sway = Math.sin(u * TAU) * 0.1;
    boards[0].position.set(mix(-1.88, 0, m), mix(-0.4, -1.1, m), 0); boards[1].position.set(mix(1.88, 0, m), mix(-0.4, 0.12, m) + Math.sin(u * TAU * 2) * 0.03, 0);
    boards[0].rotation.set(mix(0.62, 0.3, m), mix(0.16, 0.6, m) + sway, 0); boards[1].rotation.set(mix(0.62, 0.3, m), mix(-0.16, 0.6, m) + sway, 0);
  } };
}

// ------------------------------------------------ 98 samples of the smaller series and the 95 threads that lead out of it
export function twins({ evidence }) {
  const g = new THREE.Group(), q = evidence.pairs.find(p => p.name === 'myocardial infarction'), n = q.of, R = 2.75, r = 1.55, top = 1.9, low = -1.95, spin = new THREE.Group(); g.add(spin);
  const alone = new Set([20, 53, 86]), ends = [], c = new THREE.Color(), p = V(0, 0);
  for (let i = 0; i < n; i++) { const a = i / n * TAU, b = a + 2.1; ends.push([V(Math.cos(a) * r, low, Math.sin(a) * r), V(Math.cos(b) * R, top, Math.sin(b) * R)]); }
  const down = many(n, new THREE.SphereGeometry(0.062, 24, 18), bead()), up = many(n, new THREE.SphereGeometry(0.075, 24, 18), bead()); spin.add(down, up);
  spin.add(flat(R, 0.028, top), flat(R + 0.16, 0.05, top), flat(r, 0.028, low), flat(r - 0.16, 0.05, low));
  const shape = new THREE.CylinderGeometry(0.0125, 0.0125, 1, 8); shape.translate(0, 0.5, 0);
  const threads = new THREE.InstancedMesh(shape, gold({ emissive: 0xa06a14, emissiveIntensity: 0.9 }), n); threads.frustumCulled = false; spin.add(threads);
  const o = new THREE.Object3D(), Y = V(0, 1), d = V(0, 0);
  g.add(mesh(new THREE.SphereGeometry(0.52, 64, 48), glass({ thickness: 1, dispersion: 8 }), V(0, 0)), mesh(new THREE.CylinderGeometry(2.0, 2.2, 0.24, 140), lacquer(), V(0, FLOOR + 0.12)), flat(2.02, 0.035, FLOOR + 0.25), rod(0.05, 2.7, gold(), V(0, -1.65)), rod(0.05, 1.5, gold(), V(0, 1.2)));
  for (let i = 0; i < 3; i++) { const spoke = rod(0.022, R * 2, gold(), V(0, top)); spoke.rotation.set(Math.PI / 2, 0, i * Math.PI / 3); spin.add(spoke); }
  const tags = [{ text: q.pair.split('/')[0], at: V(0, top + 0.95), show: () => 1 }, { text: q.pair.split('/')[1], at: V(0, FLOOR - 0.45, 2.2), show: () => 1 }, { text: '3 seen only once', cls: 'ruby', at: V(0, -0.72, 1.7), show: during(0.55, 0.93) }];
  return { group: g, tags, z: 13.0, lift: 4.2, mid: -0.2, update(u) {
    const back = 1 - ease(u, 0.93, 1);
    ends.forEach(([a, b], i) => {
      const lone = alone.has(i), k = lone ? 0 : ease(u, 0.03 + i / n * 0.38, 0.13 + i / n * 0.38) * back, pulse = lone ? 1 + 0.35 * ease(u, 0.5, 0.6) * back * (1 + Math.sin(u * TAU * 5)) : 1;
      down.put(i, a, pulse * (lone ? 1.3 : 1), lone ? RUBY : c.copy(PEARL).lerp(GOLD, k)); up.put(i, b, lone ? 0 : mix(0.55, 1, ease(k, 0.8, 1)), c.copy(SAPPHIRE).lerp(GOLD, ease(k, 0.8, 1)));
      d.subVectors(b, a); o.position.copy(a); k > 0.001 ? o.scale.set(1, d.length() * k, 1) : o.scale.setScalar(1e-5); o.quaternion.setFromUnitVectors(Y, p.copy(d).normalize()); o.updateMatrix(); threads.setMatrixAt(i, o.matrix);
    });
    down.done(); up.done(); threads.instanceMatrix.needsUpdate = true; spin.rotation.y = u * TAU / 7;
  } };
}

// ------------------------------------------------ 500 random splits, one bead for each result
function abacus(seen, unseen, from, words) {
  const g = new THREE.Group(), W = 6.4, step = 0.118, deep = 7, wide = 2, bins = 20, unit = (1 - from) / bins, x = v => (v - (1 + from) / 2) / (1 - from) * (W - 0.4), base = FLOOR + 0.33;
  plinth(g, W + 0.5, 2.8, 0.28);
  const rows = [[seen, -0.68, GOLD], [unseen, 0.68, SAPPHIRE]].map(([v, z, color]) => {
    const pile = {}, spot = v.map(a => { const b = Math.min(bins, Math.max(0, Math.round((a - from) / unit))), k = pile[b] = (pile[b] ?? -1) + 1; return V(x(from + b * unit) + (Math.floor(k / deep) % wide - 0.5) * step, base + Math.floor(k / deep / wide) * step * 0.95, z + (k % deep - (deep - 1) / 2) * step); });
    const it = many(v.length, new THREE.SphereGeometry(0.06, 20, 16), bead(color === GOLD ? { metalness: 0.75, roughness: 0.2 } : {})); g.add(it);
    const mean = v.reduce((s, a) => s + a, 0) / v.length, mark = mesh(new THREE.ConeGeometry(0.11, 0.26, 4), color === GOLD ? gold({ emissive: 0x7a5210 }) : bead({ color: 0x5d86ff }), V(x(mean), base, z + (z > 0 ? 0.52 : -0.02))); mark.rotation.x = z > 0 ? 0 : Math.PI; g.add(mark);
    if (z < 0) mark.position.y = base + Math.ceil(Math.max(...Object.values(pile)) / deep / wide + 1) * step * 0.95 + 0.25; else mark.position.y = base + 0.02;
    return { it, spot, color, z };
  });
  for (let v = from; v <= 1.001; v += 0.1) g.add(mesh(new THREE.BoxGeometry(0.018, 0.02, 2.3), gold(), V(x(v), FLOOR + 0.31), false));
  const p = V(0, 0), c = new THREE.Color(), high = Math.max(...rows[0].spot.map(s => s.y));
  const tags = [
    { text: from.toFixed(1), at: V(x(from), FLOOR - 0.12, 1.6), show: () => 0.9 }, { text: '1.0', at: V(x(1), FLOOR - 0.12, 1.6), show: () => 0.9 }, { text: 'AUC', at: V(0, FLOOR - 0.12, 1.6), show: () => 0.9 },
    { text: 'seen in training', cls: 'gold', at: V(x(1) - 0.35, high + 0.95, -0.6), show: during(0.42, 0.95) }, { text: 'not seen', at: V(words, FLOOR + 2.15, 0.6), show: during(0.42, 0.95) },
  ];
  return { group: g, tags, z: 12.2, lift: 2.4, mid: -0.9, small: 1.15, update(u) {
    rows.forEach(({ it, spot, color }, k) => { spot.forEach((q, i) => { const t = 0.02 + i / spot.length * 0.32, f = ease(u, t, t + 0.12) * (1 - ease(u, 0.95, 1)); it.put(i, p.set(mix(hash(i, 3) * 1.2 - 0.6, q.x, f), mix(4.2 + hash(i, k), q.y, f), mix(q.z * 0.4, q.z, f)), Math.min(1, f * 6), c.copy(color).lerp(PEARL, k ? 0.35 * hash(i, 2) : 0)); }); it.done(); });
    g.rotation.y = -0.22 + Math.sin(u * TAU) * 0.16;
  } };
}
export const split = ({ evidence: { splits } }) => abacus(splits.true_svm_seen, splits.true_svm_unseen, 0.5, 0.3);
export const noise = ({ evidence: { splits } }) => abacus(splits.random_svm_seen, splits.random_svm_unseen, 0, -0.1);

// ------------------------------------------------ what a worthless model scores as more of its test set is copied
export function dose({ evidence }) {
  const g = new THREE.Group(), seen = evidence.doses.filter(d => d.model === 'logistic'), H = 4.1, base = FLOOR + 0.42, gap = 1.42;
  plinth(g, 7.5, 1.7, 0.3);
  const jars = seen.map((d, i) => {
    const x = (i - 2) * gap, liquid = mesh(new THREE.CylinderGeometry(0.4, 0.4, 1, 64), new THREE.MeshPhysicalMaterial({ color: SAPPHIRE.clone().lerp(GOLD, d.share), roughness: 0.12, clearcoat: 1, emissive: SAPPHIRE.clone().lerp(GOLD, d.share), emissiveIntensity: 0.32 }), V(x, base));
    const wall = mesh(new THREE.CylinderGeometry(0.52, 0.52, H + 0.35, 72, 1, true), glass({ thickness: 0.2, side: THREE.DoubleSide }), V(x, base + (H + 0.35) / 2), false);
    const lip = flat(0.53, 0.035, base + H + 0.35), sole = flat(0.55, 0.05, base); lip.position.x = sole.position.x = x; g.add(liquid, wall, lip, sole);
    return { x, liquid, d };
  });
  const line = mesh(new THREE.BoxGeometry(7.3, 0.022, 0.022), ruby({ emissiveIntensity: 2 }), V(0, base + H * 0.5, 0.62), false); g.add(line);
  const bubbles = many(90, new THREE.SphereGeometry(0.03, 12, 10), bead({ transparent: true, opacity: 0.85 })); bubbles.castShadow = false; g.add(bubbles);
  const p = V(0, 0), tags = [
    ...jars.map(({ x, d }) => ({ text: d.auc_random_labels.toFixed(2), cls: 'big', at: V(x, base + H + 0.78, 0), show: during(0.4 + d.share * 0.12, 0.95) })),
    ...jars.map(({ x, d }) => ({ text: `${d.share * 100}%`, at: V(x, FLOOR - 0.3, 0.9), show: () => 1 })),
  ];
  return { group: g, tags, z: 13.4, lift: 1.1, mid: -0.25, small: 1.25, update(u) {
    jars.forEach(({ x, liquid, d }, i) => {
      const h = H * d.auc_random_labels * ease(u, 0.04 + i * 0.05, 0.36 + i * 0.05) * (1 - ease(u, 0.95, 1)); liquid.scale.y = Math.max(0.001, h); liquid.position.y = base + h / 2;
      for (let k = 0; k < 18; k++) { const rise = (hash(k, i) + u * (1 + k % 3)) % 1, a = hash(k, i + 9) * TAU; bubbles.put(i * 18 + k, p.set(x + Math.cos(a) * 0.43, base + rise * h, Math.sin(a) * 0.43), h > 0.3 ? 0.4 + hash(k, 5) : 0, PEARL); }
    });
    bubbles.done(); g.rotation.y = Math.sin(u * TAU) * 0.13;
  } };
}
