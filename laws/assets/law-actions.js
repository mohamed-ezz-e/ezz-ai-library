/* A copy button and a fixed link on every article of a law page.
   The ids (#m17) come from tools/gen_laws_index.py. */
(function () {
  // منطقة لمس ٤٤px للزراير دي: الشكل ٤٤×٣٦ والمستطيل المخفي بيوصّله ٤٤×٤٤.
  (function () {
    var st = document.createElement('style');
    st.textContent = '.art-h .art-btn a,.art-h .art-btn button{position:relative}' +
      '.art-h .art-btn a::after,.art-h .art-btn button::after{content:"";position:absolute;inset:-4px}';
    document.head.appendChild(st);
  })();

  var arts = document.querySelectorAll('.art[id]');
  if (!arts.length) return;
  function copy(text, btn) {
    function ok() { var o = btn.textContent; btn.textContent = 'اتنسخ ✓'; setTimeout(function () { btn.textContent = o; }, 1500); }
    function fallback() {
      var ta = document.createElement('textarea');
      ta.value = text; document.body.appendChild(ta); ta.select();
      try { document.execCommand('copy'); ok(); } catch (e) {}
      document.body.removeChild(ta);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(ok, fallback);
    else fallback();
  }
  for (var i = 0; i < arts.length; i++) {
    var art = arts[i];
    var head = art.querySelector('.art-h');
    if (!head || head.querySelector('.art-btn')) continue;
    var bar = document.createElement('span');
    bar.className = 'art-btn';
    var link = document.createElement('a');
    link.href = '#' + art.id;
    link.textContent = '#';
    link.title = 'رابط ثابت للمادة';
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.textContent = 'نسخ';
    btn.title = 'نسخ نص المادة ورابطها';
    btn.addEventListener('click', function (a, h) {
      return function () {
        copy((document.title.split('|')[0].trim() + ' — ' + h.textContent.trim() + '\n' + location.origin + location.pathname + '#' + a.id));
      };
    }(art, head));
    bar.appendChild(link);
    bar.appendChild(btn);
    head.appendChild(bar);
  }
})();
