/**
 * Admin dashboard for the owner. Paste into the same Apps Script project as Code.gs.
 *
 * Login: a six-digit code is emailed to the account that owns this script (Session.getEffectiveUser).
 * The code lasts 10 minutes and can be requested once a minute. A correct code starts a session
 * that lasts seven days, checked on every data call. The browser keeps the session token in
 * localStorage; the server keeps only its SHA-256 hash and expiry in the script properties
 * (key "sess_<hash>"), so the token itself never appears in the project settings. Signing out
 * deletes the session on the server.
 *
 * Data: the daily job writes the admin summary to the private repository market-hub-private. The page
 * reads it with a read-only token kept in the script properties (ADMIN_READ_TOKEN), never in the public repository.
 *
 * Functions called from the page (google.script.run) must not end in an underscore, or the page
 * cannot call them, so these names are public on purpose and each one checks the session.
 */

const ADMIN_FILE = 'market-hub-admin.json';   // legacy Drive file, no longer read by the dashboard
const ADMIN_REPO = 'ramghatagedb1101-NSEFO/market-hub-private';
const ADMIN_PATH = 'admin.json';
const ADMIN_SESSION_DAYS = 7;          // owner's choice, 9 Oct 2026 (was six hours, CacheService's cap)
const ADMIN_CODE_SECONDS = 600;        // ten minutes
const ADMIN_MAX_TRIES = 5;
// Phone app data: the files the daily jobs keep in the private repo's site/ folder (hub/site_data.py).
const APP_DIR = 'site';
const APP_FILES = ['feed', 'brief', 'context', 'stocks', 'match', 'multibagger', 'backtest_multibagger', 'shortlist', 'digest', 'insights',
                   'algo', 'today'];   // algo: the IBKR paper trading summary (trader/summary.py, 14 Nov 2026); today: the day's card
                                // (hub/market_events.py via hub/insights.py, 4 Dec 2026)

/**
 * Sessions live in the script properties, not CacheService: CacheService caps any entry at six hours,
 * which forced a new emailed code at least that often. Each session is stored under the SHA-256 of its
 * token with its expiry time; expired ones are swept whenever a new session starts.
 */
function sessionKey_(token) { return 'sess_' + sha256Hex_(String(token)); }

function sessionCreate_() {
  const props = PropertiesService.getScriptProperties();
  const now = Date.now();
  const all = props.getProperties();
  Object.keys(all).forEach(function (k) {
    if (k.indexOf('sess_') === 0 && !(Number(all[k]) > now)) props.deleteProperty(k);
  });
  const token = Utilities.getUuid() + Utilities.getUuid();
  props.setProperty(sessionKey_(token), String(now + ADMIN_SESSION_DAYS * 86400000));
  return token;
}

function sessionValid_(token) {
  if (!token) return false;
  // 13 Oct 2026: the dashboard now calls every 10 s; a valid session is remembered for 60 s to spare property reads.
  const cache = CacheService.getScriptCache(), ck = 'sv_' + sessionKey_(token);
  if (cache.get(ck)) return true;
  const props = PropertiesService.getScriptProperties();
  const key = sessionKey_(token);
  const exp = Number(props.getProperty(key) || 0);
  if (exp > Date.now()) { cache.put(ck, '1', 60); return true; }
  if (exp) props.deleteProperty(key);
  return false;
}

/** Ends a session on the server (the dashboard's and the phone app's Sign out). Always succeeds. */
function adminLogout(token) {
  if (token) PropertiesService.getScriptProperties().deleteProperty(sessionKey_(token));
  return { ok: true };
}

// The page itself lives in AdminPage.html (a real HTML file in the same Apps Script project), not
// in a template literal here: a stray ' inside the old ADMIN_HTML string broke every button on 9 Oct.
function adminPage() {
  return HtmlService.createHtmlOutputFromFile('AdminPage')
    .setTitle('Market Hub · Research')
    .addMetaTag('viewport', 'width=device-width,initial-scale=1');
}

function adminRequestCode() {
  const cache = CacheService.getScriptCache();
  if (cache.get('admin_rate')) return { error: 'Wait a minute before asking for another code.' };
  const code = String(Math.floor(100000 + Math.random() * 900000));
  cache.put('admin_code', code, ADMIN_CODE_SECONDS);
  cache.remove('admin_tries');
  cache.put('admin_rate', '1', 60);
  const to = Session.getEffectiveUser().getEmail();
  MailApp.sendEmail(to, 'Market Hub admin code',
    'Your Market Hub admin code is ' + code + '. It expires in 10 minutes. If you did not ask for it, ignore this email.');
  return { sent: true };
}

function adminVerify(code) {
  const cache = CacheService.getScriptCache();
  const stored = cache.get('admin_code');
  if (!stored || String(code || '').trim() !== stored) {
    // Five wrong tries cancel the code, so it cannot be guessed (the dashboard and the phone app both
    // reach this from the public web address).
    if (stored) {
      const tries = Number(cache.get('admin_tries') || 0) + 1;
      if (tries >= ADMIN_MAX_TRIES) {
        cache.removeAll(['admin_code', 'admin_tries']);
        return { ok: false, error: 'Too many wrong codes. Ask for a new one.' };
      }
      cache.put('admin_tries', String(tries), ADMIN_CODE_SECONDS);
    }
    return { ok: false, error: 'Code not recognised.' };
  }
  cache.removeAll(['admin_code', 'admin_tries']);
  return { ok: true, token: sessionCreate_() };
}

function adminData(token) {
  if (!sessionValid_(token)) return { error: 'session_expired' };
  const readToken = PropertiesService.getScriptProperties().getProperty('ADMIN_READ_TOKEN') || '';
  if (!readToken) return { error: 'ADMIN_READ_TOKEN is not set in the script properties.' };
  const res = UrlFetchApp.fetch(
    'https://api.github.com/repos/' + ADMIN_REPO + '/contents/' + ADMIN_PATH,
    { muteHttpExceptions: true, headers: { Authorization: 'Bearer ' + readToken, Accept: 'application/vnd.github.raw' } });
  if (res.getResponseCode() === 404) return { error: 'No data yet.' };
  if (res.getResponseCode() !== 200) return { error: 'Could not load the data (' + res.getResponseCode() + ').' };
  return JSON.parse(res.getContentText());
}

/** Called by the daily job through doPost. Checks the relay key first, then replaces the private file. */
function publishAdmin_(key, body) {
  const relayKey = PropertiesService.getScriptProperties().getProperty('RELAY_KEY') || '';
  if (!relayKey || key !== relayKey) return { error: 'forbidden' };
  saveAdminFile_(body);
  return { ok: true };
}

function saveAdminFile_(body) {
  const files = DriveApp.getFilesByName(ADMIN_FILE);
  if (files.hasNext()) {
    files.next().setContent(body);
  } else {
    DriveApp.createFile(ADMIN_FILE, body, MimeType.PLAIN_TEXT);
  }
  return true;
}

/**
 * Called by the stock-library batch (hub/library.py, hub/alerts.py) through doPost when it finds a
 * stock newly worth a "discovery" alert: thin mutual-fund ownership (mf_discovery_tier 1 or 2)
 * alongside strong library/multi-bagger fundamentals. Body is JSON: {findings: [{symbol, tier, met,
 * testable, data_quality_pct, mb_score}]}. One email per call, however many findings it carries.
 */
function sendDiscoveryAlert_(key, body) {
  const relayKey = PropertiesService.getScriptProperties().getProperty('RELAY_KEY') || '';
  if (!relayKey || key !== relayKey) return { error: 'forbidden' };
  let payload;
  try { payload = JSON.parse(body); } catch (err) { return { error: 'bad JSON body' }; }
  const findings = payload.findings || [];
  if (!findings.length) return { ok: true, sent: 0 };
  const tierLabel = { 1: 'Tier 1: fewer than 5 fund schemes hold it',
                      2: 'Tier 2: 5-20 fund schemes hold it' };
  const lines = findings.map(function (f) {
    return f.symbol + ': ' + (tierLabel[f.tier] || ('tier ' + f.tier)) +
      ' -- library ' + f.met + '/' + f.testable + ' gates met (' + f.data_quality_pct + '% data quality)' +
      (f.mb_score != null ? ', multi-bagger score ' + f.mb_score + '/4' : '') +
      (f.dii_pct != null ? '\n    institutions own ' + f.dii_pct + '% · profit up in ' + f.profit_up_8q + ' of 8 quarters · Rs ' + f.turnover_cr + ' cr traded a day' : '');
  });
  const subject = 'Market Hub: ' + findings.length + ' little-owned stock' + (findings.length > 1 ? 's' : '') + ' worth a look';
  const body_ = 'New this batch (' + todayIst_() + '):\n\n' + lines.join('\n') +
    '\n\nEach passed 70%+ of its checks and 3+ of the 4 multi-bagger gates, has profit up in 5+ of the last 8 quarters, trades Rs 2 cr+ a day, ' +
    'and institutions own under 5% of it. Little fund ownership means the market may not have found it yet, ' +
    'not that it is a buy: open the stock report (Mutual funds holding it, Documents) before acting.';
  MailApp.sendEmail(Session.getEffectiveUser().getEmail(), subject, body_);
  return { ok: true, sent: findings.length };
}

/**
 * The phone app (docs/index.html) signs in with the same email code and session as this dashboard.
 * It is a separate web page, so it cannot use google.script.run: it posts here through doPost
 * (mode=app_code, app_verify, app_data, app_logout) with a JSON body sent as text/plain.
 */
function appApi_(mode, body) {
  let p = {};
  try { p = JSON.parse(body || '{}'); } catch (err) { return { error: 'bad JSON body' }; }
  if (mode === 'app_code') return adminRequestCode();
  if (mode === 'app_verify') return adminVerify(p.code);
  if (mode === 'app_data') return appData_(p.token, p.files);
  if (mode === 'app_logout') return adminLogout(p.token);
  if (mode === 'app_stock') return appStock_(p.token, p.symbol, p.range, p.chart_only);
  if (mode === 'app_summarise') return sessionValid_(p.token) ? summariseStart_(p.symbol) : { error: 'session_expired' };
  if (mode === 'app_watch') return adminWatch(p.token);
  if (mode === 'app_watch_toggle') return adminWatchToggle(p.token, p.symbol);
  if (mode === 'app_alerts') return adminPriceAlerts(p.token);                                    // 3 Dec 2026: price alerts
  if (mode === 'app_alert_add') return adminPriceAlertAdd(p.token, p.symbol, p.kind, p.value);
  if (mode === 'app_alert_remove') return adminPriceAlertRemove(p.token, p.id);
  if (mode === 'app_names') return appNames_(p.token);
  if (mode === 'app_profile') return appProfile_(p.token, p.symbol);
  if (mode === 'app_results') return adminStock(p.token, p.symbol, p.name);
  if (mode === 'app_funds') return adminFunds(p.token, p.symbol);
  if (mode === 'app_push_key') return appPushKey_(p.token);
  if (mode === 'app_push_subscribe') return appPushSubscribe_(p.token, p.subscription);
  if (mode === 'app_push_unsubscribe') return appPushUnsubscribe_(p.token, p.endpoint);
  if (mode === 'app_portfolio') return adminPortfolio(p.token);
  if (mode === 'app_breeze_session') return breezeSave_(p.token, p.apisession);
  if (mode === 'app_breeze_status') return breezeStatus_(p.token);
  if (mode === 'app_kite_status') return sessionValid_(p.token) ? kiteStatus_() : { error: 'session_expired' };   // 16 Nov 2026: Settings
  if (mode === 'app_strategy_kill') return adminStrategyKill(p.token);   // 17 Nov 2026: Stop trading on the phone
  if (mode === 'app_strategy_mode') return appStrategyMode_(p.token, p.set);   // 17 Nov 2026: Manual / Autopilot on the phone
  if (mode === 'app_paper') return adminPaper(p.token);
  if (mode === 'app_paper_add') return adminPaperAdd(p.token, p.trade);
  if (mode === 'app_paper_close') return adminPaperClose(p.token, p.id, p.price, p.all);
  if (mode === 'app_paper_delete') return adminPaperDelete(p.token, p.id);
  if (mode === 'app_paper_chain') return adminPaperChain(p.token, p.idx, p.expiry);
  if (mode === 'app_paper_quote') return adminPaperQuote(p.token, p.sym);
  if (mode === 'app_paper_preview') return adminPaperPreview(p.token, p.trade);
  if (mode === 'app_paper_order') return adminPaperOrder(p.token, p.trade);
  if (mode === 'app_paper_cancel') return adminPaperCancel(p.token, p.id);
  if (mode === 'app_paper_capital') return adminPaperCapital(p.token, p.cap);
  return { error: 'unknown mode' };
}

/** Returns the requested phone-app files for a signed-in session, fetched from the private repo in parallel. */
function appData_(token, files) {
  if (!sessionValid_(token)) return { error: 'session_expired' };
  const readToken = PropertiesService.getScriptProperties().getProperty('ADMIN_READ_TOKEN') || '';
  if (!readToken) return { error: 'ADMIN_READ_TOKEN is not set in the script properties.' };
  const names = (Array.isArray(files) ? files : APP_FILES).filter(function (n) { return APP_FILES.indexOf(n) >= 0; });
  const responses = UrlFetchApp.fetchAll(names.map(function (n) {
    return { url: 'https://api.github.com/repos/' + ADMIN_REPO + '/contents/' + APP_DIR + '/' + n + '.json',
             muteHttpExceptions: true,
             headers: { Authorization: 'Bearer ' + readToken, Accept: 'application/vnd.github.raw' } };
  }));
  const out = {};
  names.forEach(function (n, i) {
    const res = responses[i];
    const code = res.getResponseCode();
    if (code === 404) { out[n] = { error: 'not published yet' }; return; }
    if (code !== 200) { out[n] = { error: 'could not load (' + code + ')' }; return; }
    try { out[n] = JSON.parse(res.getContentText()); } catch (err) { out[n] = { error: 'not valid JSON' }; }
  });
  if (names.indexOf('algo') >= 0) out.algo = algoWithLive_(out.algo);
  if (names.indexOf('today') >= 0) out.today = todayWithNews_(out.today);   // big news (News.gs, 15 Dec 2026)
  return { files: out };
}

/** Live profit (16 Nov 2026, owner: "update the PnL fields in autotrading ... live instead of 10 min"): the trading
 *  machine's per-minute helper (trader/kicker.py) posts the program's latest summary here in market hours (RELAY_KEY);
 *  it is kept in the script cache (6 hours) and laid over site/algo.json (refreshed every 10 minutes) when newer. Only
 *  the screens' fields come live (status, today, month, totals, open, pending); the day-by-day lists stay from algo.json. */
const ALGO_LIVE_KEY_ = 'ALGO_LIVE';
function algoLivePut_(key, body) {
  const relayKey = PropertiesService.getScriptProperties().getProperty('RELAY_KEY') || '';
  if (!relayKey || key !== relayKey) return { error: 'key does not match RELAY_KEY' };
  if (!body || body.length > 95000) return { error: 'empty or too large' };
  try { JSON.parse(body); } catch (e) { return { error: 'not valid JSON' }; }
  CacheService.getScriptCache().put(ALGO_LIVE_KEY_, body, 21600);
  return { ok: true, kill: stratKill_() || null };      // the emergency stop reaches the machine within a minute
}
function algoWithLive_(algo) {
  let live = null;
  try { const t = CacheService.getScriptCache().get(ALGO_LIVE_KEY_); live = t ? JSON.parse(t) : null; } catch (e) { live = null; }
  if (!live || !live.asof) return algo;
  if (!algo || algo.error) return algo && algo.error === 'not published yet'
    ? Object.assign({ days: [], months: [], trades: [], by_strategy: [], by_strategy_regime: {} }, live, { live: true }) : algo;
  if (String(live.asof) < String(algo.asof || '')) return algo;
  return Object.assign({}, algo, live, { live: true });
}

/** Auto trading (14 Nov 2026): the IBKR paper trading program's trades and daily / monthly profit, as on the phone. */
/** Market match (16 Nov 2026): strategies that did best after markets like the last 10 sessions (hub/match.py). */
function adminMatch(token) {
  return appData_(token, ['match']);
}

function adminAlgo(token) {
  return appData_(token, ['algo']);
}

/** F&O option ideas for the dashboard (13 Nov 2026): the index structures and the NIFTY 50 stock option screen, as on the phone. */
function adminFno(token) {
  return appData_(token, ['stocks']);   // 16 Nov 2026: index option trades (fno) removed
}

/** Insights (16 Oct 2026, hub/insights.py): risk flags, calendar, filings, insider trades, positions, grades, alerts and more. */
function adminInsights(token) {
  return appData_(token, ['insights', 'today']);   // today: the day's card, kept current between insights runs (10 Dec 2026)
}

/** Dashboard Overview (15 Oct 2026): the phone's Brief tab files, so both show the same brief. */
function adminBrief(token) {
  return appData_(token, ['brief', 'context', 'stocks']);
}

/** Reads the stock library (library.json) from the private repo for the signed-in owner. */
function adminLibrary(token) {
  if (!sessionValid_(token)) return { error: 'session_expired' };
  const readToken = PropertiesService.getScriptProperties().getProperty('ADMIN_READ_TOKEN') || '';
  if (!readToken) return { error: 'ADMIN_READ_TOKEN is not set in the script properties.' };
  // The dashboard copy (library_compact.json, 11 Oct 2026: ~3.6 MB instead of ~22 MB) when it exists,
  // gzipped for the trip to the browser (~0.7 MB); the page unpacks and rebuilds the full shape.
  let res = privateRaw_(readToken, 'library_compact.json');
  if (res.getResponseCode() === 404) res = privateRaw_(readToken, 'library.json');
  if (res.getResponseCode() === 404) return { error: 'The stock library is not available yet.' };
  if (res.getResponseCode() !== 200) return { error: 'Could not load the library (' + res.getResponseCode() + ').' };
  return gzipped_(res);
}

function privateRaw_(readToken, path, ref) {
  return UrlFetchApp.fetch('https://api.github.com/repos/' + ADMIN_REPO + '/contents/' + path + (ref ? '?ref=' + encodeURIComponent(ref) : ''),
    { muteHttpExceptions: true, headers: { Authorization: 'Bearer ' + readToken, Accept: 'application/vnd.github.raw' } });
}

// One base64 string instead of a large object: far quicker for google.script.run to carry.
function gzipped_(res) {
  return { gz: Utilities.base64Encode(Utilities.gzip(res.getBlob()).getBytes()) };
}

/** Reads the multi-bagger ranked list (site/multibagger.json) from the private repo for the signed-in
 * owner. Same file the phone app's Multi-bagger screen already reads through appData_ -- this just
 * gives the admin dashboard its own filterable view of it (9 Oct 2026). */
function adminMultibagger(token) {
  if (!sessionValid_(token)) return { error: 'session_expired' };
  const readToken = PropertiesService.getScriptProperties().getProperty('ADMIN_READ_TOKEN') || '';
  if (!readToken) return { error: 'ADMIN_READ_TOKEN is not set in the script properties.' };
  const res = UrlFetchApp.fetch(
    'https://api.github.com/repos/' + ADMIN_REPO + '/contents/site/multibagger.json',
    { muteHttpExceptions: true, headers: { Authorization: 'Bearer ' + readToken, Accept: 'application/vnd.github.raw' } });
  if (res.getResponseCode() === 404) return { error: 'Multibagger data is not available yet.' };
  if (res.getResponseCode() !== 200) return { error: 'Could not load multibagger data (' + res.getResponseCode() + ').' };
  return gzipped_(res);
}
