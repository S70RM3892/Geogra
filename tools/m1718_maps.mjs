// 通し演習17・18 用：標準入力の JSON（figs.mjs の map() の引数のリスト）から世界地図の SVG を作り、JSON で返す。
// figs.mjs と node_modules は元リポジトリのものを読むだけ（変更しない）。
import { readFileSync } from 'node:fs';
import { map } from './figs.mjs';
const specs = JSON.parse(readFileSync(0, 'utf-8'));
const out = specs.map((s) => map(s));
process.stdout.write(JSON.stringify(out));
