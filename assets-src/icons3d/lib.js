// Scene builder and multi-pass renderer. Units are arbitrary; the camera fits itself to whatever a scene builds.
import * as THREE from 'three';
import { SCENES } from './scenes.js';

export class Builder {
  constructor() { this.root = new THREE.Group(); this.stack = [this.root]; this.nextId = 1; }
  // o: t tone 0..1, a accent, f fine line (cable, ray: no heavy outline), g glass (outline only), id shared object id, r [x,y,z] rotation in radians, curved
  add(geo, x, y, z, o = {}, curved = false) {
    const m = new THREE.Mesh(geo);
    m.position.set(x, y, z);
    if (o.r) m.rotation.set(...o.r);
    m.userData = { t: o.t ?? 0.8, a: !!o.a, f: !!o.f, g: !!o.g, curved, id: o.id ?? this.nextId++ };
    this.stack.at(-1).add(m);
    return m;
  }
  id() { return this.nextId++; }
  box(w, h, d, x, y, z, o) { return this.add(new THREE.BoxGeometry(w, h, d), x, y, z, o); }        // y is the centre
  slab(w, h, d, x, y, z, o) { return this.box(w, h, d, x, y + h / 2, z, o); }                          // y is the base
  cyl(r, h, x, y, z, o = {}) { return this.add(new THREE.CylinderGeometry(o.r2 ?? r, r, h, o.n ?? 48), x, y, z, o, (o.n ?? 48) > 12); }
  sph(r, x, y, z, o = {}) { return this.add(new THREE.SphereGeometry(r, 48, 32), x, y, z, o, true); }
  tor(R, r, x, y, z, o = {}) { return this.add(new THREE.TorusGeometry(R, r, 20, 64, o.arc ?? Math.PI * 2), x, y, z, o, true); }
  tube(pts, r, o = {}) { return this.add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p)), !!o.closed), 120, r, 12, !!o.closed), 0, 0, 0, o, true); }
  rod(a, b, r, o = {}) {
    const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A);
    const m = this.add(o.sq ? new THREE.BoxGeometry(r * 2, d.length(), r * 2) : new THREE.CylinderGeometry(r, r, d.length(), 16), 0, 0, 0, o, !o.sq);
    m.position.copy(A.add(B).multiplyScalar(0.5));
    m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
    return m;
  }
  ext(pts, depth, x, y, z, o = {}) {                                                                 // polygon in xy, extruded along z, centred
    const s = new THREE.Shape(pts.map((p) => new THREE.Vector2(...p)));
    (o.holes ?? []).forEach((h) => s.holes.push(new THREE.Path(h.map((p) => new THREE.Vector2(...p)))));
    const g = new THREE.ExtrudeGeometry(s, { depth, bevelEnabled: false, curveSegments: 32 });
    g.translate(0, 0, -depth / 2);
    return this.add(g, x, y, z, o, !!o.curved);
  }
  lathe(pts, x, y, z, o = {}) { return this.add(new THREE.LatheGeometry(pts.map((p) => new THREE.Vector2(...p)), 72), x, y, z, o, true); }
  group(fn, o = {}) {
    const g = new THREE.Group();
    g.position.set(...(o.p ?? [0, 0, 0])); if (o.r) g.rotation.set(...o.r); if (o.s) g.scale.setScalar(o.s);
    this.stack.at(-1).add(g); this.stack.push(g); fn(this); this.stack.pop();
    return g;
  }
  // a gabled house; returns nothing. w along x, d along z
  house(w, h, d, x, z, o = {}) {
    this.group(() => {
      this.slab(w, h, d, 0, 0, 0, { t: o.t ?? 0.92 });
      const e = 0.09 * w, k = o.roof ?? 0.55;
      this.ext([[-w / 2 - e, 0], [w / 2 + e, 0], [0, w * k]], d + 2 * e, 0, h, 0, { t: o.rt ?? 0.45, a: o.a });
      this.slab(w * 0.24, h * 0.58, 0.02, -w * 0.18, 0, d / 2 + 0.01, { t: 0.4 });
      this.box(w * 0.22, h * 0.28, 0.02, w * 0.22, h * 0.55, d / 2 + 0.01, { t: 0.35 });
    }, { p: [x, o.y ?? 0, z], r: o.r });
  }
  // a QR-like plate lying in xy, facing +z
  qr(s, x, y, z, o = {}) {
    this.group(() => {
      this.box(s, s, 0.03, 0, 0, 0, { t: 0.97 });
      const N = 13, c = (s * 0.88) / N, id = this.id();
      const fix = (i, j) => { for (const [a, b] of [[0, 0], [N - 5, 0], [0, N - 5]]) { const p = i - a, q = j - b; if (p >= -1 && p <= 5 && q >= -1 && q <= 5) return p >= 0 && p < 5 && q >= 0 && q < 5 && (p % 4 === 0 || q % 4 === 0 || (p === 2 && q === 2)); } return null; };
      for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) {
        const f = fix(i, N - 1 - j), on = f === null ? ((i * 7 + j * 13 + i * j * 3) % 5 < 2) : f;
        if (on) this.box(c, c, 0.02, (i - (N - 1) / 2) * c, (j - (N - 1) / 2) * c, 0.02, { t: 0.08, id, a: o.a });
      }
    }, { p: [x, y, z], r: o.r });
  }
}

const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.setPixelRatio(1);
renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
document.body.appendChild(renderer.domElement);

const dataMat = (frag, uniforms) => new THREE.ShaderMaterial({
  side: THREE.DoubleSide, uniforms,
  vertexShader: 'varying vec3 vN; varying vec3 wN; varying float vZ; void main(){ vN = normalize(normalMatrix*normal); wN = normalize(mat3(modelMatrix)*normal); vec4 p = modelViewMatrix*vec4(position,1.); vZ = -p.z; gl_Position = projectionMatrix*p; }',
  fragmentShader: `varying vec3 vN; varying vec3 wN; varying float vZ; ${frag}`,
});

function frame(root, W, H, dir, pad) {
  const cam = new THREE.PerspectiveCamera(16, W / H, 0.1, 500);
  const d = new THREE.Vector3(...dir).normalize();
  const pts = [];
  root.updateMatrixWorld(true);
  root.traverse((m) => { if (!m.isMesh) return; const p = m.geometry.attributes.position, step = Math.max(1, Math.floor(p.count / 400)); for (let i = 0; i < p.count; i += step) pts.push(new THREE.Vector3().fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld)); });
  const box = new THREE.Box3().setFromPoints(pts), c = box.getCenter(new THREE.Vector3());
  let dist = box.getSize(new THREE.Vector3()).length() * 4;
  for (let it = 0; it < 14; it++) {                       // iterate: centre the projection, then scale the distance to fit
    cam.position.copy(c).addScaledVector(d, dist); cam.lookAt(c); cam.updateMatrixWorld(true); cam.updateProjectionMatrix();
    let x0 = 9, x1 = -9, y0 = 9, y1 = -9;
    for (const p of pts) { const q = p.clone().project(cam); x0 = Math.min(x0, q.x); x1 = Math.max(x1, q.x); y0 = Math.min(y0, q.y); y1 = Math.max(y1, q.y); }
    const hh = Math.tan(THREE.MathUtils.degToRad(8)) * dist;
    c.addScaledVector(new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 0), ((x0 + x1) / 2) * hh * (W / H));
    c.addScaledVector(new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 1), ((y0 + y1) / 2) * hh);
    dist *= Math.max(x1 - x0, y1 - y0) / 2 / pad;
  }
  cam.position.copy(c).addScaledVector(d, dist); cam.lookAt(c); cam.near = dist * 0.3; cam.far = dist * 3; cam.updateProjectionMatrix();
  return { cam, dist, size: box.getSize(new THREE.Vector3()).length(), box };
}

export function renderScene(name, W, H, pad = 0.9) {
  const b = new Builder();
  const opt = SCENES[name](b, THREE) ?? {};
  renderer.setSize(W, H);
  const scene = new THREE.Scene(); scene.add(b.root);
  const { cam, dist, size, box } = frame(b.root, W, H, opt.dir ?? [1, 0.72, 1.3], pad);
  const meshes = []; b.root.traverse((m) => m.isMesh && meshes.push(m));
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.MeshLambertMaterial({ color: 0xffffff }));
  ground.rotation.x = -Math.PI / 2; ground.position.y = box.min.y - 0.002; ground.receiveShadow = true; scene.add(ground);
  const sun = new THREE.DirectionalLight(0xffffff, 2.7); const cc = box.getCenter(new THREE.Vector3());
  sun.position.copy(cc).add(new THREE.Vector3(...(opt.sun ?? [-1.7, 4.2, 3.9])).normalize().multiplyScalar(size * 3)); sun.target.position.copy(cc);
  sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.normalBias = size * 0.0025; sun.shadow.radius = 2;
  Object.assign(sun.shadow.camera, { left: -size, right: size, top: size, bottom: -size, near: size * 0.5, far: size * 8 });
  scene.add(sun, sun.target, new THREE.HemisphereLight(0xffffff, 0xaaaaaa, 0.8));
  const grab = () => renderer.domElement.toDataURL('image/png');
  const out = {};
  const pass = (key, bg, mat, showGround = false) => {
    scene.background = new THREE.Color(bg); ground.visible = showGround && opt.ground !== false;
    meshes.forEach((m) => { m.visible = true; const r = mat(m); if (r) m.material = r; else m.visible = false; });
    renderer.render(scene, cam); out[key] = grab();
  };
  meshes.forEach((m) => { m.castShadow = !m.userData.g; m.receiveShadow = true; });
  pass('shade', 0xffffff, (m) => m.userData.g ? null : new THREE.MeshLambertMaterial({ color: new THREE.Color().setScalar(m.userData.t), side: THREE.DoubleSide }), true);
  meshes.forEach((m) => { m.castShadow = false; });
  const idc = (i) => [((i * 37) % 251 + 4) / 255, ((i * 101) % 251 + 4) / 255, ((i * 173) % 251 + 4) / 255];
  pass('id', 0x000000, (m) => m.userData.g ? null : dataMat('uniform vec3 c; void main(){ gl_FragColor = vec4(c,1.); }', { c: { value: new THREE.Vector3(...idc(m.userData.id)) } }));
  pass('normal', 0x808080, (m) => m.userData.g ? null : dataMat('void main(){ gl_FragColor = vec4(normalize(vN)*.5+.5,1.); }', {}));
  pass('depth', 0xffffff, (m) => m.userData.g ? null : dataMat('uniform float a,b; void main(){ float d = clamp((vZ-a)/(b-a),0.,.9999)*255.; gl_FragColor = vec4(floor(d)/255., fract(d), 0., 1.); }', { a: { value: dist - size }, b: { value: dist + size } }));
  // r: hatch direction code from the world normal (flat faces) or one code for curved ones; g: accent
  pass('meta', 0x000000, (m) => m.userData.g ? null : dataMat('uniform float cv, ac, fi; void main(){ vec3 n = abs(wN); float c = cv>.5 ? .2 : (n.y>n.x && n.y>n.z ? .4 : (n.x>n.z ? .6 : .8)); gl_FragColor = vec4(c, ac, fi, 1.); }', { fi: { value: m.userData.f ? 1 : 0 }, cv: { value: m.userData.curved ? 1 : 0 }, ac: { value: m.userData.a ? 1 : 0 } }));
  if (meshes.some((m) => m.userData.g)) pass('glass', 0x000000, (m) => dataMat('uniform float g; void main(){ gl_FragColor = vec4(vec3(g),1.); }', { g: { value: m.userData.g ? 1 : 0 } }));
  scene.traverse((m) => { m.geometry?.dispose(); });
  return out;
}
window.renderScene = renderScene; window.SCENE_NAMES = Object.keys(SCENES); window.ready = true;
