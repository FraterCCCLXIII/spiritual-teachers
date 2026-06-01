const fs = require('fs');
const path = require('path');
const lcp = require('/Applications/Thorium.app/Contents/Resources/app.asar.unpacked/external-assets/lcp.node');
const ROOT = path.resolve(__dirname, '..');
const out = path.join(ROOT, 'source', 'rawlinson', 'lcp_status.txt');

function log(msg) {
  fs.appendFileSync(out, msg + '\n');
}

try {
  fs.writeFileSync(out, '');
  log('exports: ' + Object.getOwnPropertyNames(lcp).join(', '));
} catch (e) {
  log('error: ' + (e && e.stack || e));
  process.exit(1);
}
