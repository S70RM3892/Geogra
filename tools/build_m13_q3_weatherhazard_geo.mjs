// 通し演習13 第3問 問5 図8用: 国境ポリゴン（Natural Earth 10m, world-atlas）を GeoJSON に書き出す
// 出力: tools/data/m13_q3/countries5.geojson
import { readFileSync, writeFileSync } from 'node:fs';
import { feature } from 'topojson-client';
const here = new URL('.', import.meta.url).pathname;
const topo = JSON.parse(readFileSync(here + 'node_modules/world-atlas/countries-10m.json'));
const fc = feature(topo, topo.objects.countries);
const ids = { '392': 'JPN', '528': 'NLD', '704': 'VNM', '050': 'BGD', '818': 'EGY' };
const out = fc.features.filter((f) => ids[f.id]).map((f) => ({ ...f, properties: { iso3: ids[f.id], name: f.properties.name } }));
writeFileSync(here + 'data/m13_q3/countries5.geojson', JSON.stringify({ type: 'FeatureCollection', features: out }));
console.log(out.map((f) => f.properties.iso3 + ' ' + f.geometry.type + ' ' + (f.geometry.coordinates.length)).join('\n'));
