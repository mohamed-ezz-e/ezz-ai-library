import { SITE, CONTENT_TYPES, CURRICULA, STAGES } from './structure.mjs';
import { esc, shell, emptyPanel } from './html.mjs';

export function aiPage(ctx) {
  const rows = [
    ['تبسيط درس', 'اشرح لي درس «______» في مادة ______ للصف ______ بأسلوب مبسط، بمثال من الحياة اليومية، ثم بثلاثة أسئلة أتحقق بها من فهمي. لا تعطني الحل قبل أن أحاول.'],
    ['تلخيص وحدة', 'لخّص لي وحدة «______» في عشر نقاط، واذكر ثلاثة أخطاء شائعة يقع فيها الطلاب في هذه الوحدة، ثم خمس كلمات يجب أن أحفظ معناها.'],
    ['توليد أسئلة', 'اعمل لي ١٠ أسئلة على درس «______»: أربعة اختيار من متعدد، وثلاثة صح/خطأ، وثلاثة مقالية قصيرة. أعطني الإجابات في نهاية الرسالة لا بجانب كل سؤال.'],
    ['تدريب لغة', 'اعطني محادثة قصيرة بالإنجليزية بين طالب ومدرس في موضوع ______، بمستوى مبتدئ، ثم خمس كلمات جديدة مع معناها بالعربية.'],
    ['شرح رياضيات', 'حل هذه المسألة خطوة بخطوة مع شرح سبب كل خطوة: ______. لا تعطني الناتج فقط، واذكر الخطأ الذي يقع فيه الطلاب عادة في هذه المسألة.'],
    ['بطاقات مراجعة', 'اعمل لي ١٥ بطاقة مراجعة (سؤال/جواب) على درس ______، مرتبة من الأسهل إلى الأصعب.'],
    ['خريطة ذهنية', 'رتّب لي مفاهيم درس ______ في خريطة ذهنية نصية: المحور الرئيسي، الفروع، ثم التفاصيل تحت كل فرع.'],
    ['خطة مراجعة', 'عندي امتحان في ______ بعد ______ يومًا، وأستطيع المذاكرة ______ دقيقة يوميًا. اعمل لي خطة يومية واقعية، مع يوم مراجعة ويوم راحة.'],
    ['قراءة صوتية', 'اقرأ هذا النص بصوت واضح وبطيء مناسب لطالب في الصف ______: ______'],
    ['دعم صعوبات التعلم', 'ابني يجد صعوبة في ______. اعطني ثلاث طرق مختلفة لشرح الفكرة نفسها، وطريقة واحدة تعتمد على الصورة بدلًا من الكلام.'],
  ];
  const table = rows.map(([k, v]) => `<div class="prompt"><strong>${esc(k)}</strong><p>${esc(v)}</p></div>`).join('');

  const body = `
<section class="page-head"><div class="wrap">
  <h1>الذكاء الاصطناعي في التعليم</h1>
  <p>الذكاء الاصطناعي مساعد يشرح ويولّد الأسئلة ويرتب المراجعة، وليس بديلًا عن التفكير ولا عن المعلم. هذه أوامر جاهزة تنسخها وتغيّر الفراغات.</p>
</div></section>

<section class="block"><div class="wrap">
  <div class="sec-head"><div><h2>أوامر جاهزة</h2><p>انسخ الأمر، املأ الفراغات، ثم راجع الجواب بنفسك.</p></div></div>
  <div class="prompts">${table}</div>
</div></section>

<section class="block alt"><div class="wrap">
  <div class="sec-head"><div><h2>قواعد استخدامه كمساعد لا كبديل</h2></div></div>
  <ul class="prose-list">
    <li>اكتب أنت أولًا، ثم استخدمه للتصحيح أو الشرح. من يبدأ بالجواب لا يتعلم.</li>
    <li>اطلب منه أن يشرح «لماذا» وليس الناتج فقط، وأن يذكر مصدره إن كان يذكر مصادر.</li>
    <li>تحقق من أي رقم أو قانون أو تاريخ قبل الاعتماد عليه؛ الأخطاء الواثقة هي الخطر الأول.</li>
    <li>لا تسلّم واجبًا مكتوبًا بالكامل بالذكاء الاصطناعي؛ المعلم يقرأ الأسلوب، والخسارة لك.</li>
    <li>ما ينتجه قد يكون قديمًا أو غير مطابق للمنهج المصري؛ قارنه دائمًا بالكتاب المدرسي.</li>
  </ul>
</div></section>

<section class="block"><div class="wrap">
  <div class="sec-head"><div><h2>خصوصية الأطفال</h2></div></div>
  <div class="notice">
    <strong>قواعد لا تُخالف:</strong>
    <ul>
      <li>لا تُدخل اسم الطفل الكامل أو مدرسته أو عنوانه أو رقمه في أي أداة ذكاء اصطناعي.</li>
      <li>لا حساب لطفل تحت ١٣ سنة بلا حساب ولي أمر وإشرافه.</li>
      <li>لا محادثات مع غرباء ولا أدوات تطلب صورًا أو معلومات شخصية.</li>
      <li>هذا القسم لا يجمع أي بيانات: لا نماذج تسجيل، ولا تتبّع، ولا حفظ لأي إدخال.</li>
    </ul>
  </div>
</div></section>

<section class="block alt"><div class="wrap">
  <div class="sec-head"><div><h2>أدوات الذكاء الاصطناعي</h2><p>الأدوات نفسها موجودة في المكتبة الأم بوصفها الكامل وتحديثاتها.</p></div></div>
  <p class="prose">قسم <a href="../../ai.html">مكتبة الذكاء الاصطناعي</a> في المكتبة الأم يضم أدوات مجانية للكتابة والتلخيص والترجمة وتوليد الصور والفيديو والصوت وتحليل البيانات. استخدمها هنا للدراسة، مع القواعد أعلاه.</p>
</div></section>`;

  return shell({
    title: `الذكاء الاصطناعي في التعليم — ${SITE.ar}`,
    desc: 'أوامر جاهزة لتبسيط الدروس والتلخيص وتوليد الأسئلة والبطاقات وخطط المراجعة، وقواعد استخدامه كمساعد، وخصوصية الأطفال.',
    page: 'ai/', depth: 1,
    crumb: [{ ar: 'الرئيسية', href: 'index.html' }, { ar: 'الذكاء الاصطناعي في التعليم' }],
    body,
  });
}

export function qualityPage(ctx) {
  const rules = [
    'لا روابط وهمية: كل رابط هنا فُتح فعليًا، ولم يُضف أي رابط لم نتمكن من الوصول إليه.',
    'لا كتب أو ملفات لا وجود لها: لا نضع رابطًا لكتاب لم نتأكد من وجوده.',
    'لا نسمي شيئًا مجانيًا وهو مدفوع: الطبقة المجانية المحدودة تُسمى «مجاني محدود» وتُشرح.',
    'لا خلط بين المناهج: كل مصدر مرتبط بنظام تعليمي محدد، ولا يُقدَّم منهج بريطاني كأنه المنهج المصري.',
    'لا نقدّم منهجًا قديمًا كأنه الحالي: كل صفحة تحمل تاريخ آخر تحقق، وما يتغير بقرارات وزارية مكتوب عليه ذلك.',
    'الكتب الرسمية تُربط بمصدرها الرسمي حيث وُجد.',
    'الروابط تُراجع دوريًا، وما يتوقف يُحذف أو يُستبدل.',
    'نذكر عندما يحتاج المورد تسجيلًا مجانيًا.',
    'نذكر عندما يكون الوصول المجاني محدودًا أو مشروطًا (مدة، عدد، إعلانات، شهادة مدفوعة).',
    'تاريخ آخر مراجعة ظاهر مع كل مصدر.',
    'لا نسخ ولا إعادة نشر لكتب أو مذكرات أو فيديوهات محمية بحقوق النشر: نربط بالمصدر الرسمي أو بالمحتوى المفتوح أو المرخّص فقط.',
  ];
  const body = `
<section class="page-head"><div class="wrap">
  <h1>قواعد الجودة والمنهجية</h1>
  <p>هذه ليست شعارات: هي شرط النشر في هذا القسم. ما لا يتحقق منها لا يُضاف.</p>
</div></section>

<section class="block"><div class="wrap">
  <div class="sec-head"><div><h2>قواعد النشر</h2></div></div>
  <ol class="rules">${rules.map((r) => `<li>${esc(r)}</li>`).join('')}</ol>
</div></section>

<section class="block alt"><div class="wrap">
  <div class="sec-head"><div><h2>كيف تحققنا من الروابط</h2></div></div>
  <ul class="prose-list">
    <li>كل رابط فُتح من متصفح حقيقي أو بطلب مباشر، وتحقّقنا من العنوان الظاهر ومن كونه الصفحة المقصودة لا صفحة خطأ.</li>
    <li>ما ردّ بخطأ اتصال أو حجب أو صفحة غير موجودة لم يُضف، ويُذكر باسمه في دليل المنصات تحت «ما لم نتمكن من التحقق منه».</li>
    <li>حالة «مجاني» مأخوذة من نص الموقع نفسه (Free، مجاني، خطة مجانية) لا من الذاكرة.</li>
    <li>تاريخ التحقق الحالي لهذه الدفعة: <strong>${esc(SITE.verified)}</strong>.</li>
    <li>لا يمكن لأحد ضمان بقاء رابط خارجي مفتوحًا؛ لذلك التاريخ مكتوب مع كل مصدر، والمراجعة الدورية جزء من العمل.</li>
  </ul>
</div></section>

<section class="block"><div class="wrap">
  <div class="sec-head"><div><h2>ما الذي ينقص القسم الآن</h2><p>الأرقام من بيانات الموقع نفسها، لا من تقدير.</p></div></div>
  ${emptyPanel('الحالة الفعلية', ctx.gaps, 1)}
</div></section>

<section class="block alt"><div class="wrap">
  <div class="sec-head"><div><h2>كيف يُضاف محتوى</h2></div></div>
  <p class="prose">كل مورد يحمل: العنوان، والوصف، ونوع المدرسة، والمنهج، والمرحلة، والصف، والمادة، والفصل الدراسي، والوحدة والدرس، ونوع المورد، والرابط، واللغة، وحالة المجانية، وحقوق الاستخدام، وتاريخ الإضافة، وتاريخ آخر مراجعة. تُكتب أولًا كمسودة على جهازك في <a href="../admin/index.html">مسودة محلية لإضافة مصدر</a>، ثم تُصدَّر كملف بيانات يُراجع ويُنشر.</p>
  <p class="prose">لا تُضاف بيانات شخصية لأي طالب أو ولي أمر، ولا نماذج تجمع بيانات أطفال، ولا شيء يُستضاف بغير حق.</p>
</div></section>`;

  return shell({
    title: `قواعد الجودة والمنهجية — ${SITE.ar}`,
    desc: 'قواعد النشر والتحقق في القسم التعليمي: لا روابط وهمية، لا خلط مناهج، تصريح بالمجانية المحدودة، وحقوق النشر.',
    page: 'quality/', depth: 1,
    crumb: [{ ar: 'الرئيسية', href: 'index.html' }, { ar: 'قواعد الجودة' }],
    body,
  });
}

export function adminPage(ctx) {
  const opts = (arr, val, lab) => arr.map((x) => `<option value="${esc(x[val])}">${esc(x[lab])}</option>`).join('');
  const body = `
<section class="page-head"><div class="wrap">
  <h1>مسودة محلية لإضافة مصدر</h1>
  <p>تكتب بيانات مصدر جديد (رابط، وصف، منهج، صف، مادة، ترم) وتصدّرها كملف JSON. كل ما تكتبه يبقى على جهازك، ولا يصل إلى أي خادم.</p>
</div></section>

<section class="block"><div class="wrap">
  <div class="notice">
    <strong>كيف تعمل:</strong> هذه اللوحة لا ترسل شيئًا إلى أي خادم، ولا تجمع أي بيانات. ما تضيفه يبقى في متصفحك حتى تضغط «تصدير». لنشر ما أضفته على الموقع، يُسلَّم ملف JSON للمشرف ليُراجع كل رابط قبل إضافته — وهذا هو شرط الجودة: لا يُنشر رابط لم يُفتح.
  </div>

  <form class="admin-form" id="adminForm">
    <h2>إضافة مصدر</h2>
    <div class="af-grid">
      <label>العنوان بالعربية *<input name="ar" required></label>
      <label>العنوان بالإنجليزية<input name="en"></label>
      <label class="wide">الرابط *<input name="url" type="url" required placeholder="https://…"></label>
      <label class="wide">الوصف *<textarea name="desc" rows="3" required></textarea></label>
      <label>نوع المدرسة / المنهج<select name="curric"><option value="">غير محدد</option>${opts(CURRICULA, 'id', 'ar')}</select></label>
      <label>المرحلة<select name="stage"><option value="">غير محدد</option>${opts(STAGES, 'id', 'ar')}</select></label>
      <label>الصف<input name="grade" placeholder="مثال: الصف الثالث الابتدائي"></label>
      <label>المادة<input name="subject" placeholder="مثال: الرياضيات"></label>
      <label>الفصل الدراسي<select name="term"><option value="">الترمان</option><option value="1">الأول</option><option value="2">الثاني</option></select></label>
      <label>الوحدة<input name="unit"></label>
      <label>الدرس<input name="lesson"></label>
      <label>نوع المورد<select name="type">${opts(CONTENT_TYPES, 'id', 'ar')}</select></label>
      <label>اللغة<select name="lang"><option value="ar">عربي</option><option value="en">إنجليزي</option><option value="both">الاثنان</option></select></label>
      <label>المجانية<select name="free"><option value="free">مجاني بالكامل</option><option value="limited">مجاني محدود</option><option value="paid">مدفوع</option></select></label>
      <label>يحتاج تسجيلًا<select name="reg"><option value="none">لا</option><option value="optional">اختياري</option><option value="required">مطلوب</option></select></label>
      <label>حقوق الاستخدام<select name="rights"><option value="official">رابط رسمي</option><option value="open">محتوى مفتوح الترخيص</option><option value="licensed">مرخّص</option></select></label>
      <label>تاريخ آخر مراجعة<input name="reviewed" type="date"></label>
      <label class="wide">ملاحظة القيد (إن وجد)<input name="note" placeholder="مثال: الجزء المجاني فقط، أو يحتاج حسابًا"></label>
    </div>
    <p class="af-warn"><strong>الصفحة دي مش لوحة إدارة — مفيش خادم. اللي بتكتبه هنا بيفضل على جهازك.</strong> ولو مسحت بيانات المتصفح، المسودة بتضيع: اضغط «تصدير JSON» قبل ما تقفل الصفحة.</p>
    <div class="af-actions">
      <button class="btn-primary" type="submit">أضف إلى القائمة</button>
      <button class="btn-ghost" type="button" id="expBtn">تصدير JSON</button>
      <label class="btn-ghost file-btn">استيراد JSON<input type="file" id="impFile" accept="application/json" hidden></label>
      <button class="btn-ghost danger" type="button" id="clrBtn">حذف كل ما أضفته</button>
    </div>
    <p class="af-msg" id="afMsg" aria-live="polite"></p>
  </form>
</div></section>

<section class="block alt"><div class="wrap">
  <div class="sec-head"><div><h2>ما أضفته في هذا المتصفح</h2><p id="listCount">لا شيء بعد.</p></div></div>
  <div class="table-wrap"><table class="tbl" id="adminTable"><thead><tr><th>العنوان</th><th>المرحلة</th><th>المادة</th><th>النوع</th><th>المجانية</th><th>الرابط</th><th></th></tr></thead><tbody></tbody></table></div>
</div></section>`;

  return shell({
    title: `مسودة محلية لإضافة مصدر — ${SITE.ar}`,
    desc: 'تعديلاتك تتحفظ في متصفحك بس، ومش بتتنشر على الموقع.',
    page: 'admin/', depth: 1, noindex: true,
    crumb: [{ ar: 'الرئيسية', href: 'index.html' }, { ar: 'مسودة محلية لإضافة مصدر' }],
    body,
  });
}
