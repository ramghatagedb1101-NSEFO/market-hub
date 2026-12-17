/**
 * Big market news on the day's card and by email (15 Dec 2026).
 *
 * Owner, Tue 15 Dec 2026: "US trade deal is signed but the news alert shows nothing about it when i open the app!!!"
 * The card (hub/market_events.py) lists only events known in advance; nothing reached it from the news.
 *
 * How: the trading machine calls ?mode=kick at least every 10 minutes, day and night (trader/kicker.py); every 15
 * minutes or more that call also runs newsCheck_(). It reads Google News' public RSS search (free, no key; the same
 * source hub/sector_news.py counts) for a short list of market-moving topics, last 24 hours. A topic fires only when
 * at least NEWS_MIN_SOURCES_ different well-known outlets carry a matching headline (a rumour or one paper's story
 * stays out), one of them a business paper or a wire (17 Dec 2026), and the headline is about today (no anniversary,
 * history or opinion pieces), and once per NEWS_QUIET_H_ hours per topic (the follow-up coverage of the same story stays out).
 * What fired is kept in the script property NEWS (3 days), laid over site/today.json whenever the phone or the
 * dashboard asks for the day's card (appData_), and emailed (switch ALERT_NEWS).
 * For the owner only: the trading program and the back-tests do not read news (official data only).
 */
const NEWS_RSS_ = 'https://news.google.com/rss/search?hl=en-IN&gl=IN&ceid=IN:en&q=';
const NEWS_EVERY_MS_ = 14 * 60 * 1000;
const NEWS_MIN_SOURCES_ = 3;
const NEWS_QUIET_H_ = 36;
const NEWS_KEEP_H_ = 72;
// k, search, headline tests (all must match), no (none may match), card hint
const NEWS_TOPICS_ = [
  { k: 'trade', q: 'India ("trade deal" OR "trade agreement" OR "trade pact" OR FTA) when:1d',
    re: [/\b(trade (deal|pact|agreement)|FTA|free trade)\b/i,
         /\b(sign(s|ed|ing)?|ink(s|ed)?|seal(s|ed)?|clinch(es|ed)?|finali[sz]e[sd]?|conclude[sd]?|strike[sd]?|struck)\b/i,
         /\bIndia/i],
    hint: 'Exporters and the rupee often react.' },
  { k: 'tariff', q: 'India tariff OR tariffs OR "import duty" when:1d',
    re: [/\b(tariffs?|import dut(y|ies)|customs dut(y|ies))\b/i,
         /\b(impos|slap|hike|raise|doubl|cut|slash|scrap|lift|remov|announc|exempt)/i,
         /\bIndia/i],
    no: [/\b(trade (deal|pact|agreement)|FTA|free trade|deals?)\b/i],   // a trade deal's tariffs are the trade story
    hint: 'Exporters and the rupee often react.' },
  { k: 'rbi', q: 'RBI (surprise OR unscheduled OR emergency OR "off-cycle") when:1d',
    re: [/\bRBI\b|Reserve Bank/i, /\b(surprise|unscheduled|emergency|off-cycle)\b/i],
    hint: 'Banks and NIFTY often move sharply.' },
  { k: 'sebi', q: 'SEBI (F&O OR derivatives OR "futures and options") when:1d',
    re: [/\bSEBI\b/i, /\b(F&O|derivatives?|futures|options|expir)/i,
         /\b(ban|new rules?|tighten|curb|overhaul|cap|limit|framework|announc|chang)/i],
    hint: 'Can change how F&O trades work.' },
  { k: 'conflict', q: 'India (Pakistan OR China) (strike OR attack OR shelling OR clash OR military) when:1d',
    // happening now, not "war" in any sense (Vijay Diwas history pieces fired this on 16 Dec 2026)
    re: [/\bIndia/i, /\b(Pakistan|China|Chinese)\b/i,
         /\b(air ?strikes?|strikes? (on|in|at)|attack(s|ed)? (on|in)|shelling|military action|missiles? (fired|attack|strike)s?|drone attacks?|border clash(es)?|troops? clash|ceasefire (violation|breach|collapse)s?|declares? war)\b/i],
    hint: 'Markets often fall sharply on such news.' },
  { k: 'govt', q: 'India government (GST OR "windfall tax" OR "export ban" OR "capital gains tax" OR STT) when:1d',
    re: [/\b(GST|windfall tax|export ban|capital gains tax|STT|securities transaction tax)\b/i,
         /\b(cut|hike|rais|slash|impos|scrap|ban|announc|chang|approv|revis)/i],
    hint: 'Affected sectors often move at the open.' },
];
// Outlets, by their exact Google News name (lower case, ".com" dropped). Exact, not "contains": "Dhaka Tribune" and
// Bangladesh's "The Business Standard" counted as Indian outlets on 16 Dec 2026.
const NEWS_MARKET_SOURCES_ = ['reuters', 'bloomberg', 'press trust of india', 'pti', 'ani', 'ani news', 'the economic times',
  'economic times', 'et now', 'mint', 'livemint', 'business standard', 'moneycontrol', 'businessline', 'the hindu businessline',
  'cnbctv18', 'cnbc tv18', 'cnbc', 'financial express', 'the financial express', 'ndtv profit', 'zee business', 'business today',
  'financial times', 'wall street journal', 'the wall street journal', 'associated press', 'ap news'];
const NEWS_SOURCES_ = NEWS_MARKET_SOURCES_.concat(['hindustan times', 'the times of india', 'times of india', 'ndtv', 'the hindu',
  'the indian express', 'indian express', 'the new indian express', 'india today', 'deccan herald', 'the tribune', 'firstpost',
  'wion', 'news18', 'theprint', 'the print', 'outlook india', 'bbc', 'bbc news']);
// Not news of the day: anniversaries, history, explainers, opinion (16 Dec 2026: "Vijay Diwas: How India's 1971 War...").
const NEWS_NOT_ = /\b(anniversary|vijay diwas|diwas|remember(s|ing)?|forgotten|years? (ago|after|since|on)|throwback|on this day|history|explained|explainer|opinion|op-?ed|column|analysis|book|film|movie|documentary|quiz|what is|how to)\b/i;

function newsSrcKey_(src) {
  return String(src || '').toLowerCase().replace(/\.com\b/g, '').replace(/[^a-z0-9& ]/g, ' ').replace(/\s+/g, ' ').trim();
}
function newsTrusted_(src) { return NEWS_SOURCES_.indexOf(newsSrcKey_(src)) >= 0; }
function newsMarketSrc_(src) { return NEWS_MARKET_SOURCES_.indexOf(newsSrcKey_(src)) >= 0; }
/** A headline about the day's events: no anniversary / history / opinion words, no year before last year. */
function newsCurrent_(title, now) {
  if (NEWS_NOT_.test(title)) return false;
  const y = Number(Utilities.formatDate(new Date(now), 'Asia/Kolkata', 'yyyy'));
  return !(String(title).match(/\b(19|20)\d\d\b/g) || []).some(x => Number(x) < y - 1);
}

function newsUnescape_(s) {
  return String(s).replace(/<!\[CDATA\[|\]\]>/g, '').replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#39;|&apos;/g, "'")
    .replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&nbsp;/g, ' ').trim();
}

/** RSS text -> [{title, link, at (ms), src}] */
function newsParse_(xml) {
  const out = [];
  String(xml).split('<item>').slice(1).forEach(chunk => {
    const tag = n => { const m = chunk.match(new RegExp('<' + n + '[^>]*>([\\s\\S]*?)</' + n + '>')); return m ? newsUnescape_(m[1]) : ''; };
    const src = tag('source');
    let title = tag('title');
    if (src && title.slice(-(src.length + 3)) === ' - ' + src) title = title.slice(0, -(src.length + 3));
    const at = Date.parse(tag('pubDate'));
    if (title && !isNaN(at)) out.push({ title: title.trim(), link: tag('link'), at: at, src: src });
  });
  return out;
}

/** One topic's verdict from its RSS items: null, or the story (headline from the earliest trusted report). */
function newsJudge_(topic, items, now) {
  const fresh = items.filter(x => now - x.at < 24 * 3600e3 && x.at <= now + 600e3 && newsTrusted_(x.src) &&
                                  x.title.indexOf('?') < 0 && newsCurrent_(x.title, now) && topic.re.every(r => r.test(x.title)) &&
                                  !(topic.no || []).some(r => r.test(x.title)));
  const srcs = [];
  fresh.forEach(x => { const s = x.src.trim(); if (srcs.indexOf(s) < 0) srcs.push(s); });
  if (srcs.length < NEWS_MIN_SOURCES_) return null;
  if (!srcs.some(newsMarketSrc_)) return null;   // market news reaches the business press or the wires
  const first = fresh.slice().sort((a, b) => a.at - b.at)[0];
  // the latest wire headline (the story as it stands: "will sign" at 01:14, "sign" by morning, 15 Dec 2026), else the latest
  const byNew = fresh.slice().sort((a, b) => b.at - a.at);
  const lead = byNew.filter(x => /reuters|press trust|pti|\bani\b/i.test(x.src))[0] || byNew[0];
  return { k: 'news', topic: topic.k, i: topic.k + '-' + Utilities.formatDate(new Date(first.at), 'Asia/Kolkata', 'yyyyMMddHHmm'),
           t: lead.title, u: lead.link, at: first.at, srcs: srcs.slice(0, 6), n: srcs.length, hint: topic.hint, major: true };
}

function newsLoad_(props) {
  try { const v = JSON.parse(props.getProperty('NEWS') || '[]'); return Array.isArray(v) ? v : []; } catch (e) { return []; }
}

/** From kick_ (the machine's call); at most every NEWS_EVERY_MS_. Never throws: the kick's answer must still go back. */
function newsCheck_(force) {
  const props = PropertiesService.getScriptProperties();
  const now = Date.now();
  if (!force && now - Number(props.getProperty('NEWS_AT') || 0) < NEWS_EVERY_MS_) return { skipped: true };
  props.setProperty('NEWS_AT', String(now));
  let res;
  try {
    res = UrlFetchApp.fetchAll(NEWS_TOPICS_.map(t => ({ url: NEWS_RSS_ + encodeURIComponent(t.q), muteHttpExceptions: true,
      headers: { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36' } })));
  } catch (e) { return { error: 'news not reached' }; }
  // stored stories are re-checked against today's rules (drops the 16 Dec 2026 Vijay Diwas item)
  const kept = newsLoad_(props).filter(x => now - x.at < NEWS_KEEP_H_ * 3600e3 && newsCurrent_(x.t, now) &&
                                            (x.srcs || []).some(newsMarketSrc_));
  const found = [];
  NEWS_TOPICS_.forEach((t, i) => {
    if (!res[i] || res[i].getResponseCode() !== 200) return;
    const story = newsJudge_(t, newsParse_(res[i].getContentText()), now);
    if (!story) return;
    const prev = kept.filter(x => x.topic === t.k).sort((a, b) => b.at - a.at)[0];
    if (prev && story.at - prev.at < NEWS_QUIET_H_ * 3600e3) {   // the same story: keep the count of outlets current
      prev.n = Math.max(prev.n, story.n); prev.srcs = story.srcs; prev.t = story.t; prev.u = story.u; return;
    }
    kept.push(story); found.push(story);
  });
  props.setProperty('NEWS', JSON.stringify(kept.slice(-20)));
  if (found.length) newsMail_(found);
  return { ok: true, found: found.length };
}

function newsWhen_(x) {
  return Utilities.formatDate(new Date(x.at), 'Asia/Kolkata', 'HH:mm') + ' IST · ' + Utilities.formatDate(new Date(x.at), 'Asia/Kolkata', 'EEE d MMM yyyy');
}

function newsMail_(xs) {
  if (!alertOn_('ALERT_NEWS')) return;
  const lines = [];
  xs.forEach(x => {
    lines.push(x.t);
    lines.push('  Reported by ' + x.srcs.slice(0, 4).join(', ') + (x.n > 4 ? ' and ' + (x.n - 4) + ' more' : '') + ' · first at ' + newsWhen_(x));
    lines.push('  ' + x.hint);
    lines.push('  ' + x.u);
    lines.push('');
  });
  lines.push('On the phone app\'s card for today.');
  alertMail_('Market news: ' + xs[0].t + (xs.length > 1 ? ' (+' + (xs.length - 1) + ' more)' : ''), lines.join('\n'));
}

/** The card rows for the IST day `d`: news from the previous day's 15:30 IST to the end of `d`. */
function newsItems_(d, news) {
  const end = Date.parse(d + 'T23:59:59+05:30'), start = Date.parse(d + 'T15:30:00+05:30') - 86400e3;
  return news.filter(x => x.at > start && x.at <= end).sort((a, b) => b.at - a.at).map(x => ({
    k: 'news', i: x.i, t: x.t, u: x.u, major: true, hint: x.hint,
    w: x.srcs[0] + (x.n > 1 ? ' and ' + (x.n - 1) + ' more' : '') + ' · ' +
       (Utilities.formatDate(new Date(x.at), 'Asia/Kolkata', 'yyyy-MM-dd') === d ? Utilities.formatDate(new Date(x.at), 'Asia/Kolkata', 'HH:mm') + ' IST' : newsWhen_(x)) }));
}

function newsCard_(card, news) {
  if (!card || !card.d) return card;
  const rest = (card.items || []).filter(x => x.k !== 'news');
  return Object.assign({}, card, { items: newsItems_(card.d, news).concat(rest) });
}

/** appData_'s 'today': the day's card with the news laid over it (and a card made of the news alone before the
 *  first one of the day exists). */
function todayWithNews_(today) {
  const news = newsLoad_(PropertiesService.getScriptProperties());
  if (!news.length) return today;
  const d = Utilities.formatDate(new Date(), 'Asia/Kolkata', 'yyyy-MM-dd');
  if (!today || today.error) {
    const items = newsItems_(d, news);
    return items.length ? { d: d, items: items, next: [] } : today;
  }
  const out = newsCard_(today, news);
  if (today.ahead) out.ahead = newsCard_(today.ahead, news);
  return out;
}

/** Admin check (RELAY_KEY): run the news check now and show what is kept. */
function newsNow_(p) {
  if (!kickKeyOk_(p)) return { error: 'key does not match RELAY_KEY' };
  const r = newsCheck_(true);
  return { check: r, news: newsLoad_(PropertiesService.getScriptProperties()) };
}
