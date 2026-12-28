/* عمليات PDF الخالصة — من غير أي DOM، عشان تتختبر في Node وفي المتصفح بنفس الكود.
   المكتبة (pdf-lib) بتتبعت كوسيط، مش بتتحمّل هنا. */
(function (global) {
  function parseRanges(spec, max) {
    var out = [];
    String(spec || '').split(',').forEach(function (part) {
      part = part.trim();
      if (!part) return;
      var m = part.match(/^(\d+)\s*-\s*(\d+)$/);
      if (m) {
        var a = parseInt(m[1], 10), b = parseInt(m[2], 10);
        if (a > b) { var t = a; a = b; b = t; }
        for (var i = a; i <= b; i++) if (i >= 1 && i <= max) out.push(i - 1);
        return;
      }
      if (/^\d+$/.test(part)) {
        var n = parseInt(part, 10);
        if (n >= 1 && n <= max) out.push(n - 1);
      }
    });
    return out;
  }

  async function merge(buffers, PDFLib) {
    var doc = await PDFLib.PDFDocument.create();
    for (var i = 0; i < buffers.length; i++) {
      var src = await PDFLib.PDFDocument.load(buffers[i], { ignoreEncryption: true });
      var pages = await doc.copyPages(src, src.getPageIndices());
      pages.forEach(function (p) { doc.addPage(p); });
    }
    return doc.save();
  }

  async function split(buffer, spec, PDFLib) {
    var src = await PDFLib.PDFDocument.load(buffer, { ignoreEncryption: true });
    var idx = parseRanges(spec, src.getPageCount());
    if (!idx.length) throw new Error('مفيش صفحات مطابقة للنطاق المكتوب');
    var out = await PDFLib.PDFDocument.create();
    var pages = await out.copyPages(src, idx);
    pages.forEach(function (p) { out.addPage(p); });
    return out.save();
  }

  async function pageCount(buffer, PDFLib) {
    var doc = await PDFLib.PDFDocument.load(buffer, { ignoreEncryption: true });
    return doc.getPageCount();
  }


  /* صفحة ختم صغيرة في آخر الملف — قرار main ٢٠٢٦-١٢-٢٨: صفحة أخيرة، مش تذييل
     متكرر على مستند الزائر. الصورة بتيجي جاهزة من الكانفس عشان العربي. */
  async function appendStampPage(pdfBytes, PDFLib, pngBytes) {
    if (!pngBytes) return pdfBytes;
    var doc = await PDFLib.PDFDocument.load(pdfBytes, { ignoreEncryption: true });
    var img = await doc.embedPng(pngBytes);
    var w = 420, h = Math.round(420 * img.height / img.width);
    var page = doc.addPage([w, h]);
    page.drawImage(img, { x: 0, y: 0, width: w, height: h });
    return doc.save();
  }

  global.EzzPDF = { parseRanges: parseRanges, merge: merge, split: split, pageCount: pageCount, appendStampPage: appendStampPage };
})(typeof window !== 'undefined' ? window : globalThis);
