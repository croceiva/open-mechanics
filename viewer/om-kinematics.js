// open-mechanics: cinematica condivisa (stesse formule di openmech/kinematics in Python).
window.OM = window.OM || {};
OM.kin = {
  // Willis: Zs*ws + Zr*wr = (Zs+Zr)*wc ; passa due velocità, null per quella da calcolare
  willis(zs, zr, s, c, r) {
    if (s == null) s = ((zs + zr) * c - zr * r) / zs;
    else if (r == null) r = ((zs + zr) * c - zs * s) / zr;
    else if (c == null) c = (zs * s + zr * r) / (zs + zr);
    return { sun: s, carrier: c, ring: r };
  },
  // manovellismo: angolo a (0 = perno in alto), raggio r, biella L
  piston(a, r, L) { const pz = r * Math.sin(a); return r * Math.cos(a) + Math.sqrt(L * L - pz * pz); },
  rodAngle(a, r, L) { const pz = r * Math.sin(a); return Math.atan2(-pz, Math.sqrt(L * L - pz * pz)); },
  // fasi degli ingranaggi (angoli da +Y verso +Z, dente 0 ad angolo 0)
  planetPhase(th, phiSun, zs, zp) { return th + Math.PI - Math.PI / zp + (zs / zp) * (th - phiSun); },
  ringPhase(th, phiSun, zs, zp, zr) { return th + Math.PI * zp / zr + (zs / zr) * (th - phiSun); },
  externalPhase(g, phiA, za, zb) { return g + Math.PI - Math.PI / zb + (za / zb) * (g - phiA); }
};
