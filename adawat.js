/* أدوات المتصفح — ضغط الصور، رمز QR، دمج وتقسيم PDF.
   كل حاجة بتشتغل على جهاز الزائر: مفيش أي رفع لأي خادم، ومفيش تتبّع. */
(function () {
  function $(id) { return document.getElementById(id); }
  function bytes(n) {
    if (n < 1024) return n + ' بايت';
    if (n < 1024 * 1024) return (n / 1024).toFixed(0) + ' كيلوبايت';
    return (n / (1024 * 1024)).toFixed(1) + ' ميجا';
  }
  function note(el, msg, bad) {
    if (!el) return;
    el.textContent = msg || '';
    el.className = 'tool-note' + (bad ? ' bad' : '');
  }

  /* ختم المكتبة — سطر واحد صغير أسفل الملف. الزائر جه يظبط ملفه مش يتفرّج على إعلان،
     فالسطر صغير ومقروء ومش فوق المحتوى. (قرار main ٢٠٢٦-١٢-٢٨) */
  var STAMP_AR = 'مكتبة عز للذكاء الاصطناعي';
  var STAMP_URL = 'ezz-library.pages.dev';
  function stampImage(canvas, w, h) {
    /* الخط نسبي لعرض الصورة **النهائي** (بعد التصغير) — ١.٨٪ بحد أدنى ١١ بكسل، ومن غير حد أقصى.
       سبب النسبية (قرار main ٢٠٢٦-١٢-٢٨): ١١px ثابت على صورة ٤٠٠٠px = ٠.٢٧٪ من العرض،
       يعني الختم موجود على الورق ومش موجود في الحقيقة.
       وسيب الحد الأقصى بعيد (قرار main ٢٠٢٦-١٢-٢٨): صورة ٣٠٠٠px بحد ٢٨px = ٠.٩٣٪، ولما
       الصورة تتصغّر للنشر (١٠٨٠px) الخط يبقى ١٠px ويختفي — والختم غرضه الانتشار. */
    var fontPx = Math.max(11, Math.round(w * 0.018));
    var out = document.createElement('canvas');
    out.width = w; out.height = h + Math.max(24, Math.round(fontPx * 2.2));
    var g = out.getContext('2d');
    g.fillStyle = '#ffffff';
    g.fillRect(0, 0, out.width, out.height);
    g.drawImage(canvas, 0, 0);
    g.fillStyle = '#5b6b80';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.direction = 'rtl';
    var line = STAMP_AR + ' · ' + STAMP_URL;
    /* الصور الضيقة جدًا: نصغر لحد ما السطر يدخل كامل بدل ما يتقص. */
    g.font = fontPx + 'px system-ui, -apple-system, "Segoe UI", Tahoma, sans-serif';
    while (fontPx > 9 && g.measureText(line).width > w * 0.96) {
      fontPx -= 1;
      g.font = fontPx + 'px system-ui, -apple-system, "Segoe UI", Tahoma, sans-serif';
    }
    var stripH = out.height - h;
    g.fillText(line, out.width / 2, h + stripH / 2);
    return out;
  }
  function stampPng(cb) {
    /* صورة الختم اللي بتتحط كصفحة أخيرة في PDF — الرسم بالكانفس عشان العربي يطلع صح
       (pdf-lib مفيهاش خطوط عربية). */
    var w = 1000, h = 120;
    var c = document.createElement('canvas');
    c.width = w; c.height = h;
    var g = c.getContext('2d');
    g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#0A1A33';
    g.font = '30px system-ui, -apple-system, "Segoe UI", Tahoma, sans-serif';
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.direction = 'rtl';
    g.fillText(STAMP_AR + ' · ' + STAMP_URL, w / 2, h / 2);
    c.toBlob(function (b) {
      if (!b) { cb(null); return; }
      var r = new FileReader();
      r.onload = function () { cb(new Uint8Array(r.result)); };
      r.onerror = function () { cb(null); };
      r.readAsArrayBuffer(b);
    }, 'image/png');
  }

  function withStampPage(bytes, lib) {
    return new Promise(function (resolve) {
      stampPng(function (png) {
        if (!png) { resolve(bytes); return; }
        EzzPDF.appendStampPage(bytes, lib, png).then(resolve, function () { resolve(bytes); });
      });
    });
  }

  function download(blob, name) {
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = name;
    document.body.appendChild(a);
    a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 4000);
  }

  /* ---------- 1) ضغط الصور ---------- */
  function initImage() {
    var input = $('imgFile'), run = $('imgRun'), out = $('imgOut'), info = $('imgInfo');
    if (!input || !run) return;
    var picked = null;
    input.addEventListener('change', function () {
      picked = input.files && input.files[0] ? input.files[0] : null;
      note(info, picked ? picked.name + ' — ' + bytes(picked.size) : '');
      if (out) out.innerHTML = '';
    });
    run.addEventListener('click', function () {
      if (!picked) { note(info, 'اختار صورة الأول', true); return; }
      if (!/^image\//.test(picked.type)) { note(info, 'الملف مش صورة', true); return; }
      var maxW = parseInt(($('imgMax') || {}).value || '1600', 10);
      var quality = parseInt(($('imgQ') || {}).value || '75', 10) / 100;
      var url = URL.createObjectURL(picked);
      var img = new Image();
      img.onload = function () {
        var w = img.naturalWidth, h = img.naturalHeight;
        if (maxW && w > maxW) { h = Math.round(h * maxW / w); w = maxW; }
        var c = document.createElement('canvas');
        c.width = w; c.height = h;
        c.getContext('2d').drawImage(img, 0, 0, w, h);
        URL.revokeObjectURL(url);
        var type = (picked.type === 'image/png') ? 'image/png' : 'image/jpeg';
        c = stampImage(c, w, h);
        c.toBlob(function (blob) {
          if (!blob) { note(info, 'المتصفح مش قادر يضغط الصيغة دي', true); return; }
          var saved = picked.size ? Math.max(0, 100 - Math.round(blob.size / picked.size * 100)) : 0;
          note(info, 'الأصل ' + bytes(picked.size) + ' ← الناتج ' + bytes(blob.size) +
            ' (' + w + '×' + h + ')' + (saved > 0 ? ' — أقل بـ' + saved + '%' : ''));
          if (out) {
            out.innerHTML = '';
            var a = document.createElement('button');
            a.className = 'btn btn-primary';
            a.textContent = 'نزّل الصورة المضغوطة';
            a.addEventListener('click', function () {
              download(blob, 'ezz-' + w + 'x' + h + (type === 'image/png' ? '.png' : '.jpg'));
            });
            out.appendChild(a);
          }
        }, type, quality);
      };
      img.onerror = function () { note(info, 'مش قادر أقرا الصورة دي', true); };
      img.src = url;
    });
  }

  /* ---------- 2) رمز QR ---------- */
  /* استثناء مقصود (قرار main ٢٠٢٦-١٢-٢٨): رمز الـQR مابيتختمش.
     الختم تحته ممكن ياكل الـquiet zone ويكسر المسح، وQR مش بيمسح مش بيفيد حد.
     اسم المكتبة والرابط موجودين على الصفحة حواليه. متصلّحهاش. */
  function initQR() {
    var run = $('qrRun'), text = $('qrText'), out = $('qrOut'), info = $('qrInfo');
    if (!run) return;
    run.addEventListener('click', function () {
      var val = (text && text.value || '').trim();
      if (!val) { note(info, 'اكتب نصًا أو رابطًا الأول', true); return; }
      if (typeof qrcode !== 'function') { note(info, 'مكتبة QR مش محمّلة', true); return; }
      var size = parseInt(($('qrSize') || {}).value || '320', 10);
      try {
        var qr = qrcode(0, 'M');
        qr.addData(val);
        qr.make();
        var svg = qr.createSvgTag({ cellSize: Math.max(2, Math.round(size / qr.getModuleCount())), margin: 2 });
        out.innerHTML = svg;
        note(info, 'جاهز — ' + size + ' بكسل تقريبًا. تقدر تحفظه من الزر تحت.');
        var btn = document.createElement('button');
        btn.className = 'btn btn-primary';
        btn.textContent = 'نزّل الرمز PNG';
        btn.addEventListener('click', function () {
          var img = new Image();
          var blob = new Blob([svg], { type: 'image/svg+xml' });
          var u = URL.createObjectURL(blob);
          img.onload = function () {
            var c = document.createElement('canvas');
            c.width = size; c.height = size;
            c.getContext('2d').fillStyle = '#fff';
            c.getContext('2d').fillRect(0, 0, size, size);
            c.getContext('2d').drawImage(img, 0, 0, size, size);
            URL.revokeObjectURL(u);
            c.toBlob(function (b) { download(b, 'ezz-qr.png'); }, 'image/png');
          };
          img.src = u;
        });
        out.appendChild(btn);
      } catch (e) {
        note(info, 'النص طويل أوي على رمز واحد — قصّره أو جزّئه', true);
      }
    });
  }

  /* ---------- 3) PDF ---------- */
  var pdfLibPromise = null;
  function loadPDFLib() {
    if (window.PDFLib) return Promise.resolve(window.PDFLib);
    if (pdfLibPromise) return pdfLibPromise;
    pdfLibPromise = new Promise(function (resolve, reject) {
      var s = document.createElement('script');
      s.src = 'vendor/pdf-lib.min.js';
      s.onload = function () { resolve(window.PDFLib); };
      s.onerror = function () { reject(new Error('مش قادر أحمّل مكتبة PDF')); };
      document.head.appendChild(s);
    });
    return pdfLibPromise;
  }
  function readFile(f) {
    return new Promise(function (res, rej) {
      var r = new FileReader();
      r.onload = function () { res(r.result); };
      r.onerror = function () { rej(new Error('مش قادر أقرا الملف')); };
      r.readAsArrayBuffer(f);
    });
  }
  function initPDF() {
    var mergeBtn = $('pdfMerge'), splitBtn = $('pdfSplit');
    if (!mergeBtn && !splitBtn) return;
    if (mergeBtn) mergeBtn.addEventListener('click', async function () {
      var info = $('pdfInfo'), files = ($('pdfFiles') || {}).files;
      if (!files || !files.length) { note(info, 'اختار ملفين PDF على الأقل', true); return; }
      note(info, 'بشتغل…');
      try {
        var lib = await loadPDFLib();
        var bufs = [];
        for (var i = 0; i < files.length; i++) bufs.push(await readFile(files[i]));
        var out = await EzzPDF.merge(bufs, lib);
        var pages = await EzzPDF.pageCount(out.buffer, lib);
        out = await withStampPage(out, lib);
        download(new Blob([out], { type: 'application/pdf' }), 'ezz-merged.pdf');
        note(info, 'اتدمج ' + files.length + ' ملف في ملف واحد — ' + pages + ' صفحة');
      } catch (e) { note(info, 'فشل الدمج: ' + e.message, true); }
    });
    if (splitBtn) splitBtn.addEventListener('click', async function () {
      var info = $('pdfInfo'), f = (($('pdfFile') || {}).files || [])[0];
      var spec = (($('pdfRange') || {}).value || '').trim();
      if (!f) { note(info, 'اختار ملف PDF الأول', true); return; }
      if (!spec) { note(info, 'اكتب النطاق، مثال: 1-3 أو 2,5', true); return; }
      note(info, 'بشتغل…');
      try {
        var lib = await loadPDFLib();
        var buf = await readFile(f);
        var out = await EzzPDF.split(buf, spec, lib);
        var pages = await EzzPDF.pageCount(out.buffer, lib);
        out = await withStampPage(out, lib);
        download(new Blob([out], { type: 'application/pdf' }), 'ezz-split.pdf');
        note(info, 'اتقصّ ' + pages + ' صفحة في ملف جديد');
      } catch (e) { note(info, 'فشل التقسيم: ' + e.message, true); }
    });
  }

  function boot() { initImage(); initQR(); initPDF(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
