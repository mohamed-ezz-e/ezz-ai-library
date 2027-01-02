/* i18n.js — قفل اللغة العربية (١ يناير ٢٠٢٧، قرار محمد)
 *
 * كان فيه وضع إنجليزي: قاموس بيترجم «قشرة» الصفحة بس (العنوان، التنقل، الفوتر)
 * بينما ١٤٠٠+ سجل وكل العناوين والكروت والوسوم عربية. النتيجة إن الصفحة كانت
 * تطلع نصها إنجليزي ونصها عربي في نفس الشاشة — أسوأ من الاتنين — والزائر اللي
 * اتحفظت لغته إنجليزي كان بيتحبس فيها من غير طريقة يرجع.
 *
 * القرار: المكتبة عربية بالكامل. الملف ده بقى بيقفل اللغة على العربي ويمسح أي
 * قيمة قديمة في localStorage['ezz_lang']، فمفيش أي متصفح يقدر يفتح الموقع بلغة
 * تانية. الاسم والرابط زي ما هما عشان الـ١٨٧٧ صفحة اللي بتستدعيه.
 */
(function () {
  'use strict';
  var KEY = 'ezz_lang';
  function lock() {
    try { localStorage.removeItem(KEY); } catch (e) {}
    var de = document.documentElement;
    if (de.lang !== 'ar') de.lang = 'ar';
    if (de.dir !== 'rtl') de.dir = 'rtl';
    // شارات/عناوين إنجليزية مخفية كانت بتظهر في وضع EN
    [].slice.call(document.querySelectorAll('.h1en, .fb-en')).forEach(function (e) {
      e.style.display = 'none';
      e.setAttribute('aria-hidden', 'true');
    });
    // زرار اللغة اتشال من الهيدر — لو أي صفحة قديمة لسه فيها نسخة، بنشيلها
    var btn = document.getElementById('langBtn');
    if (btn && btn.parentNode) btn.parentNode.removeChild(btn);
    // شريط «أدوات العرض» بيتبني من a11y.js بالعربي؛ بنضمن النص لو اتبدّل
    [].slice.call(document.querySelectorAll('.a11y-toggle')).forEach(function (e) {
      if (e.textContent.trim() !== 'أدوات العرض') e.textContent = 'أدوات العرض';
    });
  }
  function init() { lock(); setTimeout(lock, 300); setTimeout(lock, 1200); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
  window.addEventListener('load', lock);
  window.__ezzI18n = { apply: lock, wire: function () {} };
})();
