/* زر القائمة على الموبايل للصفحات اللي مش بتحمّل app.js.
   /ai و/bاقي صفحات الجذر عندهم app.js بيعمل الـtoggle ده. islamic/life/laws
   مش بيحمّلوه، فكان الزائر على الموبايل مالوش أي طريق لصفحة تانية (الناف
   display:none تحت ٩٠٠px ومفيش زرار يفتحها) — اتكشف ٢٩ ديسمبر.
   السكربت بيشتغل بس لو مفيش حد تاني مربوط على الزرار. */
(function () {
  function bind() {
    var b = document.getElementById('menuBtn');
    var n = document.getElementById('nav');
    if (!b || !n || b.getAttribute('data-bound')) return;
    b.setAttribute('data-bound', '1');
    b.addEventListener('click', function () {
      var open = n.classList.toggle('open');
      b.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    // إغلاق بمفتاح Escape زي أي قائمة
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && n.classList.contains('open')) {
        n.classList.remove('open');
        b.setAttribute('aria-expanded', 'false');
        b.focus();
      }
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', bind);
  else bind();
})();
