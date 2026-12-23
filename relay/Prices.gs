/**
 * NSE prices from IBKR (23 Dec 2026; owner: no daily Kite login, then "i need all prices"). The trading machine's
 * trader/pricefeed.py reads them from the IBKR paper account, which stays signed in by itself, and posts them here:
 *   ?mode=ibsnap    the live strip, about every 10 s while a page is open (30 s otherwise): NIFTY 50, NIFTY BANK, India
 *                   VIX, the watchlist and price-alert companies, open paper trades, and on an expiry day the NIFTY /
 *                   BANK NIFTY options near the price (today's and the next expiry's). The answer tells the machine what
 *                   to read next (ibWant_) and how often.
 *   ?mode=ibprices  every NSE company in the stock library, last price and previous close, about every 5 minutes.
 *   ?mode=ibchart   a company's intraday candles (1D / 5D / 1M) when a chart has asked for them without a Kite login.
 * marketSnapshot_ (Market.gs) serves the strip whenever Kite has no login (or Kite fails), in Kite's own shape, so every
 * page and job reads it unchanged; kiteLtp_, paperLtp_ and the company chart use the company table the same way.
 * IBKR has no BSE, MCX or currency prices here: SENSEX, gold, crude, the dollar rate and GIFT Nifty still need Kite.
 */
const IB_SNAP_TTL = 90;          // seconds a strip stays usable (the machine posts every 10-30 s)
const IB_PX_MAX_AGE = 20 * 60;   // seconds a company price stays usable
var SNAP_SRC_ = '';              // 'ibkr' forces the IBKR strip (?src=ibkr on mode=quote / expiry: checks)

function ibKeyOk_(key) {
  const k = PropertiesService.getScriptProperties().getProperty('RELAY_KEY') || '';
  return !!k && key === k;
}

function ibSnapPut_(key, body) {
  if (!ibKeyOk_(key)) return { error: 'key does not match RELAY_KEY' };
  if (!body || body.length > 99000) return { error: 'empty or too large' };
  let d;
  try { d = JSON.parse(body); } catch (e) { return { error: 'not valid JSON' }; }
  if (!d || !d.q || !d.ts) return { error: 'no prices' };
  const cache = CacheService.getScriptCache();
  cache.put('ibsnap', body, IB_SNAP_TTL);
  let want = [];
  try { want = ibWant_(d); } catch (e) { /* the base set still comes */ }
  return { ok: true, want: want, every: cache.get('snap_look') ? 10 : 30, charts: ibChartAsks_().slice(0, 3).map(a => [a[0], a[1]]) };
}

// Intraday charts without a Kite login (1D / 5D / 1M): the chart asks (ibChartAsk_), the machine reads IBKR's candles on
// its next cycle and posts them (?mode=ibchart), the page's next refresh shows them. Asks are kept 5 minutes.
function ibChartAsks_() {
  try { return JSON.parse(CacheService.getScriptCache().get('ib_chart_asks') || '[]').filter(a => Date.now() - a[2] < 300000); }
  catch (e) { return []; }
}
function ibChart_(sym, range) {
  const t = CacheService.getScriptCache().get('ibch_' + sym + '_' + range);
  try { return t ? JSON.parse(t) : null; } catch (e) { return null; }
}
function ibChartAsk_(sym, range) {
  if (!ibSnap_()) return false;                       // the machine is not posting: nobody would answer
  const asks = ibChartAsks_();
  if (!asks.some(a => a[0] === sym && a[1] === range)) asks.push([sym, range, Date.now()]);
  try { CacheService.getScriptCache().put('ib_chart_asks', JSON.stringify(asks.slice(-20)), 600); } catch (e) {}
  return true;
}
function ibChartPut_(key, body) {
  if (!ibKeyOk_(key)) return { error: 'key does not match RELAY_KEY' };
  if (!body || body.length > 99000) return { error: 'empty or too large' };
  let d;
  try { d = JSON.parse(body); } catch (e) { return { error: 'not valid JSON' }; }
  const spec = d && CHART_RANGES[d.range];
  if (!spec || !/^[A-Z0-9&_-]{1,20}$/.test(String(d.sym || '')) || !Array.isArray(d.candles)) return { error: 'bad chart' };
  const cache = CacheService.getScriptCache();
  const asks = ibChartAsks_().filter(a => !(a[0] === d.sym && a[1] === d.range));
  try { cache.put('ib_chart_asks', JSON.stringify(asks), 600); } catch (e) {}
  if (!d.candles.length) return { ok: true, empty: true };
  const out = { symbol: d.sym, source: 'ibkr', interval: spec.interval, candles: d.candles, nifty: d.nifty || [], px_at: d.at || null };
  try { cache.put('ibch_' + d.sym + '_' + d.range, JSON.stringify(out), marketHoursIst_() ? 90 : 1800); } catch (e) { return { error: 'too large' }; }
  return { ok: true };
}

function ibPricesPut_(key, body) {
  if (!ibKeyOk_(key)) return { error: 'key does not match RELAY_KEY' };
  if (!body || body.length > 99500) return { error: 'empty or too large' };
  try { const d = JSON.parse(body); if (!d || !d.p) return { error: 'no prices' }; } catch (e) { return { error: 'not valid JSON' }; }
  CacheService.getScriptCache().put('ibpx', body, 1800);
  return { ok: true };
}

// What the machine should read besides its base set: watchlist, price alerts, open paper trades, expiring index options.
function ibWant_(d) {
  const now = istNow_(), lists = expiryLists_(now.date), want = [];
  const watch = Array.from(new Set(watchList_().map(w => w.s).concat(priceAlertSyms_())));
  watch.forEach(s => want.push('NSE:' + s));
  ibPaperKeys_().forEach(k => want.push(k));
  EXP_IDX.filter(ix => ix.exch === 'NFO').forEach(ix => {
    const L = lists[ix.id], sp = d.q[ix.spot] ? d.q[ix.spot][0] : 0;
    if (!L || !sp || !(L.today || []).length) return;
    const near = arr => (arr || []).filter(o => Math.abs(o[1] / sp - 1) * 100 <= EXP_RANGE_PCT + 0.2).map(o => 'NFO:' + o[0]);
    near(L.today).concat(near(L.nextList)).forEach(k => want.push(k));
  });
  return Array.from(new Set(want));
}

// Instruments of open paper trades and working paper orders (NSE shares and NFO options; BSE is not on IBKR). 60 s cache.
function ibPaperKeys_() {
  const cache = CacheService.getScriptCache(), hit = cache.get('ib_paper_keys');
  if (hit) return JSON.parse(hit);
  let keys = [];
  try {
    const items = paperLoad_().filter(t => t.status === 'open').concat(paperOrders_().filter(o => o.status === 'working'));
    keys = Array.from(new Set(items.map(t => { try { return paperInstrument_(t); } catch (e) { return null; } })
      .filter(k => k && /^(NSE|NFO):/.test(k))));
  } catch (e) { keys = []; }
  cache.put('ib_paper_keys', JSON.stringify(keys), 60);
  return keys;
}

function ibSnap_() {
  const t = CacheService.getScriptCache().get('ibsnap');
  if (!t) return null;
  try { const d = JSON.parse(t); return Date.now() - Number(d.ts) <= IB_SNAP_TTL * 1000 ? d : null; } catch (e) { return null; }
}

// The IBKR strip in marketSnapshot_'s shape (Market.gs), or null when the machine has not posted lately.
function ibSnapAsSnap_() {
  const d = ibSnap_();
  if (!d) return null;
  const date = d.date || istNow_().date, lists = expiryLists_(date);
  const expiring = EXP_IDX.filter(ix => lists[ix.id].today === null || lists[ix.id].today.length > 0);
  const opts = [], nopts = [], nxExp = {};
  expiring.forEach(ix => {
    (lists[ix.id].today || []).forEach(o => { if (d.q[ix.exch + ':' + o[0]]) opts.push([o[0], o[1], o[2], o[3], ix.id]); });
    (lists[ix.id].nextList || []).forEach(o => { if (d.q[ix.exch + ':' + o[0]]) nopts.push([o[0], o[1], o[2], o[3], ix.id]); });
    if (lists[ix.id].next) nxExp[ix.id] = lists[ix.id].next;
  });
  const t = new Date(Number(d.ts)), ts = Utilities.formatDate(t, 'Asia/Kolkata', "yyyy-MM-dd'T'HH:mm:ssXXX"),
        hm = Utilities.formatDate(t, 'Asia/Kolkata', 'HH:mm');
  let front = {};
  try { front = frontMonths_(); } catch (e) { front = {}; }
  return { ts: ts, hm: hm, date: date, q: d.q, front: front, opts: opts, opts_trimmed: false,
           expiring: expiring.map(ix => ix.id), requests: 0, source: 'ibkr',
           nx: { ts: ts, hm: hm, expiry: nxExp, q: d.q, opts: nopts, trimmed: false, requests: 0, source: 'ibkr' } };
}

// One company's IBKR price: { last, prev, hm } from the company table (or the strip), or null if older than 20 minutes.
function ibPrice_(sym) {
  const s = ibSnap_(), x = s && s.q['NSE:' + sym];
  if (x && x[0]) return { last: x[0], prev: x[1], hm: Utilities.formatDate(new Date(Number(s.ts)), 'Asia/Kolkata', 'HH:mm') };
  const t = CacheService.getScriptCache().get('ibpx');
  if (!t) return null;
  try {
    const d = JSON.parse(t), p = d.p[sym];
    if (!p || !p[0] || Date.now() - Number(d.ts) > IB_PX_MAX_AGE * 1000) return null;
    return { last: p[0], prev: p[1], hm: d.hm };
  } catch (e) { return null; }
}

// Kite-style keys -> last price, from IBKR (the strip first, then the company table). For paperLtp_ / kiteLtp_.
function ibLtp_(keys) {
  const s = ibSnap_(), out = {};
  keys.forEach(k => {
    if (s && s.q[k] && s.q[k][0]) { out[k] = s.q[k][0]; return; }
    const m = /^NSE:(.+)$/.exec(k);
    if (m) { const p = ibPrice_(m[1]); if (p) out[k] = p.last; }
  });
  return out;
}

// Admin check (?mode=ibcheck&key=...): what the relay holds from the machine, counts only.
function ibCheck_(key) {
  if (!ibKeyOk_(key)) return { error: 'forbidden' };
  const s = ibSnap_(), t = CacheService.getScriptCache().get('ibpx');
  let px = null;
  try { const d = t ? JSON.parse(t) : null; px = d ? { hm: d.hm, date: d.date, companies: Object.keys(d.p).length } : null; } catch (e) { px = null; }
  return { strip: s ? { hm: Utilities.formatDate(new Date(Number(s.ts)), 'Asia/Kolkata', 'HH:mm:ss'), prices: Object.keys(s.q).length,
                        nifty: s.q['NSE:NIFTY 50'] || null, vix: s.q['NSE:INDIA VIX'] || null } : null,
           companies: px, kite_login: !!kiteHeaders_() };
}
