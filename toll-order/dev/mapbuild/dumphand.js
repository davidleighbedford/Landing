const fs = require('fs');
const t = fs.readFileSync('../map-uk.js', 'utf8');
const i = t.indexOf('const MAP_RAW = {'), j = t.indexOf('\n};', i);
const R = eval('(' + t.slice(i + 'const MAP_RAW = '.length, j + 2) + ')');
fs.writeFileSync('hand.json', JSON.stringify(R));
console.log(Object.keys(R).map((k) => k + ':' + R[k].length).join(' '));
