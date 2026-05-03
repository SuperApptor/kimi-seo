#!/usr/bin/env node
import https from 'node:https';
import http from 'node:http';

const command = process.argv[2];
if (!command) {
  console.error(JSON.stringify({ error: 'Usage: node seo-orchestrator.mjs <audit|page|technical|schema|local>' }));
  process.exit(1);
}

let params = {};
try {
  const stdin = fs.readFileSync(0, 'utf-8');
  if (stdin.trim()) params = JSON.parse(stdin);
} catch { /* ignore */ }

/* ── Fetch helpers ───────────────────────────────────────────────────────── */
function fetchUrl(url) {
  return new Promise((resolve, reject) => {
    const client = url.startsWith('https:') ? https : http;
    const req = client.get(url, { timeout: 15000, headers: { 'User-Agent': 'Kimi-SEO-Bot/1.0' } }, (res) => {
      if (res.statusCode >= 300 && res.statusCode < 400 && res.headers.location) {
        const redirect = new URL(res.headers.location, url).toString();
        fetchUrl(redirect).then(resolve).catch(reject);
        return;
      }
      let data = '';
      res.setEncoding('utf8');
      res.on('data', chunk => data += chunk);
      res.on('end', () => resolve({ status: res.statusCode, headers: res.headers, body: data }));
    });
    req.on('error', reject);
    req.on('timeout', () => reject(new Error('Request timeout')));
  });
}

/* ── HTML parsers ────────────────────────────────────────────────────────── */
function extractTag(html, tag, attr = null) {
  const regex = new RegExp(`<${tag}[^>]*${attr ? `\\s${attr}=["']([^"']*)["']` : '>([^<]*)'}[^>]*>`, 'i');
  const m = html.match(regex);
  return m ? (attr ? m[1] : m[1]) : null;
}

function extractMeta(html, name) {
  const r1 = new RegExp(`<meta[^>]*name=["']${name}["'][^>]*content=["']([^"']*)["'][^>]*>`, 'i');
  const r2 = new RegExp(`<meta[^>]*content=["']([^"']*)["'][^>]*name=["']${name}["'][^>]*>`, 'i');
  const r3 = new RegExp(`<meta[^>]*property=["']${name}["'][^>]*content=["']([^"']*)["'][^>]*>`, 'i');
  const r4 = new RegExp(`<meta[^>]*content=["']([^"']*)["'][^>]*property=["']${name}["'][^>]*>`, 'i');
  const m = html.match(r1) || html.match(r2) || html.match(r3) || html.match(r4);
  return m ? m[1] : null;
}

function extractAll(html, regex) {
  const results = [];
  let m;
  while ((m = regex.exec(html)) !== null) {
    results.push(m[1]);
  }
  return results;
}

function parsePage(html) {
  const title = extractTag(html, 'title');
  const description = extractMeta(html, 'description');
  const robots = extractMeta(html, 'robots');
  const canonical = extractTag(html, 'link', 'rel=["\']canonical["\']\\s*href=["\']([^"\']*)["\']') ||
                    extractTag(html, 'link', 'href=["\']([^"\']*)["\']\\s*rel=["\']canonical["\']');
  const viewport = extractMeta(html, 'viewport');
  const lang = (html.match(/<html[^>]*lang=["']([^"']*)["'][^>]*>/i) || [])[1];
  const charset = (html.match(/<meta[^>]*charset=["']?([^"'\s>]*)["']?[^>]*>/i) || [])[1];

  const h1s = extractAll(html, /<h1[^>]*>(.*?)<\/h1>/gi).map(s => s.replace(/<[^>]+>/g, '').trim()).filter(Boolean);
  const h2s = extractAll(html, /<h2[^>]*>(.*?)<\/h2>/gi).map(s => s.replace(/<[^>]+>/g, '').trim()).filter(Boolean);
  const h3s = extractAll(html, /<h3[^>]*>(.*?)<\/h3>/gi).map(s => s.replace(/<[^>]+>/g, '').trim()).filter(Boolean);

  const images = [];
  const imgRegex = /<img[^>]*src=["']([^"']*)["'][^>]*>/gi;
  let imgMatch;
  while ((imgMatch = imgRegex.exec(html)) !== null) {
    const tag = imgMatch[0];
    const src = imgMatch[1];
    const alt = (tag.match(/alt=["']([^"]*)["']/i) || [])[1] ?? '';
    images.push({ src, alt, missingAlt: !alt || alt.trim() === '' });
  }

  const links = [];
  const aRegex = /<a[^>]*href=["']([^"']*)["'][^>]*>(.*?)<\/a>/gi;
  let aMatch;
  while ((aMatch = aRegex.exec(html)) !== null) {
    const href = aMatch[1];
    const text = aMatch[2].replace(/<[^>]+>/g, '').trim();
    links.push({ href, text, external: href.startsWith('http') });
  }

  const schemas = [];
  const ldRegex = /<script[^>]*type=["']application\/ld\+json["'][^>]*>([\s\S]*?)<\/script>/gi;
  let ldMatch;
  while ((ldMatch = ldRegex.exec(html)) !== null) {
    try {
      const json = JSON.parse(ldMatch[1].trim());
      const type = Array.isArray(json) ? json.map(x => x['@type']).filter(Boolean) : json['@type'];
      schemas.push({ type, raw: json });
    } catch {
      schemas.push({ type: 'unparseable', raw: ldMatch[1].slice(0, 500) });
    }
  }

  const wordCount = html.replace(/<[^>]+>/g, ' ').split(/\s+/).filter(w => w.length > 2).length;

  return {
    title,
    description,
    robots,
    canonical,
    viewport,
    lang,
    charset,
    headings: { h1: h1s, h2: h2s, h3: h3s },
    images: { total: images.length, missingAlt: images.filter(i => i.missingAlt).length, list: images.slice(0, 20) },
    links: { total: links.length, external: links.filter(l => l.external).length, list: links.slice(0, 20) },
    schemas: schemas.map(s => ({ type: s.type })),
    wordCount,
  };
}

/* ── Analyzers ───────────────────────────────────────────────────────────── */
function auditAnalysis(parsed) {
  const issues = [];
  const ok = [];

  if (!parsed.title) issues.push('Missing <title> tag');
  else if (parsed.title.length < 30) issues.push(`Title too short (${parsed.title.length} chars)`);
  else if (parsed.title.length > 60) issues.push(`Title too long (${parsed.title.length} chars)`);
  else ok.push(`Title length OK (${parsed.title.length})`);

  if (!parsed.description) issues.push('Missing meta description');
  else if (parsed.description.length < 120) issues.push(`Meta description too short (${parsed.description.length})`);
  else if (parsed.description.length > 160) issues.push(`Meta description too long (${parsed.description.length})`);
  else ok.push(`Meta description OK (${parsed.description.length})`);

  if (parsed.headings.h1.length === 0) issues.push('Missing H1');
  else if (parsed.headings.h1.length > 1) issues.push(`Multiple H1s (${parsed.headings.h1.length})`);
  else ok.push('Single H1 present');

  if (parsed.images.missingAlt > 0) issues.push(`${parsed.images.missingAlt} images missing alt text`);
  if (!parsed.viewport) issues.push('Missing viewport meta (mobile)');
  else ok.push('Viewport meta present');
  if (!parsed.canonical) issues.push('Missing canonical link');
  else ok.push('Canonical present');
  if (!parsed.lang) issues.push('Missing html lang attribute');
  else ok.push(`Lang attribute present (${parsed.lang})`);
  if (parsed.schemas.length === 0) issues.push('No Schema.org JSON-LD detected');
  else ok.push(`${parsed.schemas.length} schema(s) detected`);

  const score = Math.max(0, 100 - issues.length * 10);

  return { score, issues, ok, parsed };
}

function technicalAnalysis(parsed, url) {
  const checks = [];
  checks.push({ item: 'HTTPS', pass: url.startsWith('https:'), critical: true });
  checks.push({ item: 'Viewport meta', pass: !!parsed.viewport, critical: true });
  checks.push({ item: 'Canonical URL', pass: !!parsed.canonical, critical: true });
  checks.push({ item: 'Charset declared', pass: !!parsed.charset, critical: false });
  checks.push({ item: 'Robots meta', pass: !!parsed.robots, critical: false });
  checks.push({ item: 'HTML lang', pass: !!parsed.lang, critical: false });
  checks.push({ item: 'Title present', pass: !!parsed.title, critical: true });
  checks.push({ item: 'Meta description', pass: !!parsed.description, critical: true });
  checks.push({ item: 'Schema markup', pass: parsed.schemas.length > 0, critical: false });
  checks.push({ item: 'Images with alt', pass: parsed.images.missingAlt === 0, critical: false, detail: `${parsed.images.missingAlt} missing` });

  const passed = checks.filter(c => c.pass).length;
  const failed = checks.filter(c => !c.pass);
  const score = Math.round((passed / checks.length) * 100);

  return { score, checks, failedCritical: failed.filter(c => c.critical).map(c => c.item) };
}

function schemaAnalysis(parsed) {
  const found = parsed.schemas.map(s => s.type).flat();
  const recommended = ['WebSite', 'WebPage', 'Organization', 'BreadcrumbList', 'Article', 'Product', 'LocalBusiness', 'FAQPage'];
  const missing = recommended.filter(r => !found.some(f => (Array.isArray(f) ? f : [f]).includes(r)));
  return { found: [...new Set(found)], missing, count: parsed.schemas.length };
}

function localAnalysis(parsed) {
  const checks = [];
  const localSchema = parsed.schemas.some(s => {
    const types = Array.isArray(s.type) ? s.type : [s.type];
    return types.some(t => ['LocalBusiness', 'Organization', 'Place', 'Restaurant', 'Store'].includes(t));
  });
  checks.push({ item: 'LocalBusiness schema', pass: localSchema, critical: true });
  checks.push({ item: 'NAP in content', pass: /\b(?:\+\d|0\d|\d{2,}[\s.-]\d{2,})/.test(parsed.description || ''), critical: false });
  checks.push({ item: 'Address keywords', pass: /\b(address|street|city|zip|postal)\b/i.test(parsed.body || ''), critical: false });
  return { checks };
}

/* ── Main ────────────────────────────────────────────────────────────────── */
async function main() {
  try {
    const url = params.url;
    if (!url) throw new Error('Missing "url" parameter');

    const { status, headers, body } = await fetchUrl(url);
    const parsed = parsePage(body);
    parsed.body = body.slice(0, 5000); // keep a snippet

    let result = { url, status, contentType: headers['content-type'] };

    switch (command) {
      case 'audit': {
        const audit = auditAnalysis(parsed);
        result = { ...result, ...audit, summary: `SEO Score: ${audit.score}/100 | Issues: ${audit.issues.length} | OK: ${audit.ok.length}` };
        break;
      }
      case 'page': {
        const audit = auditAnalysis(parsed);
        const kw = params.keyword;
        const kwInTitle = kw && parsed.title ? parsed.title.toLowerCase().includes(kw.toLowerCase()) : null;
        const kwInH1 = kw && parsed.headings.h1.length ? parsed.headings.h1[0].toLowerCase().includes(kw.toLowerCase()) : null;
        const kwInDesc = kw && parsed.description ? parsed.description.toLowerCase().includes(kw.toLowerCase()) : null;
        result = {
          ...result,
          ...audit,
          wordCount: parsed.wordCount,
          keyword: kw ? { target: kw, inTitle: kwInTitle, inH1: kwInH1, inDescription: kwInDesc } : null,
          headings: parsed.headings,
          images: { total: parsed.images.total, missingAlt: parsed.images.missingAlt },
          summary: `Page Score: ${audit.score}/100 | Words: ${parsed.wordCount} | Images: ${parsed.images.total} (${parsed.images.missingAlt} missing alt)`
        };
        break;
      }
      case 'technical': {
        const tech = technicalAnalysis(parsed, url);
        result = { ...result, ...tech, summary: `Technical Score: ${tech.score}/100 | Passed: ${tech.checks.filter(c => c.pass).length}/${tech.checks.length}` };
        break;
      }
      case 'schema': {
        const schema = schemaAnalysis(parsed);
        result = { ...result, ...schema, summary: `Schemas found: ${schema.count} | Missing recommended: ${schema.missing.join(', ') || 'none'}` };
        break;
      }
      case 'local': {
        const local = localAnalysis(parsed);
        result = { ...result, ...local, summary: `Local SEO checks: ${local.checks.filter(c => c.pass).length}/${local.checks.length} passed` };
        break;
      }
      default:
        throw new Error(`Unknown command: ${command}`);
    }

    console.log(JSON.stringify(result));
  } catch (err) {
    console.error(JSON.stringify({ error: err.message, stack: err.stack }));
    process.exit(1);
  }
}

main();
