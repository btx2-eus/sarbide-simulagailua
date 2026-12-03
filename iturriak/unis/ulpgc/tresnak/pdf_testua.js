// ULPGCren PDFen testu-geruza nabigatzailean irakurtzeko (www.ulpgc.es-k 403 itzultzen dio curl-i).
// Erabilera: ireki www.ulpgc.es-ko edozein orri nabigatzailean, kopiatu fitxategi hau kontsolan, eta gero:
//   await ulpgcLines('/sites/default/files/ArchivosULPGC/gestion-academica/notas_de_corte_definitivas_2025-2026.pdf')
//   → lerroak [{y, items: [{x, y, s, rot}]}] (y beheranzko ordenan). Haztapen-taulan goiburuak biratuta daude (rot).
// PDFaren fluxuak (FlateDecode) DecompressionStream-ekin zabaltzen dira eta testu-eragileak (BT/Tm/Td/Tj/TJ, cm) irakurtzen
// dira; letra-tipoak TrueType sinpleak dira (kate literalak), beraz ez da ToUnicode taularik behar.
async function inflate(u8) {
  const ds = new DecompressionStream('deflate'); const w = ds.writable.getWriter();
  w.write(u8).catch(() => {}); w.close().catch(() => {});
  const r = ds.readable.getReader(); const parts = [];
  try { for (;;) { const { done, value } = await r.read(); if (done) break; parts.push(value); } } catch (e) {}
  const o = new Uint8Array(parts.reduce((n, p) => n + p.length, 0)); let k = 0;
  for (const p of parts) { o.set(p, k); k += p.length; } return o;
}
async function streams(buf) {
  const s = new TextDecoder('latin1').decode(buf); const re = /stream\r?\n/g; let m; const out = [];
  while ((m = re.exec(s))) {
    const st = m.index + m[0].length; const hdr = s.slice(s.lastIndexOf('obj', m.index), m.index);
    const L = +(hdr.match(/\/Length (\d+)/) || [])[1];
    out.push(new TextDecoder('latin1').decode(await inflate(buf.slice(st, st + L))));
  }
  return out;
}
function textItems(t) {
  const items = []; let tm = [1, 0, 0, 1, 0, 0], lm = tm.slice(), lead = 0, ctm = [1, 0, 0, 1, 0, 0], arr = null;
  const stack = [], cst = [];
  const tok = /\((?:\\.|[^\\)])*\)|<[0-9A-Fa-f\s]*>|\[|\]|\/[^\s\/\[\]()<>]+|-?\d*\.?\d+|[A-Za-z'"*]+/g; let m;
  const unesc = s => s.slice(1, -1).replace(/\\([nrtbf()\\]|[0-7]{1,3})/g, (a, b) =>
    ({ n: '\n', r: '\r', t: '\t', b: '\b', f: '\f', '(': '(', ')': ')', '\\': '\\' }[b] ?? String.fromCharCode(parseInt(b, 8))));
  const mul = (a, b) => [a[0] * b[0] + a[1] * b[2], a[0] * b[1] + a[1] * b[3], a[2] * b[0] + a[3] * b[2], a[2] * b[1] + a[3] * b[3],
    a[4] * b[0] + a[5] * b[2] + b[4], a[4] * b[1] + a[5] * b[3] + b[5]];
  const show = s => { const M = mul(tm, ctm); items.push({ x: +M[4].toFixed(1), y: +M[5].toFixed(1), s, rot: Math.abs(M[1]) > Math.abs(M[0]) }); };
  while ((m = tok.exec(t))) {
    const k = m[0];
    if (k === '[') { arr = []; continue; } if (k === ']') { stack.push(arr); arr = null; continue; } if (arr) { arr.push(k); continue; }
    if (!/^[A-Za-z'"*]+$/.test(k) || /^(true|false|null)$/.test(k)) { stack.push(k); continue; }
    const a = stack.splice(0);
    if (k === 'q') cst.push(ctm.slice()); else if (k === 'Q') ctm = cst.pop() || [1, 0, 0, 1, 0, 0];
    else if (k === 'cm') ctm = mul(a.map(Number), ctm);
    else if (k === 'BT') { tm = [1, 0, 0, 1, 0, 0]; lm = tm.slice(); }
    else if (k === 'Tm') { tm = a.map(Number); lm = tm.slice(); }
    else if (k === 'Td' || k === 'TD') {
      const tx = +a[0], ty = +a[1]; if (k === 'TD') lead = -ty;
      lm = [lm[0], lm[1], lm[2], lm[3], lm[4] + tx * lm[0] + ty * lm[2], lm[5] + tx * lm[1] + ty * lm[3]]; tm = lm.slice();
    } else if (k === 'T*') { lm = [lm[0], lm[1], lm[2], lm[3], lm[4] - lead * lm[2], lm[5] - lead * lm[3]]; tm = lm.slice(); }
    else if (k === 'TL') lead = +a[0];
    else if (k === 'Tj' || k === "'") { const s = a[a.length - 1]; if (s && s.startsWith('(')) show(unesc(s)); }
    else if (k === 'TJ') show((a[0] || []).filter(x => x.startsWith('(')).map(unesc).join(''));
  }
  return items.filter(i => i.s.trim());
}
async function ulpgcLines(url) {
  const st = await streams(new Uint8Array(await (await fetch(url)).arrayBuffer()));
  const its = st.filter(t => /\bBT\b/.test(t) && /Tj|TJ/.test(t) && !/begincmap/.test(t)).flatMap(textItems);
  const L = {};
  for (const it of its) { const y = Object.keys(L).find(q => Math.abs(q - it.y) <= 1.5) ?? it.y; (L[y] = L[y] || []).push(it); }
  return Object.keys(L).sort((a, b) => b - a).map(y => ({ y: +y, items: L[y].sort((a, b) => a.x - b.x) }));
}
