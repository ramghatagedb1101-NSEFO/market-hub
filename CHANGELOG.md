# Changelog

Newest first. Dates are IST. "Login" covers how the Kite access token gets from your morning login into the daily job.

## Mon 28 Dec 2026, ~16:55 IST: autopilot's evening pick gets a trailing stop
- Owner, on Thursday's paper loss of 6,142 rupees: "why there was no trailing stoploss?", then "yes add the trailing stop loss".
  Every strategy autopilot takes from the evening market match now trails 10% behind the best price once 20% in profit;
  the fixed target then no longer applies (`trader/autopilot.py` `with_trail`). A strategy with its own trailing stop
  keeps it; one that passed the full test (the expiry-day strangle) runs as tested.
- Why: none of the 38 strategies picked since May had one. Every session May - 22 Dec 2026 replayed with the pick known
  the evening before, one NIFTY lot: -18,653 as it was; +15,098 with this; +8,856 at 15% behind; -3,176 at 20% behind
  from 25%; -32,904 with the stop-loss capped at 25% (not used). Not proven: the gain is all in the first half (+20,532,
  then -5,434 against +9,968 without). The 24 Dec trade was never in profit, so no trailing stop would have acted.
- The way of picking stays (owner: "stick to it if there is no better option"): ten other rules that weigh recent results
  lost 7,507 to 49,122 over the same days.

## Fri 25 Dec 2026, ~16:30 IST: price feed drops prices that stop coming
- The company table kept a company's last price when IBKR stopped sending it, stamped with the current time (so its
  constant "2,492 priced" proved less than reported on 23 Dec). Each pass now starts empty (`trader/pricefeed.py`).
- `live.yml` reads the IBKR strip (`?mode=quote&src=ibkr`) on every market-hours run and warns if NIFTY is missing: the
  no-login view had not been checked in market hours yet.
- The Thu 24 Dec 20:30 evening run stopped because Kite no longer accepted the day's login. A rejected login now counts as
  no login: only SENSEX waits (`hub/sources/prices.py`). Run on real data in both states, no login and rejected login:
  NIFTY and BANK NIFTY update, SENSEX stays at its last close.

## Wed 23 Dec 2026, ~08:15 IST: NSE prices from IBKR, so the daily Kite login is optional
- Owner: "What is needed to remove the dependency for me to login everyday", then "yes" to a test (Mon 21 Dec 10:35:
  IBKR gave live bid/ask on all 144 options of 12 stocks, spreads 0.9-1.8%), then "i need all prices" and "go ahead" to
  option A: every NSE price from IBKR, Kite only for what IBKR does not have here (SENSEX, MCX gold/crude, the dollar
  rate, GIFT Nifty, SPAN margins).
- Stock option screen: `hub/sources/ibkite.py` answers Kite's calls (quote, ltp, instruments, daily candles) from the
  IBKR gateway on the trading machine, with Kite's field names, so the screen's logic is unchanged. GitHub jobs reach it
  through an SSH tunnel (`infra/ib_tunnel.sh`). Used in market hours and whenever there is no Kite login; Kite stays as
  the fallback. Contract lists from Kite's public file (no login). IBKR streams about 100 prices at a time for the
  account, so prices are read in rounds of 40; every price is still read. Without a login, lots are sized on max loss
  (IBKR has no margin call), as already happened whenever Kite's margin call failed.
- Phone and dashboard: `trader/pricefeed.py` (new `pricefeed.service` on the trading machine) posts NIFTY, BANK NIFTY,
  India VIX, the watchlist, price-alert companies, open paper trades and expiry-day NIFTY / BANK NIFTY options to the
  relay every 10 s while a page is open (30 s otherwise), and every library company's price about every 5 minutes.
  The relay (`relay/Prices.gs`) serves them whenever Kite has no login or fails, in the same shape, so pages and jobs
  read them unchanged (strip, expiry meter and tape, watchlist, price alerts, paper trading, company chart's last bar).
- Found on the way: on Fri 11 Dec 2026 (no login) the whole evening job stopped at the token step, NIFTY forecasts
  included. It now carries on (SENSEX waits for a login day). Expiry dates no longer need the login either.
- Company charts without a login: today's IBKR price as the last daily bar; 1D / 5D / 1M intraday candles are asked of
  the machine (`?mode=ibchart`) and appear on the page's next one-minute refresh. The expiry-theta screen (Mon/Tue)
  reads IBKR the same way (`ibkite.quote_client`).
- First day (Wed 23 Dec 2026): the 10:07 and 14:07 screens ran on IBKR (50 stocks, 3,378 options, about 14 minutes
  each; one new idea at 14:07, MAXHEALTH bull put spread, SPAN margin from Kite as the owner was logged in). Open
  interest per option comes through in shares, as Kite's. The price feed priced 2,492 of 2,694 library companies all
  day, a full table every 7-10 minutes. Fixed: IBKR has no India VIX, and those two runs used a stale cached 15.67
  (actual 13.07); the screen now takes Kite's VIX when logged in, else NSE's latest official close.
- Still Kite-only: SENSEX and its options, gold, crude, the dollar rate, GIFT Nifty (the pre-open estimate), SPAN
  margins, and India VIX on the phone's strip (the screen uses NSE's close without a login).

## Thu 17 Dec 2026, ~07:00 IST: weekly check-up email, Saturdays 09:00 IST
- Owner: "build the weekly check-up email" (asked how the app rates; the honest gap was that nobody can see at a
  glance what is working). One short email a week: NIFTY's week, then one line per part, then the detail:
  paper trading (week and total), F&O ideas as if taken (new / finished this week, won-lost, booked and open P&L),
  Shortlist against NIFTY (picks that left the list, how many beat NIFTY, average gap), the daily NIFTY call (how
  often right when it leaned). "Too early" until 10 ideas / 20 paper trades / 40 called days have finished.
- `hub/checkup.py` builds it from files the jobs already publish (no new data, no paid calls); `checkup.yml` runs it
  (started on time by `trader/kicker.py`); the relay sends it once a week (`doPost mode=checkup`, `relay/Alerts.gs`).
- The relay had reached Google's limit of 200 saved versions, so the first deploy stopped before making a version
  (the code was already uploaded). Owner said yes: versions 1-100 deleted on Apps Script's Project history page
  (bulk delete; versions in use by deployments are not offered). Deployed as Version 201 at ~20:00 IST. A first
  check-up (week to Fri 11 Dec 2026) was sent by hand: relay answered sent.

## Thu 17 Dec 2026, ~06:45 IST: Kite login reminder five times a day on the phone (was two)
- Owner: "reminder email is not effective. a reminder notification on the app for couple more times may be helpful."
  The phone notification already went out at 07:36 and 08:33 (Fri 11 Dec: both delivered, the login still missed).
- Now three more: 09:05 (before the open), 09:50 (before the 10:07 F&O ideas screen) and 13:50 (before the 14:07
  screen). The text says what is missed next. Every reminder still skips once Kite is logged in, and on NSE holidays.
  `kite-reminder.yml` cron, `trader/kicker.py` table (the machine starts them on time), `hub/push.py` wording.

## Thu 17 Dec 2026, ~06:40 IST: news alerts only for market news (relay)
- Owner: "even irrelevant news are being shown." Cause: on Wed 16 Dec (Vijay Diwas) four history pieces about the 1971
  war ("Vijay Diwas: How India's 1971 War With Pakistan...") passed as India-Pakistan conflict. The word "war" matched,
  and two of the four outlets were Bangladeshi papers that counted as Indian ones ("Dhaka Tribune" matched "tribune";
  Bangladesh's "The Business Standard" matched "business standard").
- Now (`relay/News.gs`): outlets are matched by their exact name. Each alert needs at least one business paper or news
  wire (Reuters, Bloomberg, PTI, ANI, ET, Mint, Business Standard, Moneycontrol, BusinessLine, CNBC-TV18, NDTV Profit,
  and similar). Headlines about anniversaries, history, opinion or explainers, or naming a year before last year, are
  skipped. Conflict now needs an act happening now (strikes on, shelling, missiles fired, border clash, ceasefire
  breach), not the word "war". Stored alerts are re-checked against these rules, so the 16 Dec item is dropped.
- Tested on the day's real feeds: only the India-EU trade deal fires. Made-up strike headlines from Reuters,
  Moneycontrol and NDTV still fire. A trade story carried only by general papers does not.

## Tue 15 Dec 2026, ~08:00 IST: big market news on the day's card and by email (phone v100, relay)
- Owner: "US trade deal is signed but the news alert shows nothing about it when i open the app!!!" The card lists only
  events known in advance (hub/market_events.py); no news reached it. The India-US deal was signed overnight (first
  report 01:19 IST).
- Now (owner said yes): `relay/News.gs` reads Google News' free RSS for six topics (trade deals, tariffs, unscheduled RBI
  moves, SEBI F&O rules, India-Pakistan/China conflict, big tax moves) on the trading machine's 10-minute call to the
  relay, at most every 15 minutes, day and night. A topic fires only when 3 or more well-known outlets carry a matching
  headline in the last 24 hours, and once per 36 hours per topic (a deal's tariff coverage counts as the trade story).
  It leads the day's card (full screen again for news not yet seen, "Read the story" link) and is emailed (own switch,
  "Market news", under Email alerts). Tested on the morning's real headlines: the deal fires once (14 outlets), the
  other five topics stay quiet. Alerts only: the trading program and back-tests do not read news.

## Tue 15 Dec 2026, ~07:50 IST: an option idea no longer shows a false win from out-of-step prices
- The 14 Dec evening run showed INFY's new idea costing -1.87 to close and "at profit target": after the close the two
  legs were priced from last trades made at different times. Closing a credit spread costs 0 to its width, so a cost
  below zero now shows "no price" until the next check (`rg/mtm.py`). First day of the new runs: 9 ideas found and
  emailed on Mon 14 Dec.

## Thu 10 Dec 2026, ~16:00 IST: stock option ideas stay on screen, are emailed, and are looked for in market hours
- Owner: "no F&O opportunities from last 1 month. what is going on???" The screen had found 11 ideas between 12 and 25 Nov;
  each was on screen only until the next run, which dropped it as "already open" and showed "No trade passes". Nothing was
  emailed, the regular runs are after the close (18:05, 20:30), and the sector limit counted every past idea as a trade
  held: on 10 Dec HDFCBANK, RELIANCE and SBIN passed every other test and were hidden.
- Now (owner said yes to all four): an idea stays until its options expire, with the day found and its profit or loss if
  closed now, finished ones with their result (`hub/option_ideas.py`; phone F&O tab, dashboard Option ideas); a new one is
  emailed once (relay `mode=ideas`, own switch under Email alerts) and goes on the day's card, which opens again for an idea
  found later in the day; `option-ideas.yml` runs the screen at 10:07 and 14:07; an idea over the sector limit is shown
  after the others, marked "Same sector as ..." (`SECTOR_CAP_MARKS`).
- The pricing tests are unchanged: none since 25 Nov because January options (at least 30 days) are still thinly traded and
  India VIX fell from 17.7 to 14.3.
- Finished ideas now settle on the expiry-day close (the setting existed, nothing read it); the five settled before used
  the next session's price.
- An idea was also listed under "Why names were rejected" ("Other") while it was showing; fixed. Phone v99.

## Mon 7 Dec 2026, ~06:40 IST: the day's card is ready from midnight, and opens on quiet days too
- Owner: "its not open" (06:17 IST). The day's card is made by the 08:05 run, so before it the phone held Saturday's card
  and fell back to the short event list, which had nothing for Mon 7 Dec: no card. Now each run also writes the next
  session's card ("ahead" in today.json and insights.json; Friday and Saturday write Monday's), and the phone and
  dashboard use it until the morning run replaces it.
- A day with nothing scheduled still opens the card, listing the big events of the next three days (today: the US Fed
  decision, Thu 10 Dec). Phone v98; dashboard with the next relay deploy.

## Fri 4 Dec 2026, ~20:15 IST: the phone app updates itself when it comes back to the front
- Owner: "i did not see any alert". The live app showed the card on a fresh open (checked in the owner's Chrome, 20:10
  IST), but a phone that keeps the app open in the background never loaded the new version: it ran the morning's copy,
  which hid the day's alert after 15:30. Now, coming back to the front asks for a newer version and the page reloads
  itself when one is installed (`controllerchange`; not on the first install). Phone v96. A phone still on an older copy
  needs one full close and reopen to get this.
- Found while checking the live app afterwards: the phone never asked the relay for today's card (its own file list
  lacked "today"), so it showed only the short list from the feed (RBI and the US jobs report, not the five IPOs). Fixed;
  the card is now asked for afresh each time the app comes to the front, so an app left open overnight gets the new
  day's card, and the full card is shown once it is in rather than the short list first. Phone v97.

## Fri 4 Dec 2026, ~13:00 IST: "Today in the market" every day; US Fed, US inflation and US jobs dates
- Owner: "add fed decisions also, anything that impacts markets for sure" and "daily give alerts something or the other
  will be there". The full-screen alert is now a daily card: the big event as the headline (RBI, Fed, Budget,
  election results), then everything else on the day -- US inflation / jobs figures with their IST time, F&O expiries,
  "market closed tomorrow", results and board meetings (your companies marked ★, the rest by size), IPOs opening /
  closing / listing, your companies' ex-dates. Once a day on each device; a line on Home / Today all day; the big
  events of the next three days get their own line. The morning email leads with the same card every day (on a big-event
  day even when the digest is switched off).
- Dates from the official calendars, read 4 Dec 2026: Fed decisions (federalreserve.gov, to 26 Jan 2028), US CPI and
  jobs reports (bls.gov, to Dec 2027); IST times by the US daylight-saving rule. The Fed's decision lands in the Indian
  night: a "tonight" line on the US day and the headline on the morning after. These are alerts only: the expiry
  back-tests and the trading program's event-day condition still use RBI / Budget / election only.
- `hub/market_events.py` (`day_items`, `card`, `expiring`), built in `hub/insights.py` (insights.json "today" and the
  small `site/today.json` the phone reads at start) and `hub/digest.py` (email). Relay: `today` added to the files the
  phone may read; `sendDigest_` rewritten around the card. Phone v95.
- India's own inflation and GDP release dates are not in yet: MOSPI publishes its calendar only as a PDF.

## Fri 4 Dec 2026, ~11:10 IST: full-screen alert on market-moving days (RBI policy, Budget, election results)
- Owner, on today's RBI policy day: "Where was it highlighted on the app, in the alerts, anywhere that today was the
  date? Ideally, a full screen size alert should have come ... So that it can't be missed." It was nowhere: the dates
  existed only inside the expiry back-tests and the trading program's "event day" condition. Cause: the list was
  analysis data that nothing published.
- One list, `hub/market_events.py` (official calendars: RBI MPC schedule, Union Budget, election results; Budget
  Mon 1 Feb 2027 added), read by the back-tests and the trading program as before and now published as "events" in
  the phone's feed (`hub/feed.py`) and the dashboard's insights file (`hub/insights.py`).
- Phone (v94) and dashboard: on the day, a full-screen animated alert (title, time, one hint line, "Got it"), once per
  event per device, shown again when the app comes back to the front until dismissed; then a line at the top of Home /
  Today. In the three days before: the line only. After 15:30 IST the day's event is gone.
- Morning email (`hub/digest.py` -> relay `sendDigest_`): leads with "Today: RBI policy decision at 10:00 IST", lists
  the next three days' events, and goes on the day even when the digest is switched off or nothing else is new.
- The feed run warns once next year's dates are overdue (RBI publishes FY28's in late March 2027).
- Dashboard and email parts pushed after 15:30 IST (no relay pushes in market hours).

## Fri 4 Dec 2026, ~09:05 IST: sort every Market list
- Owner: "add sort feature". Phone: a Sort choice on every Market company list (Gainers and losers, 52-week highs and
  lows, most active, circuits, an index's companies, the season's still-to-report list): market cap largest or smallest,
  revenue, profit largest or biggest losses, name A to Z; the first choice is the list's own order. It carries across
  the lists (`MV.sort`, `mvSorted`). On Gainers and losers a chosen order keeps only that side (gainers or losers).
  Phone v93. Dashboard: every column heading on the same tables sorts (largest first, again to reverse, a third time
  for the list's own order; `mkSortBy`, `mkSorted`), pushed after 15:30 IST (no relay pushes in market hours).
  Dividends and splits stay in ex-date order on both: the date is what that list is for.

## Fri 4 Dec 2026, ~07:05 IST: sector, market value, revenue and profit on every Market list
- Owner: "same for 52w high/low and other tabs like most active, circuits". Every company list under Market now shows
  them, read from the Gainers and losers rows: 52-week highs and lows, most active, circuits, an index's companies,
  dividends and splits, results season. Phone: one shared row builder (`mkRow`, `mkFin`), sector right after the name;
  dashboard: three columns on the full-width tables, a line under the name in index companies and the season's two
  half-width lists (`mkStar`, `mvFin`, `finTds`). Phone v92.

## Fri 4 Dec 2026, ~06:20 IST: Gainers and losers show sector, market value, yearly revenue and profit
- Owner: "weekly, daily, yearly or monthly moves along with company name, sector, market cap, annual revenue, annual
  profit". The periods were there; each row now also shows its sector, market value and the last four quarters'
  revenue and profit (phone: a line under the name; dashboard: three new columns, sector under the name).
- Figures: `hub/insights.py` `movers()` adds them from the library's valuation basis (`state/library_state.json`, the
  same figures its P/E and P/S use), so the list agrees with the company page. A negative revenue (ADVIKCA) shows "–".
  Rows of 3 Dec were filled the same way at once (2,544 of 2,597 with market value, 2,353 revenue, 2,376 profit).
- Phone v91 (figures above ₹100 crore without decimals; each figure kept on one line).

## Thu 3 Dec 2026, ~23:45 IST: IPOs said "No issues open or announced" because NSE did not answer
- Owner: "why does it say no issues open or announced?" The list was empty, even "listed in the last year". NSE
  refused the 16:40 IST rebuild; `hub/insights.py`'s NSE reader returned nothing on a refusal, the IPO step read that
  as "no IPOs", logged "ok" and replaced the morning's list. The same could empty the ASM / GSM labels, the results
  calendar and filings (price bands and corporate actions failed the same evening, visibly).
- Cause fixed once: the reader now treats no answer as a failure; each of these lists keeps its last good copy when
  NSE does not answer (`prev`, the last published file), and the run log says "kept the last good copy". An IPO list
  with no listings in a year is refused as not real. The IPO page (phone and dashboard) shows when NSE's lists were
  read ("As of 08:05 IST · Fri 4 Dec 2026"). Phone cache market-hub-v89.

## Thu 3 Dec 2026, ~23:15 IST: touch a chart to read it
- Owner: "and touch and read to graphs".
- Phone company chart: touch or drag sideways to read the price at that point, with its change since the chart's first
  point ("₹1,041.88 +4.34% · Mon 16 Feb 2026 · since Thu 2 Oct 2025"; 1D shows the time only); a crosshair marks the
  point; lifting the finger returns to the latest price after 2.5 seconds. Up-and-down swipes still scroll the page.
  The minute refresh waits while a finger is on the chart.
- Phone NIFTY chart (Desk): a touch anywhere shows that day and its close; the axis reads "Mar 2026", not raw dates.
- Dashboard: every chart reads anywhere along it, not only exactly on its thin line (the bubble chart keeps exact hits,
  since a click there opens that company). The phone's profit charts already read on touch.
- Tested at 375 px on 1Y, 1D and 5D, and on the NIFTY chart; dashboard charts checked in the preview. Phone cache
  market-hub-v88.

## Thu 3 Dec 2026, ~22:45 IST: dates written as people say them, everywhere the check found them
- Owner: "fix the dates". The text check found 2026-09-30-style dates in sentences in five places; each line that wrote
  them is fixed, and the check now repairs any left over on the way to the phone.
- Company pages ("Data checks"): "BharatStock's latest quarter is Jun 2026, NSE's is Sep 2026" (`hub/nse_results.py`
  `period_why`; the 200 lines already saved are rewritten on the next library run); data notes "Results for the
  quarter to Sep 2026 are filed at NSE..." and "Latest results on file are for the quarter to Sep 2026"
  (`hub/data_health.py`).
- Research engine lines (`rg/earnings.py` earnings window "Tue 27 Oct 2026 to Tue 10 Nov 2026"; `rg/strategy.py`
  diagnostic note). Autopilot line from the trading machine (fixed in code earlier today; machine updated tonight).
- `hub/text_check.py` repairs a raw date in a sentence ("Wed 30 Sep 2026", ranges "... to ...") and reports it; the
  library file and its compact copy (which the dashboard and phone read) now pass the same check (they did not).
  Sector / industry name lists (`cls`) are labels and no longer reported as "the same line twice".
- Checked on every live file (24 site files, the library, its state, research logs): nothing left to look at.

## Thu 3 Dec 2026, ~22:00 IST: company page updates itself in market hours; BSE share counts for the last 53 companies
- Owner: "do 1,2 and 3" (release the live-price fix; company page updating itself; share counts from BSE).
- Company page, phone and dashboard: every minute in market hours (page open and in view) the headline price and the
  chosen chart range are fetched again and redrawn in place. The phone leaves the rest of the page alone; the dashboard
  skips a minute while a box is being typed in or the price-alert form is open, so nothing typed is lost. The relay keeps
  Kite prices 55 seconds in market hours (was 2 minutes for intraday, 30 for daily) and `app_stock` takes `chart_only`
  so the refresh does not re-read documents. Dashboard "Live" now shows the time too. Phone cache market-hub-v87.
  Cost: free; about 2-4 Kite requests a minute per open company page, only while one is open.
- Share count from BSE (`hub/bse.py` `shares`: full market value / last price, two free requests) for companies with
  none from the paid source or NSE's shareholding list. Checked: Reliance 1,353 crore shares (same as its NSE filing),
  Goodyear 2.31 crore, Hawkins Cookers 52.9 lakh, Elantas Beck 79.3 lakh, Abbott India 2.12 crore. `SHARES_VERSION` 2
  re-reads the 113 companies without a paid count once. METHOD.md updated first (369e1ae).
- Correction (found after the 22:00 run filled nothing): the 53 companies are not missing from NSE's shareholding list,
  as said at 17:30; NSE refuses their request (403) every time. The re-read stopped at that refusal before reaching
  BSE. `refresh_shareholding` now takes BSE's count when NSE refuses, keeping the error so NSE is tried again for the
  holdings. They are due again on the Fri 4 Dec 2026 06:15 run.

## Thu 3 Dec 2026, ~18:00 IST: day and week charts on the phone
- Owner: "in the charts on the phone, why i am unable to see day and week charts?" The phone's company chart offered only
  1M / 6M / 1Y / 5Y; the relay has served 1D (5-minute) and 5D (15-minute) prices since 11 Oct 2026, but only the
  dashboard asked for them. `docs/index.html` now has 1D and 5D buttons, the same as the dashboard.
- Before the morning Kite login they show the last week of daily closes, with the line "Daily closes for now. Prices
  through the day appear after the morning Kite login." (the dashboard's rule for the same case).
- Also fixed: opening another company while 1M (now also 1D / 5D) was picked left its chart blank; a range now shows
  "Loading…" while it loads, and a failed load is tried again on the next tap. Tested at 375 px before and after the login.
- `docs/sw.js` cache market-hub-v85.
- Found answering "will it show live pricing": in market hours the company page's price came from daily prices the relay
  kept for 30 minutes, yet was labelled "Live" with the phone's own clock. `relay/Research.gs` now keeps them 2 minutes
  in market hours and stamps the time it read them (`at`); the phone shows "Live · HH:MM IST" from that stamp
  (cache market-hub-v86).

## Thu 3 Dec 2026, ~17:00 IST: market value for companies the paid source gives no share count for
- Found checking Gainers and losers: 102 companies sat in no size group (Abbott India, Bajaj Holdings, Bayer CropScience,
  Go Digit, Canara HSBC Life among them) and had no market value or P/E on their pages; 113 in the library. Market value
  needs a share count, taken only from the paid source's results, which these companies lack.
- `hub/shareholding.py` now reads the total share count from the NSE shareholding filing the library already downloads
  (tested on GitHub against real filings: Reliance 1,353 crore shares, HDFC Bank 1,542 crore, Abbott India 2.12 crore);
  `hub/library.py` uses it for market value when the paid count is missing (splits and bonuses since applied), and
  re-reads the filing once for those companies (`SHARES_VERSION`, free NSE requests).
- Also found: NSE's shareholding list stops in 2018 for Abbott India and Bayer CropScience. A filing over 400 days old
  now gives the share count only; its holdings are never shown as today's.
- P/E for these companies still needs earnings per share from a source we have; not in this change.
- Result after the re-read (~17:30 IST): companies with no size group on Gainers and losers 102 -> 53 (Abbott India
  ₹58,138 cr Mid, Bajaj Holdings ₹1.37 lakh cr Large). The other 53 (Goodyear, Hawkins Cookers, Elantas Beck, Kovai
  Medical...) have no record in NSE's shareholding list at all; their count would have to come from BSE's.

## Thu 3 Dec 2026, ~13:00 IST: gainers and losers showed Tue 1 Dec all of Thu 3 Dec
- Owner asked to check the weekly / monthly gainers and losers. They were a day old (session 1 Dec, not 2 Dec): the
  08:05 IST insights build waits in the same GitHub queue as the stock-library batches, GitHub keeps only one waiting
  job per queue and cancels the older, and the chained library batches started that morning knocked it out.
- `insights.yml` now has its own queue and first waits (up to 45 minutes) for any running library batch, which also
  brings the day's prices. Re-run by hand at ~13:00 IST.
- A library batch failed with 403 on saving library.json after many saves in a short time; `hub/gh_put.py` now waits
  out GitHub's rate limit (403 / 429 saying "rate limit") and retries.

## Thu 3 Dec 2026, ~12:00 IST: every published line checked before it reaches the phone
- Owner, 3 Dec: "we cant keep fixing things for each stock separately. the reason for the mistakes need to be
  corrected." Cause: each reason line had its own number format and nothing read the finished text; the review looked
  at the top 8 only. Three slips reached the phone one after another ("0.0% pledged", "-0%", "within -0% of its 52-week
  high").
- New `hub/text_check.py`, run by `hub/site_data.push` on every file the phone and dashboard read (the one route all of
  them take): a signed zero ("-0%", "+0 pts") is repaired on the way; a missing value printed as a word (nan, None,
  undefined), "+-", a yyyy-mm-dd date inside a sentence, or the same line twice in one list shows as a warning on the
  run. Company filing text (NSE's own words) is left alone.
- Its first pass over all live files found three more, now fixed at the source: shortlist "quarter to 2026-09-30" ->
  "Sep 2026 quarter"; the autopilot's reason "evening of 2026-12-02: made 34941 per lot" -> "evening of Wed 2 Dec 2026:
  made ₹34,941 per lot" (`trader/autopilot.py`; on the trading machine after today's close); a company in two NSE
  series showed "ASM long-term (Stage I)" twice (`hub/insights.py`).
- Not covered: text the dashboard and phone pages compose themselves in the browser; those stay under the audit rule
  (CLAUDE.md, every row).

## Thu 3 Dec 2026, ~09:50 IST: worst-year profit line in words
- The phone showed "Worst yearly profit change in 10 years -0%" (Capri Global) and "+17%" (Caplin Point). Now "Profit
  rose every year for the last 10 years" or "Profit never fell more than 6% in a year over the last 10 years"
  (`hub/shortlist.py` WHY). Wording only.
- Same check on the rest of the list: "Profit grew in 100% of the last 10 years" no longer repeats "rose every year"
  beside it, and "within -0% of its 52-week high" (HAL) reads "at its 52-week high".

## Thu 3 Dec 2026, ~08:40 IST: pledge note wording
- The first live run showed "Promoters have pledged 0.0% of their shares" for Cholamandalam Financial Holdings (a pledge
  under 0.05%). Now reads "under 0.1%" (`hub/shortlist.py`). The note still shows for any pledge.

## Thu 3 Dec 2026, ~07:30 IST: Compounders list ranks steady growers first; banks judged as banks; every company that passes shown
- Owner, 3 Dec: "same 5-10 stocks, no logic why these names". Checked: the top 8 were led by Great Eastern Shipping,
  Indian Oil, National Aluminium and Shipping Corp, cyclicals that pass "profit grew 12% a year over 5 years" from a bad
  starting year and look cheap at the top of their cycle, while 25% of the score rewarded a low P/E. Pidilite, DMart,
  HUL, Polycab and Persistent passed every rule but ranked lower. Record since 10 Oct: 25 picks, 8 beat NIFTY, -3.2 pts.
- Score (`hub/shortlist.py`): new steadiness factor, 25% (share of years profit grew, worst one-year profit change,
  profitable years, worst ROE year, recent quarters); cheapness 25% -> 10%; quality 35% -> 30%; momentum 15% -> 10%. A
  company whose profit fell more than half in one year within ten is marked "cyclical" and loses 6 points. With profit
  figures for fewer than 8 of 10 years the steadiness score counts as average ("short record" note).
- New long-term measures (`hub/library.py` `longterm_values`): `profit_up_share_10y`, `profit_worst_fall_10y`, `roa`,
  `profit_years_10y` (79 measures). Companies with fewer than 5 group-level annual results use their own-company record
  (Nestle India; the source holds only 3 years for it, so it still waits).
- 10-year records that never loaded: 1,185 of 2,626 companies (HDFC Bank, ICICI Bank, SBI, Kotak among them) were read
  on 11 Oct when the source's history was thinner and kept no record until next year. Every company's annual results are
  read again once (`ANN_VERSION` 2, about one request a company, in the budget; the quarters are not re-read).
- Banks: bad loans (gross under 3%, net under 1% of loans) from the bank's own NSE filing and return on assets 1%+
  replace the operating-cash rule (`nse_results.verify` reads PercentageOfGrossNpa / PercentageOfNpa from the standalone
  filing; 34 banks checked: HDFC Bank 1.11% / 0.37%, SBI 1.39% / 0.36%). Other lenders skip the cash rules (they were
  all left out for "operating cash under 0.6x"). Lenders' quality score leaves out ROCE, margins, interest cover,
  debt/equity and cash ratios (a state bank's "ROCE" read 39%); banks are compared with banks on return on assets and
  net bad loans.
- Promoter pledge (owner): was 5% or less; now under 10% of the promoters' shares and not rising over the year; any
  pledge shows as a watch note. Asian Paints (10.4%, up 1.3 pts) still fails, as it fails on growth (6.5% a year over 5).
- Two per industry now uses BSE's finer industry (Banks, Capital Markets, Personal Care...): with the 22 broad groups a
  power exchange and one bank held back HDFC Bank and SBI under "Financial Services".
- Every company that passes is published (`lists.compounders.all`): phone Ideas > Compounders > "See all N that pass";
  dashboard Shortlist > "All that pass". The dashboard's Proven compounders screen uses the same bank rules.
- Tested before release on real data on a branch (`hub/diag_compounders_preview.py`, 4 runs, about 3,200 BharatStock
  requests): 92 pass (was 62); top 8 (momentum left neutral in the test) Muthoot Finance, Capri Global, IEX, Polycab,
  Caplin Point, HAL, Action Construction Equipment, SBI; Pidilite #25, HUL #28; National Aluminium #18, Indian Oil #41,
  Shipping Corp #39, Great Eastern Shipping no longer passes (profitable in under 90% of years).
- Phone cache market-hub-v84.

## Thu 3 Dec 2026, ~06:40 IST: saves to the private repo retried when GitHub refuses them (409)
- The 06:15 library run failed twice saving `library.json`: GitHub answered 409 Conflict because the research program
  commits to the private repo every few seconds at times (49 commits 06:10-06:28), and a several-MB save that crosses
  one is refused although the file did not change. Nothing retried, so the day's library (and the market screens' 08:05
  data) would have stayed on 2 Dec.
- New `hub/gh_put.py`: on 409 it waits and saves again with the file's current version. The library retries only while
  `library.json` is still the version it read (never overwrites another batch). Same retry for the siblings that had
  none: dashboard copy (`library_compact`), admin summary (`admin_publish`), expiry records (`expiry_tape`). The ICICI
  savers already had one (16 Nov).

## Thu 3 Dec 2026, ~06:05 IST: market screens (highs and lows, most active, circuits, indices, IPOs, corporate actions, results season) and price alerts
- Owner, 3 Dec: "what does every market app have that we don't?", then "1 to 7". Seven basics every market app has,
  built from NSE's own files only (`hub/insights.py`, in the morning insights run; data step pushed earlier as 17a1196 /
  15405d1).
- Phone: Ideas > **Market** (was "Movers"), a row of buttons for: Gainers and losers, 52-week highs and lows, Most
  active (last session's traded value), Circuits (NSE's price-band list: locked at the limit or touched it), Indices
  (169 NSE indices, day to year, P/E; tap one for its companies), IPOs (open with bids, coming, listed in the last year:
  issue price, first-day close, now), Dividends and splits (ex-dates, next 60 days), Results season (Sep 2026 quarter:
  how many reported, share growing profit and revenue on a year ago, by size and sector, still due). Dashboard: Market >
  Gainers and losers tabs, Market > IPOs, Sectors > Indices, Calendar > Results season / Corporate actions.
- Price alerts (owner's own levels, by email): above ₹X, below ₹X, or a move of X% in a day, set from any company page
  (phone and dashboard), listed with Remove in Settings / Email alerts. Checked in the relay's 5-minute market-hours
  watch (`relay/PriceAlerts.gs`, script property PRICE_ALERTS, up to 50); above / below fire once, a day move once a
  day; refused if the price is already past the level. They run even when watchlist move emails are off; they need the
  day's Kite login.
- Not shown: bonds, G-secs, REITs and InvITs in IPOs and corporate actions (a Power Finance bond had shown as an IPO).
  "Beat" in results season means growth on a year ago: there are no official estimates. NSE serves no member file for
  three indices (Chemicals, Capital Markets, Total Market); their rows say so.
- Phone cache market-hub-v83.

## Thu 3 Dec 2026, ~02:00 IST: Gainers and losers; splits filed without a date; share counts after a split
- New screen (owner: "daily, weekly, monthly, qtrly and yearly gainers and losers, filters for large/mid/small/micro";
  then "see how other websites show this and try to make a better version"). Phone: Ideas > Movers. Dashboard: Market >
  Gainers and losers. Every company that traded in the latest session, from NSE's closes (`hub/insights.py` `movers`, in
  the morning insights run): day, week (5 sessions), month (21), quarter (63), year (calendar), the same counts as the
  stock pages (checked: all 2,596 agree with the library's 1M and 1Y). Size by market value rank, as SEBI and NSE's
  indices group them: large the top 100, mid 101-250, small 251-500, micro below. Filters for sector too.
- Better than Groww / Trendlyne / NSE (compared 3 Dec): market breadth (up / down) and NIFTY's move for the same period
  on top; per company its price and marks that tell a real move from noise: 52-week high / low, heavy volume (3x normal,
  day view), thinly traded (under ₹1 crore a day), and demerger / rights issue / unexplained price jump inside the
  period (a demerger is not a crash: VEDL -65% on 30 Apr 2026); ★ on your holdings, watchlist and Shortlist. Top 10 on
  the phone and 25 on the dashboard, "See all" for the whole group; companies without a figure for a period are counted.
- The dashboard's plain-words search now uses the same sizes ("small cap" was under ₹5,000 crore, putting 359 companies
  in large); "micro cap" added.
- Splits filed without an ex-date: NSE lists some with "-" for the date (AvenuesAI's 10-to-1 consolidation of 19 Oct 2026),
  so they were never applied: its stock page read +711% over 3 months and a ₹42,516 crore market value (real about
  ₹4,250). The library run now looks into any one-day move above 50% left after the adjustment (a handful), asks NSE for
  that company's list once, and dates an undated split / consolidation / bonus that explains it
  (`corporate_actions.undated_factor`, `library.date_undated_actions`, state `undated_factors`, `jumps_checked`).
- Share counts after a split: market value and P/E used the last results filing's share count, so a split since then
  was off by its factor (JSW Dulux after its 22 Oct 10-to-1 split: ₹1,276 crore on a P/E of 3.6, about a tenth of both;
  12 companies affected on 2 Dec). The count is now scaled for splits after the filing (`library.shares_after`).

## Tue 1 Dec 2026, ~16:15 IST: research re-tests fixed; they had used up the GitHub allowance
- The 10:30 change (ideas reading a US close tested again) read the ideas' results files with the plain reader, but
  they are gzip-compressed: every read failed silently, so 0 of 2,452 were re-tested, and the research loop (up to 800
  ideas a run, runs back to back) fetched 3,200 files a run. That used up the account's 5,000-an-hour GitHub allowance
  at 15:41 (research runs then stopped on "403" reading the ledger; my own checks waited 11 minutes).
- Now the gzip reader (`hub/breeze_history.load_gz`), at most 200 files a run, and the first failed read ends the
  reading for that run. A file read once is never read again: the idea is re-queued (reads a US close) or marked.
- Checked on real files: the 2,347 older grid ideas were made before their family added the S&P condition, so they
  never read the US close and are marked without a re-test; Gemini ideas that do read it are re-tested.
- Day's trading (paper): expiry-day strangle +₹255 after charges (target at 12:09); then the evening pick (Gap Down
  RSI put) entered 12:09 and hit its stop at 12:16, -₹1,332. Day -₹1,077. Machine restarted 15:55 (gap fix live).

## Tue 1 Dec 2026, ~10:45 IST: opening gap from NSE's close; evening pick never lost in a sync
- Opening gap: at 09:30 it read +0.22% for a real -0.47% (NSE close 30 Nov 26,150.55; NIFTY opened ~26,030). IBKR's
  own previous close had not arrived, and the stand-in was the previous session's last minute, which IBKR freezes from
  15:15 (23 Nov finding): 30 Nov rose late (+2.1% day), so the stand-in was ~180 points low. Now NSE's official close
  from market.json (already on the machine) comes first (`trader/market.py` `last_close`, `trader/ibkr.py`). A wrong
  gap can wrongly sit out, or wrongly trade, the big-gap (0.8%) days. Takes effect at the restart after 15:30 today.
- Evening pick: at 09:50 the relay's read of site/match.json failed once, so the machine received no evening pick and
  no passed list and autopilot said "watching only" until the 10:00 sync. algo-sync now fills both straight from the
  private repo when the relay returns neither (`.github/scripts/strategies_fill.py`).
- Today: the expiry-day strangle entered at 10:01 as planned (26300 CE / 25700 PE, ₹699 premium); neither fault
  changed it.

## Tue 1 Dec 2026, ~10:30 IST: the US close is read the same way live and in back-tests
- Why: no trade on 26, 27 and 30 Nov. Autopilot picked strategies that need last night's S&P 500 ("FII Cash Outflow
  SP500 Drop Iron Condor", "Global Green Gap Down Short Strangle"), but FRED publishes it about a day late: in every
  morning copy of the diary from 20 to 30 Nov 2026 but one (1 Dec), last night's S&P was still blank at the open, so the
  rule read "not ready" all day. Back-tests read the figure, so they were scored on information the program never has
  at 09:15, and the market match chose on those results.
- Now (`trader/market.py` `us_figures`, owner: "YES FIX IT"): for both, the US close of the latest session at least two
  calendar days back that has the figure (Tue reads Fri, Wed reads Mon; US holidays skipped). Autopilot's journal shows
  the same figures with their session (`trader/autopilot.py` `us_close`).
- Research bot (`trader/research.py`): every idea that reads a US close (the flows family and Gemini ideas) is tested
  again under the new rule, under its own key, recommended ones first; its results file is replaced, so the evening
  market match reads the new figures as they come in. Other ideas are untouched.
- Self-test 275/275, with the real morning copies of 25, 26 and 27 Nov as cases.

## Fri 27 Nov 2026, ~07:45 IST: ICICI sign-in removed from the phone
- Owner: remove the ICICI sign-in button. The ICICI history download finished on Thu 26 Nov 2026 (413 expiries, none
  left); each new day's prices come from the trading machine's IBKR recorder, so the daily ICICI sign-in has no use.
- Phone Settings: the ICICI section, its status check and the sign-in return handling are gone (cache v81).
- `breeze.yml`: the 16:00 / 21:00 schedule is off, and the trading machine no longer starts it (`trader/kicker.py`).
  Without a sign-in each run failed and GitHub emailed an error. Manual runs still work after an ICICI sign-in; the
  relay's ICICI handling (`relay/Breeze.gs`) stays unused, not deployed again (no relay change).

## Tue 24 Nov 2026, ~11:30 IST: the trading machine now knows the exchange holidays
- Today (Guru Nanak Jayanti) is an NSE holiday, but the trading program made its 09:30 autopilot choice and showed BANK
  NIFTY's price as "down": the holiday list lives in `state/`, which is not in this repo, so the machine never had one
  and took every weekday for a session (the same for its expiry-day and next-session checks). algo-sync now copies
  `state/holidays.json` from the private repo to the machine, and `hub/holidays.load()` reads it again when it changes,
  so a running program needs no restart. No trade was placed today (IBKR sent no prices).
- `trader.ibcheck --minutes` (run by bt-worker-setup log_only): what one-minute NIFTY history and live price IBKR gives
  now -- it showed none for today, which is how the holiday was confirmed.

## Mon 23 Nov 2026, ~16:00 IST: no false "price feed down" at the close
- On 23 Nov the app showed NIFTY's price feed as down from 15:15. Not a fault: IBKR's NIFTY price stands still from
  15:15 to 15:30 every day (all of 17-20 Nov are recorded flat from 15:15); the price watch added on 20 Nov first ran a
  full day today. The watch now stops at 15:15 (`indicators.WATCH_UNTIL`); it still catches a dead price 09:16-15:15.
- Trading program restarted after the close (15:45), so this morning's opening-gap / US-close fix is live from Tue 24 Nov.

## Mon 23 Nov 2026, ~12:45 IST: "Trades to place yourself" on the dashboard while IBKR takes no program orders
- Owner: "till the problem with IBKR does not solve, suggest trades on the dashboard". `trader/summary.py`
  `suggestions()`: today's simulated fills as steps (time, buy / sell / buy back, option, lots, price, the stop-loss sent
  with an opening trade, why a closing one closed, still open or closed); only while orders are simulated. Sent to the
  relay every minute with the live figures (`kicker.LIVE_KEYS`), so the dashboard (refreshing every 30 s in market
  hours) shows a new trade within about a minute.
- Dashboard › Auto trading: a "Trades to place yourself" panel at the top; the header says "Simulated on IBKR prices"
  instead of "IBKR paper account". Released after the close (no relay push in market hours).
- Phone (owner: "yes add", v80): the same list at the top of Auto trading (one line a trade: action, option, price; time,
  lots, stop-loss or reason, open / closed underneath); the F&O card says "Trades to place yourself · N today".
  Checked at 375 px: no sideways scroll.

## Mon 23 Nov 2026, ~11:20 IST: autopilot's 09:30 reading had no opening gap and no US close
- First simulated day worked: autopilot read "expiry day" at 09:30, picked the expiry-day short strangle, sold NIFTY
  25950 CE at 17.15 and 25350 PE at 13.90 at 10:00 (stops recorded); +Rs 671 open at 10:50; prices live; app shows
  "Simulated".
- The morning input check found two blanks in every 09:30 reading (20 and 23 Nov): the opening gap (IBKR's previous
  close had not arrived; by 11:00 on 20 Nov it read -0.57%, which matches the recorded minutes: 25,514.30 close on 19
  Nov, 25,367.90 open on 20 Nov) and the US close (FRED publishes a day late, so the newest session row had none). The
  gap steers which tested strategy autopilot picks, so the 09:30 choice was made without it.
- Fixed: the previous close falls back to the last minute of the previous session; the US close is the last session
  that has one (with its date). Machine log (`log_only`) now prints the autopilot readings in full. Takes effect on the
  after-close restart (no restart in market hours).

## Sun 22 Nov 2026: trades simulated on IBKR's live prices (IBKR switched off program orders for India) (phone v79)
- IBKR's notice to the owner: API trading for IBKR India accounts is disabled while IBKR reviews SEBI's revised framework
  for API trading by retail clients (IP restrictions, order rate limits); no date to return. That explains the 20 Nov
  refusals (error 201). Prices still come through the API; only orders are blocked.
- Owner's choice (of: simulate / pause / another broker with real money): simulate. `trader/sim.py` (`SimIBKR`): the
  program fills its own orders on IBKR's live quotes, by the back-tests' rules: entries at the ask / bid (quote at most
  30 s old; a limit waits), stops at the bid / ask once reached, trailing stops follow the best middle price, options
  held at 15:30 on expiry day settled at their value against the index (or the next morning from IBKR's daily close),
  full Indian charges. The book is kept in `/opt/trader/sim_book.json`, so a restart forgets nothing.
- `trader/live.py` uses it unless `/opt/trader/ORDERS_AT_IBKR` exists (one file to go back when IBKR allows API orders
  again); the journal's "start" row says `orders: simulated`; the phone and dashboard show "Simulated" next to the
  trading status.

## Fri 20 Nov 2026, ~21:00 IST: a paper test order, to see what IBKR refuses (owner: "We can try a manual order")
- `trader/ordertest.py` (run by `bt-worker-setup.yml -f order_test=true`): on its own connection, paper account only,
  sends two orders that cannot fill (a far NIFTY call at Rs 0.05, one RELIANCE share at Rs 1), prints IBKR's answer and
  cancels them. Tells whether IBKR now refuses every order from the program, or only options. The trading program is not
  touched.
- Result, 21:37 IST: BOTH refused, "API orders for NSE instruments are not allowed" (error 201), before IBKR even
  queued them for Monday's open. So IBKR now blocks every order the program sends for NSE, shares as well as options,
  and limit orders as well as the earlier one; nothing was left open.

## Fri 20 Nov 2026, ~20:30 IST: an order IBKR refuses shows on the phone and dashboard (phone v78)
- Found in the evening check: autopilot's first trade (BUY NIFTY 23 Nov 25550 CE at 11:56, FII Cash Inflow Gap
  Continuation Call) was refused by IBKR: "API orders for NSE instruments are not allowed" (error 201). The journal had
  only "order"; the app showed nothing, and the strategy counted as done for the day. Orders on 16 and 17 Nov 2026 went
  through, so something changed on the IBKR side between 17 and 20 Nov; the cause is not yet established.
- `IBKR._on_error`: refusals (code 201) go to the journal ("refused": order, reason); `summary` keeps `status.refused`
  (time, contract, reason) for the day. Phone (F&O card, Auto trading) and dashboard (Auto trading, Strategies' machine
  line): "IBKR refused the 11:56 IST order (NIFTY 25550 CE 23 Nov): <reason>" in red.

## Fri 20 Nov 2026, ~07:15 IST: "No live prices" shown on the phone and dashboard (phone v77)
- Owner: "Email will not work when I am travelling or not, watching the phone. The error should appear on the app."
- `FeedWatch` (trader/indicators.py): each index's price is asked for afresh after 3 minutes standing still ("feed"
  journal rows: retry, then down after a second try, ok when it moves again). `summary` keeps `status.feed` (index ->
  since when) while it is down; it reaches the app within a minute through the live summary.
- Phone (F&O card and Auto trading) and dashboard (Auto trading, Strategies' machine line): "No live prices since HH:MM
  IST (NIFTY) · retrying" in red, ahead of the strategy line; it goes by itself when prices return.

## Fri 20 Nov 2026, ~06:50 IST: trading program asks for prices afresh after a reconnect
- Found while checking autopilot's first days: on Thu 19 Nov 2026 the program read NIFTY at one unchanging price all day
  (autopilot's 11:00 and 13:00 checks: "+0.00% since the open, efficiency 0.00") and BANK NIFTY not at all, so the
  day's strategy (FII Cash Inflow Gap Continuation Call) could never see its signal, and the opening-gap rule could not
  be checked. Cause: after the IB gateway's daily 06:30 restart the program reconnected but kept the old connection's
  price feeds, which never update again (journal: "cancelMktData: No reqId found" at 09:15). Wed 18 Nov read prices
  normally; why one day and not the other is not established, so both fixes below are in.
- `IBKR.reset_feed()` after every reconnect: index and option prices are asked for afresh (with the index's bars).
- `feed_frozen` (trader/indicators.py): an index price that stands still for 3 minutes in market hours, or never
  arrives, is asked for afresh and journalled ("NIFTY price stood still for 3 minutes; asked for it afresh").
- `bt-worker-setup.yml -f log_only=true -f journal_day=YYYY-MM-DD` shows any day's trading journal (it showed only today).

## Tue 17 Nov 2026, ~22:50 IST: Manual / Autopilot switch on the phone (v76)
- Owner: "can we turn on and off autopilot from phone". Until now only the dashboard's Strategies page could.
- Phone, Auto trading page: a Manual / Autopilot switch at the top (selected one in blue), asking for confirmation. In
  market hours the line under it waits for the trading machine's own confirmation, as the dashboard does; outside them it
  says when the change takes effect. Turning autopilot off goes back to the strategy in force before (STRAT_PREV).
- Relay `app_strategy_mode` (`appStrategyMode_`): reads the mode or switches it through `adminStrategyMode`, keeping the
  autopilot fallback set on the dashboard.
- Sibling fix: the phone's Stop trading no longer ends on "has not confirmed in 5 minutes" (removed from the dashboard
  earlier today); its confirm text says autopilot also lifts the stop.

## Tue 17 Nov 2026, ~10:40 IST: open positions count in today's, this month's and all-time profit
- Owner: "Unrealized gains and losses are not being reflected as this month's gain and this day's gain, etc. Needs to be
  fixed. Even the unrealized needs to be considered." Today already added open positions; This month and All time,
  the Daily and Monthly tables and the profit charts counted closed trades only.
- `algoAdj` (dashboard Auto trading, phone F&O card and Auto trading, v75): the open positions' current value (today.open,
  live every minute) is added to today's row, this month's row and figure and the all-time figure, marked "incl. open".
  Footnote: a closed trade counts on the day it closes; open positions count today at their current value.

## Tue 17 Nov 2026, ~10:20 IST: an unintended put at 10:00 (fill-idle bug) and its fix
- Autopilot's strangle sent its two sell orders at 10:00:01 (25650 CE at 1.85, 25050 PE at 3.00, filled 10:00:02-03).
  In that second the new fill-idle check saw "1 trade used, nothing held" (the orders were not filled yet), called the
  strangle done for the day and handed over to the evening match pick, which bought 1 lot of the 25350 PE at 43.55 at
  10:00:04 (an idea that failed the bot's tests; at most about 2,830 at risk). The selftests had no case for orders
  sent but not filled.
- `trader/autopilot.py` `is_done`: busy while any order is waiting to fill (`broker.working()`) or within 2 minutes of the
  strategy's last entry, besides open positions. Three new selftests (226/226). Owner: "do the fix now".
- Not restarted in market hours: a restart re-reads the IBKR-held stops but not the strangle's combined stop / target,
  which live in the program. The machine restarts with the fix after 15:30, once everything is closed at 15:15.

## Tue 17 Nov 2026, ~10:08 IST: switch confirmations fixed; the trading machine's state always under the switch
- Owner, on "Saved. The trading machine has not confirmed in 5 minutes; reopen this page later to see it." after turning
  autopilot on at 09:42: "dont like this". The machine had switched at 09:43:26 and picked the strangle; the page waited
  for it to report "autopilot" as its strategy, but it reports the strategy autopilot picked, so it never matched.
- Autopilot is now confirmed by the machine's own autopilot decision ("Trading machine confirmed autopilot · trading
  <name> · HH:MM IST"); no negative message at the end (after 20 minutes the wait just ends).
- A line under the Manual / Autopilot switch always shows the machine's state from its own record: "Trading machine:
  trading <name> (autopilot) · N open positions · HH:MM IST" (or watching / stopped), refreshed every 30 seconds in
  market hours, in both modes.
- Released at 10:08 in market hours on the owner's word ("release all changes now"); dashboard only.

## Tue 17 Nov 2026, ~10:05 IST: research bot tries entry times every 15 minutes, not three
- Owner, on why the strangle enters at 10:00: "nothing should be hard coded is all i am worried about". The research
  bot had tried only 10:00, 11:30 and 13:00 for the expiry-day strangle (10:00 won at every width; 11:30 and 13:00 broke
  even or lost; only "6 out, 10:00" passed the unseen months), 09:45 / 11:00 / 13:00 for the volatility condor and
  09:30 / 11:00 for the cheap straddle. `trader/research.py` ENTRY_TIMES: 09:20, 09:30, 09:45, 10:00, 10:15, 10:30,
  10:45, 11:00, 11:30, 12:00, 12:30, 13:00 for all three, so the data picks the time. More ideas tried also raises the
  bot's bar for "better than luck", as it should.
- Still judgement, to be tested next against the stored results: autopilot's check times (09:30 / 11:00 / 13:00), no
  new strategy after 14:30, the 5-trade minimum per market condition, the market match's 10 sessions / 5 stretches /
  3 of 5. The 0.8% opening-gap rule came from the 16-17 Nov tests (best of 0.5 / 0.8 / 1.0%).

## Tue 17 Nov 2026, ~07:40 IST: autopilot puts strategies that passed testing first; US close logged
- Owner: "Today is expiry, so why not turn on the autopilot now? ... shouldn't the autopilot also pick up the same one?"
  It would not have: autopilot ran the evening's market-match pick (an idea that failed the bot's tests) and the strangle
  could only fill time after it. Owner on the proposed order: "fix this too".
- `trader/autopilot.py` `first_choice` (match method, at each check and whenever the strategy in charge is done): first a
  strategy that passed the research bot's full test with a record in the market condition now (`fill_choice`); only when
  none qualifies, the evening pick with the opening-gap rule; never one already done for the day. On an expiry day that
  is the strangle. Tagged method unchanged (its fill still uses only passed strategies).
- US close test (owner: "US last close is relevant, we cant ignore completely"; 332 sessions, Dec 2024 - Apr 2026):
  correlation with NIFTY's opening gap 0.41; on normal-gap days the research ideas did no better or worse after a US
  move of 1%+ (t -0.98 / +0.58), against t -2.36 for a big gap; the strangle did best after US falls of 1%+ (7 trades,
  +2,731, 6 won). Skipping the match pick after US falls of 1%+ looked better (+14,256 vs +8,898 over 10 months) but on
  13 extra days, the best of four rules tried, and against the across-ideas result: not adopted. GIFT Nifty: the 27 Oct
  test already found the open holds ~90% of its move and nothing beyond it from 09:30. Every autopilot decision now logs
  the opening gap and the last US close (S&P 500, Nasdaq) so paper results can settle it; re-test in Feb 2027.
- Dashboard: the Autopilot box, mode line and the "Turn on autopilot?" box describe the order. Selftest 223/223.

## Tue 17 Nov 2026, ~07:30 IST: autopilot fills idle time with strategies that passed testing
- Owner: "if automode also takes only one trade at a time then whats the point? will it shift to new trade once the
  older one stops"; chose "A. Fill idle time. only with strategies that passed testing based on latest market condition
  at that time". Before, autopilot looked only at 09:30 / 11:00 / 13:00 and never moved on when its strategy was done.
- `hub/match.py`: site/match.json lists every idea that passed the research bot's full test, with its settings and its
  tested record in each market condition (from its trades); the relay sends it to the machine as `passed`.
- `trader/live.py` `fill_idle` (autopilot only, 09:30-14:30, not while stopped): when the strategy in charge is done for
  the day (nothing open, and its trades used or its entry window over; or nothing in charge), the market condition is read
  then and `trader/autopilot.py` `fill_choice` hands over to the passed strategy with the best tested profit per trade in
  that condition (at least 5 trades there, in profit); none, and it watches (looks again each hour). The 11:00 / 13:00
  checks never hand back to a strategy already done for the day. Journalled as an autopilot line with the reason.
- Today one idea has passed (the expiry-day strangle, 62 tested trades, all on expiry days): it can only fill an expiry
  day; other days stay idle until more pass. Autopilot box says so. Selftest 217/217.

## Tue 17 Nov 2026, ~07:40 IST: "Use this" ends in a start button; no duplicate copies
- Owner: "i dont see a final button to start trade"; "what if there is nothing new to save?"; "make this change
  immediately". Before: Use this opened the form, Save stored it ("the trading machine gets it in a minute or two",
  which read as if it were trading), and the start button (Trade this) was on a card further down; using the same idea
  again made a second copy.
- The strategy form: **Save and trade** (asks the Trade this question, "in place of <current>; autopilot turns off",
  saves, switches on, waits for the trading machine's confirmation) and **Save only** ("Saved, not trading. Press Trade
  this on its card to start it.", scrolls to and highlights the card). The strategy trading now keeps just Save. A line
  under the buttons gives its back-test result, or "Not back-tested on these settings yet".
- A strategy saved from a research idea remembers it (`idea`, relay `stratClean_`). Use this, Start from and the
  Back-tests page's Add to my strategies find an idea already saved (by idea, or name and settings for older saves)
  and show its card ("Already in your strategies") instead of copying it.
- Strategy cards show Trade this in autopilot mode too (it asks, and says autopilot turns off); before, the cards had no
  start button while autopilot was on.

## Tue 17 Nov 2026, ~07:10 IST: before the session the strip showed every change as 0.00
- Seen on the dashboard after the morning Kite login: NIFTY, BANK NIFTY, SENSEX, VIX, GOLD, CRUDE, USD/INR all "0.00"
  under "Close · Mon 16 Nov 2026". Before the session (and all day on a holiday) Kite gives the last close as both price
  and previous close. `quoteData_` now spots that (all three indices exactly unchanged) and shows the last session's
  quotes with their real changes, labelled by their own time; GIFT Nifty stays live for the phone's pre-open estimate.
  Such quotes are no longer kept as the "last good" copy. Same feed for the dashboard strip, Today's tiles and the phone.

## Tue 17 Nov 2026, ~07:25 IST: no sideways scrolling in the price strips
- Owner: "i dont like this scrolling to see the area on the right, show in 2 rows"; "its on multiple pages".
- Top price strip (every page but Today): wraps into rows instead of scrolling (two at a 1536-px screen with all 11
  quotes; three on narrower screens, never hidden). Short names there (USD/INR, FTSE, S&P FUT, NASDAQ FUT), text 11 px,
  search box 190 px ("Search a company…"); the "Live · HH:MM IST" / "Last quote · …" label sits under the % / Pts switch.
- Tile strips (Today's quotes and the other four `.strip` rows): split into even rows (two when they fit), with dividing
  lines where tiles meet (`fitStrips`, re-run whenever the page or window changes).

## Tue 17 Nov 2026, ~07:00 IST: "Stop trading" is the emergency stop
- Owner: "the stop trading button needs to square off all positions and take no fresh trades, its like the kill all switch
  for emergencies". Before, it only switched the strategy off and open trades kept running to their stops.
- Same button, same place, now red and shown in both modes: asks first ("Close all and stop"), then the relay records the
  stop (STRAT_KILL, `adminStrategyKill`; strategy off, autopilot off, logged, emailed). It reaches the machine within a
  minute in market hours (the per-minute helper's relay answer, `trader/kicker.py` `apply_kill` -> /opt/trader/KILL) and
  at once through algo-sync. `Engine.dash_kill` trips the kill switch: every position closed at market, nothing new.
- Lifted only by Trade this on a strategy or turning autopilot on; never lifts the day's loss limit or the STOP file.
- The page waits for the machine: "Trading machine confirmed the stop · N positions still closing", then "no open
  positions". "Switch off" on a strategy card still stops new trades only. Selftest 208/208.
- Phone v74 (owner: "it must be on phone also"): a red Stop trading under the figures on Auto trading (relay
  `app_strategy_kill`), asks first, then waits for the machine's confirmation the same way; the status line reads
  "Stopped: everything closed, no new trades".

## Tue 17 Nov 2026, ~06:50 IST: every switch shows the one in force in blue
- Owner (screenshot of the price strip's % / Pts): "must have the same blue highlighted style as to show which one is
  active. its on many pages to change everywhere". The shared switch style (`.seg`) on the dashboard and the phone, and the
  target / stop presets, now mark the selected option in blue with white text, as the Manual / Autopilot switch did.
  Phone v73.

## Tue 17 Nov 2026, ~06:40 IST: turning autopilot off brings back the strategy you had
- Cause of last night's lost strangle, from the dashboard's change log: "Autopilot on" 23:55, "Autopilot off" 23:56 (who
  clicked is not certain; Claude was driving the owner's dashboard around then). Turning autopilot on cleared the active
  strategy and turning it off did not restore it, so nothing was switched on for the expiry day.
- `adminStrategyMode`: autopilot on keeps the hand-picked strategy (STRAT_PREV); autopilot off switches it back on and logs
  "Back to: <name>". The "Turn autopilot off?" box says "Goes back to <name>."; the confirmation waits for that name.
- Strategies change log (owner: "over a period of time, it will occupy the entire screen"; "if someone needs full log it
  should show the option which opens in a separate window"): one line, the last change, with "See all", which opens the
  log in its own window (scrolls; the relay keeps the last 60 changes).

## Tue 17 Nov 2026, ~06:25 IST: a switch now shows the trading machine's confirmation
- Owner, on "Switched on. The trading machine follows in a minute or two.": "seems like a stale message with no clarity
  on the status". The page now says "Waiting for the trading machine to confirm…", reads the machine's own record every
  15 seconds, and shows "Trading machine confirmed · trading <name> · HH:MM IST" (or watching only / autopilot); after
  5 minutes without it, says so.
- `algo-sync.yml`: after writing new strategies it waits 45 seconds before copying the machine's record back, so the
  switch line is in that run's summary (outside market hours no later sync would carry it).
- The "Turn on autopilot?" box describes the method in force (Matches today's market by default, with the gap rule).

## Tue 17 Nov 2026, ~06:20 IST: the strangle had been switched off; email on every switch-off
- The relay's active strategy was cleared at 23:56 on 16 Nov (5 minutes after a relay deploy; cause not certain, possibly
  a stray click during dashboard checks), so the machine would have only watched on today's expiry. Found by the new
  `hub/diag_strategies` (diag.yml: what the relay sends the machine). The owner pressed Trade this at 06:14; the machine
  switched to the strangle at 06:15:03.
- `adminStrategyActivate`: switching a strategy off now emails the owner (like turning autopilot on).

## Tue 17 Nov 2026, ~00:40 IST: market match tested; big opening gap = sit out
- Owner: "signal at pre open is also very very relevant. so strategy selected at 4.30 pm yesterday may not work".
- Research bot: of 4,180 ideas only one passed its hold-back test (expiry-day short strangle, 6 out, the one running);
  so a "proven ideas only" pool would be that one strategy. The match picks from the rest; screens say so.
- Walk-forward of the exact pick rule (Jun 2025 - Apr 2026, 11 monthly picks, each from what was known that evening,
  held 21 sessions): +₹4,529 per lot; picking blindly −₹7,255; ahead in 7 of 11. Too few months to be sure.
- Opening gap (NIFTY open vs previous close, Dec 2024 - Apr 2026): on days with a gap of 0.8% or more (30 days) the
  average idea lost ₹92 a day against ₹32 on other days (t −2.3; 56% of ideas worse). Sitting those days out lifted the
  pick to +₹9,343. Switching to the idea that did best on past gap days lost more than blind picking: dropped.
  The running strangle did well on big-gap expiry days (+₹4,531 on 7), so the rule applies to the match pick only.
- `trader/autopilot.py` `match_choice(..., gap)`, `GAP_SKIP = 0.8`; `trader/live.py` `open_gap` (today's first NIFTY bar vs
  IBKR's previous close) at each autopilot check, so no separate 09:10 job is needed. Selftest 204/204.

## Tue 17 Nov 2026, ~00:10 IST: autopilot picks by "Matches today's market" (the default)
- Owner: "Matches today's market should be one of the option for auto mode. actually the default one".
- Autopilot box, Strategies: "How it picks: Matches today's market | Tagged strategies" (relay property STRAT_METHOD,
  default match; `adminStrategyMethod`, logged). Match mode runs the evening's pick from 09:30.
- The pick (`hub/match.py`): the highest total among ideas that made money after at least 3 of the 5 similar stretches,
  with its stored settings; sent to the trading machine as `match_pick` (`strategiesForBatch_`), used by
  `trader/autopilot.py` `match_choice` (watches if there is no pick or it is more than 4 days old). Selftest 202/202.
- Autopilot stays OFF (manual, expiry-day strangle). Before it runs this method: a test of a smaller pool (only ideas that
  passed the bot's hold-back test) and of an opening-gap rule (owner: the pre-open signal matters; big-gap days: run,
  skip or switch, decided by 3 years of ICICI minute data), each against picking blindly.

## Mon 16 Nov 2026, ~14:40 IST: ICICI download stopped by a save clash
- The 04:13 ICICI run saved 9 expiries, then stopped on "409 Conflict" saving SENSEX 2026-01-01 (another write to the
  same file at the same moment). The JSON save already retried such clashes (15 Nov); the compressed-file save
  (`hub/breeze_history.py` `save_gz`) did not. It now re-reads the file's version and retries (4 tries).
- The NIFTY 9 Nov week fill (`hub/breeze_fill.py`) was added after that run; it runs at the next ICICI download.

## Mon 16 Nov 2026, ~23:45 IST: "Matches today's market", every evening
- Owner: "i want such recommendations to decide. i cant keep asking you every day" (after choosing "Match today's
  market": how did the market behave over the last 10 sessions, which past stretches looked like it, and which strategy
  did best in the 30 days after them).
- `hub/match.py`, a step in the evening daily job: NIFTY's last 10 sessions (move, average daily swing, distance from
  the 50-day average), the 5 most similar past stretches (separate episodes), and the 5 research ideas that made the
  most in the 21 sessions after them (every idea with day-by-day results; read from a sparse copy of the private
  repo's state/bot/results). Writes site/match.json.
- Dashboard, Strategies: "Matches today's market" with "Use this" (loads the idea into a new strategy exactly as
  tested). Phone v72, F&O: the top 3. Relay `adminMatch`; 'match' added to the app files.
- One line on screen says it is a starting point: the same evening's walk-forward test found that choosing this way
  alone did not beat picking blindly; back-test before trading.
- Tonight's (Mon 16 Nov 2026): NIFTY +9.7% in 10 sessions, 8.3% above its 50-day average; most like the stretches
  ending 28 Apr 2025, 25 Mar 2025, 27 Jun 2025, 21 Apr 2026, 5 Dec 2024; best after them: FII cash inflow trend call
  buy (+₹25,836, 2 of 5), institutional futures short trend put buy (+₹25,204, 4 of 5).

## Mon 16 Nov 2026, ~23:15 IST: choosing a strategy by its recent results does not work (test)
- Owner: "based on last 10 days, is there a possibility to select the best possible strategy that has worked historically
  for a 30 day timeframe?" Walk-forward test on every research idea with day-by-day results (4,013 ideas, 348 sessions,
  Dec 2024 - Apr 2026), each rule choosing only from what was known on the day, then holding 30 days (21 sessions):
  best of the last 10 sessions: -₹3,871 a window, profitable 33% of the time; best of the last 30: -₹2,369, 41%; best
  since the start: -₹1,163, 34%; most similar past markets (NIFTY trend, swings, distance from its 50-day average):
  -₹2,699, 27%; the average idea: -₹715. Same picture holding 10 or 42 sessions. Recent winners were mostly lucky and
  gave it back; picking them did worse than picking blindly.
- Implication: autopilot's own way of choosing (the best back-test record in today's market condition) is the same kind
  of rule; it stays off. Strategies are chosen on the bot's full tests (unseen months), not on recent results.
- The test tool is kept outside the public repo (extras/test-tools/select_test.py).

## Mon 16 Nov 2026, ~20:00 IST: "Start from" picker on a new strategy
- Owner: "this should have the strategy drop down and search functionality to chose the bot identified or user saved
  strategy. in addition it should have the new strategy also". A new strategy's form opens with a "Start from" search:
  New strategy (blank), My strategies (a copy; back-test-only ones included), Research ideas (all searchable; the one
  that passed every test first, then by profit, each with its result; the best 40 matches shown, "N more: type to
  narrow"). Picking an idea loads its settings exactly as tested (stored per idea, relay `adminBotResult`).

## Mon 16 Nov 2026, ~17:30 IST: trading mode as one compact switch
- Owner: "This is occupying a lot of space. We can make it a simple switch with instructions changing depending on where
  the switch is." The two mode cards on Strategies are now one row: a Manual | Autopilot switch, one line for the mode in
  force (manual: what is trading, with Stop trading; autopilot: when it picks, details in the Autopilot box below), and
  the limits line. Moving the switch still asks first; nothing else on the row switches.
- Owner: "Whichever switch is on should be in blue color." The mode in force is solid blue (#2f5bea, white text) in both
  light and dark themes (white on the dark theme's lighter accent was too faint).

## Mon 16 Nov 2026, ~17:00 IST: "Data updated" shows the newest update, not the morning batch
- Owner: "why it is showing morning time? it should be till end of day market hours". The sidebar's "Data updated" was the
  daily batch's market-context time (08:13), though prices, auto trading, the library and insights update through the day.
  It now shows the newest of all of them, refreshed with every price update.
  Indian price checks after the close count as the 15:30 close (the prices do not change); US and European prices
  count at their own last-trade time, so an evening US update moves it (owner's choice).

## Mon 16 Nov 2026, 15:36 IST: dashboard release (held for market hours) and the strangle switched on
- Relay released after the close: Index options page removed and "Today's trade" on Auto trading; live profit (machine
  helper -> relay `algo_live`, screens refresh every 30 s, "Live · HH:MM IST"); strategy builder exit check, no
  ceiling with a trailing stop, target presets; audit fixes (session labels, Studies page, wording, Growth gates badge,
  borrowings in crore, fund holdings 100 a page, price strip scroll and % / Pts switch, Kite state for phone Settings);
  Shortlist Compounders only; Autopilot box refresh; strategy switch log and autopilot email; fallback confirm.
- Strategies page: the mode cards are no longer clickable as a whole (a click on empty card space opened "Turn on
  autopilot?" during my own checks); only the "Switch to ..." link switches. Starting a back-test no longer blanks the
  strategy list (`stDo` keeps the page's copy unless the answer is a full view).
- Owner: "activate a strategy now for tomorrow". The research bot's expiry-day short strangle (6 out, 10:00) was added,
  tagged "Expiry day", its back-test started, and switched on with Trade this (manual); machine confirmed 15:12:43.
  It enters Tue 17 Nov 10:00-10:10. Owner's ask for a last-hour-before-expiry strategy today: not possible untested in
  the last 15 minutes and only one strategy runs at a time; back-tested tonight instead.

## Mon 16 Nov 2026, ~15:05 IST: autopilot came back on at 11:16 and placed a second paper trade
- Owner asked about "Not heard from since 14:20". That was the page not refreshing (fixed by the 15:36 release); the
  program checked in at 14:50. But the machine's journal showed autopilot on again: 11:16:02 switch to autopilot with
  the test strategy as fallback, 11:16:04 bought NIFTY 25250 CE at 89.00, 11:16:07 sold at 88.95 (its exit time 11:00
  had passed), about -₹65 with charges; 11:17 and 11:20 autopilot with no fallback. Turned off again at ~14:58 (owner's
  earlier instruction); machine "watching only" at 14:59:50, file mode manual.
- Cause not provable: the relay kept only the current setting. Three changes within minutes fit keystrokes landing on
  the fallback list while I was driving the owner's Chrome (typing company names into search), but this is not proven.
- Now: every switch is logged with its time (relay STRAT_LOG, last 20, "Last change" on Strategies); autopilot turning on
  sends an email; changing the fallback asks for confirmation and does nothing unless autopilot is already on.

## Mon 16 Nov 2026, ~15:00 IST: bulk deals for 6 and 9 Nov filled; missed days now fill themselves
- Owner: "fill the bulk details". NSE's daily file holds only the current day, so the sessions the daily job missed
  (6 and 9 Nov, when GitHub started it hours late) were lost. `hub/bulkdeals.py` now fills any trading session of the
  last 90 days with no stored deals from NSE's history service (`historicalOR/bulk-block-short-deals`, through a
  Chrome-like connection), every run.
- The service's JSON answer stops at 70 rows (13 Nov: 70 of 136); its CSV download has every deal, so the fill uses
  the CSV. 6 Nov: 96 deals, 9 Nov: 76 (first filled at 70 each from the JSON, then read again in full).
- New `bulk-deals.yml` (by hand; `refill` input to read chosen sessions again). Checked: every session 6 Oct - 13 Nov is
  stored (27 days, 3,407 deals); the 16 identical-looking rows are separate trades by unregistered clients (stored as
  OTHER). The first registry buy recorded: 6 Nov.

## Mon 16 Nov 2026, ~14:45 IST: Emerging list removed from the Shortlist
- Owner: "remove the growth screen from the shortlist", after the back-test showed its gates pick winners no better
  than a coin toss (48-51% at every gate count and company size, 2016-2026).
- `hub/shortlist.py`: Compounders only. Emerging's open picks are closed at the day's prices in the track record and
  its final record stays visible, marked "removed". The growth screen itself stays on Screens.
- Dashboard (with the 15:36 release): Shortlist intro, figures and tabs Compounders only; Today's Shortlist panel shows
  the top 6 compounders. Phone v71: Ideas tab Compounders and Watchlist; the Emerging record tile is gone.
- The data file changes at the next library run (06:15); the screens ignore the old Emerging list until then.

## Mon 16 Nov 2026, ~11:30 IST: second audit pass and the owner's own finds
- Owner: the price strip on every dashboard page hid CRUDE (and USD/INR, DAX, FTSE, US futures, the time) under the
  search box, and had no points / % switch. The strip now scrolls sideways instead of fading out, and has the same %
  / Pts switch as Today (one setting for both). My first audit missed this; it is on every page.
- Stock report Scorecard: "Borrowings vs a year ago" was shown as a percentage of a rupee figure
  ("+1,46,19,00,00,00,000.0"); now crore with a sign (Titan +₹14,619 cr).
- Fund holdings: BharatStock sends 20 a page; the relay read 5 pages (100 of Titan's 415 schemes) and the batch 20
  pages (372). Both now ask for 100 a page (`relay/Funds.gs`, `hub/multibagger.py` `_pages`), fewer requests too.
- AI summaries: Titan's report showed its Q1 call (11 Aug) with the Q2 transcript filed on 11 Nov; the daily job only
  walked the growth screen by rank. A newer transcript of an already-summarised company now goes first; documents are
  kept once per file name (NSE lists some under both .com and .in, which also pushed older transcripts out).
- Auto trading kept showing the last autopilot reading ("Autopilot · Trend up") after autopilot was turned off; a
  switch to manual and each new day clear it (`trader/summary.py`; test added, 199/199).
- Autopilot turned off (owner); nothing trades until a strategy is switched on.
- Growth screen size limit (owner: "go ahead"): back-tested first (`hub/backtest_multibagger.py`, results split by
  size; 2,246 companies, 29,152 dated checks 2016-2026, 4,689 BharatStock requests). Share beating the typical stock
  over 1 year: 0 gates 48%, 1 gate 51%, 2 gates 51%, 3 gates 50%; the same ~50% under ₹20,000 cr, over it and under
  ₹5,000 cr; average excess return falls as gates rise. The 4th gate could not be tested historically (no observation
  passed it). A size limit would not help: the gates show no edge at any size. Not added; the screen's future is the
  owner's call. Caveat: today's listed companies only (survivors).
- Phone Settings said "Log in to Kite" on a day Kite was logged in (ICICI already said "Signed in today"); it now reads
  the relay's Kite state (`app_kite_status`): "Logged in to Kite today at HH:MM IST", or "Kite turned down today's
  login" with the button. Phone v69 (the relay part goes out at 15:36; until then Settings is as before).
- Titan's AI summary is now its Q2 call (11 Nov).
- Phone stock page labelled today's still-forming price bar "Close · Mon 16 Nov 2026" at 14:20; in market hours it now reads
  "Live · HH:MM IST" (phone v70). Also checked this pass: phone stock page, phone Settings.
- Also checked this pass, no errors: Screens (Proven compounders, Build a screen), stock report Ownership.

## Mon 16 Nov 2026, ~10:45 IST: full audit of every dashboard page and phone tab (owner: "do a thorough check of each page and each section")
Covered, on real data in the owner's signed-in Chrome during market hours: dashboard Today, Portfolio, Shortlist (four
tabs, Watchlist), Screens (Early multibaggers), Rankings, Companies, Sectors (table, heatmap), Compare measures, What's
new (five tabs), Calendar (three tabs), Option ideas, Expiry meter, Positioning, Paper trading (three tabs, the open test
trade), Back-tests (both tabs), Data and settings (five tabs), a stock report (Titan: overview, peers); phone Home, Brief,
F&O, Ideas, Desk. Not covered this pass: Screens' other two tabs, stock-report Ownership / Scorecard / AI summary, the
phone's stock report and Settings, and the before-Kite-login and holiday states.
Fixed:
- **ROE and ROCE were the latest quarter x 4** (`hub/library.py`), so one bumper or one-off quarter read as a high return
  and lifted Shortlist ranks (IOC 37.4%, profit +175% in the quarter; Titan 52.4%). Now the last four consecutive
  quarters (x 4 only when four are not there). METHOD.md first. Every company re-fetched once (VAL_VERSION 3, ~2,600
  of the 9,000 a day) so the whole library is corrected at the next 06:15 run.
- **"Today" labels on last session's moves**: the Sectors heatmap ("Today", stamped 08:06 Mon while showing Friday's
  moves, mostly red on a +0.7% morning), the phone's "Industries today" and both Volume spikes lists. insights.json now
  carries `session` (the trading day of the moves); labels read "Last session" / "Close · Fri 13 Nov 2026".
- **Investor registry: all 23 "unconfirmed", so "Registry buys" was 0 every day.** The registry's rule (confirm once a
  filing matches) was never applied. An investor found by exact alias in a shareholding filing (16 of 23) now counts
  in bulk deals and shows as confirmed (`hub/bulkdeals.py`, `hub/admin_publish.py`).
- **Duplicates**: one filing listed twice in What changed (NSE gives the same PDF under nseindia.com and nseindia.in;
  `hub/digest.py`); one insider alert per person, side and day, none for amounts rounding to ₹0.00 cr (NINSYS showed 3,
  UNIECOM "bought ₹0.00 cr"; `hub/insights.py`).
- **Words**: Rankings "Composite = their average" (it is that average rated 0-100 against all companies); "1 trades";
  "BANKNIFTY" / "Bank NIFTY" -> "BANK NIFTY"; insider "₹0.00 cr" -> "–"; the back-test box said "one leg" though
  combinations are supported; the stock badge "Multibagger 4/4" (Titan, ₹4.3 L cr) -> "Growth gates 4/4" (the four gates
  have no size limit; whether to add one is the owner's call); Data and settings "Back-tests" (raw "hit pct", "z vs
  baseline", "true") -> "Studies" in plain words.
Checked and not errors: BANK NIFTY's estimate record matching NIFTY's (own figures, same counts by chance); the big
ownership moves in What's new (EPL, RBA, AQYLON: other holders moved the other way, consistent with block sales /
takeovers); the expiry meter's 146 (both screens). Open: the morning call was not made on 9 and 12 Nov (GitHub's late
starts, before the on-time starter of 14 Nov) - check the 09:00 call on Tue 17 Nov; bulk deals for 6 and 9 Nov were
not collected in the same week - a back-fill needs NSE's history endpoint, tested from GitHub.
Dashboard parts go out with the 15:36 relay release; phone v68 now.

## Mon 16 Nov 2026, ~10:15 IST: strategy builder refuses exits that work against each other
- Owner, on the test strategy (stop 25%, target 25%, trailing stop 10% from +20%): "how does this target and trail stop
  loss make sense?"; "correct all such errors"; "do setup trades that make sense" (100% was only an example, not a
  rule). The trailing stop could only act between +20% and +25%. My set-up; the builder let it through.
- Owner, next: "Once it meets a certain percentage and we have a trailing stop loss, we should just keep the upper
  ceiling open. Let it multiply 10 times." So: with a trailing stop there is no profit ceiling. `trader/engine.py`
  ignores the target once the trailing stop has taken over (single options and multi-leg positions; back-tests use the
  same code); the builder drops a target above the trailing start at Save, labels the Target row "not used with a
  trailing stop: no ceiling", and cards / summary say "no ceiling". Tests: 198/198 (4 new).
- `stExitCheck` (relay/AdminPage.html), shown in the summary and checked at Save. Refused, with the reason: a target at
  or below the trailing start (it closes the trade before the trailing stop can act), a trailing distance as wide as
  the gain it starts at (a trailed trade could still close at a loss), a selling target above 100% (the most kept is
  the whole premium). Warned: a buying target no bigger than its stop-loss (no trailing stop).
- Analyst note: options move 10% in minutes; a 10% trailing distance can shake a trade out early. Wider distances
  (20-30%) are worth back-testing before choosing.
- Target presets: buys 0 / 50 / 100 / 150 / 200% (slider to 300%); sells 0-100%. The back-test query (relay/Backtest.gs)
  asks Gemini for exits that fit together the same way.
- The test strategy now: stop 25%, trailing stop 10% behind from +20%, no target (no ceiling). Today's open trade keeps the exits it
  started with.

## Mon 16 Nov 2026, ~10:00 IST: live profit on Auto trading (dashboard and phone)
- Owner: "update the PnL fields in autotrading for both laptop and mobile live instead of 10 min". The trading program
  already marks its profit every minute; only the GitHub copy (algo-sync, every 10 minutes) made it late.
- `trader/kicker.py` (the machine's once-a-minute helper, already holding the relay key) now also sends the program's
  latest summary in market hours (09:14-15:50): status, today, month, totals, open positions, working orders, built by
  `trader/summary.py` from the journals. The trading program itself is unchanged and not restarted.
- Relay `?mode=algo_live` (RELAY_KEY) keeps it in the script cache for 6 hours; `appData_` lays it over site/algo.json
  when newer, so the phone and dashboard get it through the same call. Day-by-day lists stay from algo.json.
- Dashboard Auto trading and the phone's F&O tab / Auto trading page fetch again every 30 seconds in market hours while
  on screen ("Live · HH:MM IST"); a failed refresh keeps the figures shown. Phone v67.
- Cost: free (about 380 relay calls a market day from the machine). Tests: `trader.selftest` 194/194 (4 new).
- Released in two steps: phone and helper code at ~10:00; the relay and the machine update after 15:30 (no relay change
  or machine update in market hours).

## Mon 16 Nov 2026, ~09:50 IST: Auto trading said "Not heard from since 08:30" while the program was running
- Owner's screenshot. The program was checking in every minute (journal), but `trader/summary.py` saved the summary
  only when something other than the time changed, or once an hour; the screens warn after 15 minutes of silence, so a
  quiet watch-only morning always looked like an outage. In market hours the check-in is now saved on every sync.
- Its times were also UTC (GitHub's runners): "As of 03:01 IST" was 08:31 IST, and "today" was the previous day until
  05:30 IST. Now IST.

## Mon 16 Nov 2026, ~09:30 IST: index option trades removed (they lost money); "Today's trade" on Auto trading
- Owner: "what is the relevance of this tab now?" ... "the data needs to speak". Tested the Option ideas > Index options
  trade (`hub/fno.py`: iron condor just outside the forecast's 80% band, or a spread when the band leans) on the ICICI
  one-minute option prices, every session 1 Jan 2024 - early Nov 2026: band from the previous close (walk-forward, as
  live), legs at the 09:30 prices, 0.5% slippage a leg, Zerodha charges, held to expiry. Per lot at today's lot sizes:
  NIFTY 158 trades, 68% won, -Rs 80,543 (2024 alone, the year with every strike stored: 123 trades, -Rs 52,564); BANK
  NIFTY 39 trades, 69% won, -Rs 9,693. One trade a week: NIFTY -Rs 41,745. The band itself is honest (78% of expiry
  closes inside, aim 80%); the premium outside it does not pay for the breaks. Limit: in 2025-26 the stored strikes
  are near the money, so many days could not be tested.
- Removed: `hub/fno.py` and its daily step, the dashboard's Index options page, the phone's index suggestions (phone
  v66), the brief's F&O section (`hub/narrate.py`), the health check's fno.json row; the relay serves the stock screen
  only (`adminFno`).
- Added: a "Today's trade" panel at the top of Paper trading > Auto trading: the strategy the program runs today (or
  "No trade today") and its latest back-test record (trades, % won, profit after charges, sessions, date tested), marked
  "Made / Lost money in its back-test" or "Not back-tested yet".
- The NIFTY 50 stocks tab stays until it is tested the same way.

## Mon 16 Nov 2026, ~06:15 IST: no "Ideas from Gemini" type
- Owner: "ideas from Gemini cannot be a category". Gemini's ideas are now filed under the type of trade they are
  (`trader/research.py` `type_of()`, by the words of the idea's name; the 84 so far: fades 15, global/FII cash 20,
  trend 17, rich volatility 17, positions 13, put-call ratio 2, cheap volatility 1). Old ledger records are re-filed in
  the report; new ones are filed when proposed.
- Type names widened to fit what is in them: "Sell options when volatility is rich", "Fade large opening moves",
  "Follow trend days", "Follow FII and trader positions", "Follow FII cash and global markets".

## Mon 16 Nov 2026, ~05:45 IST: Research ideas get their own tab
- Owner: "the ideas need to have its own tab inside main back test tab ... filter ... pagination and arranged in a nice
  manner by types" (3,780 ideas after the research machine's first night).
- Back-tests > **Research ideas** (`#ideas`): counts; what passed every test (Add to my strategies, trades day by day);
  one card per type (tried, passed, best profit; tap to filter); the list 25 a page with page numbers, search, result
  (passed every test / passed the first test / failed), index (NIFTY / BANK NIFTY) and sort (profit, unseen months, won,
  trades, newest). Each row shows its settings in words (ideas with the same name differ by stop, target, etc.).
- The Back-tests tab keeps one line with a link. `trader/research.py` report: each idea's index and settings.
- Fixed on the way: an idea's details failed on this tab when your strategies were not loaded yet.

## Mon 16 Nov 2026, ~05:15 IST: NIFTY 4-5 Nov 2026 option minutes from ICICI
- Checked what is stored since the owner's files end (30 Oct): IBKR day files for every session 2-13 Nov (10 Nov a
  holiday), both indexes. One gap: NIFTY's 9 Nov expiry week. By the 14 Nov backfill IBKR no longer served its options,
  and the ICICI download holds only 6 and 9 Nov, so 4-5 Nov had no option minutes and the week was not usable.
- `hub/breeze_fill.py`: fetches 4-5 Nov for that expiry's 100 contracts (100 requests) and writes the week file;
  runs first in every `breeze_history` run until done, when the day's allowance covers it.

## Mon 16 Nov 2026, ~04:45 IST: IBKR sign-in check that repairs itself
- Found while answering "where is the daily IBKR login?": after IBKR's Sunday reset (Sun 15 Nov, 17:47 IST) the gateway
  lost its link to IBKR (1100) and then refused connections ("Paper trading disclaimer must first be accepted", 10141).
  It stayed that way until restarted at 04:21 IST today; then it signed in with the stored paper login at once
  (NIFTY last close 25,144.30 on 13 Nov read back).
- `trader/ibcheck.py`: read-only check (paper account, NIFTY's last close; no account number printed). `--repair`
  restarts the gateway and checks again. `ibguard.timer` runs it at 06:50, 08:20 and 08:50 IST on weekdays, so a
  signed-out gateway is fixed before 09:15 without the owner.
- `bt-worker-setup.yml`: `restart_gateway` input (outside market hours only); `log_only` now shows the trading program,
  the gateway and the sign-in check.

## 2026-11-15

### Research bot: drill-down, Gemini ideas fixed, a temporary research machine (Sun 15 Nov 2026, evening)
- Drill-down (owner: "see the day wise trades and results ourselves"; "how the strategy was built for each idea"):
  every tested idea's full result is saved (`state/bot/results/<key>.json.gz`, ~6 KB: its exact settings, every day,
  every trade with legs, the period it was chosen on and, when reached, the unseen months). Back-tests page > Research
  bot > What it has tried: every idea, most profitable first, filter by family; tap one for how it was built, the
  verdict, the profit charts, months, a new day-by-day table and all trades. Ideas tested before this are run again
  (same rules) so all of them have details. Relay `adminBotResult`.
- Back-test results anywhere now include "Day by day". Fixed: the Back-tests page never drew its profit charts.
- Gemini ideas: none had ever been added. Cause (the new log): Google answered 503 "busy" and the bot gave up silently.
  It now tries 3 times over ~1.5 minutes and says in words why an idea was dropped (`--ai-probe` to test).
- Research machine (owner): `market-hub-research`, AMD 8 OCPU / 24 GB on the Oracle trial credits (~US$0.38 an hour,
  ~US$220 to 9 Dec, within SGD 400; a trial account is never charged unless upgraded). AMD, not Ampere: if the trial
  ended with more Ampere than the free allowance, Oracle would disable every Ampere machine, the trading machine
  included. Runs the bot back to back, 14 ideas at a time (`infra/trader/research-loop.service`); the trading
  machine keeps its evening runs too (so it never looks idle to Oracle's reclaim rule); both add to one ledger
  (merged saves). Deleted on Wed 9 Dec 2026 22:00 IST by the trading machine's clock (`oci-research-delete.yml`).
  `oci-research.yml` create / setup / status / log / delete.

### Diary figures from 2023, official sources only; news left out (Sun 15 Nov 2026)
Owner: back-fill the diary from 2023; then "leave out the news, it may distort the data if it is erroneous" and "use
only things that are 100% reliable". Strategy signals now use only official data, each from one source for history
and for every day after:
- `hub/diary_history.py` -> `state/market/diary_history.json`: NSDL's confirmed daily FPI net equity buying and its
  dollar rate (fpi.nsdl.co.in archive, one request a month; 931 reporting dates, 2 Jan 2023 - 13 Nov 2026) and FRED's
  S&P 500 / Nasdaq changes (971 sessions). `diary-history.yml` for back-fills; a step in the daily job after that.
- DII flows: NSE's daily figure from 14 Nov 2026 only (no official history exists).
- Removed from strategies, the bot, the form, the relay and the AI reader: the morning news score (GDELT's archive was
  unreliable -- regional general news, throttling; Google News has nothing before recent months), and the diary's gold
  and crude changes (an 18:05 snapshot while MCX still trades, not a close). The news-history module and its machine
  timers were removed. Gold and crude can come back from MCX's official daily closes.
- The daily brief keeps its own news summary and RSS score (reading only).
- Gold and crude back (owner, 15 Nov 2026), from MCX's official daily bhavcopy (futures, one request a day, 2023 on):
  each day the most-held GOLD / CRUDEOIL contract and its own close against its own previous close, so a contract
  roll never shows as a move. Checked: 3 Jan 2023 gold Rs 55,530 / 10 g, crude Rs 6,475; 13 Nov 2026 crude Rs 8,369
  +0.83% (the live diary's snapshot said +0.87%).

### Back-tests: real trading costs, measured (Sun 15 Nov 2026, morning)
The research bot's first run (61 ideas, none passed) showed trend-day spreads losing with striking uniformity. Traced
(BANK NIFTY, 15-min range break up, Sep-Nov 2025): the prices were right, the cost was not. Each fill was charged the
larger of 0.10 or 2% of the price (hub/rule_test.py's research setting): about Rs 10 a unit on a Rs 490 option, four
fills a spread, ~Rs 1,000 a trade on BANK NIFTY -- about the size of each loss.
- Measured on the IBKR record of 2-13 Nov 2026 (9 sessions, ~125,000 NIFTY and ~148,000 BANK NIFTY minutes, strikes
  within 2%): half the bid-ask gap was a median 0.14-0.23% of the price on NIFTY, 0.18-0.24% on BANK NIFTY; 1 minute in 10
  above ~0.3-0.5%; no wider in the first quarter hour.
- Back-tests now charge the larger of 0.10 or 0.5% a fill (`trader/replay.py` slip(), 2-3x the measured median; older
  years cannot be measured). hub/rule_test.py keeps its own setting.
- Same trace after: -Rs 17,864 over 39 trades (5 won) instead of -Rs 55,932: still a losing idea, but no longer by 3x.
- Every back-test result changes (the dashboard's saved results show the old cost until run again). The research bot
  re-tests ideas judged under the old cost (ledger "cost" version 2); earlier tries still count towards its luck bar.
- Also: the 00:10 ICICI download stopped after 16 expiries when the IBKR recorder wrote the shared progress file at the
  same moment (GitHub refused the second write, 409); `save(..., merge=True)` now re-reads, merges and retries.

## 2026-11-14

### Strategy bot, step 2: multi-leg positions (Sat 14 Nov 2026, night)
- Strategy builder > What to trade > Structure: One option, Straddle, Strangle, Iron condor, Spread (call / put, debit /
  credit). Legs are set in strikes from the at-the-money strike (`trader/strategies/rules.py` structure / legs_of).
- The engine treats the legs as ONE position (`trader/engine.py` _manage_groups): all legs pass the safety limits
  together or none is sent; bought legs (wings) go first; once all are filled it is managed on the COMBINED profit:
  stop-loss, target and trailing stop as % of the premium received or paid, or in rupees, and the exit time; closing
  buys back the sold legs first. A leg not filled within 2 minutes, or one that leaves early, closes the rest: never half
  a structure. Bought legs carry no stop (they cap the sold legs); sold legs of a straddle / strangle (no wing) carry an
  emergency stop at IBKR at 3x their price, which works even if the machine is down.
- Trades summary: the legs of one position show as ONE trade (legs kept for detail; profit summed). Back-tests report
  days the signal fired but a leg had no price at that minute (a strike beyond the stored range, or not traded yet).
- Real-data check (iron condor, NIFTY, sold 3 strikes out, wings 3 further, 09:30 on the last 2 days before expiry, 50%
  target / 100% stop, Jun - Nov 2026): 36 trades, 20 won, -Rs 9,118 after charges; 10 signal days had a leg without a
  price. Strikes checked against the index (NIFTY rallied 22,750 -> 25,000 from 27 Oct to 9 Nov 2026 in both the ICICI
  minutes and the NSE closes).
- Found and fixed: the relay's strategy cleaner (`relay/Strategy.gs`) did not know the step-1 market signals and event
  days, so saving a strategy would have dropped them silently; it now keeps them and the structure.
- The English reader (Gemini) builds structures ("short straddle", "iron condor 200 points out", "bull put spread").
- Tests: `trader.selftest` 181/181 (14 new: all legs or none, wings first, combined stop, shorts closed first, one
  trade in the summary, strangle / condor / spread legs, emergency stops).

### Strategy bot, step 1 finished: market history and market signals (Sat 14 Nov 2026, ~23:00 IST)
- `hub/market_daily.py` -> `state/market/daily.json` (private): every session from 3 Jan 2022, from NSE's free
  end-of-day files (F&O bhavcopy, participant-wise open interest, all-index closes): India VIX and its 1-year
  percentile; FII / retail / DII / pro net long share of index futures, calls and puts; for NIFTY and BANK NIFTY the ATM
  implied volatility (Black-76 from the ATM call and put closes of the nearest expiry with 2+ days to go) and its
  1-year percentile, put-call ratio (near expiry within 3%, and all expiries), option OI and its change, max pain,
  walls. Backfill: `market-daily.yml` (chains itself, ~500 sessions a run); each evening: a step in `daily.yml`.
  First check (28 Jan 2022): VIX 20.7, NIFTY ATM IV 28% (the week of the budget), FIIs net short 20% of index futures.
- Strategy signals (`trader/market.py`, "Compare any two data points" > Market): yesterday's close values of VIX, VIX
  percentile, ATM IV, IV percentile, put-call ratios, OI change, FII futures / calls / puts, retail and pro futures.
  Always the PREVIOUS session's figures (known before the open), so a back-test cannot peek; the same in back-tests
  (table loaded only when a strategy uses it) and live (algo-sync copies the last 30 sessions to
  `/opt/trader/market.json`). New "Event day" signal: only on / not on RBI policy, budget and election-result days
  (`hub/expiry_history.py` EVENTS, now with the RBI days 4 Dec 2026 and 5 Feb 2027 from RBI's FY27 schedule). The
  English reader (Gemini) knows them ("when IV percentile is above 70", "avoid RBI days"). Put-call ratio and OI
  change are no longer greyed out; VWAP still is.
- Tests: `trader.selftest` 167/167 (new: the day's own figures are never used; holidays skipped; event days;
  cleaning).

### Back-tests say what is happening, and a worker restart no longer loses one (Sat 14 Nov 2026, ~22:15 IST)
Owner: "Running... this refreshes by itself" gave no way to tell what was going on. Cause found: the owner's "Gap Down and
Open Recovery" test was handed to the trading machine's worker, and the worker was restarted by tonight's machine
updates (`bt-worker-setup.yml` restarts it); the job had already left the queue, so nothing ever finished it.
- The relay keeps each job handed out (`BT_RUNNING`) with its progress; the worker reports "n of N expiries" every 10
  and the end (`?mode=bt_progress`). Stopped mid-run (systemd), the worker puts the job back at the front of the queue;
  a job silent for 4 minutes is put back by the relay (at most twice).
- The page (`adminBacktestStatus`, polled every 3-5 s): "Starting..." / "Waiting its turn" / "Running on the trading
  machine - 20 of 120 expiries" with a progress bar and a clock, or "Running on GitHub - usually 2-5 minutes"; on
  finish the results open marked "just finished" and the list's Results button turns green; "This back-test did not
  start - Run again" when it is neither queued nor running; it keeps waiting as long as progress keeps coming (a first full-history run on the
  machine took ~15-25 minutes while the recorder backfill ran); "No progress for a long time - Run again" after 20
  minutes without any.
- Fixed with it: a new run showed the PREVIOUS run's results as its own at once when the panel had none loaded (only a
  result saved after the run was started now counts).

### Strategy bot, step 1: every trading day recorded; market diary (Sat 14 Nov 2026, night)
Owner: keep recording every trading day from 31 Oct 2026 on (the owner's ICICI files end 30 Oct; later sessions existed
only for the two days around each expiry), and let the coming strategy bot use the brief's information.
- `trader/recorder.py` on market-hub-trader (`recorder.timer`, 15:50 IST weekdays; its own IBKR connection, client 23):
  for NIFTY and BANK NIFTY the session's index minutes, one-minute trade bars of the nearest and next expiry's options
  within 5% of the open, and one-minute bid / ask for the nearest expiry within 2%. Raw day file
  `state/ibkr/days/<INDEX>/<day>.json.gz`; the nearest expiry's day is merged into `state/breeze/expiry_weeks/` (the
  back-tests' format) and the expiry is marked complete on its expiry day, so back-tests use it with no change. Stored
  days are never overwritten. Probe on 13 Nov: IBKR index minutes match ICICI's (same minute labels, average close
  difference 0.55 points over 370 minutes). First look at real costs: ATM NIFTY bid/ask gap about 0.25-0.45 points
  (time-averaged, 13 Nov); the back-tests charge the larger of 0.10 or 2% of the price per side, far more for ATM
  options. To be checked against real fills before any change (step 2).
- Backfill 31 Oct - 13 Nov started from IBKR. IBKR serves only options not yet expired: BANK NIFTY (monthly 24 Nov) and
  NIFTY from 11 Nov can be filled; NIFTY 31 Oct - 10 Nov (expiries 3 and 10 Nov) keep raw files only and need ICICI.
- Back-tests page: a back-test's Results button is light green once its results exist (owner: no way to tell before).
- Market diary: `hub/context.py` keeps each day's FII/DII flows, FX, global markets, commodities, VIX and headline
  titles in `state/market_diary.json` (context.json was overwritten daily, so none of it could be tested on the past).
- `bt-worker-setup.yml` installs the recorder; `-f recorder=probe` checks IBKR, `-f recorder="day day ..."` records
  past sessions in the background; `log_only` shows its log.

### Fixed ICICI address now on the trading machine (Sat 14 Nov 2026, 21:44 IST)
130.210.31.37 (the only address ICICI accepts the API key from) was a reserved Oracle address on `market-hub-ip`; it is
now `market-hub-trader`'s address, so one machine does everything (owner). `infra/oci_move_ip.py` / `oci-ip.yml`
(check / move): released the trader's temporary address, attached the fixed one. The first try stopped between the two
steps (a 404 while waiting for the release), leaving the trader without an address for ~2 minutes (bt-worker logged one
timeout at 21:43); fixed and rerun. Checked after: `oci-ip` check = on market-hub-trader; `breeze.yml` diag: requests
leave from 130.210.31.37, ICICI sign-in and candles fine; bt-worker and kicker timer active. Jobs that SSH to the trader
look its address up each run (`infra/oci_ip.py`), so nothing else changed. `breeze.yml` tunnels as `ubuntu@` now.
Also: the old back-test "Supertrend ATM Options Intraday" (698 trades, before the 14 Nov fixes) deleted from the
private repo (owner).

### ICICI download: on-time runs now download (Sat 14 Nov 2026, 21:15 IST)
The trading machine's clock (`trader/kicker.py`) starts `breeze.yml` as a manual run, and a manual run took the input
default `diag_breeze` (sign-in test only): the 21:00 run signed in, read four test prices and downloaded nothing. Default
is now `breeze_history` (the download); the sign-in test needs `-f module=diag_breeze`. Checked every other scheduled job
with manual inputs (expiry-history, kite-reminder, close-estimate, summaries): their defaults already match the schedule.

### Jobs start on time again: the trading machine keeps the clock (Sat 14 Nov 2026)
Evidence (`gh run list`, every scheduled job, 26 Oct - 14 Nov 2026, IST): until Thu 5 Nov GitHub started schedules
20-50 minutes late (live quotes about hourly, not every 5 minutes). From Fri 6 Nov every scheduled run started 6-9 hours
late: close-estimate 09:20 -> 17:06-17:39, market loop 08:45 -> 16:26-17:00 (so no paper / watchlist checks in market
hours and no 14:45 starts), expiry tape 09:08 -> ~17:00, expiry theta 10:00 -> 18:24 (Tue 10 Nov), live quotes twice a
day (~15:40 and ~23:00), stock library 06:15 -> 12:30-13:15, daily 18:00 -> 19:50-22:40 and 20:30 -> ~01:30 the next day.
`algo-sync.yml` (new 14 Nov) and `breeze.yml` never ran from their schedules at all. Runs started by hand or by the relay
(`workflow_dispatch`) started within seconds the whole time (the 18:05 evening run, the 14:45 starts while the loop ran).
- `trader/kicker.py` on `market-hub-trader` (`kicker.timer`, once a minute): at each job's time it calls the relay
  (`?mode=kick`), which starts the job with its existing GitHub key. Covers all 14 scheduled jobs: library, expiry
  history, Kite reminder, insights, summaries, source check, live quotes, market loop, expiry tape, close estimate,
  expiry theta, algo-sync, ICICI download, daily. Same times as their cron lines (daily at 18:05); `python -m
  trader.selftest` fails if the two drift apart. A relay time trigger was not used: it needs a new Google permission.
- The GitHub schedules stay as backups: a scheduled run first asks the relay (`?mode=kick_seen`) and stops when the
  machine's clock called in the last 30 minutes and started that job without error. If the machine stops, the schedules
  run as before. Each job's "one at a time" rule moved onto the job itself, so a late copy that stops can no longer
  cancel or bump the on-time run (e.g. the queued 11:45 market loop).
- `market-loop.yml` no longer starts close-estimate / expiry-theta at 14:45 or daily.yml at 18:05 (the machine does;
  this also ends the extra evening daily run a late afternoon loop started around 20:00).
- If GitHub refuses a start, the relay emails (at most once every 6 hours) and that job's late schedule runs it.
- Installed by `bt-worker-setup.yml` (pull, worker restart, timer). Free: machine and relay already exist.

### Daily news score: recorded whenever the day's run starts (Sat 14 Nov 2026)
No score for 6, 9, 10, 11 and 13 Nov 2026. Evidence (every close-estimate run's log, the feed's history in the private repo):
- **6-11 Nov:** the private-data key had expired (see 12 Nov): the feed came back as a 401 message, read as data, and the
  step stopped with `KeyError: 'indices'` (the 11 Nov traceback). Fixed 12 Nov by the new key; the step now says
  "could not read the feed (HTTP 401)" instead.
- **13 Nov:** GitHub started every close-estimate run 7-9 hours late (09:20 schedule at 17:06 IST, then 18:47, 21:06,
  22:43; the same since 9 Nov, and market-loop's 08:45 run started at 16:26, so its 14:45 start never came). The step
  read only an OPEN session: the 17:06 run still had one, but was cancelled by the job's 10-minute limit while Gemini
  waited; by 18:47 the 18:05 daily run had settled the day ("no open session for 2026-11-13"). 12 Nov scored only
  because its 17:46 run came before that day's 18:05 settle (and finished with 18 s to spare).
- **Fix (`hub/news_score.py`):** the day's block is taken settled or open (`today` or `next` with target = the day);
  the headline window still ends at 09:00 by publish time, so a late run reads exactly the same news. The job limit is
  20 minutes (was 10). `close-estimate.yml` (Run workflow) takes a missed day (`news_day`, YYYY-MM-DD); for a day no
  longer in the feed the window starts at the weekday before it that is not a listed NSE holiday. Entries stay one a day,
  in date order; a missed day's `at` carries the date it was scored. Gemini model handling unchanged.
- Not fixed here: GitHub's late schedules also leave the close estimate without live entries since 5 Nov and live.yml
  ran twice on 13 Nov (15:39, 23:10 IST).

### AI summaries / news score: the 2-minute limit enforced (Sat 14 Nov 2026)
- The stage log showed the real stall: AUTOAXLES's 11.1 MB transcript downloaded in 2 s, then "asking
  gemini-3.8-flash" hung until the 900 s document limit. Google's client time limit did not stop that call, so the
  2-minute limit never fired. Each model call now runs against a stopwatch (`_within`: 120 s for the bigger model,
  240 s for the lighter one); a call past it is abandoned and the next model asked. Same in `hub/news_score.py`.
- Live back-test on the trading machine after the speed change: the owner's Supertrend both-ways test 245 s -> 21 s,
  same 92 trades and -Rs 17,638.42, exits at 15:00.

### Back-tests: about 10x faster, exact times, failed runs say so, option chart opens on the latest expiry (Sat 14 Nov 2026)
Owner: "fix 1 to 3 and also 5".
- Speed: a profile showed 97% of a back-test in re-grouping every one-minute bar so far into 5-minute bars and
  re-working Supertrend over the whole history at every simulated minute. The grouping now carries on from the last
  minute and a signal's answer is kept until the next tf-minute bar closes (`trader/indicators.py`); `completed()` and
  today's bars are found without scanning; the replay's date parsing is cached. The owner's Supertrend both-ways test
  since 1 Aug 2026: 10.6 s on the laptop (cached prices), same 92 trades and -Rs 17,638.42 to the paisa as before;
  Oct-Nov: 53.6 s -> 6.1 s, identical trades. `trader/selftest.py` checks the fast path against the plain one every
  minute over two sessions (114/114).
- Times: a fill was recorded the minute after it happened (when the engine next read its fills), so a 15:00 exit showed
  15:01 and entries a minute late. A fill now carries its own time (`trader/engine.py`; a time more than an hour off,
  e.g. another time zone, falls back to the old way). Prices unchanged.
- Failed runs: a back-test that broke left the page on "Running..." for ever. The machine worker and the GitHub job now
  save a "failed" result; the page says "This back-test could not finish" with Run again. "Ran" is now IST to the second
  (GitHub's clock is UTC; and a rerun within the same minute looked unchanged now that runs take seconds).
- Option chart: it reopened on an expiry picked days before (28 Jul 2026), because the expiry and strike were remembered
  in the browser. Only call / put is remembered now; it opens on the latest expiry at the money.

### AI summaries: the bigger model gets 2 minutes (Sat 14 Nov 2026)
Owner: "just give them a limit ... I don't see any harm in using a bigger model if it is available free of cost."
Evidence (site/summaries.json and the last 12 runs): gemini-3.8-flash wrote 10-14 summaries a day until 2 Nov 2026 and
none since; every summary from 3 Nov came from gemini-3.5-flash-lite after the bigger model hung (up to 4 minutes,
20 s, 4 minutes again), so a document took 8-12 minutes, 1-3 got done a day and four hit the 15-minute cap.
- `hub/summaries.py`: the bigger model first, one try of at most 2 minutes (GEMINI_BIG_WAIT_S). If it times out or says
  its free allowance is used up, it is skipped for the rest of that run (the next run tries it again); then the lighter
  model, twice (30 s apart).
- `hub/news_score.py` (daily news score) had the same wait (up to 4 minutes, twice): now the same 2-minute limit, then
  the lighter model twice. Its missing days (6, 9, 10, 11, 13 Nov) are a different fault: the job ran before that day's
  session was in the price feed ("no open session ... in the feed") or failed earlier; not changed here.

### Back-tests reader: the fast Gemini model first (Sat 14 Nov 2026)
Owner: "fix the Gemini read stalling". Evidence (`hub/diag_gemini_speed.py` on GitHub, 12 timed calls with the page's own
prompt and the owner's Supertrend sentence): gemini-3.8-flash never answered (two waits past 100 s, ten "quota
exceeded"); gemini-3.5-flash-lite answered in 3.5 and 8.7 s with both sides read correctly (once "busy"). The reader
asked 3.8-flash first, three times, and Apps Script cannot put a time limit on a call, so one read could sit for minutes.
- Now: flash-lite up to three times (2 and 5 s apart when busy), then 3.8-flash once, only if under 20 s have passed.
  A model that says its free allowance is used up is not asked again in that read.
- Same slow model in the daily AI summaries: see the entry above.

### Strategy form: put side editing (Sat 14 Nov 2026)
Owner: "add put side editing to the strategy form". A both-ways strategy could only be made on the Back-tests page.
- What to trade > Direction: "One option" / "Trade both ways". Both ways fixes Buy and shows "Buy · call and put";
  the form then has "When to buy the call" and "When to buy the put", each with its own groups and signals.
- Save refuses a both-ways strategy with no put signal ("Add at least one signal for the put, or choose One option.").
  Switching back to One option drops the put side.
- The summary beside the form, the strategy card ("Buy CE / PE", both sides' signals) and the chart's strategy lines
  cover the put side. Back-tests > Change details opens such a strategy with both sections filled.
- The summary said "stops for the day after a ₹0 loss" when a strategy had no day's loss limit of its own; it now
  says so (the program's ₹10,000 day limit still applies).

### Both directions: trade labels (Sat 14 Nov 2026)
- The first both-ways back-test labelled every trade "(call side)": the side word sat in front of the ":" that the
  summary reads the strategy's name from. The side now follows the ":"; the strategy shows under its own name.
- `bt-worker-setup.yml`: `log_only` shows the back-test worker's last log lines without pulling or restarting.

### Back-tests: the reader can no longer hang (Sat 14 Nov 2026)
- One "Read my back-test" sat on "Working…" for over three minutes (the page's call to Google never came back; a
  retry right after answered in 20 s). The page now gives up after 90 s with "Google's AI did not answer in time.
  Try again.", and the relay stops retrying Google after 60 s.

### Both directions: call on one signal, put on the other, in one strategy (Sat 14 Nov 2026)
Owner: "the engine did not execute any put, why?" then "yes, build both directions". A strategy traded one option in one
direction, so "call on Supertrend Buy, put on Sell" kept only the call side.
- `put_groups` (same format as the entry groups): with them a strategy buys the ATM (or chosen) call when its call-side
  signals fire and the put when its put-side signals fire, one position at a time. Holding one, the other side's
  signal closes it first (the engine cancels its stop) and then buys the other: a reversal. Exit-by time, stops, the
  day's loss limit and the safety limits apply as before; reversals are not held back by the trades-a-day count.
- In the program (`trader/strategies/rules.py`, the live engine and back-tests alike), the server's checks and the
  plain-English reader (such a sentence is now one strategy); a "Supertrend both ways" example on the Back-tests page.
  Tests: 112 of 112 (three new: call bought, reversal to the put, put closed at the exit time).
- Not yet in the strategy form: the put side's signals are kept but not shown for editing there.

### Back-tests: "since Aug 2026" kept as a start date; the reader knows today's date (Sat 14 Nov 2026)
Owner: "entry time and exit time is not as per supertrend buy or sell signal and I had specified the period only from
Aug 2026, but you calculated for a much older period also".
- Cause 1: Gemini did not know today's date and took "since Aug 2026" for the future, so the period was dropped and
  the test ran on all the data from Jan 2024. The request now carries today's date (IST), and a start date is kept
  (`from`, e.g. 2026-08-01) besides "last N months"; `trader/backtest.py` tests only expiries from that date.
- Cause 2: the owner's first Supertrend back-test was read before Supertrend was a signal, so it had no Supertrend
  condition and entered at the window's start each day: its trades did not follow Supertrend at all. Read again it
  becomes "Supertrend (10, 3) gives a Buy on 5-minute bars" (the fix above).
- Checked on the owner's sentence: 41 trades from Aug 2026, entries on Supertrend Buy flips at their own times,
  all closed at 15:00 as asked. An expiry week that began in July was still tested from 29 Jul; sessions before the
  start date are now trimmed. Google's AI answered "busy" (503) for a few minutes: the page now retries it (three
  tries a model) and says so plainly.

### Back-tests: Results opens where you can see it; Supertrend as a signal (Sat 14 Nov 2026)
Owner: "clicking results does not do anything" (on a Supertrend back-test).
- Cause 1: Results did open, but at the top of the page while the owner was at the list below; the page now scrolls
  to it. A back-test with no result yet shows a "Run back-test" button there.
- Cause 2: that Supertrend back-test had never run (no result stored): Supertrend was on the chart but not a signal
  the program knew, so the sentence could not be read into it. Now `supertrend` {period, mult, tf, dir: buy | sell |
  up | down} is a signal in the program (`trader/indicators.py`, the chart's exact steps: same flips on 800 test bars),
  the strategy form and the plain-English reader. A request to buy the call on Buy AND the put on Sell is noted as
  two back-tests (one leg each) until multi-leg / reversing trades come.

### Strategy chart: labels point at their candle with details on hover, collapsible legend, full screen (Sat 14 Nov 2026)
Owner: "label for buy and sell must point to the particular candle and ... show the details in a small box ... a
collapsable button to hide or show the indicators ... a full screen button ... a button to normal view".
- Buy / Sell labels have a small arrow to their candle; with the cursor on one, a box shows what fired it (Range Filter
  with its filter and target values), the bar's date and time, and its open / high / low / close.
- ▾ / ▸ next to the chart's name in the top-left legend hides or shows the indicator lines' values (remembered).
- ⛶ Full screen: the chart fills the window (the browser goes full screen too where Google's page frame allows it), the
  price panel grows to the window's height; "✕ Normal view" or Esc returns.

### Strategy chart: settings window for each indicator, green / red by default (Sat 14 Nov 2026)
Owner: "need such style configuration options for the charts" (TradingView's Inputs / Style / Visibility window) and
"by default green and red are used".
- A ⚙ on each indicator opens its window: **Inputs** (its numbers), **Style** (line colour, thickness 1-4 px, solid /
  dashed; Range Filter's targets and Bollinger's bands on / off; Buy / Sell labels on / off), **Visibility** (which
  views show it: Daily, or 15 / 5 / 3 / 1 min). Ok / Cancel / Reset to defaults. Remembered in this browser.
- **Colours** button: candle up / down and Buy / Sell colours, defaults TradingView's green #089981 / red #f23645
  (were the colour-blind-safe teal / orange); Reset to defaults.
- The profit charts and the app's +/− figures keep their colours (not part of this request).
- Index chart (intraday) loads ten earlier sessions as well, so slow indicators (Range Filter 100 needs ~300 five-minute
  bars) are settled on the first bar shown; it still opens on the last five sessions (scroll back for more).

### Range Filter: a new indicator for strategies, back-tests and the chart (Sat 14 Nov 2026)
Owner: "add a new custom indicator: Range Filter" (their TradingView script "Range Filter Buy and Sell").
- `trader/indicators.py` `range_filter()` follows the script line for line: smoothed average range = EMA(EMA(|close -
  previous close|, period), 2 x period - 1) x multiplier, with TradingView's own EMA start (`pine_ema`); the filter
  moves only when price leaves its range; Buy = the script's longCondition after a sell state, Sell = the mirror.
  New strategy signal `range_filter` {per, mult, tf, dir: buy | sell | up | down} (gives a Buy / Sell on that bar, or
  is in a Buy / Sell state), in the strategy form, the server's checks and the plain-English reader.
- Chart: "Range Filter" (sampling period, multiplier) with the filter line coloured by state, the high / low targets,
  and Buy / Sell labels on by default. The chart's code and the program's give identical signals (checked on 1,200
  bars: same Buy and Sell bars, same filter value).
- History: the filter needs about four sessions of 5-minute bars to settle (period 100), so the live program now starts
  with six sessions of minute bars (was three) and back-tests load five sessions before each expiry's first day (was
  one). Tests: 109 of 109 (five new).
- `bt-worker-setup.yml` can also restart the trading program (refuses in market hours).

### Back-tests run on the trading machine (Sat 14 Nov 2026)
Owner approved putting PRIVATE_REPO_TOKEN on market-hub-trader so back-tests run there instead of GitHub.
- `trader/bt_worker.py` (service `bt-worker.service`, installed by `bt-worker-setup.yml`): asks the relay for a queued
  back-test (`?mode=bt_next`, waits there up to 20 s, so pickup is about a second), runs `trader.backtest`, saves the
  result as the GitHub job does. Minute files more than 5 days past are cached on the machine's disk (`BT_CACHE`,
  `hub/breeze_history.load_gz`), so only the first run downloads them.
- The relay (`adminBacktestStart`) queues for the machine when its worker has asked in the last 90 s and the market
  is shut (09:10-15:35 IST weekdays excluded); otherwise GitHub as before. The page says which, and checks for the
  result every 6 s instead of 20 s.
- Secrets on the machine: `/opt/trader/secrets/bt.env` (PRIVATE_REPO_TOKEN, RELAY_URL, RELAY_KEY), chmod 600.

### Back-tests page: write the back-test in plain English (Sat 14 Nov 2026)
Owner: "I want the backtest in a separate tab from paper trading. It must have a query builder like ... tradl.ai";
chose Google Gemini (free tier) to read the English, and the trading machine to run back-tests (that part next).
- New **F&O > Back-tests** page. A box for the back-test in plain English, a five-part guide (Instrument, Entry,
  Option, Exit, Period) and five example prompts (click to use). "Read my back-test" sends the sentence to Gemini
  (`relay/Backtest.gs` adminBtParse), which returns the strategy builder's own settings; the page shows them as five
  cards plus a plain list of what cannot be tested yet (individual stocks, VWAP, IV percentile, multi-leg trades,
  next-week / monthly expiries). Run back-test / Change details (opens the strategy form) / Start again.
- Results use the existing back-test panel (profit after charges, trades and win rate, average win / loss, worst
  fall, daily profit chart, by market condition, by month, every trade). "Your back-tests" lists each with its
  sentence: Results, Run again, Use for paper trading, Delete (red, asks first).
- Back-test-only strategies (`bt`) stay off Paper trading > Strategies until "Use for paper trading". A period
  ("last 6 months") is kept as `months` and `trader/backtest.py` tests only those expiries.
- The Gemini key: the Apps Script settings list is read-only above 50 properties, so the page asks for it once
  (password box) and the relay stores it as GEMINI_API_KEY; never sent back to any page.
- Still running on GitHub (2-6 minutes); next: the trading machine runs back-tests (seconds to a minute).

### Strategy chart: date and time under the cursor (Sat 14 Nov 2026)
Owner: "it must show the date and time when I put the cursor on the chart... basic for any charts". The legend at the
top left now reads e.g. "BANK NIFTY 57,600 CE · 5 min   Fri 11 Sep 2026 · 10:45   O ... H ... L ... C ...", for the bar
under the cursor (the last bar when the cursor is off the chart); daily bars show the date only.

### Option prices on the strategy chart (Sat 14 Nov 2026)
Owner: "a chart for the option prices is better, just give that as an option".
- The strategy chart has an **Index / Option** switch. Option: pick the expiry (every stored one, with its number of
  sessions), the strike (starts at the money: nearest the index's open on the expiry's first stored day) and Call / Put;
  15 / 5 / 3 / 1-minute candles of that contract over every stored session of the expiry (the last five shown, scroll
  back for more), with Volume and Open interest panels underneath (added the first time; removable like any panel).
- The same indicators and Buy / Sell labels work on the option's own price. Index-only levels (pivots, previous day /
  week / month) are left off the option chart and say so; Volume and Open interest say "option chart only" on the index.
- A back-tested strategy's trades in that very contract are marked on it.
- Fix: changing the index under What to trade did not redraw the chart (index or option); it does now.
- Relay: `adminOptionExpiries` (from `state/breeze/expiry_days/_done.json`) and `adminOptionChart` (one expiry's file,
  the owner's full weeks first, else the download's two days, gzipped). The largest (a BANK NIFTY month, 8.6 MB) opens
  in about a quarter of a second in the browser.

### The owner's ICICI files imported: every session of 2024-26 for back-tests (Sat 14 Nov 2026)
Owner: "where i should save the ICICI historic data for you?", then saved it to `D:\ICICI data historic\NSEData`.
- What it is: NIFTY and BANK NIFTY option minutes (open, high, low, close, volume, open interest) for every trading day
  1 Jan 2024 - 30 Oct 2026 (693 sessions each), plus both indexes' minutes. ICICI's own layout; NIFTY 2024 every strike
  and expiry, 2025-26 the nearest expiry within about 2% of the index.
- Checked before use: identical to our ICICI download on all 434,909 minute closes the two share (19 expiries).
- New `hub/icici_files.py` (laptop, run once): each session goes to its nearest expiry only (the 2024 file holds every
  expiry each day; a first run counted some days twice and was stopped and redone), strikes within 5% of the day's
  open, one file per expiry in the private repo `state/breeze/expiry_weeks/` (NIFTY 149 expiries 185 MB, BANK NIFTY 70
  188 MB). Where the download already had the two expiry days, its wider strikes (and days after 30 Oct) are merged in.
  Expiries imported are marked done, so the ICICI download skips them: 21,254 requests left (~5 sign-in days, mostly
  SENSEX) instead of ~48,000, and the planned every-day download is not needed for 2024-26.
- Back-tests (`trader/backtest.py`, `trader/replay.py`) now replay every session of an expiry (an entry with "days");
  "day before expiry" is the session before expiry day. `hub/rule_real_fill.py` reads the week files too.
- Fix found on the way: the day's loss limit counted from the start of the run and its stop never lifted, so in a
  several-day replay one bad Monday would have blocked the rest of the week. The guard now restarts each session
  (`trader/risk.py`): the day's loss counts from that morning. The live program was not affected (a fresh engine each
  day). Tests: 104 of 104 (new: a four-session expiry week).
- Checked end to end on the real data: a NIFTY "first 15 minutes' high broken -> buy the at-the-money call" strategy
  over all 698 sessions (1 Jan 2024 - 9 Nov 2026, 150 expiries, none skipped) in about 6 minutes: 676 trades on 416
  days, never more than the 2 a day allowed, every weekday, exits by stop-loss 329, trailing stop 279, exit time 68.
  It lost Rs 2.78 lakh after charges (2024 -0.49, 2025 -1.04, 2026 -1.26 lakh): the plain breakout call-buy does not
  pay; the tooling works.
- Downloads of stored files are retried (`load_gz`): one dropped connection had stopped a whole back-test.
- The ICICI download now takes NIFTY / BANK NIFTY first and SENSEX last (owner: IBKR has no SENSEX F&O): the 26
  NIFTY / BANK NIFTY expiries of Oct-Dec 2023 (2,212 requests) finish in one run, then SENSEX (147 expiries).

### Buy / Sell labels on the strategy chart: on by default for Supertrend (Sat 14 Nov 2026)
Owner: "labels for buy and sell are not appearing". Cause: the labels worked, but each indicator's small "B/S" button was
off; chart set-ups saved in the browser before the labels existed had no setting, so Supertrend showed none.
- Supertrend's labels now start on, including in set-ups saved earlier; the other indicators start off (all on at once
  crowds the chart) and are switched on per indicator.
- The button now reads "✓ Buy/Sell" or "Buy/Sell off" instead of "B/S".

### Strategy chart rebuilt the TradingView way (Sat 14 Nov 2026)
Owner: "You are complicating the graphs. You should give it in two views, just like how tradingview gives. One below the
other", with a TradingView screenshot (NIFTY 3-minute over several days, Buy / Sell flags, ADX panel underneath).
- Panels: the price on top and one panel per lower indicator underneath (up to three: RSI, MACD, Stochastic, ATR,
  ADX), each with its own scale; one time axis at the bottom; scrolling, zooming and the crosshair move all panels
  together (separate charts kept in step, since the chart library has no panes).
- Intraday views show the chosen session and the four before it, continuous; previous day's high / low / close,
  pivots and the opening range step day by day (they were single lines for one day).
- Names and values top-left in each panel, TradingView style (price panel: index, timeframe, open / high / low /
  close at the crosshair, then each line with its value); value labels on the price scale only for the price and
  the lower panels' lines.
- Buy / Sell as filled flags (green below the bar, red above), drawn over the chart and kept in place on scroll /
  zoom / resize. Back-test trades stay as blue circles.
- No volume panel: the index has no traded volume in the ICICI data.
- Checked in the preview: 3-minute 9-13 Nov 2026 with Supertrend flags (14 over five sessions) and ADX in its own
  panel; daily with DMA 20 / 50 / 200, Supertrend, RSI and MACD as three panels; no console errors.

### Chart buy / sell labels; colours without pink; lower-panel fix (Sat 14 Nov 2026)
Owner: "put a label of buy or sell based on chart type and indicator. for example in super trend when it changes the
direction. also use different color. pink is confusing with red bars on the chart"; "line is green when its buy signal".
- Each indicator that gives signals has a "B/S" switch on its pill (on by default for Supertrend). When on: buy /
  sell labels where its rule fires ("Buy" / "Sell"; "B·ST", "S·EMA 20" when several are on, so they do not pile up),
  and one-line indicators drawn green while the rule says buy, red while it says sell. Rules: Supertrend flips;
  price crosses SMA / EMA; close back inside a Bollinger band; Donchian breakout; RSI up through 30 / down through 70;
  MACD crosses its signal; Stochastic %K crosses %D below 20 / above 80; +DI crosses -DI while ADX is 20 or more.
  Supertrend's line is always green / red; ADX's +DI / -DI and MACD's histogram use the same green / red.
- Fixed line colours: four validated colours with no pink and none near the candles' red / green (light blue, amber,
  violet, cyan; dark the same steps for the dark surface); saved set-ups are moved onto them. Back-test trades are
  blue circles, apart from the buy / sell arrows.
- Bug fixed (found while checking): a lower panel (RSI, MACD, ADX...) drew over the candles, because its position was
  set before its lines existed and the chart library ignored it. Same fault in the stock page's MACD panel; both fixed.
- Checked in the preview: daily NIFTY with Supertrend (green / red, labels at each flip) and DMA 200 in violet; 5-minute
  6 Nov 2026 with Supertrend, EMA 20 (B/S) and ADX (B/S); ADX and the stock page's MACD in their own panels under
  the candles; no console errors.

### ADX (Sat 14 Nov 2026)
Owner: "add ADX indicator".
- Chart: "ADX (+DI / -DI)" in the lower-panel list (period adjustable, default 14; dashed line at 25).
- Strategy signals: "ADX (trend strength)" as a data point in "Compare any two data points" (e.g. ADX 14 above 25 on
  5-minute bars), in the program (`trader/indicators.py` adx(), Wilder's), the relay and the page; back-tests and
  autopilot use it like any other data point.
- Tests 99 of 99 (4 new: steady trend > 50, back-and-forth < 20, first reading at bar 2 x period, compare). On NIFTY's
  daily bars (744 readings): median 20.3, 90th percentile 35.7; 37.2 on Fri 13 Nov 2026 after the November rally. The
  chart's figures and the program's are identical (last five days to two decimals).

### Trading mode made explicit (Sat 14 Nov 2026)
Owner: "The autopilot switch, make it more explicit." The small Manual / Autopilot toggle at the top of Strategies is
now two cards side by side. The one in force has a coloured border and an "● ON" badge, and says what it is doing:
Manual "Trading now: <strategy> · Switch off" or "Nothing switched on: watching only"; Autopilot the market condition,
the strategy running and the fallback. The other card reads "Switch to ..." and asks first (the same confirmation as
before). Checked in the preview in both modes; Cancel leaves the mode unchanged; no console errors.
- Owner: "off button is absent". The card in force now carries its own button: "Turn autopilot off" on Autopilot
  (asks "Turn autopilot off? No new trades until you press Trade this ..."), "Stop trading" on Manual while a strategy
  is trading. Checked in the preview: autopilot off -> manual, watching only; Stop trading shown when one is on.

### Strategy chart: add any indicator; ITM / ATM / OTM; 3-minute view (Sat 14 Nov 2026)
Owner: "give me a option to add various parameters"; "ITM, ATM and OTM can also be selected?"; "need 3 min option also
on the chart".
- Chart: "+ Add indicator" with a catalogue. On the price: SMA (DMA on the daily view), EMA, Bollinger Bands (period,
  std dev), Supertrend (ATR period, multiplier), Donchian channel. Levels: pivot points (classic; previous day's on
  intraday, previous week's as steps on daily), previous day's high / low / close, previous week's and month's high
  / low, opening range (minutes). Lower panel (one at a time): RSI, MACD (fast, slow, signal), Stochastic (%K, %D),
  ATR. Each added one is a pill with its colour, its settings to type over, and ×; the same kind can be added more
  than once. Up to five lines on the price, each keeping its validated colour when others are removed; the strategy's
  own lines move to neutral ink so they never clash. Daily and intraday views keep separate lists; the set-up is
  remembered in this browser. VWAP greyed out until futures volume is downloaded.
- Views: daily, 15, 5, 3 and 1 minute.
- Strike: "By moneyness" with ITM / ATM / OTM and, for ITM / OTM, a "strikes away" slider (1-10, presets 1, 2, 3,
  5); stored as the same signed number the program already reads (minus = in the money), so nothing changes for
  saved strategies or the trading machine.
- Checked in the preview: ITM 1 -> 3 (stored -3), OTM 3 (+3), ATM (0); daily chart with DMA 20 / 50 / 200, Bollinger
  Bands, Supertrend and MACD; 3-minute 6 Nov 2026 with pivots R1-R3 / S1-S3, previous day's high / low / close, the
  strategy's lines and its back-test trade; no console errors.

### Strategy form: sliders, risk style, chart (Sat 14 Nov 2026)
Owner: "a dragging bar where I can just drag it based on preset numbers, or even type my own"; "mimic ... whether this
is a defensive or aggressive or balanced type of selection"; "a chart should appear there with various option to mark
DMA, or other parameters".
- Every number in the form is a slider over a sensible range with preset chips (one tap) and a box to type any value
  (also outside the slider's range): strike distance or premium, lots, stop-loss, target, trailing start and distance
  (each in % or points), trades a day, day's loss limit, wait between trades; compact sliders for the numbers inside
  signals (periods, RSI level, minutes, %, days).
- Risk style (Defensive / Balanced / Aggressive) in the live summary and as a chip on each card: a plain points score
  from 40 (an at-the-money buy, 25% stop, intraday, 1 lot = Balanced; under 35 Defensive, 65+ Aggressive) moved by
  the stop-loss width (or none), trailing stop, selling options, far out-of-the-money buys, expiry, holding
  overnight, lots, trades a day and the day's loss cap; the main reasons listed with up / down arrows.
- Chart above "When to enter": the strategy's index from the ICICI history. Daily with DMA 20 / 50 / 100 / 200 (771
  NIFTY sessions since Oct 2023, new `state/breeze/index/<INDEX>/daily.json`, kept up by `hub/breeze_index.py`);
  15 / 5 / 1-minute for any session (day picker; days with back-test trades flagged) with EMA and SMA (any period),
  yesterday's high / low, the opening range (any minutes), the strategy's own lines from its signals, and its last
  back-test's entries and exits marked; RSI 14 below on request. Line colours from the validated categorical order,
  each line named on the price scale. Relay: `adminIndexChart`.
- Checked in the preview: daily chart with DMAs; 6 Nov 2026 on 5-minute bars showing the strategy's EMA 20 and
  opening-range high, yesterday's high / low, and its back-test trade (buy 164.53, trailing stop +₹2,128); sliders,
  presets and boxes in sync; the risk style moving Balanced -> Aggressive (selling, overnight) -> Defensive (tight
  stop, monthly); no console errors.

### Docs and handover (Sat 14 Nov 2026, ~10:30 IST)
Owner: "Update documents and handover".
- STATUS.md: a new HANDOVER at the top (where everything stands with today's figures, how the pieces fit, the owner's
  routine, Monday's first live session checks, open items in order, notes for the next session); the 13 Nov notes
  that it replaces trimmed (they still said "waiting on the paper login", "not started", "untested").
- CLAUDE.md: the trading program and both Oracle machines in "Where things live"; the new workflows; the OCI_* secrets
  and the STRAT_* relay properties; IBKR as a data source and its one-session rule; how to update the machine safely;
  the preview folder.
- README.md: a short section on the paper trading program.
- Kept out of these public files on purpose: the paper account's identifiers, the trading machine's address, the
  SSH key file's name, and anything about the account's passwords.

### Trading program switched on, watch only (Sat 14 Nov 2026, 10:13 IST)
Owner: "Go ahead". `trader.service` enabled and started on market-hub-trader (restarts itself, starts on boot).
Connected to the paper account; mode manual, no strategy on, so it watches and places no orders until a strategy or
autopilot is switched on from the dashboard. It steps only in market hours (first session Mon 16 Nov 2026, 09:15).
- Dry run of the live paths on the real connection, no orders: three sessions of NIFTY minute bars (11-13 Nov, 1,125),
  18 expiries (nearest 17 Nov), strikes, option subscriptions (no bid / ask at the weekend), no open orders or
  positions; the market-condition reader called Fri 13 Nov at 11:00 range-bound (index -0.01% since the open).
- Still to see on Monday: live bid / ask on the paper account, and the first 10-minute sync with a running program.

### Autopilot and strategy-wise profit (Sat 14 Nov 2026)
Owner: "an auto pilot mode for the strategies based on market conditions the engine should be able to take a call and
decide which is the best strategy"; "a strategy wise profit and loss as to which strategy made the maximum profit and
which strategy contributed to the losses". Choices: record + own tags; checks at 09:30, 11:00, 13:00; a fallback
strategy when nothing qualifies.
- Strategy-wise profit: every trade carries its strategy (from the order tag) and the market condition at entry.
  `trader/summary.py` adds `by_strategy` (profit after charges, trades, won, best, worst, average; largest profit
  first) and `by_strategy_regime`. Dashboard Auto trading: a "By strategy" tab (a bar per strategy from a zero line,
  profit right, loss left, share of all profit and loss moved, trades, won, best, worst) and a Strategy column in
  Trades. Phone: a "By strategy" section under the charts; each trade names its strategy. sw.js v65.
- Market condition (`trader/regime.py`), read from the index's one-minute bars: expiry day, volatile (5-minute swings
  1.5x the session before's over the same minutes, no steady direction), trend up / down (move from the open beyond
  the 70th percentile for that time of day and steadier than the median), else range-bound. Thresholds set from
  NIFTY's 767 sessions (Oct 2023 - Nov 2026). Mix on that history: about 67% range-bound, 26% trend, 5-8% volatile, at
  09:30, 11:00 and 13:00 alike. A trend read at 11:00 carried on the same way for the rest of the day 56% of the time
  (119 of 213): the condition describes the morning, it does not forecast, which is why the pick goes by record.
- Autopilot (`trader/autopilot.py`, run by `trader/live.py`): at 09:30, 11:00, 13:00 (and at once after any change on
  the dashboard) it reads the condition per index, takes the strategies tagged for it ("Suited to"), and picks the
  best average profit per trade among those with 10+ trades in that condition and a profit after charges (back-test
  record + paper record). None: the fallback strategy, or watch only. Journalled with the reason; open trades keep
  their exits; all safety limits unchanged. Back-tests now record results by condition; the relay passes them to the
  machine with the strategies.
- Dashboard Strategies: Manual / Autopilot switch (confirmation explains it); in autopilot, a panel with the market
  now, what is running and why, the fallback picker, and each tagged strategy's back-test record by condition
  (qualifying cells shaded); "Suited to" and "Fallback" chips on cards; "Trade this" turns autopilot off (picking by
  hand); the form has "Market conditions (for autopilot)" and the summary says when autopilot considers it; back-test
  details show results by condition. Relay: STRAT_MODE, STRAT_FALLBACK, strategy "conditions", `adminStrategyMode`;
  the fallback cannot be deleted while it is the fallback.
- Tests 95 of 95 (16 new: conditions on made-up days, every autopilot rule incl. a losing record never qualifying,
  per-strategy profit and conditions). Checked in the preview: both pages and the phone at 375 px; figures add up
  (-136 + -8,457 = -8,593); no console errors.
- Not done yet: a back-test of autopilot itself (replaying its picks over history); worth adding once the every-day
  option download gives enough sessions.

### Design pass: Auto trading and Strategies (Sat 14 Nov 2026)
Owner asked whether the screens look top notch; my answer was no (no charts, browser pop-ups, a long dense form,
cluttered cards, back-test results away from their strategy, cramped phone tabs, bare empty states). Owner: "Go ahead".
- Charts (dashboard and phone; Auto trading and every back-test): "Profit so far" (running total: 2px line, 10% wash,
  end value labelled) and "Profit by day" (bars from a zero line, profit up, loss down; at most 24px wide, rounded
  far end, 2px gaps). Two charts, never one with two scales. Hover or tap shows the day's figures; the Daily tab keeps
  every value. Colours checked with the dataviz validator: dark theme profit #1f9a8e, loss #e06a36 (colour-blind
  separation 11.7; the app's text green / red were 5.4 and failed); light theme #067647 / #c4320a (9.1; the phone's
  own text pair was 4.6 and failed, so its charts use these too).
- Dashboard: in-page dialogs in place of the browser's prompt / confirm boxes (Trade this, Switch off, Delete in red,
  Safety limits as a small form); strategy cards with chips (side, option, index, strike, expiry, lots, intraday /
  carry), the signals in two lines, exits, and the latest back-test inline (profit, trades, % won, worst fall);
  Duplicate and Delete under "More"; back-test details open under their own card with both charts; the form is two
  columns with a live summary beside it (what the strategy does, in words, and warnings: no signals, window ending
  before it starts, exit time before the window, a sold option without a stop-loss, back-tests on nearest expiry
  only) and 24-hour time pickers; helpful empty states with the next step.
- `trader/backtest.py` keeps the latest result of each strategy in `state/backtests/_index.json`; the relay returns
  it with the strategy list.
- Phone: four tabs (pending orders now sit under Open, as "Working orders"), the two charts above them, an empty
  state that says where to switch a strategy on. sw.js v64.
- Checked in the preview: dashboard Auto trading and Strategies (light and dark), the form's live summary and
  warnings, the limits dialog, back-test details with charts; phone at 375 px (charts, Open tab, empty state); no
  console errors.

### Strategy builder: compare any two data points, and groups (Sat 14 Nov 2026)
Owner: "Add a signal is a very good idea ... pick and choose the existing data points that I have give all possible
combinations".
- New signal "Compare any two data points": any data point against a number or another data point, with above,
  below, at or above, at or below, crosses above, crosses below, on 1 / 3 / 5 / 15-minute bars. Data points (all
  already in the program, live and in back-tests): index price; the last bar's open / high / low / close; today's
  open / high / low; yesterday's close / high / low; opening-range high / low (any number of minutes); EMA, SMA, RSI,
  ATR (any period); % move from yesterday's close or today's open; the price of the option the strategy trades; days
  to expiry; a number. "Crosses" is not offered on the option price (no history kept for it).
- Groups: each group is true when all / any of its signals are; the strategy enters when any / all groups are true
  ("(A and B) or (C and D)"). Older strategies open as one group; nothing changes for them.
- "Option price above / below a level" left the placeholders (the program streams the option's price already);
  put-call ratio, open interest change and futures VWAP stay greyed out until their data is in.
- Trades closed by a target or the exit-by time now say so on the Auto trading screens and in back-tests (they
  showed "Strategy exit").
- `trader/indicators.py` (compare, ATR, data points), `trader/strategies/rules.py` (groups, checks), relay
  `Strategy.gs`, dashboard page. Tests 79 of 79 (13 new). Back-test with two groups of comparisons on real data:
  32 sessions in 37 seconds. Page checked in the preview: an old strategy opens as Group 1, a second group of
  comparisons saves in the right shape, the list reads "(...) or (...)"; no console errors.

### Strategy builder: placeholders for signals waiting on data (Sat 14 Nov 2026)
Owner: "Just keep the placeholder on the dashboard. The moment the data is available, we can make enable."
- The page's "Add a signal" list now ends with a greyed-out group "Coming when the data is ready": put-call ratio,
  change in open interest, option price above / below a level, VWAP (from futures volume). They cannot be picked or
  saved. To enable one: add it to `ST_SIG` (AdminPage.html), `STRAT_SIGNALS` (relay/Strategy.gs), `SIGNALS` and
  `check()` (trader/strategies/rules.py, trader/indicators.py), and feed the data to the live program and replay.

### Strategy builder on the dashboard (Sat 14 Nov 2026)
Owner: "a strategy builder page also on the admin dashboard. defining signals, SL levels, trailing SL levels, GTC
order or EOD order, etc"; "one strategy out of each saved strategy can be applied during the market for the algo
trading depending on the market situation".
- Dashboard: F&O > Paper trading > "Strategies". Each strategy is a form: index, buy / sell, CE / PE, strike (N
  strikes from the money, or the strike nearest a premium), expiry (nearest / next / monthly), lots; entry window and
  signals combined with "all" or "any" (index vs its EMA / SMA, average crossover, RSI level or cross, opening-range
  break, % move from yesterday's close or today's open, days to expiry, day of week; on 1 / 3 / 5 / 15-minute bars);
  exits (stop-loss, target, trailing stop after a gain, each in % or points); order type intraday (day-only stop, close
  everything by a set time) or carry (good-till-cancelled stop); per-strategy limits (trades a day, loss a day, wait
  between trades). Buttons: Trade this / Switch off, Edit, Back-test, Last result, Duplicate, Delete (red, asks first,
  hidden while trading). Safety limits for the machine (lots per order, day's loss) changeable from the page.
  Not offered: index vs VWAP (the index has no traded volume). Options data (put-call ratio, open interest) next.
- One strategy trades at a time. Saved in the relay (`relay/Strategy.gs`, script properties); a switch, a limits
  change or an edit of the active strategy starts `algo-sync.yml` at once, which copies them to the machine
  (only when they changed); the machine switches within seconds of the copy, new trades only (open trades keep the
  exits they started with; each position's exits are saved on the machine so a restart keeps them).
- Engine (`trader/engine.py`): exits per position from the strategy: stop on sold options too (a buy-stop above),
  target, trailing after a gain in % or points, exit-by time, day-only or good-till-cancelled stops; IBKR and replay
  brokers handle both sides. The owner's standing rule stays: any option buy without its own exits gets the 25% stop
  and the trailing stop after +20%.
- Signals: `trader/indicators.py` on the index's one-minute bars (completed bars only); live from IBKR (three sessions
  of history at start, then the live index price), in replay from `state/breeze/index/`.
- Back-test: `trader/backtest.py` + `strategy-backtest.yml` (started by the page's Back-test button through the relay),
  result in the private repo `state/backtests/<id>.json`, shown on the page (profit after charges, trades, won %,
  average win / loss, worst fall, by month, every trade). Data today: the day before and the day of each downloaded
  expiry ("nearest" expiry only); the every-day option download widens it. Checked on real data: a NIFTY breakout
  call strategy over 16 expiries (32 sessions) ran in 29 seconds, 14 trades, entries and exits as set.
- Tests: 66 of 66 (24 new: signals, builder strategies end to end: breakout entry, target, buy-stop on a sold put,
  exit-by time, trailing in points). Page checked in the preview: save, switch on / off, back-test result, empty
  signals refused; no console errors.

### Auto trading screens on the phone and dashboard (Sat 14 Nov 2026)
Owner: "i need a screen on the admin dashboard and the mobile app to see the trades summary and daily/monthly profit or
loss".
- `trader/summary.py` builds the summary from the trading machine's journals only (so restarts lose nothing): every
  round trip first in, first out (entry, exit, quantity, profit after both sides' charges, why it closed: stop-loss,
  trailing stop, strategy exit, expiry, day stopped), profit by day (counted on the day a trade closes) and month,
  open positions with their stop or trailing stop, all-time figures (won %, average win and loss, worst fall from a
  high), and status (trading / watching only / stopped for the day and why / not heard from in market hours).
  Every trade is kept (the screens show 20, then "Show all").
- `.github/workflows/algo-sync.yml`: every 10 minutes 08:30-15:20 IST on weekdays, plus 15:35 and 16:10, copies the
  journals from the machine over SSH (existing ORACLE_SSH_KEY; the machine's address is looked up through Oracle by
  `infra/oci_ip.py`, so it is not in this public repo) and publishes `site/algo.json` to the private repo. It skips
  the save when only the time changed within the hour. Log: counts only.
- Engine journal: each profit line now carries the open positions (quantity, latest price, stop or trailing).
- Relay: `algo` added to the phone files; `adminAlgo` for the dashboard. Dashboard: F&O > Paper trading > "Auto
  trading" (figures strip, Daily / Monthly / Trades / Open tabs). Phone: "Auto trading" card under Paper trading on
  the F&O tab, opening a full page with the same tabs (sw.js v62).
- Charges (owner: "brokerage, STT, taxes etc needs to be considered"): every fill is charged the full Indian table, as in
  the back-tests: brokerage Rs 20 an order, STT 0.15% on sold premium, exchange charges, stamp duty, SEBI fee, 18% GST,
  and STT on bought options settling in the money. Live fills now use this table, not IBKR's simulated paper
  commission (which may leave out the taxes); the summary's expiry settlement now adds the exercise STT. Both screens
  say which charges are included.
- Pending orders (owner: "the pending orders also need to be visible"): each profit line in the journal records the
  orders still working at the broker (entries not filled yet, stop-losses, trailing stops: type, side, quantity,
  price); both screens have a "Pending orders" tab (phone: "Orders"), as of that line; the phone card counts them.
  sw.js v63. Self-tests 42 of 42.
- Checked locally (preview with sample data from real ICICI replays: 5 condors, a trailing-stop win, a stop-loss loss,
  one open position): figures add up (month = -7,782 + 1,776 - 1,912), expiry settlements at index close minus
  strike, open stop shown 25% under entry; phone at 375 px, no console errors. Self-tests: 40 of 40 (8 new for the
  summary).

### Index minute history from ICICI (Sat 14 Nov 2026)
Owner asked where to get the NIFTY index minute by minute (only option candles around expiries were downloaded).
- `hub/breeze_index.py`: NIFTY 50, NIFTY BANK and SENSEX one-minute candles for every session from Oct 2023 to the
  day before, two days a request (~400 requests per index once; the current month is refreshed each run). Saved to the
  private repo `state/breeze/index/<INDEX>/<YYYY-MM>.json.gz`; a month with any request error is fetched again.
- The scheduled ICICI runs (16:00 / 21:00 IST) do the index first, inside the same request budget, then the expiries.
- ICICI allows 5,000 requests a day per user (ICICI's Breeze FAQ). Two scheduled runs of 4,000 each could pass that, so
  runs now share one daily allowance of 4,900, counted in the private repo (`state/breeze/usage.json`, IST days,
  recorded even when a run fails). The second run of a day uses what the first left. Remaining work at that pace:
  about 48,000 requests, so about 10 days of daily ICICI sign-ins.
- Owner asked: open interest is in every option candle (checked: 60,444 of 60,445 candles for NIFTY 3 Nov 2026, changing
  through the day).

### IBKR paper account connected (Sat 14 Nov 2026)
- Owner typed the paper login on the machine. The gateway first restarted endlessly: it runs inside its container as
  user 1000, the machine's user is 1001, so it could not read the password file or its settings folder. Owners fixed
  on the machine and in `set-login.sh` (re-running it now works).
- Logged in to the paper account (Simulated Trading), no phone approval asked. `check.py`: paper account confirmed;
  NIFTY = index `NIFTY50` on NSE, trading class NIFTY, 18 expiries, 299 strikes; BANK NIFTY 6 monthly expiries; no
  SENSEX (no BSE on IBKR). IBKR's multiplier is 1, so quantities are units, not lots: `trader/ibkr.py` fixed (it would
  have sent 1 unit for 1 lot). Prices: the paper account gets the live feed (type 1, no permission errors), so the
  owner's Market Data API form and "share with paper" both took effect; live bid/ask to be seen Monday 09:15.

### Paper trading program, first version (Sat 14 Nov 2026)
Owner: "start the paper trading program while we wait"; "every order to buy options should go with an attached child
stop loss ... once ... I make a decent amount of profit this stop loss order should cancel and a new trailing stop loss
should be activated"; checks every 2-3 seconds, trades in real time.
- New `trader/` package, one engine for live and replay: `book.py` (positions and money from fills only), `risk.py`
  (limits on every order: entry window 09:20-15:25, 1 lot an order, 4 open legs, 20 orders a day, ₹10,000 day's loss
  then close everything and stop; price older than 10 s or bid-ask gap over 25% refused; one entry per contract; a
  STOP file on the machine does the same), `engine.py` (one step every 2 s), `journal.py` (every decision, refusal,
  order and fill), `replay.py` (ICICI minute history), `ibkr.py` (IBKR gateway), `live.py` + `infra/trader/trader.service`.
- Stop-loss on every option buy: sent with the buy as a bracket, held on IBKR's servers (works if the machine is down).
  At +20% on the entry it is replaced by a trailing stop 10% under the highest price since: the trailing stop goes in
  first, in the same one-cancels-other group, then the fixed stop is cancelled, so the two can never both sell. If IBKR
  refuses a trailing stop on a contract, the fixed stop is kept and moved up by the program instead, never down. Any
  other exit cancels the stop first. Not on bought wings that cap a sold leg (a stop would remove the cap).
  25% / 20% / 10% are starting values in `trader/model.py` Settings, to be tuned on the ICICI minute history.
- First strategy plug-in: the expiry condor of `hub/rule_test.py` (rejected by the back-tests; there to exercise the
  program end to end). Nothing trades unless the machine's settings file names a strategy; default is watch only.
- Real accounts cannot be reached: the program refuses any account not starting "DU" (paper) and sends nothing.
- Tests: `python -m trader.selftest`, 32 checks on made-up prices (stop hit near the stop, trailing switch only after
  +20%, exit near 10% under the peak, kill switch sells once and never goes short, every refusal, settlement, condor).
  Replay on real ICICI minutes (4 expiries): orders, fills and settlement as expected; NIFTY 3 Nov 2026 checked by hand.
- Not yet tested against IBKR (paper login pending): the IBKR names of NIFTY / BANK NIFTY options, contracts vs units,
  whether NSE options take stop and trailing orders. `check.py` and the first paper session settle these.

### Oracle trading machine made, set up, and shrunk to the free size (Sat 14 Nov 2026)
- The self-continuing retry got `market-hub-trader` on its first ask (4 cores / 24 GB, Mumbai) and switched itself off.
  `bootstrap.sh` run on it: Docker, the IBKR gateway image (arm64, built 11 Nov 2026), Python with `ib_async` 2.1.0,
  India time. The gateway listens only inside the machine.
- Correction: I had said 4 / 24 was inside Oracle's free allowance (from a notice in the Oracle console). Oracle's
  Always Free page says 2 OCPU / 12 GB for Arm ("For Always Free tenancies, this is equivalent to 2 OCPUs and 12 GB of
  memory"); the account is on a free trial (13 Nov - 12 Dec 2026), which is the only thing covering 4 / 24. The claim
  that Pay As You Go keeps 4 / 24 free is not on Oracle's page: upgraded accounts pay for anything above the free size.
- Owner: "yes shrink it to 2 cores". `infra/oci_launch.py` now shrinks the machine to 2 / 12 if it is bigger (Oracle
  restarts it; disk, address and setup stay) and refuses to ask for more than the free size.

### ICICI download: 34 more expiries; Oracle retry schedule re-registered (Sat 14 Nov 2026, 02:35)
- Owner-started ICICI run: 34 expiries (SENSEX 5 Nov back to NIFTY / BANK NIFTY 28 Jul 2026), 3,889 requests, 0 errors,
  every listed contract except a few untraded far strikes. 36 of 409 saved, 373 to go; the 16:00 / 21:00 IST runs
  carry on whenever that day's ICICI sign-in is done.
- `oci-launch.yml`: GitHub never started the every-5-minutes schedule (no run in 2.5 hours; only the hand-started
  ones). Changed to minutes 7, 22, 37 and 52 of every hour; changing the line makes GitHub register it again.
- That did not start either (02:57 IST, none at :07 or :22). Now one run asks every 2 minutes for 5.5 hours and then
  starts the next run itself (`gh workflow run` with the job's own token), so it no longer depends on GitHub's
  schedule; the schedule stays as a backup. Free (public repo). Still switches itself off once the machine exists.

## 2026-11-13

### ICICI sign-in no longer lands on "405 Not Allowed" (Fri 13 Nov 2026, 23:55)
Owner: "fix the 405 issue". ICICI's daily sign-in returns to the phone app with a form post; GitHub Pages refuses any
post (checked live: HTTP 405), so the owner had to reload the page by hand.
- `docs/sw.js` (cache v61): the app's service worker now answers a form-post page load itself with a redirect to the
  same address (session value carried in the address, or copied from the form body if ICICI sends it there), so the
  page loads normally and `index.html` picks up `?apisession=` exactly as after the manual reload. No new service or
  account.
- Tested locally with a server that refuses posts like GitHub Pages (501) and a stand-in return page on another
  address: session in the address and session in the form body both land on Market Hub with the value saved and the
  address cleaned; the server saw only a normal page load (GET 200); no console errors; checked at 375 px.
- Live check after publishing (sw.js v61 served): a form post to the live app from another page landed on Market Hub,
  value picked up and address cleaned. The test value ("TEST-live-405") is refused by the relay's format check, so the
  real ICICI session was never overwritten; the test value was then cleared from that tab.
- Limit: works in any browser that has opened the app once (the phone has; the ICICI button is in the app). A browser
  that never opened the app still sees the 405, and a reload still works there.
- **Confirmed on the owner's phone, Sat 14 Nov 2026:** "connected without 405"; the day's download started at once.

### ICICI download for the expiry rule tests (Fri 13 Nov 2026, late night)
Owner: "go ahead with the ICICI download". The expiry rule tests price the evening-before entry at the exchange's
closing prices, and the review notes that closes of far strikes can be stale.
- `hub/breeze_history.py` (run with `breeze.yml`, module `breeze_history`): for each of the 409 recorded expiries
  (Oct 2023 - Nov 2026), every strike in its stored day-before chain, call and put, one-minute candles for the whole
  day before expiry and the whole expiry day. One request per contract covers both days (ICICI returns up to 1,000
  candles a request), so this costs no more requests than a half-hour window: about 40,000 in all at ~85 a minute.
  One compressed file per expiry, private repo only (`state/breeze/expiry_days/<INDEX>/<expiry>.json.gz`, about
  200 MB in all). Newest first; each run stops at a request budget (new `budget` input, default 4,000) and the next
  carries on.
- `hub/rule_real_fill.py` (run with `diag.yml`): rule_test's grid and walk-forward on the same expiries twice, at the
  closes and at the real 15:25 price (last trade 15:15-15:25; none means no price to deal at, so the trade is
  skipped), plus how far the closes were from what traded. Private repo only (`state/rule_test/real_fill.json`).
- `hub/breeze.py`: a dropped connection is retried 3 times (5, 10, 15 s) before counting as an error. The first test
  run stopped after ~2.5 minutes on one dropped connection ("SSL: UNEXPECTED_EOF") and saved nothing.
- **Small Oracle server froze** (`market-hub-ip`, Oracle Linux, ~500 MB usable): it accepted connections but stopped
  answering SSH ("Connection timed out during banner exchange"), so the second test run failed at the tunnel. Restarted
  from Oracle's console (owner's OK, 23:28 IST) and its package-list refresh timer (`dnf-makecache.timer`, a known cause
  of multi-minute freezes on this size) switched off; the server never installs software.
- **First real download (23:35 IST, test budget 300):** SENSEX expiry 12 Nov 2026, all 162 contracts, 90,375 candles
  (984 KB compressed); NIFTY expiry 9 Nov 2026, all 100 contracts, 63,375 candles (955 KB); no errors. About 130
  requests and 1 MB per expiry, so the whole download is ~53,000 requests (~14 runs) and ~400 MB.
- Sense-checked NIFTY 9 Nov: both days present (Fri 6 Nov and Mon 9 Nov), up to 376 minutes a session; on expiry
  day each option's last trade is a median Rs 0.10 from its value at the index close (the largest gaps are deep
  in-the-money puts that last traded hours earlier). The at-the-money straddle at 15:25 the day before cost Rs 335.20
  on ICICI against Rs 345.00 at the exchange close: the entry-price gap the comparison is built to measure.
- **Runs by itself** (owner approved): `breeze.yml` is scheduled at 16:00 and 21:00 IST and downloads the next 4,000
  requests' worth; the owner's only step is the day's ICICI sign-in. Without one, the scheduled run skips with a
  notice (green), not an error. Started by hand, it still fails loudly without a sign-in.

### Oracle Arm machine for IBKR paper trading: automatic retry (Fri 13 Nov 2026, late night)
- Owner chose IBKR India, NSE index options first, on Oracle's free Arm machine (Ubuntu 24.04). Create failed with
  "Out of capacity for shape VM.Standard.A1.Flex in availability domain AD-1" at 4 OCPU / 24 GB, 2 / 12 and 1 / 6
  (Mumbai has one zone; a free account cannot use other regions). Nothing in the settings was wrong: the shape was
  marked Always Free-eligible with no limit warning.
- `infra/oci_launch.py` + `.github/workflows/oci-launch.yml` (owner: "Automatic retry"): every 5 minutes asks Oracle
  for `market-hub-trader`, 4 OCPU / 24 GB, Ubuntu 24.04 Arm, `market-hub-ip`'s subnet, the same SSH key. "Out of host
  capacity" ends the run green; once the machine exists the workflow switches itself off. First run: authenticated,
  "500: Out of host capacity", green.
- Oracle API key added by the owner (Profile > Tokens and keys); its private key is the GitHub secret `OCI_API_KEY`
  (set by the owner). `OCI_TENANCY`, `OCI_USER`, `OCI_FINGERPRINT` (checked against the key file), `OCI_SSH_PUBKEY`
  set from the console's preview.
- IB Gateway on Arm: the community `gnzsnz/ib-gateway` Docker image publishes arm64 builds (from IBKR's own Linux Arm
  installer) with IBC for unattended daily restarts; paper mode by default, API reachable only from the same machine.
- Prepared while waiting for capacity, `infra/trader/`: `docker-compose.yml` (paper mode, India time, daily restart
  06:30, API on 127.0.0.1 only), `bootstrap.sh` (Docker, the gateway image, Python with ib_async, India time zone),
  `set-login.sh` (the owner types the paper username and password once; hidden, saved readable by that user only,
  never in git), `check.py` (refuses anything but a paper "DU" account; lists how IBKR names the three indices and
  their option expiries and strikes; places no orders).

### METHOD.md: blank lines doubling on every edit since 27 Oct 2026 (Fri 13 Nov 2026, late night)
Found while starting the ICICI back-test work. My own bug, from the 27 Oct rewrite of `hub/method_check.py`.
- **What happened:** `--pull` saved the file with Windows line endings, so a line break already stored as "\r\n" became
  "\r\r\n". Editors read that as two line breaks, and the next push saved them. Most edits since then doubled the
  blank lines: 1,819 lines on 26 Oct, 116,691 lines (473 KB) now. The text itself is intact (1,550 non-blank lines,
  every change kept). Two more doublings would pass GitHub's 1 MB limit for the read `method_check` uses, and the
  METHOD.md check would fail on every push.
- **Fixed in code:** METHOD.md is read and written with "\n" line breaks only; `--push` strips stray "\r" and refuses
  a file with two blank lines in a row. 4 new tests (27 in all, pass).
- **Repaired file:** rebuilt by replaying all 15 commits since the last clean version (26 Oct), keeping each line's
  real spacing. Same text as live, 1,845 lines, 241 KB, settings check passes. Local `extras/METHOD.md` replaced
  with it. Pushed to the private repo with the owner's OK (commit `db24d5c`); read back: 1,845 lines, no "\r",
  identical to the rebuilt copy, settings check passes.
- **Correction:** I said earlier tonight that the results-check v6 write-up still had to be pushed to METHOD.md. It
  had already been pushed at 09:01 IST (private repo commit `200343a`). The token steps I asked the owner to do were
  not needed.
- Not changed: the "Change history" list at the end of METHOD.md has the three 13 Nov items after the oldest
  (15 Oct) item, though the list is newest first. Left as is so the repair changes nothing but line breaks.

### ICICI Direct Breeze: minute-by-minute F&O history for back-tests (Fri 13 Nov 2026, night)
Owner: ICICI Direct's API is free and gives per-minute F&O data; use it for back-testing. The rule tests so far had
daily prices only, and Kite gives no history for expired option contracts.
- **Fixed address.** ICICI ties an API key to one fixed internet address (SEBI rule from 1 Apr 2026). AWS charges
  about $3.65 a month per address after its 6-month free plan, so the owner chose Oracle Cloud's Always Free plan:
  server `market-hub-ip` (VM.Standard.E2.1.Micro, India West Mumbai) with reserved address **130.210.31.37**. Nothing
  is installed on it; jobs reach ICICI through it over SSH.
- **ICICI app** "Market Hub backtest" registered with that address. ICICI's form refused the relay's long address as
  the return link ("Resource not available.", twice); the phone app's short address works, so ICICI's daily sign-in
  returns to the phone app, which hands the day's session to the relay (`relay/Breeze.gs`, signed-in phone only).
  Settings on the phone has a "Sign in to ICICI" button (link built by the relay; needs script property
  BREEZE_API_KEY).
- **Download job** `.github/workflows/breeze.yml` (by hand): today's session from the relay, SSH tunnel to the fixed
  address (checks requests really leave from it), then a `hub/` module. `hub/breeze.py` is a minimal client after the
  official SDK (customerdetails, historicalcharts v2). `hub/diag_breeze.py` is the first check: spot, current and
  three-year-old options, Bank Nifty, Sensex, 1-second futures. Logs show counts and dates, never prices.
- Secrets added by the owner: BREEZE_API_KEY, BREEZE_API_SECRET, ORACLE_SSH_KEY.
- **First check passed (22:55 IST).** Requests left from 130.210.31.37; ICICI accepted the sign-in; one-minute candles
  (open, high, low, close, volume, open interest) came back for NIFTY spot, a NIFTY option expiring 17 Nov 2026, a NIFTY
  option that expired **28 Dec 2023** (so expired contracts about three years back are there), a Bank Nifty option and
  a Sensex option. ICICI reads the times in a request as Indian clock time even when they end in "Z".
- **Open: the daily sign-in lands on "405 Not Allowed".** ICICI sends the browser back with a form post, which GitHub
  Pages refuses; the session value is in the address, so loading the same address again works (done by hand tonight).
  Needs a permanent fix before routine use.

### Dashboard: Ideas and F&O as on the phone (Fri 13 Nov 2026, night)
Owner: "I need the Ideas and F&O tab on the dashboard." The phone's F&O suggestions were not on the dashboard at all.
- New **F&O** section (was "Trading"): **Option ideas** with two tabs, *Index options* (hub/fno.py's trade for each
  index's next expiries, legs, credit, max loss, breakevens) and *NIFTY 50 stocks* (the stock option screen: qualifying
  trades and why each name was rejected), then Expiry meter, Positioning and Paper trading. Data through the relay's new
  `adminFno` (site/fno.json, site/stocks.json), the same files the phone reads.
- **Ideas** section: the Shortlist item now has the Watchlist as its second tab, as the phone's Ideas tab does (it moved
  from Portfolio, which keeps Holdings).

### Live audit with the Kite login: every screen, phone and dashboard (Fri 13 Nov 2026, evening)
Owner asked for every screen to show correct data. Checked signed in, Kite logged in, on real data after the close: the
phone (Home, Brief, F&O, Ideas, Desk, stock reports) and every dashboard page (Today, Shortlist, Screens, Rankings,
Companies, Sectors, What's new, Calendar, Expiry meter, Positioning, Paper trading, stock reports with every chart range
and the Peers tab). Stock reports checked against reality: Coal India, HDFC Bank, Antelopus, Titan. 13 faults:
- **Index option prices dated 27 and 29 Oct.** The weekly expiry-history run failed on Sat 7 Nov (the expired GitHub
  key), so the panel stopped a fortnight back. Re-run by hand; it runs again each Saturday.
- **Bank Nifty's 23 Nov expiry shown twice, with two different trades.** Bank Nifty has only monthly expiries, so
  "nearest" and "monthly" were the same contract, priced on two different bands. Shown once now (`hub/fno.py`).
- **FII/DII flows a day behind.** NSE posts the day's flows after 18:00; the 18:07 run read Thursday's, and over a
  weekend that stays until Monday. `daily.yml` runs again at 20:30 IST (a second run changes nothing else).
- **Insider trades counted three times.** BSE's insider file repeats one disclosure; Coal India's single government
  sale on 27 May 2026 (Rs 5,549 cr, the 2% stake drop in its shareholding) read as -16,647 cr. Repeats are dropped
  (`hub/insights.py`); every company's insider totals and the Desk's "Promoters buying" list were affected.
- **Results label a quarter behind for 295 companies.** When the exchange filing is newer than BharatStock's, its growth
  is shown, but the label named BharatStock's quarter (Coal India: "Quarter to Jun 2026" over Sep 2026's +46.4%). The
  phone's Results line and the dashboard's "Results to" chip now name the quarter shown.
- **Dashboard Screens page used the uncorrected figures.** The early-multibagger list kept BharatStock's growth where
  the company page showed the company's own filing (Antelopus revenue +353.7% vs +116%, InfoBeans +151.9% vs +30.1%).
  The list now takes the same corrected growth and margin, and its growth gates and rating are re-worked
  (`hub/library.py` exchange_growth_to_mb; 271 of 2,363 rows on today's data). Live from the next library run.
- **Dashboard chart 1D / 5D / 1M showed "Invalid time value" after the Kite login.** This morning's range fix cut every
  series by date, but Kite's intraday bars carry clock times; it was only tested before the login. Only daily bars are
  cut now. (Found by clicking every range with the login live, as the 13 Nov audit rule asks.)
- **What's new listed June 2026 shareholding moves** and dated holding moves by the results quarter. Now dated by the
  shareholding quarter and shown only while that quarter is the latest (about four months).
- **Companies list led by near-empty rows** (sorted by rules met, an 11%-data company with 7 of 8 came first). Opens on
  "Data 40%+" now.
- **Titan's 1-year return: +26.5% at the top of its page, +30.4% in its Peers table.** The library counted 252 sessions
  back (about four sessions more than a year) and from the morning's prices. `ret_12m` now counts back 365 days, as the
  header, NSE and Kite do (Titan on Thursday's close: +27.8%, was +30.4%), and the Peers row of the company being viewed
  shows the header's live figure. METHOD.md updated first. Every company's 12M changes slightly from the next run.
- **"Last quote · 19:58 IST" for VIX, the indices, USD/INR and the portfolio** hours after they stopped trading. After
  each market's close they now say "Close · day" (phone and dashboard); MCX gold and crude keep their time.

### Results reader, second pass: mislabelled quarters and wrong-scale filings (Fri 13 Nov 2026)
The 07:00 fix (below) re-checked every company once. A scan of the results for impossible figures then found 129
companies with revenue growth above +150% or below -70%; most are genuine (small bases, acquisitions), but four came
from two more reading faults in `hub/nse_results.py`, and because the exchange figure wins, they replaced BharatStock's
correct ones.
- **A plain quarter tagged with year-to-date dates.** Ingersoll-Rand's and Dhanlaxmi Bank's Jul-Sep 2025 filings (and
  Oswal Pumps') give a "from" date of 1 Apr although the figures are one quarter. Taking off Apr-Jun left a sliver, so
  growth read +5,904%, +4,572% and +1,871%. Now a revised filing with a proper quarter is preferred, and a "year to
  date" that is not clearly bigger than the previous filing's is used as the quarter. Now +23.5%, +24.0%, -6.2%.
- **A filing in the wrong scale.** Metro Brands' consolidated Jul-Sep 2025 filing says revenue Rs 6.5 cr (standalone the
  same quarter: Rs 636 cr), so growth read +11,115%. A quarter more than 50 times off every neighbouring quarter of the
  same basis is now left out; that company's figures fall back to the margin check and BharatStock's growth stands.
  (Comparing with the other basis was tried first and wrongly flagged Coal India, a holding company whose standalone
  revenue is a sliver of the group's.)
- Checked on GitHub (`diag_results_check`) on 15 companies' real filings: the four above fixed; Coal India +46.4%,
  Coforge +54.8%, Hatsun +21.7%, TCS, Reliance, Titan, Bajaj Holdings, Tata Investment unchanged. Tilaknagar +166% and
  MTAR +200% are what the filings say (Tilaknagar bought Imperial Blue).
- `VERIFY_VERSION` and `RECHECK_ALL_FROM` 5 -> 6: every company is re-checked once more. This uses NSE's free filings,
  not BharatStock. METHOD.md updated first (private repo, 200343a).

### Audit for sense, not just loading: four faults fixed (Fri 13 Nov 2026, 07:00)
Owner found two faults earlier audits missed (peers, chart range) and asked what else was missed. A screen-by-screen
audit on today's real data, checking content against reality, found two more, worse ones in the figures themselves.
- **Six-month figures read as one quarter.** NSE's Jul-Sep 2026 filings for some companies carry revenue only for the
  year to date. `hub/nse_results.py` read the first period it found, so Coal India showed revenue +199.6% (really
  +46.4%) and Coforge +193.5% (really +54.8%); because the company's own filing wins over BharatStock, these replaced
  the correct figures, and the cross-check said "ok". Now the three-month period is read, or the quarter is worked out
  as the year to date less the previous filing's. Every company is re-checked once (a version change used to re-check
  only failed checks, which would never have reached Coal India). Checked on GitHub on real filings.
- **P/E from EPS that did not match the profit.** IOB's EPS added up to about 5x its filed profit (P/E 1.6, really
  about 8). P/E is now checked against the last four quarters' profit and uses market value / profit when they are more
  than 30% apart. Every company's results are re-fetched once for this (about 2,600 BharatStock requests, inside the
  daily allowance, lowest priority so new filings come first).
- **Peers were "any company of the same size".** NSE's industry list covers ~760 of ~2,600 companies; Antelopus Selan
  (oil producer) was shown next to a microlender and a property developer. BSE's four-level classification is now read
  for every BSE-listed company (`hub/classify.py`, free); peers are the same basic industry first, then group, then
  industry, then closest in size. The same classification now fills the industry for sectors, the Shortlist's
  2-per-industry cap and the industry P/E check (METHOD.md updated first).
- **Chart range buttons did nothing before the Kite login** (dashboard; phone 1M showed a year). The fallback daily
  series is now cut to the chosen range, with a line saying minute charts appear after the login.
- Also: multibagger list column "Promoter" renamed "Promoter trades" (it shows buying/selling, not the stake).
- Chart: fitted again once it has its real width (drawn in a background tab it showed only the last ~117 bars on every
  long range); dividend/results markers before the first bar shown are left out (they piled up on the first bar).
- Heatmap kept to the 750 largest companies now that every company has an industry; Sectors says "N companies".
- Checked and genuine (not faults): EPL promoter 26% to 0% (promoter sold out; funds' share rose 28% to 48%), Sterlite
  Tech profit +12,825% (from a Rs 4 cr base), Netweb revenue x4.
- `CLAUDE.md`: audits now test fallback states and sense-check content.

### Trading rules reviewed like a risk desk (Fri 13 Nov 2026)
- `hub/rule_test.py`, `hub/rule_review.py`, `hub/diag_gap_rule.py`: rules tested walk-forward with full costs, tail
  risk and the bar raised for the number of settings tried. Results are in the private repo only (state/rule_test/).
  The gap-rule test now refuses to save an empty result (its first run was before the Kite login).

## 2026-11-12

### GitHub keys expired: private data unreadable Fri 6 - Thu 12 Nov 2026 (Thu 12 Nov 2026, 17:50)
- **What happened:** both keys to the private data repo (fine-grained, GitHub's 30-day default, made 7 Oct 2026) expired
  on Fri 6 Nov 2026. Every job that reads or saves private data failed with 401: the daily forecasts, morning calls, expiry
  meter (no call on the SENSEX expiry, Thu 12 Nov), library, AI summaries, insights; the dashboard showed "Could not load
  the library (401)". Live quotes and the Kite login kept working. The record has no forecasts or meter for those days.
- **Fixed:** both keys renewed until Thu 11 Nov 2027 (relay `ADMIN_READ_TOKEN`, GitHub secret `PRIVATE_REPO_TOKEN`);
  daily job re-run (success), the other failed jobs re-run; dashboard library loads again.
- **Warning:** the daily source check did email each day, but as 33 symptoms with the cause buried. `hub/source_health.py`
  now checks the key first: a refused key is one clear problem naming the two keys to renew, and GitHub's expiry header
  gives a warning 14 days before they run out (from Fri 29 Oct 2027).

## 2026-11-05

### Expiry meter: the morning call's range and chance changed after the morning run (Thu 5 Nov 2026, 12:00)
- **First live check of the new meter (SENSEX expiry).** The call's centre, the live odds and the settle range all worked.
  But the "fixed" call was not fixed: it should have read Up, about 9 in 10, 77,425 - 79,057; after 09:27 it read Up, about
  8 in 10, 76,537 - 79,974.
- **Cause:** the daily run started by the morning login re-read the "evening-before" straddle at the strike nearest
  yesterday's close, after SENSEX had opened about 1.9% higher. That is a deep in-the-money option: 1.80% against the
  evening's 0.85%. Fix: never read it on the expiry day itself (`hub/tracker.py`). Today's stored figure and logged
  morning entry were put back to the evening's values. Earlier expiry days' logged entries were normal.

## 2026-11-04

### NVIDIA checked: the key is fine, the models had gone (Wed 4 Nov 2026, 21:05)
- **Correction to the entry below:** NVIDIA's service was not down. `hub/diag_nvidia.py` on GitHub tried all 64 chat models
  in NVIDIA's list: 11 answered, 47 said 404, 5 timed out, 1 failed. Every older model the brief used is among the 404s,
  though the list still shows them; NVIDIA's own page marks the free version of the old main model "Deprecated". The test
  run at 21:04 wrote the brief through NVIDIA again, with no error. The brief now uses `nemotron-3-ultra-550b-a55b`, with five other models that passed.

### Written brief and bulk-deal dates fixed (Wed 4 Nov 2026, 12:30)
- **Written brief stuck on Mon 2 Nov 2026.** From 2 Nov NVIDIA's first model timed out at 120 s on every run, and a timeout
  ended the model loop, so the backup models were never asked; Gemini's fallback then hit its free quota (429). Seven runs
  failed in a row. A timeout, 429 or server error now moves on to the next NVIDIA model (about 5 minutes at most in all,
  so the daily job keeps its time). The 12:06 test run showed the first three models now answer 404 (not found for this
  account), so newer models from NVIDIA's own list are tried after them, and Gemini switches to its lighter model, which
  has its own free quota, when Flash says 429. `hub/narrate.py`.
- **Bulk deals showed "last day 30 Oct, 5 days old" although 2 and 3 Nov were stored.** NSE's dates ("03-NOV-2026") were
  sorted as text, so 02-NOV came before 30-OCT. Days are now sorted by date and published as 2026-11-03, which also fixes
  the dashboard's Bulk deals order and its "since" date. `hub/bulkdeals.py`.
- Checked live at 12:00: last night's and this morning's daily runs passed (meter step included; morning-call record 3 of
  4); live quotes current. The 09:58 live-quotes run failed only because Kite was not logged in yet.

## 2026-11-03

### Expiry meter rebuilt: a fixed morning call and settlement odds (Tue 3 Nov 2026, 16:00)
- **Why (owner):** "It is hardly predicting anything. It is just following whatever the market is doing." Correct. On all 7
  recorded expiries the "expected close" was the forward, never more than 70 points from the live price; its small offsets
  pointed the right way about half the time; the NIFTY meter switched sides of the last close 30 times on 27 Oct 2026. Its
  "in range 22 of 30" came from a band 1,000-1,300 SENSEX points wide at 10:00.
- **What was tested first:** 98 intraday signal/time pairs on 399 past expiries (Oct 2023 - Oct 2026), each expiry predicted
  only from earlier ones: momentum, gap, day average, range position, max pain, gamma strike, gamma regime, FII futures,
  PCR, first half hour. None beat "close = the level now". The only real edge is GIFT Nifty at 09:00 (right about 2 in 3 on
  past expiry days, 8-9 in 10 on the strongest mornings).
- **The new meter** (dashboard Expiry meter page and phone F&O tab):
  - *Morning call*, made at 09:00 from GIFT Nifty and fixed for the day: "Up · 7 in 10 · likely close 23,550", then
    "right so far / wrong so far" and, after the close, "call right / wrong".
  - *Chance it settles above* each strike near the level, plus the 8-in-10 settle range: from the level now, the time
    left and the index's 20-day volatility, read from 150 past expiries. Checked on 319 expiries it was honest: said
    70-80%, happened 71%; said 20-30%, happened 26%.
  - *Meter record*: every expiry's morning call (2 of 3 right so far), the odds as tested and as checked live, and the
    option-flow signals, which get tested from 60 recorded expiry days (7 so far). Nothing switches on by itself.
- **Removed:** the expected close, its gauge and chart line, the "likely close range", the track record and the replay
  scoreboard. The relay's Europe/US weights are pinned at 0 too (`EXP_SPREAD`).
- **Files:** new `hub/expiry_meter.py` (daily.yml step, writes site/expiry_meter.json; source check watches it);
  `relay/Expiry.gs` (`expMeterCfg_`, `expMorning_`, `expOdds_`), `relay/Market.gs` (GIFT's 08:45 bar), `relay/AdminPage.html`,
  `hub/expiry_day.py`, `docs/index.html` (phone cache v55). METHOD.md section 7 updated first.

## 2026-10-29

### Evening check; the 14:45 runs now start on time (Thu 29 Oct 2026, 19:00)
- **Checked tonight:** the evening run started at 18:05 and passed; the option screen wrote its first progress report
  (18:07, ok); the phone card moved to Fri 30 Oct 2026; Thu 29 Oct is scored (4 pre-open days, 15 live readings).
- **Found: the 14:45 slots ran after the close.** GitHub started `close-estimate.yml`'s 14:45 run at 15:28 (28 Oct) and
  15:30 (29 Oct), so the day's last live estimate was never recorded; `expiry-theta.yml`'s "final check, 45 minutes
  before the close" ran at 15:21 and 15:26 (26 and 27 Oct). The afternoon market loop is already running at 14:45, so it
  now starts both itself (expiry-theta only Mon/Tue; it does nothing when NIFTY has no expiry). Their schedules stay as
  backups; a late duplicate records nothing after 15:30.

### Checked the other session's 29 Oct work on live data; two gaps fixed (Thu 29 Oct 2026, 13:15)
- **GIFT rolling walk-forward: run for real** (first live run). Refitting on the last 250 days each day, over 477 days:
  direction right 71.5% NIFTY, 68.3% BANK NIFTY, 70.2% SENSEX; error 0.48% vs 0.61% for "no change" (NIFTY). Adding the
  S&P makes it slightly worse (69.8%). Stable over time; GIFT alone stays.
- **The new progress reports were never written.** Today's AI summaries run ended with "progress report not sent:
  PRIVATE_REPO_TOKEN is not set": neither the summaries step nor the option-screen step in `daily.yml` passed the
  private-repo token, so the new check silently did nothing. Both steps now have it. And `check_progress()` read only
  reports that exist, so a report that never arrives looked fine: the two report files are now in the daily check's
  freshness list (flagged if missing or stale), like every other data file.
- **AI summaries cancelled at the time limit on 27 and 28 Oct** (flagged by the daily check; fine today). One document
  ran 27 and 37 minutes; the 35-minute budget is checked only between documents. `requests`' timeout bounds the gap
  between chunks, not a whole download, so a slow server can drip a PDF for half an hour (the likely cause; the log did
  not name the document). Each document now has a hard limit (15 minutes, and never past 41 minutes into the job), runs
  in a background thread, and its name is printed when it starts, so a stall is named and the save step always runs.

### Two more fixes from the 27 Oct outside review -- found mid-way that another session had already acted on both
Owner approved building a rolling walk-forward for GIFT Nifty and a generic "did this job actually do anything"
check. Partway through, found that a second, independent session had already worked this same repo on 27 Oct and
built its own fixes for the same two findings (`hub/diag_gift_open.py`; `hub/source_health.py`'s retirement-trigger
and fail-loudly changes) -- this session's local checkout was two days stale and didn't know. Stopped, synced to
the real `main` (no conflicts: different files, or the same file at a different, non-overlapping location), checked
each addition is genuinely complementary rather than a duplicate before keeping it. Both findings now carry fixes
from both sessions, noted as such in STATUS.md.

- **GIFT Nifty: rolling walk-forward, alongside the 27 Oct disagreement-day test** (`hub/diag_gift.py`; the other
  session's `hub/diag_gift_open.py` tests a different axis -- GIFT vs the actual 09:08 open -- and already found
  a real gap, acted on with the 09:08 switch). This adds `_rolling_wf()`: retrain on a trailing 250-day window,
  predict one day ahead, slide forward -- the method `hub/us_cue_test.py` already uses for the S&P cue, testing
  stability across *time* rather than across GIFT/open disagreement. New fields
  `rolling_walkforward_gift_alone`/`_gift_spx` in `diag_output/gift.json`, kept alongside `both_second_half` so
  the two stay comparable. Checked against synthetic data with a known relationship before trusting it (recovers
  the planted beta's hit rate, returns `None` rather than crashing on a too-short series) -- not yet run against
  the real GIFT history (needs a live Kite token only `diag.yml` has); first real numbers come from the next
  dispatch.
- **A second channel for "this job did nothing," for the two jobs the 27 Oct fix structurally can't cover**
  (`hub/source_health.py`'s new `report_progress()`/`check_progress()`). The 27 Oct fix makes a job raise loudly
  and relies on `check_jobs()` seeing the workflow fail -- which only works when the step isn't allowed to fail
  and the code doesn't force its own exit code. Checked both targets against their actual workflow files before
  building this: `hub/stocks.py`'s step in `daily.yml` is deliberately `continue-on-error: true` (so one failure
  doesn't skip bulk deals/admin publish/the commit), and `hub/summaries.py`'s own `__main__` always calls
  `sys.exit(0)` regardless of what happened inside. For both, `check_jobs()` can never see a failure no matter
  what the job does -- confirmed this is a real, different gap, not a second fix for the same hole. `hub/stocks.py`
  now reports whether the Kite spot prefetch actually got anything back (the precise 14-23 Oct signature);
  `hub/summaries.py` reports whether work existed with nothing to show for it and no explanation (done/failed/
  deferred/error all empty -- the precise 20-23 Oct signature, a regression guard since that bug is already fixed
  structurally). Each job reports every run, success or not, to its own file (`state/progress/<job>.json`) -- a
  report written only on failure would never clear itself once the job starts working again; one file per job so
  two jobs reporting at once can't race each other's write. Checked with a mocked GitHub API (no real network, no
  token): a bad report is flagged, a later good report for the same job clears it, two jobs' reports never
  interfere. `hub/library.py` deliberately left out -- "zero new filings today" is a normal, correct outcome
  there, not a bug, and a naive `processed == 0` rule would just be noise.

## 2026-10-27

### Market holidays: the next session skips NSE trading holidays (Tue 27 Oct 2026, 13:00)
Until now "the next session" was the next weekday, so on a weekday holiday the close estimate targeted a day the market
was shut and its records were never scored; the old ten-tool forecast did the same (it "forecast" Tue 20 Oct 2026, a
holiday, and settled on Wednesday's close under Tuesday's date). `hub/holidays.py` reads NSE's free trading-holiday list
(refreshed by every daily run into the private `state/holidays.json`; a failed refresh keeps the stored list). The day
horizon, the session count behind the range, the feed and both recorders now skip holidays; the recorders stay quiet on
a holiday instead of failing for "nothing to record". Checked against 2026: every weekday without a NIFTY close is on
NSE's list and nothing else is. Next weekday holidays: Tue 10 Nov and Tue 24 Nov 2026.

### The evening update starts at 18:05 reliably (Tue 27 Oct 2026, 12:45)
`daily.yml`'s 18:00 schedule started at 20:31 on Mon 26 Oct (GitHub delays when a scheduled job starts), so the phone
moved to the next session 2.5 hours late. GitHub does not delay a job that is already running, and the afternoon
`market-loop.yml` run is running at 15:35: it now waits until 18:05 IST and starts `daily.yml` itself (needs
`actions: write`; free on a public repo). The 18:00 schedule stays as a backup. A relay timer was the alternative, but it
needs a new Google permission on the relay script that only the owner can grant.

### A dated decision on retiring the old ten-tool forecast (Tue 27 Oct 2026, 12:35)
Outside review finding 1 (two engines, no retirement trigger). Once the new close estimate has 20 scored days (about
Tue 24 Nov 2026), the daily source check compares both on the same days and emails the result ("new estimate error
x% vs old y%") every few days until the owner decides whether the new one takes over the Desk record and the F&O and
Brief ranges (`hub/source_health.py`, `RETIRE_DAYS`).

### New jobs fail loudly instead of succeeding with nothing (Tue 27 Oct 2026, 12:20)
Outside review finding 3 ("a job reports success while doing nothing"), applied to yesterday's new jobs:
- Found a real case: before the morning daily run the feed's "today" block is the previous day's result, and the
  close-estimate recorder and the news score both skipped the day while reporting success (it did not happen today only
  because the morning run came at 08:10). Both now read the next-session block in that case.
- The recorder now fails (so the daily source check emails) when a weekday has nothing to record, or when it runs in
  market hours without a live quote (Kite login missing). The news score fails on a weekday with no session in the feed.
- The daily source check now flags an index that expires on its next session without the evening-before straddle
  (the card would quietly fall back to daily volatility).

### The card switches to NSE's pre-open level at 09:08 (Tue 27 Oct 2026, 12:00)
Owner: "add the 09:08 pre-open switch". NSE's pre-open auction sets the opening level at 09:08; on about 1 day in 5 it
goes against GIFT and the GIFT estimate has no skill (test above). From 09:08 the card uses that level (labelled
"Pre-open") with the full-session range, about seven minutes earlier than before. It only switches when the quote is
timed 09:08 or later and has moved off yesterday's close, so if Kite's index quote does not update before 09:15 nothing
changes. Also fixed: before 09:08 a quote stamped today labelled yesterday's price "Close · <today>"; today's date now
appears only after 15:30. Phone v54. Whether Kite updates at 09:08 will be seen tomorrow morning.

### Tested: the close estimate on days GIFT Nifty and NIFTY's open disagree (Tue 27 Oct 2026, 11:30)
From the outside review (finding 2); owner: "yes run it". `hub/diag_gift_open.py`, 725 sessions (Nov 2023 - Oct 2026):
- NIFTY opened in GIFT's direction 83% of days (BANK NIFTY 81%, SENSEX 79%); the open held about 90% of GIFT's move.
- On the other days (about 1 in 5) the pre-open estimate had no skill: direction 47-53%, error no better than "no
  change". That is the single-signal weakness the review suspected, now measured. It cannot be seen before the open,
  so the morning odds stay as they are (they are right on average); from 09:15 the card works from the live level.
- GIFT's leftover beyond the official 09:15 open first looked predictive (NIFTY 61%, SENSEX 63%) but it was an artefact
  of the stale opening print: measured from the 09:30, 10:00 and 11:00 levels it predicted nothing (52-54%, no error
  reduction). No change to the estimate.
- First real use of `method_check --pull/--push` (yesterday's change): METHOD.md updated through it, worked end to end.

### METHOD.md: dropped the local sparse-clone, guard now talks to the GitHub API directly (owner-approved)
Implements the proposal from the outside review below. `hub/method_check.py` no longer searches for a local clone
of `market-hub-private` (the old `find_doc()`'s three-path search, and its "checked out inside vs. beside this
repo" distinction that caused a false guard failure on 15 Oct, are both gone). It now reads METHOD.md and the
private repo's commit history for it live over the GitHub API -- `fetch_doc()`, `doc_last_commit_ts()`, `push_doc()`
-- reusing the exact `PRIVATE_REPO_TOKEN` request pattern `hub/site_data.py` already has (`site_data._headers`/
`_request`), not a new one.
- New commands: `python -m hub.method_check --pull` saves the live document to `extras/METHOD.md` for editing
  (no git clone, just a file); `--push extras/METHOD.md "message"` commits it straight back (one Contents-API PUT,
  with a sha-conflict retry if someone else pushed in between); `--write` with no `--doc` now pulls a fresh copy to
  `extras/METHOD.md`, syncs the settings table's values from the code, and tells you to review and push it.
- The coverage check (does a prediction-engine change have a matching METHOD.md update) is actually more correct
  now, not just simpler: it always asks the private repo's real GitHub history, never a local clone's idea of "I
  edited this a minute ago" -- the old git-log-based version would have passed on an edited-but-not-yet-pushed
  local copy, which was never really true.
- `.github/workflows/method-doc.yml`: dropped the second `actions/checkout` (sparse-checkout of market-hub-private)
  entirely; the job now just sets `PRIVATE_REPO_TOKEN` as an env var and installs `requests`. One less step, nothing
  to get the sparse-checkout flags wrong on.
- `hub/method_check_test.py` rewritten: 23 cases, all pass, no network calls anywhere (`fetch_doc`/
  `doc_last_commit_ts`/`pull_doc`/`push_doc` are monkeypatched rather than exercised against real git repos or the
  real API, since a test must never depend on `PRIVATE_REPO_TOKEN`).
- CLAUDE.md's "Making changes" section updated to describe `--pull`/`--push` instead of the sparse-clone setup.
- **Not yet verified end to end**: I was never given `PRIVATE_REPO_TOKEN` (correctly -- it is the owner's secret),
  so the actual API calls have only been checked by unit test, never against the real private repo. First real
  check: the next push to `main` (the `method-doc` workflow run), or the owner running `--pull`/`--push` locally.

### Outside review of the last two weeks' changes (owner asked for critique, no code changed)
Owner asked for an opinion on the recent changes and how the app works, "no changes, you are only the critique" --
read the whole CHANGELOG and checked several claims directly against the code (confirmed `hub/tracker.py` still
runs the old ten-tool engine alongside the new `hub/close_estimate.py`; confirmed `hub/expiry_theta.py`'s `LOTS = 1`
safety gate still holds).

**Correction, same day:** this entry originally said the GIFT Nifty beta was "walk-forward tested in
`hub/us_cue_test.py`" -- wrong on both counts. `hub/us_cue_test.py` only covers the US/S&P cue (the fallback path,
used when GIFT is unavailable); the GIFT test is `hub/diag_gift.py`, run on GitHub via `diag.yml`, output committed
at `diag_output/gift.json`. And its evidence isn't a rolling walk-forward like `us_cue_test.py`'s -- it's a single
first-half/second-half split. Checked the real numbers in `diag_output/gift.json` before correcting this: the
held-out second half's hit rate (`gift_alone_hit`) is 72.4% (NIFTY), 68.2% (BANK NIFTY), 70.4% (SENSEX) against
68.9%/64.1%/67.7% on the full 724-session sample -- holding up, not degrading, on data the fit never saw. Real
reassurance, just a different and slightly weaker form of it (one split, not a rolling one) than originally claimed.
Five findings recorded in STATUS.md ("Outside review, 27 Oct 2026"): the two parallel forecast engines with no
retirement trigger for the old one; the GIFT-Nifty single-signal dependency traded against ensemble robustness;
a recurring "job reports success while doing nothing" bug shape caught three times by the owner noticing, not by
monitoring; the METHOD.md public/private decision made after merging rather than before (what forced the 16 Oct
history rewrite); and feature velocity outrunning the free-tier Actions-minutes budget it depends on. Also recorded:
a concrete proposal to simplify METHOD.md's cross-repo setup (drop the local sparse clone for the GitHub Contents
API) -- a decision for the owner, not implemented.

## 2026-10-26

### The card moves to the next session in the evening (Mon 26 Oct 2026, 21:20)
Tonight's check: after the close the feed kept today as the card's day (to show its result) until midnight, so the new
estimate for the next session would only have appeared after the next morning's run (about 08:30). The feed now also
carries the next session's estimate once today's close exists, and the card switches to it (phone v52). A morning run
that cannot read the expiry straddle keeps the evening's figure. Tonight's daily run started at 20:31 IST, 2 h 30 min
late (GitHub's schedule delay).

### After 15:30: the card shows the day as closed (Mon 26 Oct 2026, 15:50)
Between 15:30 and the evening update the card still had today as its target, so it would have shown a GIFT-based
"estimate" for a session that had already closed (GIFT keeps trading), and the top row labelled today's last price with
the previous session's date. Now it shows "CLOSED", "Close · <today>" and a note that the official close and the next
estimate come with the evening update. Phone v51.

### Expiry-day close estimate (Mon 26 Oct 2026, 16:00)
Owner: "make it better at expiry specifically". Tested on 402 past expiries (`hub/diag_expiry_close.py`):
- **Max pain and option walls do not pull the close**: towards max pain only 39-55% of the time at every hour for NIFTY
  and SENSEX, and adding them made the estimates worse. Not used (also not before the open).
- **The evening-before straddle sizes the day better** than recent volatility. On an index's own expiry day the morning
  range now comes from it (read from Kite by the 18:00 run).
- **Expiry afternoons are calmer**: the real range at 14:00 is about 25% narrower than on other days and about 45% at
  15:00. The live range on expiry days follows its own curve, held at its 15:00 width after 15:00 (NSE's close is the
  15:00-15:30 average). Phone v50. Tomorrow (Tue 27 Oct 2026) both NIFTY (weekly) and BANK NIFTY (monthly) expire.

### Market loop starts at 08:45; USD/INR labelled as futures (Mon 26 Oct 2026, 15:20)
- `market-loop.yml` started at 09:43 today (scheduled 09:10; GitHub delay), so paper orders and watchlist moves were not
  checked from 09:15 to 09:43. It now starts at 08:45 and waits for 09:15; the second run is queued for 11:45 and takes
  over when the first stops (3 h 30 min each).
- The USD/INR tile and strip show Kite's front-month futures (95.53 today), not the spot rate: labelled "USD/INR fut"
  when live (phone v49, dashboard). Found in the 26 Oct live audit.

### Close-estimate card: direction odds, typical miss, strike odds (Mon 26 Oct 2026, 15:40)
Owner: "80% range is of no use". The card (phone v48) now shows the estimate, the direction from the last close with its
chance ("Up from 22,600 · 66% chance"), the typical miss in points, and the chance of closing above three round strikes
around the estimate; the reason and the 80% range are behind a tap. All are read from the same tested estimate and range
(normal in log terms). The typical miss uses current volatility (NIFTY about 1.0% a day now against about 0.6% on
average over two years), so it is wider than the two-year averages quoted in chat. The recorder saves each stated chance
so the feed can check that "66%" comes true about two times in three.

### Expiry days: GIFT Nifty still works; part of its move fades (Mon 26 Oct 2026, 15:20)
Owner: "see if it can predict tomorrow's expiry close". On 145 NIFTY weekly expiry days GIFT's 09:00 move called the
close's direction right 68% (NIFTY), 66% (BANK NIFTY), 67% (SENSEX), and 89% / 77% / 89% on the biggest 30% of moves.
Only about three-quarters of the move carried to the close (beta 0.76 against 0.94 on other days), so on a NIFTY expiry
day the estimate uses the smaller factor (`config.GIFT_BETA_EXPIRY`) and the card says part of the move usually fades.
Phone v47. The dashboard's Expiry meter (intraday, option walls) is unchanged.

### Relay: GIFT Nifty in the live quote; dashboard 52-week range and paper chain refresh (Mon 26 Oct 2026, 15:05)
Pushed during market hours on the owner's instruction ("Push the relay changes now instead of 15:37").
- **GIFT Nifty** joins the one Kite snapshot (`SNAP_BASE`); `?mode=quote` now carries `gift` = live price and its 15:30
  IST price on recent days (`giftRefs_`: one Kite historical call, cached 3 hours). The phone's pre-open estimate uses it.
- **52-week range** on the dashboard came from daily closes (NTPC ₹298-410 against NSE's ₹292.05-414.40); now from the
  daily highs and lows, in the stats and the chart's 52W lines (live audit, 26 Oct).
- **Paper-trading option chain** loaded once and kept its first prices under a "Live" label; it now reloads every 30
  seconds in market hours without clearing the screen, and ignores late answers (live audit, 26 Oct).

### Daily news score, recorded to be tested (Mon 26 Oct 2026, 14:50)
Owner: "Also add the Gemini news score recording". No free news history exists to test a news signal, so this builds
one. Each weekday before the open Gemini (free tier, one request a day) scores the headlines published between 15:30 on
the last session and 09:00 today from -2 to +2 for NIFTY's close (`hub/news_score.py`, last step of
`close-estimate.yml`; only headlines with a publish time in that window, so a late run cannot see later news). It is not
used in any estimate. The feed scores it each evening, including against what is left after the GIFT-based estimate,
so after two or three months it shows whether news adds anything. The daily source check watches its log.

### GIFT Nifty in the closing estimate; the estimate gets its own record; forecast checks (Mon 26 Oct 2026, 14:30)
Owner: "57% is not good enough", asked about news, Europe, pre-open and live rates, then "1, 2 and 3".
- **GIFT Nifty** (Kite lists it as NSEIX:GIFT NIFTY; already in the owner's plan, so no new cost). Its move from 15:30 the
  day before to 09:00 called the close's direction right 69% (NIFTY), 64% (BANK NIFTY) and 68% (SENSEX) of 724 sessions,
  and 75-83% on the biggest 30% of moves; still 63-67% at 07:00. With GIFT known, the S&P adds nothing. The relay adds
  GIFT to its one Kite snapshot with its 15:30 price (pushed after 15:30). The phone (v46) uses GIFT before 09:15, with a
  range about 15-20% narrower, and falls back to the S&P without a GIFT quote (before the Kite login). `hub/diag_gift.py`
  (diag.yml now fetches the Kite token).
- **Europe and US futures** for the last two hours of the session: no consistent signal on 60 days of 5-minute data. Not used.
- **Record**: `close-estimate.yml` (09:20, 11:00, 13:00, 14:45 IST) saves the pre-open estimate (GIFT's 09:00 candle,
  so a late GitHub start records the same figure) and the live one to the private `state/close_estimate_log.json`; the
  daily job scores them. The card shows "Estimate record".
- **Why the audit missed both problems**: it compared each figure on screen with its source at one moment; it did not
  compare stored forecast records with the official closes, and it never asked whether the estimate had any skill. Two
  new daily checks in `hub/source_health.py` (emailed): every stored forecast must start from and be scored on the
  official close (this would have flagged the 25 SENSEX records), and the card estimate must beat "no change" once it has
  20 days.

### Closing estimate rebuilt; SENSEX forecasts were built on mid-morning prices (Mon 26 Oct 2026, 15:00)
Owner: "Something is not right about the estimated close values. It's always mostly flat" and "I want a more realistic
closing estimate".
- **Why it was flat.** The estimate blends ten chart signals that mostly cancel. A 2-year replay: typical lean 0.04%
  against a typical real move of 0.47%, direction right 41-48% of days. None of the ten had next-day skill on its own.
- **What was tested** (`hub/us_cue_test.py` plus a 10-year walk-forward): last night's S&P 500 move is the one factor that
  works: NIFTY's direction right 61% over 10 years (always-up 54%), 65% when the S&P moved 0.5-1%, 68% above 1%, about
  50% below 0.5%. Crude, Brent, USD/INR, dollar index, US 10-year yield, US VIX, gold, Nasdaq, chips, India VIX, Nikkei,
  Hang Seng and the index's own recent moves added nothing on top (all together did worse, 58%). News: no free history to
  test against, so not used.
- **Phone (v45).** Before 09:15 the card's estimate is the last close moved by the S&P (only when it moved 0.5% or more),
  with the past hit rate for that size of move; otherwise "too small to call". From 09:15 it starts from the live level,
  with a range that narrows towards 15:30 (fitted on 60 days of 5-minute data; 74-83% of closes inside at every point of
  the day). Feed adds `sig_d` and `us_beta` (`config.US_BETA`). The stored forecasts and the Desk record are unchanged.
- **SENSEX bug.** The Kite login starts the daily job at about 09:30; it stored a mid-session SENSEX, settled the previous
  forecast and made the next one from it (7, 8, 12, 13 and 23 Oct 2026; up to 660 points off). The evening run fixed the
  price file but not the forecasts. Now no Kite close for today is read before 15:35 IST (`hub/sources/prices.py`); the
  25 affected SENSEX records were recomputed from the correct closes.

### Live check found: ownership figures 100x for one quarter; pledge change wrong (Mon 26 Oct 2026, 12:10)
The 26 Oct live audit opened NTPC's Ownership tab: "Holding by quarter" showed FII 1,609% and DII 2,892% for Jun 2025.
Shareholding filings from about mid-2025 state percentages as whole numbers (16.09); newer ones as fractions (0.1609).
`hub/shareholding.py` multiplied every value by 100, so 1,117 companies carry a 100x FII/DII point for that quarter,
and the year-ago pledge used by "Promoter pledge not higher than a year ago" was 100x too big for companies whose
year-ago filing was in whole percentages (RKEC and FLEXITUFF showed a pledge change of about -7,800, so the rule
passed whatever the real change). Fix: each filing is read at its own scale (a fraction-scale filing never has a value
above 1). Stored 100x points are dropped from the history, and `SHP_VERSION` 3 makes the library re-read every
company's filings (free NSE files, spread over the self-chaining library runs). Tested on NTPC (Jun 2025: FII 16.09%,
DII 28.92%) and RKEC (pledge 75-79% in every quarter).

### Insider trades back: BSE's file replaces NSE's stalled list (Mon 26 Oct 2026, 00:45)
NSE's per-company insider list (`corporates-pit`) has had no new rows since 28 Apr 2026, so the phone and dashboard
insider sections and the promoter buy/sell alerts showed six-month-old trades. BSE publishes the same SEBI insider
disclosures as a free CSV (`Corp_Regulation_DownloadCSV_ng`): one call returns the whole 180 days (9,136 filings,
about 2,900 market trades, newest filed Sat 24 Oct 2026). `hub/insights.py` `insider()` now reads that file instead
of ~450 NSE calls, matched to NSE symbols through BSE's scrip list (`hub/bse.py`). Test on real data: 426 companies
with market trades, newest trade Wed 21 Oct 2026. Kept: name, category, date, side, value only (the file also holds
addresses and PANs; never stored). Limit: companies listed only on NSE get no insider rows. Alerts still fire only
for promoter trades in the last 7 days, so the switch does not resend old trades. The dashboard's "no new entries"
notice goes by itself once the data is current. [method: no change]

## 2026-10-25

### Written brief failing since 20 Oct; daily check now reads inside the files (Sun 25 Oct 2026, evening)
Owner: "Why was this not caught in the full fledged audit". It was not a full audit: the 23 Oct pass checked jobs, file
times and code, not the date or content of each figure. The daily check *had* flagged the stale positions and SENSEX option
prices (email Sat 24 Oct 09:36); I did not read its findings during the audit. A date audit of every section of every data
file (25 Oct) found one more problem nobody had flagged:
- **Written brief** (phone Brief "Read the written brief", dashboard Today): "Daily brief could not be written" on 10 of the
  last 12 runs since the evening of 20 Oct. NVIDIA answers 404 for its model on this account, and Gemini's fallback timed
  out at 60 s. `hub/narrate.py` now tries three other free NVIDIA models on a 404, gives Gemini 180 s with a retry on a
  timeout, and if everything fails keeps the last good brief (with its own time) instead of an error message.
- **Daily check, new "inside the files" rules** (`hub/source_health.py` `check_contents`): the brief is an error; FII/DII
  flows, US closes, NIFTY forecast data, bulk deals or AI summaries older than a few days; Shortlist's weekly list older
  than 9 days; any market-context source error. Tested on today's real files: flags the brief, passes the rest.
- Option-price history brought up to date now (402 expiries, from 399); positions refreshed by an insights run tonight.

### F&O positions stuck on Thu 15 Oct; option prices a fortnight old; weekend quote label (Sun 25 Oct 2026)
Owner, with a screenshot of the F&O tab: "I don't know what is the relevance of this, and why is the data showing as of
Thursday?"
- **Index futures held long (FII/DII/Pro/Client) stuck on 15 Oct**: `hub/insights.py` `positions()` stopped looking as soon
  as it held 60 days, so after its first run filled them (16 Oct) it never fetched a new day. Now it always walks back from
  yesterday to the newest day held (dry run on the stored history: fetches 16-23 Oct), then fills older gaps. Corrects the
  23 Oct audit, which marked this panel "previous session" from the code without checking the date in the file.
- **Index option prices a fortnight behind** (NIFTY 13 Oct, SENSEX 8 Oct): they come from the expiry history records, which
  `expiry-history.yml` only added when run by hand. It now also runs every Saturday at 07:30 IST (new expiries only, about
  ten free NSE/BSE requests), before the 08:05 insights job. METHOD.md (private) updated first.
- **What the panels mean**: each now has one plain line (share of futures bets that gain if the market rises; FIIs under
  about 20% means heavily short; the straddle is the move the market was pricing in, dear favours selling options, cheap
  buying; background only, not used in the forecasts), and each option-price row shows its expiry date. Dashboard
  Positioning page: the same words and the positions date.
- **Header said "Last quote · 14:48 IST · Sun 25 Oct 2026"**: Kite answers at weekends with Friday's prices, stamped with the
  time asked. A quote taken at a weekend or before 09:00 now reads "Close · Fri 23 Oct 2026" (phone and dashboard).
  Weekday evenings keep their time because MCX trades until 23:30. A weekday market holiday still shows the time.
- Phone cache v44.

## 2026-10-24

### US markets fell back to old closes when the quote failed (Sat 24 Oct 2026, 00:50 IST)
Owner: "Again the same US markets indicator is wrong". The relay's US figures were right (at 00:40 IST S&P 500 -0.40%,
Dow -1.11%, Nasdaq -0.08%, matching Google Finance). The fault was on the pages: whenever the relay's quote came back with
a Kite error (no login, refused call) or could not be reached, the phone replaced the whole quote with its backup copy,
which has no US figures, and the dashboard ignored the answer; both then showed FRED's closes (S&P 500 dated Wed 21 Oct,
+0.58%). The same happened for the first seconds after opening the app, before the first quote arrived. Now both keep the
US figures the relay sends even with a Kite error, and otherwise show the last live ones this device saw, with their own
time ("Last quote · HH:MM IST · day"); FRED only if the device has never had a live US quote. Tested on the phone preview
with a Kite error and with the relay unreachable. Phone cache v43.

## 2026-10-23

### Data-point audit, first findings (Fri 23 Oct 2026, evening)
Owner asked for a full review of every figure after the US-markets miss. First pass (sources, freshness, hidden failures):
- **NIFTY 50 option screen stuck since 14 Oct**: `hub/stocks.py`'s batched Kite quote sent up to 500 long option names in one
  URL (~17,000 characters); Kite's front server answered "400 Bad request" every day, the step is allowed to fail, so the
  daily run still showed success and the phone's F&O tab kept showing the 14 Oct screen with no date. `hub/sources/kite.py`
  now splits quote calls by URL length (6,000 characters) as well as count; the phone screen shows its "As of" time.
- **AI summaries cancelled 20, 22 and 23 Oct** at the 45-minute limit with nothing saved (the file was written only at the
  end). Now each summary is saved as it is made, progress is printed, Gemini calls time out after 4 minutes, and the run
  stops itself after 35 minutes so the save step runs; the rest wait for the next day.
- **Daily data check blind to both**: it expected stocks.json weekly (wrong, it is daily) and counted only failed jobs, not
  cancelled ones. Fixed.
- Phone cache v42.

### Live US markets on the phone and dashboard (Fri 23 Oct 2026)
Owner, 21:33 IST with the US market open: "I think the US markets are showing yesterday's levels, not live". The phone's
Brief (and the dashboard's Today) read the S&P 500, Dow and Nasdaq from FRED's daily closes, published the next US
morning: at 18:42 on Friday the latest was Wednesday's (7,757, +0.58%; live at 22:46 it was 7,625.66, -0.49%). The relay's
one-a-minute Yahoo request (Europe and US futures) now also carries the S&P 500, Dow Jones and Nasdaq cash indices, the
phone's quote call receives it, and both pages use it: "Live · HH:MM IST" while trading, else "Last quote · HH:MM IST ·
day". FRED stays as the fallback. The cash indices are their own group, so the expiry meter's US-futures input is
unchanged. Phone cache v41.

## 2026-10-21

### Two fixes from today's review (Wed 21 Oct 2026, evening)
- **5-minute checks that really run every 5 minutes**: live.yml is scheduled every 5 minutes, but GitHub started it only 18
  times today (about every 30 minutes, 08:47-17:36), so paper orders (limit, stop, trailing) and watchlist move emails
  lagged. New `market-loop.yml` stays running through the session and calls the relay (paper_check, watch_check) every 5
  minutes itself: GitHub delays when a scheduled job starts, not a running one. Two runs (09:10 and 12:10 IST, sharing a
  queue) cover 09:15-15:30. No new permissions or secrets; minutes are free on this public repo.
- **Data check knows exchange holidays**: this morning's email said daily prices were stale; Tue 20 Oct was the Dussehra
  holiday. The check had a weekend allowance only and never used NSE's holiday calendar, which the Kite reminder already
  reads. Now a weekday job gets a day's allowance for every weekend day and NSE holiday since its last update (one day of
  grace if the calendar cannot be read). `hub/push.py` gains `nse_holidays()`, shared by both.

### Paper trading on the phone (Wed 21 Oct 2026)
Owner: "paper trading is not available on the phone app. why?" (the phone had only a small market-order form at the
bottom of the F&O tab) then "yes build it". A Paper trading card now sits at the top of the F&O tab (account value, open
and booked P&L, cash) and opens a full-screen page: account figures; an order form for index options or stocks with
Buy/Sell, Market, Limit, Stop-loss, SL-M and Trailing SL, lots or shares, carry forward or intraday, and a preview of
charges and margin before a confirm step; Positions (Exit, Trail), Working orders (Cancel) and Trades. Same account and
server code as the dashboard (relay modes app_paper_preview, app_paper_order, app_paper_cancel, app_paper_capital). Orders,
exits and cancels are sent once, never retried, so a lost answer cannot place an order twice. Phone cache v40. Tested at
375 px with the real server code and simulated prices: buy, trailing stop, cancel, exit, trades.

### Paper trading: trailing stop-loss (Wed 21 Oct 2026)
Owner: "Is there a trailing sl option in paper trade?" then "yes add it" (Kite itself has none since 2020). New order type
Trailing SL, set in points or %: it exits an open position, keeps the best price seen and holds the stop that distance
behind, moving only in the position's favour, and exits at the live price when hit. It stays working until it exits, is
cancelled, the position is closed another way (then it cancels itself) or the option expires. A Trail button on each
position fills it in. Checked every 5 minutes in market hours and whenever the page opens, so a spike between checks is
not seen. Tested: 8 new server checks (27 in all) and the page in the preview running the real server code.

### Fixes from the live check (Wed 21 Oct 2026)
Checked the live dashboard in Chrome with screenshots (Today, Shortlist, stock report, What's new, Calendar, Expiry
meter, Positioning, Paper trading with a live preview: 1 lot NIFTY 27 Oct 22,950 Call at 190.70 = ₹12,395.50, Kite
charges ₹28.78). Fixed: the market brief on Today showed a raw "### 1. Where the markets stand" heading with no text
(headings now join their paragraph); the last tile's time label ran into the next one; the stock price said "Close"
during market hours (now "Live"); the paper preview called a buy's premium "Margin blocked" (now "Cash needed");
stock badges used green for labels (Multibagger, Proven compounder, Matches NSE filing), against the colour rule.

## 2026-10-20

### Paper trading v2: a practice account that behaves like a real one (Tue 20 Oct 2026)
Owner: "the paper trade needs to be more realistic to show that i am actually trading"; design review section 7
(Interactive Brokers layout, Kite's words), must items approved; typed prices and deleting a trade stay (owner's choice).
- **Account**: starting capital ₹10,00,000 (changeable); account value, cash free, tied up (open buys and margin), open
  and booked P&L after charges, charges paid, all worked out from the fills.
- **Orders**: Buy/Sell, Market, Limit, Stop-loss and SL-M; lots or shares; product NRML/MIS (options) or CNC/MIS
  (stocks). A preview shows price, value, every charge, margin blocked and cash after, then a confirm step. Limit and
  stop orders wait and fill when the price is reached (checked when the page opens and every 5 minutes in market hours
  by the live job, relay mode `paper_check`); like Kite day orders they are cancelled at the close.
- **Charges on every fill**: Kite's own figures from its order-margin call when logged in, else Zerodha's published rates
  (checked on zerodha.com/charges, Sat 17 Oct 2026: options ₹20 an order, STT 0.15% of premium on the sell side, NSE
  0.03553% / BSE 0.0325%, stamp 0.003% on buys; delivery STT 0.1%, stamp 0.015%, DP ₹15.34 on sells; GST 18%). In-the-money
  options settled at expiry pay STT on the intrinsic value.
- **Margin**: selling an option blocks Kite's margin figure and is refused if cash is short or Kite cannot be asked; a
  delivery sell needs the shares.
- **Screens**: option chain beside the order window (click a price to trade it); Positions (netted per contract, Exit),
  Orders (working / filled / cancelled, Cancel), Trades (every fill with its charges), Performance (account value from
  booked trades, win rate, average win and loss, profit factor, drawdown, charges as % of gross). Stock report: Paper trade
  button. Partial exits split the trade.
- Old trades keep working; the phone's paper section reads the same list (P&L now after charges).
- Tested: 19 server checks on the laptop (charges ₹26.31 on a one-lot NIFTY option buy by the rates, margin refusals,
  limit and stop fills, end-of-day cancel, partial exits, delivery rules), and the page in the preview running the real
  server code with simulated prices.

## 2026-10-17

### Dashboard redesign, phase 2 (second part): colour rules, lists, feeds, charts (Sat 17 Oct 2026)
- Colour means one thing: green/red only for the direction of a number. Scores and grades are one blue scale (darker =
  higher; a 29 is pale, not red); a rule met shows a tick and the word, in neutral ink; Compounder and Turnaround are
  plain labels; What's new sentences are no longer coloured.
- Shortlist: track record first as four figures; one line per company (first reason with "+n", watch notes as a count),
  the arrow opens every reason and watch note; tabs Compounders, Emerging, Next in line, Track record; rows 41 px instead
  of 200+, and the table fits at 1,440 px (the Watch column was cut off).
- Proven compounders: the eight rules behind "The eight rules"; when none pass, the page says so and offers the near
  misses. Build a screen: market cap no longer shows twice.
- Insider trades: a plain notice that NSE's list has had no new entries since 28 Apr 2026. Filters read Yours / All on
  every feed. Calendar grouped by day.
- Charts: the stock's revenue chart is split into revenue and profit bars plus a separate net-margin chart (no second
  axis); Positioning shows one index's option prices at a time, with month labels and full days in the tooltip; the
  Expiry meter shows one index at a time when two expire together, and the Spot and Max pain labels no longer overlap.

### Dashboard redesign, phase 2 (first part): Today and the stock report (Sat 17 Oct 2026)
- **Today** (was Overview) fits about one screen (1,100 px instead of 2,500): a joined strip of market tiles with the
  % / Points switch; left: Needs your attention (your alerts first, labelled Holding / Watchlist / Screen / Risk, 5
  shown, See all), Your money (holdings value, today, total gain, watchlist movers), Shortlist (one line each); right:
  market brief (first section, the rest on a tap), FII and DII, global moves, next 7 days for your companies; one
  footer line with data and Kite state. A Kite banner shows on weekdays only.
- Moved off Today: the data counts, data coverage and data updates (Data and settings > Data health), email alert
  settings (Data and settings > Email alerts), the full watchlist (Portfolio > Watchlist), the multibagger top 6 (it is
  in Screens).
- **Stock report**: section tabs that stay on screen (Overview, Ownership, Scorecard, Peers, AI summary), so the page
  shows one part at a time (Overview 2,900 px instead of 6,800); price reads "Close · Fri 14 Aug 2026"; a Paper trade
  button opens Paper trading with the company and its latest price filled in.

### Research dashboard redesign, phase 1: new look and menu (Sat 17 Oct 2026)
Owner asked for a product-design review ("lacks a good design and overall look and feel") and approved its plan: the
14-item menu, a light menu, phase 1 first; Bitcoin tile dropped. Review and mockups stay outside this repo
(`extras/design-review/`).
- One design system: Inter with aligned figures (no typewriter numbers), one colour set for light and dark, flat panels
  with fine borders, 40 px table rows, one-line company cells, calmer chips and buttons. The old colour names now point
  at the new values, so every page and inline style changed at once.
- Menu: Today, Portfolio; Ideas (Shortlist, Screens, Rankings); Explore (Companies, Sectors, Compare measures); Market
  (What's new, Calendar); Trading (Expiry meter, Positioning, Paper trading); Data and settings at the bottom. Pages
  that belong together are tabs under one heading (Screens: Early multibaggers, Proven compounders, Build a screen;
  Sectors: Table, Heatmap; What's new: Changes, Filings, Insider trades, Volume spikes, Bulk deals; Data and settings:
  Measures, Back-tests, Investor registry). Every old address (#multibagger, #heatmap, ...) still opens its page.
- Theme switch (Auto / Light / Dark) in the menu footer, remembered on the computer; charts follow it.
- Narrow windows (960 px and below): the menu becomes icons.
- Page by page work (Today on one screen, the stock report with section tabs, merged feeds, paper trading v2) follows
  in phase 2 and 3.

### Price strip shows the last prices outside market hours (Sat 17 Oct 2026)
Owner saw "Quotes unavailable: Kite: Insufficient permission for that call." on Saturday at 05:07 IST: Friday's Kite login
had been cleared overnight. Outside market hours the strip (dashboard and phone) now shows the last prices seen,
labelled by their own time ("Last quote · 15:53 IST · Fri 16 Oct 2026"); the relay keeps them (at most one write per 5
minutes), falling back to the live job's public copy. In market hours the error still shows, so a missing login is seen.

### Daily source check, emailed when something stops (Sat 17 Oct 2026)
Owner said yes to a check that would have caught NSE's insider list stopping six months before anyone noticed. New
`hub/source_health.py` (workflow `source-health.yml`, Mon-Sat 09:10 IST, after the library and insights runs) looks at:
whether each data file changed within its expected time (weekends allowed for weekday jobs); whether the insights
sections are filled and their newest entries recent (filings, insider trades, positions, option prices, surveillance
lists, heatmap, grades) and every insights source said ok; whether any scheduled job's latest run failed. Email (relay
mode `source_health`) only when the list of problems changes, or every 3 days while one lasts; "working again" when it
clears. First dry run on real data: one problem, insider trades (newest entry Tue 28 Apr 2026).
- Found on the way: one NSE insider row is dated 26 Nov 2924 (a typo) and made the section look current. Future dates
  are now ignored by the check and dropped by the insights job.
- `hub/site_data.py`: the one-time seed from the public repo's history is removed (that history no longer holds those
  files since the 16 Oct clean-up; every file exists in the private repo).

## 2026-10-16

### Paper trades could not be saved (16 Oct 2026, evening)
Owner's first trade (MARUTI) failed: the relay is not allowed to create Drive files ("You do not have permission to call
DriveApp.createFile"). Trades are now kept in the relay's own script properties, split into parts (400 trades use about
70 KB of the 500 KB allowed), so no new permission or token is needed.

### Paper trades: pick from lists, see the latest price (16 Oct 2026, evening)
Owner: "paper trade needs to give the drop down list and latest traded value". Index options: choose the index, then one
of the next four expiries, then a strike from the 31 around the index level (at the money chosen first), each listed
with its latest Call and Put price; the chosen contract's latest traded price, the cost of one lot and the index level
show under the form, and a blank price box uses that price. Stocks (dashboard): pick from the company list; its latest
traded price shows. Times read "Live · HH:MM IST" in market hours, otherwise "Last traded · as of <day> · HH:MM IST".
Relay: `paperContracts_` (next four expiries from Kite's public contract file, cached for the day), `paperChain_`,
`paperQuote_`; trades on any of those expiries now price live. Phone cache v39.

### All dates in IST (16 Oct 2026, evening)
Owner: "all dates in this app need to be in IST". Dashboard dates are now drawn in IST whatever the viewer's own clock
says; filing times read "Fri 16 Oct 2026 · 14:58 IST" instead of NSE's raw "16-Oct-2026 14:58:23"; the data-requests
counter says it resets at 05:30 IST (the provider's day starts at midnight UTC); the stock list's stamp is written in IST;
job labels in the commit history use IST instead of UTC. The phone already showed everything in IST.

### Public history cleaned (16 Oct 2026, 19:20 IST, owner-approved)
Owner: "yes, do the clean-up after close". The repo is public, and its history still held files that are now private.
Removed from every commit and branch (`git filter-repo --invert-paths`): METHOD.md, the old handover method files,
the old phone data files (feed, brief, context, F&O, stocks, multibagger lists and their back-tests, bulk deals) and the
old state files (prices, state, bulk deals). Today's code is byte-identical; 645 -> 607 commits, so every commit id
changed (`.github/relay-deployed` mapped to the new id). Done after live quotes stopped (17:25 IST), because that job
rebases onto main and could have brought the old history back. Full backup of the old history on the laptop:
`C:\nse_fo_analyser\extras\repo-backup-2026-10-16.git` (not public). Copies made before today cannot be recalled.

### First real run of the new features (16 Oct 2026, after the close)
- Relay Version 78 live (portfolio, paper trades, insights). Insights run: 452 s, 457 NSE calls, 450 followed companies,
  35 alerts, one phone notification. Every source answered: 298 companies on surveillance or F&O ban lists, 399 pledge
  disclosures, 876 board meetings, 1,864 filings, 13 volume spikes, 706 heatmap rows, 3 years of option prices.
- **Insider trades are nearly empty, and not because of a bug**: NSE's per-company insider list has no entries after
  Tue 28 Apr 2026 (checked on 30 large companies, `hub/diag_insider_check.py`). The feature stays, but it needs a new
  free source (BSE's insider list is the next to test).
- Fixes: positions stopped after one day because the shared NSE call cap was used up by the insider step; they now have
  their own allowance (60 days collected). The run's summary line failed on the hidden key-mask line; it now skips it.
  The results calendar listed each company twice (meeting notice plus results); now one row per company and day.
  Positions chart axis labels rounded.

### Fifteen new features from the world's best investing apps (built 16 Oct 2026)
Owner, on the research report: "That can be done for free. Build all of them." All run on data already collected or
free NSE lists; no new paid service.
- **Data** (`hub/insights.py`, new workflow `insights.yml`, Mon-Sat 08:05 IST, after the library run, same queue): ASM/GSM
  surveillance and F&O ban, promoter pledge disclosures (rising flag), board meetings for 45 days, 3 days of filings,
  insider market buys/sells over 180 days for the ~450 followed companies (NSE answers this per company only; probed from
  GitHub, `hub/diag_insights_probe.py`), FII/DII/Pro/Client index futures and options positions (60 days), volume spikes
  (3x volume, 50%+ delivery), heatmap rows, grades A+ to F within the industry (the dashboard's own factor rules,
  ported), P/E against industry quartiles and the company's own weekly history (starts today, shows after 8 weeks),
  investor portfolios from the registry matches, 3 years of index option prices (day-before straddle) with today's rank,
  and alerts. Written to the private repo `site/insights.json`; state in `state/insights_state.json`.
- **Alerts**: 52-week highs/lows, 200-day crossings, results filed, promoter buys/sells, new surveillance flags, rising
  pledges, and companies entering or leaving your saved screens. New alerts for your companies and screens are pushed to
  the phone once (same push keys as the Kite reminder).
- **Relay**: `Portfolio.gs` (Kite holdings, read-only; last-seen symbols kept for the morning job), `Paper.gs` (paper-trade
  journal in one Drive file; live Kite prices or a typed price; index options settle at the recorded index close),
  `adminInsights`, `batch_context` for the morning job, and per-strike option prices in the expiry meter's data.
- **Dashboard**: My portfolio, Heatmap, Insider trades, Results calendar, Filings, Volume spikes, Positions and option
  prices, Paper trades; Alerts on the Overview; investor portfolios on Investor registry; on each stock: surveillance
  and pledge badges, next board meeting, grades, valuation band, insider trades; Ask on the Screener (plain words to
  conditions, no AI needed); payoff builder on the Expiry meter (live prices, breakevens, chance of profit).
- **Phone** (cache v38): alerts, portfolio and coming-up on Home; positions, option prices and paper trades on F&O;
  industries today, promoters buying and volume spikes on Desk; badges, grades, valuation band and insider trades on
  each company. Ask stays on the dashboard (the phone does not hold the library).
- Tested in the local preview with sample data at laptop and 375 px widths (no script errors, nothing wider than the
  screen); the NSE parts are tested only by the first GitHub run.

## 2026-10-15

### Screen and wording audit: dashboard and phone (~16:45 IST)
Owner: "looks like something is overlapping, do a thorough audit of all the screens ... check the wordings. i dont
want any contextual wordings suggesting how the app is built or why is it that way. plain simple words minimal".
- Overlap fixed: on the Overview, long corporate-action names (and Shortlist reasons) could not wrap, so the table grew
  past its box and its header painted over "Data coverage", with a sideways scrollbar on the page. Those cells now
  wrap, and panels in a grid clip anything wider.
- Bug fixed: the multibagger screen has four gates (scores 0-4), but the dashboard counted score 5, so the menu and the
  Overview showed 0 (174 qualify) and stock reports said "x/5". Overview's compounders card said "six rules": eight.
- Wording, both screens and the relay's messages: every mention of how the app works or where data comes from was
  removed or made plain (relay, batch, daily/library run, BharatStock, Yahoo, CoinGecko, ECB, the AI model's name,
  UTC, "not stored", "live from ...", start dates and catch-up notes, the model formula, the phone's Method table).
  Kept: units, dates, "Not advice", and the "Log in to Kite" action. Timestamps now read "07:58 IST · Thu 15 Oct 2026".
  Phone cache v36.
- Second pass, page by page in the browser: the page name no longer repeats (top bar and heading); every date in the
  "07:58 IST · Thu 15 Oct 2026" style; Parameters without the source column and code names (status words: available,
  coming, planned, not available); Back-tests as tables instead of raw data dumps; a stock's fund list shows 10 with
  "See all"; no sideways scrolling on any page; shorter intros on Factor rankings, Scatter explorer and Sectors.
- Phone, checked at 375 px with today's real data (local copy, sign-in skipped): the F&O "rejected names" table (711 px)
  and the Desk track-record table (387 px) ran off the screen; both fit now. All five tabs, settings and a company page
  measured: nothing wider than the screen. Measures without a label read as words, not code names (both screens);
  F&O expiry dates as "Mon 19 Oct 2026"; a repeated "No track record yet" removed. Phone cache v37.

### Research collector: the next expiry's chain at each expiry-day close (~14:45 IST)
Owner, on the next-expiry chain the meter watches: "smart money is preparing for the next expiry after making money
today", then "ok" to testing it properly. The expiry history only holds the next expiry's chain as of the evening
BEFORE each expiry (a first test on that found nothing); the owner's signal is the build-up DURING expiry day. New
`hub/expiry_nextchain.py` fetches the same free end-of-day F&O files for each recorded expiry day (NSE on GitHub, which
blocks the laptop; BSE for SENSEX) and keeps the next expiry's chain at that close, plus NSE participant-wise OI, in the
private repo (`state/expiry_history/next_chains/`). Run by hand: `expiry-history.yml`, task `next_chains`. Research
only: nothing on the dashboard or phone reads it. Tested locally on BSE (new and old file formats).

### METHOD.md guard: false failure on GitHub fixed (~10:55 IST)
The USD/INR push below updated METHOD.md in the private repo first, yet the GitHub guard failed ("METHOD.md did
not" change). Cause, in this morning's guard: it read the private repo's history only when the copy sat OUTSIDE this
repo. On the laptop it sits beside it (so local checks passed); the GitHub job checks it out INSIDE (./market-hub-private),
so the private history was never consulted. Now any copy other than this repo's own METHOD.md path counts. Two new
tests reproduce the GitHub layout (the first fails on the old guard, passes on the new); all 14 pass. The red run
for commit 0637fd5 was this false alarm; nothing to fix there.

### USD/INR stuck at 0.00%: wrong futures contract (~10:40 IST)
Owner: "correct it now". USD/INR showed "Live" but 0.00% all morning: the relay (and the daily job's snapshot) quoted
the NEAREST USDINR future, which is now a weekly contract (USDINR26O16FUT, expires Fri 16 Oct 2026) that barely
trades: last = previous close = 96.14 in three samples 30 s apart (public quote endpoint, 10:29-10:30 IST). Crude was
fine (8,945 -> 8,936 in the same samples), gold too.
- Both pickers (`frontMonths_` in relay/Code.gs, `_front_month` in hub/sources/commodities.py) now take MONTHLY
  contracts only and roll to the next month 3 days before expiry, when trading leaves the old one. Checked on Kite's
  real instrument lists: today USDINR26OCTFUT, GOLD26DECFUT, CRUDEOIL26OCTFUT; from Fri 16 Oct CRUDEOIL26NOVFUT
  (October crude expires Mon 19 Oct). The relay's cached pick is renamed so the new rule applies at once.
- The shared Kite snapshot still asks for the same number of instruments; the expiry recorder's option quotes are
  untouched. Pushed in market hours on the owner's instruction.

### Overview: % / Points switch, heading not repeated (~10:15 IST)
Owner: "the word overview itself is repeating" and "a switch which shows absolute numbers for change or change in %
for all". The Overview's own heading is gone (the top bar already says Overview). A "% | Points" switch sits where the
"same as the phone's Brief tab" note was (owner's placement) and changes every tile at once; the dashboard remembers
the choice in this browser. Points use the quote's own change where Kite gives one (indices, VIX, gold, crude,
USD/INR) or the S&P's two closes, else work it back from the % and the price (overseas, Bitcoin). The Moves bars stay
in %, since they compare things priced in different units.

### Overview: market strip folded into the brief tiles (~10:00 IST)
Owner: "remove duplicates and make it also tiled like market brief". On the Overview the top strip repeated VIX, gold,
crude and USD/INR from the new tiles. The strip's quotes are now tiles there too (NIFTY 50, Bank NIFTY, SENSEX, India
VIX, gold, crude US$ with the ₹/bbl price beside it, USD/INR, S&P 500, DAX, FTSE 100, US futures when Yahoo has them,
Bitcoin), and the strip is hidden on the Overview only; every other page keeps it. Tiles fill the width (about six
across on a laptop, two on a phone). Owner allowed pushing in market hours (no expiry code touched).

### Dashboard Overview shows the phone's Brief (~09:45 IST; pushed at once, owner's go-ahead)
Owner: "overview on admin panel and brief on mobile needs to be same ... no changes on mobile needed, but add missing
components to admin". The dashboard's Overview had only library figures; the phone's Brief tab (market tiles, moves,
FII/DII flows, the AI-written brief) had no desktop equivalent.
- New relay call `adminBrief` (Admin.gs) returns the same three files the phone reads (`brief`, `context`, `stocks`).
- Overview now opens with "Market brief": gold, crude (US$), USD/INR, India VIX, S&P 500 and Bitcoin tiles, the Moves
  bars, the FII/DII bars and the written brief, with the phone's own rules: live Kite values from the market strip's
  10-second quote when there is one, else the daily snapshot; the phone's time labels. Only this box redraws on each
  quote, so an open brief stays open. Phone unchanged.
- Checked with today's real files from the private repo (rendered locally). Held until after 15:30 IST because a
  relay push deploys at once.

### METHOD.md moved to the private repo (~08:10 IST)
Owner: "move method to private". This repo is public (anyone can read it without signing in; checked), so the full
method document is now kept in the private repo `market-hub-private` only, and removed from here.
- Local copy for editing: `C:\nse_fo_analyser\market-hub-private`, a sparse clone that holds only METHOD.md (no
  data is downloaded), set to push as ramghatagedb1101-NSEFO.
- The push guard (`.github/workflows/method-doc.yml`, `hub/method_check.py`) checks the private copy out with the
  existing `PRIVATE_REPO_TOKEN` and prints only pass/fail. Settings check unchanged. Coverage rule: an engine change
  passes when METHOD.md was updated in the private repo after the pushed range's base commit (so: push METHOD.md
  first, then the code), or with `[method: no change]`. Tested both ways with scratch repos; the guard's 12 tests and
  the settings check pass. `.gitignore` keeps a checked-out copy from ever being committed here.
- **Not removed: history.** Earlier versions of METHOD.md (committed here this morning) and all the code remain
  readable in this public repo's history. Only making the repo private, or rewriting its history, removes them --
  owner's decision, pending (cost of Actions minutes for a private repo; see STATUS).

### METHOD.md merged to `main`, with its push guard (~07:40 IST)
Owner: "finish the METHOD.md merge to main". The laptop session (second Claude subscription) had finished all 9
sections on the `method-doc` branch and committed them (`69f61a0`), but its session limit hit during the push, so the
commit sat only on the laptop; it was found in this folder and pushed to `method-doc` first (after a private-data scan:
no keys or tokens, none of the 102 Shortlist/watchlist symbols, rupee figures are method settings).
- Checked before merging: every file:line reference in METHOD.md (207) against the code -- all files exist; one stale
  reference fixed (`hub/sources/kite.py:207-210` -> `:147-150`, the file was rewritten on 14 Oct). A sample of 10
  concrete claims in the four cloud-drafted sections (2 forecasts, 3 library, 4 Shortlist and multi-bagger, 5 F&O
  selection) read against the code: all correct; it turned up a stale code docstring instead (`hub/multibagger.py`
  said the score is 0-4; it is 0-5 since the ROCE gate on 14 Oct -- fixed). Not done: a line-by-line review of all
  1,779 lines; the settings table (189 rows) is checked by the guard itself (`python -m hub.method_check
  --settings-only`: in step with the code).
- Merged `method-doc` into `main` with `.github/workflows/method-doc.yml` (the guard: a push that changes a
  prediction-engine file without METHOD.md fails, unless the commit says `[method: no change]`). The guard's 12 tests
  moved from the temporary `handover/` folder to `hub/method_check_test.py` (all pass); `handover/` removed.
- CLAUDE.md: the owner-approved line (update METHOD.md in the same push as any engine change; run
  `python -m hub.method_check --base origin/main` first), and the one-folder rule below.
- Left: the private repo's `method-doc-drafts` branch (drafting scratch space, can be deleted); the drift items the
  drafters listed and did not fix (STOCKS.md, CLAUDE.md's feed list, live.yml's header time, hub/expiry_day.py's
  docstring after the 14 Oct pinning) -- see STATUS.

### One working folder for the project: `C:\nse_fo_analyser\forecast_hub` (~07:10 IST)
Owner asked why there were two folders. The project lived in `C:\nse_fo_analyser\forecast_hub` from 6 Oct (its
first commit); the long laptop session had started on 8 Oct without choosing a folder, so the desktop app gave it a
temporary folder, where it cloned the repo. Two copies syncing through GitHub is workable, but it caused this
morning's confusion (finished work sat unpushed in one copy while the other was checked), and the temporary folder is
deleted with its session. Decision (owner): one folder.
- Kept outside the repo in `C:\nse_fo_analyser\extras\` (README.txt there): the Market Hub showcase PDF and HTML,
  the dashboard/phone preview with its mock relay (holds sample data from the private repo, so never in this public
  repo), the test tools (simulated expiry day, learning checks, early analysis scripts) and old one-off edit scripts.
  Copies compared with the originals before the temporary folder was emptied; its repo copy had nothing uncommitted,
  unpushed or stashed.
- The session moved to `forecast_hub`; Claude's saved notes for Market Hub (accounts, relay deployments, email-only
  alerts, API budgeting) were copied to the notes used by sessions in `forecast_hub` and in `C:\nse_fo_analyser`.
- Rule (CLAUDE.md): one session at a time in that folder; pull before starting, push before stopping.

### Old Claude "Kite login reminder" routine switched off (06:50 IST)
`trig_011gp21txucmWGZPKqpR2FEu` set to disabled from the laptop session (the cloud session could not see it), as the owner approved on 14 Oct once Market Hub's own push reached the iPhone (confirmed 14 Oct ~21:50 IST). From today the 07:36 / 08:33 IST reminders come only from Market Hub (`kite-reminder.yml`).

### METHOD.md: one document for the whole prediction method, drafted and assembled (merged to `main` the same morning, entry above)
Owner asked for a single document explaining every technique the platform uses, that stays true as the code changes --
there was nothing like it (README is setup notes and partly stale, STOCKS.md is port notes, CHANGELOG/STATUS are
history/state, not method). A cloud session started this, drafted 4 of 9 sections (index, library, shortlist,
fno_select, via one read-only agent per section against a shared prompt) and built the keep-it-true guard before its
credits ran out; this session picked up its branch and finished the rest.

- Drafted the remaining 5 sections the same way (fno_data, expiry, live, data, principles) -- one read-only subagent
  per section, same prompt and schema as the cloud session's four, so the whole document reads as one piece.
- Assembled `METHOD.md` (`handover/method_doc_assemble.py`): 1,779 lines, 9 sections, a settings table built from the
  drafters' named constants with values read straight from the code (189 rows), and a source map of 86 files whose
  change should update this document. Two drafting snags fixed before assembly would run: three sections returned
  `constants` without the schema's required `file` key (resolved by searching the repo for each name's real
  definition, not guessed -- two names turned out genuinely ambiguous between two files with different values for
  different screens, e.g. `MIN_CREDIT_TO_WIDTH` is 0.10 in `hub/fno.py` and a stricter 0.15 for expiry-theta; checked
  by hand, not assumed); two jointly-named tuple constants split into one row each.
- `python -m hub.method_check --settings-only`: passes. The guard itself (`hub/method_check.py`,
  `.github/workflows/method-doc.yml`) checks every settings-table value against the code on every push to `main`, and
  fails the push if a file in the document's source map changes without the document, unless the commit says
  `[method: no change]`.
- Spot-checked several of the most load-bearing claims directly against the code (not just taken on a drafting
  agent's word): confirmed `rg/config.py`'s `SETTLE_WITH_HISTORICAL` flag is genuinely dead (the stock screen's
  settlement always reads a live spot quote, never the historical-close function the flag documents, which has no
  caller anywhere); confirmed `rg/screen_history.py` is never imported by anything; confirmed the relay's expiry
  weights (`k, m, v`) really are pinned to 0 as the 14 Oct entries said; found one more real piece of drift this way
  (below).
- Fixed five pieces of stale documentation the drafting agents surfaced, all comment/prose-only (no behaviour
  change): `hub/engine.py`'s adaptive-band-step docstring said "not switched on live" when it has in fact been live
  for the year horizon since 14 Oct 2026 (Group F2); `hub/config.py`'s index-price-source comment had the Kite/NSE
  precedence backwards; `hub/store.py` and `hub/tracker.py` comments still said "Yahoo" (NIFTY/BANK NIFTY/SENSEX
  prices have used NSE's free bhavcopy and Kite daily candles since well before today -- these two comments were just
  never updated); the phone's Method table said "Six price tools" (ten run, counted directly: 6 in
  `hub/tools/core_tools.py`, 4 in `hub/tools/more_tools.py`); `README.md` had several of the same stale claims
  (Yahoo, NIFTY/SENSEX only, 15:45 IST close, a weekday-mirror expiry-calendar note superseded by Kite's own contract
  lists since 14 Oct). Two other "Yahoo" mentions found in a repo-wide check (`relay/AdminPage.html`, `relay/
  README.md`) are correctly describing the *overseas-markets* panel, which really does use Yahoo -- left alone.
- **Not yet done** (see `handover/METHOD_HANDOVER.md` "Remaining steps"): the same direct-against-code check for the
  4 cloud-drafted sections and the rest of the 5 new ones; CHANGELOG/STATUS entries beyond this one; removing
  `handover/`; merging `method-doc` to `main`; the owner's one-line CLAUDE.md addition (approved today, see STATUS.md).

## 2026-10-14

### Expiry meter replay scoreboard: every recorded expiry re-scored with today's model (~23:00 IST, cache v34)
Owner asked to replay last Tuesday's NIFTY expiry (13 Oct) with the model as it is now, and to keep tracking that. On
13 Oct's 15 live readings (13:45-15:23) today's model (walls at 0, so the forward) was closer to the close at all 15:
average 86 points (38 bp) against the live meter's 102 (45 bp); the old meter was pulled toward max pain and the walls
(22,550-22,650) while NIFTY rallied through the 22,600 call wall to close at 22,721.95. Most of the error is a +75 bp move
after 14:00, about 3.6 times the typical late-afternoon move in the 399-expiry history: a tail day, not a missing input.

- `relay/Expiry.gs`: one formula for the expected close (`expiryFormula_`), used live and by the replay, so the two cannot
  drift apart (checked identical to the old inline formula). New `expiryScore_`: every stored expiry (last 30 per index)
  at 10:00/12:00/14:00/15:00 -- the meter as shown live, today's model replayed on the same reading, the forward, and the
  spot -- with how often the close fell inside the live +-1 sd band and inside a 0.88 sd trial band (a warning light
  for the range decision, not proof; see the review below). Fewer than 10 expiries at a time = too few to judge. Readings now also store the spot
  (p[9], as spot minus forward); spot and bands start with readings from 15 Oct (earlier ones lack them). Cached with the model (key exp_ma3_).
- Dashboard (Analysis -> Expiry meter): a scoreboard table under each index's track record, a single clear best column highlighted.
- Phone (F&O tab): "Expiry meter scoreboard", one collapsed row per index. `hub/expiry_day.py` writes it to the public
  `docs/data/expiry_score.json` from the relay's answer on any day (not only expiry days), with no timestamp so live.yml
  commits it only when a new close changes it.
- Tests: real `Expiry.gs` in node on 13 Oct's actual readings plus synthetic new-format ones (10 cases: formula identical,
  empty times, last reading at or before each time, bands, spot, too-few flag); `write_score` (not rewritten when
  unchanged, labels, no tracks); phone at 375 px (scoreboard, too-few label, empty index hidden, missing file, no overflow,
  no page errors). All pass.
- Independent review before deploy (2 reviewers, each finding checked by a skeptic): 4 confirmed, 2 refuted; all 4 fixed.
  (1) The dashboard's green "best" could crown spot just because spot skips 13 Oct (stored before spot existed, a big
  miss for everyone): spot now competes only when it covers the same expiries, and shows "k of n; forward on those".
  (2) With wall weights at 0 the model often equals the forward: ties are counted apart, and a shared best gets no
  highlight. (3) Real storage limit: the relay's script-property store is capped at 500 KB in total, and ~90 stored
  expiry days at ~5-6 KB each were already close to it; spot is now stored as spot minus forward (one decimal, a few
  characters), and readings from earlier days that never got a close are deleted when a close is recorded. Still a
  watch item (STATUS E). (4) The separate research review found the 0.75 trial band the wrong comparison: the history's
  ~0.76 factor came from the evening-before straddle, which also prices the overnight gap, so the trial band is 0.88;
  and with ~10 expiries a hit rate cannot tell 68% from 80%, so the band rows are a warning light, not the decision.
  12 more test cases (offset spot, forward on spot days, ties, 0.88, orphan cleanup, highlight rules): all pass.

### Expiry meter: wall and max-pain weights set to zero and pinned (owner's decision, ~22:20 IST)
From the intraday test below. `relay/Expiry.gs`: `EXP_START` k, m, v = 0 for all three indices (was the 13 Oct history
fit, e.g. NIFTY 0.18 / -0.13 / 0.17), and pinned there with a near-zero prior spread in `EXP_SPREAD` -- otherwise the
live re-fit would pull them off 0 again (one expiry moved m by 0.26 on 13 Oct, noise that 399 expiries outweigh).
Next week's wall midpoint (v) was checked the same way first: no help at any reading time, slightly worse on NIFTY
(t about -2 at 10:00, 12:00, 14:45). The meter's expected close is now the forward plus the Europe/US terms (which still
learn, starting at 0); what it adds is the range. Dashboard text says so. Test (real `Expiry.gs` loaded in node, script
properties mocked): with 6 made-up expiries closing exactly on the wall midpoint, k, m, v stay at 0 and the Europe weight
still learns. `node relay/check.js` clean. To re-open: only if the monthly intraday test shows a real gain.

### Expiry days, minute by minute: 399 intraday paths and what they show (~22:30 IST)
Owner asked what else the data could do for expiry-day prediction. Every history test so far compared the evening-before
chain with the expiry day's open and close only, while the meter reads at 10:00-15:00. New `hub/expiry_intraday.py`
(workflow `expiry-intraday.yml`) fetched Kite minute candles for the index on all 399 recorded expiry days (NIFTY 159,
SENSEX 158, BANK NIFTY 82; Oct 2023 - Oct 2026): full coverage, no gaps, 59 Kite requests, into the private repo's
`state/expiry_history/intraday/`. New `hub/expiry_intraday_test.py` tests, walk-forward (each expiry predicted only from
earlier ones, after 30), per index; a result "holds" only with gains in both halves and t >= 2. 78 cells tested, 12 hold
(about 2 would by chance) -- all 12 are the late-average mechanism below. Results: `state/expiry_history/intraday_test.json`.

- **Walls, max pain, morning momentum: no help from any checkpoint (10:00 to 15:15), any index.** "Close = spot now"
  wins or ties everywhere (e.g. NIFTY at 14:00: 20.4 bp error vs 20.7 with max pain). This extends the evening-before
  finding to the whole day: the meter's wall/max-pain terms add nothing beyond the current spot/forward.
- **The pre-auction close was the 15:00-15:30 average, and using the known part of it is a large, mechanical gain** (all
  three indices, t 5-12): NIFTY error at 15:15 3.1 -> 1.9 bp, at 15:25 6.0 -> 0.9 bp. Since 3 Aug 2026 the closing auction
  sets the close, so this applies only if SEBI returns to an average (STATUS E1) -- then switching on `EXP_SETTLE` in
  `relay/Expiry.gs` is now backed by the data, not just built.
- **Auction era (since 3 Aug 2026, only 23 expiries): the close sits further from the 15:00 price** -- NIFTY 24.6 bp vs
  8.5 bp before (the average used to smooth it). Small sample, but late meter readings should be read as less certain now.
- **Range**: the remaining move from each checkpoint is about 0.6-0.8x the evening-before straddle scaled by the square
  root of the time left (68% level, out of sample; coverage 56-69%, slightly under, so the band needs a little margin).
  Consistent with the earlier "about a quarter narrower" finding; the owner's decision to wait for recorded live
  expiries before changing the live range stands.
- **Expiry theta's 3x-daily-sigma strikes, first backtest of the index side** (no option prices exist, so no P&L):
  from 10:00, the close never ended beyond 3x on NIFTY (0 of 159) or SENSEX (0 of 158), 1 of 82 on BANK NIFTY; touches
  0-1.2%. At 2.5x: NIFTY 0 closes beyond, 1 touch. Worst 14:45-to-close move, auction era: 0.74 daily sigma (NIFTY).
  The rule is conservative on index risk; the sample has no election- or budget-type expiry, so tail risk is not
  measured. Strike distance stays an owner decision (paper record of 50-100 sessions first, STATUS D4).

### Push notifications live on the owner's iPhone; tapping now opens Market Hub on "Log in to Kite" (~21:40 IST, cache v33)
First real push confirmed by the owner (test run: `sent: 1, errors: 0`). Tapping it did not open the Kite
login: `sw.js` asked iOS to open the outside link (kite.zerodha.com) from the notification tap, and a Home
Screen app on iOS does not do that. Now a tap opens Market Hub itself -- an already-open app is focused
and messaged, otherwise it opens at `./?open=kite` -- straight onto Settings with the usual "Log in to Kite"
button highlighted (`openKiteLogin()` in `docs/index.html`), so login is one more tap, by the same route
the owner already uses each morning. The service worker never opens an outside URL itself any more. The
reminder text says so ("Tap, then "Log in to Kite""). Tests: 5-case unit test of the tap handler in a
simulated service-worker global (closed app, open app, focus failure, non-Kite, outside URL never opened);
browser test at 375 px now 9 cases (adds: opened from the reminder, message to an open app, normal open
not highlighted). All pass. **Confirmed live by the owner, ~21:50 IST:** test push arrived (`sent: 1,
errors: 0`), and the tap opened Settings with the Kite button highlighted.

### Phone app: "Turn on notifications" could show "On" while the relay had nothing (~21:00 IST, cache v32)
After the owner's tap, the second test run reported `no subscribed devices`. The phone code (`togglePush`)
sent the subscription to the relay (`app_push_subscribe`) but never checked the answer -- any refusal or
failure there still left the phone showing "On", because the screen reads the phone's own subscription,
not the relay's. Fixed: `registerPushSub()` requires the relay's `{ok: true}`; on a refusal the phone's
subscription is removed and the real reason shown; `session_expired` signs out like every other call.
Opening Settings now re-sends an existing subscription (the relay de-duplicates by endpoint), which also
repairs a phone in today's state with no extra taps. Browser test at 375 px with the relay and iOS push
APIs simulated, 6 cases (self-heal, relay refuses an existing or a new subscription, happy path, expired
session, no key on the relay): all pass, no page errors, no horizontal overflow.

### Push notifications: keys generated by the workflow and held by the relay -- no key-copying (~21:00 IST)
The owner asked for setup with only the clicks that are truly theirs. The browser route was out (Claude in
Chrome was not connected to this cloud session), and the old plan needed the owner to run
`npx web-push generate-vapid-keys` and paste two GitHub secrets. Owner approved the alternative, which is
an exception to CLAUDE.md's "the owner adds secrets themselves". CLAUDE.md itself is left unchanged for the
owner to word (a Claude session should not loosen its own rule file); until then this entry and STATUS.md
record the exception, which covers the VAPID pair only:

- `hub/push.py`: the first `kite-reminder.yml` run finds no pair on the relay, generates one on GitHub's
  runner (P-256, web-push's own format: 87-char public point, 43-char private scalar, base64url), masks
  the private key with `::add-mask::` before anything could print it, and stores it on the relay. Later
  runs read it back through the key-protected `push_state`. GitHub secrets, if ever added, take precedence.
  Failure reasons now print the exception type and HTTP status only: requests' own messages quote the
  full URL, which carries RELAY_KEY.
- `relay/Push.gs`: new key-protected `push_keys_init` (stores the pair only if no working pair exists, under
  a script lock, format-checked); `push_state` returns the pair to the key holder; `push_key` (GitHub
  secrets route) drops a relay-held private key that no longer matches, so the relay never holds a
  mismatched pair. The phone still only gets the public key (`app_push_key`).
- Risk, stated plainly: the private key now sits behind RELAY_KEY, the key that already guards the Kite
  access token (`mode=token`). Someone holding RELAY_KEY could at worst send notifications to the owner's
  own phone -- far less than the Kite token already exposes.
- Tests: real-crypto test with the real `pywebpush` (8 cases: formats match the relay's checks, the private
  key derives the published public key, a real `webpush()` call signs a VAPID JWT that verifies against
  our public key, payload encrypted), and a 12-case flow test against a fake relay mirroring `Push.gs`
  (first run creates, later runs reuse and never re-init, pair never replaced, init failures reported,
  HTTP errors never print RELAY_KEY, GitHub secrets override and drop the mismatched relay key, holiday and
  logged-in skips still apply, the private key appears only on the mask line). All pass. `node relay/check.js` clean.
- Independent review before deploy (3 reviewers by lens: leakage, relay access control, correctness; each
  finding then checked by a separate skeptic): 3 low-severity findings confirmed, 2 refuted, no access-control
  hole. All 3 fixed: (1) `push_state()` never raises now -- its response carries the private key, and an
  uncaught error on the redirect hop would have printed the one-time Google URL that serves it; (2) a
  public-key change (GitHub-secrets route only) now also clears stored subscriptions (`pushKeyChanged_`),
  instead of leaving them failing every morning with only `errors: 1`, and the docs say "turn off, then on";
  (3) GitHub-secret values are stripped, and a secrets-route private key whose public half the relay
  refused is never used to send. Flow test now 17 cases, all pass; real-crypto test 8/8.
- The owner's steps are now: tap "Turn on notifications" once after the first test run, and confirm the
  second test arrived (STATUS.md "Next up" 1).

### Push notification setup: step order corrected, sender reports its result (~20:00 IST)
Preparing the owner's push-notification setup found the documented order would fail: STATUS.md said to
tap "Turn on notifications" on the phone, then run `kite-reminder.yml`. But the phone asks the relay for
the VAPID public key (`appPushKey_` in `relay/Push.gs`), and the relay only gets that key when
`hub/push.py` posts it (`mode=push_key`) during a workflow run -- tapping first would show "Push is not
set up on the relay yet." Corrected order (STATUS.md "Next up" 1): secrets, one test run, phone tap,
second test run, then switch off the claude.ai routine.

`hub/push.py`: `publish_public_key()` used to swallow every failure silently -- including the relay's
`{"error": "forbidden"}`, which comes back as HTTP 200 and so passed `raise_for_status()`. It now returns
"ok" or the reason, reported as `key_published` in the run's result. The result is also emitted as a
`::notice` run annotation, readable through the check-runs API, because this cloud session cannot
download Actions logs (egress policy). 6-case offline test (network and `pywebpush` stubbed): first run
with no subscribers, relay error body surfaced, test mode sends even when Kite is logged in, a gone
(410) endpoint dropped, missing VAPID secrets reported, send mode still skips when logged in. All pass.

### Adaptive band step switched on live for the year horizon only, Group F2 (owner's decision, ~19:30 IST)
Owner confirmed, from the comparison below: switch the adaptive step on for `year` (the evidence-backed,
unanimous-across-all-three-indices fix), hold everywhere else. `hub/tracker.py`'s `settle_due()` now
passes `n` (settlements already recorded for that index/horizon, same counting rule as
`hub.backtest.run(adaptive_band=True)`) into `engine.learn()` only when `horizon == "year"` -- every
other horizon keeps calling `learn()` without `n`, so `day`/`expiry`/`month` are byte-for-byte unaffected
(confirmed by the existing `n=None` regression test, Group F2's engine.py change). Standalone test (fake
Store, `horizons.settle_value` mocked, no network): across NIFTY/BANKNIFTY day+year settlements, `n` is
`None` for every `day` call and the correct prior-settlement count for every `year` call. All pass.
**Not yet seen on a live run** -- the next time a `year`-horizon prediction actually settles is the first
real check (rare by design: once a year per index); watch `state.json`'s `band` entry for NIFTY/
BANKNIFTY/SENSEX `year` move toward the comparison's adaptive numbers (1.44-1.53) rather than drifting
further from them.

### Band-learning step comparison run, Group F2 (~19:10 IST): a real but horizon-specific finding
`hub.band_step_test` (dispatched via `band-step-test.yml`) ran the walk-forward backtest fixed vs.
adaptive for all three indices and four horizons (`site/band_step_test.json` in the private repo).
Not a clean "switch everything" result -- the live default (constant `ETA_BAND` step) turns out to be
fine for `day` and `expiry` (9 of 9 index/horizon pairs: fixed already sits within 1-2 points of the
80% target, second-half coverage no worse than first-half, i.e. already converged in practice, with
hundreds of settlements to work from). `month` is mixed (BANKNIFTY benefits from the adaptive step;
NIFTY and SENSEX don't). `year` is the real finding: **all three indices** show the fixed step
destabilising badly -- NIFTY and SENSEX's first-half coverage was 47-48% (band far too narrow) before
the constant step pushed `band_k` up to 2.0-2.02 (from a start of 1.2816) and second-half coverage
overshot to 100%, i.e. the band ended up far too wide, not actually calibrated; BANKNIFTY swung the
opposite way (`band_k` to 3.72, second half fell to 56.8%). The adaptive step's decaying nudge tempered
all three: `band_k` settled much closer to its start (1.44-1.53) and second-half coverage landed in the
80s-90s rather than at an extreme. This makes sense in hindsight -- `year`-horizon settlements are few
and highly overlapping (consecutive daily forecasts targeting almost the same date), so a step sized
for the frequent `day`/`expiry` horizons is far too aggressive there; a per-horizon fixed `n` never
distinguishes the two.

**Not switched on live yet.** The evidence supports switching the adaptive step on for the `year`
horizon specifically (unanimous across all three indices, a real instability, not a marginal
preference) -- not a global change, since `day`/`expiry` already work and `month` is ambiguous. Left
for the owner to confirm before touching `hub/tracker.py`'s live call to `engine.learn()`, since this
changes a live forecasting model's actual behaviour, not just adds a capability.

### ROCE gate added to the multi-bagger screen, Group F1 (~18:30 IST)
The two recommendations left "not started, by design" since the 8 Oct methodology review needed
groundwork before either could be built. Started on the owner's explicit go-ahead, 14 Oct evening.

Groundwork first: a new one-off `hub/diag_roce_fields.py` (`diag.yml`) checked whether BharatStock's
annual financials carry `operating_profit`, `total_equity`/`equity_attributable_to_owners` and both
`borrowings_current`/`borrowings_non_current` cleanly across the last three annual years (the existing
quarterly `roce` measure only ever looks at one quarter, annualised) -- not a given, since the identical
worry about guessed field names had just been confirmed true for `working_capital_days`/`dividend_paid`
earlier today. This cloud session's egress policy blocks reading an Actions run log directly (the
download redirects to Azure blob storage, denied by this session's proxy) -- worked around by having the
probe write its derived-only findings (field presence booleans, computed ROCE%, never raw financial
figures) to `diag_output/roce_fields.json` and `diag.yml` commit it, so the result reads back from git
instead. Real finding: RELIANCE/TCS/ITC/INFY all three years clean, consistent magnitudes (9-70% ROCE
range across the sample). HDFCBANK's `borrowings_current`/`equity_attributable_to_owners` are simply
absent from this endpoint for all three years -- not a wrong field-name guess this time, but a genuine
sector gap: banks don't carry conventional "borrowings" the way a capital-employed formula assumes.

Added the fifth gate (`hub/multibagger.py`'s `score()`): `roce_sustained`, true only if all of the last
three annual years clear 15% ROCE (`operating_profit / (equity + borrowings_current + borrowings_non_current)`,
the registry's existing ROCE threshold), false if any of the three misses it, and a gap -- never a
fabricated pass or fail -- if fewer than three annual rows exist or any required field is missing in any
of them (so every financial-sector company stays a permanent, correct gap on this one gate, same
missing-data philosophy as the existing `cash_backed` gate). `measures.roce_3y_pct` published alongside
the gate so the figures behind a pass/fail/gap aren't invisible and debugging a sector gap is possible.
Score range is now 0-5, not 0-4: renamed `rated_all_four_gates` to `rated_all_five_gates` (`hub/multibagger.py`,
`hub/library.py`'s `merge_and_write_multibagger` -- the same screen, reused since the 10 Oct library-batch
integration, not a second implementation) and `hub/admin_publish.py`'s mirrored key; updated the three
places `relay/AdminPage.html` hardcoded the old `score === 4` / "4/4" / "/4" (nav badge count, Overview
KPI, stock-report chip) to 5. `node relay/check.js` clean. 6-case standalone test (fake quarterly + annual
rows, no live calls): clean 3-year pass, one year below 15% fails correctly, bank-like missing-field case
stays a gap, fewer than 3 annual rows stays a gap, `annual_rows=None` stays a gap with no crash, and the
score can reach 5 with everything passing. All pass.

**Not yet seen on a live run** -- the next `library.yml` batch (or a manual `multibagger.yml` dispatch)
is the first real check; look for `roce_sustained` gaps clustering on financial-sector names (expected
and correct) rather than spread randomly (which would mean a field assumption was wrong after all).

### Held relay commits pushed and deployed after market close (~15:35 IST, relay Version 66)
Everything held for the 09:15-15:30 IST market-hours rule went out as soon as the window closed: push notifications
(phone app, `relay/Push.gs`, `hub/push.py`/`kite-reminder.yml`), the relay's own BharatStock call counting
(`?mode=bs_usage`), and A4's `prefetch_chain_data` batching -- six held commits pushed to `main` after
`git pull --rebase` skipped two already-applied duplicates. `relay-deploy.yml` created Apps Script Version 66 from
commit `c61245f`, moved both deployments to it, and its `mode=check` passed live (`token_ok_for_today: true`).
Still open then (STATUS "C. First live checks" 1): nobody had opened the dashboard's stock report / funds / price chart
since the deploy, so `?mode=bs_usage` read 0 for the day; the next `library.yml` run reads it through `relay_used()`.
(Written 14 Oct 18:24 IST by the laptop session but left unpushed in this folder; added here 15 Oct.)

### Phone app sign-in verified live; a Google-account mixup on the way there (~15:20 IST)
Checking G1 ("phone sign-in tested on the phone itself") hit the Google-side twin of the GitHub
account-flip problem documented above: Claude-in-Chrome landed on `ramghatage@gmail.com` for
`script.google.com`, not `ramghatagedb1101@gmail.com`, despite a cloud session having reportedly fixed
this before. Stopped immediately on noticing (the account avatar button in the corner said so),
confirmed via the Google account chooser that the connected profile does not even have
`ramghatagedb1101@gmail.com` as an option -- so this specific browser is a different profile, not just
a same-profile mixup. The actual fix needed neither a profile switch nor `switch_browser`: a second tab
with a `/u/3/` URL (Google's own same-profile multi-account addressing) was already signed in as the
right account. Added a HANDOVER note ("Start here" item 5) so the next session checks the account
button and tries `/u/N/` URLs before assuming a full browser reconnect is needed.

With the right account confirmed, verified the phone app for real: opened the public URL
(`https://ramghatagedb1101-nsefo.github.io/market-hub/`) fresh, requested a sign-in code, owner read it
from email, signed in. Home (forecast bands with settled-outcome counts, "What changed for your
stocks" with real shortlist moves) and F&O (live NIFTY/BANK NIFTY iron condor structures) both loaded
real data, no console errors. Signed out afterwards. This is a genuine live confirmation of the phone
app's own sign-in path (`app_code`/`app_verify`/`app_data`), not an inference from "the owner has used
it, so likely fine."

### Fixed working_capital_days and dividend_paid/dividend_policy_change (G4, confirmed broken then fixed, ~14:10 IST)
`working_capital_days`, `working_capital_change` and `dividend_paid` had been a gap for every one of
2,574 companies since they were added -- never noticed because the fail-safe design (never fabricate a
figure for a wrong field-name guess) made it look like silence rather than a bug. Found by reading
`library_compact.json` directly and checking: 2574/2574, zero exceptions, while a confirmed-field-name
annual measure (`cfo`) from the same response was healthy (1,809 met / 655 not-met / only 110 gap) --
ruling out a broader annual-data problem.

- New one-off `hub/diag_financials_fields.py` (`diag.yml`): prints real quarterly/annual field names
  for RELIANCE/TCS/HDFCBANK. Pushed via a clean side branch cherry-picked onto `main` (not the held
  relay commits sitting on top of local `main` this session -- see the push-notification/bs_usage
  entries above) so the probe could run without dragging relay changes live mid-market-hours.
- **Working capital: a wrong guess.** Real names: `trade_receivables_current`, `trade_payables_current`
  (`inventories` already matched). Fixed in `hub/library.py`'s `wc_days()`, old guesses kept as a
  fallback.
- **Dividends: not a wrong guess.** Confirmed BharatStock's financials endpoint has no dividend field
  at all, quarterly or annual, for any of the three sampled companies. Removed the dead `dps()` guess
  from `cash_flow_values()` entirely (it could never have produced a value) and moved
  `dividend_paid`/`dividend_policy_change` into `company_values()`, sourced from `hub.corporate_actions`
  -- the same confirmed-working NSE source `dividend_yield` already uses. `dividend_policy_change`
  needs a year-over-year comparison: a second `ca.values()` call at last year's `as_of`, which is free
  (pure local filtering over records already fetched for `dividend_yield`, no extra network call).
  Also dropped both keys from `ANN_KEYS` (they were never really tied to the annual-refresh cadence).
- 5-case standalone test, all pass: real-name computation, stays-a-gap without the fields,
  `cash_flow_values` no longer touches dividends with no dangling reference (the removal would have
  been a `NameError` on every run if done carelessly), `company_values` computes both dividend fields
  from fake corporate-actions records, stays a gap with none.
- **Not yet seen on a live run** -- the next `library.yml` batch is the first real check.

### Stock screen's Kite calls batched across the whole universe, not one pair per stock (~14:50 IST, pushed)
The last item on the 13-14 Oct Kite/BharatStock audit, left open as optional: `rg/market_data.py`'s
`get_chain_snapshot(symbol)` made two Kite `quote()` calls per stock (one for the equity spot, one for
its option legs) -- for the ~100-stock Nifty 50 universe, ~200 separately-paced round trips at
`PacedKite`'s >=1.05 s gap, well over 3 minutes before a single recommendation was evaluated.

- New `prefetch_chain_data(symbols)`: **two** `kite.quote()` calls total, not 200. `PacedKite.quote()`
  already splits and paces any size internally into 500-instrument calls (`hub/sources/kite.py`, the
  13-14 Oct audit's own work) -- so one call covering every symbol's spot, and one covering every
  symbol's option legs, is enough; PacedKite does the real chunking underneath.
- `get_equity_spot` and `get_chain_snapshot` both check the resulting cache first and fall back to
  their own original per-symbol call for anything missing -- **neither function's interface changed**,
  so `rg/mtm.py`'s settlement-time spot lookup (a single symbol, no prefetch) and any other caller that
  skips the prefetch keep working exactly as before, just at the old pace.
- New shared `_chain_legs(symbol)` helper (pure local filtering over the already-cached NFO instrument
  dump, no network call) replaces duplicated expiry-resolution code in `get_chain_snapshot` and backs
  the new prefetch -- the two can never resolve a different expiry for the same symbol now.
- Wired into `hub/stocks.py` right before `generate_recommendations`, skipped in replay mode (belt and
  braces: `prefetch_chain_data` already no-ops under `CHAIN_CACHE_MODE=read` too, since `get_kite()`
  refuses there).
- 6-case standalone test (fake Kite client, no live calls, scratchpad `test_prefetch_chain_data.py`):
  exactly 2 `quote()` calls for 20 symbols; `get_equity_spot` reads the warm cache with zero extra
  calls, and still works correctly with no prefetch at all (the pre-existing behaviour, unchanged);
  `get_chain_snapshot` reads a fully-warm leg cache with zero extra calls; a partially-warm cache (one
  symbol's legs evicted to simulate it) fetches only that symbol's missing legs, not re-fetching what
  was already cached; replay mode makes no Kite call. All pass.
- **Not yet confirmed on a live run** -- the next `hub.stocks` invocation (today's 18:22 IST daily job,
  or tomorrow's) is the first real check; its log should show a new `[STOCKS] prefetched ...` line and
  a noticeably shorter run.

### Market Hub push notifications: phone, relay and sender built (code done ~14:10 IST; three owner steps left)
Starting with the Kite login reminder, which was supposed to come from the app itself, not Claude
(owner decision, recorded above) -- the claude.ai routine sending it today never actually reached the
phone.

- **`docs/sw.js`** (cache bumped to v31): a `push` handler (`showNotification`, JSON payload
  `{title, body, url}`) and `notificationclick` that always opens a new tab at `url` -- the Kite login
  link is an external site, so focusing an already-open Market Hub tab instead (the more common
  service-worker pattern) would silently do nothing useful here.
- **`docs/index.html`** Settings: a "Turn on notifications" button. `refreshPushUi()` feature-detects,
  checks for an existing subscription, and specifically checks `navigator.standalone === false` (iOS
  Safari, not opened from the Home Screen) to show "Add Market Hub to the Home Screen first..." instead
  of letting `pushManager.subscribe()` fail with a confusing error. `togglePush()` does
  `Notification.requestPermission()` then subscribes with the relay's VAPID public key
  (`app_push_key`) and registers the subscription (`app_push_subscribe`). Also fixed stale copy there:
  "before the 16:30 run" (long gone) -> "after 07:35 and before 09:05 IST" (today's real window).
  Verified in a plain static preview (`.claude/launch.json` added: `python -m http.server` over `docs/`)
  with the sign-in gate hidden via devtools, not a real session: the button renders correctly and
  `refreshPushUi()` runs clean (no console errors, correctly reports no existing subscription). Real
  push delivery needs the owner's actual phone, which this preview cannot exercise.
- **`relay/Push.gs`** (new file): `appPushKey_`/`appPushSubscribe_`/`appPushUnsubscribe_` (session-gated,
  routed through the existing `appApi_` in `Admin.gs`), key-protected `pushState_` (subscriptions +
  `kiteStatus_().state` + login link, for `hub/push.py`), `pushKey_` (POST: the sender workflow stores
  `VAPID_PUBLIC_KEY` here from its own GitHub secret, so the owner never opens Apps Script's
  script-properties page to paste it in), `pushDrop_` (POST: removes endpoints Web Push reports gone).
  `PUSH_SUBS` script property, de-duplicated by endpoint, newest 5 kept. Routed in `Code.gs`'s
  `doGet`/`doPost`. `node relay/check.js`: clean, no name clashes, all `AdminPage.html` calls still
  resolve. **Not deployed**: committed locally (same commit as the `bs_usage` relay change), held for
  CLAUDE.md's market-hours rule -- push both together after 15:30 today.
- **`hub/push.py`** (new) + workflow **`kite-reminder.yml`** (new; cron 02:06 and 03:03 UTC = 07:36 and
  08:33 IST Mon-Fri, after Kite's own ~07:30 clear-out and before the 09:05 close of the login window;
  `workflow_dispatch` with `mode=test` skips the holiday/already-logged-in checks and sends a plain test
  notification): `is_nse_holiday()` reads NSE's own `holiday-master` API (same Akamai-cookie session
  pattern as `hub/shareholding.py`) and fails toward sending if it cannot tell -- an occasional reminder
  on a holiday is a minor nuisance, a missed one on a real trading day defeats the whole feature.
  **Untested against a live NSE response** (blocked from the laptop, same as everything else that talks
  to nseindia.com); the first `kite-reminder.yml` run is the first real check of its parsing.
  `pywebpush>=2.0` added to `requirements.txt`. Syntax-checked only (`py_compile`); the full send path
  needs real VAPID keys and a real subscription, so it has not run end to end yet.
- **Owner, next** (never hand Claude the private key): `npx web-push generate-vapid-keys`; add GitHub
  secrets `VAPID_PUBLIC_KEY`/`VAPID_PRIVATE_KEY`; open Market Hub from the Home Screen, Settings, "Turn
  on notifications"; run `kite-reminder.yml` with `mode=test` and confirm it arrives and opens the Kite
  login page; only then switch off the claude.ai routine (`trig_011gp21txucmWGZPKqpR2FEu`).

### Relay counts its own BharatStock calls, finishing the shared budget (code done ~13:20 IST, deploy held for market close)
`hub/bs_budget.remaining()` already subtracted `relay_used()` from the shared 9,000-a-day cap, but the
relay never answered `?mode=bs_usage`, so every job's math has been treating the relay's clicks-driven
BharatStock calls (stock report, mutual-fund holdings, price charts) as zero all along.

- `relay/Code.gs`: `bsCount_(n)` adds to a script property `BS_USAGE` (`{date_utc, requests}`, reset on a
  new UTC day -- BharatStock's own reset is 00:00 UTC); `bsUsage_(p)` is the key-protected reader (same
  pattern as `handleCheck_`), returning `{date, requests}` to match what `hub/bs_budget.relay_used()`
  already parses; routed as `?mode=bs_usage` in `doGet`.
- Counted at the real fetch, not estimated: `Report.gs`'s `adminStock` (2 for fin+fina, counted before
  `fetchAll` so a mid-batch failure still counts the attempt; 1 per quarterly-pagination page), `Funds.gs`'s
  `adminFunds` (1 per mf-holdings page, up to 5), `Research.gs`'s `bsChart_` (1 per prices page, up to 3).
- `node relay/check.js`: clean (all files parse, no top-level name clashes, all 22 `AdminPage.html` server
  calls resolve).
- **Not deployed yet**: CLAUDE.md's market-hours rule (no `relay/*` push 09:15-15:30 IST, since a push
  deploys at once) -- committed locally around 13:20 IST, well inside that window. Push and deploy after
  15:30 today, then re-check `?mode=bs_usage` live before marking this closed (group C in STATUS.md's
  NEXT STEPS should pick up a live-check item for it).

### Removed the one-off BharatStock quota-headers probe (~13:10 IST)
`hub/diag_quota_headers.py` had already answered its question (no usage headers, no `/v1/usage`
endpoint -- see the audit entry below) and wasn't needed again, so removed it. The handover note said
to also drop its `BHARATSTOCK_API_KEY` line in `diag.yml`, but checked first: `diag_library_sample.py`
and `diag_shareholding.py` both still read that key, so removing the line would have broken two
reusable diagnostics for one dead one. Kept the line, fixed its comment (named the deleted module) to
name the two real users instead.

### Kite / BharatStock audit, remaining fixes (done in this session; the cloud's 19:30 routine never ran) (~09:00-10:40 IST)
- **One paced Kite client for every job** (`hub/sources/kite.PacedKite`; `rg/market_data.get_kite` uses it too): quote / ltp / ohlc calls >= 1.05 s apart across the whole process (Kite: 1 a second), historical candles 0.35 s apart, a "Too many requests" refusal waited out and retried (3 tries), quotes over 500 instruments split into paced calls, each exchange's instrument list downloaded once a day (memory + `.cache/kite_instruments/`, shared by every step of a job). Before: `rg/market_data.py` sent ~100-150 quote calls back to back; `hub/fno.py`, `hub/expiry_theta.py`, `hub/sources/commodities.py`, `hub/context.py` unpaced; NFO downloaded several times per job. Tested with a fake Kite (1,203 instruments -> 500/500/203, gaps 1.05-1.1 s, a refusal retried; 3 list requests -> 1 download).
- **Expiry calendar** (`hub/expiries.py`): from Kite's contract lists (NFO for NIFTY / BANK NIFTY, BFO for SENSEX), so holiday moves and rule changes follow by themselves; fallback `config.EXPIRY_RULE` (NIFTY weekly Tue, SENSEX weekly Thu, BANK NIFTY monthly last Tue). The old `EXPIRY_WEEKDAY` had BANK NIFTY Wednesday and SENSEX Monday, so the forecast hub's "expiry" horizon aimed both at the wrong day (`hub/horizons.py`). Past dates (back-tests) use the rule.
- **F&O chains read once** per (index, expiry) in `hub/fno.py` (nearest = monthly in a month's last week); **theta job** closes its four legs with one quote; `expiry-theta.yml` runs Mon+Tue (NIFTY expires Mon 19 Oct and Mon 9 Nov 2026; Tuesday-only would have missed them; the script no-ops on days without an expiry).
- **Checked on GitHub**: daily run 38500211113 on the new code (no Kite refusals; F&O nearest NIFTY expiry 2026-10-19, monthly 2026-10-27; 52 per-stock strategy lines as in the morning run, 0 recommendations in both: results season, a real result, not dropped data).
- **BharatStock shared budget** (`hub/bs_budget.py`, ledger `state/bs_usage.json` in the private repo, carried by the jobs' site_data pull/push): the library counts the other jobs' and the relay's use today against its 9,000; the manual multibagger scan and the multibagger back-test stop at what is left (the back-test had no limit and could use the whole day's allowance on its own) and record what they used. BharatStock reports nothing about usage (probe `hub/diag_quota_headers.py` on GitHub, 3 requests: no allowance headers, `/v1/usage` 404), so the count is ours. Still to do: the relay counting its own calls (`?mode=bs_usage`; until then it counts as 0). Tested: 9,000 - library 5,000 - multibagger 1,500 - relay 120 = 2,380 left.
- **Accounts**: the `gh` CLI's active account had flipped to ramghatage-ux (a push got 403; nothing was written as that account; all of today's commits and runs are ramghatagedb1101-NSEFO). Commands now name the account explicitly; CLAUDE.md's push command updated.

### Expiry history: raw chains kept, nothing dropped (~07:30-10:40 IST)
Owner: "make sure no data is lost". Records were derived figures only (walls, max pain, straddle), so a new question needed fresh downloads; a layout change dropped old records until re-collected. Now (record version 3) each expiry's raw chains (+-5% of spot: expiring chain the day before and two days before, next expiry's chain the day before) are kept in `state/expiry_history/chains/<INDEX>_<YEAR>.json`, and older records stay until replaced. A first re-run stopped NSE at once (the NSE index reader choked on SENSEX's missing NSE name; fixed); the old records survived as designed. Final: 399 expiries (NIFTY 159 incl. 13 Oct, BANK NIFTY 82, SENSEX 158), 12 chain files (2023-2026 per index), runs 38498995725 (SENSEX) and 38500005123 (NSE, 1,166 requests).

### Kite login reminder did not reach the phone (~08:30 IST)
The claude.ai routine ran at 07:37 and sent a push through the Claude app ("Mobile push requested"), which never reached the owner's phone; the owner expected it from the Market Hub app. Market Hub has no notifications yet. Approved: build web push for the Market Hub app on the owner's iPhone (Home Screen app), then switch the Claude routine off once a Market Hub push arrives. Plan in STATUS.md "Next up". The owner logged in at 07:40 (the relay started daily run 38499675068).

### Index rules tested walk-forward: the pull toward max pain does not improve the forecast; a narrower range does (~08:00 IST)
Owner: "go ahead" (rules per index, tested strictly before going live). `hub/expiry_rules_test.py`: forecast at the open, each expiry predicted only from earlier ones; pull toward max pain fitted separately for each distance band (open within <0.25 / 0.25-0.5 / 0.5-1 / >1 sd of max pain), starting at 0.
- **Point forecast, mean error vs the close**: NIFTY open 49.9 bp vs rule 50.2; BANK NIFTY 55.3 vs 56.5; SENSEX 53.0 vs 53.7 (none better; differences within noise, t +0.3 to +1.1). Cutting the forecast at the walls changes nothing. Fitted pull per band on all expiries: BANK NIFTY +0.10 / +0.06 / 0 / -0.14 (small), NIFTY -0.03 / -0.14 / +0.01 / +0.28, SENSEX -0.02 / +0.08 / +0.17 / +0.16.
- **Why the patterns do not carry into a forecast**: BANK NIFTY lands within one strike of max pain more often than chance (30% vs 19%), but on the other 70% of days the miss is as large as the open's, so the average error does not fall; SENSEX's walls hold more often than chance, but they are far from the open (both held 87% vs 80%), so they rarely change a forecast. These are facts about where price tends NOT to go, not a better centre.
- **Range (target: catches the close about 2 in 3)**: today's +-1 sd range (straddle / 0.8) caught 82% (NIFTY), 84% (BANK NIFTY), 76% (SENSEX): too wide, since straddles are overpriced. Calibrated walk-forward (68th percentile of past misses): 65% / 72% / 68% with widths 129 / 150 / 139 bp instead of 169 / 201 / 171 bp (about a quarter narrower at the right hit rate). Cutting it at the walls: SENSEX 66% at 130 bp (fine), NIFTY 52% (too narrow: NIFTY's walls are not barriers), BANK NIFTY 63%.
- **Decision pending (owner)**: no live change made. Candidate: per-index range factor (~0.76 NIFTY, ~0.75 BANK NIFTY, ~0.81 SENSEX, SENSEX range cut at the walls). Caveat: history uses the day-before straddle (overnight plus the day); live readings use the expiry-day straddle, so the factor would need checking on our own records.

### Expiry history, second look: four patterns the straight-line test missed (~07:20 IST)
Owner: "you say it is not useful, but I don't think so. Probably we are not analysing the right way." Right. The first test asked one question (does a straight-line formula on max pain and walls forecast the close better than the open, averaged over all days). New `hub/expiry_patterns.py` asks the questions traders actually mean, on the same 398 expiries (no new downloads), each against a shuffle baseline (other days' walls / max pain, scaled to this day's one standard deviation, on this day's real path), then split into first and second half of the period:
- **BANK NIFTY pins to max pain**: close within one strike of max pain 30.5% of expiries vs 19.0% by chance (p 0.002); both halves (26.8% vs 17.8%; 34.1% vs 22.0%). Strongest when the open is already near it: within 0.25 sd, the median expiry closed the whole gap (+1.01); within 0.25-0.5 sd, half of it; beyond 1 sd, nothing. A pull that works only up close, which a straight line cannot represent.
- **SENSEX walls act as barriers through the day**: the high stayed below the call wall 96.2% vs 92.5% by chance (p 0.007), the low above the put wall 90.5% vs 86.1% (p 0.008); both walls held all day 87% vs 81% (first half), 86% vs 79% (second half), and in every era. SENSEX also moved toward max pain from the previous close 68% of the time (44 of 65; 76% first half, 61% second half).
- **NIFTY moves AWAY from max pain** from the previous close: only 25% of expiries ended closer to it (14 of 55, p ~0.0003); 24% first half, 27% second half. Max pain sits where the open interest was built, so on trending days it lags behind. NIFTY's walls are not barriers (close between walls 69.6% vs 73.3% by chance). Exception, small sample: when the open is more than 1 sd from max pain, 13 of 16 moved toward it.
- **Expiry-day straddles are overpriced on all three**: from the day-before forward to the close, the move averaged 89% of the day-before straddle on NIFTY and SENSEX (sellers kept ~11% of premium) and 83% on BANK NIFTY (~17%); the close was inside one standard deviation 75% (NIFTY, SENSEX) and 80% (BANK NIFTY) of days against a normal 68%. Before costs.
- **Since the closing auction (Aug 2026)**: NIFTY's close was between the walls 4 of 10 expiries vs ~6 expected; too few to conclude, worth watching.
- **Caveats**: about 40 comparisons were run; a couple of p-values near 0.05 can be chance. The three headline patterns hold in both halves; p-values are against the shuffle baseline. All from the evening-before chain and end-of-day prices.
- **Not changed yet**: the live meter. These point to index-specific rules (BANK NIFTY: pin only when near; SENSEX: walls as range limits; NIFTY: no pull to max pain), which need their own walk-forward test before going live.

### SENSEX in the expiry history test (BSE data); SENSEX starts from its own fit (~01:15 IST; relay Version 65, commit 4e6614e)
Owner: "add SENSEX to the history test using BSE data".
- **Data** (checked from GitHub with a one-off diag, now removed; curl_cffi, as BSE refuses plain requests): BSE's derivatives bhavcopy in UDiFF layout (`download/BhavCopy/Derivative/BhavCopy_BSE_FO_0_0_0_YYYYMMDD_F_0000.CSV`, present from at least 2 Jan 2024), before that BSE's own zip (`download/Bhavcopy/Derivative/bhavcopyDD-MM-YY.zip`: Contract Type IO, Option Type CALL/PUT, Open Interest); SENSEX daily OHLC from BSE's `ProduceCSVForDate` (753 days in one request). BSE answers a missing day with its home page, not a 404: treated as a holiday. SENSEX50 excluded. No participant signals (NSE's file covers NSE only).
- **Run 38456243321**: 158 SENSEX expiries (6 Oct 2023 - 8 Oct 2026), 377 BSE requests; NSE needed 4 (all recorded).
- **SENSEX results** (mean absolute error vs the close, bp): open 53.0; max pain 60.9; wall midpoint 71.4; meter formula fitted walk-forward 53.5, old starting weights 53.8. Close between the walls 91.8% (wide walls); toward max pain 57.3% of 124 days (71 of 124; not significant, z ~1.6). Fit k 0.18, m 0.10, v -0.13. No direction signal with |t| >= 2. Move size: net gamma + 0.64 sd vs - 0.66; event days 0.73 sd (n 6, 33% outside 1 sd vs 23%), too few. Pin within half a step: max-gamma strike 9.5%, max pain 8.2%, strike nearest the open 9.5%.
- **Same answer as NIFTY and BANK NIFTY**: walls and max pain from the evening before do not beat the open.
- **Starting weights**: SENSEX had borrowed NIFTY's (no history); now its own fit, k 0.18, m 0.10, v -0.13 (`EXP_START`), following the owner's "set the weights to the history fit". Checked: `node relay/check.js` exit 0; simulated SENSEX day (Kite >= 1.1 s apart, cache max 52 KB, property max 4.7 KB, close recorded); deployed by relay-deploy (Version 65, content matched), before the first live SENSEX expiry (Thu 15 Oct 2026).

## 2026-10-13

### Expiry meter: starting weights from the history fit (night; relay Version 64, commit d1938dc)
Owner: "set the weights to the history fit".
- **Starting weights per index** (`EXP_START`, relay/Expiry.gs), from `hub/expiry_history.py` on 3 years of expiries: NIFTY k 0.18, m -0.13, v 0.17 (158 expiries); BANK NIFTY k -0.23, m 0.19, v 0.04 (82); SENSEX starts from NIFTY's (no BSE history yet). Europe and US (e, u) stay 0. Before: k 0.30, m 0.20, v 0 for every index (guesses). Spreads unchanged, so live expiries still re-fit them.
- **What it does now**: NIFTY with the one recorded expiry (13 Oct) re-fits to k 0.12, m -0.19, v 0.17 (was k 0.22, m 0.13 from the old start). In words: the meter now leans only slightly toward max pain, slightly away from the wall midpoint, and a little toward next week's wall midpoint.
- **Caveats, as before**: fitted at the open from the evening before, not on readings through the day; even fitted, the formula did not beat the open on history (NIFTY 50.2 bp vs 49.9 walk-forward). The track record against the forward is the judge from here.
- **Checks**: `node relay/check.js` exit 0; model with no expiries returns the starting values per index; with the real 13 Oct readings, as above; simulated SENSEX day (Kite requests >= 1.1 s apart, largest cache value 52 KB, largest property 4.7 KB, close recorded). The model cache key changed (`exp_ma2_`) so the new weights apply at once. Deployed by relay-deploy (Version 64, content matched).

### Step-5 signals tested on 3 years of expiries: none goes into the meter; one candidate to watch (night)
Owner: "yes, extend the history test". `hub/expiry_history.py` (record version 2) now also collects, for each of the 240 expiries, the expiring chain two trading days before (walls' day-over-day move, OI built or cut at the walls), gamma per strike from implied volatility (Black-76 on the day-before forward), NSE's participant-wise OI the day before (`fao_participant_oi`, client / DII / FII / pro; layout checked from GitHub with a one-off diag, now removed) and event days (RBI decisions from the RBI calendars, Union Budgets, 4 Jun 2024). Run 38401126652: 1,160 NSE requests. 14 direction signals per index, each judged by correlation with close - open and by walk-forward error with the signal added; then checked for robustness (rank correlation, without the 5 biggest moves, first half vs second half).
- **Wall movement (day over day)**: nothing. NIFTY |t| < 1.6 for all four forms. BANK NIFTY's OI-build signals showed t -3.3 / -4.1, but rank correlation ~0, ~0 without the 5 biggest moves, and the sign flips between halves: driven by a few big days (5 Jun 2024, 30 Mar 2026, 13 Nov 2024), and they made walk-forward error worse (61 bp vs open 55). Moves within the day can only come from our own record (from Thu 15 Oct 2026).
- **Gamma**: nothing. NIFTY max-gamma strike t 3.0, but rank correlation 0.06, 0.03 in the first half: outliers. Pinning: the close landed within half a step of the max-gamma strike 15.2% of NIFTY expiries, the same as the strike nearest the open (15.2%; max pain 10.8%). Move size did not shrink with positive net gamma (NIFTY 0.62 sd vs 0.56 negative, n 19) or with gamma concentrated near the forward (0.63 vs 0.53 sd); the market already prices those days with a smaller straddle (50 vs 91 bp).
- **Who holds index options**: one candidate. BANK NIFTY vs FII net index puts the day before: correlation -0.49 (t -5.0, n 82); holds up: rank -0.32, -0.28 without the 5 biggest moves, -0.59 and -0.50 in each half (FIIs net long puts -> BANK NIFTY lower at the close than the open). But it barely helps the forecast (walk-forward 54.6 bp vs open 55.3), it is a market-wide number (all index options, mostly NIFTY) yet shows nothing for NIFTY (t -0.4), and 28 signals were tried. Client net puts is its mirror image, not a second finding. Not added; re-tested as new monthly BANK NIFTY expiries arrive.
- **Event days**: on 4 NIFTY event expiries the straddle was already 103 bp vs 67 on other days, and the move in standard deviations was the same (0.63 vs 0.62): the market widens the range by itself, so a separate event adjustment would double-count. Too few days (4 + 1) for more.
- **Decision**: nothing added to the live meter; the dashboard keeps showing the walls record as information. Re-run `expiry-history.yml` monthly (fetches only new expiries) to re-test.

### Expiry meter: empty walls charts explained (night; relay commit c6001aa)
Owner, with a screenshot: "why these graphs are not showing any data even after market close". Cause: the minute record of the walls (relay Version 61) went live at ~17:15 IST, after today's close, and the relay records only 09:15-15:30, so today has no rows (the saved day file `state/expiry/2026-10-13_NIFTY.json` has 0). The "+0.0 L" changes come from the baseline being taken at 17:18, after the close. Not a drawing bug; Thursday 15 Oct 2026 (SENSEX) will be the first full day (the recorder starts 09:05). Now the empty charts say so instead of showing blank axes, and the baseline line reads "taken after the close: no changes to show". Checked in the preview: empty day (messages, no blank charts) and a normal day (all 12 charts drawn); `node relay/check.js` exit 0.

### Expiry history test (item 4): walls and max pain from the evening before do not beat the open (night)
New `hub/expiry_history.py` + `expiry-history.yml` (manual; NSE blocks the laptop). From NSE's free end-of-day files (old F&O bhavcopy to Jul 2024, UDiFF after, daily index file; formats checked from GitHub with a one-off diag, now removed): for every NIFTY and BANK NIFTY expiry since Oct 2023, the day-before chain within +-3% of the close (forward, ATM straddle, max pain, walls, next expiry's walls) against the expiry day's open and close. First run (run 38398089119): 240 expiries (NIFTY 158, BANK NIFTY 82), 617 NSE requests, saved to the private repo `state/expiry_history/` (records.json, summary.json); later runs fetch only new expiries.
Results (mean absolute error vs the close, bp):
- **NIFTY**: open 49.9; max pain 66.1; wall midpoint 75.2. Meter formula fitted walk-forward 50.2, with today's starting weights (k 0.30, m 0.20) 52.3: worse than the open. Close moved toward max pain on 47.7% of 109 days the open was a step or more away (a coin flip). Close between the walls 69.6%; within half a step of max pain 10.8%. Fit on all 158: k 0.18, m -0.13, v 0.17. Weekly k 0.33, monthly k -0.12; since Sep 2025 (Tuesday expiries, 58) k 0.33, beat the open 23 of 58.
- **BANK NIFTY**: open 55.3; max pain 74.2; wall midpoint 80.4; walk-forward fitted 56.4, starting weights 59.8. Toward max pain 57.1% of 63 days. Fit k -0.23, m 0.19.
- **Reading**: read the evening before, max pain and walls add nothing over the open; the starting weights make the 09:15 forecast slightly worse. Not tested (end-of-day data cannot): how the morning's own OI and the intraday readings do; that is what the live record (`state/expiry/`) is for. The weights were NOT changed: owner's decision (see STATUS).
- **Limits**: open used as the 09:15 forward; OI from the evening before, not the morning; within-1-sd 80% is measured from the open with the day-before straddle (which also covers the overnight move), so it overstates the range's coverage.

### Phone: expiry range labelled correctly (evening)
Owner: "fix the phone range label too".
- **Before**: the phone's F&O tab showed the ATM straddle range (±straddle) and called it "about 2 in 3". A straddle is about 0.8 standard deviations of the move left, so ±straddle catches the close only about 3 times in 5.
- **Now**: `hub/expiry_day.py` writes the relay's one-standard-deviation range (`likely`, straddle ÷ 0.8, relay Version 62) and its size (`sd`) to `expiry.json`. The phone row reads "Market's expected range (±115, about 2 in 3; ATM 25,300 straddle 91.8 ÷ 0.8)". If the file comes from an older relay answer without `sd`, the row falls back to the straddle range and says "about 3 in 5". The note under the panel says the same. "Likely close range" (that range clipped to the walls) now uses the one-standard-deviation range too, so it is a little wider than before. Phone cache v30.
- **Checked**: the file builder run on a simulated relay answer (NIFTY sd 114.75 from straddle 91.8; older answer falls back to ±straddle); phone rendered at 375 px (no sideways scroll).

### Expiry meter: judged against the forward, uncertainty from the straddle, settlement rule checked; whole-day chart (evening, laptop session; relay Version 62, commit b13c14e)
Items 1-3 of the agreed next steps, plus the owner's chart complaint.
- **Track record against the market** (`expiryAccuracy_`, page `expTrack`): at 10:00 / 12:00 / 14:00 / 15:00 each expiry shows the meter's error and, under it, the forward's error at the same moment (forward = strike + call - put at the ATM strike, already in every reading), with "meter closer to the close than the forward: X of Y" as the headline and "within 25 bp" demoted to a second line. On the one real expiry (NIFTY, Tue 13 Oct 2026, close 22,721.95): 14:00 meter -73 bp vs forward -70 bp; 15:00 meter -16 bp (inside the old 25 bp "hit") vs forward 0 bp. The forward was closer both times: so far the meter has not beaten the market's own estimate.
- **Uncertainty from the straddle** (`expirySd_`, `expiryModel_`): each reading now stores its ATM straddle (`p[8]`, from Thu 15 Oct 2026); its noise is straddle / 0.8 (about one standard deviation of the move left), floored at 0.05% of the level; older readings keep 0.4% of the level. Within an expiry late readings now count more than early ones; each expiry's total weight is kept as before, so one day still only nudges the weights. Dry run on synthetic expiries (true k 0.6, start 0.30): with the cap, k moves to 0.31 after 1 expiry, 0.44 after 12 and about 0.52 after 30 (old fixed noise: 0.32 / 0.46 / 0.55). Without the cap (the literal version), learning is faster (0.59 after 12) but one expiry moves k to 0.47-0.50, the swing the review rejected earlier. The cap is a choice, not a law: it can be loosened once expiries show the readings are less correlated than assumed.
- **Shown range**: "likely" is now pred ± one standard deviation (straddle / 0.8), about 2 in 3. The old ± straddle covers about 3 in 5, not 2 in 3. `range` (± straddle) is kept unchanged for the phone, whose label still says "about 2 in 3" (`docs/index.html`, `hub/expiry_day.py`; not changed here: they were outside this task's files).
- **Settlement averaging: checked, built, switched off.** The plan assumed the index close is each stock's volume-weighted price over 15:00-15:30. That stopped being true on **3 Aug 2026**: SEBI moved every stock with F&O contracts (all NIFTY 50, BANK NIFTY and SENSEX stocks) to a 15:15-15:35 closing auction at **both NSE and BSE**, and index options settle on the index close built from those auction prices. Before that, both exchanges used the 30-minute average, so SENSEX was never different from NIFTY here. SEBI's consultation (Sep 2026, comments closed 3 Oct, about 20,000 received) proposes settling derivatives on a 30-minute average of continuous trading again; as of 12-13 Oct 2026 reports expect guidelines "within a week" and no final rule or date. So `EXP_SETTLE` = auction, and the meter states the rule ("Settles on the 15:15-15:35 IST closing auction... the forward is the market's estimate of the auction") instead of blending. When SEBI's circular lands, set `method: 'average'` and its window (15:00-15:30, or 14:45-15:15 if continuous trading still stops at 15:15): the meter then blends expected close = (elapsed / window) x average so far + (left / window) x model, records the index once a minute (`exps_<IDX>_<date>`, under 1 KB, saved in the day file), and narrows the range to the part still unknown. Sources: SEBI/CAS coverage by Zerodha support, Business Standard (12 Sep 2026), marketseasy.in, Eastern Herald (12 Oct 2026).
- **Whole-day chart, nothing after the close** (owner, with a screenshot: the chart showed only 16:14-17:11 after the close): relay Version 60 (live ~16:10 to the evening update) wrote chart rows at any hour, and today's market-hours rows were under the morning's old cache name, so the chart showed only after-close minutes. Now: the relay sends only 09:15-15:30 rows (also in the saved day file); every chart on the meter has a minute axis over the whole session, with Day / 2h / 1h / 30m buttons; after 15:30 the panel shows the meter's final reading, and once the close is recorded (after 15:45) "Closed at <close>" with how far the meter and the forward were from it; the page stops polling once every expiring index's close is in. Today's (13 Oct) session minutes cannot be recovered; Thursday's SENSEX day will be complete.
- **Saved 13 Oct**: `expiry-tape.yml` run by hand at 17:36 IST (run 38394888767): `state/expiry/2026-10-13_NIFTY.json` (15 readings 13:45-15:23, close, and the after-close chart rows, which the new filter drops from future files).
- **Checks**: `node relay/check.js` exit 0. A new simulator (mocked Apps Script cache/properties/lock, mocked Kite with a priced option chain, fake clock) ran full days: Thu 15 Oct SENSEX watched and recorder-only, Tue 27 Oct NIFTY + BANK NIFTY watched, recorder-only with averaging on, Wed 14 Oct (no expiry). Every day: Kite requests at least 1.1 s apart (1,641 requests watched, 783 recorder-only, 0 on the non-expiry day), largest cache value 52 KB (`expw_*`, limit 100 KB), largest property 4.7 KB (`EXPD_*`, limit 9 KB), close recorded, day file built (76 KB per index). Averaging mode: the weight steps 0 -> 1/3 -> 2/3 -> 1 from 15:00 to 15:30 and the range narrows to 0. Planted after-hours rows are dropped. Dashboard rendered at 375 px (no sideways page scroll; the track table scrolls in its panel) and at desktop width: live meter, averaging note, auction note, 1h window (11:00-12:00), after-close view.

### Kite login reminder, and the next steps for the expiry meter (evening)
- **Kite login reminder** (owner's request): a phone notification every weekday at 07:36 IST (claude.ai Routine "Kite login reminder", a fresh cloud session each morning; first Wed 14 Oct 2026). It checks NSE's holiday list and says "no login needed" on a holiday; if NSE's list cannot be read it reminds anyway. 07:36 rather than the 07:30 asked for, agreed by the owner: Kite clears logins each morning until about 07:30 (the relay's Kite day starts 07:35), so a login made on a 07:30 ping could be wiped minutes later. No connectors, no repository access.
- **Expiry meter, agreed but not built yet** (owner: "what else can make the prediction better?"). Honest starting point: one expiry recorded, and no comparison with the market's own forecast, so today nobody can say whether the meter adds anything. Agreed order:
  1. Track record shows the meter's error beside the forward's (the market's own estimate) at each time, and "beat the forward in X of Y". At 15:00 the expected remaining move is only ~20-30 NIFTY points, so "within 25 bp" alone proves little.
  2. Each reading's uncertainty from its ATM straddle instead of a fixed 0.4% of the level (a 10:00 reading faces roughly four times the move left of a 15:00 one).
  3. From 15:00, use how the close is made: NSE's index close comes from each stock's volume-weighted price over 15:00-15:30, and expiry settles on it; by 15:20 two-thirds of it is fixed.
  4. Next: test max pain and walls on ~3 years of past expiries from NSE's free F&O end-of-day files (Kite has no data for expired options), and fit the starting weights from that instead of guesses.
  5. After ~10 recorded expiry days: wall movement, gamma exposure, NSE participant-wise OI, event days.
  Not planned: more indicators on one expiry of data; GIFT Nifty in market hours (it moves with NIFTY futures). A realistic target is beating the forward at 12:00 and 14:00 and being tight from 15:15; a steady 25 bp at 10:00 would mean out-forecasting the options market with public data.

### Option sellers' walls tracked through the day, with next week's walls beside them (evening)
Owner: sellers decide the expiry close; quantify the walls and max pain, track them (the meter refreshed every 10 s but kept none of it), and watch how next week's walls build, since sellers roll into it on expiry day.
- **Recorded every minute, 09:15-15:30, per expiring index** (`relay/Expiry.gs`, `expw_<IDX>_<date>`): spot, forward, straddle, max pain, call wall and put wall (strike and open interest), total call and put OI, what sellers would pay at settlement here, the extra for one step up and one step down, and the next expiry's walls, max pain and OI. Kite's OI is in units (checked: every NIFTY figure in today's file is a multiple of the 65 lot), so OI x points = rupees.
- **Baseline**: OI per strike at the day's first reading (`EXPB_<IDX>_<date>`, today's only); before 09:15 that is the previous close's OI, so changes read like NSE's "change in OI". Shown: each wall's change, total call and put OI change, strikes with the most writing and the most closing.
- **Next expiry's chain** (`relay/Market.gs`): one extra Kite request a minute on expiry days, inside the same lock, 1.1 s after the main one (never two requests in one second). Dry run: 7 requests a minute with the dashboard open (was 6), 2 a minute with only the recorder; longest URL 1,880 characters on the NIFTY + BANK NIFTY day (limit 2,000); contract lists now cached packed (31.6 KB for two indices' today + next expiries, under the 100 KB cache limit).
- **No gaps when nobody watches**: new `expiry-tape.yml` calls the relay once a minute from 09:05 to 15:46 IST on expiry days (two runs, 09:08 and 12:33, because a job may run only 6 hours), exits at once on other days, makes no Kite call of its own, and after the close saves the whole day per index to the private repository (`state/expiry/<date>_<IDX>.json`, ~75 KB). The relay keeps minute rows only 6 hours; these files are what a later test of "which signal actually predicted the close" needs.
- **Learning**: a fifth weight v on the next expiry's wall midpoint (starts at 0, spread 0.3), learned like Europe and US: it counts only once past expiries show it helps. Old readings carry no information on it. Dry run after two expiries: v 0.01.
- **Dashboard** (Expiry meter): an "Option sellers' walls" panel (today's expiry beside the next: walls with size and change, other walls, max pain, PCR, OI change, most writing and closing); "What sellers pay at settlement" (here vs max pain, cost of one step each way, rupees per step past each wall); charts of the walls and max pain through the day and of wall size through the day (dashed = next expiry); open interest by strike for both expiries behind a tap. Only new minute rows are sent every 10 s (4 KB instead of ~50 KB). Checked at 1366 px and 375 px, one and two expiring indices, charts drawn.
- **Phone** (F&O tab, cache v29): wall OI change, sellers' payout here and at max pain, extra per step, next expiry's walls and max pain.
- **Checks**: payout and max pain against a hand calculation; a simulated full NIFTY day (every 10 s, 09:05-15:50: 376 minute rows, close recorded, archive built), SENSEX day with only the recorder, NIFTY + BANK NIFTY day, contract lists failing (name fallback, no next-expiry request), non-expiry day (no Kite call; recorder exits after one relay call). Not yet seen on a live expiry: first run SENSEX Thu 15 Oct 2026.
- **Limits, stated plainly**: OI is two-sided and many sellers are hedged, so the payout figures are pressure, not a rule; walls move and break on news days, which is exactly what the record now shows. Strikes outside ±3% of spot are not read (Kite URL budget). If Kite is logged in after 09:05, the baseline is that later reading and the page says "since HH:MM".

### Expiry meter for NIFTY, SENSEX and BANK NIFTY, adapting by itself (built after the close)
Owner: the same meter for BANK NIFTY and SENSEX, weekly and monthly; the screen must adapt to the day (Tuesday, Thursday, month end with two expiries) without any switching.
- **Which expiries exist** (Kite's contract lists, checked 13 Oct 2026): NIFTY weekly (Tue; Mon 19 Oct and Mon 9 Nov 2026 for holidays) and monthly (last Tue); SENSEX weekly (Thu) and monthly (last Thu); BANK NIFTY monthly only (last Tue) -- the 2024 rule allows one weekly index per exchange.
- **One engine** (`relay/Expiry.gs`): a settings row per index (exchange NFO/BFO, spot, strike step 50/100); contract lists from Kite's public NFO and BFO files, read once a day per exchange (a failed download remembered 10 minutes, never cached as empty); holiday moves followed automatically. Name fallback per index if a list fails.
- **Still one Kite request** (`relay/Market.gs`): indices and watchlist first, then today's options for every expiring index, nearest strike first, taken in turn per index until the URL budget is used. Dry run: Tue 27 Oct (NIFTY + BANK NIFTY) = 1 request of 1,894 characters with a 60-stock watchlist (2 on a day's first call, to learn the spots).
- **Learning per index**: `EXPD_<IDX>_<date>`, `EXP_CLOSES_<IDX>`, own weights; this morning's NIFTY readings moved to the NIFTY names automatically.
- **Learning fixed before the first real expiry counted**: the dry run showed one expiry with 2 readings swinging k from 0.30 to -1.64 (the close differs from a reading mostly by the market's later move, which the old fit read as signal). Now a Bayesian ridge: each reading carries its real noise (0.4% of the level), each expiry counts once, each weight has a start value and spread, and weights stay within bounds. Check: one expiry moves k 0.30 -> 0.28; 12 synthetic expiries with a true k of 0.60 give 0.58 (other weights stay near 0).
- **Dashboard** (Analysis -> Expiry meter): opens on whatever expires today; on a double day each index gets its own meter, stacked; other days show the next expiry per index and every index's track record. Gauge end labels no longer cut off; a chart-library failure no longer shows as "could not reach the relay".
- **Phone and live job**: `expiry.json` now has one item per expiring index (`items`); the phone shows one block each. The live job prints each index's latest track record (`TRACK` notice).
- **Dry runs**: Tue 13 Oct NIFTY, Wed 14 Oct none (next: NIFTY Mon 19 Oct, SENSEX Thu 15 Oct, BANK NIFTY Tue 27 Oct), Thu 15 Oct SENSEX, Mon 19 Oct NIFTY, Tue 27 Oct NIFTY + BANK NIFTY, Thu 29 Oct SENSEX monthly, lists failing on 27 Oct (both found by name) and 28 Oct (correctly none); close recorded after 15:45. Page rendered at 1366 px and 375 px. First live run: SENSEX, Thu 15 Oct 2026.

### Kite / BharatStock call audit (7 reviewers incl. a completeness critic) and first fixes
- **Findings**: the live relay is at its floor (1 Kite request per 10 s). The daily GitHub jobs are the real Kite risk: `rg/market_data.py` sends ~100-150 quote calls back to back per run (2-4 a second against Kite's 1), so refusals quietly drop stocks from screens; `hub/fno.py` and `hub/expiry_theta.py` also send unpaced calls; instrument lists are downloaded more than once per job. BharatStock daily use is fine (relay ~20 of 1,000; the library's `needs()` budget holds); the only way to blow the 9,000 is a manual multibagger or back-test run, which no budget counts.
- **Fixed now (relay Version 59, phone v27)**:
  - Licence: a chart built from BharatStock prices was cached for 5 minutes; it is no longer cached at all.
  - Bad-day thrash: a failed NFO contract list or NSE token list is remembered 10 minutes (it was downloaded again on every 10-second build); a failed Kite snapshot is remembered 30 seconds (the public quote URL could otherwise retry Kite on every call); a snapshot request that waits past the lock serves the last good snapshot instead of fetching again.
  - Overseas: a market counts only when its last price is from today (before Europe opens, Yahoo's "today" is yesterday's session, already in NIFTY's open); a missing reading is stored as unknown, not as a flat market. The meter marks such markets "not open today yet".
  - Phone: no quote polling while the app is hidden, and every 5 minutes outside market hours (it polled every 60 s round the clock).
- **Scheduled for tonight** (with the multi-index meter): batch and pace the daily jobs' Kite calls (one quote for all spots, chains in 500-contract calls a second apart, one download per instrument list per job), one quote for the theta job's spot and legs, de-duplicated `fno.py` chains; budget the manual BharatStock runs against the shared cap and count the relay's own BharatStock calls.

### Expiry meter: fixes from an independent review (12 reviewers, each finding checked by a sceptic)
6 findings confirmed against the live code (others were rejected, mostly as already fixed):
- **Walls**: the ATM strike now counts on both sides. With strict above/below spot, a pinned strike flipped from call wall to put wall as spot crossed it, and the expected close could jump up to ~100 points on a 3-point move.
- **Close recording**: done as soon as the NIFTY level is known after 15:45, no longer only when the whole option chain also arrived.
- **Name fallback**: monthly contract names only on the month's last Tuesday (they made the Monday before look like an expiry day, with fake readings and a fake close).
- **Page**: errors are checked before "no expiry" (a missing Kite login no longer reads as "no expiry today" and stops the polling); a reading older than 30 s, or a failed call, shows "Stale · last good reading HH:MM IST" instead of "Live"; after 15:45 it says "After the close"; background data loads no longer restart the meter; the track record scrolls inside its panel on a phone.
- **Learning** (unverified finding, accepted on inspection): each expiry counts once whatever its number of readings, and the prior is worth 5 expiries (before: 20 readings, so one fully watched day outweighed it).

### Overseas markets in the expiry meter and the strip
Owner: does the meter consider overseas markets? Europe is open during Indian hours and moves India; so does the US.
- **Before**: no -- the meter used only NIFTY's option chain (which already prices overseas moves made so far, but nothing explicit).
- **Source**: one free Yahoo Finance request (`v8/finance/spark`) for DAX, FTSE 100, Euro Stoxx 50, CAC 40 and S&P 500, Nasdaq 100 and Dow futures, cached 60 s (`overseasSnapshot_`, `Market.gs`). Checked from GitHub: all seven answered in one call (13:58 IST: DAX +0.52%, FTSE +0.73%, S&P fut -0.03%, Nasdaq fut -0.56%). No Kite or BharatStock use.
- **Model**: expected close gains + e × F × Europe move % + u × F × US futures move %; e and u start at 0 and are learned with k and m (4-weight ridge fit; each reading now stores the Europe and US averages). They count only once past expiries show they help, so today's expected close is unchanged by them.
- **Shown**: an Overseas markets panel on the meter (each market, the Europe and US averages); DAX, FTSE 100, S&P 500 and Nasdaq futures on the dashboard strip.

### One Kite request for the live platform (`relay/Market.gs`)
Owner: "one Kite request should be used for multiple data points; never multiple calls for multiple data points" -- across the whole platform.
- **`marketSnapshot_()`**: one Kite quote request per 10 seconds, shared by every caller through the script cache, with a script lock so simultaneous callers wait for it instead of each calling Kite. It carries NIFTY 50, NIFTY BANK, SENSEX, INDIA VIX, front-month gold and crude, USD/INR and, on a NIFTY expiry day, today's NIFTY options within 3% of spot. Only last price, previous close and open interest are kept.
- **Readers**: `quoteData_` (dashboard strip, phone `mode=quote`, the live job's relay check) and `expiryNow_` (expiry meter) no longer call Kite themselves. Dry run: meter, quotes, meter, quotes in a row = 1 Kite request, same timestamp on both.
- **Folded in the same day**:
  - The watchlist rides in the snapshot: move emails (`watchCheck_`), the watchlist's returns and price-at-starring (`kiteLtp_`) read it. Only a company being starred that is not yet in it costs one small call.
  - The snapshot asks for options and watchlist stocks by Kite's numeric instrument token (accepted alongside names; probed on GitHub 13 Oct 2026). The request URL shrank from about 1,680 to 790 characters, so indices, today's options and a 60-company watchlist still fit one request.
  - The GitHub live job no longer logs in to Kite: `hub/live.py` writes live.json from the relay's `mode=quote`, and `hub/expiry_day.py` writes the phone's expiry.json from the relay's expiry reading (`mode=expiry_close`, which also records the meter's reading). Its three relay calls run back to back and share one snapshot.
  - Dry run: meter, quotes, watchlist prices and the move check = 1 Kite request.
- **Phone**: the expiry panel also shows the meter's expected close. Cache `market-hub-v26`.
- **Not changed** (separate by nature, all on demand or daily): the login itself, Kite's public contract lists (cached a day), Kite candle history for a chart you open, BharatStock figures for a stock report you open, and the daily batch jobs. A platform-wide inventory of every Kite and BharatStock call is being compiled.

### Dashboard market strip; call budget for the 10-second pages
Owner: current market levels were not visible on the dashboard; and none of this may exhaust the Kite, BharatStock or other limits.
- **Market strip** (every dashboard page, under the header): NIFTY, BANK NIFTY, SENSEX, VIX, and gold, crude, USD/INR when Kite has them, with change %, and "Live · HH:MM IST" or "Last quote · HH:MM IST · Day d Mon yyyy". Relay `adminQuotes` = the phone's quote call (`quoteData_`, `Code.gs`; the phone's `mode=quote` answer is unchanged). Wraps onto extra lines on a phone (checked at 1366 px and 375 px).
- **Budget** (worst case: one or more dashboards open on the expiry meter all session, 09:00-15:45 IST):
  - Kite: at most 1 quote request per 10 s for the strip (shared 10-second cache with the phone) and 1 per 10 s for the meter (its contracts now fit one request: range 3% of spot; a split request would go one per second with one retry on "too many requests"). About 0.2 requests a second against Kite's 1 a second; Kite has no daily cap on quotes.
  - Google Apps Script (consumer quotas): about 4,900 fetches against 20,000 a day; property reads cut by caching the session check (60 s), the model and track record (1 h, cleared when a close is recorded) and the sampling clock (cache, not a property).
  - Outside market hours the strip refreshes every 5 minutes and the meter every minute; hidden tabs make no calls.
  - BharatStock: none of today's features call it (the 9,000-a-day budget is untouched). GitHub Actions: public repo, no minute charge.

### Dashboard: NIFTY expiry meter that learns from each close
Owner: a meter on the dashboard's Analysis section showing the current expected close, refreshing every 10 seconds, with a graph of how it moves through the day; it should correct itself from how each expiry actually closed.
- **Relay `Expiry.gs`** (`adminExpiry`, cached 10 s): one Kite quote call for spot and today's NIFTY options within 4% (contract list from Kite's public instrument file, cached for the day). Expected close = forward + k × (max pain − forward) + m × (wall midpoint − forward); forward = ATM strike + call − put (put-call parity: the market's own expected settlement). Range = expected close ± ATM straddle (about 2 in 3).
- **Learning**: a reading at least every 5 minutes (09:15-15:30) is kept per expiry (script property `EXPD_<date>`); after 15:45 IST the close is recorded (`EXP_CLOSES`, last 30 expiries). k and m (start 0.30 / 0.20) are re-fitted from all readings against the closes by least squares, held towards the starting values while there are few expiries (prior worth 20 readings). `live.yml` calls `mode=expiry_close` every run, so readings and the close are recorded even when nobody has the meter open.
- **Dashboard** (Analysis → Expiry meter): big expected-close figure, a semicircle gauge (range, put wall, call wall, max pain, spot, needle at the expected close), a line chart of expected close vs spot vs max pain through the day, forward / max pain / PCR / walls, and a track record table (expected close at 10:00, 12:00, 14:00, 15:00 vs the close, with the error). On other days it shows the next expiry and the track record.
- **Checked**: `node relay/check.js` exit 0; a dry run with a simulated chain (walls at 22,500 / 22,600) gave expected close 22,528, range 22,440-22,616; after one simulated expiry closing at max pain, k and m moved from 0.30 / 0.20 to 0.36 / 0.26 as intended; the close was recorded after 15:45 and the accuracy table filled.
- **Same-day fix (Version 51 → 52)**: the first live view said "No NIFTY expiry today. Next expiry: –" on an expiry day. Kite's list itself was fine (checked from GitHub: 216 NIFTY contracts expiring 2026-10-13, next 2026-10-19), so the relay's download came back unreadable and the empty result was cached for 6 hours. Now the list is fetched with the Kite login, a gzip body is unpacked, an empty list is never cached (new cache key), and if the list still fails the meter builds today's contract names itself (`NIFTY26O13<strike>CE/PE`; monthly `NIFTY26OCT…` only in the month's last week) and asks Kite for those. Dry-run with the list and with the list failing: same reading (22,528).
- **Second same-day fix (Version 53)**: the page then said "Limit Exceeded: URLFetch URL length": one Kite quote URL listing ~80 contracts is longer than Apps Script's ~2,000-character limit. The request is now split into URLs under 1,900 characters sent together (`UrlFetchApp.fetchAll`; 2 requests for today's chain). Dry-run with a 2,000-character check: passes on both the list and the name-fallback paths.
- **Scored against 25 bp** (owner's target): each track-record cell shows the error in basis points (green within 25 bp) and the panel counts how many expiries landed within 25 bp at 10:00, 12:00, 14:00 and 15:00.
- **Limits**: it cannot be accurate to the point; with few expiries the weights barely move by design. Readings before today's deploy (about 14:00 IST) are not in today's history.

### NIFTY expiry-day read (first version)
Owner, on expiry day: what will today's close be? Nothing on the dashboard read today's expiring chain live.
- **`hub/expiry_day.py`**, run by `live.yml` on NIFTY expiry days (no-op otherwise): from Kite quotes of today's options within 4% of spot: call wall and put wall (top 3 OI strikes above / below spot), max pain, ATM straddle and the range it implies to the close, PCR near spot and overall, the highest-OI strike near spot, and a likely range (straddle range cut by the walls). Writes `docs/data/expiry.json`; prints a one-line summary as a run notice. `docs/data/expiry.json` is public like `live.json` (exchange OI data, nothing personal).
- **Phone** (F&O tab, top, only on expiry day): "NIFTY expiry today · As of HH:MM IST" with likely close range, the market's expected range, max pain, heaviest strike, call and put walls with OI in lakh, PCR, and OI bars by strike behind a tap; refreshes with the live quotes. Checked at 375 px with the 13:19 IST numbers. Cache `market-hub-v25`.
- **What it is not**: a prediction of the close. The straddle is the market's own one-standard-deviation estimate; walls and max pain are where price often sticks on expiry, not where it must end. No track record yet: start recording it against actual closes.

### Kite login day starts at 07:35 IST, not 06:00 (corrects this morning's fix)
Owner: why does the Kite login keep needing to be redone?
- **Evidence** (relay-started daily runs give the login time; live-quote runs show when Kite refused it): logins at 06:03 IST on Sat 10 Oct and Tue 13 Oct 2026 worked at first (the 06:03 daily run succeeded), then every live-quote run from 08:34 failed with Kite refusing the token, until a new login at 11:38. The login at 09:21 on Mon 12 Oct worked all day.
- **Cause**: Kite clears all access tokens each morning some time up to about 07:30 IST; Zerodha's staff advise logging in after 07:35. A 06:03 login is inside that window, so it dies within hours while the relay still dates it "today". The 06:00 cut-off written earlier today was too early; it would not have caught the 06:03 logins.
- **Fix** (`kiteDayIst_`, `relay/Code.gs`): the Kite day now starts at 07:35 IST. A login before 07:35 counts for the day before, so from 07:35 the phone and dashboard show "No Kite login yet today · tap to log in" instead of a dead login looking fine; the relay's login page says so at the time. Boundaries tested: 06:03 and 07:34 give 2026-10-12; 07:35, 09:21 and 23:59 give 2026-10-13. `node relay/check.js` exit 0.
- **Still needed every day**: one login after 07:35 IST. That is Kite's rule (the exchange requires a manual login daily); it cannot be automated away.

### Phone: the Kite login warning stays on screen
Owner: an amber warning flashed on opening the app and vanished too fast to read.
- **Cause** (`liveTick`, `docs/index.html`): when the relay said the Kite login was replaced or missing, the app showed the amber "tap to log in" line, then fell back to the last saved quotes and overwrote the line with their time in the same call. The forecast label could overwrite it too.
- **Fix**: the warning (amber text and amber dot, tap opens the Kite login) stays until a good quote arrives; the fallback quotes still fill the screen. Cache `market-hub-v24`.
- **Checked** at 375 px with a faked relay answer: "Kite login was replaced · tap to log in again" still showing after 4 s; with no warning the line reads "Last quote · 17:33 IST · Mon 12 Oct 2026" as before.

### Relay deploys from GitHub (live: Version 48)
Owner: wants Claude to do most of the work, including relay deploys, which until now needed `clasp` on the laptop.
- **`relay-deploy.yml`**: on a push that changes `relay/*.gs` or `relay/AdminPage.html` (or by hand), waits for the owner's approval (environment `relay`), signs `clasp` 2.4.2 (the laptop's version) in from the environment secret `CLASPRC_JSON`, refuses any Google account but ramghatagedb1101@gmail.com, runs the unchanged strict script `relay/tools/deploy_relay.sh`, checks the live relay (`mode=check`), and records the deployed commit in `.github/relay-deployed` (starts at 244af4a, Version 47).
- **Why this way**: Google's Apps Script API does not accept service accounts, and a narrow-scope OAuth client of our own would need signing in again every 7 days while in Google's testing mode. The trade-off: the secret can change any Apps Script project of that account; it lives only in the approval-gated environment.
- **First run (Tue 13 Oct 2026) failed** at the project-folder step, before any change to the relay: the job used clasp 3.4.1 while the sign-in file comes from the laptop's clasp 2.4.x, and the step hid clasp's output. Now pinned to 2.4.2, and clasp's output is shown. Second run: clasp 2.4.2 said "Could not read API credentials": the secret is not in the shape clasp 2 reads. The sign-in step now accepts either clasp's file format (and a stray BOM or line break from the clipboard), converts it, and prints only which shape it found. Tested with clasp 2.4.2 on dummy files of both shapes: both now reach Google.
- **No approval step** (owner, Tue 13 Oct 2026: "can't keep approving every time"): deploys run on every relay push to `main`. Safeguards left: only `main`, only ramghatagedb1101@gmail.com, the strict script's checks, and GitHub two-factor sign-in on the owner's account.
- **Laptop and cloud stay in step**: `deploy_relay.sh` now writes the commit it deployed to `.github/relay-deployed` (the laptop session commits it), so a GitHub deploy after a laptop deploy, or the reverse, starts from the right commit.
- **First successful deploy** (Tue 13 Oct 2026, run 38353884709): Version 48 from commit 166cd18 on both deployments; account check, every strict-script check and the live `mode=check` passed. Earlier failures, all before any change to the relay: clasp 3 against a clasp 2 sign-in file, then a secret that held 74 characters instead of the file (re-copied from Notepad).
- **Setup**: the owner's one-time setup (`relay/README.md`, "Deploying from GitHub"). Its first run deploys the 06:00 fix below.

### Kite login: dated by Kite's 06:00 IST cut-off, not midnight (relay; live in Version 48)
Owner: live quotes failed with "Incorrect `api_key` or `access_token`" although the token had been renewed earlier today.
- **Finding:** every relay check treated a token as valid if `KITE_TOKEN_DATE` equalled today's IST calendar date. Kite ends every access token at about 06:00 IST, not at midnight. A login between 00:00 and 06:00 was dated "today" and looked valid all day while Kite refused it. A daytime login was treated as gone at midnight although Kite honours it until 06:00. The deployment's "Execute as" setting was ruled out: every Kite value is a script property, shared by all users. Not proven to be today's cause: if no login happened before 06:00, the other cause is a second login with the same Kite app (see the `KiteWatch.gs` email).
- **Fix:** `kiteDayIst_()` (`relay/Code.gs`) gives the IST date 6 hours earlier, so 00:00-05:59 counts as the previous Kite day. It is used for saving the token, the token hand-out to the GitHub jobs (`mode=token`), the setup check (`mode=check`, which now also shows `kite_day`), live quotes, the research charts (`Research.gs`) and the login alarm (`KiteWatch.gs`). A login before 06:00 now says on the relay page that it stops working at about 06:00.
- **Check:** `node relay/check.js` exit 0. Boundaries tested: 00:30 and 05:59 on Tue 13 Oct 2026 give 2026-10-12; 06:00, 09:15 and 23:59 give 2026-10-13. Tokens already saved after 06:00 today keep working (same date).
- **Deploy:** Version 48 (commit 166cd18), by `relay-deploy.yml`. Previous: Version 47 (commit 244af4a).

### Project guide
- **`CLAUDE.md`**: a project guide any Claude session (local or cloud) loads automatically -- accounts, where code and data live, data sources and budgets, how to push and deploy, and the owner's preferences. Relay last deployed at Version 47 (commit 244af4a).

## 2026-10-12

### BSE as a third results source
Owner approved covering the ~280 companies that file no results data at NSE.
- **Access**: BSE's firewall answers only connections that look like a browser -- plain requests and curl get "Access Denied" from GitHub's servers and from home alike. `curl_cffi` (Chrome impersonation, added to requirements) gets through from both.
- **`hub/bse.py`**: `codes()` matches NSE symbols to BSE scrip codes through ISINs (NSE's equity list against BSE's `ListofScripData`; 2,492 matched); `results()` reads a company's results snapshot (`TabResults_PAR`): latest quarter, previous quarter and last full year -- revenue, net profit, EPS, operating and net margin. Checked: Titan's June 2026 quarter reads Rs 18,101 cr revenue / Rs 1,699 cr profit at BSE, the same as its NSE filing; Abbott India (nothing at NSE) reads Rs 1,813.68 cr / Rs 428.52 cr.
- **Check** (`verify_bse`, `hub/nse_results.py`): with no NSE results XBRL, BSE's latest quarter is used -- margin against BharatStock's when both have that quarter (within 2 points = match), "Figures from BSE results" when BharatStock has none, "BharatStock behind" when it lags. BSE's snapshot has no year-ago quarter, so it cannot rebuild growth.
- Labels on the phone, the dashboard (data freshness, badges), the Shortlist note and the weekly health email.
- **Same-day correction:** the first BSE run reported 88 margin "disagreements" against 98 matches, with a median gap of 11 points in both directions. Cause: BSE's snapshot is standalone only (Titan: Rs 18,101 cr standalone, consolidated Rs 21,356 cr; no parameter returns consolidated), while BharatStock uses consolidated results whenever a company files them. A gap now counts as a disagreement only when BharatStock's figure is also standalone; otherwise it is "basis_differs" (not comparable, BharatStock's figure kept). The library now records the basis of BharatStock's figures (`_basis`), filled in at each company's next results refresh.

### Results check: margin check without a year-ago filing; NSE figures where BharatStock has none
Owner: finish the 227 "not checked yet" and find an alternative for the 342 "couldn't be checked".
- **Findings** (three diagnostics run on GitHub, `diag.yml`, since NSE refuses this machine): the 228 "not checked yet" had no BharatStock results at all, so there was nothing to compare and they had no growth figures either (e.g. AASTHA, ADVAIT, AARNAV -- all of which do file at NSE). Of the 342: 88 lacked a year-ago filing in NSE's integrated format, and a quarter's XBRL holds only that quarter and the year to date (no comparison column); the 32 "bank or insurer format" were not banks but loss-making or small companies (growth from a loss is undefined; some file total "Income" instead of revenue); 222 file no results XBRL at NSE at all (e.g. Abbott India, ADDIND -- likely BSE only). NSE's older results APIs (results comparison, financial-results list) stopped at the December 2024 quarter, so they cannot fill the gap.
- **Level check** (`verify`, `hub/nse_results.py`): when growth cannot be compared, this quarter's net margin from the filing is checked against BharatStock's (within 2 points = match; a disagreement uses the NSE margin).
- **NSE-only figures**: when BharatStock has no results, revenue / profit growth (when a year-ago filing exists) and net margin come from the company's own filing ("Figures from NSE filing" on the phone and dashboard).
- **"Income"** is read as revenue when a company files no revenue-from-operations figure.
- Clearer reasons for what still cannot be checked: no results XBRL at NSE (may report only to BSE), or no revenue in the quarter.
- Every company that was not a match is re-checked once (`VERIFY_VERSION`); NSE only, no BharatStock requests.

### AI summaries say what the call was and what happened in it; every phone date shows its year
Owner: IOLCP's summary "doesn't talk about what actually happened in the earnings call"; dates showed day and month only.
- **Finding:** the document summarised was IOLCP's business-update call of 17 Sep 2026 (capex plan), not its quarterly earnings call -- the latest transcript filed -- and nothing said so. The summary also had no place for the quarter's numbers or the Q&A.
- **New summary parts** (`SCHEMA`, `hub/summaries.py`): what the document is and the period it covers; the period's reported results with their changes; what changed from before; the analysts' main questions with management's answers ("No direct answer" where avoided); plus the existing summary, key points, guidance, risks, numbers and what to watch next quarter. The phone shows them in that order, the Q&A as its own tap-to-open part, and flags a call that was not the quarterly earnings call. Asking for a summary again redoes one written in the old format.
- **Both summaries on the phone**: "AI summary · latest call" and "AI summary · annual report" are separate sections (before, a company with a call summary never showed its annual-report summary). Checked on IOLCP's new summaries: the call is labelled a business update with 6 analyst questions and answers; the FY26 annual report gives revenue +11.5% to Rs 2,319 cr, PAT +36.2% to Rs 137.6 cr, segment figures and what changed.
- **Dates with the year** everywhere on the phone (documents, corporate actions, news, fund portfolios, closes, digest), e.g. "Thu 17 Sep 2026"; the digest's move and ex-date lines too.

### AI summaries: retry when Gemini is busy; the phone shows a run's progress and failures
Owner: IOLCP's "Summarise latest with AI" said 1-3 minutes, but reopening kept showing "No AI summary yet".
- **Cause 1:** the free Gemini model answered 503 "high demand" and dropped a connection; the code fell back to the lighter model only on the daily rate limit and never retried, so the documents failed (the 21:40 run, PGIL). Now a rate limit, an overload or a dropped connection gets the same model again after 20 s, then the lighter model twice (`ask_gemini`, `hub/summaries.py`).
- **Cause 2:** the phone ignored the run's state, so a running or failed summary looked like nothing happened. The AI section now says "Summary run started at HH:MM IST..." with a **Check again** button (re-reads only the documents), or "Last attempt at HH:MM did not finish: Google's free AI service was busy" with **Try again**. Its closed line reads "Summary being written…" while a run is going.
- **Timing:** a run takes minutes per document (8 minutes for one company today); the message now says about 3-5 minutes for a transcript and up to 10 for an annual report (phone and dashboard).

### Phone: search any company; full company page in sections
Owner: the phone could open a company only from the Shortlist, the digest or the watchlist, with a few figures; everything should be reachable, arranged for the small screen with drill-down.
- **Search** (magnifier next to Settings): all 2,573 library companies by symbol or name (symbol matches first, then name words), recently opened companies when the box is empty. The list (with the measure catalogue) comes from the relay (`app_names`, `relay/Company.gs`) and is kept on the phone for a day.
- **Company page**: a summary card that is always visible (price and day change, industry, market value, P/E, distance from the 52-week high, Shortlist / watchlist / NSE-check / data-check / upcoming ex-date tags, checks passed) and sections that open on tap, each with a one-line summary so the closed page still reads as an overview:
  Price (open by default) · Why it's on the list (when listed) · Key figures (every library measure by group, "passes x of y", each with its value, the rule it is judged on and ✓ / ✗ / not testable) · Ownership (pledge, shareholding by quarter from NSE, and Mutual funds holding it) · Results (40 quarters and 10 years: revenue, profit, margin, EPS) · AI summary (with guidance, risks and numbers) · Documents (all filings) · News · Corporate actions · Data checks (NSE cross-check, flags, latest results, data completeness).
- **BharatStock requests only on demand**: Results (2 requests, with News) and Mutual funds (1 request) load when their section is opened; the rest comes from the library (`app_profile`, from library_compact.json) and costs none.
- Measure labels, groups and formats are read by the relay from the dashboard's own definitions, so phone and dashboard always describe a measure the same way.

### Mutual funds holding it (stock report); stricter discovery alert
Owner fact-checked the first Sunday discovery email (SESHAPAPER, SOUTHWEST, TIMETECHNO) and asked to see which funds hold a stock.
- **Fact check**: scheme counts were right for the two Tier 1 names (1 scheme; public trackers show 0% fund ownership), overstated for Time Technoplast (18 here vs 12 schemes on Trendlyne). The alert's logic was the real problem: Time Technoplast was sent as "watch" with funds owning 13.5% of it; Seshasayee Paper as "pounce" with profit up in only 2 of 8 quarters and Rs 1.5 cr traded a day.
- **Discovery alert** (`hub/alerts.py`) now also needs: domestic institutions owning under 5% (NSE shareholding; funds are part of it), Rs 2 cr+ traded a day, profit up in 5+ of the last 8 quarters, 70%+ of checks passed (was 60%) and 3+ of the 4 multi-bagger gates. None of the three original names would pass. The email says "worth a look" (no "pounce") and shows the ownership, profit and turnover figures.
- **Mutual funds holding it** (`relay/Funds.gs`, `adminFunds`; stock report): each scheme with shares held, % of the company (BharatStock's figure when given, else shares / shares outstanding from market value and the latest close), last month's change (new / added / cut), % of the scheme and the portfolio date. Live from BharatStock when the report opens, never stored (licence); one request per report. BharatStock gives no first-purchase date, so "new" means first seen in the latest monthly portfolio. The endpoint's field names were never logged, so the panel lists the fields returned when a column comes back empty.

### Compounders fixed: 10-year record required, ROE only where reported; digest gives the reason for each change
Found while adding reasons to the digest (owner: the list name under each change added nothing). The first catch-up run on the long-term rules replaced 7 of 8 compounders, and the new list held PNB, YES Bank and Vedanta.
- **Cause 1: the ROE rule could almost never be tested.** BharatStock reports shareholders' equity for very few companies: 5-year average ROE exists for 30 of 2,573 (current ROE for 91). A missing figure counted as a fail, so HAL, CAMS, Glaxo, Caplin Point and National Aluminium left for a number that was never computed. The rule now counts only where ROE is reported.
- **Cause 2: uneven rules during the switch.** Only 1,195 companies have their 10-year record so far. They were judged on the long-term rules while the rest fell back to the easier 8-quarter rules, and all 8 new compounders came from the second group. A company now qualifies only once its 10-year record is loaded (`compounder_rules` in `hub/shortlist.py`; the same on the dashboard), and the rest load with each company's annual refresh.
- **On today's data**: 68 companies pass all eight rules (e.g. Bajaj Finance, Adani Ports, HAL, NTPC, DMart, Eicher, Pidilite, Polycab, Persistent), 110 miss one.
- **Digest reasons** (`hub/digest.py`, shown under each change on the phone instead of "Compounders"/"Emerging"):
  - big move: stock-specific or with its industry, against NIFTY and the industry's median move that day; volume against its 20-day average; any announcement filed that day or the day before (every announcement subject from the run's existing market-wide request, `documents.new_filings(..., subjects)`), or "no company announcement";
  - left a list: the real cause -- a rule it fails, excluded (with the reason), still qualifies but overtaken (by whom), the two-per-industry limit, or not judged until its 10-year record loads;
  - joined: the Shortlist's first reason; a move between the two lists is one line ("Moved from Compounders to Emerging") instead of a "left" and a "joined";
  - routine compliance filings (Reg 74(5) certificates, newspaper notices, trading-window closures and similar) never count as the reason for a move; a compounder that joins is described by its record ("Profitable in 100% of the last 10 years; profit +19% a year over 5 years");
  - results filed: revenue and profit growth from the NSE filing once read; documents: the AI summary's headline; ex-dates: what the date means.

### Phone: index cards show the last close outside the target session; clearer digest header
Owner feedback on a weekend screenshot: "Pending close" and "after the 15:30 IST close" read as if a close was due that day.
- **Index forecast cards** (Home): until the forecast's target session, the badge and row show the last close ("Close · Fri 9 Oct" with its value). On the target day before the close they say "Closes 15:30 IST" / "today, after 15:30 IST"; after settling, "In band" or "Out of band" with the actual close, as before.
- **No duplicate rows** (owner, same day): outside market hours the first row is labelled with the close date ("Close · Fri 9 Oct") and the separate close row is dropped; the badge names the next session ("Next session · Mon 12 Oct"); "Next session est." appears only when it is a later day than the card's estimate, with its date.
- **What changed for your stocks, compacted** (owner: no long list on the landing page; the "+9 more" line led nowhere): moved below the index cards; one line of counts by type and the 3 most important items (watchlist first, then list changes, filings, big moves, ex-dates); "See all N" opens the full list grouped by type on its own screen, and Back from a company returns to that list.
- **Today box** renamed "What changed for your stocks", with "Shortlist and watchlist · As of HH:MM IST · Day d Mon" underneath.
- Service-worker cache bumped to v12 so phones pick up the change.

### Chart indicators; email alerts for the daily digest and watchlist moves
Owner approved two quick wins from the improvement list. Telegram was built first and dropped the same hour (owner: "I dont use telegram"); the alerts go to Gmail instead, which already reaches the phone.
- **Chart indicators** (dashboard stock report, `drawPriceChart`): one lower panel at a time -- Volume, RSI (14, Wilder; 70/30 lines) or MACD (12, 26, 9 with histogram) -- plus Bollinger bands (20, 2) and 52-week high/low lines as overlays. Computed in the page from the same candles (Kite, NSE closes or BharatStock), so nothing new is fetched. The hover legend shows the RSI or MACD reading. Checked against the textbook Wilder RSI example (70.46 vs 70.53 published, the difference is the published rounding).
- **Daily digest email** (relay `Alerts.gs`, `sendDigest_`): the first library run of the day posts the phone's Today digest to the relay (`mode=digest`), which emails it once a day: Shortlist changes, filings, 4%+ moves, coming ex-dates, for the Shortlist and the watchlist only. Nothing new = no email.
- **Watchlist move emails** (`watchCheck_`, `mode=watch_check`, called by the live-quotes job every 5 minutes in market hours): a starred company 4%+ up or down since yesterday's close (Kite OHLC quote), once a day per company, again at 8%; several in one check share one email.
- **Switches**: dashboard Overview, "Email alerts" panel (script properties `ALERT_DIGEST`, `ALERT_MOVES`; default on). Kite login, discovery and weekly-health emails are unchanged and always on.

### Long-term record: "proven compounders" now judged on years, not 8 quarters
- **New measures from each company's annual results** (`longterm_values` in `hub/library.py`, computed in the annual stage -- the full annual history is already fetched, so no extra BharatStock calls; only derived figures are stored): 5-year revenue, profit and EPS growth a year; 10-year profit growth; share of the last 10 years with a profit and with positive operating cash flow; operating cash over profit across 5 years; average and lowest ROE over 5 years; years of history. Growth rates need a positive start and end, otherwise they are gaps. 9 new library parameters with rules (e.g. profit growth 12%+ a year over 5 years, average ROE 15%+), shown in a new "Long-term record" group on the stock report, and usable in the Screener and Scatter explorer.
- **Proven compounders redefined** (dashboard and the batch's Shortlist, same rules): profitable in 90%+ of the last 10 years; profit growth 12%+ a year over 5 years; average ROE 15%+ over 5 years; operating cash 0.8x+ profit over 5 years (does not apply to banks and financials, whose cash flow is not comparable); still delivering -- profit up in 5+ of the last 8 quarters; 30+ fund schemes; pledge at most 5%; market cap Rs 5,000 cr+. Was: the last 8 quarters, latest net margin, latest year's cash, plus the same ownership and size gates.
- **Transition**: companies without long-term figures yet are judged on the earlier rules until their next annual refresh -- tomorrow's catch-up refreshes every company's annual results, so the long-term rules take over then. The compounder page says how many are still on the earlier rules. On 10 Oct data the screen gives 101 (one more than before: a financial company no longer failed on the cash rule).
- **Factor scores**: Quality gains 5-year ROE (average and lowest), profitable years and 5-year cash conversion; Growth gains the 5-year growth rates. They add evidence without raising the minimum number of inputs a factor needs. Shortlist reasons can cite them ("Profit grew 18.0% a year over 5 years").

### Results checked against each company's own NSE filing; data-health checks; weekly health email
Owner approved the first group of zero-cost improvements (data reliability scored 3/5, the weakest).
- **NSE cross-check** (`hub/nse_results.py`): after every new quarter, a free stage rebuilds year-on-year revenue, profit and EPS growth from the company's own machine-readable filing at NSE (SEBI integrated filing XBRL: latest quarter and the same quarter a year earlier, consolidated when filed) and compares it with BharatStock's. Bank, NBFC and insurer formats handled (profit compared; "revenue" differs for lenders). **Disagreement** -> NSE figures used, company flagged. **BharatStock behind** (NSE has a newer quarter) -> growth and net margin from the NSE filing, with a note.
- **Findings from the first 266 companies (dry run, 10 Oct):** 155 match exactly, **0 disagree** -- BharatStock's figures agree with the filings wherever both cover the same quarter. **OFSS's +68.7% revenue growth is genuine** (its own filing; profit +120.5%); the Shortlist's earlier "check the latest quarter" flag on it, from a size-based guess, was wrong, and that guess now applies only to figures not yet confirmed. The real problem is staleness: ~50 of 76 "different quarter" companies had BharatStock data one or more quarters behind NSE's June 2026 filings (some stuck at March 2022) -- now covered from NSE. 35 could not be checked (21 have no machine-readable filing, 11 lack a year-ago filing in the new format, 3 formats unreadable).
- **Data-health checks** (`hub/data_health.py`, per company, `flags` on the library entry): severe -- P/E below 1x, share count differing >10% from the NSE filing (market value and P/E off); notes -- profit above revenue (holding companies' associate income: genuine, e.g. Bajaj Holdings 687%), losses many times revenue, ROE / debt-equity distorted by tiny equity, results filed but not loaded, results older than ~200 days. A first version called margins over 100% "implausible"; reading the cases showed most are genuine, so they are notes.
- **Shortlist**: a disagreement or a severe flag holds growth at neutral, takes 4 points off and shows the reason; "Results confirmed against the company's NSE filing" appears as a reason when it matches.
- **Dashboard**: stock report badges ("✓ Matches NSE filing", "NSE filing disagreed · NSE figures used", "Data check: n"); Data freshness panel rows for the check counts and severe flags. **Phone**: the stock sheet notes the check.
- **Weekly data-health email** (first run of each week, through the relay `mode=health`): check counts, flagged companies, what is still pending, BharatStock use, and up to 15 companies to look at.
- The first full check runs with tomorrow's catch-up (about 0.7 s per company, free).

### Kite login alarm: a replaced login now announces itself
On 10 Oct the relay's Kite login (made at ~06:03 IST through the phone's "Log in to Kite" button -- the correct route) was cancelled some time before ~17:28 and nothing said so until a chart failed. Investigated: nothing in this project creates Kite logins except the relay (today: ~06:03 and ~18:00, each starting the daily run); `C:
se_fo_analyserorecast_hub` is an older local copy of this same repository and relay, its old copy-paste login script belonged to a workflow retired on 6 Oct, and nothing in it changed that day. So the cancelling login came from outside (another login with the same Kite developer app elsewhere, or a Zerodha-side logout); Kite does not say which.
- **`relay/KiteWatch.gs`**: every relay call to Kite (quotes, charts, watchlist prices) reports a refused login; the first refusal is recorded (script property `KITE_STATUS`) and **emailed once** with the login link; a fresh login through the relay clears it.
- **Phone**: the status bar turns amber -- "Kite login was replaced · tap to log in again" (or "No Kite login yet today · tap to log in") -- and opens the login link.
- **Dashboard**: a banner with a "Log in to Kite" button on every page while the login is missing or replaced (`adminKiteStatus`).
- **live-quotes workflow**: one quote call through the relay every run (every 5 minutes in market hours), so a replaced login is caught within minutes on a trading day even with the app closed.
- Deploy script now copies every `relay/*.gs` file (KiteWatch.gs added).

### Chart: when nothing is available, it says why -- source by source -- and what to do
Owner: "if nothing is available, investigate why it's not available."
- The chart (dashboard and phone) now asks every source and reports each answer when none can draw it: **Kite** (no login yet today / login rejected because a newer one replaced it / plan does not include historical data), **NSE daily closes** (not published yet -- written at 06:15 IST / company lists on a future date / no trades in the last year: suspended, delisted or renamed / the relay's read token is missing or refused), **BharatStock** (allowance used up, resets 05:30 IST / no prices for the company / key not set). Then one "What to do" line: log in through the Kite link; nothing to fix, it has not started trading; check the symbol is current; or which relay setting needs attention.
- NSE listing dates are now published with the closes (from NSE's equity list), so a company that has not started trading says "AGOL lists on NSE on Mon 12 Oct 2026; prices appear after its first trading day".
- Investigated today's gaps: 2,571 of 2,574 companies have NSE closes. The three without: **AGOL** (Ashapuri Gold Ornament) and **BELDING** (Belding India) list on 12 Oct 2026; **NATCO-RE** is a rights entitlement for Natco Pharma's rights issue. 218 more have under 60 trading days -- new listings (Nityas 8 Oct, Orient Cables 5 Oct) or rarely-traded BE-series shares (Kalyani Commercials traded on 1 day in the year).
- **Rights-entitlement lines ("-RE") are no longer in the universe** (`multibagger.universe`): temporary instruments, not companies -- the same kind as CENTEXT-RE that made the count read 2,575 of 2,574. Universe now 2,573.

- **Deploy slip, caught and fixed:** the first deploy of this change was rejected by Apps Script (an unescaped apostrophe in two messages). `relay/check.js` had reported it, but the deploy commands piped each check through `tail`, which hid the failure, so an unchanged Version 35 was created and deployed (identical to Version 34; nothing broke). Fixed in `c2bc791`, deployed as **Version 36** through a new strict script, now kept in the repo as `relay/tools/deploy_relay.sh` (with `verify_content.js`): no pipes, stops at the first failed step.

### Charts: free NSE fallback, plain wording, and Kite's real reason when it refuses
Owner saw "BharatStock daily limit reached and no Kite login today" although today's Kite login had been done. Two faults: the message was hard-coded (any BharatStock failure blamed "no Kite login"), and the chart had no free fallback.
- The actual cause on 10 Oct: **Kite was rejecting the relay's saved token** ("Incorrect `api_key` or `access_token`" -- the live quotes failed too). A Kite app has one valid token at a time, so a newer login made elsewhere (another link, a script, a token pasted by hand) invalidates the relay's copy even though it is dated today. Fix for the owner: log in once through the relay's Kite link.
- **Free fallback**: the library run now publishes a year of split/bonus-adjusted NSE daily closes for every company (`hub/price_shards.py`; 27 files, ~6 MB) to the private repo's `prices` branch, rewritten each run as one commit with no history so daily refreshes do not grow the repository. The relay's chart uses Kite candles when Kite accepts the login, these NSE closes otherwise, and BharatStock only if both are missing. First copy published 10 Oct.
- **Wording**: the chart line now reads "Prices: Kite" / "Prices: NSE daily closes (…reason…)" / "Prices: BharatStock daily", with the reason in plain words -- "candles and intraday appear after the morning Kite login", or "Kite rejected today's saved login, usually because a newer Kite login replaced it; log in again with the Kite link", or the plan message. When nothing is available: "The price chart is not available right now. It returns after the morning Kite login or the next daily run." Credit shortened to "chart: TradingView".

### Phone app: Today digest, Ideas tab, stock sheet, shared watchlist; one way of saying when
Owner asked whether the dashboard changes reach the phone (they did not: separate page and data, so nothing broke, but the phone still showed the raw top-30 multi-bagger list and downloaded the 1.1 MB file to do it) and to make the phone more meaningful; also to standardise the Brief tab's time wording.
- **Today** (top of Home, `hub/digest.py` -> `site/digest.json`, written by the daily library run): for the Shortlist's companies and the watchlist, what changed since the previous day -- joined / left a list, newly core, results filed, transcript / presentation / annual report filed (and whether an AI summary is ready), daily moves of 4%+, dividends / splits / buybacks with ex-dates in the next 14 days. The watchlist reaches the batch through the relay (`?mode=watchlist`, behind RELAY_KEY).
- **Ideas** tab (replaces Multi-bagger): the Shortlist's Compounders and Emerging lists as cards (score, core / weeks on list, since joining vs NIFTY, top two reasons, first caution, market cap, P/E, 1M with a stretched warning), the track record as tiles, and a Watchlist view. Loads the ~50 KB shortlist instead of the 1.1 MB multi-bagger file.
- **Stock sheet** (tap any card or digest line): price chart (Kite candles via the relay, 1M / 6M / 1Y / 5Y), the list's reasons and cautions, key figures, the AI summary (headline, summary, key points, guidance, risks) with a Summarise button, document links, and Star. Relay: `app_stock`, `app_summarise` (`relay/Phone.gs`; the chart, documents and summary code is shared with the dashboard).
- **Watchlist** shared by phone and dashboard (Star on the phone's sheet and on the dashboard's stock report; Watchlist panel on the dashboard Overview): return since starred against NIFTY, using Kite prices at starring.
- Shortlist items now carry the company name and key figures, for the sheet.
- **Time wording, one vocabulary** across the phone: "Live · 10:42 IST" (market-hours quote today), "Last quote · 15:30 IST · Fri 9 Oct", "As of 06:05 IST · Sat 10 Oct" (the morning snapshot), "Close · Fri 9 Oct" (end-of-day figures: S&P 500, ECB rate, FII/DII), "24 h · 10:42 IST" (bitcoin's rolling change). Replaces "live", "same day", "24h", "ECB 2026-10-09", bare dates and the F&O screen's UTC time; the Home forecast reads "Estimate · close Mon 12 Oct".
- Verified with a stand-in relay at phone size: Today, both lists, the watchlist, the sheet (both chart ranges, star, close) and the Brief tab render with no script errors; the digest was built from real data (HAL joining, Marksans' results, the 4% moves). The service worker cache was bumped so phones load the new page.

### Shortlist rebuilt: two lists by style, 6-12 month momentum, industry cap, weekly track record
Owner asked whether to trim further and to watch month-to-date returns for momentum. Analysis given: trimming the single list harder would only add false precision (top 15 scores were 72-78, within the noise of one-quarter inputs, and #1 OFSS rested on a doubtful +68.7% revenue figure); month-to-date is an arbitrary, resetting window, and the evidence (Jegadeesh-Titman; NSE's Nifty200 Momentum 30 uses 6- and 12-month returns relative to volatility) is that momentum lives in 6-12 month returns while the latest month tends to reverse. Built instead:
- **Computed in the daily batch** (`hub/shortlist.py`, published as `site/shortlist.json`; the dashboard only displays it, via `adminShortlist`), so it can be recorded and measured.
- **Two lists of 8 by style**: Compounders (proven compounders; 35% quality, 25% value, 15% growth, 15% momentum, 10% ownership) and Emerging (four-gate early multibaggers that are not compounders; 35% growth, 25% momentum, 20% quality, 10% value, 10% ownership). The old single list's bonus for being in both screens tilted it to the large and steady.
- **At most 2 per industry** (NSE industry or sector map; smaller companies often have neither, so the cap cannot apply to them), "next in line", held-back and left-out lists shown.
- **Momentum the NSE way, latest month skipped**: average of the 6- and 12-month returns to a month ago, divided by 1-year volatility, as a library percentile, from NSE's daily price files. The 1-month return is shown only as a "stretched" warning (over +20%). Trend checks (above 50/200-day averages, within 10% of the 52-week high) appear as reasons.
- **Input sanity**: growth that is implausible for the company's size (Rs 20,000 cr+ with revenue over +40% or profit over +80%) or a profit jump over 200% is not rewarded -- the growth score is held at neutral and the company flagged "check the latest quarter". Banks and financials carry a note that operating cash flow and net margin are not comparable, and those reasons are not cited.
- **Weekly record and track record** (`state/shortlist_history.json`): one record a week (first run of each ISO week); a pick's return is measured from its joining close (to its leaving close, or today) against NIFTY 50 over the same dates; per list: picks, still on, dropped, average vs NIFTY, how many beat NIFTY. "Core" = on the list in 3+ consecutive weekly records. Needs 3-6 months before it means anything.
- First weekly record published 10 Oct (week 2026-W41). Compounders: OFSS (flagged), CAMS, Caplin Point, GSK Pharma, National Aluminium, Yes Bank (financial note), Tech Mahindra, HAL. Emerging: Marksans Pharma, Venus Remedies, IOL Chemicals, Shilpa Medicare, Deep Industries, Pearl Global (PGIL), Sakar Healthcare, Happy Forgings. The low-base profit jumps (Manali Petrochemicals, Century Enka) fell out once suspect growth stopped scoring.

### Dashboard loads ~0.7 MB instead of ~22 MB
- 13 of library.json's 22 MB was repetition: each rule's wording (9.3 MB) and the words met / not_met / not_testable (3.4 MB) in every company's 66 cells. The batch now also publishes **`library_compact.json`** beside it (`hub/library_compact.py`): wording once, values as one list per company, statuses as one letter, holding history as rows, per-company refresh dates dropped -- 3.6 MB. The relay gzips it (and the multi-bagger file) and sends one base64 string, which google.script.run carries far faster than a large object; the page unpacks it in the browser (`DecompressionStream`) and rebuilds the original shape (`hydrateLib`), so nothing else on the page changed. **On the wire: 21.5 MB -> 0.68 MB.**
- Checked: rebuilding from the compact copy reproduces every company's cells and holding history exactly; the preview showed identical counts, factor scores and reports from both. library.json itself is unchanged (the batch reads it back). The first compact copy was published from the current library.json on 10 Oct; the batch keeps it current from the next run.

### Shortlist: the strongest of both screens, with reasons
Owner noticed Proven compounders = 100 and four-gate Early multibaggers = 150 and suspected a cap. Checked: **no cap** -- both are real counts over every company (multibagger scores 0/1/2/3/4 = 264/526/564/445/150 of 1,949; 181 more companies miss the compounder screen by exactly one rule, and dropping any single rule gives 102-180). The round numbers are a coincidence. But 250 names is too many to act on, and the multibagger gates (one quarter's growth plus a consistency count) are loose.
- **New Shortlist page** (first under Screens; top six on the Overview): companies in either screen, minus the hard to trade (under Rs 2 cr daily turnover), weakly cash-backed (operating cash under 0.6x profit), pledged (over 5%) and thinly covered; the rest ranked by a conviction score = 30% composite + 20% quality + 20% growth + 15% value + 15% momentum factor scores, +8 when in both screens, +/-4 for ownership trend, -6 for P/E over 1.5x the industry median, -4 each for high volatility, over 35% below the 52-week high, promoter selling, -3 for a profit jump over 200% (low base / one-off). Top 15 shown, with "why it ranks here" (the measures where it sits in the library's top fifth, valuation against the industry, being in both screens) and "watch" items; "All ranked" and "Left out" (with reasons) views.
- 10 Oct data: 191 in the two screens, 32 left out, 159 ranked; top of the list OFSS, National Aluminium, Manali Petrochemicals, Indian Bank, Atul, Century Enka, IOL Chemicals, Ipca Labs, ... A ranked screen of the owner's own rules, labelled as not a recommendation.

### AI summaries switched to Google Gemini's free tier
Owner: "why should I be spending money on Anthropic? There are so many free AI models." Agreed for this job: the inputs are public NSE filings, so a free tier's use of inputs for product improvement does not matter, and the summaries are checked against the source anyway.
- **Default now `AI_PROVIDER=gemini`**: Gemini 3.8 Flash on the free tier (listed "Free of charge" on Google's pricing page), retrying once on Gemini 3.5 Flash-Lite after a rate limit. Gemini reads PDFs up to 50 MB / 1,000 pages, so transcripts and most annual reports go in whole (Titan's 473-page FY26 report included); larger ones fall back to the extracted-text path.
- Checked the other free options: GitHub Models caps a request at about 8K tokens and Groq's free per-minute token limit is 6-12K, both smaller than one transcript (~40K); a model inside GitHub Actions has no GPU.
- Claude stays available: set the repository variable `AI_PROVIDER=anthropic` and the `ANTHROPIC_API_KEY` secret.
- **Live and confirmed (10 Oct, 15:05 IST).** The `GEMINI_API_KEY` secret already existed (added 6 Oct). Library run 38037749990 collected NSE document links for all 2,574 companies in one run (1 h 7 min, free); ai-summaries run 38041862845 then summarised Titan's Q1 FY27 transcript and its 473-page FY26 annual report, both sent whole, on `gemini-3.8-flash` at no cost. The output picks up the customs-duty gain (Rs 407 crore), the temporary 75-80 bps inventory benefit and the normalised 10.9% jewellery margin from the transcript, and the West Asia, gold-price and customs-duty risks from the report.
- Verified: a request with a deliberately invalid key reaches Google and is refused only for the key (request shape correct); the missing-key message is written for the requested company; the rate-limit fallback was tested with a stand-in client.

### Stock report: interactive charts, 10-year results, NSE documents, AI summaries
Owner asked to close the gaps found against the paid tools (Screener, Trendlyne, Tijori, Tickertape, StockEdge) and to add charting; picked all four.
- **Interactive price chart** (TradingView Lightweight Charts 4.2.0, Apache 2.0, credit line under the chart): candles or line, 1D / 5D / 1M intraday and 6M / 1Y / 3Y / 5Y / 10Y daily, 50- and 200-day averages, volume, comparison with NIFTY 50, OHLC read-out on hover, and markers for dividends (D), splits and bonuses (S), buybacks (B) and results calls (R). Data: **Kite historical candles** through the relay (`adminChart`, Research.gs) -- included in the paid Kite Connect plan that already serves the live quotes, so no extra cost and no BharatStock calls; BharatStock daily prices are the fallback before the day's Kite login (intraday needs Kite). TradingView's embeddable widgets were rejected: their licence can block NSE symbols.
- **10 years of results**: the report's results chart now shows up to 40 quarters and a 10-year annual view (revenue, profit, margin), fetched live from BharatStock when the report opens and never stored (the relay's note on BharatStock's licence). The stock report no longer fetches BharatStock prices, which saves a call per report.
- **Documents panel** (`hub/documents.py`): links to NSE's own PDFs -- annual reports (last 5), earnings-call transcripts, investor presentations, call recordings. A free stage in the library tracker: each company once (about a second), its annual reports once a year when the new one is due, and the whole market's new filings in one request a run. Only links are kept (`site/docs.json`, about 1 KB a company, roughly 3 MB in all), read one company at a time by `adminDocs`, so the dashboard's main load does not grow. Checked on Titan, ADF Foods and SBI Funds; the market-wide read found 26 new documents from 22 companies for 1-10 Oct.
- **AI summaries** (`hub/summaries.py`, `.github/workflows/summaries.yml`): the latest transcript (sent as the PDF) and annual report (text extracted with pypdf; when too long to send whole, the Management Discussion & Analysis section onwards, and the summary states the pages covered) summarised by Claude (`claude-opus-5-5`, server-side refusal fallback on) into a fixed structure: headline, summary, key points, guidance, risks, numbers mentioned, management tone, what to watch next quarter. Runs on the report's **Summarise latest with AI** button (the relay starts the workflow) and daily at 09:00 IST for new transcripts of companies scoring 3+ on the multi-bagger screen, at most 15 a day (`AI_DAILY_LIMIT`). **Needs an `ANTHROPIC_API_KEY` secret in the market-hub repo** (owner to add); until then the report says so. Rough cost at Claude Opus 5.5 prices ($4 / $20 per million tokens): about Rs 20 per transcript and Rs 50-60 per long annual report, so the daily cap of 15 is at most about Rs 300 a day; cheaper models can be set with `AI_MODEL`.
- Verified locally with a stand-in relay: every range, chart type, the NIFTY comparison, the annual view, the Documents panel (15 real Titan links) and the Summarise flow render with no script errors; a live dry run of the library batch filled documents for 91 companies in 2 minutes with nothing published.

## 2026-10-10

### Stock library: fetch only what changed -- BharatStock calls cut from ~7 per company per week to ~1 per company per quarter
Owner: "the calls are being wasted ... when something is scarce and limited, this should have been done on day one." Correct. BharatStock allows 10,000 requests a day; the batch re-read every company in full every time (about 7 requests each), so the allowance ran out after ~1,390 companies today. Where they went:
- **Prices: ~4 of the 7.** Read from 2010 for every company, though nothing uses more than the last 253 trading days.
- **Annual results** re-read weekly (they change once a year); **quarterly results** re-read when nothing new could be out.
- **~600 companies (a quarter of the universe) fetched and thrown away**: the code kept consolidated results only, so companies that file standalone results only had no figures at all, every week.

**What changed** (`hub/library.py`, new `hub/bhav.py`, `hub/nse_feeds.py`; `library.yml`):
- **Prices from NSE's free daily price file** (`sec_bhavdata_full`, the whole market in one file a day, with delivery %): zero BharatStock calls. The files are kept between runs with `actions/cache`, so a run downloads only new days. Split/bonus adjustment comes from NSE's corporate-actions list (the file itself is unadjusted -- Rolex Rings' 10:1 split showed as -90%). Checked against the BharatStock figures stored this morning for 714 companies: 1M/3M returns and 60-day volatility identical for 99-100%, 52-week high/low within 1 point for 90-98%, 12-month return with no systematic bias (median -0.3%). The outliers are BharatStock's own errors -- e.g. it never adjusted Taal Tech's 5:1 split (22 Sep), so it reports -77% for the month. Turnover and volume measures are now available for every company (BharatStock gave volume for 49). Two traps handled: on holidays NSE serves the previous day's file under the holiday's name (the file's own date decides), and weekend special sessions exist (Sunday 1 Feb 2026, Budget day).
- **NSE's market-wide filing lists decide who needs what**, one free request per two-week window: results filings (SEBI integrated filing list) and shareholding filings. BharatStock is asked for a company's quarterly results only after it has filed a newer quarter (retried after 3 days if BharatStock lags, at most 3 times; once for companies BharatStock holds nothing for); annual results only when a March quarter comes in; NSE shareholding only after a newer filing. Corporate actions for the whole market in one request a run, instead of one per company.
- **Insider and fund holdings** (BharatStock, no free source -- NSE's bulk insider list does not respond to scripts): at most monthly, still only for companies with profit growth or a multi-bagger score of 2+.
- **Each company's last fetched figures are kept** in `state/library_state.json` (private repo) so every run rescores every company from stored figures plus today's prices -- no re-asking. Age limits as a safety net if a filing list is missed: results 120 days, annual 400, shareholding 120, funds 30.
- **Daily budget**: at most 9,000 BharatStock requests a UTC day (`BS_DAILY_BUDGET`), the rest left for the admin stock report; every request is counted, retries included, and a "daily limit" 429 is no longer retried. When the allowance is used up the run carries on with the free work (shareholding, prices) instead of stopping.
- **Most-needed first**: never-read companies, then free shareholding work, then newly filed results, then the one-time catch-up, then age-limit refreshes -- no more alphabetical walk.
- **Standalone results used when a company files no consolidated results** (`multibagger._consolidated`), for the library and the multi-bagger score.
- **Runs daily** at 06:15 IST (after the allowance resets and NSE has published the day's files) and starts another run only while there is work it can do now; work waiting for BharatStock waits for tomorrow.
- **Tracker** in `library.json` (`tracker`) and on the admin dashboard Overview, "Data freshness": BharatStock requests used today, what is still needed per source, what the last run refreshed, price date, and whether each NSE list was read.
- **First run on the tracker** starts every company from its current figures (nothing is lost while it waits) and re-reads quarterly + annual results once: ~2 requests a company, about 6,000 in all -- one day's budget. After that a normal day costs a few hundred at most (results season), next to nothing outside it.
- Verified on this machine with the real private data and nothing published: a run with BharatStock used up spent no BharatStock requests, corrected shareholding for 241 companies in 5 minutes and read all three NSE lists (2,354 companies' results filings, 2,310 shareholding filings, 1,514 companies' corporate actions) and prices for 2,571 companies; a simulated full-allowance run made exactly one quarterly + one annual request per company (5,978 in all); a second run the same day made none for results.
- **First real run (10 Oct, 10:16-10:54 IST, run 38025240081):** BharatStock allowance already used up, so 1 request (the one that found it); shareholding re-read for 1,189 companies from NSE -- **FII is now on the corrected method for every company**; prices for 2,571 companies from NSE's file; 11 discovery alerts. Every company is queued for its one-time results read on the next run with a fresh allowance.
- **"2,575 of 2,574 listed" on the Overview**: the extra entry was CENTEXT-RE, a temporary rights-entitlement line no longer on NSE's list, carried over from an old batch. Companies that leave NSE's list are now dropped at the next run.
- Workflow change (daily 06:15 IST schedule, price-file cache, `more_work` chaining) committed by the owner through GitHub's web upload (`30a4871`): the saved git and CLI sign-ins lack GitHub's separate "workflow" permission.
- Side effect to expect: the first run rescores older entries (scored before the current rule set and without price data) on today's rules, so a one-off batch of discovery alerts (~57 in the dry run) can arrive.

### FII figures corrected: the big "FII jumps" were filing reclassifications, not trading
- Owner asked to check the extreme FII moves in What changed. Only 18 of ~1,400 companies showed a 5+ point FII change; re-reading the actual NSE filings for the six largest:
  - **ICICI Bank 34.49% -> 49.82%**: this quarter's filing put the ADR depository (16.03%) inside "Institutions (Foreign)"; real foreign portfolio holding 34.48% -> 33.79% (-0.69).
  - **CleanMax 29.80% -> 11.21%, PPL Pharma 30.18% -> 12.52%**: a strategic foreign stake (~19% / ~18%) moved from "foreign direct investment" (inside the total) to "foreign companies" (outside it); real FPI +0.59 / +0.29.
  - **Davangere 0 -> 15.88%, MIC Electronics 5.58 -> 20.35%, GA Technologies 0.35 -> 31.22%**: compared against **mid-quarter event filings** (25 Aug, 4 Sep, 17 Aug). MIC's FPI entry is real; GA Technologies' newer 30 Sep filing shows 0.24%.
- **Fixes (`hub/shareholding.py`)**: FII is now **foreign portfolio investors only (FPI Category I + II)** -- the "Institutions (Foreign)" total also carries FDI, ADR/GDR depositories and foreign VC, which companies reclassify between quarters (fallback for older filings: total less those parts). And **only quarter-end filings** are used, so a mid-quarter allotment filing is never compared as "last quarter". Re-reading the same real filings: ICICI -0.69, CleanMax +0.59, PPL +0.29, GA Technologies -0.11.
- Stored figures are corrected as the weekly batch re-reads each company; entries carry `shp_v: 2` once read the corrected way. Until then the dashboard does not show that company's FII change anywhere (What changed, report, Ownership factor score, screener, scorecard).
- Tests: FII = FPI I + II with ADR depository and FDI excluded, older-filing fallback, event filings skipped.

### Admin dashboard: analysis tools -- factor scores, screener, scatter explorer, what changed, sectors, peers
Owner: "so much data, it needs to be analytical." Built all six options the owner picked.
- **Factor rankings** (new page): every company scored 0-100 on Quality (ROE, ROCE, margins, cash conversion, interest cover, debt, profit consistency), Growth (revenue, profit, EPS, profit streak, cash-flow growth), Value (P/E, P/B, P/S -- losses not counted as cheap -- and dividend yield), Momentum (3M/12M return, return vs NIFTY, distance from 52-week high) and Ownership (promoter, FII, DII and fund moves, pledge). Each = average of the company's percentile on its inputs against all scored companies; a factor needs half its inputs, the composite needs four of the five factors (so the smallest companies with patchy data don't float to the top). ~1,300 companies get a composite. Default view Rs 1,000 cr+.
- **Screener** (new page): combine any measure or factor score with above/below/at least/at most; results table with the condition columns and medians; five starter ideas (quality at a fair price, momentum leaders, promoters and funds buying, cash-rich growers, undiscovered quality). **Saved screens are stored on the relay** (`adminScreens`/`adminSaveScreens`, script property `SAVED_SCREENS`, ~9 KB cap) so they follow the owner across devices.
- **Scatter explorer** (new page): any two measures or scores against each other, bubble size by market cap, colour by industry / screen membership / composite band, dashed median lines, outlier trimming, log X; read-out with correlation and a "sweet spot" list (better than the median on both). Click a dot to open the company.
- **What changed** (new page): companies entering or leaving Proven compounders, multibagger gate changes, promoter/FII/DII moves of 1+ point and profit growth turning, all since each company's previous scoring; plus 2+ point ownership moves in recent quarterly filings (last ~7 months) and upcoming corporate actions. Strongest first, filterable.
- **Sectors** (new page): medians by NSE industry (companies, market cap, revenue/profit growth, margin, ROE, P/E, 12M return, composite, compounder and multibagger counts) with green/red shading between industries, a median 12-month-return chart, and click-through to each industry's companies by composite score. Industries with fewer than 5 companies are faded and left out of the chart.
- **Stock report**: new **factor profile** (radar vs the industry median, plus each score) and **peers** table (same industry, closest in size; best in group in bold). Library table gains a composite column.
- **Industry data**: NSE's per-company quote API (which has every company's industry) blocks scripted access, so industries come from NSE's NIFTY Total Market constituent list: 755 companies, 22 industries; smaller companies stay unclassified, never guessed. Served live by the relay (`adminIndustries`, cached 6 h) and saved by the weekly batch as `industries`.
- **Weekly batch** now also stores `scored_on` and a compact `prev` snapshot per company (its previous key figures: the six compounder-rule inputs, P/E, returns, growth, ROE, ownership levels, rules met, multibagger score) so "What changed" can compare. Starts filling in as companies are re-scored.
- Verified on this machine against the real private data with a stand-in relay: all six pages and the report panels render with no script errors; batch helpers tested (`fetch_industries` against the live NSE list, `snapshot` only copies listed keys, rounds, never nests).

## 2026-10-09

### Stock report: shareholding in plain words, who-bought/who-sold chart, quarterly holding history
- Owner found "-0.56 pp" unclear. The shareholding panel now says it plainly -- "Promoter 51.44%, down 0.56 from 52.00% last quarter" -- for promoter, FII, DII and public & others (whatever the three named groups gave up or took), plus a line on the promoter stake a year ago and on pledging. The donut is gone.
- **Who bought, who sold**: a diverging bar chart of each group's change since last quarter (right = increased, left = decreased), the owner's choice of chart.
- **Holding by quarter** (trend line for promoter, FII, DII) appears once a company has three stored quarters. The weekly batch now saves `holding_history` per company: promoter and public % for every quarter NSE lists (already fetched, previously dropped), and FII/DII % for the filings it reads (latest, previous quarter, year ago), merged with what earlier batches stored so FII/DII fill in over time. Newest value wins per quarter; a missing value never erases a stored one; capped at 12 quarters (`hub/shareholding.py` `target_dates`, `holding_history`).
- Verified: `test_holding_history.py` (dates line up with the filings read, oldest-first, merge across batches keeps earlier FII/DII, cap, empty fetch keeps history); page previewed on real data with stand-in history for one company.

### Admin dashboard rebuilt: research-terminal design, Proven compounders screen, clickable stock report
Owner's feedback: the Matured tab looked identical to Multibagger, there was no way to see a full report on a company, and the dashboard looked unprofessional. Owner's choices: compounders as their own screen; the report to include live quarterly trends from BharatStock; a clean research-terminal look.
- **Why Matured looked identical:** it was the same multi-bagger list, same columns and detail panel, with only the default sort changed (more fund holders first). Replaced.
- **Proven compounders** (new screen, client-side over the library): established companies that pass all six rules -- profit up in 6+ of the last 8 quarters, net margin >= 8%, operating cash >= 0.8x profit, held by 30+ fund schemes, pledge <= 5% (or none recorded), market cap >= Rs 5,000 cr. Ranked by five extra quality checks (revenue growing, interest cover >= 3x, ROE >= 15%, above 200-day average, promoter stake steady) then size. 76 companies on 9 Oct data (HDFC Bank, ICICI Bank, Infosys, HAL, NTPC, Divi's, Eicher, Pidilite, Britannia, Polycab...). A "near misses" view shows companies failing exactly one rule and which.
- **Early multibaggers**: same backend screen, now with its own columns (gates, turnaround, revenue/profit growth, margin, consistency, fund schemes, market cap, promoter signal) and filters.
- **Stock report** (click any company anywhere, or search by symbol/name): header with badges (proven compounder, multibagger x/4, turnaround, undiscovered, high pledge); market cap, P/E, 1Y return, 3Y CAGR, 52-week range, dividend yield; **price chart** 6M/1Y/3Y with a rebased **vs NIFTY** view; **quarterly revenue and net profit bars with net margin** (12 quarters, consolidated); **scorecard** of every measure grouped (growth, profitability, cash flow, balance sheet, valuation, price, ownership, context) with where the company ranks among all ~1,860 in the library; **shareholding donut** and changes; **corporate actions** (upcoming first); **recent news**; multi-bagger gates; and the full parameter table.
- **Live parts** come from new `relay/Report.gs` (`adminStock`): BharatStock quarterly financials and three years of prices (fetched on click, never stored or cached -- licence), NIFTY from the private `state/prices.json`, Google News headlines. Each part fails independently with a reason. **Needs `BHARATSTOCK_API_KEY` in the relay's script properties** (entered by the owner); until then the two charts say so and everything else works. About 2 BharatStock requests per report opened.
- **Weekly batch now keeps what it already fetched and dropped**: each company's NSE corporate actions (last year + upcoming, `actions`), its `sector`, and a top-level `names` map (symbol -> company name, from NSE's EQUITY_L). They fill in as the batch revisits each company; names on the next batch.
- **Design:** sidebar navigation, global search with suggestions, overview page (KPIs, top compounders, top multibaggers, upcoming corporate actions, data coverage), sortable sticky-header tables, consistent type and colour, dark mode following the system, phone layout. Registry, bulk deals, parameters and back-tests restyled (back-tests no longer raw JSON dumps).
- **The page moved out of a template literal into `relay/AdminPage.html`** (served with `createHtmlOutputFromFile`), removing the escaping trap behind the 9 Oct broken-button bug. `relay/check.js` now parses every `.gs` file, checks they don't clash, parses every inline script in every `.html` page, and checks that every server function the page calls exists and is public.
- Verified on this machine against the real private data (library, multi-bagger, admin summary) with a stand-in relay: overview, both screens, library, search, stock report (charts drawn with stand-in live data), phone layout. `test_batch_report_fields.py` covers the corporate-actions filter (upcoming + last year, newest first, malformed dropped), company-name parsing, and that the existing dividend/buyback values are unchanged.

### Relay deploys moved to `clasp` (no Chrome needed)
- Chrome-based deploys kept failing on account mix-ups: Claude in Chrome only reaches profiles whose extension is signed in to the session's Claude account (on 9 Oct, Chrome `Default` = Google ramghatage@gmail.com was reachable; `Profile 5` = Google ramghatagedb1101@gmail.com was not), and the deploy dialog itself is sometimes blocked by the session's permission check.
- `clasp` 2.4.2 installed globally and signed in as **ramghatagedb1101@gmail.com** (credentials in `~/.clasprc.json` on the owner's laptop). Needed: the account's Apps Script API setting turned On (script.google.com/home/usersettings) and **all** permission boxes ticked at sign-in -- the first attempt granted only name/email and every call failed with "insufficient authentication scopes".
- Gotcha found and recorded: with the API setting still off, `clasp push` printed "Pushed 3 files" but nothing changed; the first version created afterwards (Version 23) held the *old* code and was not deployed. Always confirm the uploaded content before versioning -- the procedure in `relay/README.md` does.

### Sign-in now lasts 7 days (admin dashboard and phone app)
- Owner's choice (was six hours). The six hours was CacheService's hard cap on any entry, not a setting, so sessions moved to the **script properties** with their own expiry (`ADMIN_SESSION_DAYS = 7`).
- Each session is stored as `sess_<SHA-256 of the token>` = expiry time, so the token itself never appears in the project settings (both Google accounts with access to the project can see those). Expired sessions are deleted when checked and swept whenever a new one starts.
- **Sign out now ends the session on the server**, not just in the browser: new `adminLogout(token)` (dashboard) and `mode=app_logout` (phone app). Several devices can be signed in at once; signing out one leaves the others.
- One-time effect of deploying it: sessions from the old storage stop working, so each device signs in once more.
- **Deployed 22:18 IST as Version 24 on both addresses**, with `clasp` from the owner's machine (see below). Verified live on both: page script parses, `app_data` refuses an unknown session, new `app_logout` answers, quotes unaffected.
- Verified offline (`test_sessions.js`, 13 cases, Apps Script services mocked): valid at 6 days 23 hours, expired after 7 days, expired entries deleted, two devices independent, sign-out ends only that session, unknown or empty tokens refused by `adminData`/`appData_`, `app_logout` works. `node relay/check.js` passes.

### Admin login button: real cause found and fixed -- a browser-side syntax error, not authorization
- **Cause:** the new Multibagger/Matured code in `relay/Admin.gs` had `'... (the screen\'s own default ranking)'` inside the `ADMIN_HTML` template literal. In a template literal `\'` is just `'`, so the page's browser script got a bare quote in the middle of a string and **failed to parse as a whole**. No button on the page had a handler; "Email me a code" did nothing; `doGet` ran (the page loads) but `adminRequestCode` never did -- exactly what the Executions log showed. Reworded to avoid the apostrophe.
- **Why the earlier diagnosis missed it:** `node --check relay/Admin.gs` only sees the server code; the browser script is a string to node. And the deployment that "worked" (`AKfycbye12r6…`) was on Version 20, which does *not* contain the new tabs -- it was not the same code. The re-authorization theory is not needed.
- **New `relay/check.js`** (`node relay/check.js`): builds `ADMIN_HTML` the way Apps Script does and parses each `<script>` block in it, plus both server files. It fails on the broken 9 Oct code and passes on the fix. **Run it before every relay paste/deploy.**
- **Session now kept across tab closes:** the admin token moved from `sessionStorage` to `localStorage` (wrapped in try/catch). The server session is unchanged (six hours, CacheService's cap); an expired token still lands on sign-in.
- Commit `d7578a5`. Pasted into the Apps Script editor and **saved** (verified the editor matched the repo exactly first; `Code.gs` unchanged). **Deployed ~19:50 IST** as a new version on both `AKfycbwQZxgg…` (admin bookmark) and `AKfycbye12r6…` (live relay), from the ramghatagedb1101@gmail.com Chrome profile. Verified live: both serve the fixed page and its served script parses.

### Accounts and browser access: read this before acting on the owner's behalf
- **Accounts for this project:** only Google `ramghatagedb1101@gmail.com` (owns the Market_watch relay; codes and alerts go there) and GitHub `ramghatagedb1101-NSEFO`. The owner's other Google `ramghatage@gmail.com` and GitHub `ramghatage-ux` **must not be used here** (owner's instruction, 9 Oct).
- **Claude in Chrome reaches only the profiles signed in to the session's Claude account.** The owner has two Claude accounts and two Chrome profiles, each with the extension. When this session ran as Claude `ramghatage@gmail.com`, `list_connected_browsers` showed only the profile logged in to Google `ramghatage@gmail.com` (no GitHub login); the ramghatagedb1101 profile was invisible. Fix: match the extension's Claude account in the ramghatagedb1101 profile to the session's (this doesn't change its Google/GitHub logins), and close or sign out the other profile's extension. **Before any outward action in Chrome, check:** GitHub `meta[name="user-login"]` = `ramghatagedb1101-NSEFO`; Apps Script account popup = `ramghatagedb1101@gmail.com`.
- In the wrong profile, a relay deploy dialog showed "Execute as: Me (ramghatage@gmail.com)" and asked to authorise; cancelled, nothing changed. Deploying from the wrong Google account would make the relay run as that account.
- **Relay deployments:** 8 active. `AKfycbye12r6…` is the live relay (`docs/index.html` RELAY_URL, the `RELAY_URL` secret, the Kite redirect). `AKfycbwQZxgg…` is the owner's admin bookmark. Update both in place (pencil → version), never "New deployment" (changes the URL).
- **Kite resets every access token at about 6:00 AM IST.** A login after midnight but before 6 AM is stored as "today's" token and then wiped, giving "Kite: Incorrect `api_key` or `access_token`". The relay only checks the token's date. Log in after 6 AM. (Happened 9 Oct; a fresh login at 06:40 fixed it.)
- **Stock library restarted** after the quota reset: the 8 Oct chain had stopped on a 0-processed batch. Run 37869589396 (started by the owner 06:54) scored the full 70 minutes and chained; batch 2 (run 37875233387) started 08:04.

### Admin dashboard: added Multibagger and Matured tabs; redeploy left the login button broken
Owner asked for two new admin-dashboard tabs: one showing the full multi-bagger ranked list (previously
only a summary count existed, on the Status tab), and one surfacing the same data sorted toward
established, widely-held performers instead of the screen's own default bias toward fresh/undiscovered
names (more mutual-fund holders first, not fewer).

- `relay/Admin.gs`: added `adminMultibagger()` (reads `site/multibagger.json` from the private repo,
  same pattern as the existing `adminLibrary()`), two new `TABS` entries (`multibagger`, `matured`), a
  shared `draw()` branch and `loadMb()`/`drawMbTable()`/`mbGoPage()`/`showMbStock()` client functions --
  both tabs share one data load, differing only in default/selectable sort order. No new data pipeline:
  `multibagger.json`'s `ranked` list and its `mutual_funds.schemes_holding` field already carried
  everything needed.
- Verified the pasted content line-by-line against the local file in the Apps Script editor (search-based
  spot checks on every new function, not just a visual scroll) before saving, after an earlier mid-edit
  mistake: a `key` action meant to scroll the editor typed "Page_Down" as literal text into the file
  instead, corrupting one line -- caught before saving, fixed by re-pasting clean from the clipboard.
- Deployed as a new version ("Version 21") to the owner's actual bookmarked admin URL (confirmed by
  matching the Deployment ID character-for-character against the URL the owner pasted, since the project
  has eight active deployments, several with near-identical names, and the one initially opened for
  editing turned out to be the wrong one).

**Found immediately after deploying: the live "Email me a code" login button stopped working on that
URL** -- no error, no success, just silent. Confirmed via the Apps Script Executions log (authoritative):
every click since the redeploy produces a `doGet` with zero `adminRequestCode` executions, on multiple
fresh tabs, after a hard refresh, after long waits, and from the owner's own separately-opened tab. The
exact same code on a second, untouched deployment of the same project (still pinned to the old "Version
20") worked on the very first click. Ruled out: the diff touching login code (`git diff` confirms it
didn't), a JS syntax error (`node --check` on the full file is clean), and Google-side quota exhaustion
(the untouched deployment proves quota is fine). Leading theory: Apps Script's one-time re-authorization
requirement for a privileged call (`MailApp.sendEmail`) under a brand-new deployment version, normally
cleared by running the function once from the editor -- attempted but not completed before this session
had to stop (the editor's function-selector dropdown kept silently reverting to `adminPage`, so the
intended re-auth attempt never actually exercised `adminRequestCode`). **Full diagnosis and next steps
in `STATUS.md`'s HANDOVER section -- read that before touching this.** Not yet fixed as of this entry.

Also flagged by the owner, not yet implemented: the dashboard asks for a fresh six-digit code every time
the browser tab/window closes, even within the server's own 6-hour session window, because
`relay/Admin.gs` stores the login token in `sessionStorage` (cleared on tab close) rather than
`localStorage`. Diagnosed, low-risk one-line-type fix identified, not made -- blocked on the login bug
above making it impossible to verify end-to-end.

### Claude's own `git push` access broke -- wrong GitHub account, not a code problem
No code change today; a local environment problem, logged here because it blocked pushing the rest of
today's work and the next session needs to know about it immediately.

`git push` started failing with `Permission to ramghatagedb1101-NSEFO/market-hub.git denied to
ramghatage-ux` (HTTP 403). Root cause: the owner's machine has `gh auth git-credential` registered as
the credential helper for github.com (in `~/.gitconfig`, overriding the system's normal Credential
Manager), and `gh` itself is currently logged in as `ramghatage-ux` -- the account used for the owner's
*other* projects (Aiyoo.shop, HaloShoot), not the one that owns `market-hub`. Confirmed directly:
Claude-in-Chrome's browser session is signed into github.com as `ramghatage-ux` too (its own repo list
showed `ramghatage-ux/aiyoo`, `ramghatage-ux/haloshoot`, etc.) -- the owner has multiple Chrome profiles
logged into different GitHub accounts, and Claude-in-Chrome was driving the wrong one when this was set
up. Switching the Chrome profile alone will not fix it: `gh auth login`'s token is cached once and
persists independently of which browser profile is active afterward.

**Fix needed from the owner, not Claude:** run `gh auth login` fresh, choosing the browser-based flow,
and complete the GitHub authorization step in the Chrome profile actually signed in as the account that
owns `market-hub` -- not `ramghatage-ux`. This is an account-authorization action, so it's the owner's
to click, same as every other credential step in this project. Once `gh auth status` shows the right
account, a plain `git push` should work again with no further changes.

**Resolved, same day.** The owner had two Chrome profiles signed into different GitHub accounts, and
the one Claude-in-Chrome happened to be paired with kept flipping between them across reconnects --
not a changing login, just no way to tell which physical window "Browser 1" pointed to on any given
connection. Once the owner confirmed which open window was actually signed in as
`ramghatagedb1101-NSEFO`, `gh auth login`'s browser-based device flow was run against that window
(code `870D-050A`, approved by the owner -- the account-authorization click is always theirs to make).
`gh auth status` confirmed the account switch, and the 3 queued commits (`17669cc`, `07d7c3a`,
`53549dc`) pushed clean after a trivial merge with 8 unrelated automated `live quotes` commits
(`docs/data/live.json` only -- no overlap with the queued changes). `git push` is back to normal; no
lingering effect on anything else from 8 Oct, which was already pushed before this broke.

## 2026-10-08

### Stock credit-spread screen: activated the dormant position tracker, fixed a silent sector-cap bug
Asked "did the SBIN recommendation actually work out," and the honest answer was "nothing tracks
that" -- found the fix was mostly already written. `rg/tracker.py` and `rg/mtm.py` are a complete,
vendored position tracker (persist recommendations as OPEN, settle at expiry with realized P&L,
Black-Scholes mark-to-market for open positions), left dormant on purpose per `hub/stocks.py`'s own
former docstring ("no tracker writes, no positions are booked"). Also found, while wiring it in: that
same `main()` already called `tracker.open_sector_counts()`/`open_position_keys()` for **reads**, so
the sector-concentration cap (`MAX_PER_SECTOR`) could apply across runs, not just within one -- but
since `tracker.record_new()` was never called to **write** to that book, it has been permanently
empty since this screen went live. The cross-run sector cap (built specifically to prevent two runs
13 minutes apart both picking the same sector, a real 17-Aug-2026 incident) has silently been a no-op
the entire time.

- `hub/stocks.py`: added `_settle_fn()` (the underlying's live LTP, for `tracker.evaluate_closed()`)
  and `_track_record()` (an all-time summary via `tracker.summary()`, gated at 10 settled trades
  before publishing a win rate -- lower than the Desk tab's 20, since 30-66 DTE settlement is far
  slower than a daily index forecast and 20 could take many months here). Wired `evaluate_closed` →
  the existing screen → `record_new` → publish, each run. Every **qualifying** recommendation is
  tracked as if traded -- nothing in this app knows whether the owner actually took a given trade, so
  this is the screen's own measured hypothetical performance, stated explicitly in the published
  `"basis"` field, not claimed as the owner's real P&L.
- `rg/config.py`: moved `POSITIONS_FILE` out of `rg/data/` (never synced anywhere, gitignored into the
  void) to `state/stocks_positions.json`, syncing automatically via `hub/site_data.py`'s existing
  `state/*.json` glob -- same mechanism as today's other two new logs. `rg/tracker.py`'s `_save()` was
  creating `DATA_DIR`, not `POSITIONS_FILE`'s own parent; fixed, since those two now diverge.
- `hub/admin_publish.py`: added `stock_track_record` to the existing `TESTS` dict, which already feeds
  the admin dashboard's Back-tests tab generically -- surfaces with **no `Admin.gs` change at all**.
- Verified with a standalone test (`test_stock_tracker.py`, 9 cases) before wiring anything in:
  `_settle_fn` returns the live spot and fails safe (0, never a fabricated price) on a bad quote or
  exception; the win-rate gating at each of the three bands; a position settling above its short
  strike realizes as a WIN with positive P&L; an open position never contributes to realized P&L (the
  exact 17-Aug-2026 day-0-credit bug `mtm.py` warns about); and, directly reproducing the dormant bug
  this also fixes, a second run's position is now visible to `open_sector_counts()` via the same
  persisted book a prior run wrote to.
- Scope, deliberately: covers the stock screen only, not the index-level F&O suggestions
  (`hub/fno.py`, no equivalent tracker) or expiry-theta (already has its own lighter settled-session
  log from earlier today, logging a last intraday read rather than a true realized P&L).
- **Not yet done:** a live `python -m hub.stocks` run to confirm the book persists correctly through a
  real cycle -- the standalone tests cover the logic, not an end-to-end live run yet.

### Stock screen: a run-history log, found missing while answering a real question
Asked what would have happened on the SBIN spread the owner saw mid-morning, and had to answer "I
can't tell you" -- `hub/stocks.py` overwrites `docs/data/stocks.json` on every run, including manual
re-dispatches used for testing, and the daily job ran four times on 8 Oct (pre-market, a 10:55 IST
mid-morning run, and the scheduled 18:22 IST post-close run). Whatever the mid-morning run actually
recommended was gone the moment the evening run replaced it as "today's" view, and it wasn't in the
GitHub Actions log either (that step only logs a line count, never the recommendation itself) or
recoverable from the private repo's history (no access to it from here).

Added `_append_log()` to `hub/stocks.py`: every run now also appends a compact row (timestamp, mode,
symbol count, India VIX, and the full recommendations list -- strikes, credit, max loss, POP, spot at
entry) to a new `state/stocks_log.json`, capped at 1,000 entries, alongside the existing overwritten
"current" file (unchanged). Diagnostics (the ~50-name rejection breakdown) are deliberately left out of
the log to keep it lean -- only what was actually suggested is worth keeping forever. Syncs
automatically via `hub/site_data.py`'s existing `state/*.json` glob; no workflow change needed.
Verified with a standalone test (`test_stocks_log.py`, 5 cases): a run's recommendations survive
intact; two same-day runs with different numbers for the same symbol both stay retrievable, not one
overwriting the other; a zero-recommendation run still gets logged, not silently skipped; the log caps
at `LOG_MAX_ENTRIES` keeping the most recent rows; a missing or corrupt log file never breaks the
daily job.

### Acted on an outside options-trading review of the methodology doc
Prepared a methodology write-up for an outside expert (trading/quant background) to review; their
written feedback flagged two concrete, implementable changes and confirmed the existing 0.20-0.30
delta band trade-off as the right call (no change needed there). Two other recommendations --
a capital-efficiency (ROCE) gate on the multi-bagger screen, and an adaptive band-learning step size
in the core forecast engine -- need more groundwork (confirming 3-year ROCE data actually exists
cleanly in BharatStock's annual rows; backtesting the engine change before it goes live) and are not
yet started. A third (splitting "Financial Services" into Private Banks/NBFCs/PSU Banks/Insurance/AMC
sub-sectors) conflicts with a documented past decision -- neither NSE's CSV nor BharatStock expose
that breakdown, and a prior hand-built sector taxonomy disagreed with NSE's own label on 24 of 25
names -- left as is, by the owner's explicit call.

- **`rg/strategy.py`/`rg/config.py`: a slippage haircut on the credit-spread qualification gate.** The
  reviewer flagged that qualifying a spread on its unhaircut mid credit (`_gate_credit`) overstates
  what a retail limit order on a thinner NIFTY 50/100 name will actually fill at. Added
  `CREDIT_SLIPPAGE_HAIRCUT_PCT = 12.5` (centre of the reviewer's suggested 10-15% range) applied only
  inside `_gate_credit`'s pass/fail threshold -- the displayed `net_credit`, position sizing, score and
  the stop-loss/profit-target prices all still read the real, un-haircut mid from `_build_spread`, so
  the card never shows a number the trade didn't actually offer. Verified with a standalone test
  (`test_slippage_haircut.py`, 4 cases): the haircut lowers the gated credit without mutating the real
  mid; a spread that cleared the raw 15% floor but not the haircut-adjusted one is now correctly
  rejected; a spread with real margin above the floor still passes; an out-of-range config value is
  clamped rather than inverting the gate.
- **`hub/expiry_theta.py`: a settled-session log for the 0-DTE module.** The reviewer's verdict on the
  expiry-morning iron condor was explicit: keep it at 1 lot (already true) "as a live paper-trading
  exercise until you have accumulated at least 50-100 settled sessions of recorded execution data" --
  but nothing previously recorded what happened to a suggested condor after the fact; `STATE_FILE` is
  overwritten by the next session's suggestion, so last Tuesday's outcome was gone the moment this
  Tuesday's first run wrote a new one. Added `_archive_stale_session()`, called at the top of `main()`:
  when a new day's run notices `STATE_FILE` holds a prior session, it appends that session's last
  intraday read (status/verdict/cost-to-close, from whatever `OUT_FILE` last recorded that day) to a
  new `state/expiry_theta_log.json`, before this run's fresh suggestion overwrites the state file.
  Deduplicates by date, so re-running the same morning never double-logs. Explicitly labelled as "last
  intraday read, not a confirmed end-of-day settlement" in every row -- this module runs three times
  during market hours, not at the close, so a true settlement price is never actually known. Syncs
  automatically via `hub/site_data.py`'s existing `state/*.json` glob; no workflow change needed.
  Verified with a standalone test (`test_expiry_theta_log.py`, 5 cases): archives a stale session with
  its last read; never touches today's own in-progress session; two runs on the same new day log the
  stale session only once; a first-ever run with no state file is a quiet no-op; a session still gets
  logged (with nulls) if `OUT_FILE` has already moved past it.

### Stock library: found the 8 Oct quota corruption is much larger than first thought, repair tool added
- Checked the admin dashboard's Library tab for real -- **1,401 of the 1,896 published entries (74%) are bare `{"symbol", "error"}` placeholders**, not real company data: every one carries the exact "429 Client Error: Too Many Requests" error the 8 Oct quota-exhaustion incident produced before `_is_quota_exhausted()` stopped a batch cleanly on its first 429 instead of writing garbage for the rest of the universe. The corrupted range is one contiguous block (confirmed by paging the admin dashboard: real data for the first ~495 companies by rank, then 0/0/0/0% straight through to the end) -- several separate pre-fix batches' tails, accumulated over days, not one single incident.
- Normal weekly batching would eventually walk back through this range and fix it on its own, but the cursor had already moved past it by the time this was checked today -- a full ~2,570-company cycle away, weeks at the current cadence, not acceptable for data this broken.
- Added a one-off `fix_cursor_for_corrupted_entries()` to `hub/library.py` (`python -m hub.library --fix-cursor`): found every entry with an error and no `cells` (the exact corruption signature) and moved `cursor_next` back to the earliest one's position in the current universe order. Touches only the cursor, not the entries themselves -- each gets properly overwritten, not deleted, when its batch turn comes around. Verified with a standalone mocked test (`test_fix_cursor.py`, 4 cases) before running for real.
- **Ran it 8 Oct via a one-off workflow** (`fix-library-cursor.yml`, `workflow_dispatch`, with a push-trigger fallback since the `gh` CLI's token here turned out to only have read access -- `git push` uses a different, separately-configured credential). Confirmed from the run's own log: `corrupted_count: 1397, old_cursor: 1896, new_cursor: 499`. The function and the one-off workflow were both removed afterward, same lifecycle as `diag.yml` earlier today -- this was a repair, not a feature.

### Phone app: a live, reproducible outage found and fixed (not just transient)
- Live, signed-in walk of the phone page's F&O/Multi-bagger/Desk screens found the whole data layer down: "Brief not available", "feed unavailable" -- live index quotes (a separate public endpoint) kept working, so the gate itself and the quotes ticker looked fine, but every signed-in screen was empty.
- Root cause: `relayPost()` (`docs/index.html`) POSTs to the relay for every signed-in data call (`app_data`, the single call that bundles feed/brief/context/stocks/fno/multibagger) with **no retry at all**. Confirmed via the browser's network log: 4 consecutive `app_data` POSTs all returned HTTP 404, while the relay's own GET `mode=quote` endpoint answered normally the whole time -- the exact same transient Google-side 404 already found and fixed today in five GitHub Actions workflows (daily.yml, expiry-theta.yml, live.yml, indicator-test.yml, threshold-test.yml), just never carried over to the one place a real visitor actually hits it.
- Fixed with the same 3-attempt backoff pattern already used in those workflows, now in `relayPost()` itself so every `app_*` call (sign-in code, verify, and the data bundle) benefits. No change to `relay/Code.gs`/`Admin.gs` -- this is a client-side-only fix, so it needs no manual redeploy, just the next push to `docs/`.

### Admin dashboard: live tab-by-tab audit, one real UX gap fixed
- Signed in and walked all six tabs (Status/Library/Parameters/Registry/Bulk deals/Back-tests) with real data -- all render correctly, including the Library tab's 1,896-row filtered table and the Registry tab's NSE-filing-to-alias candidate matches.
- **Tapping a library row to see its parameter detail looked broken but wasn't.** `showStock()` (`relay/Admin.gs`) correctly fills `#stockdetail`, but that div sits below the full 100-row page, and nothing scrolled to it -- on a long page this reads as "nothing happened." Added `scrollIntoView({behavior:'smooth'})` after both the success and error-row paths. Needs the relay redeployed by hand before it's live (`relay/README.md`).

### Three more "claims vs. reality" bugs found in a full business-logic audit
- **`rg/strategy.py`: the concentration-limit diagnostic's own expiry date was never read.** `config.CAP_DIAGNOSTIC_UNTIL` documents that past that date the diagnostic (`cap_suppressed`, which re-simulates `_apply_caps` three times over on every run) should stop and be replaced by a prompt to decide on `MAX_PER_SECTOR` permanently -- found 8 days past its own expiry with no change in behavior, because nothing ever actually compared the date. Added `_cap_diagnostic_rows()`: past the date, skip the simulation and surface the pending decision as a `DIAGNOSTIC_EXPIRED` row instead. Confirmed no user-facing impact today (`docs/index.html` never displays this diagnostic), but the code now matches its own documented intent. Verified with a standalone test (5 checks: runs normally before/on the expiry date, skips `cap_suppressed` past it, correct sentinel row, downstream count doesn't crash).
- **`hub/context.py`: one failing news feed used to discard every headline already collected from the other four.** `_headlines()` loops over 5 RSS feeds (CNBC and Investing.com have both been flaky); an exception from any single feed propagated out of the whole function, losing headlines the other working feeds had already returned -- contradicting this module's own stated "each source fails on its own" design, just at a finer grain than the top-level sources. Fixed so each feed fails independently; only a fully-failed run (all 5 down) still raises, so the daily brief correctly shows headlines as unavailable rather than silently publishing an empty list as if nothing had failed. Verified with a standalone test (one feed failing preserves the others' headlines; all feeds failing still raises).
- **`hub/narrate.py`: the promised "Gemini fallback" didn't exist.** `daily.yml`'s step is literally named "Daily brief (NVIDIA, Gemini fallback)", but the code only ever reached Gemini when `NVIDIA_API_KEY` was unset entirely -- a live NVIDIA outage with both keys present (the actual case this repo runs in) wrote an error message instead of falling back. Extracted `_write_gemini()` as a standalone function and restructured `main()` so Gemini is tried on any NVIDIA failure, not just a missing key. Verified with a standalone test (4 scenarios: NVIDIA fails, Gemini succeeds -- falls back correctly; NVIDIA fails, no Gemini key -- honest error; NVIDIA succeeds -- Gemini never called; both fail -- combined error message).
- Closed as confirmed-working-as-designed, not bugs, during the same audit: `hub/fno.py`'s gates and expiry detection, `multibagger.py`'s constants, `hub/bulkdeals.py`'s BUY/SELL matching (checked live against NSE's real CSV), the admin relay's media-type handling for large files, `docs/index.html`'s sign-in form and `APP_FILES` contract, and the vendored-but-intentionally-dormant `rg/tracker.py`/`rg/mtm.py` position-tracking subsystem (confirmed nothing in `hub/` imports either module).
- Deleted confirmed-dead code: `.github/workflows/kite-login.yml` and `diag.yml` (nothing reads the `KITE_ACCESS_TOKEN` secret any more; diag.yml's own header said to delete it once self-dispatch permissions were proven, which they now are), plus their orphaned dependencies `hub/sources/kite_login.py` and `triggers/diag.txt`.

### Expiry-day theta harvest (`hub/expiry_theta.py`, EXPERIMENTAL, UNVALIDATED)
- New, deliberately separate module from `rg/strategy.py`: a NIFTY iron condor opened on its own weekly expiry morning, profiting from that day's rapid time decay. The stock credit-spread screen has a hard 30-DTE floor and force-closes at 21 DTE specifically to stay out of this window (severe gamma risk); this trades exactly the window that choice avoids, so it is a genuinely different risk profile, not a variant of the existing screen.
- Short strikes are placed at least 3x NIFTY's own realized daily volatility from spot (`state/prices.json`, free), not a fixed percentage -- data-driven, same convention as the rest of this file. Credit-to-width gate is stricter than the daily F&O screen's (0.15 vs 0.10), stop-loss tighter (1.5x credit vs the 30-66 DTE screen's 2.0x), fixed 1-lot sizing -- conservative on every axis given this is unvalidated.
- Runs three times on NIFTY's expiry day (10:00, 12:30, 14:45 IST) via a new `expiry-theta.yml` workflow: morning suggests a trade (same-day state persisted to `state/expiry_theta_state.json`, synced like any other state/ file); the later two runs read the same position's live cost-to-close and give a hold/exit verdict from the stop-loss/profit-target gates, instead of screening again. No order is ever placed by the script -- same as every other suggestion in this codebase, the owner trades manually.
- No backtest exists or is possible without intraday historical options data this repo doesn't have -- unlike the rest of the daily job's output, this has not even been checked against the past. Every output carries an explicit EXPERIMENTAL/UNVALIDATED disclaimer; treat it as a hypothesis, not a track record.
- Verified with a standalone test against a fabricated option chain and NIFTY price history (mocked Kite client, no live calls): no-op on a non-expiry day, a sane new suggestion on expiry morning (4 legs, positive credit, stop-loss above profit-target), and a correct hold/exit management read on a same-day re-run.

### Closed three more roadmap items: 10th-4th analytical tools, working capital, sector P/E history
- `hub/tools/more_tools.py`: the four analytical tools missing since the original "ten analytical tools" request (six were built first) -- `macd_cross` (medium-term EMA momentum), `bollinger_reversion` (20-session mean reversion, longer than `rsi_reversion`'s RSI(14)), `momentum_10d` (medium-term continuation, distinct from `short_reversal`'s 1-day reversal and `drift_252`'s full-year drift), `turn_of_month` (day-of-month seasonality, distinct from `weekday_bias`'s day-of-week seasonality). Auto-registered via the existing plugin loader; the engine already defaults an unseen tool to `DEFAULT_WEIGHT`, so nothing else needed changing.
- `working_capital_days`/`working_capital_change`: were marked "available" but never implemented. Implemented with the same defensive multi-candidate field-name guess already used for `dividend_paid` -- a wrong guess stays a gap, never a fabricated figure.
- `sector_pe_vs_history`: genuinely cannot mean anything without a persisted sector-P/E time series, which didn't exist. Started one (`state/sector_pe_history.json`, one point per batch per sector); the comparison activates only once 8 observations have accumulated. Registry status set to `collecting`, matching the existing bulk-deal parameters' convention.
- Fixed two stale `README.md` claims ("F&O picks (not connected yet)", "multi-bagger screen (not connected yet)") -- both have been live for days.

### Fixed a real multibagger-scoring bug found while investigating live batch numbers
- Two consecutive live batches (617 companies combined) reported `multibagger_batch_written: 0` -- every company failed to produce a multi-bagger score. Found and fixed an unguarded zero-price division: several of today's new price parameters (`ret_1m/3m/6m/12m`, `from_52w_high/low`, `rel_strength_vs_index`) divided by a specific historical close or window extreme without checking it was nonzero, plausible across 2,572 companies including illiquid/suspended micro-caps. Also added `batch_error_count`/`multibagger_failure_sample` diagnostics to the log output, so a future zero-written batch is diagnosable from the GitHub Actions log directly.

### Privacy: phone app sign-in, and all working data moved to the private repo
**Phone app sign-in**
- **The phone page now asks for the same six-digit email code as the admin dashboard** (ten-minute code, one per minute, six-hour session kept on the device). It posts to the relay (`mode=app_code`, `app_verify`, `app_data`; text/plain body, so no CORS preflight) because it is a separate web page and cannot use `google.script.run`. Settings has a **Sign out** button. Live index quotes in the ticker stay public and show before sign-in.
- **A wrong code five times cancels the code**, for the dashboard and the phone app alike; previously a code could be guessed without limit within its ten minutes.
- One data call (`app_data`) returns every file the page needs; the relay fetches them from the private repo in parallel (`UrlFetchApp.fetchAll`) with the existing read-only `ADMIN_READ_TOKEN`. No new secret or script property.
- Service worker cache bumped to `market-hub-v10` so phones pick up the new page.

**Data moved out of this public repo** (new `hub/site_data.py`)
- `docs/data/*.json` (feed, brief, context, stocks, fno, multibagger, back-test and test summaries, bulk deals) now live in `market-hub-private/site/`. `live.json` stays public: index quotes only, the same as the relay's public `mode=quote`.
- `state/` (`state.json`, `prices.json`, `bulk_deals.csv`) now lives in `market-hub-private/state/`. The daily job no longer commits it here; its commit step now only saves `rg/data/sector_map.json` and `index_membership.json` (public index lists).
- Every job that reads or writes these files runs `python -m hub.site_data pull` after checkout and `push` at the end (daily, library, multibagger, indicator-test, threshold-test, backtest-multibagger). `push` sends only files that differ from what `pull` brought in, in one commit, and rebuilds on the new head if `main` moved, so the daily job and a library batch running together never overwrite each other's newer file. In daily.yml the pull is now required (no `continue-on-error`): without state the forecast would restart from nothing.
- The first pull of each folder seeds from this repo's last public copy (site: `13e3a83`; state: `2e10d3f`), so history carries over. New manual `site-data.yml` does that copy without running a job. A seeded file that a job did not change is only sent if the private repo still has no copy, so a slow job that also seeded can never replace a newer file with the old public one.
- Running locally now needs `python -m hub.site_data pull` first (with `PRIVATE_REPO_TOKEN`), or jobs start from empty state.
- Not private: anything committed before today is still in this repo's git history.

**Rollout (done 8 Oct)**
- Relay redeployed as **Version 19** on the existing deployment the phone page, the daily job and the Kite redirect use (`AKfycbye12r6…`, same `/exec` URL). That deployment had been on Version 8 (7 Oct 10:13), so this also put live everything since then that had only been deployed to the separate admin-dashboard deployments, plus the 8 Oct email alerts. The other five active deployments were not changed. Checked live: quotes still served; `app_data` without a session returns `session_expired`; a wrong code is refused.
- `site-data` run seeded `site/` (commit `4f58b7b` in the private repo). GitHub Pages now returns 404 for the data files; `market-hub-4dq.pages.dev` serves the sign-in page in their place.
- A stock-library batch (run 37730982115) was mid-run on the old workflow when the change reached `main`. It finished cleanly (no multi-bagger change to commit, so nothing was re-added here) and chained to the next batch (run 37737062142), which runs on the new workflow and fetched its data from the private repo.
- Verified before rollout, offline: the sync logic against a fake GitHub API (seed, changed-file-only push for both folders, concurrent update from another job, no-change run), and the page against a mock relay (send code, wrong code, sign-in, reload keeps the session, expired session returns to sign-in and clears the screen, sign-out).

### Stock library: BharatStock quota efficiency, merged with multi-bagger, more parameters actually computed
- **library.py and multibagger.py used to each fetch the same BharatStock financials independently, a day apart (library Saturdays, multibagger Sundays).** Can't cache the raw responses to bridge them -- BharatStock's licence forbids re-serving raw financial data to disk, which is why multi-bagger's own file header already says raw figures stay in memory only. Fixed the actual duplication instead: `hub/library.py` now computes the multi-bagger gate score in the same per-company loop, from the rows it already fetched for the 124-parameter screen, and publishes `docs/data/multibagger.json` itself (same shape, so the public site needs no change). `multibagger.yml`'s weekly schedule is removed (kept as a manual escape hatch); `library.yml` now also commits `docs/data/multibagger.json` to the public repo. Trade-off accepted: multi-bagger coverage now grows with library's own batches instead of finishing in a single same-day run.
- **Several parameters were marked "available" in the registry but were never actually computed.** `price_values()` only ever computed `ret_12m`/`from_52w_high`/`above_200dma`; `ret_1m`, `ret_3m`, `from_52w_low`, `volatility_60d` were silently never built despite the registry saying otherwise. Separately, `delivery_pct_20d` and `volume_ratio_20d` always read empty placeholder lists (`price_values(px, [], [])`), so they could never produce a value either. All now computed, plus `avg_turnover_20d` and `delivery_change`, from a new `fetch_price_history()` that captures volume/delivery-percentage from the same BharatStock prices response the old fetch discarded -- no new endpoint, no new call.
- **`rel_strength_vs_index`, `beta_vs_index` added using NIFTY 50 data already stored for free** (`state/prices.json`, the daily NSE bhavcopy job) as the benchmark -- zero extra BharatStock calls. The registry's own wording said "Nifty 500"; relabelled to say Nifty 50 honestly rather than silently claim a benchmark not actually used.
- **`dividend_paid` and `dividend_policy_change` added** from the annual financials row already fetched for `cfo`/`capex`/`fcf` -- field name is a best-effort guess (several candidates tried), same defensive pattern used throughout this file for uncertain BharatStock field names; a wrong guess just leaves it a gap, never a fabricated figure.
- **`sector_ret_3m`, `peer_group_growth_median`, `rel_strength_rank_sector` added** via a new sector-aggregation pass after each batch, using only data every company in the batch already has (ret_3m, profit_yoy, ret_6m) grouped by `sector_map.json` -- no new fetches.
- **`mf_schemes_holding`'s rule direction was backwards.** It rewarded 5+ mutual fund schemes already holding the stock -- but `multibagger.py`'s own ranking has always preferred *fewer* holders as a tiebreaker ("fresher names first"), since heavy existing fund ownership means the market already found the stock. Fixed to reward thin ownership instead, and added `mf_discovery_tier` (1 = fewer than 5 schemes, 2 = 5-20) so a stock crossing from tier 1 to tier 2 between batches is still flagged as a watch item instead of silently dropping out the moment it "becomes part of the crowd."
- `working_capital_days` was also marked "available" but was never implemented (no field names confirmed); corrected to `gap` rather than leave a false label. `working_capital_change` and `sector_pe_vs_history` (needs a persisted multi-year sector-PE history that doesn't exist yet) remain explicitly `to_build`/`gap`, not faked.
- `library.yml`'s weekly cron moved from 13:00 IST to 07:00 IST Saturday (was landing early afternoon, not morning).
- Fixed a real resumable-batching bug found investigating quota usage: `fetch_existing()` read the private repo's `library.json` via the Contents API, which only inlines file content below 1 MB -- above that (true after the first ~899-company batch) it silently returned empty content, failing JSON parsing and resetting the cursor to 0, discarding every prior batch's work. Three batches this week repeated this before it was caught. Fixed with a fallback to the Git Data API's blob endpoint, which has no such limit.

### Email alerts for new "discovery" stocks (`hub/alerts.py`)
- A stock newly in `mf_discovery_tier` 1 or 2 (thin mutual-fund ownership) **and** passing at least 60% of its testable library gates (minimum 10 gates tested, so a data-starved stock can't trigger one) now sends an email via the existing Kite-login relay -- no new email service, reuses `RELAY_URL`/`RELAY_KEY` already in GitHub secrets, and sends to the same Google account the admin dashboard's sign-in code already goes to (`Session.getEffectiveUser()`).
- A symbol already alerted at its current tier doesn't re-alert every batch; a tier change (1 <-> 2) does re-alert, on purpose -- a stock's status moving is itself new information, and over-notifying was judged safer than silently going quiet on a stock that's slipping.
- Needs the relay's Apps Script redeployed by hand (`relay/README.md` has the exact steps) before it can actually send -- Apps Script isn't deployed from GitHub.
- Verified with a standalone test (fabricated stocks/tiers, no network): strong+thin-ownership stocks fire, weak-fundamentals and too-little-data stocks don't, repeat alerts at the same tier are suppressed, a tier change fires again.

### Daily job reliability
- Today's scheduled run failed in 41 seconds: the Kite-token relay call returned a generic Google "Drive: Page Not Found" page instead of a JSON response, even though a check moments earlier confirmed a valid token for the day. A transient Google-side glitch, not a real missing token or a code problem. Added a 4-try retry with backoff to that call; re-ran manually and it succeeded immediately.
- **Audited the rest of the daily pipeline for the same bug class.** `store.refresh_prices()` deliberately raises rather than write a partial price day ("no partial writes" is correct), but the underlying fetches had no retry at all, so a transient blip in either would trigger that intentional hard-stop and skip the entire rest of the day (F&O, market context, the brief, bulk deals, admin publish, the final commit — none of it). Fixed: `hub/sources/nse.py` and `hub/sources/kite.py` now retry a genuine fetch failure up to 4 times, without retrying (or swallowing) a real negative result — a 404 holiday, or Kite's "symbol not found." Verified with injected failures: recovers from a transient blip, doesn't waste retries on a real negative, still raises after a persistent failure.
- `daily.yml`: the "F&O suggestions" and "Collect today's bulk deals" steps were missing `continue-on-error`, unlike every other non-essential step in the same workflow — their failure was silently skipping bulk deals/admin-publish/commit (bulk deals' failure skipped admin-publish and the commit). Added.

### F&O stock screen: fixed two rejection-reason mislabelings, then the credit gate itself
- The Desk tab's duplicate, stale "Multi-bagger screen: Not connected yet..." stub was removed (the real tab already existed and was accurate; this one was leftover and wrong).
- Track record panel was showing 100%/0% hit rates computed from a single settled outcome. The direction-hit scoring itself checked out correct (a real sign-agreement test, not a "band trick"), but a percentage from N=1 isn't a track record — added a `MIN_N = 20` gate: a horizon with fewer settled outcomes shows "–" instead of a number, with a one-line note.
- `stockScreen()`'s rejection breakdown dumped everything that wasn't "earnings" or "IV rank" into one bucket hardcoded as "Delivery below the 40% gate," when most of those names were actually rejected for zero/low net credit. Rewrote with real per-reason categories (earnings, IV too low, IV not measurable, delivery, zero credit, credit-to-width too thin, short strike not past the OI wall, bid-ask too wide, POP too low) shown as proper symbol/value tables instead of one paragraph of prose.
- That rewrite had its own bug: it classified a stock's *whole* rejection detail string as one category by matching substrings anywhere in it, so a stock rejected on the call side for one reason and the put side for another got merged into a single (often wrong) bucket, and "low reward" (`% of width <`) collided with "zero credit" (`pays nothing`) on the same substring. Fixed by splitting each detail string at the actual leg boundary (`; call-side...`) before classifying each clause independently, verified against the real data until every category's count summed correctly and known multi-reason stocks (ADANIENT, KOTAKBANK, RELIANCE) showed under each of their genuine reasons, not a merged one.
- **The credit gate itself was silently rejecting real, tradeable spreads.** `USE_WORST_CASE_CREDIT` (a deliberate fix from 17-Aug for a real CIPLA incident where a spread priced to a negative worst-case credit) was gating *whether a trade qualifies at all* on the worst-case fill (both legs crossing the spread, i.e. a market order) — not just the reported return-on-risk headline. Three days of history showed exactly 1 qualifying trade total while India VIX sat at 13.6–13.95; several names (ADANIENT, BEL, ETERNAL and others) had a genuinely positive *mid* credit the whole time and were being discarded as "no trade." The gate now always reads the mid credit (the price a limit/combo order is meant to achieve — the same basis already used for sizing, scoring and the stop-loss/profit-target prices); the original CIPLA safety concern is preserved as an explicit `fill_risk` flag on the card ("needs a limit/combo order near mid — a market order may not fill this credit") instead of silently dropping the trade.
- The stop-loss and profit-target exit prices (`stop_loss_debit`, `profit_target_debit`) were already computed by the screening engine for every qualifying trade but never shown anywhere. Now displayed on each recommendation card, along with fixing a pre-existing display bug where the card read `r.credit`/`r.pop` — fields that never existed in the data (the real keys are `net_credit`/`pop_pct`) — so credit and POP always rendered as "–" even for a qualifying trade.

## 2026-10-07

### Stock library (hub/library.py, hub/parameters.py, private repo)
- Full build: a 124-parameter registry (`b6768c2`, `8fed6f3`) and a scoring engine that gives every stock a met/not-met/not-testable verdict per parameter, with the literal rule shown (`6b8d686`). Universe is every NSE EQ/BE equity (2,570 names), not just Midcap150+Smallcap250; ACC is included (`60bda68`). Output goes to the private repo `market-hub-private` (`library.json`), never the public site, since it holds BharatStock-derived figures.
- **Root cause found and fixed: the first run showed real data for only 2 of 2,570 companies.** The shared page-fetcher raised immediately on any non-2xx status, including 429, so a single rate-limit hit silently killed that company's entire entry (recorded as a bare error, not partial data). Added a 4-try backoff (2s/4s/6s) (`bc94edf`). A fast 10-company sample test (`hub/diag_library_sample.py`, `dd80108`) now checks a fix in under a minute instead of a 25-70 minute full-universe run.
- Cash-flow parameters (`cfo`, `cfo_to_pat`, `cfo_margin`, `cfo_growth`, `fcf`, `capex_to_sales`) were always "not testable": BharatStock fills `cash_flow_operating` and `capex` only on annual financial rows, never quarterly, but only quarterly data was ever fetched. Added a separate annual-financials fetch; the same fix applied to the multi-bagger screen's `cash_backed` gate, which had the identical bug (`64cdc9e`, `67db96e`).
- PE, PB, price/sales and market value added, computed free from fields already fetched (shares outstanding = paid-up equity capital ÷ face value, from the financials endpoint) rather than BharatStock's `ratios` endpoint, which turned out to be unreachable (`f9ab27e`; see below).
- Promoter holding %, and its quarter-over-quarter and year-over-year change, added from NSE's own `corporate-share-holdings-master` API — confirmed reachable from GitHub Actions, no cookie workaround needed beyond a plain homepage GET first (`8d3a1f3`). Revised/duplicate filings for the same quarter are de-duplicated by broadcast date before computing change.
- BharatStock's `shareholding`, `ratios` and `corporate-actions` endpoints 429 on every attempt, with or without backoff — not a burst issue, almost certainly not included in the current plan tier. Flagged for the owner to check; not guessed around.
- Dashboard: added pagination to the Library tab (100 per page, 1–2,570) (`f438aab`), and the stock-detail panel now shows the actual error text for a failed company instead of a blank panel (`268b835`).
- **BharatStock's daily quota (10,000 requests, plan "developer") was fully exhausted** by the day's testing — confirmed via the 429 response body itself (`{"message": "Daily rate limit of 10000 requests exceeded...", "resets_at": "2026-10-08T00:00:00+00:00"}`), not guessed. A fast 10-company test (`hub/diag_library_sample.py`) caught this in under two minutes instead of discovering it 70 minutes into a full run.
- **Resumable batching, chained automatically.** Even on a healthy quota, one GitHub Actions run cannot finish the ~2,570-company universe once real calls are happening instead of instant-failing (about 300 fit in the 70-minute time budget). `hub/library.py` now reads `cursor_next` from the last published `library.json`, resumes from there, and merges its batch into the prior stocks instead of overwriting the file. `library.yml` dispatches itself again via `GITHUB_TOKEN` (permission confirmed with a one-hop test first) until a full pass completes — no more waiting a week between Saturday cron fires. A one-time schedule entry fires the first clean batched run at 00:05 UTC / 5:35 AM IST on 2026-10-08, right after the quota resets.
- Promoter data taken one step further, all free from NSE, no BharatStock dependency: `public_float` (NSE's summary API already returned it alongside promoter %, just wasn't read), and `fii_holding`/`dii_holding`/`pledge_pct` from each filing's detailed XBRL (confirmed field names against a zero-pledge company and a company with an active pledge — the zero case is a boolean flag in the filing, not an omitted fact treated as a guess).
- `dividend_yield` and `buyback_flag` added from NSE's corporate-actions feed (free text subject lines like "Dividend - Rs 6 Per Share", parsed with a regex; a subject that doesn't match is skipped, not guessed).
- Trend parameters added on the same free NSE data, reusing filings already fetched: `promoter_holding_change_3q` (no extra fetch at all), `fii_change_qoq`/`dii_change_qoq`/`pledge_change` (one extra XBRL fetch for the previous quarter and a year-ago filing, via a new `institutional_targets()`).
- **Named-holder extraction and investor-registry matching.** NSE's XBRL shareholding filing discloses public shareholders above the 2-lakh nominal-value threshold by exact legal name and share count -- confirmed the SEBI taxonomy gives these a distinct element name from promoter-family members (a real filing with both in the same document parses correctly, so a promoter's spouse is never picked up as an independent public holder). Matching against `hub/registry.json` is name + word order (tolerates a filing's middle name, no fuzzy spelling correction) and is evidence to review, never an automatic confirmation: `registry_holders`/`registry_new_entrants` only count investors whose registry status is already `confirmed` (all 23 are `unconfirmed` today, so these are honestly 0 everywhere until reviewed). Every match is published as a per-symbol review list (`investor_matches`) and shown on the admin dashboard's Registry tab. `holder_count_change` and `top10_holding_change` added from the same already-parsed holder lists, no new fetch.
- Refactored the XBRL reader so institutional facts and named holders share one download of the same filing instead of fetching it twice.
- `holder_count_change` and `top10_holding_change` added from the same already-parsed holder lists (no new fetch): change in the number of publicly disclosed (>2-lakh) holders, and change in the ten largest disclosed holders' combined stake.
- `sector_news_count` and `regulatory_events` closed via Google News' public RSS search, computed once per sector (17 NSE sectors) per batch and shared across every company in it. PIB's own RSS turned out to be Hindi-only and not ministry-specific (tested live, dead end). Coarse and keyword-based, not backtested — real and verified to discriminate across all 17 sectors (7–100 for news, 6–97 for regulatory), but the pass/fail thresholds are a written judgment call.
- Parameter registry coverage: 74 → 101 of 124 parameters now have a confirmed source. What's left (`dividend_paid`, `sector_ret_3m`, BSE-only companies) either needs BharatStock's quota to reset or a structurally blocked source.

### Phone app (docs/index.html)
- FII/DII institutional-flow panel didn't say whether the figure was live or stale. It's NSE's own provisional figure for the previous session's settled cash-market trades, published once a day, not live — the date was already in the data but discarded when reducing to net values. Now shown in the panel header (replacing a redundant "₹ crore" label, since each row already shows "cr"), with a one-line note underneath.

### Admin dashboard (relay/Admin.gs, private, email-code login)
- Built from scratch: six-digit email code (ten minutes, one per minute), six-hour session, tabs for Status/Library/Parameters/Registry/Bulk deals/Back-tests (`ba7aa98`, `c428b7c`). Data read from the private repo via a Contents-API read-only token, not the legacy Drive relay (`3072e0d`, `4f75dd6`).
- Library tab: search, sort, minimum-met/minimum-data-quality filters, filter by one parameter's result (`78a171b`); fixed a quoting bug that broke the whole page's script (`33b3957`).
- Visual redesign: color palette, card layout, status badges (met/not-met/not-testable/available/gap color-coded), proper toolbar (today, unlogged commit — see `relay/Admin.gs`).

### Daily job fixes
- Admin-summary publish step was still reading the old relay environment variables after the switch to the private-repo publisher; fixed to pass `PRIVATE_REPO_TOKEN` (`08f2f11`).
- **Stale intraday price lock-in.** If the Kite-login trigger fires the daily job mid-session (owner logging in before 15:30 IST close), Kite's "today" candle is a partial-day value. The old incremental price-fetch logic stored it under today's date and never revisited it, because the next run's starting point always moved past any date already present — the wrong mid-session value for SENSEX would have stayed final forever. Fixed: today's entry is dropped and re-fetched every run, so it only becomes final once a run actually happens after the close (unreleased fix, `hub/sources/prices.py`).
- NIFTY/BANKNIFTY bhavcopy confirmed working as intended: it shows the latest *published* trading day, which lags by one day until NSE releases the current day's file after close — not a bug.

### Multi-bagger (hub/multibagger.py)
- ACC exclusion removed; every NSE EQ/BE equity scored (`60bda68`).
- 70-minute time budget with checkpoints every 200 companies, so a run near the 90-minute job limit never loses all its work (`9be621d`).
- Same 429-retry and annual-financials fixes as the stock library, since both share `hub/multibagger.py`'s fetch functions.

### Bulk deals and investor registry
- Daily bulk-deal collector from NSE's archive CSV; client names are kept only when they match a `status: confirmed` registry entry, otherwise stored as `OTHER` (`e17354e`). No free historical source exists, so history only accumulates from 2026-10-06 forward.
- Investor registry seeded with 23 researched "marquee investors," all `status: unconfirmed` until a filing or bulk-deal match confirms one.

## 2026-10-06 (late)

Changes since the night entry. Commit references are on `main`.

### Multi-bagger (hub/multibagger.py, docs/data/multibagger.json)
- New screen for Midcap 150 and Smallcap 250 names, on BharatStock quarterly financials. Gates: revenue growth above 10%, profit growth above 15%, profit growth in at least 6 of the last 8 quarters, operating cash at least 0.8 times profit. A gate with missing data is listed as a gap, never a pass. Publishes derived scores and gates only. (`f46f6e8`)
- Derived promoter trade signal from insider trades (signal only, not a gate). (`2da32a3`)
- Mutual fund counts per stock: schemes holding, added, reduced. No scheme names are published. (`26966bc`)
- Multi-bagger tab in the phone app. (`1e529c0`)
- Back-test: manual workflow, summary statistics only (`e6df6f7`, summary in `f2c43c7`). Financials are used 60 days after quarter-end, so no later information leaks in. Caveat: survivorship bias from today's index members.
- BharatStock test workflow removed once the screen was verified (`e3476b1`).

### Indicator test (hub/indicator_test.py, manual workflow)
- Tests NIFTY and BANK NIFTY direction signals over five sessions. The first 60% of history selects, the last 40% tests. A signal is listed as shown to work only if it beats the baseline on both halves with a z above 1.64 on the test half. (`a0e2595`, summary `63f6e68`)
- Kite history is fetched in chunks under the 2000-day limit. (`dfd7e16`)

### IV-rank threshold test (hub/threshold_test.py, IV history)
- IV history extended: Aug 2023 to Jul 2025 prepended (`9b5a30b`), and 20 Aug to 6 Oct 2026 appended from NSE bhavcopy (`89e2609`). Both list and dict file formats are read.
- Threshold test: breach rates and average premium by IV-rank band and threshold (20, 30, 40, 50, 60), selection and test halves. Summary only. (`1832fa2`, `02705e4`, `e3ca6c0`)

### Nifty 50 option screen (rg/, F&O tab)
- The delivery-rule rejection now states the exact reason for each name. (`a186fe2`)
- Estimated results dates no longer block a trade; they are shown as "results date not confirmed". Confirmed dates still block. (`5e354cc`)

### Daily job (.github/workflows/daily.yml)
- Save step rebases and retries if main moved during the run. (`d9a29f3`)

### Option-close research (not in the repo)
- Spread simulation on NSE option closes, Aug 2023 to Oct 2026: 4,521 trades, average return on risk −5.1%, win rate 57.6%. The IV-rank 30 gate did not separate outcomes. Put spreads are the weak side. Results are in the scratchpad, not published. Limits: closing prices, assumed 10% slippage, one structure, overlapping trades.

## 2026-10-06 (night)

Changes since the evening entry. Commit references are on `main` unless noted.

### Phone app (docs/index.html)
- Brief tab rebuilt as a graphic summary: six tiles (gold, crude US$, USD/INR, India VIX, S&P 500, Bitcoin US$), bars for moves, bars for FII and DII cash flows, and the written brief behind a toggle. Index figures are not repeated, since the ticker shows them. (`e425bd7`, `7688e84`, `08d582f`)
- Settings is a gear icon only. The logo is larger (44 px). The top bar clears the phone's status bar. Quote figures are bolder. (`e425bd7`, `16221e5`)
- Tab bar: icons with labels (Home, Brief, F&O, Desk). (`16221e5`)
- F&O tab now shows the Nifty 50 stock option screen under the index suggestions: a summary, the trades (if any), why names were rejected, and the rejected names grouped by reason. (`5d1919a`)
- Gold, crude, USD/INR and India VIX redraw on each live quote, using the relay values when present and the daily snapshot otherwise. (`1027f76`)
- Bitcoin US$ from CoinGecko's public API (no key), refreshed with the quotes. (`08d582f`)
- Tile text wraps, so dates are not clipped. (`08d582f`)

### Market data (hub/context.py, hub/sources/commodities.py)
- USD/INR live from Kite's nearest currency future (CDS), with the ECB reference rate as fallback. (`95df99d`)
- India VIX from Kite. (`7688e84`)
- WTI from Alpha Vantage (`a72fc4c`). Its latest price is 29 Sep 2026, so it is no longer on the page.
- Crude in US$ for today, derived as MCX crude (₹/bbl) divided by the live USD/INR rate. It is labelled as derived. (`027d32a`)
- Alpha Vantage free tier: 25 requests a day and 5 a minute. The daily run uses one request. Each manual run also uses one.

### Relay (Apps Script)
- Quote endpoint now also returns gold, crude and USD/INR contracts (nearest expiry, from Kite's public instrument lists, cached 6 h) and India VIX. (`1027f76`)
- New version deployed by the owner (version 5, Manage deployments). Checked: the live quote returns the extra fields.
- The web address is unchanged.

### Nifty 50 option screen
- Merged from `stocks-port` into `main` (`5c5419c`), after resolving conflicts in the daily workflow, `.gitignore` and the generated data files (main's versions kept).
- Live run on `stocks-port` (run 37477650063): all steps passed; 0 trades; most names blocked by earnings inside the contract window.
- Open: the IV history still ends on 19 Aug 2026, so the IV-rank check uses old data. The August 2025 to today pass is still to do.

### Multi-bagger screen (not on `main`)
- Still ranks on data to March 2025. The NSE structured results feed stops at December 2024, so the June 2026 quarter must come from the result PDFs.
- Pilot: ACC's June-quarter board outcome is a readable text PDF. The pilot (20 names) is running in the background; the match rate will be reported when it finishes.
- The dedicated agent was rate-limited and is now resumed with the June 2026 target, the pilot, and a management-direction section (board and shareholder meeting outcomes).

### Owner decisions recorded
- Earnings gate on the Nifty 50 screen: kept.
- Multi-bagger Core rule: loosened version kept (no failed gate and at least four passes).
- Multi-bagger local data: excluded from git (`7c69a8f`).
- Crude: real time from MCX, converted at the live rupee rate. No free same-day WTI source yet.

### Still open
- Multi-bagger: June 2026 parser, pilot match rate, Screener cross-check, then all 401 names.
- Nifty 50 screen: IV history from Aug 2025 to today, and the backtest on it.
- Same-day WTI: no free source yet.
- US indices: one day old (FRED).
- Kite login each morning, before the 16:30 run (owner).
- Confirm the relay setup check with the real key in the next daily run.
- Confirm the trade-row fields in the F&O tab against the first real trade.

## 2026-10-06 (evening)

Five changes since the last changelog update.

### Phone app (docs/index.html)
- Bottom tab bar now has icons with labels (Home, Brief, F&O, Desk). The icons are inline SVG, so nothing new loads.
- The header clears the phone's status bar and notch (`env(safe-area-inset-top)`), so the top bar is no longer partly hidden.
- The logo is back in the header.
- The status line is readable normal text, not small grey monospace, and it can wrap.

### Relay (Apps Script)
- Setup check (`mode=check`) now requires the key. Without it, the relay returns only `{"error":"forbidden"}`. Commit `814e291`; a duplicate `relayKey` declaration was fixed in `5831f83`.
- The new code was pasted into the Apps Script editor and deployed as a new version, by the owner, through Manage deployments. The URL is unchanged. Checked: the relay returns "forbidden" without a key and still serves quotes.

### Nifty 50 option screen (stocks-port branch)
- Pushed to `stocks-port` (`cd10281`) by the owner from the agent's worktree. `main` is unaffected.
- Live run on `stocks-port` (run 37477650063) passed every step. Mode: live, India VIX 13.61, universe 50 names.
- Result: 0 recommendations, 50 rejected. Most rejections come from earnings falling inside the contract window (results season, expiry 23 Nov 2026). The screen's rule is to avoid earnings inside the cycle.
- Open: the IV history still ends on 19 Aug 2026, so the IV-rank check uses old data.
- Decision for the owner: keep the earnings gate as it is, or loosen it.

### Still open
- IV history from August 2025 to today.
- Multi-bagger screen: owner decisions on the Core rule (loosened, kept), PDF parsing for results after December 2024, and excluding the 105 MB data folder from git.
- Kite login each morning (owner).
- Confirm the relay's setup-check output with the real key in the next daily run.

## 2026-10-06 (later in the day)

### Prices and the daily job
- **Official closes.** NIFTY and BANK NIFTY closes now come from NSE's official daily index file. Kite is used only for SENSEX and for live quotes. The old source used Kite's day candle, which could hold a mid-session value.
- **Wrong closes corrected.** The job had stored 22,687.0 (NIFTY) and 55,179.45 (BANK NIFTY) for 6 Oct. Official closes are 22,776.10 and 55,128.40. The wrong closes and the predictions built on them were removed, and the next run rebuilt them.
- **Run time moved to 16:30 IST** (cron `0 11 * * 1-5`), after the close and after NSE publishes the file. It was 15:45 IST before.
- **Relay token step fixed.** An edit had dropped `-L` from curl, so the relay's 302 redirect was not followed and the run failed. Restored in commit `1e7700f`. Run 37469038868 failed for this reason.

### Brief
- Adds FII/DII cash flows (NSE), USD/INR (ECB reference rate), S&P 500, Dow, Nasdaq and WTI crude (FRED, needs the `FRED_API_KEY` secret), MCX gold and crude futures (Kite), and news headlines (RSS).
- New prompt with fixed sections. It says "not available today" rather than filling gaps.
- Each index's estimate is compared with the actual close, and the brief says whether the close fell inside the range.
- The brief now has its own tab.
- Model output limit raised to 6,000 tokens (`max_tokens`).

### Relay (Apps Script)
- Added `mode=check`, a setup check that reports which script properties are set, their lengths, and whether the key matches. It never returns values.
- The token response now names the exact failure: RELAY_KEY not set, key mismatch with both lengths, or no token for today with the stored date.
- The token step in `daily.yml` prints the same diagnostics (names, lengths and HTTP codes only) before fetching the token.
- **Open:** `mode=check` is public. It reveals which properties exist and their lengths, not their values. It should require the key. This is not yet fixed in the deployed script.

### Phone app (docs/index.html)
- Settings gear on the home page. It holds the Kite login link and a note on the 2FA step. The 2FA code is not entered in the app, and no password is stored.
- Layout rebuilt as a desk-style app: ticker strip, one panel per index, four bottom tabs (Home, Brief, F&O, Desk), no horizontal scrolling.
- Track record, method and the NIFTY chart moved to the Desk tab. Band-multiplier and tool-weight charts removed.

### Research
- **IV-rank test (copied history, Aug 2025 to Aug 2026).** Breach rate, the share of 21-day moves beyond one standard deviation of implied, was 35% at IV rank below 30 and 13% at 70 and above. One year only, overlapping windows, and ATM IV rather than spread prices. Not conclusive.
- **IV backfill** for 1 Aug 2023 to 31 Jul 2025 from NSE bhavcopy, running in scratch space. Not yet merged into the live `iv_history/`. A final pass from Aug 2025 to today is still needed.

### Nifty 50 option screen (not pushed)
- Ported from `rg_option_selling` into `rg/`, with `hub/stocks.py` and `STOCKS.md`. Lives in worktree `agent-adbbfe36a8ef347ea`, branch `worktree-agent-adbbfe36a8ef347ea`, uncommitted.
- Offline replay on the 19 Aug 2026 chain ran cleanly: 2 recommendations from 50 names. The live Kite path has not run.
- The push to `stocks-port` was blocked by the safety check (copied data folders flagged). Waiting on the owner.
- The copied IV and price history end 19 Aug 2026, so the screen is not on current data yet.

### Multi-bagger screen (in progress, not pushed)
- Worktree `agent-aeb30a28c5495613a`. Has `hub/multibagger/` with collection, NSE client, screen and Screener cross-check modules. No method note or test report yet.
- Parameters changed to a two-list design: a core list with practical gates, and an early list for inflection signals. The back-test is still to run.

### Still open
- Push the brief, settings and layout changes (on `main`, pushed).
- Paste the relay setup-check change into Apps Script and deploy a new version.
- Require the key for `mode=check`.
- Confirm the redirect URL in the Kite developer console.
- Start a run to check gold and crude and the new closes.

## 2026-10-06

### Login (Kite) changes, in order
1. **Client ID fixed.** The Active Kite app had no Zerodha Client ID, so Kite answered "user is not enabled for the app". The field is now `EZQ363`. A partial value (`EZQ36`) had been saved earlier and was corrected.
2. **Redirect URL moved to the relay.** The Kite app's redirect URL points to the Apps Script web app (`/exec`), not to the GitHub Pages `kite.html` page. The Kite login now lands on the relay, which exchanges the one-time `request_token` for the access token.
3. **Relay stores the token.** The relay saves `KITE_ACCESS_TOKEN` and `KITE_TOKEN_DATE` in Apps Script's private properties. The token never goes into the public repo or public pages.
4. **Daily job fetches the token from the relay.** Each run calls `?mode=token&key=RELAY_KEY`. If the key doesn't match the relay's `RELAY_KEY`, the relay returns `{"error":"forbidden"}` and the run fails at the token step. This happened in runs #3, #7 and #8 and again in #12, before the key was re-entered.
5. **Relay quote endpoint.** `?mode=quote` returns NIFTY, BANK NIFTY and SENSEX last price, previous close and change. It is public by design and never returns the token. Results are cached for 10 seconds. The phone page reads it on every refresh and falls back to a saved file if the relay is unavailable.
6. **Auto-start after login not working.** The relay tries to start the daily run with `GH_PAT`, but that token lacks **Actions: Read and write**, so it reports "daily run did not start". The 15:45 schedule still runs the job, but GitHub's scheduler has not fired it in practice. Runs so far were started by hand.
7. **Old GitHub-side login still present.** The `kite-login` workflow (paste a token into GitHub) still exists. It is no longer the intended path.
8. **Key exposure.** On 6 Oct, a screenshot of Apps Script's script properties showed the Kite API secret, the GitHub token and the relay key in full. The secrets should be rotated. Rotation is not confirmed.
9. **Key format.** `RELAY_KEY` values containing special characters (such as `$`) were the likely cause of the mismatch. The advice is letters and digits only, typed by hand into both places.

### Hosting and pages
- Phone app moved to a clear dashboard. Desktop shows the three indices side by side with today's estimate in the hero cards. Detail tables stack below.
- Service worker is now network-first, so the phone gets the newest page when online. The cache is only a fallback.
- Pull-to-refresh added. Dragging down from the top reloads forecasts, quotes and F&O.
- Quote label changed from "Live" to "Quotes as of [time]", because the data was not tick-by-tick.
- Cloudflare Pages deployment created at `market-hub-4dq.pages.dev`. It is **not gated yet**.

### Forecasting
- Bank Nifty added: config, live quotes, forecasts, F&O.
- Year-end horizon hidden on the page (the engine still computes it).
- Month-close now shows the range only, with no point call. The backtest showed the month model is no better than the "last close" baseline.
- Today's close estimate added to the feed and the hero card. It is an estimate from the prior close, not a stored pre-open record.

### F&O
- F&O module added (`hub/fno.py`): iron condors and directional spreads for the nearest and monthly expiries, using the forecast bands.
- Fixes after review: same-day expiry skipped, directional calls only on tight bands (≤1.5% half-width), iron condor requires credit ≥10% of wing width and short premiums ≥ ₹5.
- Data-only chain added for an expiry that settles today (±3% of spot, no trade suggestion).

### Daily brief (Gemini)
- Brief module added (`hub/narrate.py`). Model changed from `gemini-2.0-flash` (404) to `gemini-2.5-flash` (404: no longer available to new users) to `gemini-flash-latest`.
- Brief failures no longer stop the job. Retries on 429/503 with backoff.
- Gemini is currently returning 503 (high demand). The page now says "Brief pending" instead of showing the raw error.

## Earlier (summary)
- Forecast engine: six analytical tools, learned weights and bands, backtest, tracking.
- Hosting on GitHub Pages; daily job and manual triggers; feed JSON.
- Kite login via GitHub workflow (`kite-login`) and the `kite.html` redirect page; daily token paste.
