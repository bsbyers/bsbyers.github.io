// Three test scenes, built from real geometry; each mesh carries a tone (its grey value in the lit pass).
const tone = (m, t) => { m.userData.tone = t; return m; };
export const SCENES = {
  // When Scarcity Inverts: an hourglass turned over, the top bulb still full, sand running out
  hourglass(T) {
    const meshes = [];
    const wood = 0xb58b5a, glass = 0xf2f2f2, sand = 0xe8c37a;
    const pts = [];
    for (let i = 0; i <= 40; i++) {
      const y = -1.15 + (2.3 * i) / 40;
      const r = 0.08 + 0.62 * Math.pow(Math.abs(Math.sin((y / 1.15) * Math.PI / 2)), 0.6);
      pts.push(new T.Vector2(r, y));
    }
    { const g = tone(new T.Mesh(new T.LatheGeometry(pts, 64)), glass); g.userData.glass = true; meshes.push(g); }
    for (const y of [-1.25, 1.25]) meshes.push(tone(new T.Mesh(new T.CylinderGeometry(0.95, 0.95, 0.16, 64), null), wood).translateY(y));
    for (let k = 0; k < 3; k++) {
      const a = (k / 3) * Math.PI * 2 + 0.4;
      const post = new T.Mesh(new T.CylinderGeometry(0.06, 0.06, 2.4, 16));
      post.position.set(Math.cos(a) * 0.82, 0, Math.sin(a) * 0.82);
      meshes.push(tone(post, wood));
    }
    // sand: most of it in the top bulb (turned over), a thin stream, a small cone below
    const top = new T.Mesh(new T.SphereGeometry(0.6, 48, 24, 0, Math.PI * 2, 0, Math.PI / 2.1));
    top.scale.set(1, 0.9, 1); top.rotation.x = Math.PI; top.position.y = 0.95;
    meshes.push(tone(top, sand));
    meshes.push(tone(new T.Mesh(new T.CylinderGeometry(0.02, 0.02, 0.9, 8)), sand).translateY(-0.45));
    meshes.push(tone(new T.Mesh(new T.ConeGeometry(0.42, 0.32, 48)), sand).translateY(-1.0));
    return { meshes, camera: { pos: [3.4, 2.0, 5.6], at: [0, -0.05, 0], fov: 30, near: 4, far: 9 } };
  },
  // Get Your OT Off the Internet: water tower, pump house, a locked control cabinet, its cable to the internet cut
  ot(T) {
    const meshes = [];
    const ground = tone(new T.Mesh(new T.BoxGeometry(7.5, 0.12, 3.6)), 0xc9c4b8); ground.position.y = -0.06; meshes.push(ground);
    // water tower
    const tank = tone(new T.Mesh(new T.CylinderGeometry(0.75, 0.75, 0.9, 48)), 0xd8d8d8); tank.position.set(-2.4, 2.35, 0); meshes.push(tank);
    const roof = tone(new T.Mesh(new T.ConeGeometry(0.82, 0.4, 48)), 0xbdbdbd); roof.position.set(-2.4, 3.0, 0); meshes.push(roof);
    for (let k = 0; k < 4; k++) {
      const a = (k / 4) * Math.PI * 2 + Math.PI / 4;
      const leg = tone(new T.Mesh(new T.CylinderGeometry(0.05, 0.07, 1.95, 12)), 0x9a9a9a);
      leg.position.set(-2.4 + Math.cos(a) * 0.6, 0.95, Math.sin(a) * 0.6); meshes.push(leg);
    }
    for (const y of [0.6, 1.3]) { const ring = tone(new T.Mesh(new T.TorusGeometry(0.6, 0.025, 8, 48)), 0x9a9a9a); ring.rotation.x = Math.PI / 2; ring.position.set(-2.4, y, 0); meshes.push(ring); }
    const pipe = tone(new T.Mesh(new T.CylinderGeometry(0.07, 0.07, 1.9, 12)), 0x9a9a9a); pipe.position.set(-2.4, 0.95, 0); meshes.push(pipe);
    // pump house
    const house = tone(new T.Mesh(new T.BoxGeometry(1.5, 1.0, 1.2)), 0xeae4d6); house.position.set(-0.4, 0.5, 0); meshes.push(house);
    const tri = new T.Shape([new T.Vector2(-0.85, 0), new T.Vector2(0.85, 0), new T.Vector2(0, 0.6)]);
    const gable = tone(new T.Mesh(new T.ExtrudeGeometry(tri, { depth: 1.35, bevelEnabled: false })), 0x8f8a80); gable.position.set(-0.4, 1.0, -0.675); meshes.push(gable);
    const door = tone(new T.Mesh(new T.BoxGeometry(0.34, 0.6, 0.04)), 0x9b7b56); door.position.set(-0.4, 0.3, 0.61); meshes.push(door);
    const inlet = tone(new T.Mesh(new T.CylinderGeometry(0.06, 0.06, 1.3, 12)), 0x9a9a9a); inlet.rotation.z = Math.PI / 2; inlet.position.set(-1.6, 0.25, 0); meshes.push(inlet);
    // control cabinet with a padlock
    const cab = tone(new T.Mesh(new T.BoxGeometry(0.6, 0.9, 0.4)), 0x6f6f6f); cab.position.set(1.15, 0.45, 0.3); meshes.push(cab);
    const panel = tone(new T.Mesh(new T.BoxGeometry(0.36, 0.14, 0.02)), 0xdadada); panel.position.set(1.15, 0.65, 0.51); meshes.push(panel);
    const lockB = tone(new T.Mesh(new T.BoxGeometry(0.14, 0.12, 0.06)), 0xd9b44a); lockB.position.set(1.3, 0.35, 0.53); meshes.push(lockB);
    const shackle = tone(new T.Mesh(new T.TorusGeometry(0.05, 0.015, 8, 24, Math.PI)), 0xbdbdbd); shackle.position.set(1.3, 0.41, 0.53); meshes.push(shackle);
    // cable from the cabinet toward the internet, cut in the middle
    const c1 = new T.CatmullRomCurve3([new T.Vector3(1.45, 0.75, 0.3), new T.Vector3(1.9, 1.1, 0.3), new T.Vector3(2.25, 1.35, 0.3)]);
    meshes.push(tone(new T.Mesh(new T.TubeGeometry(c1, 32, 0.04, 8)), 0x3a3a3a));
    const c2 = new T.CatmullRomCurve3([new T.Vector3(2.55, 1.55, 0.3), new T.Vector3(2.85, 1.85, 0.25), new T.Vector3(3.0, 2.25, 0.1)]);
    meshes.push(tone(new T.Mesh(new T.TubeGeometry(c2, 32, 0.04, 8)), 0x3a3a3a));
    // the internet: a cloud of spheres
    for (const [x, y, z, r] of [[3.0, 2.55, 0, 0.32], [2.7, 2.45, 0.05, 0.24], [3.3, 2.45, 0, 0.26], [3.05, 2.75, -0.05, 0.24]]) {
      const s = tone(new T.Mesh(new T.SphereGeometry(r, 32, 16)), 0xf4f4f4); s.position.set(x, y, z); meshes.push(s);
    }
    return { meshes, camera: { pos: [1.2, 3.2, 9.5], at: [0.2, 1.2, 0], fov: 34, near: 6, far: 14 } };
  },
  // On the Aesthetics of Reuse: a geodesic dome of reclaimed struts, no two alike
  dome(T) {
    const meshes = [];
    const ground = tone(new T.Mesh(new T.CylinderGeometry(2.3, 2.3, 0.08, 64)), 0xcfc8b6); ground.position.y = -0.04; meshes.push(ground);
    const ico = new T.IcosahedronGeometry(1.7, 2);
    const pos = ico.attributes.position;
    const verts = new Map(), edges = new Set();
    const key = (v) => v.toArray().map((n) => n.toFixed(3)).join(',');
    for (let i = 0; i < pos.count; i += 3) {
      const tri = [0, 1, 2].map((k) => new T.Vector3().fromBufferAttribute(pos, i + k));
      tri.forEach((v) => verts.set(key(v), v));
      for (let k = 0; k < 3; k++) {
        const a = tri[k], b = tri[(k + 1) % 3];
        if (a.y < -0.05 || b.y < -0.05) continue;
        const e = [key(a), key(b)].sort().join('|');
        if (!edges.has(e)) { edges.add(e); }
      }
    }
    let n = 0;
    for (const e of edges) {
      const [a, b] = e.split('|').map((s) => new T.Vector3(...s.split(',').map(Number)));
      const len = a.distanceTo(b);
      const r = 0.035 + ((n * 7) % 5) * 0.006;
      const strut = new T.Mesh(new T.CylinderGeometry(r, r, len, 6));
      strut.position.copy(a).add(b).multiplyScalar(0.5);
      strut.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), b.clone().sub(a).normalize());
      meshes.push(tone(strut, [0xb58b5a, 0x8f6a44, 0xcaa27a, 0x9e8e72, 0xa0703e][n % 5]));
      n++;
    }
    for (const v of verts.values()) {
      if (v.y < -0.05) continue;
      const hub = tone(new T.Mesh(new T.SphereGeometry(0.07, 12, 8)), 0x707070); hub.position.copy(v); meshes.push(hub);
    }
    return { meshes, camera: { pos: [3.6, 2.6, 5.6], at: [0, 0.6, 0], fov: 32, near: 4, far: 10 } };
  },
};
