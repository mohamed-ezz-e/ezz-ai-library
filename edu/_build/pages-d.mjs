import { SITE } from './structure.mjs';
import { esc, shell, card, emptyPanel, mCount, mCountOk } from './html.mjs';

export function parentsPage(ctx) {
  const aids = ctx.resources.filter((r) => ['reading', 'stem', 'langs'].includes(r.grp) && (r.stages.includes('kg') || r.stages.includes('primary'))).slice(0, 6);
  const body = `
<section class="page-head"><div class="wrap">
  <h1>أولياء الأمور والمتابعة</h1>
  <p>أدوات عملية للمتابعة اليومية: جدول أسبوعي، خطة مراجعة، نماذج متابعة، والتعامل مع صعوبات التعلم والتركيز، وأمان الإنترنت.</p>
</div></section>

<section class="block"><div class="wrap">
  <div class="sec-head"><div><h2>١) كيف تتابع تقدم ابنك دون صراع يومي</h2></div></div>
  <div class="steps">
    <div class="step"><b>١٠ دقائق كل يوم</b><p>اسأل: ماذا أخذتم اليوم؟ وما الذي لم تفهمه؟ الهدف معرفة العقبة لا مراجعة كل درس.</p></div>
    <div class="step"><b>٢٠ دقيقة كل أسبوع</b><p>اجلس معه مرة واحدة أسبوعيًا على الدرجات والواجبات، واكتب ما سيُفعل الأسبوع القادم في سطرين.</p></div>
    <div class="step"><b>اتفاق مكتوب</b><p>وقت المذاكرة ووقت الشاشة والراحة مكتوبان ومعلّقان، فيقل التفاوض اليومي.</p></div>
    <div class="step"><b>مكافأة على الجهد</b><p>كافئ الالتزام والانتهاء لا الدرجة فقط، وإلا تعلّم أن الدرجة وحدها هي المهمة.</p></div>
  </div>
</div></section>

<section class="block alt"><div class="wrap">
  <div class="sec-head"><div><h2>٢) جدول أسبوعي جاهز للطباعة</h2><p>اطبعه واكتبه بالقلم مع ابنك؛ ما يُكتب بيده يُنفَّذ أكثر.</p></div>
    <button class="btn-ghost" type="button" onclick="window.print()">طباعة</button></div>
  <div class="table-wrap print-block">
    <table class="tbl">
      <thead><tr><th>الوقت</th><th>السبت</th><th>الأحد</th><th>الاثنين</th><th>الثلاثاء</th><th>الأربعاء</th><th>الخميس</th><th>الجمعة</th></tr></thead>
      <tbody>
        <tr><td>٣:٣٠ – ٤:٠٠</td>${'<td></td>'.repeat(7)}</tr>
        <tr><td>٤:٠٠ – ٤:٤٥</td>${'<td></td>'.repeat(7)}</tr>
        <tr><td>٤:٤٥ – ٥:٠٠</td><td colspan="7">راحة</td></tr>
        <tr><td>٥:٠٠ – ٥:٤٥</td>${'<td></td>'.repeat(7)}</tr>
        <tr><td>٦:٠٠ – ٦:٣٠</td><td colspan="7">مراجعة سريعة لما أُخذ اليوم</td></tr>
      </tbody>
    </table>
  </div>
</div></section>

<section class="block"><div class="wrap">
  <div class="sec-head"><div><h2>٣) خطة المراجعة قبل الامتحان</h2></div></div>
  <div class="steps">
    <div class="step"><b>قبل أسبوعين</b><p>اكتب قائمة الدروس، وحدد ما لم يُفهم بعد. ابدأ بما لم يُفهم قبل ما يُحفظ.</p></div>
    <div class="step"><b>قبل أسبوع</b><p>حل تدريبًا كاملًا واحدًا بمؤقت، ثم صحّحه في نفس اليوم. التصحيح أهم من الحل.</p></div>
    <div class="step"><b>قبل ثلاثة أيام</b><p>مراجعة الملخصات والنقاط التي أخطأ فيها فقط، وليس المادة كلها.</p></div>
    <div class="step"><b>الليلة السابقة</b><p>نوم كافٍ ومراجعة خفيفة. السهر يخفض الأداء أكثر مما يضيف معلومات.</p></div>
  </div>
</div></section>

<section class="block"><div class="wrap">
  <div class="sec-head"><div><h2>مصادر علمية لخطة المراجعة</h2><p>المراجع اللي تحت كلها وصول مفتوح: تفتحها وتقرأها كاملة من غير تسجيل، ومكتوب جنب كل واحد ترخيصه. روجعت يوم ٢٨ ديسمبر ٢٠٢٦.</p></div></div>
  <ul class="prose-list">
    <li><strong>Ruitenburg وآخرون (٢٠٢٦)</strong>، تحليل تجميعي في <em>Educational Psychology Review</em> عن أثر الاستدعاء (الاختبار) والمذاكرة الموزّعة والتبديل بين الموضوعات. <span class="tiny">وصول مفتوح · CC BY 4.0 · <a href="https://doi.org/10.1007/s10648-026-10225-5" target="_blank" rel="noopener noreferrer">doi.org/10.1007/s10648-026-10225-5</a></span></li>
    <li><strong>Mawson وKang (٢٠٢٥)</strong>، تحليل تجميعي في <em>Behavioral Sciences</em> لأثر المذاكرة الموزّعة داخل الفصل. <span class="tiny">وصول مفتوح · CC BY 4.0 · <a href="https://doi.org/10.3390/bs15060771" target="_blank" rel="noopener noreferrer">doi.org/10.3390/bs15060771</a></span></li>
    <li><strong>Wang وآخرون (٢٠٢٥)</strong>، دراسة في <em>npj Science of Learning</em> تربط مدة النوم بأداء المواد الدراسية عند المراهقين. <span class="tiny">وصول مفتوح · CC BY-NC-ND 4.0 · <a href="https://doi.org/10.1038/s41539-025-00361-y" target="_blank" rel="noopener noreferrer">doi.org/10.1038/s41539-025-00361-y</a></span></li>
  </ul>
  <p class="prose tiny">المرجع الكلاسيكي في الموضوع (Dunlosky et al., 2013) النص الكامل بتاعه مدفوع على الناشر، فذكرناه بالاسم من غير لينك. والدراسات اللي فوق اتعملت على طلاب في مدارس وجامعات برّه، مش على مناهج مصرية، فهي بتفيد في طريقة المذاكرة، ومش بديل عن كتاب المدرسة ولا عن كلام المعلم.</p>
</div></section>

<section class="block alt"><div class="wrap">
  <div class="sec-head"><div><h2>٤) صعوبات التعلم والتركيز</h2></div></div>
  <p class="prose">إذا تكرر عند ابنك واحدة من هذه العلامات لعدة أشهر: صعوبة مستمرة في القراءة أو الكتابة مع جهد واضح، أو فقدان التركيز السريع في كل المواد، أو قلق شديد من الامتحان يعطّل الأداء — فالتعامل معها لا يكون بالعقاب ولا بالضغط.</p>
  <ul class="prose-list">
    <li>قسّم المهمة إلى أجزاء صغيرة بخمس دقائق لكل جزء، بينها حركة قصيرة.</li>
    <li>استخدم الصوت والصورة مع النص: فيديو قصير ثم قراءة، لا قراءة فقط.</li>
    <li>اطلب من المدرسة تقييمًا تربويًا مكتوبًا؛ التشخيص ليس من اختصاص ولي الأمر وحده.</li>
    <li>إذا استمر الأثر على الدراسة، فالتقييم عند أخصائي نفسي أو تربوي هو الخطوة الصحيحة، لا التخمين.</li>
  </ul>
</div></section>

<section class="block"><div class="wrap">
  <div class="sec-head"><div><h2>٥) نموذج متابعة الواجب اليومي</h2><p>اطبعه أسبوعيًا وعلّقه، واملأه مع ابنك.</p></div>
    <button class="btn-ghost" type="button" onclick="window.print()">طباعة</button></div>
  <div class="table-wrap print-block">
    <table class="tbl">
      <thead><tr><th>المادة</th><th>الواجب</th><th>أُنجز؟</th><th>الوقت المستغرق</th><th>ما لم يُفهم</th></tr></thead>
      <tbody>${'<tr>' + '<td></td>'.repeat(5) + '</tr>' + '\n'.repeat(0)}${Array.from({ length: 7 }).map(() => `<tr>${'<td></td>'.repeat(5)}</tr>`).join('')}</tbody>
    </table>
  </div>
</div></section>

<section class="block alt"><div class="wrap">
  <div class="sec-head"><div><h2>٦) رسالة جاهزة للمعلم</h2><p>انسخها وعدّلها، ثم أرسلها للمعلم أو للمدرسة.</p></div></div>
  <div class="copybox">
    <p>السلام عليكم أستاذ/ة ______،<br>
    أنا ولي أمر الطالب/ة ______ في الصف ______. لاحظت أنه/ا يحتاج دعمًا في ______ خلال الفترة الأخيرة.<br>
    هل يمكن أن تخبرني ما الذي يحتاج تحسينه بالتحديد، وما الأنسب أن أعمل عليه في البيت هذا الأسبوع؟<br>
    وشكرًا لوقتكم.</p>
  </div>
</div></section>

<section class="block"><div class="wrap">
  <div class="sec-head"><div><h2>٧) أمان الإنترنت للأطفال</h2></div></div>
  <ul class="prose-list">
    <li>لا تُنشئ حسابًا لطفل على أي منصة بلا إشرافك، ولا تضع اسمه الكامل أو مدرسته أو رقمه في أي ملف تعريفي.</li>
    <li>لا محادثات مع غرباء، ولا روابط من أشخاص لا يعرفهم. أي طلب لصورة أو معلومة شخصية = توقف وأخبرك.</li>
    <li>الشاشة في مكان مشترك لا في غرفة مغلقة، والوقت محدد قبل الجلوس لا بعده.</li>
    <li>المواقع التي نوصي بها هنا لا تطلب من الطفل بيانات، ومع ذلك راجعها بنفسك أول مرة.</li>
  </ul>
</div></section>

<section class="block alt"><div class="wrap">
  <div class="sec-head"><div><h2>مصادر موثقة تفيد المتابعة المنزلية</h2></div></div>
  ${aids.length ? `<div class="grid-cards">${aids.map((r) => card(r, 1)).join('')}</div>` : emptyPanel('قيد التعبئة', [], 1)}
</div></section>`;

  return shell({
    title: `أولياء الأمور والمتابعة — ${SITE.ar}`,
    desc: 'متابعة تقدم الطالب، جداول مراجعة، خطط امتحان، صعوبات التعلم والتركيز، أنشطة منزلية، نماذج متابعة، وأمان الإنترنت.',
    page: 'parents/', depth: 1,
    crumb: [{ ar: 'الرئيسية', href: 'index.html' }, { ar: 'أولياء الأمور والمتابعة' }],
    body,
  });
}

export function teachersPage(ctx) {
  const tools = ctx.resources.filter((r) => r.grp === 'teachers' || r.types.includes('aids'));
  const body = `
<section class="page-head"><div class="wrap">
  <h1>المعلمون والوسائل التعليمية</h1>
  <p>تحضير الدرس، توزيع المنهج، عروض وأوراق عمل، استراتيجيات تعلم نشط، نماذج تقييم ومتابعة، وبنك أسئلة — مع قوالب جاهزة للطباعة.</p>
</div></section>

<section class="block"><div class="wrap">
  <div class="sec-head"><div><h2>١) قالب تحضير الدرس</h2><p>انسخه في دفتر التحضير أو اطبعه.</p></div>
    <button class="btn-ghost" type="button" onclick="window.print()">طباعة</button></div>
  <div class="table-wrap print-block">
    <table class="tbl">
      <tbody>
        <tr><th>المادة / الصف</th><td></td><th>التاريخ</th><td></td></tr>
        <tr><th>عنوان الدرس</th><td colspan="3"></td></tr>
        <tr><th>الأهداف</th><td colspan="3">يعرف: — يفهم: — يستطيع أن:</td></tr>
        <tr><th>المفاهيم الجديدة</th><td colspan="3"></td></tr>
        <tr><th>التمهيد (٥ د)</th><td colspan="3">سؤال أو موقف يربط الدرس بحياة الطالب</td></tr>
        <tr><th>الشرح (١٥ د)</th><td colspan="3">خطوات مرتبة + مثال محلول + مثال يشارك فيه الطلاب</td></tr>
        <tr><th>نشاط صفي (١٠ د)</th><td colspan="3">فردي / ثنائي / مجموعات</td></tr>
        <tr><th>التقويم (٥ د)</th><td colspan="3">سؤالان يقيسان الهدف لا الحفظ</td></tr>
        <tr><th>الواجب</th><td colspan="3"></td></tr>
        <tr><th>ملاحظات بعد التنفيذ</th><td colspan="3">ما نجح؟ ما يحتاج تعديلًا؟</td></tr>
      </tbody>
    </table>
  </div>
</div></section>

<section class="block alt"><div class="wrap">
  <div class="sec-head"><div><h2>٢) توزيع المنهج على الفصل الدراسي</h2><p>اضبط الأسابيع على تقويم مدرستك؛ الفصول هنا ليست ثابتة.</p></div></div>
  <div class="table-wrap">
    <table class="tbl">
      <thead><tr><th>الأسبوع</th><th>الوحدة</th><th>الدروس</th><th>النشاط / التقويم</th><th>ملاحظات</th></tr></thead>
      <tbody>${Array.from({ length: 8 }).map((_, i) => `<tr><td>${i + 1}</td><td></td><td></td><td></td><td></td></tr>`).join('')}</tbody>
    </table>
  </div>
</div></section>

<section class="block"><div class="wrap">
  <div class="sec-head"><div><h2>٣) استراتيجيات تعلم نشط</h2></div></div>
  <div class="grid-types">
    <div class="tcard"><strong>فكر — ناقش — شارك</strong><span>سؤال، دقيقة تفكير فردي، دقيقة مع زميل، ثم مشاركة جماعية.</span></div>
    <div class="tcard"><strong>التعليم المتبادل</strong><span>كل مجموعة تشرح جزءًا من الدرس لباقي الفصل.</span></div>
    <div class="tcard"><strong>الخروج البطاقي</strong><span>سؤال على بطاقة صغيرة يجيب عنه كل طالب قبل مغادرة الفصل.</span></div>
    <div class="tcard"><strong>خطأ متعمد</strong><span>اعرض حلًا به خطأ ودع الطلاب يكتشفونه ويصححونه.</span></div>
    <div class="tcard"><strong>الخريطة المفاهيمية</strong><span>يرسم الطلاب العلاقات بين مفاهيم الوحدة بدلًا من تلخيصها.</span></div>
    <div class="tcard"><strong>مسابقة فرق</strong><span>أسئلة قصيرة بفريقين، مع تصحيح فوري يشرح «لماذا».</span></div>
  </div>
</div></section>

<section class="block alt"><div class="wrap">
  <div class="sec-head"><div><h2>٤) نماذج تقييم ومتابعة الطالب</h2></div></div>
  <div class="table-wrap">
    <table class="tbl">
      <thead><tr><th>الطالب</th><th>الواجب</th><th>المشاركة</th><th>الاختبار القصير</th><th>ما يحتاجه</th><th>إجراء الأسبوع</th></tr></thead>
      <tbody>${Array.from({ length: 6 }).map(() => `<tr>${'<td></td>'.repeat(6)}</tr>`).join('')}</tbody>
    </table>
  </div>
</div></section>

<section class="block"><div class="wrap">
  <div class="sec-head"><div><h2>٥) أدوات ووسائل موثقة للمعلم</h2><p>${mCountOk(tools.length)} فُتح وتحقّق منه.</p></div></div>
  ${tools.length ? `<div class="grid-cards">${tools.map((r) => card(r, 1)).join('')}</div>` : emptyPanel('قيد التعبئة', [], 1)}
</div></section>

<section class="block alt"><div class="wrap">
  <div class="sec-head"><div><h2>٦) بنك الأسئلة: كيف تبنيه</h2></div></div>
  <ul class="prose-list">
    <li>صنّف السؤال بأربعة حقول: المادة، الدرس، مستوى الصعوبة (أساسي/متوسط/متقدم)، ونوع السؤال (اختيار/مقالي/تطبيقي).</li>
    <li>اكتب لكل سؤال الإجابة النموذجية وسببها، لا الإجابة فقط.</li>
    <li>ابدأ من أهداف الدرس: كل هدف يحتاج سؤالين على الأقل.</li>
    <li>راجع البنك بعد كل امتحان: أي سؤال أجاب عنه الفصل كله خطأ = مشكلة في الشرح لا في الطلاب.</li>
  </ul>
</div></section>`;

  return shell({
    title: `المعلمون والوسائل التعليمية — ${SITE.ar}`,
    desc: 'تحضير الدروس، توزيع المنهج، استراتيجيات تعلم نشط، نماذج تقييم ومتابعة، بنك أسئلة، وأدوات تعليمية موثقة.',
    page: 'teachers/', depth: 1,
    crumb: [{ ar: 'الرئيسية', href: 'index.html' }, { ar: 'المعلمون والوسائل التعليمية' }],
    body,
  });
}
