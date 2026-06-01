const fs = require("fs");
const path = require("path");
const zlib = require("zlib");

const ROOT = path.resolve(__dirname, "..");
const SOURCE_DIR = path.join(ROOT, "source", "rawlinson");
const LCP_NODE = "/Applications/Thorium.app/Contents/Resources/app.asar.unpacked/external-assets/lcp.node";
const LCPL = path.join(SOURCE_DIR, "bookofenlightene00rawl.lcpl");
const LCPDF = path.join(SOURCE_DIR, "The book of enlightened masters.lcpdf");
const OUT_DIR = SOURCE_DIR;
const OUT_PDF = path.join(OUT_DIR, "book-of-enlightened-masters.pdf");

const passphrase = process.env.ARCHIVE_ORG_EMAIL || process.argv[2];
if (!passphrase) {
  console.error("Usage: ARCHIVE_ORG_EMAIL=... electron scripts/lcp_native_decrypt.js");
  process.exit(1);
}

const crypto = require("crypto");
const passphraseHash = crypto.createHash("sha256").update(passphrase).digest("hex");

const lcp = require(LCP_NODE);
const licenseJson = fs.readFileSync(LCPL, "utf8");
const DUMMY_CRL = "-----BEGIN X509 CRL-----\nMIIB\n-----END X509 CRL-----";

function findValidPassphrase() {
  return new Promise((resolve, reject) => {
    lcp.findOneValidPassphrase(licenseJson, [passphraseHash], (err, validHash) => {
      if (err) reject(err);
      else resolve(validHash);
    });
  });
}

function createContext(validHash) {
  return new Promise((resolve, reject) => {
    lcp.createContext(licenseJson, validHash, DUMMY_CRL, (err, context) => {
      if (err) reject(err);
      else resolve(context);
    });
  });
}

function decryptBuffer(context, data) {
  return new Promise((resolve, reject) => {
    lcp.decrypt(data, context, (err, decrypted) => {
      if (err) reject(err);
      else resolve(decrypted);
    });
  });
}

async function readEncryptedPdfFromLcpdf() {
  const buf = fs.readFileSync(LCPDF);
  // .lcpdf is a zip; find local file header for *.pdf
  const pdfSig = Buffer.from("bookofenlightene00rawl.pdf");
  const nameIdx = buf.indexOf(pdfSig);
  if (nameIdx < 0) throw new Error("PDF entry not found in lcpdf");
  // Walk back to local file header signature PK\x03\x04
  let hdr = nameIdx;
  while (hdr > 0 && buf.readUInt32LE(hdr) !== 0x04034b50) hdr--;
  if (buf.readUInt32LE(hdr) !== 0x04034b50) throw new Error("ZIP local header not found");
  const compMethod = buf.readUInt16LE(hdr + 8);
  const compSize = buf.readUInt32LE(hdr + 18);
  const nameLen = buf.readUInt16LE(hdr + 26);
  const extraLen = buf.readUInt16LE(hdr + 28);
  const dataStart = hdr + 30 + nameLen + extraLen;
  const compData = buf.slice(dataStart, dataStart + compSize);
  if (compMethod === 0) return compData;
  if (compMethod === 8) return zlib.inflateRawSync(compData);
  throw new Error(`Unsupported ZIP compression method ${compMethod}`);
}

async function main() {
  fs.mkdirSync(OUT_DIR, { recursive: true });
  const validHash = await findValidPassphrase();
  const context = await createContext(validHash);
  const encryptedPdf = await readEncryptedPdfFromLcpdf();
  const decrypted = await decryptBuffer(context, encryptedPdf);
  if (!decrypted.slice(0, 5).equals(Buffer.from("%PDF-"))) {
    throw new Error("Decrypted output is not a PDF");
  }
  fs.writeFileSync(OUT_PDF, decrypted);
  console.log(`Decrypted PDF: ${OUT_PDF} (${decrypted.length} bytes)`);
}

main().catch((err) => {
  console.error("Native LCP decrypt failed:", err);
  process.exit(2);
});
