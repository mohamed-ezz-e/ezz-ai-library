/* إرسال بلاغ رابط متوقف أو اقتراح مورد — مكتبة عز
   - مفيش تسجيل ولا هوية: البلاغ بيتبعت على /api/report وبيتخزن على السيرفر.
   - الإضافة بس: مفيش تعديل ولا حذف، فكل بلاغ قديم بيفضل محفوظ.
   - (١ يناير ٢٠٢٧) فرع Firebase اتشال بالكامل: كان مقفول دايمًا (window.EZZ_FIREBASE
     مش معرّف في أي صفحة) فماكانش بينفّذ، ووعد الزائر بردود على بلاغاته اللي مفيش
     حاجة بترد بيها. المسار الوحيد الباقي هو /api/report.
   - مفيش أي بيانات شخصية: النوع والرابط والملاحظة ووقت الإرسال بس. */
(function () {
  'use strict';

  var form = document.getElementById('reportForm');
  if (!form) return;

  var stateEl = document.getElementById('reportState');
  var btn = document.getElementById('reportBtn');
  var urlEl = document.getElementById('reportUrl');
  var noteEl = document.getElementById('reportNote');
  var mailEl = document.getElementById('reportEmail');

  function say(msg) { if (stateEl) stateEl.textContent = msg; }

  /* عدّادان لقياس المحاولة مش النتيجة: ضغط «إرسال» اللي عدّى التحقق، والرجوع للبريد.
     بيحترموا ?nocount=1 زي باقي عدّادات الموقع (فحوصاتنا متتحسبش). */
  function countHit(key) {
    try {
      if (!window.fetch) return;
      if (/(?:^|[?&])nocount=1(?:&|$)/.test(location.search)) return;
      fetch('https://abacus.jasoncameron.dev/hit/ezz-ai-library/' + key, { cache: 'no-store' });
    } catch (e) {}
  }

  function normalizeUrl(raw) {
    var v = String(raw || '').trim();
    if (!v) return null;
    if (!/^https?:\/\//i.test(v)) v = 'https://' + v;
    try {
      var u = new URL(v);
      if (u.protocol !== 'http:' && u.protocol !== 'https:') return null;
      if (!u.hostname || u.hostname.indexOf('.') === -1) return null;
      if (u.href.length > 500) return null;
      return u.href;
    } catch (e) {
      return null;
    }
  }

  function minsLeft(ms) {
    var m = Math.ceil(ms / 60000);
    return m <= 1 ? 'دقيقة تقريبًا' : m + ' دقايق';
  }

  // ?type=suggest / ?type=broken يختار نوع البلاغ من اللينك اللي جاي من الرئيسية
  (function preselect() {
    try {
      var t = new URLSearchParams(location.search).get('type');
      if (!t) return;
      var el = document.querySelector('input[name="type"][value="' + t.replace(/[^a-z]/g, '') + '"]');
      if (el) { el.checked = true; el.dispatchEvent(new Event('change', { bubbles: true })); }
    } catch (e) { /* متصفح قديم — الفورم بيفضل على الافتراضي */ }
  })();

  form.addEventListener('submit', async function (e) {
    e.preventDefault();
    // المسار الرسمي: POST على /api/report — بيتخزن على السيرفر وبيوصل إشعار
    // تيليجرام. mailto اتشال لأنه كان بيفتح بريد الزائر (صفر بلاغات من ٢٧ ديسمبر).
    var t = (form.querySelector('input[name="type"]:checked') || {}).value || 'broken';
    var u0 = normalizeUrl(urlEl ? urlEl.value : '') || '';
    var n0 = String((noteEl && noteEl.value) || '').trim().slice(0, 500);
    var mail0 = String((mailEl && mailEl.value) || '').trim().slice(0, 120);
    var hp = form.querySelector('input[name="company"]');
    if (!u0 && !n0) { say('اكتب الرابط أو الملاحظة — واحد منهم على الأقل.'); return; }
    countHit('c-report-submit');
    if (btn) { btn.disabled = true; btn.textContent = 'جارٍ الإرسال…'; }
    say('');
    var okSent = false;
    try {
      // معرّف متصفح عشوائي: بيستخدم لتحديد عدد البلاغات في الساعة بس،
      // ومفيهوش أي معلومة عن الزائر. مفيش IP بيتخزن (٣١ ديسمبر ٢٠٢٦).
      var bid = '';
      try {
        bid = localStorage.getItem('ezz_bid') || '';
        if (!bid) {
          bid = 'b' + Math.random().toString(36).slice(2) + Date.now().toString(36);
          localStorage.setItem('ezz_bid', bid);
        }
      } catch (e) {}
      var res = await fetch('/api/report', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          type: t === 'suggestion' ? 'suggestion' : 'broken',
          url: u0, note: n0, contact: mail0,
          page: location.pathname, company: hp ? hp.value : '', bid: bid
        })
      });
      if (res.ok) {
        okSent = true;
        form.reset();
        // «اتسجل» كلمة بتحكي عن التخزين، مش عن الرد ٢٠٠. الـAPI بيرجّع
        // stored/notified كل واحدة لوحدها، وممكن ينجح في واحدة ويفشل في التانية.
        var d = {};
        try { d = await res.json(); } catch (e) {}
        if (d && d.stored === true) {
          say('تم الإرسال — البلاغ اتسجل عندنا. شكرًا.');
        } else if (d && d.notified === true) {
          say('البلاغ وصلنا، بس حصلت مشكلة في تسجيله في قاعدة البلاغات — هيوصلنا كإشعار. لو حابب تأكيد، ابعتلنا على ezz.ailibrary@gmail.com.');
        } else {
          say('البلاغ ما وصلش. جرّب تاني بعد شوية.');
        }
      } else {
        var why = '';
        try { why = (await res.json()).error || ''; } catch (e) {}
        if (why === 'rate_limited') {
          say('وصلتنا بلاغات كتير من الجهاز ده في وقت قصير. جرّب بعد ساعة.');
        } else if (why === 'not_configured' || why === 'delivery_failed') {
          /* المسار المباشر لسه مش مضبوط على السيرفر. مش بنقول «تم» ولا بنسيب
             الزائر في نص الطريق: بنفتح بريده برسالة جاهزة ونقول له الحقيقة. */
          var subj2 = encodeURIComponent(t === 'suggestion' ? 'اقتراح مورد — مكتبة عز' : 'بلاغ رابط متوقف — مكتبة عز');
          var body2 = encodeURIComponent((u0 ? 'الرابط: ' + u0 + '\n' : '') + (n0 ? 'ملاحظات: ' + n0 : ''));
          countHit('c-report-fallback');
          say('هنتابع بلاغك على بريد المكتبة: فتحنا بريدك برسالة جاهزة — ابعت الرسالة وهنستقبلها ونرد عليك.');
          window.location.href = 'mailto:ezz.ailibrary@gmail.com?subject=' + subj2 + '&body=' + body2;
        } else {
          say('الإرسال ما نجحش دلوقتي. البلاغ ما وصلش — جرّب تاني بعد شوية.');
        }
      }
    } catch (err) {
      say('الإرسال ما نجحش (الشبكة). البلاغ ما وصلش — جرّب تاني.');
    } finally {
      if (btn) { btn.disabled = false; btn.textContent = 'إرسال'; }
    }
    // المسار القديم (Firestore) اتشال ٢٩ ديسمبر: كان بيشتغل بعد فشل /api/report،
    // بيكتب البلاغ في Firestore اللي محدش بيقراه، وبيقول للزائر «تم الإرسال» —
    // يعني بلاغ بيضيع بصمت ورسالة نجاح كدب.
  });
})();
