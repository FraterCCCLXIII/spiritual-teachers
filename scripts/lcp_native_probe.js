const fs = require('fs');
const path = require('path');
const lcp = require('/Applications/Thorium.app/Contents/Resources/app.asar.unpacked/external-assets/lcp.node');
const out = '/Users/paulbloch/Documents/Claude/Projects/Spiritual Teachers/scripts/rawlinson-extract/lcp_status.txt';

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
