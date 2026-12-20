/* اختبارات تطبيع البحث العربي — تشغيل: node tools/test_search_ar.mjs */
import fs from 'node:fs';
import vm from 'node:vm';

const code = fs.readFileSync(new URL('../search-ar.js', import.meta.url), 'utf8');
const sandbox = { window: {} };
vm.createContext(sandbox);
vm.runInContext(code, sandbox);
const A = sandbox.window.EzzAR;

let pass = 0, fail = 0;
function ok(name, cond) {
  if (cond) { pass++; console.log('PASS  ' + name); }
  else { fail++; console.log('FAIL  ' + name); }
}

ok('تشكيل: «المَكْتَبَة» = «المكتبة»', A.normalize('المَكْتَبَة') === A.normalize('المكتبة'));
ok('ألف: «إنترنت» = «انترنت»', A.normalize('إنترنت') === A.normalize('انترنت'));
ok('تاء مربوطة: «مكتبة» = «مكتبه»', A.normalize('مكتبة') === A.normalize('مكتبه'));
ok('ياء: «مصطفى» = «مصطفي»', A.normalize('مصطفى') === A.normalize('مصطفي'));
ok('أرقام عربية: «٢٠٢٦» = «2026»', A.normalize('٢٠٢٦') === '2026');
ok('«ال» التعريف: «الصور» = «صور»', A.words('الصور').join(' ') === 'صور');
ok('مطابقة كلمة واحدة', A.match('مكتبة الذكاء الاصطناعي', 'ذكاء') === true);
ok('ترتيب الكلمات مش مهم', A.match('قوالب دراسة الجدوى', 'الجدوى قوالب') === true);
ok('خطأ إملائي واحد: «فوتشوب» تلاقي «فوتوشوب»', A.match('فوتوشوب', 'فوتشوب') === true);
ok('خطأ إملائي واحد: «يوتيب» تلاقي «يوتيوب»', A.match('يوتيوب', 'يوتيب') === true);
ok('كلمة غلط خالص مش بتطابق', A.match('فوتوشوب', 'اكسل') === false);
ok('الترتيب: الاسم أهم من الوصف', A.score('كانفا', 'كانفا تصميم', 'كانفا') > A.score('تصميم', 'كانفا تصميم', 'كانفا'));
ok('نص فاضي مش بيطابق', A.score('كانفا', 'تصميم', '') === 0);
console.log('\n' + pass + ' passed, ' + fail + ' failed');
process.exit(fail ? 1 : 0);
