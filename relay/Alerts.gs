/**
 * Email alerts for the phone (11 Oct 2026), alongside the Kite, discovery and weekly-health emails that
 * already existed:
 *   the day's digest     doPost mode=digest from the library run (hub/digest.py), one email a day
 *   watchlist moves      doGet mode=watch_check from the live-quotes job, every 5 minutes in market hours:
 *                        a move of 4% or more since yesterday's close, once per company per day, and
 *                        again at 8%; several companies in one check share one email
 *   option ideas         doPost mode=ideas from the stock option screen (hub/option_ideas.py), as each new one is found
 *   weekly check-up      doPost mode=checkup, Saturday 09:00 IST (hub/checkup.py, 17 Dec 2026); always on
 *   market news          big unexpected news, from the machine's 10-minute call (News.gs, 15 Dec 2026)
 *   price alerts         the owner's own levels (PriceAlerts.gs), in the same check (3 Dec 2026)
 * Each can be switched off on the dashboard (Overview, "Email alerts"); the switches are the script
 * properties ALERT_DIGEST, ALERT_MOVES, ALERT_IDEAS and ALERT_NEWS ('off' = off, anything else = on).
 */
const MOVE_STEPS = [4, 8];

function alertOn_(name) { return PropertiesService.getScriptProperties().getProperty(name) !== 'off'; }

function alertMail_(subject, body) {
  MailApp.sendEmail(Session.getEffectiveUser().getEmail(), subject, body);
}

/** Weekly check-up (hub/checkup.py, Saturday 09:00 IST, 17 Dec 2026): the text comes built; sent once a week. */
function sendCheckup_(key, body) {
  const props = PropertiesService.getScriptProperties();
  const relayKey = props.getProperty('RELAY_KEY') || '';
  if (!relayKey || key !== relayKey) return { error: 'forbidden' };
  let d;
  try { d = JSON.parse(body); } catch (e) { return { error: 'bad JSON body' }; }
  if (!d.week || !d.subject || !d.text) return { error: 'week, subject and text needed' };
  if (props.getProperty('CHECKUP_WEEK') === d.week) return { ok: true, sent: false, reason: 'already sent this week' };
  alertMail_(String(d.subject).slice(0, 200), String(d.text));
  props.setProperty('CHECKUP_WEEK', d.week);
  return { ok: true, sent: true };
}

function adminAlertSettings(token) {
  if (!sessionValid_(token)) return { error: 'session_expired' };
  return { digest: alertOn_('ALERT_DIGEST'), moves: alertOn_('ALERT_MOVES'), ideas: alertOn_('ALERT_IDEAS'), news: alertOn_('ALERT_NEWS') };
}

function adminAlertToggle(token, name) {
  if (!sessionValid_(token)) return { error: 'session_expired' };
  const prop = { digest: 'ALERT_DIGEST', moves: 'ALERT_MOVES', ideas: 'ALERT_IDEAS', news: 'ALERT_NEWS' }[name];
  if (!prop) return { error: 'unknown alert' };
  PropertiesService.getScriptProperties().setProperty(prop, alertOn_(prop) ? 'off' : 'on');
  return adminAlertSettings(token);
}

/** The library run's digest (hub/digest.py), behind RELAY_KEY. */
function sendDigest_(key, body) {
  const props = PropertiesService.getScriptProperties();
  const relayKey = props.getProperty('RELAY_KEY') || '';
  if (!relayKey || key !== relayKey) return { error: 'forbidden' };
  let d;
  try { d = JSON.parse(body); } catch (e) { return { error: 'bad JSON body' }; }
  if (props.getProperty('DIGEST_SENT_DATE') === d.date) return { ok: true, sent: false, reason: 'already sent today' };
  // 4 Dec 2026 (owner: an RBI policy day nothing mentioned; then "daily give alerts something or the other will be
  // there"): the day's card (hub/market_events.py: RBI / Fed / Budget days, US figures, expiries, results, IPOs, your
  // companies' dates) leads the email every day. Switched off, the email still goes on a day with a big event.
  const on = alertOn_('ALERT_DIGEST'), T = (d.today && d.today.d === d.date) ? d.today : { items: [], next: [] };
  const big = (T.items || []).filter(x => x.major), rest = on ? (T.items || []).filter(x => !x.major) : [], next = on ? (T.next || []) : [];
  const evDay = e => Utilities.formatDate(new Date(e.d + 'T12:00:00+05:30'), 'Asia/Kolkata', 'EEE d MMM yyyy');
  const items = on ? (d.items || []) : [];
  props.setProperty('DIGEST_SENT_DATE', d.date || '');
  if (!items.length && !big.length && !rest.length) return { ok: true, sent: false, reason: on ? 'nothing new' : 'switched off' };
  const head = { shortlist: 'Shortlist', filing: 'Filings', move: 'Price moves', upcoming: 'Coming up' };
  const line = x => x.t + (x.w ? ' · ' + x.w : '');
  const lines = [];
  big.forEach(x => { lines.push('TODAY: ' + line(x).toUpperCase()); if (x.hint) lines.push(x.hint); lines.push(''); });
  if (rest.length) { lines.push('Also today'); rest.forEach(x => lines.push('  ' + line(x))); lines.push(''); }
  if (next.length) { lines.push('Coming up'); next.forEach(e => lines.push('  ' + evDay(e) + ': ' + line(e))); lines.push(''); }
  ['shortlist', 'filing', 'move', 'upcoming'].forEach(k => {
    const xs = items.filter(x => x.type === k);
    if (!xs.length) return;
    lines.push(head[k]);
    xs.forEach(x => lines.push('  ' + x.symbol + ': ' + x.title + (x.detail ? ' (' + x.detail + ')' : '')));
    lines.push('');
  });
  if (items.length) lines.push('Your Shortlist and watchlist only. Details on the phone app, Today tab.');
  const n = rest.length + items.length, more = n ? ' · ' + n + ' more' : '';
  const subj = big.length ? 'Today: ' + big.map(line).join(' · ') + more
    : rest.length ? 'Today in the market: ' + line(rest[0]) + (n > 1 ? ' · ' + (n - 1) + ' more' : '')
    : 'Market Hub today: ' + items.length + ' update' + (items.length > 1 ? 's' : '');
  alertMail_(subj, lines.join('\n'));
  return { ok: true, sent: true };
}

/** New stock option ideas (10 Dec 2026, owner: 11 ideas in a month went unseen). Each idea is emailed once. */
function sendIdeas_(key, body) {
  const props = PropertiesService.getScriptProperties();
  const relayKey = props.getProperty('RELAY_KEY') || '';
  if (!relayKey || key !== relayKey) return { error: 'forbidden' };
  let all;
  try { all = JSON.parse(body).ideas || []; } catch (e) { return { error: 'bad JSON body' }; }
  if (!alertOn_('ALERT_IDEAS')) return { ok: true, sent: false, reason: 'switched off' };
  let done = [];
  try { done = JSON.parse(props.getProperty('IDEAS_SENT') || '[]'); } catch (e) { done = []; }
  const xs = all.filter(x => done.indexOf(x.id) < 0);
  if (!xs.length) return { ok: true, sent: true, reason: 'already sent' };
  const rs = v => 'Rs ' + Number(v).toLocaleString('en-IN');
  const lines = [];
  xs.forEach(x => {
    lines.push(x.s + ': ' + x.view.charAt(0).toLowerCase() + x.view.slice(1) + ' until ' + x.exp_t);
    lines.push('  ' + x.legs + ' (' + x.lots + (x.lots > 1 ? ' lots' : ' lot') + ' of ' + x.lot + ')');
    lines.push('  Collect ' + rs(x.get) + ', can lose up to ' + rs(x.risk) + (x.margin ? ', margin about ' + rs(x.margin) : ''));
    if (x.same && x.same.length) lines.push('  Same sector as ' + x.same.join(', '));
    if (x.limit) lines.push('  Use a limit order');
    if (x.res_est) lines.push('  Results date not confirmed');
    lines.push('');
  });
  lines.push('Found at ' + xs[0].at_t + '. Check the live price first. Details on the phone app, F&O tab.');
  alertMail_('New option idea' + (xs.length > 1 ? 's' : '') + ': ' + xs.map(x => x.s).join(', '), lines.join('\n'));
  props.setProperty('IDEAS_SENT', JSON.stringify(done.concat(xs.map(x => x.id)).slice(-60)));
  return { ok: true, sent: true, n: xs.length };
}

/** Watchlist moves; Kite's OHLC quote carries the previous close, so the move is today's. */
function watchCheck_(key) {
  const props = PropertiesService.getScriptProperties();
  const relayKey = props.getProperty('RELAY_KEY') || '';
  if (!relayKey || key !== relayKey) return { error: 'forbidden' };
  // 3 Dec 2026: the owner's own price alerts (PriceAlerts.gs) are checked here too, from the same snapshot; they run
  // even with the watchlist move emails switched off.
  const syms = alertOn_('ALERT_MOVES') ? watchList_().map(w => w.s) : [];
  if (!syms.length && !priceAlertSyms_().length) return { ok: true, skipped: 'nothing to check' };
  // From the platform's one Kite snapshot (Market.gs), which carries the watchlist; no Kite call of its own.
  const snap = marketSnapshot_();
  if (snap.error === 'no_login') return { ok: true, skipped: 'no Kite login today' };
  if (snap.error) return { error: snap.error };
  const priced = priceAlertCheck_(snap);
  if (!syms.length) return { ok: true, sent: 0, price_alerts: priced };
  const body = { data: {} };
  syms.forEach(s => { const x = snap.q['NSE:' + s]; if (x) body.data['NSE:' + s] = { last_price: x[0], ohlc: { close: x[1] } }; });
  const today = todayIst_();
  let st = {};
  try { st = JSON.parse(props.getProperty('MOVE_ALERTS') || '{}'); } catch (e) { st = {}; }
  if (st.date !== today) st = { date: today, sent: {} };
  const moves = [];
  Object.keys(body.data || {}).forEach(k => {
    const q = body.data[k], sym = k.replace(/^NSE:/, ''), prev = q.ohlc && q.ohlc.close;
    if (!prev || !q.last_price) return;
    const chg = (q.last_price / prev - 1) * 100;
    const step = MOVE_STEPS.filter(s => Math.abs(chg) >= s).pop();
    if (!step || (st.sent[sym] || 0) >= step) return;
    st.sent[sym] = step;
    moves.push({ sym: sym, chg: chg, px: q.last_price });
  });
  if (!moves.length) return { ok: true, sent: 0, price_alerts: priced };
  const at = Utilities.formatDate(new Date(), 'Asia/Kolkata', 'HH:mm');
  const fmt = m => m.sym + ' ' + (m.chg > 0 ? '+' : '') + m.chg.toFixed(1) + '%';
  alertMail_('Market Hub watchlist: ' + moves.map(fmt).join(', '),
    'Moves since yesterday\'s close, at ' + at + ' IST:\n\n' +
    moves.map(m => '  ' + fmt(m) + ' at Rs ' + m.px.toLocaleString('en-IN')).join('\n') +
    '\n\nEach company alerts once a day at 4% and again at 8%. Switch these off on the dashboard Overview, Email alerts.');
  props.setProperty('MOVE_ALERTS', JSON.stringify(st));
  return { ok: true, sent: moves.length, price_alerts: priced };
}
