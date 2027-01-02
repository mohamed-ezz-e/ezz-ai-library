/* مكتبة عز — مبدّل الوضع (فاتح/داكن) — دفعة أ٢، ٢ يناير ٢٠٢٧
   الافتراضي فاتح «ورق». الاختيار بيتحفظ في نفس مفتاح أدوات العرض (ezz.a11y)
   عشان يبقى فيه مصدر واحد للحقيقة: a11y.js بيقرا theme من نفس المفتاح، ولو
   استخدمنا مفتاح تاني (ezz-theme) كان الاتنين هيتخانقوا على data-theme.
   الاستخدام: أي زر عليه data-theme-toggle — وبنعلّم زر ◐ الموجود (hdr3.js)
   بالسمة دي من غير ما نلمس hdr3.js نفسه. */
(function () {
  var KEY = 'ezz.a11y';
  var root = document.documentElement;

  function read() {
    try { return JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { return {}; }
  }
  function write(patch) {
    try {
      var s = read();
      for (var k in patch) s[k] = patch[k];
      localStorage.setItem(KEY, JSON.stringify(s));
    } catch (e) {}
  }
  function apply(theme) {
    if (theme === 'dark') root.setAttribute('data-theme', 'dark');
    else root.removeAttribute('data-theme');
    var on = theme === 'dark';
    document.querySelectorAll('[data-theme-toggle]').forEach(function (b) {
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      b.setAttribute('aria-label', on ? 'الوضع الفاتح' : 'الوضع الداكن');
    });
  }

  // زر ◐ اللي hdr3.js بيحطه مالوش السمة — بنعلّمه بدل ما نعدّل hdr3.js
  function tagButtons() {
    document.querySelectorAll('.theme-btn:not([data-theme-toggle])').forEach(function (b) {
      b.setAttribute('data-theme-toggle', '');
    });
    apply(root.getAttribute('data-theme') === 'dark' ? 'dark' : 'light');
  }

  var saved = read().theme === 'dark' ? 'dark' : 'light';
  // a11y.js بيحط data-theme بنفسه؛ بنحترم اللي هو حاطه لو موجود
  if (root.getAttribute('data-theme') === 'dark') saved = 'dark';
  apply(saved);

  document.addEventListener('click', function (e) {
    var btn = e.target.closest && e.target.closest('[data-theme-toggle]');
    if (!btn) return;
    var next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    apply(next);
    write({ theme: next === 'dark' ? 'dark' : '' });
  });

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', tagButtons);
  else tagButtons();
})();
