# SDET Security Testing

*Last updated: 2026-12-25. Tools, OWASP lists and advisories change, so check the official sources before you rely on a detail.*

> What an SDET tests for security, and how: access control, sign-in, OAuth, injection, uploads, browser protections, business abuse, scanners, manual testing with a proxy, mobile, and CI. Sections 4 to 11 use a small practice app with **24 flaws that you can switch on and off**, and one test for each.
> For attacks on AI features (prompt injection), see [SDET_AI_Testing.md section 10](SDET_AI_Testing.md#10-safety-and-security-testing). For general API testing, see [SDET_Automation_Reference.md section 4](SDET_Automation_Reference.md#4-api-testing--rest-assured).

## Table of Contents
1. [What an SDET Covers](#1-what-an-sdet-covers)
2. [The OWASP Lists](#2-the-owasp-lists)
3. [Threat Modeling for Test Design](#3-threat-modeling-for-test-design)
4. [Set Up the Practice Project](#4-set-up-the-practice-project)
5. [Access Control](#5-access-control)
6. [Sign-in, Sessions and Tokens](#6-sign-in-sessions-and-tokens)
7. [OAuth and OpenID Connect](#7-oauth-and-openid-connect)
8. [Injection, XSS, SSRF, Uploads and Redirects](#8-injection-xss-ssrf-uploads-and-redirects)
9. [Business Abuse](#9-business-abuse)
10. [Headers and Error Handling](#10-headers-and-error-handling)
11. [Prove That Your Security Tests Work](#11-prove-that-your-security-tests-work)
12. [Manual Testing with a Proxy](#12-manual-testing-with-a-proxy)
13. [Scanners: What They Find and Miss](#13-scanners-what-they-find-and-miss)
14. [Security in the Pipeline](#14-security-in-the-pipeline)
15. [GraphQL, WebSocket and gRPC](#15-graphql-websocket-and-grpc)
16. [Cloud, Containers and Infrastructure](#16-cloud-containers-and-infrastructure)
17. [Mobile App Security](#17-mobile-app-security)
18. [Worked Example: A Payments API](#18-worked-example-a-payments-api)
19. [Triage and Reporting](#19-triage-and-reporting)
20. [Security of the Test Framework](#20-security-of-the-test-framework)
21. [Choosing a Technique: When to Use, and Limits](#21-choosing-a-technique-when-to-use-and-limits)
22. [Learning Plan](#22-learning-plan)
23. [Interview Questions with Answers](#23-interview-questions-with-answers)

---

## 1. What an SDET Covers

> **Permission first.** Test only systems that you own, or that you have **written permission** to test. Scanning or attacking other people's systems is illegal in many countries. Agree on scope, dates, accounts and a contact person, even inside your own company. The practice app below runs only on your computer.

**An SDET builds security checks that run on every change.** A penetration tester spends days looking for a new way in. You need both.

| Layer | Question it answers | Tools |
|---|---|---|
| **Security-focused functional tests** | Do sign-in, permissions and validation work? | Your API and UI suites. **Your biggest contribution** |
| **SAST** (reads the source code) | Does the code contain risky patterns? | Semgrep, CodeQL, SonarQube |
| **SCA** (checks dependencies) | Do our libraries have known vulnerabilities? | Dependabot, OWASP Dependency-Check, Trivy, Snyk |
| **Secret scanning** | Did anyone commit a key? | gitleaks, TruffleHog, GitHub secret scanning |
| **Container and infrastructure scanning** | Are images and settings safe? | Trivy, Grype, Checkov |
| **DAST** (attacks the running app) | Does the running app show weaknesses? | ZAP, Burp Suite |
| **Fuzzing** | What happens with unexpected input? | Schemathesis, Jazzer |
| **Manual testing and penetration tests** | Can a person combine weaknesses? | Burp Suite, ZAP, an external team |

**Why your tests matter most:** a scanner does not know that Ann must not see Bob's order, or that a gift code works once. Section 13 shows this with real results.

---

## 2. The OWASP Lists

| List | Use it for |
|---|---|
| **Top 10** (2025) | A shared vocabulary for web risks |
| **API Security Top 10** (2023) | The same for APIs. The closest match to an SDET's daily work |
| **ASVS** 5.0 | A detailed list of requirements. **Best source for test cases and acceptance criteria** |
| **WSTG** | How to test each weakness by hand |
| **MASVS and MASTG** | Mobile apps ([section 17](#17-mobile-app-security)) |

### Top 10: 2025

| Risk | Test idea |
|---|---|
| **A01 Broken Access Control** | User A asks for user B's data; a normal user calls an admin endpoint; the server fetches an internal address |
| **A02 Security Misconfiguration** | Missing headers, open CORS, default passwords, debug pages |
| **A03 Software Supply Chain Failures** | Known vulnerabilities, unpinned packages and build actions |
| **A04 Cryptographic Failures** | HTTP without redirect to HTTPS, sensitive data in URLs or logs |
| **A05 Injection** | SQL, HTML and command characters in every input |
| **A06 Insecure Design** | Business abuse: skipped steps, repeated use, wrong prices |
| **A07 Authentication Failures** | Unlimited guessing, tokens that survive logout |
| **A08 Software or Data Integrity Failures** | Unsigned webhooks, unsigned updates |
| **A09 Security Logging and Alerting Failures** | A burst of failed logins creates a log entry **and an alert** |
| **A10 Mishandling of Exceptional Conditions** | Broken input or a failing dependency: no stack trace, and access is **not** granted by mistake |

### API Security Top 10: 2023

| Risk | Test idea |
|---|---|
| **API1 Broken Object Level Authorization** (BOLA, also called IDOR) | Change the id in the request |
| **API2 Broken Authentication** | Expired, changed and missing tokens |
| **API3 Broken Object Property Level Authorization** | Send `role: admin` in an update; look for fields that the user should not see |
| **API4 Unrestricted Resource Consumption** | Huge pages, bodies and loops; expect `400`, `413` or `429` |
| **API5 Broken Function Level Authorization** | Call admin functions as a normal user |
| **API6 Unrestricted Access to Sensitive Business Flows** | Automated buying, sign-up or voucher use |
| **API7 Server Side Request Forgery** | Give the server an internal address |
| **API8 Security Misconfiguration** | Headers, CORS, error details |
| **API9 Improper Inventory Management** | Old versions such as `/v1` and test hosts that are still online |
| **API10 Unsafe Consumption of APIs** | A partner's API returns hostile or oversized data |

---

## 3. Threat Modeling for Test Design

Threat modeling turns "is it secure?" into a list of tests. One hour with a developer and a product owner is enough for one feature. Answer four questions: **What are we building? What can go wrong? What will we do about it? Did we do enough?**

Draw the data flow and mark each place where trust changes:

```mermaid
flowchart LR
    U[Customer's browser] -->|1 upload photo| A[API]
    A -->|2 save file| S[(File storage)]
    A -->|3 save claim| D[(Database)]
    W[Insurer's staff] -->|4 view photo| A
    P[Payment provider] -->|5 webhook: paid| A
```

Then ask the six **STRIDE** questions for each arrow:

| Threat | Question | Example for this feature | Becomes |
|---|---|---|---|
| **S**poofing | Can someone pretend to be another? | A fake "paid" message on arrow 5 | Test: wrong signature gives `401` |
| **T**ampering | Can data be changed? | The file name contains `../` on arrow 1 | Test: a file outside the folder stays unchanged |
| **R**epudiation | Can someone deny an action? | Staff changes a claim without a trace | Test: every change writes an audit record |
| **I**nformation disclosure | Can data leak? | A customer opens another customer's photo | Test: second user gets `404` |
| **D**enial of service | Can it be made unusable? | A 5 GB upload | Test: `413`, and the service still answers |
| **E**levation of privilege | Can someone get more rights? | The "photo" is a web page with a script that staff opens | Test: only real images accepted, served as images |

Each answer becomes a **test**, a **design change** or an **accepted risk with an owner and a date**. Repeat it when a new input, a new role or a new outside system appears.

---

## 4. Set Up the Practice Project

You need Node 22.13 or later. The app uses only built-in modules, so you can read all of it. **It is unsafe on purpose: keep it on your own computer.**

```bash
mkdir security-practice && cd security-practice
mkdir -p app tests security .github/workflows
printf 'node_modules/\nwork/\ntest-results/\nsecurity/zap-report*\n' > .gitignore
npm init -y && npm install -D @playwright/test
# now create the files below
```

The API tests need no browser. Two XSS tests do: run `npx playwright install chromium`, or use the installed Chrome with `export PW_CHANNEL=chrome`.

`app/flaws.json`:

```json
{
  "idor": "Any signed-in user can read any order",
  "admin": "A normal user can call an admin endpoint",
  "mass_assignment": "A user can change their own role",
  "sqli": "Search text is pasted into the SQL query",
  "xss_stored": "Notes are shown as HTML",
  "xss_dom": "The page writes text from the address into HTML",
  "jwt": "The token signature is not checked",
  "logout": "A token still works after logout",
  "enumeration": "Login tells you which user names exist",
  "brute_force": "Passwords can be guessed without limit",
  "csrf": "Another website can act with the user's cookie",
  "cors": "Any website can read answers with the user's cookie",
  "cookie": "Scripts can read the session cookie",
  "headers": "Pages have no protective headers",
  "ssrf": "The server fetches internal addresses for a user",
  "upload_path": "An upload can overwrite files outside its folder",
  "upload_type": "Any file type is accepted and shown in the browser",
  "open_redirect": "A link on our site can send users to another site",
  "race": "A single-use gift code works several times at once",
  "price": "The customer can choose the price",
  "webhook": "Payment messages are accepted without a signature",
  "oauth_redirect": "OAuth codes can be sent to a look-alike address",
  "oauth_pkce": "A stolen OAuth code works without its verifier",
  "errors": "Errors show the stack trace"
}
```

```javascript
// file: app/server.mjs
// A practice target. VULN=idor (or a list, or all) switches flaws on. It listens on this computer only.
import http from 'node:http';
import crypto from 'node:crypto';
import dns from 'node:dns/promises';
import fs from 'node:fs';
import net from 'node:net';
import os from 'node:os';
import path from 'node:path';
import { DatabaseSync } from 'node:sqlite';

const PORT = Number(process.env.PORT ?? 4300);
const HOST = process.env.HOST ?? '127.0.0.1';
const ORIGIN = `http://localhost:${PORT}`;
const flaws = JSON.parse(fs.readFileSync(new URL('./flaws.json', import.meta.url)));
const on = (process.env.VULN ?? '').split(',').filter(Boolean);
for (const name of on) if (name !== 'all' && !flaws[name]) throw new Error(`unknown flaw: ${name}`);
const bad = name => on.includes('all') || on.includes(name);

// ---------- data ----------
const db = new DatabaseSync(':memory:');
db.exec(`CREATE TABLE products (name TEXT, price INTEGER, hidden INTEGER);
  INSERT INTO products VALUES ('Blue mug', 900, 0), ('Red mug', 950, 0), ('Secret prototype', 1, 1);`);
const hash = password => crypto.scryptSync(password, 'demo-salt', 32);
const users = Object.fromEntries(['ann', 'bob', 'admin', 'victim'].map(name =>
  [name, { name, role: name === 'admin' ? 'admin' : 'user', email: `${name}@example.com`, hash: hash(`${name}-pw`) }]));
const orders = { 1: { id: 1, owner: 'ann', total: 900 }, 2: { id: 2, owner: 'bob', total: 950 } };
const notes = [], revoked = new Set(), usedCodes = new Set(), failures = new Map(), oauthCodes = new Map();
const root = fs.mkdtempSync(path.join(os.tmpdir(), 'practice-'));
for (const dir of ['public', 'uploads']) fs.mkdirSync(path.join(root, dir));
fs.writeFileSync(path.join(root, 'public', 'hello.txt'), 'original');

// ---------- helpers ----------
const SECRET = crypto.randomBytes(32);
const WEBHOOK_SECRET = process.env.WEBHOOK_SECRET ?? 'test-only';
const LOCK_MS = Number(process.env.LOCK_MS ?? 15 * 60_000);   // a login lock ends by itself
const b64 = data => Buffer.from(data).toString('base64url');
const hmac = (key, text) => crypto.createHmac('sha256', key).update(text).digest();
const same = (a, b) => a.length === b.length && crypto.timingSafeEqual(a, b);
const escape = text => text.replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);

function sign(user) {
  const body = `${b64('{"alg":"HS256"}')}.${b64(JSON.stringify({
    sub: user.name, role: user.role, jti: crypto.randomUUID(), exp: Date.now() / 1000 + 900 }))}`;
  return `${body}.${hmac(SECRET, body).toString('base64url')}`;
}
function verify(token) {
  try {
    const [head, payload, signature] = token.split('.');
    const claims = JSON.parse(Buffer.from(payload, 'base64url'));
    if (!bad('jwt')) {
      if (JSON.parse(Buffer.from(head, 'base64url')).alg !== 'HS256') return null;
      if (!same(Buffer.from(signature, 'base64url'), hmac(SECRET, `${head}.${payload}`))) return null;
    }
    if (claims.exp < Date.now() / 1000 || revoked.has(claims.jti) && !bad('logout')) return null;
    return claims;
  } catch { return null; }
}

const internal = new net.BlockList();
for (const [address, bits] of [['0.0.0.0', 8], ['10.0.0.0', 8], ['100.64.0.0', 10], ['127.0.0.0', 8],
  ['169.254.0.0', 16], ['172.16.0.0', 12], ['192.168.0.0', 16]]) internal.addSubnet(address, bits, 'ipv4');
for (const [address, bits] of [['::', 127], ['fc00::', 7], ['fe80::', 10], ['::ffff:0:0', 96]])
  internal.addSubnet(address, bits, 'ipv6');
async function isPublic(url) {
  if (!['http:', 'https:'].includes(url.protocol)) return false;
  const found = await dns.lookup(url.hostname.replace(/^\[|\]$/g, ''), { all: true });
  return found.every(a => !internal.check(a.address, a.family === 6 ? 'ipv6' : 'ipv4'));
}

class Refused extends Error { constructor(status, text) { super(text); this.status = status; } }
const refuse = (status, text) => { throw new Refused(status, text); };
const html = (title, body, nonce) => ({ type: 'text/html; charset=utf-8', nonce,
  body: `<!doctype html><html lang="en"><title>${title}</title><h1>${title}</h1>${body}</html>` });

// ---------- routes: 'METHOD /path': [who may call it, handler] ----------
const routes = {
  'POST /api/login': ['public', c => {
    const { user: name, password } = c.json(), user = Object.hasOwn(users, name) ? users[name] : null;
    const last = failures.get(name), tries = last && Date.now() < last.until ? last.count : 0;
    if (tries >= 5 && !bad('brute_force')) refuse(429, 'Too many attempts, try later');
    if (!user && bad('enumeration')) refuse(401, 'No such user');
    const ok = same(hash(String(password)), user?.hash ?? hash('nobody'));
    if (!user || !ok) { failures.set(name, { count: tries + 1, until: Date.now() + LOCK_MS }); refuse(401, 'Wrong user name or password'); }
    failures.delete(name);
    const token = sign(user);
    return { body: { token }, headers: { 'set-cookie': `sid=${token}; Path=/; SameSite=Lax${bad('cookie') ? '' : '; HttpOnly; Secure'}` } };
  }],
  'POST /api/logout': ['user', c => { revoked.add(c.user.jti); return { status: 204 }; }],
  'GET /api/me': ['user', c => { const { hash: _, ...me } = users[c.user.sub]; return { body: me }; }],
  'PATCH /api/me': ['user', c => {
    const { email, ...rest } = c.json(), me = users[c.user.sub];
    if (email) me.email = String(email);
    if (bad('mass_assignment')) Object.assign(me, rest);
    return { body: { name: me.name, role: me.role, email: me.email } };
  }],
  'GET /api/admin/users': ['admin', () => ({ body: Object.values(users).map(u => ({ name: u.name, role: u.role })) })],
  'GET /api/orders/{id}': ['user', c => {
    const order = orders[c.params.id];
    if (!order || order.owner !== c.user.sub && !bad('idor')) refuse(404, 'Not found');
    return { body: order };
  }],
  'POST /api/orders': ['user', c => {
    const { product, quantity, price } = c.json();
    const row = db.prepare('SELECT price FROM products WHERE hidden = 0 AND name = ?').get(String(product));
    if (!row) refuse(400, 'Unknown product');
    if (bad('price')) return { status: 201, body: { total: (price ?? row.price) * quantity } };
    if (!Number.isInteger(quantity) || quantity < 1 || quantity > 100) refuse(400, 'Quantity must be 1 to 100');
    return { status: 201, body: { total: row.price * quantity } };
  }],
  'GET /api/search': ['public', c => {
    const q = c.query.get('q') ?? '';
    const rows = bad('sqli')
      ? db.prepare(`SELECT name FROM products WHERE hidden = 0 AND name LIKE '%${q}%'`).all()
      : db.prepare(`SELECT name FROM products WHERE hidden = 0 AND name LIKE '%' || ? || '%'`).all(q);
    return { body: rows.map(r => r.name) };
  }],
  'POST /api/gift': ['user', async c => {
    const { code } = c.json();
    if (usedCodes.has(code)) refuse(409, 'Already used');
    if (!bad('race')) usedCodes.add(code);                 // claim first, then do the slow work
    await new Promise(done => setTimeout(done, 50));       // stands for a slow payment call
    usedCodes.add(code);
    return { body: { credited: 1000 } };
  }],
  'POST /api/preview': ['user', async c => {
    let url;
    try { url = new URL(c.json().url); } catch { refuse(400, 'Bad address'); }
    if (!bad('ssrf') && !await isPublic(url).catch(() => false)) refuse(400, 'Address not allowed');
    const reply = await fetch(url, { redirect: bad('ssrf') ? 'follow' : 'error', signal: AbortSignal.timeout(3000) })
      .catch(() => refuse(400, 'Address not reachable'));
    return { body: { start: (await reply.text()).slice(0, 100) } };
  }],
  'POST /api/files': ['user', c => {
    const png = c.raw.subarray(0, 8).equals(Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]));
    if (!png && !bad('upload_type')) refuse(415, 'Only PNG images');
    const name = bad('upload_path') ? c.query.get('name') : `${crypto.randomUUID()}.png`;
    fs.writeFileSync(path.join(root, 'uploads', name), c.raw);
    return { status: 201, body: { name } };
  }],
  'GET /files/{name}': ['public', c => {
    const file = path.join(root, 'uploads', path.basename(c.params.name));
    if (!fs.existsSync(file)) refuse(404, 'Not found');
    return { type: bad('upload_type') ? 'text/html' : 'image/png', body: fs.readFileSync(file) };
  }],
  'GET /public/hello.txt': ['public', () => ({ type: 'text/plain', body: fs.readFileSync(path.join(root, 'public', 'hello.txt')) })],
  'POST /api/notes': ['user', c => { notes.push(String(c.json().text).slice(0, 500)); return { status: 201 }; }],
  'GET /notes': ['public', () => html('Notes',
    `<ul>${notes.map(n => `<li>${bad('xss_stored') ? n : escape(n)}</li>`).join('')}</ul>`)],
  'GET /welcome': ['public', () => {
    const nonce = crypto.randomBytes(16).toString('base64');
    return html('Welcome', `<p id="hi"></p><script nonce="${nonce}">document.querySelector('#hi')
      .${bad('xss_dom') ? 'innerHTML' : 'textContent'} = decodeURIComponent(location.hash.slice(1))</script>`, nonce);
  }],
  'GET /go': ['public', c => {
    const next = c.query.get('next') ?? '/', safe = URL.canParse(next, ORIGIN) && new URL(next, ORIGIN).origin === ORIGIN;
    return { status: 302, headers: { location: safe || bad('open_redirect') ? next : '/' } };
  }],
  'POST /api/webhook': ['public', c => {
    const time = c.req.headers['x-timestamp'] ?? '', given = Buffer.from(c.req.headers['x-signature'] ?? '', 'hex');
    const fresh = Math.abs(Date.now() / 1000 - Number(time || 0)) < 300;
    if (!bad('webhook') && !(fresh && same(given, hmac(WEBHOOK_SECRET, `${time}.${c.raw}`)))) refuse(401, 'Bad signature');
    return { body: { received: true } };
  }],
  'GET /oauth/authorize': ['user', c => {
    const target = c.query.get('redirect_uri') ?? '', registered = 'https://app.example/callback';
    const ok = bad('oauth_redirect') ? target.startsWith('https://app.example') : target === registered;
    const challenge = c.query.get('code_challenge');
    if (!ok) refuse(400, 'Unknown redirect_uri');
    if (!challenge && !bad('oauth_pkce')) refuse(400, 'code_challenge is required');
    const code = crypto.randomUUID();
    oauthCodes.set(code, { user: c.user.sub, challenge, target });
    return { status: 302, headers: { location: `${target}?code=${code}&state=${encodeURIComponent(c.query.get('state') ?? '')}` } };
  }],
  'POST /oauth/token': ['public', c => {
    const { code, code_verifier: verifier = '', redirect_uri: target } = c.json(), saved = oauthCodes.get(code);
    oauthCodes.delete(code);                               // a code works once
    const proof = crypto.createHash('sha256').update(verifier).digest('base64url');
    if (!saved || saved.target !== target || proof !== saved.challenge && !bad('oauth_pkce')) refuse(400, 'invalid_grant');
    return { body: { access_token: sign(users[saved.user]) } };
  }],
};

const openapi = { openapi: '3.0.3', info: { title: 'Practice target', version: '1' }, servers: [{ url: ORIGIN }], paths: {} };
const table = Object.entries(routes).map(([key, [access, handler]]) => {
  const [method, route] = key.split(' '), names = [...route.matchAll(/\{(\w+)\}/g)].map(m => m[1]);
  const query = { '/api/search': ['q'], '/go': ['next'], '/api/files': ['name'] }[route] ?? [];
  const sample = { '/api/login': { user: 'ann', password: 'x' }, '/api/orders': { product: 'Blue mug', quantity: 1 },
    '/api/notes': { text: 'hi' }, '/api/preview': { url: 'https://example.com' }, '/api/gift': { code: 'A' } }[route];
  (openapi.paths[route] ??= {})[method.toLowerCase()] = {
    'x-access': access, responses: { 200: { description: 'ok' } },
    parameters: [...names.map(name => ({ name, in: 'path', required: true, schema: { type: 'string' }, example: '1' })),
      ...query.map(name => ({ name, in: 'query', schema: { type: 'string' }, example: 'mug' }))],
    ...(sample && { requestBody: { content: { 'application/json': { example: sample, schema: { type: 'object' } } } } }),
  };
  return { method, access, handler, names, match: new RegExp(`^${route.replace('.', '\\.').replace(/\{\w+\}/g, '([^/]+)')}$`) };
});

// ---------- server ----------
async function answer(req) {
  const url = new URL(req.url, ORIGIN);
  if (url.pathname === '/health') return { body: 'ok' };
  if (url.pathname === '/openapi.json') return { body: openapi };
  const found = table.map(r => ({ ...r, hit: r.method === req.method && r.match.exec(url.pathname) })).find(r => r.hit);
  if (!found) refuse(404, 'Not found');
  const chunks = []; let size = 0;
  for await (const chunk of req) if ((size += chunk.length) > 1_000_000) refuse(413, 'Too large'); else chunks.push(chunk);
  const bearer = /^Bearer (.+)$/.exec(req.headers.authorization ?? '')?.[1];
  const cookie = /(?:^|; )sid=([^;]+)/.exec(req.headers.cookie ?? '')?.[1];
  const user = verify(bearer ?? cookie ?? '');
  if (found.access !== 'public') {
    if (!user) refuse(401, 'Sign in');
    if (found.access === 'admin' && user.role !== 'admin' && !bad('admin')) refuse(403, 'Not allowed');
    const foreign = req.headers.origin && req.headers.origin !== ORIGIN;
    if (!bearer && foreign && req.method !== 'GET' && !bad('csrf')) refuse(403, 'Request from another site');
  }
  const raw = Buffer.concat(chunks);
  return found.handler({ req, user, raw, query: url.searchParams,
    params: Object.fromEntries(found.names.map((name, i) => [name, decodeURIComponent(found.hit[i + 1])])),
    json: () => {
      const data = bad('errors') ? JSON.parse(raw) : (() => { try { return JSON.parse(raw); } catch { refuse(400, 'Bad JSON'); } })();
      return data && typeof data === 'object' ? data : refuse(400, 'Bad JSON');
    } });
}

http.createServer(async (req, res) => {
  let reply;
  try { reply = await answer(req); } catch (error) {
    const known = error instanceof Refused;
    reply = { status: known ? error.status : 500, body: { error: known ? error.message : bad('errors') ? error.stack : 'Something went wrong' } };
  }
  const { status = 200, type = 'application/json', nonce, headers = {} } = reply;
  let { body = '' } = reply;
  if (type === 'application/json' && status !== 204) body = JSON.stringify(body);
  if (!bad('headers')) Object.assign(headers, {
    'content-security-policy': `default-src 'none'; img-src 'self'; script-src ${nonce ? `'nonce-${nonce}'` : `'none'`}; `
      + `form-action 'self'; frame-ancestors 'none'; base-uri 'none'`,
    'x-content-type-options': 'nosniff', 'referrer-policy': 'no-referrer', 'cache-control': 'no-store' });
  if (bad('cors') && req.headers.origin) Object.assign(headers, {
    'access-control-allow-origin': req.headers.origin, 'access-control-allow-credentials': 'true' });
  res.writeHead(status, { 'content-type': type, ...headers }).end(body);
}).listen(PORT, HOST);
```

**How to read it:** `bad('idor')` is true when that flaw is on. The code beside it is the safe version, so each line shows the mistake and the repair together. Two things are simplified: tokens are built by hand so that you can see how they work (use a tested library in real code), and data is lost when the app stops.

**One design choice prevents many flaws:** every route must say who may call it (`public`, `user` or `admin`), and one place checks it. When each handler does its own check, somebody forgets one.

```ts
// file: playwright.config.ts
import { defineConfig } from '@playwright/test';

const port = process.env.PORT ?? '4300';

export default defineConfig({
  testDir: 'tests',
  reporter: 'list',
  use: { baseURL: `http://localhost:${port}`, channel: process.env.PW_CHANNEL || undefined },
  webServer: { command: 'node app/server.mjs', url: `http://localhost:${port}/health`, reuseExistingServer: false },
});
```

The tests start with this. Add the parts from the next sections to the same file, in order.

```ts
// file: tests/security.spec.ts (start)
import { test, expect, request as api, type APIRequestContext } from '@playwright/test';
import { createHash, createHmac, randomBytes, randomUUID } from 'node:crypto';
import http from 'node:http';
import type { AddressInfo } from 'node:net';

const EVIL = 'https://evil.example';

// Signs in with a separate client. The test's own client would keep the session cookie,
// and every later "not signed in" call would be signed in without anyone noticing.
async function login(user: string) {
  const client = await api.newContext({ baseURL: test.info().project.use.baseURL });
  const reply = await client.post('/api/login', { data: { user, password: `${user}-pw` } });
  expect(reply.status()).toBe(200);
  const { token } = await reply.json();
  await client.dispose();
  return token as string;
}
const as = (token: string) => ({ Authorization: `Bearer ${token}` });
```

**The trap in the comment is real.** While this page was written, the test for "not signed in" received `204` instead of `401`. The app was correct: the test client had kept the cookie from an earlier login. The opposite mistake is worse, because then a broken app looks safe. **For every "not allowed" test, use a clean client, and also show that the allowed case works.**

```bash
npx playwright test                      # safe app: all pass
VULN=idor npx playwright test            # one flaw: its test fails
VULN=all npx playwright test             # every flaw
node app/server.mjs                      # explore it at http://localhost:4300
```

---

## 5. Access Control

The most common serious flaw, and the one that scanners are worst at. There are three kinds:

| Kind | Question | Example |
|---|---|---|
| **Object** | Is this **record** yours? | `/api/orders/2` belongs to Bob |
| **Function** | May your **role** do this? | A user calls `/api/admin/users` |
| **Property** | May you read or change this **field**? | A user sends `"role": "admin"` |

```ts
// file: tests/security.spec.ts (add)
// ---------- access control
test('[idor] a user cannot read another user\'s order', async ({ request }) => {
  const ann = await login('ann');
  expect((await request.get('/api/orders/1', { headers: as(ann) })).status()).toBe(200);   // her own: the test can succeed
  const other = await request.get('/api/orders/2', { headers: as(ann) });
  expect(other.status()).toBe(404);
  expect(await other.text()).not.toContain('bob');
});

// Expected status for each kind of caller. PUBLIC means that no sign-in is needed.
const PUBLIC = 'public', USER = 'user', ADMIN = 'admin';
const MATRIX: Record<string, string> = {
  'post /api/login': PUBLIC, 'post /api/logout': USER, 'get /api/me': USER, 'patch /api/me': USER,
  'get /api/admin/users': ADMIN, 'get /api/orders/{id}': USER, 'post /api/orders': USER, 'get /api/search': PUBLIC,
  'post /api/gift': USER, 'post /api/preview': USER, 'post /api/files': USER, 'get /files/{name}': PUBLIC,
  'get /public/hello.txt': PUBLIC, 'post /api/notes': USER, 'get /notes': PUBLIC, 'get /welcome': PUBLIC,
  'get /go': PUBLIC, 'post /api/webhook': PUBLIC, 'get /oauth/authorize': USER, 'post /oauth/token': PUBLIC,
};

test('[admin] every endpoint follows the access matrix', async ({ request }) => {
  const { paths } = await (await request.get('/openapi.json')).json();
  const endpoints = Object.entries(paths).flatMap(([path, methods]) => Object.keys(methods as object).map(m => `${m} ${path}`));
  expect(endpoints.sort(), 'a new endpoint needs a line in MATRIX').toEqual(Object.keys(MATRIX).sort());

  const tokens = { user: await login('ann'), admin: await login('admin') };
  for (const [endpoint, access] of Object.entries(MATRIX)) {
    if (access === PUBLIC) continue;
    const [method, path] = endpoint.split(' ');
    const call = (headers = {}) => request.fetch(path.replace(/\{\w+\}/, '1'), { method, headers, maxRedirects: 0 });
    expect((await call()).status(), `${endpoint} without sign-in`).toBe(401);
    if (access === ADMIN) {
      expect((await call(as(tokens.user))).status(), `${endpoint} as a normal user`).toBe(403);
      expect((await call(as(tokens.admin))).status(), `${endpoint} as admin`).toBe(200);
    }
  }
});

test('[mass_assignment] a user cannot change their own role', async ({ request }) => {
  const bob = await login('bob');
  await request.patch('/api/me', { headers: as(bob), data: { email: 'new@example.com', role: 'admin' } });
  const me = await (await request.get('/api/me', { headers: as(bob) })).json();
  expect(me).toMatchObject({ email: 'new@example.com', role: 'user' });
});
```

**What to copy into your own project**
- **Two ordinary users.** Many suites have only one, so they cannot find this flaw at all.
- **The access matrix.** It reads the API description and fails when somebody adds an endpoint without deciding who may use it.
- **Check the data too, not only the status.** After a refused change, read the record again and confirm that it did not change.
- `404` hides that the record exists. `403` is also acceptable. Agree on one.

**Also test:** another customer's organisation (tenant) in the same system, ids inside the request body and in lists, exports and downloads, unusual methods (`PUT`, `DELETE`), old API versions, and a user whose role was removed while signed in.

### The same in Java

```java
@Test
void userCannotReadAnotherUsersOrder() {
    String tokenA = auth.loginAs("user-a");
    String orderOfB = orders.createFor("user-b");             // created via API as user B

    given().auth().oauth2(tokenA)
    .when().get("/orders/{id}", orderOfB)
    .then().statusCode(anyOf(is(403), is(404)))
           .body("email", nullValue());                       // and leak no data
}
```

---

## 6. Sign-in, Sessions and Tokens

```ts
// file: tests/security.spec.ts (add)
// ---------- sign-in and session
test('[jwt] forged tokens are refused', async ({ request }) => {
  const [head, payload, signature] = (await login('ann')).split('.');
  const encode = (value: object) => Buffer.from(JSON.stringify(value)).toString('base64url');
  const claims = JSON.parse(Buffer.from(payload, 'base64url').toString());
  const asAdmin = encode({ ...claims, role: 'admin' });
  for (const forged of [`${head}.${asAdmin}.${signature}`, `${encode({ alg: 'none' })}.${asAdmin}.`]) {
    expect((await request.get('/api/admin/users', { headers: as(forged) })).status()).toBe(401);
  }
});

test('[logout] a token stops working after logout', async ({ request }) => {
  const token = await login('ann');
  expect((await request.post('/api/logout', { headers: as(token) })).status()).toBe(204);
  expect((await request.get('/api/me', { headers: as(token) })).status()).toBe(401);
});

test('[enumeration] login does not reveal which users exist', async ({ request }) => {
  const attempt = async (user: string) => {
    const reply = await request.post('/api/login', { data: { user, password: 'wrong' } });
    return [reply.status(), await reply.text()];
  };
  expect(await attempt(`nobody-${randomUUID()}`)).toEqual(await attempt('bob'));
});

test('[brute_force] login is limited after repeated failures', async ({ request }) => {
  const codes = [];
  for (let i = 0; i < 7; i++) {
    codes.push((await request.post('/api/login', { data: { user: 'victim', password: `guess-${i}` } })).status());
  }
  expect(codes.at(-1)).toBe(429);
});

test('[cookie] the session cookie is protected', async ({ request }) => {
  const reply = await request.post('/api/login', { data: { user: 'ann', password: 'ann-pw' } });
  const cookie = reply.headers()['set-cookie'];
  for (const flag of [/HttpOnly/i, /Secure/i, /SameSite=(Lax|Strict)/i]) expect(cookie).toMatch(flag);
});

test('[csrf] another site cannot change data with the cookie', async ({ request }) => {
  const cookie = `sid=${await login('ann')}`;
  const post = (origin: string) => request.post('/api/notes', { headers: { cookie, origin }, data: { text: 'csrf check' } });
  expect((await post(new URL((await request.get('/health')).url()).origin)).status()).toBe(201);
  expect((await post(EVIL)).status()).toBe(403);
});

test('[cors] another site is not allowed to read answers', async ({ request }) => {
  const reply = await request.get('/api/search?q=mug', { headers: { origin: EVIL } });
  expect(reply.headers()['access-control-allow-origin'] ?? 'none').not.toMatch(/evil\.example|\*/);
});
```

### CSRF and CORS are different

| | CSRF | CORS |
|---|---|---|
| **Attack** | Another site makes the user's browser **send** a request with their cookie | Another site **reads** the answer |
| **Protection** | `SameSite` cookies, anti-CSRF token or `Origin` check | The server allows only named sites |
| **Applies when** | The browser adds the sign-in by itself (cookies) | Browser code calls your API |
| **Typical mistake** | Trusting `SameSite` alone | Returning whatever `Origin` was sent, with credentials allowed |

CORS does not stop requests from being sent, and it does nothing against tools outside a browser. It is not access control.

### More checks for sign-in

| Area | Test |
|---|---|
| **JWT** | Expired; `alg: none`; changed claims; made for another audience or issuer; an unknown `kid`; an RS256 token re-signed as HS256 with the public key |
| **Password reset** | Link works once, expires, and belongs to one user; other sessions end; the answer is the same for unknown emails; the link does not use the `Host` header of the request |
| **Password change** | Needs the current password; other sessions end |
| **Session** | A new session id after login (against session fixation); ends after inactivity and after a maximum time |
| **MFA** | The second step cannot be skipped by calling the next page; codes work once and expire; code guessing is limited; recovery codes are single use; removing MFA needs a new sign-in |
| **Account lock** | Attackers must not be able to lock out customers forever; prefer slowing down over locking. The practice app's lock ends after 15 minutes, but an attacker can start it again, so real services also limit by device or address |
| **Timing** | Known and unknown users take about the same time (the app checks a dummy password for this reason) |

```java
@Test
void logoutInvalidatesTheToken() {
    String token = auth.loginAs("user-a");
    given().auth().oauth2(token).post("/logout").then().statusCode(204);
    given().auth().oauth2(token).get("/orders").then().statusCode(401);   // not "still works"
}
```

---

## 7. OAuth and OpenID Connect

OAuth lets an app act for a user without knowing the password. OpenID Connect adds "who is this user".

```mermaid
sequenceDiagram
    participant B as Browser
    participant C as Client app
    participant S as Sign-in server
    C->>C: create secret verifier, challenge = SHA-256(verifier)
    C->>B: go to the sign-in server
    B->>S: authorize (redirect_uri, state, challenge)
    S->>B: redirect to redirect_uri with code and state
    B->>C: code, state
    C->>C: is state the same?
    C->>S: code + verifier
    S->>S: does the verifier match, is the code unused?
    S->>C: tokens
```

**PKCE** is the verifier and challenge pair: a stolen code is useless without the verifier. The current guidance, RFC 9700, says that public clients **must** use PKCE, redirect addresses **must** match exactly (with an exception for `localhost` ports in native apps), the password grant **must not** be used, and the implicit grant **should not** be used.

```ts
// file: tests/security.spec.ts (add)
// ---------- OAuth
const callback = 'https://app.example/callback';
async function authorize(request: APIRequestContext, params: Record<string, string>) {
  const headers = as(await login('ann'));
  return request.get('/oauth/authorize', { headers, maxRedirects: 0, params: { state: 's1', redirect_uri: callback, ...params } });
}

test('[oauth_redirect] codes are sent only to the registered address', async ({ request }) => {
  for (const uri of ['https://app.example.evil.example/callback', `${callback}/../x`, `${callback}?a=b`, EVIL]) {
    const reply = await authorize(request, { redirect_uri: uri, code_challenge: 'x' });
    expect(reply.status(), uri).toBe(400);
  }
});

test('[oauth_pkce] a code needs its verifier and works once', async ({ request }) => {
  const verifier = randomBytes(32).toString('base64url');
  const code_challenge = createHash('sha256').update(verifier).digest('base64url');
  const newCode = async () => {
    const location = new URL((await authorize(request, { code_challenge })).headers().location);
    expect(location.searchParams.get('state')).toBe('s1');
    return location.searchParams.get('code');
  };
  const redeem = async (code: string | null, code_verifier: string) =>
    (await request.post('/oauth/token', { data: { code, code_verifier, redirect_uri: callback } })).status();
  expect(await redeem(await newCode(), 'stolen-code-without-verifier')).toBe(400);
  const code = await newCode();
  expect(await redeem(code, verifier)).toBe(200);
  expect(await redeem(code, verifier)).toBe(400);
  expect((await authorize(request, {})).status()).toBe(400);        // PKCE cannot be left out
});
```

| If you test | Check |
|---|---|
| **A client app** (most teams) | A wrong or missing `state` is refused; the `nonce` in the ID token is checked; signature, issuer, audience and expiry are checked; tokens never appear in URLs, logs or browser storage that scripts can read without a good reason |
| **A sign-in server** | The tests above; scopes cannot grow on refresh; a used refresh token is refused, and its whole family is cancelled |
| **An API** | Tokens for another audience are refused; each scope opens only its own endpoints; an ID token is not accepted as an access token |
| **"Sign in with ..."** | Accounts are joined by the provider's user id, not by an unverified email address |

Do not automate the sign-in pages of Google or Microsoft. Use a test sign-in server, such as Keycloak in a container.

---

## 8. Injection, XSS, SSRF, Uploads and Redirects

The common cause: **data is treated as instructions**, by a database, a browser, a file system or a network client.

```ts
// file: tests/security.spec.ts (add)
// ---------- input
test('[sqli] search text is never run as SQL', async ({ request }) => {
  const search = (q: string) => request.get('/api/search', { params: { q } });
  expect(await (await search('blue')).json()).toEqual(['Blue mug']);
  for (const attack of ["'", "%' OR hidden = 1 --", "' UNION SELECT sql FROM sqlite_master --"]) {
    const reply = await search(attack);
    expect(reply.status(), attack).toBe(200);
    expect(await reply.json(), attack).toEqual([]);
  }
});

const PAYLOAD = '<img src=x onerror="window.hacked = true">';

test('[xss_stored] a note is shown as text, not as HTML', async ({ page, request }) => {
  const text = `${randomUUID()} ${PAYLOAD}`;
  await request.post('/api/notes', { headers: as(await login('ann')), data: { text } });
  await page.goto('/notes');
  await expect(page.getByText(text)).toBeVisible();                 // the full text, tags included
  await expect(page.locator('li img')).toHaveCount(0);              // checks escaping even when CSP blocks the script
});

test('[xss_dom] text from the address is not used as HTML', async ({ page }) => {
  await page.goto(`/welcome#${encodeURIComponent(PAYLOAD)}`);
  await expect(page.locator('#hi')).toHaveText(PAYLOAD);
  await expect(page.locator('#hi img')).toHaveCount(0);
});

test('[ssrf] the server does not fetch internal addresses', async ({ request }) => {
  let visits = 0;
  const canary = http.createServer((_, res) => { visits++; res.end('internal data'); });
  await new Promise<void>(ready => canary.listen(0, '127.0.0.1', ready));
  const { port } = canary.address() as AddressInfo;
  const ann = await login('ann');
  try {
    for (const url of [`http://127.0.0.1:${port}`, `http://localhost:${port}`, `http://2130706433:${port}`,
      `http://[::ffff:127.0.0.1]:${port}`, 'http://169.254.169.254/', 'file:///etc/passwd']) {
      const reply = await request.post('/api/preview', { headers: as(ann), data: { url } });
      expect(reply.status(), url).toBe(400);
    }
    expect(visits, 'the internal server was contacted').toBe(0);    // stronger than the status alone
  } finally { canary.close(); }
});

test('[upload_path] a file name cannot leave the upload folder', async ({ request }) => {
  const png = Buffer.concat([Buffer.from('89504e470d0a1a0a', 'hex'), randomBytes(20)]);
  await request.post('/api/files?name=../public/hello.txt', { headers: as(await login('ann')), data: png });
  expect(await (await request.get('/public/hello.txt')).text()).toBe('original');
});

test('[upload_type] a web page renamed to .png is refused', async ({ request }) => {
  const reply = await request.post('/api/files?name=photo.png', {
    headers: { ...as(await login('ann')), 'content-type': 'image/png' }, data: Buffer.from('<script>1</script>') });
  expect(reply.status()).toBe(415);
});

test('[open_redirect] links cannot leave our site', async ({ request }) => {
  const go = async (next: string) =>
    (await request.get('/go', { params: { next }, maxRedirects: 0 })).headers().location;
  expect(await go('/notes')).toBe('/notes');
  for (const next of [EVIL, '//evil.example', '/\\evil.example', 'javascript:alert(1)']) expect(await go(next), next).toBe('/');
});
```

### Injection

- Test **every** input: query, body, headers, file names, and data that arrives from other systems.
- Check **safe behaviour**: no `500`, no database text in the answer, no extra rows, no changed data.
- **Blind SQL injection** shows no error. Compare an always-true and an always-false condition, or a delay. Use delays only in a test environment.
- Other kinds: operating system commands (`; sleep 5`), templates (`${7*7}`, `{{7*7}}`: does `49` appear?), NoSQL operators (`{"$ne": null}` in place of a password), LDAP, log lines (line breaks), and spreadsheet formulas (`=1+1`) in CSV exports.
- **The repair** is parameters (`?`) instead of joined text. Filtering characters is not a repair.

### Three kinds of XSS

| Kind | Path | How to test |
|---|---|---|
| **Stored** | Saved, then shown to others. Usually the worst | Save with one user, open **every** page that shows it as another user, including admin pages, emails and PDFs |
| **Reflected** | From the request into the page | Payload in each parameter, look at the page |
| **DOM** | Browser code writes the value into HTML. **The server may never see it**, for example after `#` | Needs a real browser. API tests cannot find it |

**Check the page structure, not only whether a script ran.** With a good Content-Security-Policy the script does not run although the escaping is broken. The tests above count the `img` elements, so they notice. Escaping is the repair; the policy is the second line of defence.

### SSRF

The user gives your server an address, and the server can reach places that the user cannot: internal services, or cloud metadata at `169.254.169.254`. Look for webhooks, image import, link previews and PDF creation.

- **Use a canary:** a small server that counts visits. An app can answer `400` and still have made the request.
- Try different spellings of the same address: `2130706433`, `[::ffff:127.0.0.1]`, and a public address that **redirects** to an internal one.
- The practice app looks the name up, checks the result, and then connects, which looks it up **again**. A name whose answer changes in between could pass (DNS rebinding). Real services connect to the checked address, or send all such traffic through a filtering proxy.

### Uploads

| Test | Expect |
|---|---|
| Name with `../` or an absolute path | The server chooses its own name |
| Wrong content with the right extension or `Content-Type` | Refused after looking at the content |
| SVG or HTML | Refused, or served as a download from another domain (SVG can contain scripts) |
| Very large file, very many files | `413`, limits per user |
| ZIP that unpacks to a huge size, or has `../` inside | Limits while unpacking |
| Another user's file address | `404`. The practice app makes files public, which is a decision to question |
| EICAR test file | Malware scanner reacts. EICAR is a harmless standard test text |

### Hostile input in Java

```java
@ParameterizedTest
@ValueSource(strings = {"' OR '1'='1", "\"; DROP TABLE users;--", "<script>alert(1)</script>",
                        "${7*7}", "../../etc/passwd"})
void searchHandlesHostileInput(String payload) {
    given().queryParam("q", payload)
    .when().get("/search")
    .then().statusCode(anyOf(is(200), is(400)))                          // never 500
           .body(not(containsString("SQLException")))                    // no database text
           .body(not(containsString("<script>alert(1)</script>")));      // not returned as HTML
}
```

---

## 9. Business Abuse

Each request is valid. The **use** is not. No scanner finds these, because it does not know your rules.

```ts
// file: tests/security.spec.ts (add)
// ---------- business rules
test('[race] a gift code works once, even with ten requests at once', async ({ request }) => {
  const headers = as(await login('ann')), code = randomUUID();
  const replies = await Promise.all(Array.from({ length: 10 }, () => request.post('/api/gift', { headers, data: { code } })));
  expect(replies.filter(r => r.status() === 200)).toHaveLength(1);
});

test('[price] the server decides the price', async ({ request }) => {
  const headers = as(await login('ann'));
  const buy = (extra: object) => request.post('/api/orders', { headers, data: { product: 'Blue mug', quantity: 2, ...extra } });
  expect((await (await buy({ price: 1 })).json()).total).toBe(1800);
  for (const quantity of [-1, 0, 0.5, '2']) expect((await buy({ quantity })).status(), `${quantity}`).toBe(400);
});

test('[webhook] only signed and recent payment messages are accepted', async ({ request }) => {
  const send = (secret: string, age: number) => {
    const body = JSON.stringify({ paid: true }), time = String(Math.floor(Date.now() / 1000) - age);
    const signature = createHmac('sha256', secret).update(`${time}.${body}`).digest('hex');
    return request.post('/api/webhook', { headers: { 'x-timestamp': time, 'x-signature': signature }, data: Buffer.from(body) });
  };
  expect((await send('test-only', 0)).status()).toBe(200);
  expect((await send('wrong-key', 0)).status()).toBe(401);
  expect((await send('test-only', 3600)).status()).toBe(401);       // an old message, sent again
});
```

| Pattern | Test |
|---|---|
| **Race** | Send the same request 10 times **at once**. One after another proves nothing. Repeat the test: a race does not appear every time |
| **Trusting the client** | Change price, currency, discount, user id or status in the request |
| **Skipping steps** | Confirm without paying; use an old checkout |
| **Limits** | Negative, zero, fraction, very large, and many small requests that pass a limit together |
| **Replay** | Send an old, valid message again |
| **Automation** | Sign-up, voucher and booking flows at machine speed |

**To find them,** ask for each step of a flow: what if it happens twice, never, in another order, at the same time, or by somebody else? More examples per industry: [SDET_Domain_Playbook.md](SDET_Domain_Playbook.md).

---

## 10. Headers and Error Handling

```ts
// file: tests/security.spec.ts (add)
// ---------- configuration
test('[headers] pages have protective headers', async ({ request }) => {
  const headers = (await request.get('/notes')).headers();
  expect(headers['content-security-policy']).toContain("frame-ancestors 'none'");
  expect(headers['content-security-policy']).not.toContain('unsafe-inline');
  expect(headers['x-content-type-options']).toBe('nosniff');
});

test('[errors] a broken request gives a clean error', async ({ request }) => {
  const reply = await request.post('/api/login', { headers: { 'content-type': 'application/json' }, data: Buffer.from('{broken') });
  expect(reply.status()).toBe(400);
  expect(await reply.text()).not.toMatch(/ at |node:|server\.mjs/);
});
```

| Header | Purpose |
|---|---|
| `Content-Security-Policy` | Limits scripts and other sources. Avoid `unsafe-inline`; use a nonce |
| `Strict-Transport-Security` | Always HTTPS. Only useful on HTTPS, so the practice app does not send it |
| `X-Content-Type-Options: nosniff` | The browser does not guess the file type |
| `frame-ancestors` in CSP, or `X-Frame-Options` | Other sites cannot put your page in a frame (clickjacking) |
| `Referrer-Policy` | Limits what other sites learn from your URLs |
| `Permissions-Policy` | Turns off camera, location and other features |
| `Cache-Control: no-store` | Personal pages are not kept in caches |

**Errors:** break each dependency in a test environment and look at the answer. The important question for A10 is what happens to a **permission check** when its service is down. It must refuse, not allow.

---

## 11. Prove That Your Security Tests Work

"All security tests are green" can mean safe, or it can mean that the tests check nothing. This script switches on one flaw at a time and expects exactly its test to fail.

```javascript
// file: prove.mjs
// Switches on one flaw at a time and checks that its own test notices.
import { execFile } from 'node:child_process';
import fs from 'node:fs';

const names = Object.keys(JSON.parse(fs.readFileSync('app/flaws.json')));
const run = (name, port) => new Promise(done => execFile('npx',
  ['playwright', 'test', '--grep', `\\[${name}\\]`, `--output=work/${name}`],
  { env: { ...process.env, VULN: name, PORT: String(port) } }, (error, stdout) => done({ failed: !!error, stdout })));

const missed = [], queue = names.map((name, i) => [name, 4400 + i]);
await Promise.all(Array.from({ length: 3 }, async () => {
  for (let next; (next = queue.shift());) {
    const { failed, stdout } = await run(...next);
    const caught = failed && /1 failed/.test(stdout) && /expect\(/.test(stdout);     // a crash does not count
    console.log(caught ? 'caught' : 'MISSED', next[0]);
    if (!caught) missed.push(next[0]);
  }
}));
console.log(missed.length ? `Tests that need work: ${missed.join(', ')}` : `All ${names.length} flaws are caught`);
process.exit(missed.length ? 1 : 0);
```

```text
caught idor
caught admin
...
All 24 flaws are caught
```

**In your own project** there is no `VULN` switch. Remove one check on a branch (for example the owner check) and run the suite. If it stays green, you have found a missing test. Mutation testing tools do this automatically for code with unit tests.

---

## 12. Manual Testing with a Proxy

A proxy such as **Burp Suite** or **ZAP** sits between your browser and the app. You see every request, change it, and send it again. The free Burp Community Edition is enough for this exercise.

| Burp | ZAP | Purpose |
|---|---|---|
| Proxy, HTTP history | History | See every request |
| Repeater | Requester | Change one request and send it again |
| Intruder (slow in the free edition) | Fuzzer | Send many variations |
| Comparer | Compare two responses | Find small differences |
| Decoder | Encoder | Base64, URL and other formats |

**A 45-minute session with the practice app**

1. Start it: `VULN=all node app/server.mjs`. Open the browser that comes with Burp or ZAP, so your normal browser is not changed.
2. Sign in from Repeater or Requester with `POST /api/login` and `{"user":"ann","password":"ann-pw"}`. Copy the token.
3. Send `GET /api/orders/1` with `Authorization: Bearer <token>`. Change `1` to `2`. **You read Bob's order.**
4. Restart with `VULN=mass_assignment` and sign in. `/api/admin/users` gives `403`. Send `PATCH /api/me` with `{"role":"admin"}`, sign in again, and call it again: now `200`. (With `VULN=all` anybody can call it, so the step would prove nothing.) Then go back to `VULN=all` and sign in again.
5. Send `GET /api/search?q='` and read the error. Then try `%25'+OR+hidden=1+--` (`%25` is an encoded `%`, `+` a space).
6. Save a note that contains `<img src=x onerror=alert(1)>` and open `/notes`.
7. Decode the token (three parts, base64url). Change a claim and send it.
8. Restart **without** `VULN` and repeat. Note how each answer changes.
9. **Turn each finding into an automated test.** That is the step that makes you an SDET and not only a tester.

**In a real session** also keep notes: time, account, request, answer. Use test accounts, and do not run Intruder or an active scan without agreement.

For more practice: **OWASP Juice Shop** (a full vulnerable shop) and PortSwigger's free **Web Security Academy**.

---

## 13. Scanners: What They Find and Miss

### 13.1 Real results on the practice app

| Tool | Found on the version with all 24 flaws |
|---|---|
| **Our 24 tests** | **All 24** |
| **ZAP**, active scan, signed in, default rules, about 4 minutes | **3:** open redirect, missing headers, error details |
| **Semgrep**, `p/default`, `p/javascript` and `p/nodejs` rules | **No direct hit.** 3 hints: two at the page with the DOM XSS, and one false alarm. The `p/owasp-top-ten` rules reported nothing |
| **gitleaks** | Not its job: it finds secrets in the history |
| **Trivy** | Not its job: it finds known vulnerable libraries, and there were none |

ZAP missed the SQL injection, although one `'` in the search gives a database error. It also missed every access control and business flaw. On the safe version, it reported nothing above "medium", and that one was correct: the practice app has no HTTPS.

This is one small app with default settings, not a ranking of tools.

**Lessons**
- **A clean scan is not a safe app.** It means that this tool, with these settings, found nothing.
- **Scanners do not know your rules**, so access control and business abuse stay your job.
- **SAST depends on known frameworks.** The same tool finds much more in an Express or Spring application than in hand-written code.
- Vulnerable patterns that need several steps, another user or a browser are easy to miss.

### 13.2 DAST with ZAP, signed in

An active scan attacks: it changes data, sends many requests, and makes the server contact strange addresses. So the target and the scanner share a network **without internet access**.

```yaml
# file: compose.yaml
# The scanner and the target share a network without internet access.
services:
  target:
    image: node:22-slim
    working_dir: /work
    command: node app/server.mjs
    environment: { VULN: "${VULN:-}", HOST: 0.0.0.0 }
    volumes: ["./app:/work/app:ro"]
    networks: [closed]
    healthcheck:
      test: node -e "fetch('http://localhost:4300/health').catch(() => process.exit(1))"
      interval: 1s
      retries: 20
  zap:
    image: ghcr.io/zaproxy/zaproxy:stable
    network_mode: "service:target"
    environment: { ZAP_AUTH_HEADER_VALUE: "Bearer ${ZAP_TOKEN:-}" }     # sent with every request
    volumes: ["./security:/zap/wrk"]
    command: zap.sh -cmd -autorun /zap/wrk/zap.yaml
    profiles: [scan]
networks:
  closed: { internal: true }
```

```yaml
# file: security/zap.yaml
env:
  contexts:
    - name: practice
      urls: ["http://localhost:4300"]
      includePaths: ["http://localhost:4300/.*"]
      excludePaths: [".*/api/logout.*"]                  # or the scan signs itself out
  parameters: { failOnError: true, failOnWarning: true, progressToStdout: true }
jobs:
  - type: openapi
    parameters: { apiUrl: "http://localhost:4300/openapi.json" }
  - type: requestor                                      # if the token does not work, this warning stops the plan
    requests:
      - { url: "http://localhost:4300/api/me", method: GET, responseCode: 200 }
  - type: alertFilter                                    # known and accepted, with a reason
    alertFilters:
      - { ruleId: 10106, newRisk: "Info" }               # "HTTP Only Site": the practice app has no HTTPS
  - type: passiveScan-wait
    parameters: { maxDuration: 1 }
  - type: activeScan
    parameters: { maxScanDurationInMins: 5 }
  - type: report
    parameters: { template: traditional-json, reportDir: /zap/wrk, reportFile: zap-report }
  - type: exitStatus
    parameters: { errorLevel: High, warnLevel: Medium }
```

`scan.sh`:

```sh
#!/bin/sh
# Usage: VULN=all ./scan.sh
docker compose up -d --force-recreate --wait target || exit 1
export ZAP_TOKEN=$(docker compose exec -T target node -e "
  fetch('http://localhost:4300/api/login', { method: 'POST', body: JSON.stringify({ user: 'ann', password: 'ann-pw' }) })
    .then(r => r.json()).then(j => console.log(j.token))")
docker compose run --rm zap; code=$?
docker compose down
exit $code
```

```bash
chmod +x scan.sh && chmod 777 security      # the scanner writes its report there
VULN=all ./scan.sh                          # about four minutes
```

**The most common DAST mistake is scanning only the login page.** It happened here too: in the first run, the token did not reach ZAP. The scan ran to the end and wrote a normal report, with one line of warning in the log. Now `requestor` checks a page that needs sign-in, and `failOnWarning` stops the plan. **Always make the scan prove that it is signed in.**

For a quick look at a deployed test environment, the baseline scan only reads and does not attack:

```bash
docker run --rm -v "$PWD:/zap/wrk" ghcr.io/zaproxy/zaproxy:stable \
  zap-baseline.py -t https://test.example.com -r zap-report.html
```

### 13.3 Code, secrets and dependencies

```bash
docker run --rm -v "$PWD:/src" semgrep/semgrep semgrep scan --metrics=off --error \
  --config p/default --config p/owasp-top-ten /src
docker run --rm -v "$PWD:/repo" ghcr.io/gitleaks/gitleaks:v8.30.1 git --redact /repo
npm audit --audit-level=high
docker run --rm -v "$PWD:/src" ghcr.io/aquasecurity/trivy:0.77.0 fs --scanners vuln --severity HIGH,CRITICAL --exit-code 1 /src
```

- **A secret that was deleted in a later commit is still leaked.** gitleaks reads the whole history. Tested here: two keys were added and then removed, and it reported both. **Cancel the key first**; cleaning the history comes second.
- **Not every vulnerable library is a risk for you.** Is the vulnerable function called? Can outside input reach it? Update anyway when it is easy.
- **Write your own Semgrep rule** after a real defect, so that the pattern cannot come back.
- **SBOM:** a list of everything inside your build. When the next big vulnerability appears, it answers "are we affected?" in minutes. Trivy can write one with `--format cyclonedx`.

---

## 14. Security in the Pipeline

| Stage | Checks | Blocks when |
|---|---|---|
| **Before commit** | Secret scan | Any secret |
| **Pull request** | Security tests, access matrix, SAST, dependencies | A test fails, or a **new** high finding |
| **Build** | Image and infrastructure scan, SBOM, signed build | New critical with a fix available |
| **Test environment** | Header checks, ZAP baseline | New medium or higher |
| **Nightly** | Signed-in active scan, fuzzing, new vulnerabilities in old builds | Creates a ticket |
| **Production** | Alerts on strange sign-ins, regular penetration tests | People react |

```yaml
# file: .github/workflows/security.yml
name: security
on:
  pull_request:
  schedule:
    - cron: "0 2 * * *"
permissions:
  contents: read
jobs:
  tests:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1      # v7.0.1
        with: { persist-credentials: false }
      - uses: actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce    # v7.2.0
        with: { node-version: 22 }
      - run: npm ci && npx playwright install --with-deps chromium
      - run: npx playwright test
      - run: node prove.mjs
  scans:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1      # v7.0.1
        with: { fetch-depth: 0, persist-credentials: false }                 # whole history, for the secret scan
      - run: docker run --rm -v "$PWD:/repo" ghcr.io/gitleaks/gitleaks:v8.30.1 git --redact /repo
      - if: ${{ !cancelled() }}
        run: npm audit --audit-level=high
      - if: ${{ !cancelled() && github.event_name == 'pull_request' }}       # only findings that this pull request adds
        env: { BASE: "${{ github.event.pull_request.base.sha }}" }
        run: >
          docker run --rm -v "$PWD:/src" -w /src
          -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/src
          semgrep/semgrep:1.189.0 semgrep scan --metrics=off --error --baseline-commit "$BASE"
          --config p/default --config p/javascript --config p/nodejs .
  active-scan:
    if: github.event_name == 'schedule'
    runs-on: ubuntu-latest
    timeout-minutes: 20
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1      # v7.0.1
        with: { persist-credentials: false }
      - run: chmod 777 security && ./scan.sh
      - if: ${{ !cancelled() }}
        uses: actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9   # v7.0.2
        with: { name: zap-report, path: security/zap-report.json, retention-days: 14 }
```

**Why `--baseline-commit`:** these rules report 3 old hints on the practice app ([section 13.1](#131-real-results-on-the-practice-app)). Without a baseline, every pull request would fail because of them.

**Your pipeline is a target as well.** In March 2026, attackers moved nearly all version tags of the popular `trivy-action`, a security scanner, to harmful code that stole secrets from builds. Projects that used a tag such as `@0.33.0` ran it. (The tags that start with `v`, such as `v0.33.0`, are clean replacements made afterwards.) Projects that had pinned a safe **commit hash** did not.

- Pin actions to a full commit hash, and let a bot such as Dependabot propose updates.
- Give each job the smallest `permissions`, and no secrets that it does not need.
- Do not run code from unknown forks in a job with secrets. Be careful with `pull_request_target`.
- Never put text from a pull request title or branch name directly into a `run:` script.

---

## 15. GraphQL, WebSocket and gRPC

| Protocol | Special risks | Tests |
|---|---|---|
| **GraphQL** | One address for everything, so checks per URL do not help | Permission for **each field and nested object** (`order { customer { email } }`); very deep and very wide queries; 1,000 aliases of `login` in one request, which can pass a limit that counts requests; introspection and field suggestions according to your policy; errors without details |
| **WebSocket** | Browsers do not apply CORS to it | Wrong `Origin` is refused; no connection without sign-in; permission for **each message**, not only at connection; the connection ends after logout or token expiry; message size and speed limits |
| **gRPC** | Often thought to be "internal, so safe" | TLS and caller identity; permission for each method; server reflection according to your policy; message size limits; deadlines |

---

## 16. Cloud, Containers and Infrastructure

| Area | Check | Tool |
|---|---|---|
| **Storage** | No public buckets; signed links expire and open one file only | Checkov, cloud policy checks, an API test |
| **Access rights** | No `*` rights; the test role **cannot** do forbidden things | Policy simulator, a negative test |
| **Network** | Databases and admin pages are not reachable from the internet | A connection test from outside |
| **Containers** | Not running as root, small base image, no secrets in layers, read-only file system | Trivy, Hadolint |
| **Kubernetes** | No privileged pods, network rules, limits, secrets encrypted | Checkov, kube-bench |
| **Secrets** | Come from a vault, are changed regularly, and the app survives the change | Rotation test |
| **Domains** | No DNS entry for a deleted service (somebody else could claim it) | DNS inventory |

```bash
docker run --rm -v "$PWD:/src" ghcr.io/aquasecurity/trivy:0.77.0 config --severity HIGH,CRITICAL /src
```

Test the settings files in the pull request, and check the real environment every day. People change things by hand.

---

## 17. Mobile App Security

**The app runs on the attacker's device.** Everything inside it can be read or changed. So the most important mobile security tests are API tests: repeat sections 5 to 9 against the API that the app uses.

| MASVS group | Test | How |
|---|---|---|
| **Storage** | No tokens or personal data in plain files, logs, backups, screenshots or the clipboard | Use the app, then read its files on an emulator |
| **Crypto** | Keys live in Android Keystore or iOS Keychain; none in the code | Unpack the app (`apktool`, `jadx`) and search |
| **Auth** | Fingerprint check is tied to a key, not just yes or no; the server decides about permissions | Change the result on a rooted test device |
| **Network** | HTTPS only; wrong certificates are refused; certificate pinning if your risk needs it | Put a proxy in between. The connection should fail with an untrusted certificate |
| **Platform** | Deep links and exported screens cannot skip sign-in; web views do not open any address | `adb shell am start -d "shop://orders/2"` |
| **Code** | Old app versions can be forced to update; dependencies are scanned | API test with an old version number |
| **Resilience** | Reaction to rooted devices and changed apps, for high-risk apps such as banking | Specialist work. It slows attackers but does not stop them |
| **Privacy** | Only needed permissions; the store description matches real data use | Record the network traffic |

**MobSF** is a free scanner for app files and a good first step. For functional mobile testing, see [SDET_Automation_Reference.md section 3.6](SDET_Automation_Reference.md#36-mobile-testing-with-appium).

---

## 18. Worked Example: A Payments API

*Interview prompt: "Design the security testing for a REST API that handles payments, from commit to production."*

**1. Start from threats and duties.** List what is valuable (card data, balances, personal data), who acts (customer, merchant, support, partner, attacker) and which rules apply (PCI DSS, data protection, contracts). Run a STRIDE session ([section 3](#3-threat-modeling-for-test-design)).

**2. Reduce the scope.** The safest card data is data that you never have. With the provider's hosted fields or tokens, card numbers never reach your servers. Tests use the provider's test cards. Check that nothing that looks like a card number (13 to 19 digits with a valid check digit) appears in answers, logs or test reports.

**3. Put checks at every stage,** as in [section 14](#14-security-in-the-pipeline).

**4. Add tests for payments**
- **Idempotency:** the same key twice, also at the same time, gives one charge.
- **Tampering:** amount and currency cannot change between "create" and "capture".
- **Webhooks:** a wrong signature or an old message is refused.
- **Permission:** one merchant cannot see or refund another's payments. Refunds cannot be higher than the payment. Refund and capture are separate rights.
- **Audit:** every change of state is recorded, and a refused attempt raises an alert.

**5. Keep evidence.** PCI DSS expects regular scans and penetration tests. Check the current version and ask your assessor. Keep reports, repairs and retests.

**6. Measure:** time to repair by severity, age of open findings, share of endpoints in the access matrix, and security defects found in production. See [Quality Leadership 2](SDET_Quality_Leadership.md#2-quality-metrics).

---

## 19. Triage and Reporting

### A scan reports 300 findings

1. **Group them.** 300 results are often 30 problems that repeat.
2. **Classify each group:** real, false alarm, or real but not reachable here.
3. **Order by risk, not by the tool's label.** Can it be used from the internet? Without signing in? What data or action does it open? A "medium" on the payment page can be more urgent than a "high" in an internal tool.
4. **Decide for each group:** repair now, plan with owner and date, accept in writing with an end date, or suppress **with a reason**.
5. **Block only new findings** at an agreed level. A gate that fails because of old problems gets switched off.
6. **Scan again** after the repair, and add a test.

### Report a vulnerability

```text
Title:      A signed-in user can read any order by changing the id
Impact:     Names and totals of all customers can be read. About 40,000 orders.
Severity:   High. Any account, from the internet, no special tools. CVSS score if your company uses it.
Where:      GET /api/orders/{id}, version 2.14, test environment
Steps:      1. Sign in as ann. 2. GET /api/orders/1 (hers) gives 200.
            3. GET /api/orders/2 (Bob's) gives 200. Expected: 404.
Evidence:   Request and response, without the token and with personal data hidden
Repair:     Compare the owner with the signed-in user. Check the other endpoints with ids.
Test:       [idor] in tests/security.spec.ts
```

- **Use a private channel**, not the open bug list.
- **Stop when you have proof.** Do not read more data than you need.
- After the repair, ask: **where else does this pattern exist, and why did no test find it?**

---

## 20. Security of the Test Framework

- Keep passwords and tokens **out of the repository**. Use the secret store of your CI system and hide them in logs ([Automation Reference 7.6](SDET_Automation_Reference.md#76-environments-configuration-and-secrets)).
- Test accounts get the smallest rights and do not exist in production.
- **Reports, screenshots, traces and HAR files can contain tokens and personal data.** Limit who can open them, and delete them after a fixed time.
- Test-only shortcuts, such as a login without a password, must not exist in the production build. **Write a test for that.**
- Test libraries are also dependencies. Scan and pin them.

---

## 21. Choosing a Technique: When to Use, and Limits

| Technique | Use when | Avoid or delay when | Main limit |
|---|---|---|---|
| **Security-focused functional tests** | Always. Start with access control | | Find only what you thought of |
| **Threat modeling** | New feature, new input, new partner | Tiny changes without new data or roles | Depends on who is in the room |
| **SAST** | On every pull request | You cannot look at the results; tune the rules first | False alarms; does not know your rules |
| **SCA** | Always; cheap and quick | | Says "vulnerable", not "reachable" |
| **Secret scanning** | Always, also on the history | | Unusual formats are missed |
| **DAST, passive** | Every deployment to a test environment | | Shallow |
| **DAST, active** | Every night, signed in, on a disposable environment | **Production**, shared environments, or real partner systems | Slow; weak on permissions, logic and modern browser apps |
| **Fuzzing** | Parsers, file formats, APIs with a good description | No clear sign of failure | Finds crashes better than logic errors |
| **Manual proxy session** | New or risky features | As the only check | Not repeatable until you automate it |
| **Penetration test** | Before a big release, every year, when a rule requires it | Basic checks are still missing: you would pay experts to find simple things | A picture of one moment |
| **Bug bounty** | Mature product with people who can answer quickly | You cannot repair quickly | Many weak reports |

**If you can do only three things:** two-user access tests with a matrix, dependency and secret scanning, and one threat modeling hour for each new feature.

---

## 22. Learning Plan

| Week | Do | Finished when |
|---|---|---|
| **1** | Run the practice project. Read each `bad(...)` line and its repair | You can explain all 24 flaws |
| **2** | The proxy session from section 12, then five Juice Shop challenges | You find a flaw without reading its test |
| **3** | At work: two test users, an access matrix, header tests | They run on every pull request |
| **4** | Dependency and secret scanning; one threat modeling session | Findings have owners, and new tests come from the session |
| **Later** | Signed-in nightly ZAP scan; ASVS items as acceptance criteria | A security defect fails a build before release |

**Portfolio idea:** add a 25th flaw with its repair and its test, and explain which scanners notice it.

---

## 23. Interview Questions with Answers

### Q1. How would you add security testing to a CI/CD pipeline?
In layers. Secret and dependency scans and permission tests on each pull request, image scan at build, headers and a passive scan on the test environment, a signed-in active scan at night, and alerts in production. Only new findings above an agreed level block. I start with the permission tests, because they find the most serious problems.

### Q2. What is the difference between SAST and DAST?
SAST reads the code: early, exact line, many false alarms, and it does not see the configuration. DAST attacks the running app: real behaviour, later, no code line, and only pages that it reaches. Neither knows the business rules.

### Q3. What is IDOR, and how do you test it at scale?
Reading or changing someone else's record by changing an id. I create data as user B and request it as user A, for each method, and I check that nothing leaks or changes. For scale, I use an access matrix that fails when a new endpoint has no entry.

### Q4. A scan reports 300 findings. What do you do?
Group, remove false alarms with a written reason, order by real risk, give each group an owner and a date, and block only new findings from then on ([section 19](#19-triage-and-reporting)).

### Q5. The security scan is green. Is the product safe?
No. I ask whether the scan was signed in, which pages it reached, and what it cannot find: permissions, business abuse and logic. In a practice app with 24 flaws, a signed-in active scan found only a few of them.

### Q6. How do you test for XSS when the site has a strong Content-Security-Policy?
I check that the text is escaped by looking at the page structure, not only whether a script ran. The policy can hide a broken escape today and be loosened tomorrow. DOM XSS needs a real browser.

### Q7. How do you test JWT handling?
Expired, changed claims, `alg: none`, wrong audience and issuer, wrong key, and use after logout. I also check that the server reads the user's current role for important actions, because the token can be older than a role change.

### Q8. CSRF and CORS: what is the difference?
CSRF makes the user's browser send a request. CORS decides whether another site may read the answer. A strict CORS policy does not stop CSRF.

### Q9. How do you find business logic flaws?
I take each step of a flow and ask what happens twice, never, in another order, at the same time, or by another user. For races, I send parallel requests and check the final state.

### Q10. You find a serious flaw on Friday evening. What do you do?
Stop when I have proof, save the evidence safely, and call the agreed security contact, not an open channel. I help to judge whether it was already used and whether the function can be switched off. After the repair, I add a test and look for the same pattern elsewhere.

### Practice prompts (answer aloud)
1. Plan the security tests for a "forgot password" feature.
2. Your team has one test user and 200 API tests. What do you change first?
3. A developer says "it is internal, so it does not need permissions". What do you answer?

---

## Sources

- [OWASP Top 10: 2025](https://owasp.org/Top10/2025/), [API Security Top 10: 2023](https://owasp.org/API-Security/editions/2023/en/0x11-t10/), [ASVS](https://github.com/OWASP/ASVS), [Web Security Testing Guide](https://owasp.org/www-project-web-security-testing-guide/), [MASVS](https://mas.owasp.org/MASVS/)
- [RFC 9700: OAuth 2.0 security best practice](https://www.rfc-editor.org/rfc/rfc9700.html)
- [ZAP Automation Framework](https://www.zaproxy.org/docs/desktop/addons/automation-framework/), [gitleaks](https://github.com/gitleaks/gitleaks), [Semgrep](https://semgrep.dev/docs/), [Trivy](https://github.com/aquasecurity/trivy)
- [Advisory for the 2026 Trivy attack](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23) and [Aqua's description](https://www.aquasec.com/blog/trivy-supply-chain-attack-what-you-need-to-know/)
- Practice: [OWASP Juice Shop](https://github.com/juice-shop/juice-shop), [Web Security Academy](https://portswigger.net/web-security)

**What was run:** the practice app, its 24 tests, `prove.mjs`, ZAP on both versions, Semgrep, gitleaks and the Trivy dependency scan. **Not run:** the GitHub workflow, the Java samples, the proxy session in Burp or ZAP, the mobile and cloud checks, and the `trivy config` command.
