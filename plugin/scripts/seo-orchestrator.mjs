#!/usr/bin/env node
import https from 'node:https';
import http from 'node:http';
import path from 'node:path';
import os from 'node:os';
import fs from 'node:fs';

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

function backlinkAnalysis(parsed, url) {
  const domain = new URL(url).hostname;
  const external = parsed.links.list.filter(l => l.external);
  const internal = parsed.links.list.filter(l => !l.external);
  const uniqueDomains = [...new Set(external.map(l => { try { return new URL(l.href).hostname; } catch { return null; } }).filter(Boolean))];
  const recommendations = [];
  if (external.length < 3) recommendations.push('Add more authoritative outbound links (Wikipedia, industry sites)');
  if (parsed.links.list.length < 5) recommendations.push('Increase internal linking between related pages');
  if (!external.some(l => l.href.includes('wikipedia.org'))) recommendations.push('Consider citing Wikipedia or industry authorities');
  return {
    totalLinks: parsed.links.total,
    external: external.length,
    internal: internal.length,
    uniqueExternalDomains: uniqueDomains.length,
    topExternal: external.slice(0, 10),
    recommendations,
    freeSources: [
      `https://www.bing.com/search?q=linkfromdomain%3A${domain}`,
      `https://webcache.googleusercontent.com/search?q=cache%3A${url}`,
      `https://moz.com/domain-analysis?subdomain=${domain}`
    ]
  };
}

function clusterAnalysis(parsed, seedKeyword) {
  const topics = new Set();
  parsed.headings.h2.forEach(h => topics.add(h));
  parsed.headings.h3.forEach(h => topics.add(h));
  const clusters = Array.from(topics).map(t => ({
    topic: t,
    subtopics: parsed.headings.h3.filter(h3 => h3.toLowerCase().includes(t.toLowerCase().split(' ')[0]))
  }));
  const seedInHeadings = seedKeyword
    ? parsed.headings.h2.some(h => h.toLowerCase().includes(seedKeyword.toLowerCase()))
    : null;
  return {
    seedKeyword: seedKeyword || null,
    seedInHeadings,
    clusters: clusters.slice(0, 15),
    internalLinkSuggestions: clusters.slice(0, 5).map(c => ({
      from: `/${c.topic.toLowerCase().replace(/\s+/g, '-')}`,
      to: c.subtopics.map(s => `/${s.toLowerCase().replace(/\s+/g, '-')}`)
    }))
  };
}

function competitorAnalysis(parsedA, parsedB, urlA, urlB) {
  const compare = (label, a, b) => ({ label, a, b, winner: a && !b ? 'A' : b && !a ? 'B' : a === b ? 'tie' : (a > b ? 'A' : b > a ? 'B' : 'tie') });
  return {
    urlA,
    urlB,
    comparisons: [
      compare('Title length', parsedA.title?.length || 0, parsedB.title?.length || 0),
      compare('Meta description length', parsedA.description?.length || 0, parsedB.description?.length || 0),
      compare('H1 count', parsedA.headings.h1.length, parsedB.headings.h1.length),
      compare('H2 count', parsedA.headings.h2.length, parsedB.headings.h2.length),
      compare('Word count', parsedA.wordCount, parsedB.wordCount),
      compare('Images', parsedA.images.total, parsedB.images.total),
      compare('Images missing alt', parsedA.images.missingAlt, parsedB.images.missingAlt),
      compare('Schema count', parsedA.schemas.length, parsedB.schemas.length),
      compare('External links', parsedA.links.external, parsedB.links.external),
      compare('Has canonical', !!parsedA.canonical, !!parsedB.canonical),
      compare('Has viewport', !!parsedA.viewport, !!parsedB.viewport),
    ],
    titleA: parsedA.title,
    titleB: parsedB.title,
    headingsA: parsedA.headings.h2.slice(0, 5),
    headingsB: parsedB.headings.h2.slice(0, 5),
    summary: `Compared ${urlA} vs ${urlB}`
  };
}

function geoAnalysis(parsed) {
  const checks = [];
  const hasDefinitions = /\b(is|are|means|refers to)\b/i.test(parsed.body || '');
  const hasLists = /<ul|<ol/i.test(parsed.body || '');
  const hasFAQ = parsed.schemas.some(s => {
    const types = Array.isArray(s.type) ? s.type : [s.type];
    return types.includes('FAQPage');
  });
  const hasHowTo = parsed.schemas.some(s => {
    const types = Array.isArray(s.type) ? s.type : [s.type];
    return types.includes('HowTo');
  });
  const hasTable = /<table/i.test(parsed.body || '');
  const firstParagraph = (parsed.body?.replace(/<[^>]+>/g, ' ').split(/\n\n|\.\s+/)[0] || '').trim();
  const directAnswer = firstParagraph.length > 40 && firstParagraph.length < 300;

  checks.push({ item: 'Direct answer in intro', pass: directAnswer, tip: 'First paragraph should answer the query directly (40-300 chars)' });
  checks.push({ item: 'Definitions present', pass: hasDefinitions, tip: 'Define key terms early for AI citation' });
  checks.push({ item: 'Structured lists', pass: hasLists, tip: 'Use <ul>/<ol> for step-by-step or feature lists' });
  checks.push({ item: 'FAQ schema', pass: hasFAQ, tip: 'Add FAQPage schema for question-based queries' });
  checks.push({ item: 'HowTo schema', pass: hasHowTo, tip: 'Add HowTo schema for procedural content' });
  checks.push({ item: 'Data tables', pass: hasTable, tip: 'Use tables for comparison data (AI loves structured tables)' });
  checks.push({ item: 'H2 as questions', pass: parsed.headings.h2.some(h => h.endsWith('?')), tip: 'Frame H2s as questions AI can cite' });

  const passed = checks.filter(c => c.pass).length;
  return { score: Math.round((passed / checks.length) * 100), checks, summary: `GEO Score: ${Math.round((passed / checks.length) * 100)}/100 | Passed: ${passed}/${checks.length}` };
}

const DRIFT_DIR = path.join(os.homedir(), '.kimi', 'plugins', 'kimi-seo', '.drift');
function driftPath(url) { return path.join(DRIFT_DIR, `${Buffer.from(url).toString('base64url').slice(0, 32)}.json`); }

function driftAction(url, action, parsed) {
  fs.mkdirSync(DRIFT_DIR, { recursive: true });
  const file = driftPath(url);
  const snapshot = {
    url,
    timestamp: new Date().toISOString(),
    title: parsed.title,
    description: parsed.description,
    canonical: parsed.canonical,
    h1: parsed.headings.h1,
    h2: parsed.headings.h2,
    h3: parsed.headings.h3,
    wordCount: parsed.wordCount,
    imagesTotal: parsed.images.total,
    imagesMissingAlt: parsed.images.missingAlt,
    schemaTypes: parsed.schemas.map(s => s.type),
    score: auditAnalysis(parsed).score,
  };

  if (action === 'baseline') {
    fs.writeFileSync(file, JSON.stringify([snapshot], null, 2));
    return { action: 'baseline_saved', file, snapshot };
  }

  if (action === 'history') {
    if (!fs.existsSync(file)) return { action: 'history', history: [], message: 'No baseline found' };
    const history = JSON.parse(fs.readFileSync(file, 'utf8'));
    return { action: 'history', count: history.length, history: history.slice(-10) };
  }

  if (action === 'compare') {
    if (!fs.existsSync(file)) return { action: 'compare', message: 'No baseline found. Run drift baseline first.', current: snapshot };
    const history = JSON.parse(fs.readFileSync(file, 'utf8'));
    const previous = history[history.length - 1];
    history.push(snapshot);
    fs.writeFileSync(file, JSON.stringify(history, null, 2));

    const changes = [];
    if (previous.title !== snapshot.title) changes.push({ field: 'title', from: previous.title, to: snapshot.title });
    if (previous.description !== snapshot.description) changes.push({ field: 'description', from: previous.description, to: snapshot.description });
    if (previous.canonical !== snapshot.canonical) changes.push({ field: 'canonical', from: previous.canonical, to: snapshot.canonical });
    if (previous.wordCount !== snapshot.wordCount) changes.push({ field: 'wordCount', from: previous.wordCount, to: snapshot.wordCount, delta: snapshot.wordCount - previous.wordCount });
    if (previous.score !== snapshot.score) changes.push({ field: 'seo_score', from: previous.score, to: snapshot.score, delta: snapshot.score - previous.score });

    return { action: 'compare', previousDate: previous.timestamp, changes, current: snapshot };
  }

  return { error: `Unknown drift action: ${action}` };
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
      case 'backlinks': {
        const bl = backlinkAnalysis(parsed, url);
        result = { ...result, ...bl, summary: `Links: ${bl.totalLinks} total | ${bl.external} external | ${bl.uniqueExternalDomains} domains` };
        break;
      }
      case 'cluster': {
        const cl = clusterAnalysis(parsed, params.seed_keyword);
        result = { ...result, ...cl, summary: `Clusters: ${cl.clusters.length} topics | Seed in headings: ${cl.seedInHeadings ?? 'N/A'}` };
        break;
      }
      case 'competitor': {
        const compUrl = params.competitor_url;
        if (!compUrl) throw new Error('Missing "competitor_url" parameter');
        const { body: compBody } = await fetchUrl(compUrl);
        const compParsed = parsePage(compBody);
        const comp = competitorAnalysis(parsed, compParsed, url, compUrl);
        result = { ...result, ...comp };
        break;
      }
      case 'geo': {
        const geo = geoAnalysis(parsed);
        result = { ...result, ...geo };
        break;
      }
      case 'drift': {
        const drift = driftAction(url, params.action, parsed);
        result = { ...result, ...drift };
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
