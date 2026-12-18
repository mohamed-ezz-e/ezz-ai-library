/* Generated statistics come from data/stats.json. The homepage section-card count
   comes from the rendered .scard elements; about.html provides the same UI count as a fallback.
   Markup: <b data-stat="library.resources">435</b>  optional data-stat-fmt="ar" for Arabic-Indic digits. */
(function () {
  var cur = document.currentScript || (function () {
    var a = document.getElementsByTagName('script'); return a[a.length - 1];
  })();
  var base = (cur && cur.getAttribute('data-root')) || ((cur && cur.src) ? cur.src.replace(/stats\.js(\?.*)?$/, '') : '');
  function arabic(n) { return String(n).replace(/[0-9]/g, function (d) { return '٠١٢٣٤٥٦٧٨٩'[+d]; }); }
  function pick(obj, path) {
    var parts = path.split('.'), i, v = obj;
    for (i = 0; i < parts.length; i++) { if (v == null) return null; v = v[parts[i]]; }
    return v;
  }
  function paint(data) {
    var els = document.querySelectorAll('[data-stat]'), i, el, v, txt;
    for (i = 0; i < els.length; i++) {
      el = els[i];
      v = pick(data, el.getAttribute('data-stat'));
      if (el.getAttribute('data-stat') === 'library.sections') {
        var cards = document.querySelectorAll('.scard').length;
        var uiCount = Number(el.getAttribute('data-ui-count') || 0);
        if (cards > 0) v = cards;
        else if (uiCount > 0) v = uiCount;
      }
      if (v === null || typeof v === 'object') continue;
      txt = (typeof v === 'number') ? v.toLocaleString('en-US') : String(v);
      if (el.getAttribute('data-stat-fmt') === 'ar') txt = arabic(v);
      el.textContent = txt;
    }
  }
  if (!window.fetch) return;
  fetch(base + 'data/stats.json', { cache: 'no-cache' })
    .then(function (r) { return r.json(); })
    .then(paint)
    .catch(function () { /* keep the static fallback text already in the page */ });
})();
