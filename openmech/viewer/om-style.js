// open-mechanics: stile ologramma condiviso dalle pagine 3D (scena, luci, materiali per gruppo).
// I gruppi (piston, steel, shaft, housing, ...) sono scritti nel manifesto di ogni componente (info.groups).
window.OM = window.OM || {};
OM.COLORS = { bg: 0x050C18, az: 0x4FC3FF, steel: 0x8AA6C6, ink: 0xE6F2FF, ind: 0x8F9BFF, mute: 0x5C7390 };
OM.materials = function () {
  const S = THREE.MeshStandardMaterial;
  return {
    steel: new S({ color: 0x93A6BA, metalness: .85, roughness: .32, envMapIntensity: .75 }),
    steelD: new S({ color: 0x7F8FA1, metalness: .85, roughness: .4, envMapIntensity: .8 }),
    shaft: new S({ color: 0xA9B7C6, metalness: .9, roughness: .25 }),
    housing: new S({ color: 0xBFCADA, metalness: .5, roughness: .45, transparent: true, opacity: .16, depthWrite: false, side: THREE.DoubleSide }),
    piston: new S({ color: 0xB9C3CE, metalness: .6, roughness: .38, envMapIntensity: .7 }),
    lam: new S({ color: 0x5E6E80, metalness: .7, roughness: .45, transparent: true, opacity: .6, depthWrite: false }),
    cu: new S({ color: 0xB07A55, metalness: .85, roughness: .35, transparent: true, opacity: .85 }),
    mag: new S({ color: 0x2C3644, metalness: .4, roughness: .5 }),
    rotor: new S({ color: 0x8FA0B3, metalness: .8, roughness: .35, transparent: true, opacity: .9 }),
    ghost: new S({ color: 0x93A6BA, metalness: .85, roughness: .32, transparent: true, opacity: .45, depthWrite: false, side: THREE.DoubleSide }),
    glowEdge: new THREE.LineBasicMaterial({ color: 0x4FC3FF, transparent: true, opacity: .28, blending: THREE.AdditiveBlending })
  };
};
OM.scene = function (canvas, opts) {
  opts = opts || {};
  const R = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: !!opts.preserve });
  R.setPixelRatio(Math.min(devicePixelRatio, 2));
  R.outputEncoding = THREE.sRGBEncoding; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 0.85;
  const S = new THREE.Scene();
  const pm = new THREE.PMREMGenerator(R); S.environment = pm.fromScene(new THREE.RoomEnvironment(), 0.04).texture;
  S.add(new THREE.HemisphereLight(0xcfe6ff, 0x0b1424, 0.6));
  const key = new THREE.DirectionalLight(0xffffff, 1.1); key.position.set(-400, 900, 700); S.add(key);
  const rim = new THREE.DirectionalLight(0x4FC3FF, 1.2); rim.position.set(600, 200, -900); S.add(rim);
  const cam = new THREE.PerspectiveCamera(36, 1, 1, 20000);
  return { R, S, cam };
};
// Applica i materiali per gruppo. groups: {nomeParte: gruppo}; le parti senza gruppo vanno in 'steel'.
OM.paint = function (root, groups, M) {
  root.traverse(o => {
    if (!o.isMesh) return;
    const part = (o.name || '').split('__').pop();
    const g = (groups && (groups[o.name] || groups[part])) || 'steel';
    o.material = M[g] || M.steel;
    if (g === 'housing') { o.renderOrder = 2; o.add(new THREE.LineSegments(new THREE.EdgesGeometry(o.geometry, 35), M.glowEdge)); }
  });
};
