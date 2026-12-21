/* Reads each service's status from data/life_services.json and applies it to
   the card: the header badge and the «حالة الرابط» row. Nothing here is
   hardcoded per service, so a new data file with status "ok" flips a service
   back to متحقق on its own. */
(function () {
  'use strict';

  var STATES = {
    ok: {
      badge: 'متحقق',
      warn: false,
      link: 'يعمل ومتحقق منه'
    },
    maintenance: {
      badge: 'تحت الصيانة مؤقتًا',
      warn: true,
      link: 'الصفحة تفتح لكنها تعرض رسالة «الموقع تحت الصيانة حالياً» بلا محتوى خدمات، فالخدمة غير متاحة حاليًا — تُعاد المراجعة أسبوعيًا.'
    }
  };

  function apply(svc) {
    var state = STATES[svc.status] || STATES.ok;
    var card = document.getElementById(svc.id);
    if (!card) return;
    card.setAttribute('data-status', svc.status);

    var badge = card.querySelector('.svc-h .badge');
    if (badge) {
      badge.textContent = state.badge;
      badge.className = 'badge' + (state.warn ? ' warn' : '');
    }

    var rows = card.querySelectorAll('tr');
    for (var i = 0; i < rows.length; i++) {
      var th = rows[i].querySelector('th');
      if (th && th.textContent.trim() === 'حالة الرابط') {
        var td = rows[i].querySelector('td');
        if (td) td.textContent = state.link;
        break;
      }
    }
  }

  fetch('../data/life_services.json', { cache: 'no-cache' })
    .then(function (r) { return r.json(); })
    .then(function (data) { (data.services || []).forEach(apply); })
    .catch(function () { /* keep the text already in the page */ });
})();
