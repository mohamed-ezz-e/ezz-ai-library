/* وضع القراءة المريح — بند ١٠. مستقل تمامًا عن a11y.js: بيقرأ الحالة ويضيف زرار جوه لوحة الإتاحة */
(function () {
  var KEY = 'ezz.read';
  function on() { try { return localStorage.getItem(KEY) === '1'; } catch (e) { return false; } }
  function paint() {
    var on_ = on();
    document.documentElement.setAttribute('data-read', on_ ? '1' : '0');
    var b = document.getElementById('readToggle');
    if (b) { b.setAttribute('aria-pressed', on_ ? 'true' : 'false'); b.textContent = on_ ? 'وضع القراءة ✓' : 'وضع القراءة'; }
  }
  function addBtn() {
    var panel = document.querySelector('.a11y-panel');
    if (!panel || document.getElementById('readToggle')) return;
    var b = document.createElement('button');
    b.id = 'readToggle'; b.type = 'button'; b.className = 'a11y-read';
    b.setAttribute('aria-pressed', on() ? 'true' : 'false');
    b.textContent = on() ? 'وضع القراءة ✓' : 'وضع القراءة';
    b.addEventListener('click', function () {
      try { localStorage.setItem(KEY, on() ? '0' : '1'); } catch (e) {}
      paint();
    });
    panel.appendChild(b);
    paint();
  }
  function boot() {
    paint();
    addBtn();
    new MutationObserver(addBtn).observe(document.body, { childList: true, subtree: true });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
