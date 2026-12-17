// 通し演習23・24の地図（白黒SVG）を作る。使い方: node tools/m2324_map.mjs '<JSONの仕様>' > out.svg
// 国境データ: Natural Earth（world-atlas、元リポジトリ tools/node_modules にあるものを読むだけ）
// 仕様: {width, height, proj: 'robinson'|'mercator'|'azeq'|'eqr', center:[lon,lat], rotate:[..], extent:[[w,s],[e,n]], detail:110|50|10,
//        shaded:[{id, fill}], points:[{lon,lat,label,dx,dy,mk}], circles:[{km, label}], graticule:bool, sphere:bool,
//        labels:[{lon,lat,text,size}], lines:[{coords:[[lon,lat]...], dash, width}]}
import { readFileSync } from 'node:fs';
const NM = new URL('./node_modules/', import.meta.url).pathname;
const { feature, mesh } = await import(NM + 'topojson-client/dist/topojson-client.js');
const d3 = await import(NM + 'd3-geo/src/index.js');
const d3p = await import(NM + 'd3-geo-projection/src/index.js');

const spec = JSON.parse(process.argv[2]);
const { width = 600, height = 360, detail = 110 } = spec;
const topo = JSON.parse(readFileSync(NM + `world-atlas/countries-${detail === 10 ? '10m' : detail === 50 ? '50m' : '110m'}.json`));
let countries = feature(topo, topo.objects.countries);
const FONT = `font-family="'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif"`;
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
// 向きが逆の多角形を直す（10m・50mで起きる）
const fix = (f) => {
  const rev = (poly) => poly.map((ring) => ring.slice().reverse());
  const ok = (poly) => d3.geoArea({ type: 'Polygon', coordinates: poly }) <= 2 * Math.PI ? poly : rev(poly);
  if (!f.geometry) return f;
  if (f.geometry.type === 'Polygon') return { ...f, geometry: { type: 'Polygon', coordinates: ok(f.geometry.coordinates) } };
  return { ...f, geometry: { type: 'MultiPolygon', coordinates: f.geometry.coordinates.map(ok) } };
};
countries = { ...countries, features: countries.features.map(fix) };
let proj;
if (spec.proj === 'mercator') proj = d3.geoMercator().rotate(spec.rotate || [0, 0]);
else if (spec.proj === 'azeq') proj = d3.geoAzimuthalEquidistant().rotate([-spec.center[0], -spec.center[1]]).clipAngle(179.9);
else if (spec.proj === 'eqr') proj = d3.geoEquirectangular().rotate(spec.rotate || [0, 0]);
else proj = d3p.geoRobinson().rotate(spec.rotate || [-10, 0]);
if (spec.extent) {
  const [[w, s], [e, n]] = spec.extent;
  const pts = [];
  for (let i = 0; i <= 10; i++) { pts.push([w + (e - w) * i / 10, s], [w + (e - w) * i / 10, n], [w, s + (n - s) * i / 10], [e, s + (n - s) * i / 10]); }
  proj = proj.fitExtent([[4, 4], [width - 4, height - 4]], { type: 'MultiPoint', coordinates: pts });
  proj = proj.clipExtent([[-2, -2], [width + 2, height + 2]]);
} else proj = proj.fitExtent([[6, 6], [width - 6, height - 6]], { type: 'Sphere' });
const path = d3.geoPath(proj); if (path.digits) path.digits(1);
const fillOf = new Map((spec.shaded || []).map((s) => [s.id, s.fill || '#888']));
let o = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}">`;
o += `<defs><clipPath id="mclip"><rect width="${width}" height="${height}"/></clipPath>`;
o += `<pattern id="mhatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="5" height="5" fill="#fff"/><line x1="0" y1="0" x2="0" y2="5" stroke="#000" stroke-width="1.4"/></pattern></defs>`;
o += `<g clip-path="url(#mclip)"><rect width="${width}" height="${height}" fill="${spec.sea || '#fff'}"/>`;
if (spec.sphere) o += `<path d="${path({ type: 'Sphere' })}" fill="#fff" stroke="#000" stroke-width="1"/>`;
if (spec.graticule) o += `<path d="${path(d3.geoGraticule().step(spec.gstep || [30, 30])())}" fill="none" stroke="#aaa" stroke-width="0.5"/>`;
const rnd = (d) => (d || '').replace(/(\d+\.\d)\d+/g, '$1');
let feats = countries.features;
if (spec.extent) {
  const [[w0, s0], [e0, n0]] = spec.extent;
  const m = 15;
  feats = feats.filter((f) => { const [[a, b], [c, d]] = d3.geoBounds(f); return c < a || !(c < w0 - m || a > e0 + m || d < s0 - m || b > n0 + m); });
}
for (const f of feats) o += `<path d="${rnd(path(f))}" fill="${fillOf.get(f.id) || spec.land || '#e2e2e2'}" stroke="${spec.border || '#666'}" stroke-width="${spec.bw || 0.5}" stroke-linejoin="round"/>`;
for (const c of spec.circles || []) {
  const circle = d3.geoCircle().center(spec.center).radius(c.km / 111.195)();
  o += `<path d="${path(circle)}" fill="none" stroke="#000" stroke-width="0.9" stroke-dasharray="5 3"/>`;
  if (c.label) {
    const [x, y] = proj(d3.geoDestination ? [0, 0] : [0, 0]);
    void x; void y;
  }
}
for (const ln of spec.lines || []) {
  o += `<path d="${path({ type: 'LineString', coordinates: ln.coords })}" fill="none" stroke="#000" stroke-width="${ln.width || 2}" ${ln.dash ? `stroke-dasharray="${ln.dash}"` : ''}/>`;
}
const label = (x, y, text, size = 15, bold = true) => {
  const w = [...text].length * size * 0.95 + 6;
  return `<rect x="${x - w / 2}" y="${y - size}" width="${w}" height="${size + 4}" fill="#fff" opacity="0.85"/><text x="${x}" y="${y}" font-size="${size}" text-anchor="middle" ${FONT}${bold ? ' font-weight="bold"' : ''}>${esc(text)}</text>`;
};
for (const p of spec.points || []) {
  const [x, y] = proj([p.lon, p.lat]);
  if (p.mk === 'star') o += `<path d="M${x},${y - 7} L${x + 2},${y - 2} L${x + 7},${y - 2} L${x + 3},${y + 1.5} L${x + 4.5},${y + 7} L${x},${y + 3.8} L${x - 4.5},${y + 7} L${x - 3},${y + 1.5} L${x - 7},${y - 2} L${x - 2},${y - 2} z" fill="#000"/>`;
  else if (p.mk === 'sq') o += `<rect x="${x - 4}" y="${y - 4}" width="8" height="8" fill="#000"/>`;
  else if (p.mk !== 'none') o += `<circle cx="${x}" cy="${y}" r="4.2" fill="#000" stroke="#fff" stroke-width="1.2"/>`;
  if (p.label) o += label(x + (p.dx ?? 0), y + (p.dy ?? -9), p.label, p.size || 16);
}
for (const t of spec.labels || []) {
  const [x, y] = proj([t.lon, t.lat]);
  o += `<text x="${x}" y="${y}" font-size="${t.size || 11}" text-anchor="middle" ${FONT} fill="#000">${esc(t.text)}</text>`;
}
for (const c of spec.circles || []) {
  if (!c.label) continue;
  const at = c.at || [spec.center[0] + 0.0001, spec.center[1] - c.km / 111.195];
  const [x, y] = proj(at);
  o += `<text x="${x}" y="${y + 4}" font-size="11" text-anchor="middle" ${FONT} fill="#000" stroke="#fff" stroke-width="3" paint-order="stroke">${esc(c.label)}</text>`;
}
o += `</g><rect width="${width}" height="${height}" fill="none" stroke="#000"/></svg>`;
process.stdout.write(o);
