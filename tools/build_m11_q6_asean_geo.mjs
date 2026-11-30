// 通し演習11 第6問: ASEAN諸国の国境（Natural Earth 1:10m, world-atlas）を GeoJSON に書き出す（build_m11_q6_asean_dem.py の入力）
// 使い方: node build_m11_q6_asean_geo.mjs data/m11_q6/asean_countries_10m.geojson
import { readFileSync, writeFileSync } from 'node:fs';
import { feature } from 'topojson-client';
const topo = JSON.parse(readFileSync(new URL('./node_modules/world-atlas/countries-10m.json', import.meta.url)));
const ids = {'360':'IDN','458':'MYS','608':'PHL','702':'SGP','764':'THA','704':'VNM','104':'MMR','116':'KHM','418':'LAO','096':'BRN','626':'TLS'};
const fc = feature(topo, topo.objects.countries);
const out = {type:'FeatureCollection', features: fc.features.filter(f=>ids[f.id]).map(f=>({...f, properties:{iso:ids[f.id], name:f.properties.name}}))};
console.log(out.features.map(f=>f.properties.iso+':'+f.properties.name).join(' '));
writeFileSync(process.argv[2], JSON.stringify(out));
