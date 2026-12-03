/**
 * Price alerts (3 Dec 2026, owner's pick from the "what every market app has" list): the owner sets, on any company,
 * "price goes above ₹X", "price goes below ₹X" or "moves N% in a day". Checked every 5 minutes in market hours together
 * with the watchlist's move emails (watchCheck_, Alerts.gs, called by live.yml and market-loop.yml), from the
 * platform's one Kite snapshot, which carries these companies along with the watchlist (Market.gs): no Kite call of
 * their own. Above / below fire once and then stay listed as reached; a day-move alert fires at most once a day and
 * stays on. Delivered by email (the owner's alert channel). Nothing runs before the day's Kite login.
 *
 * Script property PRICE_ALERTS: [{id, s, k: 'above' | 'below' | 'move', v, made: 'YYYY-MM-DD',
 *                                 hit: null | {d, hm, px}, last: 'YYYY-MM-DD' (move alerts: last day sent)}]
 *   app_alerts / adminPriceAlerts            the list, with today's price where Kite has it
 *   app_alert_add / adminPriceAlertAdd       add one
 *   app_alert_remove / adminPriceAlertRemove remove one
 */
const PALERT_MAX = 50;
const PALERT_KINDS = { above: 1, below: 1, move: 1 };

function priceAlerts_() {
  try { return JSON.parse(PropertiesService.getScriptProperties().getProperty('PRICE_ALERTS') || '[]'); } catch (e) { return []; }
}

function priceAlertsSave_(list) {
  PropertiesService.getScriptProperties().setProperty('PRICE_ALERTS', JSON.stringify(list.slice(0, PALERT_MAX)));
}

/** Companies with an alert still waiting: they ride along in the market snapshot. */
function priceAlertSyms_() {
  const seen = {};
  priceAlerts_().forEach(a => { if (!a.hit) seen[a.s] = 1; });
  return Object.keys(seen);
}

function adminPriceAlerts(token) {
  if (!sessionValid_(token)) return { error: 'session_expired' };
  const list = priceAlerts_();
  const px = list.length ? kiteLtp_(Array.from(new Set(list.map(a => a.s)))) : {};
  return { live: !!px.__NIFTY, max: PALERT_MAX,
           items: list.map(a => Object.assign({}, a, { price: px[a.s] || null })) };
}

function adminPriceAlertAdd(token, symbol, kind, value) {
  if (!sessionValid_(token)) return { error: 'session_expired' };
  const sym = String(symbol || '').toUpperCase();
  if (!/^[A-Z0-9&_-]{1,20}$/.test(sym)) return { error: 'Not a valid NSE symbol.' };
  if (!PALERT_KINDS[kind]) return { error: 'Choose above, below or a day move.' };
  const v = Number(value);
  if (!isFinite(v) || v <= 0) return { error: kind === 'move' ? 'Enter a move in %, for example 5.' : 'Enter a price in rupees.' };
  if (kind === 'move' && v > 50) return { error: 'Enter a move of 50% or less.' };
  // A price already past the level would fire at once: say so instead of setting it. (Read before taking the lock:
  // the snapshot takes the same script lock.)
  const now = kind === 'move' ? null : (kiteLtp_([sym])[sym] || null);
  if (now && kind === 'above' && now >= v) return { error: 'Already above that: now ₹' + now.toLocaleString('en-IN') + '.' };
  if (now && kind === 'below' && now <= v) return { error: 'Already below that: now ₹' + now.toLocaleString('en-IN') + '.' };
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const list = priceAlerts_();
    if (list.filter(a => !a.hit).length >= PALERT_MAX) return { error: 'Up to ' + PALERT_MAX + ' alerts. Remove one first.' };
    if (list.some(a => !a.hit && a.s === sym && a.k === kind && a.v === v)) return { error: 'That alert is already set.' };
    const a = { id: Utilities.getUuid().slice(0, 8), s: sym, k: kind, v: v, made: todayIst_(), hit: null };
    list.unshift(a);
    priceAlertsSave_(list);
    return { ok: true, alert: a, price: now };
  } finally { lock.releaseLock(); }
}

function adminPriceAlertRemove(token, id) {
  if (!sessionValid_(token)) return { error: 'session_expired' };
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const list = priceAlerts_(), i = list.findIndex(a => a.id === id);
    if (i < 0) return { ok: true };
    list.splice(i, 1);
    priceAlertsSave_(list);
    return { ok: true };
  } finally { lock.releaseLock(); }
}

function priceAlertText_(a) {
  return a.k === 'above' ? 'above ₹' + a.v.toLocaleString('en-IN')
       : a.k === 'below' ? 'below ₹' + a.v.toLocaleString('en-IN')
       : 'moves ' + a.v + '% in a day';
}

/** Called by watchCheck_ with the snapshot it already has. Returns how many alerts were sent. */
function priceAlertCheck_(snap) {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(10000)) return 0;
  try {
    const list = priceAlerts_(), today = todayIst_(), hits = [];
    list.forEach(a => {
      if (a.hit || (a.k === 'move' && a.last === today)) return;
      const x = snap.q['NSE:' + a.s];
      if (!x || !x[0]) return;
      const px = x[0], prev = x[1], chg = prev ? (px / prev - 1) * 100 : null;
      const fire = a.k === 'above' ? px >= a.v : a.k === 'below' ? px <= a.v : chg != null && Math.abs(chg) >= a.v;
      if (!fire) return;
      if (a.k === 'move') a.last = today; else a.hit = { d: today, hm: snap.hm, px: px };
      hits.push({ a: a, px: px, chg: chg });
    });
    if (!hits.length) return 0;
    priceAlertsSave_(list);
    const pct = c => c == null ? '' : ' (' + (c > 0 ? '+' : '') + c.toFixed(1) + '% today)';
    alertMail_('Market Hub price alert: ' + hits.map(h => h.a.s).slice(0, 4).join(', '),
      'At ' + snap.hm + ' IST:\n\n' +
      hits.map(h => '  ' + h.a.s + ' ' + priceAlertText_(h.a) + ': now ₹' + h.px.toLocaleString('en-IN') + pct(h.chg)).join('\n') +
      '\n\nYour alerts are on the company page and in Settings.');
    return hits.length;
  } finally { lock.releaseLock(); }
}
