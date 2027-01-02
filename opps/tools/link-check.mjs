#!/usr/bin/env node
/* فحص روابط بوابة عز للفرص — Node 18+، بلا أي مكتبات خارجية.
   الاستخدام: node opps/tools/link-check.mjs [--json]
   يقرأ ملفات البيانات، يفحص كل رابط رسمي، ويطبع النتيجة. لا يعدّل أي ملف. */

import { readFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const here = path.dirname(fileURLToPath(import.meta.url));
const dataDir = path.join(here, '..', 'assets', 'data');
const FILES = ['opps-courses-a', 'opps-courses-b', 'opps-scholarships-a', 'opps-scholarships-b', 'opps-careers', 'opps-week2-scholarships', 'opps-week2-courses', 'opps-jobs', 'opps-jobs-2', 'opps-jobs-3', 'opps-jobs-4', 'opps-jobs-5', 'opps-courses-c', 'opps-courses-d', 'opps-courses-e'];

const UA = 'EzzOpportunitiesLinkCheck/1.0 (+https://mohamed-ezz-e.github.io/ezz-ai-library/)';
const TIMEOUT_MS = 25000;

async function check(url) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), TIMEOUT_MS);
  try {
    const res = await fetch(url, { redirect: 'follow', signal: ctrl.signal, headers: { 'user-agent': UA } });
    return { url, status: res.status, ok: res.ok };
  } catch (err) {
    return { url, status: 'ERR', ok: false, error: String(err && err.message ? err.message : err) };
  } finally {
    clearTimeout(timer);
  }
}

const seen = new Map();
for (const f of FILES) {
  const raw = JSON.parse(await readFile(path.join(dataDir, `${f}.json`), 'utf8'));
  for (const o of raw.opportunities || []) {
    for (const [key, url] of Object.entries(o.links || {})) {
      if (!url || !/^https?:/i.test(url)) continue;
      if (!seen.has(url)) seen.set(url, []);
      seen.get(url).push(`${o.id}:${key}`);
    }
  }
}

const results = [];
for (const url of seen.keys()) results.push({ ...(await check(url)), usedBy: seen.get(url) });

const asJson = process.argv.includes('--json');
if (asJson) {
  console.log(JSON.stringify(results, null, 2));
} else {
  console.log(`فحص ${results.length} رابطًا — ${new Date().toISOString().slice(0, 10)}\n`);
  for (const r of results) {
    const flag = r.ok ? 'OK ' : r.status === 412 || r.status === 403 ? 'BOT' : 'BAD';
    console.log(`${flag}  ${String(r.status).padEnd(4)}  ${r.url}`);
    if (!r.ok) console.log(`      مستخدم في: ${r.usedBy.join(', ')}`);
  }
  const bad = results.filter((r) => !r.ok).length;
  console.log(`\nالنتيجة: ${results.length - bad} يعمل، ${bad} يحتاج مراجعة يدوية.`);
  console.log('ملاحظة: 403/412 غالبًا حماية من الروبوتات — افتح الرابط في المتصفح قبل الحكم عليه.');
}
