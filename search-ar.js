/* تطبيع البحث العربي — إزالة التشكيل، توحيد الألف والتاء المربوطة والياء، الأرقام العربية،
   وحذف «ال» التعريف، مع تحمّل خطأ إملائي واحد في الكلمات الطويلة.
   بيشتغل في المتصفح، ومفيش أي إرسال لأي خادم. */
(function (global) {
  var DIACRITICS = /[\u064B-\u0652\u0670\u0640\u06D6-\u06ED]/g;
  var AR_DIGITS = '٠١٢٣٤٥٦٧٨٩';
  var FA_DIGITS = '۰۱۲۳۴۵۶۷۸۹';

  function normalize(s) {
    return String(s == null ? '' : s).toLowerCase()
      .replace(DIACRITICS, '')
      .replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ؤ/g, 'و').replace(/ئ/g, 'ي').replace(/ة/g, 'ه')
      .replace(/[٠-٩]/g, function (d) { return String(AR_DIGITS.indexOf(d)); })
      .replace(/[۰-۹]/g, function (d) { return String(FA_DIGITS.indexOf(d)); })
      .replace(/[^\p{L}\p{N}]+/gu, ' ')
      .trim();
  }

  function words(s) {
    return normalize(s).split(' ').filter(Boolean).map(function (w) {
      /* «ال» التعريف بتتشال عشان «الصور» تلاقي «صور» */
      if (w.length > 3 && w.slice(0, 2) === 'ال') return w.slice(2);
      return w;
    });
  }

  /* مسافة تحرير واحدة بالكتير: حرف زايد، ناقص، أو متبدل */
  function withinOneEdit(a, b) {
    if (a === b) return true;
    var la = a.length, lb = b.length;
    if (Math.abs(la - lb) > 1) return false;
    var i = 0, j = 0, edits = 0;
    while (i < la && j < lb) {
      if (a[i] === b[j]) { i++; j++; continue; }
      if (++edits > 1) return false;
      if (la > lb) { i++; } else if (lb > la) { j++; } else { i++; j++; }
    }
    return true;
  }

  function tokenHit(qt, word) {
    if (!qt || !word) return 0;
    if (word === qt) return 4;
    if (word.indexOf(qt) === 0) return 3;
    if (word.indexOf(qt) > -1) return 2;
    // (٣٠ ديسمبر ٢٠٢٦) «معاش» كانت بتطابق «معاك» و«معاه»: فرق حرف واحد مسموح
    // للكلمات ٤ حروف وأكتر، والكلمتين التلاتة ٤ حروف. القاعدة بقت: فرق الحرف
    // للكلمات ٥ حروف وأكتر بس؛ الأقصر مطابقة وبادئة.
    if (qt.length >= 5 && withinOneEdit(qt, word)) return 1;
    return 0;
  }

  /* هل كل كلمة في البحث موجودة في النص؟ (ترتيب الكلمات مش مهم) */
  function match(hay, q) {
    var qs = words(q);
    if (!qs.length) return true;
    var hw = words(hay);
    return qs.every(function (qt) {
      return hw.some(function (w) { return tokenHit(qt, w) > 0; });
    });
  }

  /* نتيجة ترتيب: الاسم بيوزن أكتر من بقية النص، وأي كلمة مش موجودة = صفر */
  function score(name, hay, q) {
    var qs = words(q);
    if (!qs.length) return 0;
    var nw = words(name), hw = words(hay), total = 0;
    for (var i = 0; i < qs.length; i++) {
      var best = 0;
      nw.forEach(function (w) { var s = tokenHit(qs[i], w); if (s > best) best = s; });
      if (best) { best += 2; } else {
        hw.forEach(function (w) { var s = tokenHit(qs[i], w); if (s > best) best = s; });
      }
      if (!best) return 0;
      total += best;
    }
    return total;
  }

  /* (٣١ ديسمبر ٢٠٢٦، main) البحث بالجملة الطبيعية كان بيرجّع صفر: `score` بيرجّع
     صفر لو أي كلمة في الجملة مش موجودة، وده AND صارم. الزائر اللي بيكتب «عايز
     أتعلم برمجة من الصفر» مش بيدوّر على كل كلمة، بيدوّر على أقرب حاجة.
     `rank` بيحسب التغطية: كل كلمة بتلاقي حاجة بتزوّد النتيجة، والتغطية الكاملة
     بتاخد مكافأة — فالنتيجة الكاملة بتسبق الجزئية دايمًا. */
  var STOP = ('من في على عن الى إلى ما ماذا هل هو هي هم مع او أو ثم كل بعض اي أي ' +
              'كيف اين أين لي ليه لماذا فيه فيها اللي الذي التي ده دي هذا هذه عند ' +
              'عايز عاوز اتعلم اتعلمى عاوزة').split(/\s+/);
  function content(qs) {
    var out = qs.filter(function (w) { return STOP.indexOf(w) < 0 && w.length > 1; });
    return out.length ? out : qs;   /* لو كله كلمات وظيفية، منفلترهاش */
  }

  function rank(name, hay, q) {
    var qs = content(words(q));
    if (!qs.length) return 0;
    var nw = words(name), hw = words(hay), total = 0, hits = 0;
    for (var i = 0; i < qs.length; i++) {
      var best = 0;
      nw.forEach(function (w) { var s = tokenHit(qs[i], w); if (s > best) best = s; });
      if (best) { best += 2; } else {
        hw.forEach(function (w) { var s = tokenHit(qs[i], w); if (s > best) best = s; });
      }
      if (best) { hits++; total += best; }
    }
    if (!hits) return 0;
    /* التغطية الكاملة = ١٠٠ نقطة مكافأة، عشان النتيجة اللي فيها كل الكلمات
       تفضل فوق أي نتيجة جزئية مهما كان مجموع أوزانها. */
    return total + (hits === qs.length ? 100 : Math.round(100 * hits / qs.length));
  }

  /* الكلمات اللي اتطابقت فعلًا — عشان «قصدك؟» تقترح كلمات موجودة في المكتبة */
  function matchedWords(hay, q) {
    var qs = content(words(q)), hw = words(hay), out = [];
    qs.forEach(function (qt) {
      if (hw.some(function (w) { return tokenHit(qt, w) > 0; })) out.push(qt);
    });
    return out;
  }

  global.EzzAR = { normalize: normalize, words: words, match: match, score: score,
                   rank: rank, matchedWords: matchedWords };
})(typeof window !== 'undefined' ? window : globalThis);
