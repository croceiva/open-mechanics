// open-mechanics: caricamento modelli (three.js r128 UMD, GLTFLoader già caricato).
// Accetta .glb oppure .gz.txt (gzip + base64: gli artifact non pubblicano file .glb).
window.OM = window.OM || {};
OM.loadModel = async function (url, onProgress) {
  const res = await fetch(url);
  if (!res.ok) throw new Error('fetch ' + url + ' ' + res.status);
  const tot = +res.headers.get('Content-Length') || 0, rd = res.body.getReader(), chunks = [];
  let got = 0;
  for (;;) { const { done, value } = await rd.read(); if (done) break; chunks.push(value); got += value.length; if (onProgress) onProgress(got, tot); }
  let buf = await new Blob(chunks).arrayBuffer();
  if (url.endsWith('.txt')) {
    const txt = new TextDecoder().decode(buf);
    const bin = Uint8Array.from(atob(txt.trim()), c => c.charCodeAt(0));
    buf = await new Response(new Blob([bin]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  }
  return await new Promise((ok, ko) => new THREE.GLTFLoader().parse(buf, '', g => ok(g.scene), ko));
};
OM.loadManifest = async function (url) {
  try { const r = await fetch(url); return r.ok ? await r.json() : null; } catch (e) { return null; }
};
