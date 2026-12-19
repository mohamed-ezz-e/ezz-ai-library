/* Keeps every "N sections" phrase in sync with the number of section cards actually rendered. */
(function () {
  var WORDS = {13: 'thirteen', 14: 'fourteen', 15: 'fifteen', 16: 'sixteen', 17: 'seventeen'};
  function arabic(n) {
    return String(n).replace(/[0-9]/g, function (d) { return '٠١٢٣٤٥٦٧٨٩'[d]; });
  }
  function targets() {
    return document.querySelectorAll('[data-i18n="heroSub"], .f-desc, [data-sec-count]');
  }
  function fix(el) {
    var n = document.querySelectorAll('.scard').length;
    if (!n) return;
    var t = el.textContent;
    var out = t
      .replace(/([\u0660-\u0669]+)(?=\s*قسمًا)/g, arabic(n))
      .replace(/([\u0660-\u0669]+)(?=\s*قسم)/g, arabic(n))
      .replace(/\b(thirteen|fourteen|fifteen|sixteen|seventeen|\d+)(?=\s+(?:library and )?section cards)/gi, WORDS[n] || String(n))
      .replace(/\b(\d+)(?=\s+sections\b)/g, String(n));
    if (out !== t) el.textContent = out;
  }
  function run() { Array.prototype.forEach.call(targets(), fix); }
  run();
  document.addEventListener('DOMContentLoaded', run);
  window.addEventListener('load', run);
  setTimeout(run, 400);
  if (window.MutationObserver) {
    var mo = new MutationObserver(run);
    Array.prototype.forEach.call(targets(), function (el) { mo.observe(el, {childList: true, characterData: true, subtree: true}); });
  }
  var langBtn = document.getElementById('langBtn') || document.querySelector('[data-lang-toggle]');
  if (langBtn) langBtn.addEventListener('click', function () { setTimeout(run, 60); });
})();
