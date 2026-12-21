/* اختبار دمج وتقسيم PDF — تشغيل: node tools/test_pdf_ops.mjs */
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const PDFLib = require('../vendor/pdf-lib.min.js');

// pdf-ops.js بيحط نفسه على globalThis لو مفيش window — بنستورده في نفس الـrealm
// عشان الـUint8Array يفضل من نفس البيئة ومكتبة pdf-lib تقبله.
await import('../pdf-ops.js');
const EzzPDF = globalThis.EzzPDF;

let pass = 0, fail = 0;
const ok = (name, cond, extra) => {
  if (cond) { pass++; console.log('PASS  ' + name); }
  else { fail++; console.log('FAIL  ' + name + (extra ? '  -- ' + extra : '')); }
};

async function makePdf(n) {
  const doc = await PDFLib.PDFDocument.create();
  for (let i = 0; i < n; i++) doc.addPage([300, 400]);
  return await doc.save();
}

const a = await makePdf(2), b = await makePdf(3);
const merged = await EzzPDF.merge([a, b], PDFLib);
ok('دمج 2+3 صفحات = 5', (await EzzPDF.pageCount(merged.buffer, PDFLib)) === 5);

const two = await EzzPDF.split(merged, '1-2', PDFLib);
ok('تقسيم 1-2 = صفحتين', (await EzzPDF.pageCount(two.buffer, PDFLib)) === 2);

const picks = await EzzPDF.split(merged, '2,5', PDFLib);
ok('تقسيم 2,5 = صفحتين', (await EzzPDF.pageCount(picks.buffer, PDFLib)) === 2);

ok('نطاق مقلوب 3-1 بيتقرأ صح', EzzPDF.parseRanges('3-1', 5).length === 3);
ok('نطاق بره الملف بيتقصّر', EzzPDF.parseRanges('4-99', 5).join(',') === '3,4');
ok('نص فاضي = مفيش صفحات', EzzPDF.parseRanges('', 5).length === 0);
let threw = false;
try { await EzzPDF.split(merged, '9-12', PDFLib); } catch (e) { threw = true; }
ok('نطاق مش موجود بيرمي خطأ واضح', threw);

console.log('\n' + pass + ' passed, ' + fail + ' failed');
process.exit(fail ? 1 : 0);
