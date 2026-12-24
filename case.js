import * as THREE from './lib/three.module.min.js';

const RAD = Math.PI / 180;
const ELECTRONICS = ['glass', 'board', 'components', 'battery', 'speaker'];
const SWINGING = ['dorso', 'speaker'];
const SPREAD = { glass: 26, board: 26, components: 26, baia: -16, battery: -30, speaker: -40, dorso: -58 };
const BUTTON_SPREAD = { tasto_pwr: 34, tasto_boot: -34 };
const BUTTON_TRAVEL = 11;
const SWING_SHARE = 0.6;
const PULL_MM = 30;
const CREASE_DEG = 38;
const LEFT_TAGS = ['board', 'tray', 'usb', 'mic_top', 'mic_bottom'];
const BODY_CENTRE = [0, -2, -12.5];
const FIT_DISTANCE = 185;
const COLORS = {
  frontale: '#f1eee8', dorso: '#dfdbd3', baia: '#9db0bb', tasto_pwr: '#f5913a', tasto_boot: '#f5913a',
  glass: '#15171a', board: '#2f6b3a', components: '#3a3a3a', battery: '#b9bcc2', speaker: '#55585e',
};
const TEXTS = {
  screen: 'Vetro a filo', usb: 'USB-C', pwr: 'PWR', boot: 'BOOT', mic_top: 'Microfono', mic_bottom: 'Microfono',
  grille: 'Fenditure dello speaker', window: 'Finestrella dello scatto', hook: 'Gancio', latch: 'Dente dello scatto',
  battery: 'Batteria', speaker: 'Speaker', board: 'Scheda', tray: 'Baia',
};
const SCENES = {
  front: { cut: 'full', explode: 0, open: 0, cam: [28, 78, 1], labels: ['screen', 'pwr', 'boot'] },
  usb: { cut: 'full', explode: 0, open: 0, cam: [-74, 80, 1], labels: ['usb', 'mic_top', 'mic_bottom'] },
  back: { cut: 'full', explode: 0, open: 0, cam: [152, 78, 1], labels: ['grille'] },
  under: { cut: 'full', explode: 0, open: 0, cam: [24, 150, 1], labels: ['window'] },
  inside: { cut: 'half', explode: 0, open: 0, cam: [70, 82, 1], labels: ['board', 'tray', 'battery', 'speaker'] },
  exploded: { cut: 'full', explode: 1, open: 0, cam: [58, 74, 1.75], labels: [] },
  hook: { cut: 'half', explode: 0, open: 0, cam: [82, 84, 0.34], focus: 'hook', labels: ['hook'] },
  latch: { cut: 'latch', explode: 0, open: 0, cam: [80, 84, 0.36], focus: 'latch', labels: ['latch'] },
  open: { cut: 'full', explode: 0, open: 0.6, cam: [112, 76, 1.3], labels: [] },
  closed: { cut: 'full', explode: 0, open: 0, cam: [112, 76, 1.3], labels: [] },
  lifted: { cut: 'half', explode: 0, open: 0.45, cam: [84, 82, 1.2], labels: ['battery', 'latch'] },
};

const view = document.getElementById('view');
const canvas = document.getElementById('canvas');
const tagLayer = document.getElementById('tags');
const notice = document.getElementById('notice');
const controls = {
  explode: document.getElementById('explode'),
  open: document.getElementById('open'),
  labels: document.getElementById('show-labels'),
  inside: document.getElementById('show-inside'),
  cuts: [...document.querySelectorAll('input[name="cut"]')],
};
const still = window.matchMedia('(prefers-reduced-motion: reduce)');

const state = { scene: 'front', cut: 'full', labels: true, inside: true, shown: SCENES.front.labels };
const now = { theta: 28, phi: 78, zoom: 1, explode: 0, open: 0, target: new THREE.Vector3() };
const goal = { theta: 28, phi: 78, zoom: 1, explode: 0, open: 0, target: new THREE.Vector3() };

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(26, 1, 5, 1200);
const root = new THREE.Group();
const pull = new THREE.Group();
const swing = new THREE.Group();
const unswing = new THREE.Group();
const nodes = {};
const anchors = {};
const tags = {};
let renderer = null;
let floor = null;
let model = null;
let frame = 0;
let last = 0;

function decode(text, Kind) {
  const raw = atob(text);
  const bytes = new Uint8Array(raw.length);
  for (let k = 0; k < raw.length; k += 1) bytes[k] = raw.charCodeAt(k);
  return new Kind(bytes.buffer);
}

function faceNormals(points, index) {
  const count = index.length / 3;
  const normals = new Float32Array(count * 3);
  const units = new Float32Array(count * 3);
  const a = new THREE.Vector3();
  const b = new THREE.Vector3();
  const c = new THREE.Vector3();
  for (let f = 0; f < count; f += 1) {
    a.fromArray(points, index[f * 3] * 3);
    b.fromArray(points, index[f * 3 + 1] * 3).sub(a);
    c.fromArray(points, index[f * 3 + 2] * 3).sub(a);
    b.cross(c).toArray(normals, f * 3);
    b.normalize().toArray(units, f * 3);
  }
  return { normals, units };
}

function facesByVertex(vertexCount, index) {
  const start = new Uint32Array(vertexCount + 1);
  for (const v of index) start[v + 1] += 1;
  for (let v = 0; v < vertexCount; v += 1) start[v + 1] += start[v];
  const fill = start.slice(0, vertexCount);
  const faces = new Uint32Array(index.length);
  index.forEach((v, corner) => { faces[fill[v]] = Math.floor(corner / 3); fill[v] += 1; });
  return { start, faces };
}

function creased(points, index) {
  const { normals, units } = faceNormals(points, index);
  const { start, faces } = facesByVertex(points.length / 3, index);
  const limit = Math.cos(CREASE_DEG * RAD);
  const position = new Float32Array(index.length * 3);
  const normal = new Float32Array(index.length * 3);
  const sum = new THREE.Vector3();
  index.forEach((v, corner) => {
    const f = Math.floor(corner / 3) * 3;
    sum.set(0, 0, 0);
    for (let k = start[v]; k < start[v + 1]; k += 1) {
      const g = faces[k] * 3;
      const dot = units[f] * units[g] + units[f + 1] * units[g + 1] + units[f + 2] * units[g + 2];
      if (dot > limit) { sum.x += normals[g]; sum.y += normals[g + 1]; sum.z += normals[g + 2]; }
    }
    sum.normalize().toArray(normal, corner * 3);
    position.set(points.subarray(v * 3, v * 3 + 3), corner * 3);
  });
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.BufferAttribute(position, 3));
  geometry.setAttribute('normal', new THREE.BufferAttribute(normal, 3));
  return geometry;
}

function material(part) {
  const glass = part.name === 'glass';
  return new THREE.MeshStandardMaterial({ color: COLORS[part.name] || part.color, roughness: glass ? 0.18 : 0.72, metalness: glass ? 0.25 : 0.03, side: THREE.DoubleSide });
}

function nodeFor(name) {
  if (!nodes[name]) {
    nodes[name] = new THREE.Group();
    (SWINGING.includes(name) ? unswing : root).add(nodes[name]);
  }
  return nodes[name];
}

function addPart(part) {
  const quantized = decode(part.v, Int16Array);
  const points = new Float32Array(quantized.length);
  for (let k = 0; k < quantized.length; k += 1) points[k] = quantized[k] * model.step;
  const mesh = new THREE.Mesh(creased(points, decode(part.i, Uint32Array)), material(part));
  mesh.userData.cut = part.set;
  nodeFor(part.name).add(mesh);
}

function addAnchor(item) {
  const spot = new THREE.Object3D();
  spot.position.fromArray(item.p);
  spot.userData.normal = new THREE.Vector3().fromArray(item.n);
  nodeFor(item.node).add(spot);
  anchors[item.id] = spot;
  const tag = document.createElement('div');
  tag.className = 'pin';
  tag.append(document.createElement('i'), Object.assign(document.createElement('span'), { textContent: TEXTS[item.id] }));
  tagLayer.append(tag);
  tags[item.id] = tag;
}

function shadow() {
  const size = 128;
  const sheet = Object.assign(document.createElement('canvas'), { width: size, height: size });
  const pen = sheet.getContext('2d');
  const fade = pen.createRadialGradient(size / 2, size / 2, 4, size / 2, size / 2, size / 2);
  fade.addColorStop(0, 'rgba(0,0,0,.3)');
  fade.addColorStop(1, 'rgba(0,0,0,0)');
  pen.fillStyle = fade;
  pen.fillRect(0, 0, size, size);
  floor = new THREE.Mesh(new THREE.PlaneGeometry(104, 54), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(sheet), transparent: true, depthWrite: false }));
  floor.rotation.x = -Math.PI / 2;
  floor.position.set(0, -0.05, -9);
  return floor;
}

function assemble() {
  const [px, py, pz] = model.pivot;
  root.rotation.x = -model.lean * RAD;
  root.position.y = model.base;
  swing.position.set(px, py, pz);
  unswing.position.set(-px, -py, -pz);
  swing.add(unswing);
  pull.add(swing);
  root.add(pull);
  model.parts.forEach(addPart);
  model.anchors.forEach(addAnchor);
  scene.add(root, shadow(), camera, new THREE.HemisphereLight(0xffffff, 0x8d9698, 1.25));
  const key = new THREE.DirectionalLight(0xffffff, 1.9);
  key.position.set(-70, 110, 90);
  const fill = new THREE.DirectionalLight(0xffffff, 0.55);
  fill.position.set(90, -30, 60);
  camera.add(key, fill);
  scene.updateMatrixWorld(true);
}

function pose() {
  for (const [name, node] of Object.entries(nodes)) {
    node.position.set(0, 0, (SPREAD[name] || 0) * now.explode);
    const angle = BUTTON_SPREAD[name];
    if (angle !== undefined) node.position.set(Math.cos(angle * RAD), Math.sin(angle * RAD), 0).multiplyScalar(BUTTON_TRAVEL * now.explode);
    node.visible = state.inside || !ELECTRONICS.includes(name);
    for (const child of node.children) if (child.isMesh) child.visible = child.userData.cut === state.cut;
  }
  floor.visible = now.zoom > 0.6 && now.explode < 0.2;
  swing.rotation.x = Math.min(now.open / SWING_SHARE, 1) * model.liftOff * RAD;
  pull.position.z = -Math.max(0, (now.open - SWING_SHARE) / (1 - SWING_SHARE)) * PULL_MM;
  const narrow = Math.max(1, 0.95 / camera.aspect);
  const reach = FIT_DISTANCE * now.zoom * narrow;
  const phi = now.phi * RAD;
  const theta = now.theta * RAD;
  camera.position.set(Math.sin(phi) * Math.sin(theta), Math.cos(phi), Math.sin(phi) * Math.cos(theta)).multiplyScalar(reach).add(now.target);
  camera.lookAt(now.target);
}

function placeTags() {
  const seat = new THREE.Vector3();
  const facing = new THREE.Vector3();
  const toEye = new THREE.Vector3();
  const sectional = state.cut !== 'full';
  for (const [id, spot] of Object.entries(anchors)) {
    const tag = tags[id];
    spot.getWorldPosition(seat);
    facing.copy(spot.userData.normal).transformDirection(spot.matrixWorld);
    toEye.copy(camera.position).sub(seat).normalize();
    const cutFace = spot.userData.normal.x === 1 && spot.userData.normal.y === 0;
    const wanted = state.labels && state.shown.includes(id) && spot.parent.visible && (!cutFace || sectional) && facing.dot(toEye) > 0.12;
    tag.hidden = !wanted;
    if (!wanted) continue;
    seat.project(camera);
    const x = (seat.x + 1) / 2 * view.clientWidth;
    const y = (1 - seat.y) / 2 * view.clientHeight;
    tag.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
    tag.classList.toggle('flip', LEFT_TAGS.includes(id) || x > view.clientWidth * 0.62);
  }
}

function draw() {
  pose();
  scene.updateMatrixWorld(true);
  renderer.render(scene, camera);
  placeTags();
}

function settle(step) {
  let moving = false;
  for (const key of ['theta', 'phi', 'zoom', 'explode', 'open']) {
    const gap = goal[key] - now[key];
    if (Math.abs(gap) > 0.002) { now[key] += gap * step; moving = true; } else now[key] = goal[key];
  }
  if (now.target.distanceTo(goal.target) > 0.02) { now.target.lerp(goal.target, step); moving = true; } else now.target.copy(goal.target);
  return moving;
}

function tick(time) {
  const step = still.matches ? 1 : 1 - Math.exp(-Math.min(time - last, 60) / 190);
  last = time;
  const moving = settle(step);
  draw();
  frame = moving ? requestAnimationFrame(tick) : 0;
}

function refresh() {
  if (!renderer || frame) return;
  last = performance.now();
  frame = requestAnimationFrame(tick);
}

function focusPoint(id) {
  const point = new THREE.Vector3();
  if (id) return anchors[id].getWorldPosition(point);
  return root.localToWorld(point.fromArray(BODY_CENTRE));
}

function syncControls() {
  controls.explode.value = Math.round(goal.explode * 100);
  controls.open.value = Math.round(goal.open * 100);
  controls.labels.checked = state.labels;
  controls.inside.checked = state.inside;
  for (const radio of controls.cuts) radio.checked = radio.value === state.cut;
  for (const button of document.querySelectorAll('button[data-scene]')) button.setAttribute('aria-pressed', String(button.dataset.scene === state.scene));
}

function show(name) {
  const preset = SCENES[name];
  if (!preset) return;
  state.scene = name;
  state.cut = preset.cut;
  state.shown = preset.labels;
  goal.explode = preset.explode;
  goal.open = preset.open;
  const turns = Math.round((now.theta - preset.cam[0]) / 360);
  goal.theta = preset.cam[0] + turns * 360;
  goal.phi = preset.cam[1];
  goal.zoom = preset.cam[2];
  const held = [now.explode, now.open];
  now.explode = 0;
  now.open = 0;
  pose();
  scene.updateMatrixWorld(true);
  goal.target.copy(focusPoint(preset.focus));
  [now.explode, now.open] = held;
  syncControls();
  refresh();
}

function manual(change) {
  change();
  state.scene = '';
  syncControls();
  refresh();
}

function zoomBy(factor) {
  goal.zoom = Math.min(2.6, Math.max(0.16, goal.zoom * factor));
  refresh();
}

function bindPointer() {
  const fingers = new Map();
  let spread = 0;
  canvas.addEventListener('pointerdown', (event) => {
    canvas.setPointerCapture(event.pointerId);
    fingers.set(event.pointerId, [event.clientX, event.clientY]);
    spread = 0;
  });
  canvas.addEventListener('pointermove', (event) => {
    const before = fingers.get(event.pointerId);
    if (!before) return;
    fingers.set(event.pointerId, [event.clientX, event.clientY]);
    if (fingers.size === 1) {
      goal.theta = now.theta -= (event.clientX - before[0]) * 0.45;
      goal.phi = now.phi = Math.min(172, Math.max(8, now.phi - (event.clientY - before[1]) * 0.45));
      refresh();
      return;
    }
    const [a, b] = [...fingers.values()];
    const apart = Math.hypot(a[0] - b[0], a[1] - b[1]);
    if (spread) zoomBy(spread / apart);
    spread = apart;
  });
  for (const kind of ['pointerup', 'pointercancel']) canvas.addEventListener(kind, (event) => { fingers.delete(event.pointerId); spread = 0; });
  canvas.addEventListener('wheel', (event) => { event.preventDefault(); zoomBy(Math.exp(event.deltaY * 0.0016)); }, { passive: false });
  canvas.addEventListener('keydown', (event) => {
    const turn = { ArrowLeft: [-8, 0], ArrowRight: [8, 0], ArrowUp: [0, -6], ArrowDown: [0, 6] }[event.key];
    if (!turn) return;
    event.preventDefault();
    goal.theta += turn[0];
    goal.phi = Math.min(172, Math.max(8, goal.phi + turn[1]));
    refresh();
  });
}

function bindControls() {
  controls.explode.addEventListener('input', () => manual(() => { goal.explode = now.explode = controls.explode.value / 100; }));
  controls.open.addEventListener('input', () => manual(() => { goal.open = now.open = controls.open.value / 100; }));
  controls.labels.addEventListener('change', () => { state.labels = controls.labels.checked; refresh(); });
  controls.inside.addEventListener('change', () => { state.inside = controls.inside.checked; refresh(); });
  for (const radio of controls.cuts) radio.addEventListener('change', () => manual(() => { state.cut = radio.value; }));
  document.getElementById('zoom-in').addEventListener('click', () => zoomBy(0.8));
  document.getElementById('zoom-out').addEventListener('click', () => zoomBy(1.25));
  for (const button of document.querySelectorAll('button[data-scene]')) button.addEventListener('click', () => show(button.dataset.scene));
}

function followStory() {
  const phone = window.matchMedia('(max-width: 980px)').matches;
  const seen = new IntersectionObserver((entries) => {
    for (const entry of entries) if (entry.isIntersecting && entry.target.dataset.auto !== state.chapter) {
      state.chapter = entry.target.dataset.auto;
      show(state.chapter);
    }
  }, { rootMargin: phone ? '-66% 0px -28% 0px' : '-38% 0px -54% 0px' });
  for (const chapter of document.querySelectorAll('section[data-auto]')) seen.observe(chapter);
}

function fit() {
  const width = view.clientWidth;
  const height = view.clientHeight;
  if (!width || !height) return;
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(width, height, false);
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
  refresh();
}

function restore(saved) {
  if (!saved || !saved.goal) return show('front');
  Object.assign(state, saved.state);
  Object.assign(goal, saved.goal, { target: goal.target.fromArray(saved.target) });
  Object.assign(now, saved.goal, { target: now.target.copy(goal.target) });
  syncControls();
  refresh();
}

function snapshot() {
  const { theta, phi, zoom, explode, open } = goal;
  return { state, goal: { theta, phi, zoom, explode, open }, target: goal.target.toArray() };
}

async function start(saved) {
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    model = await (await fetch('./case-model.json')).json();
  } catch (error) {
    notice.textContent = renderer ? 'Il modello 3D non si è caricato. Ricarica la pagina.' : 'Questo browser non mostra il 3D (WebGL non disponibile). Il testo qui accanto resta completo.';
    renderer = null;
    return;
  }
  assemble();
  now.target.copy(focusPoint());
  goal.target.copy(now.target);
  bindPointer();
  bindControls();
  new ResizeObserver(fit).observe(view);
  fit();
  restore(saved);
  followStory();
  notice.hidden = true;
  window.claude?.hot?.snapshot(snapshot);
}

if (window.claude?.hot?.ready) window.claude.hot.ready(start); else start(window.claude?.hot?.data);
