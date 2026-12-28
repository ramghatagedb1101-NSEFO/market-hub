# Build status and to-do

As of Sun 15 Nov 2026, ~23:00 IST. Start with the 14 Nov HANDOVER just below, then the dated notes (newest first),
`CHANGELOG.md` (newest first) and `CLAUDE.md`.

## Wed 23 Dec 2026: NSE prices from IBKR, Kite login optional (`hub/sources/ibkite.py`, `trader/pricefeed.py`, `relay/Prices.gs`)
- Stock option screen reads IBKR in market hours (SSH tunnel to the trading machine), Kite as fallback; the relay's
  live strip and a company price table come from the machine's feed when Kite has no login. Kite still needed for
  SENSEX, gold, crude, dollar, GIFT Nifty and SPAN margins (intraday charts come from IBKR on request). The evening job no longer stops
  without a login. Check: `?mode=ibcheck&key=...` on the relay; `bt-worker-setup.yml -f log_only=true` shows the feed.

## Thu 17 Dec 2026: weekly check-up email (`hub/checkup.py`, `checkup.yml`, Saturday 09:00 IST)
- First real one: Sat 19 Dec 2026. Check it arrived and reads right; `python -m hub.checkup --print` previews.

## Tue 15 Dec 2026: big market news on the card and by email (`relay/News.gs`, phone v100)
- Check over the next week: false alarms or missed big news; tune `NEWS_TOPICS_` / `NEWS_MIN_SOURCES_`.
  17 Dec 2026: tightened after a false alarm (1971-war anniversary pieces): exact outlet names, one business paper or
  wire required, history / opinion headlines skipped, conflict needs an act happening now.
  `?mode=news_now&key=RELAY_KEY` runs the check at once and lists what is kept.

## Thu 10 Dec 2026: stock option ideas kept, emailed, checked in market hours (phone v99, `option-ideas.yml`)
- Check Fri 11 Dec 2026: `option-ideas.yml` started at 10:07 and 14:07 IST by the trading machine; `site/stocks.json` "ideas" has
  fresh profit or loss; any new idea reached the email and the day's card. First settlement on the new rule: Tue 29 Dec 2026.

## Mon 7 Dec 2026: daily "Today in the market" card live, ready from midnight (next session's card written the day before) and shown on quiet days with what is coming (phone v98, dashboard and email: relay)
- Checked 20:30 IST in the owner's Chrome on the live phone app: full card (RBI, US jobs 19:00 IST, five IPOs). The
  phone now reloads itself when a new version is installed; a phone still on an older copy needs one full close and reopen.
- Check Mon 7 Dec 2026 after the 08:05 insights run: `site/today.json` exists with that day's items; the phone shows the
  card; the morning email leads with it (from Tue 8 Dec: the digest reads the previous insights run).
- Lists to extend: RBI FY28 (late March 2027), Fed 2028 (by Nov 2027), BLS 2028 (by Nov 2027); the feed run warns.

## Fri 4 Dec 2026: market-event alerts (phone v94 now; dashboard and email after 15:30 IST)
- `hub/market_events.py` is the one list of RBI policy / Budget / election result days. Next: Union Budget Mon 1 Feb
  2027, RBI policy Fri 5 Feb 2027. Add RBI's FY28 dates when RBI publishes them (late March 2027; the feed run warns).
- Check: the 18:00 feed run publishes "events" (empty until 14 days before 1 Feb 2027 -- expected).

## Fri 4 Dec 2026: sort on every Market list (phone v93; dashboard after 15:30 IST)
- Phone: Sort choice on each Market company list. Dashboard: column headings sort; pushed after the market closes.

## Fri 4 Dec 2026: every Market list with sector, market value, revenue, profit (phone v92, dashboard)
- Check after the 08:05 insights run that `site/insights.json` movers has cols ending "mc", "rv", "pf" and rows filled.

## Thu 3 Dec 2026: market value from shareholding filings, then BSE
- Done: "no size" fell 102 -> 53 from NSE's filings. BSE's count (SHARES_VERSION 2) covers the rest: check after the next
  library run and insights rebuild that "no size" is near 0 (Goodyear, Hawkins Cookers, Elantas Beck, Kovai Medical).
- Company page refreshes each minute in market hours (phone v87, dashboard): check on Fri 4 Dec 2026 in market hours
  that the price moves and reads "Live · HH:MM IST", before and after the Kite login.

## Thu 3 Dec 2026: text check on every publish
- `hub/text_check.py` runs inside `hub/site_data.push`; read the "text check" warnings on each library / daily run.
- Trading machine: pull and restart after 15:30 IST today for the autopilot wording (`trader/autopilot.py`).

## Thu 3 Dec 2026: Compounders list reworked (steadiness, banks, lenders, pledge, See all)
- Every company's annual results are re-read once from the next library run (ANN_VERSION 2): check the run's log that
  `ann` pending falls to 0 over a day or two and BharatStock use stays under budget.
- Check after the next run: banks carry `check.bank` (34 banks), HDFC Bank / SBI have a 10-year record, the list's top 8
  matches the tested one apart from momentum.
- Nestle India: the source holds 3 annual results; it cannot be judged until it has 5.

## Thu 3 Dec 2026: market screens and price alerts released
- Phone Ideas > Market (8 lists), dashboard Market / Sectors > Indices / Calendar tabs; price alerts by email from any
  company page (relay `PriceAlerts.gs`). Data from the 08:05 insights run.
- Check: 3 Dec after 08:05: insights has `td` (Most active filled); CCAVENUE about ₹4,250 cr, JSWDULUX about ₹12,760 cr.
- To do: NSE member files for Chemicals, Capital Markets, Total Market indices (names not found).

## Sun 22 Nov 2026: trading program on SIMULATED orders (IBKR switched off API orders for India accounts)
- IBKR's notice (owner, 22 Nov 2026): API trading for IBKR India accounts disabled while it reviews SEBI's framework for
  retail API trading; no return date. Every order from the program had been refused since ~18-20 Nov (error 201; paper
  test 20 Nov: options and shares alike). Prices still flow.
- Since 22 Nov the program fills its own orders on IBKR's live prices (`trader/sim.py`, book in
  `/opt/trader/sim_book.json`); app shows "Simulated". To go back to IBKR paper orders when IBKR re-enables the API:
  `touch /opt/trader/ORDERS_AT_IBKR` and restart trader.service.
- Mon 23 Nov 2026, first simulated day: expiry-day strangle sold 10:00, both legs bought back on target 11:31,
  +Rs 912 after charges; shown as "Trades to place yourself" on the dashboard and phone. Restarted 15:45 (gap / US-close
  fix live; price watch stops at 15:15).
- Tue 24 Nov 2026 was an NSE holiday the machine did not know about (fixed: algo-sync copies the holiday list).
- Check: Wed 25 Nov 2026 journal by 11:00: the 09:30 autopilot reading has a gap and a US close; no "feed down" after 15:15.

## HANDOVER -- Sat 14 Nov 2026 (read this first)

### Where things stand
- **ICICI minute history** (free, for back-tests): index minutes for NIFTY / BANK NIFTY / SENSEX complete, every session
  Oct 2023 - 13 Nov 2026 (114 index-months). Option minutes: the owner's own ICICI files (laptop
  `D:\ICICI data historic\NSEData`) imported 14 Nov 2026 by `hub/icici_files.py`: NIFTY 149 and BANK NIFTY 70 expiries,
  EVERY session 1 Jan 2024 - 30 Oct 2026 under its nearest expiry (`state/breeze/expiry_weeks/`, 373 MB), strikes
  within ~2% of the index (2025-26) / 5% (2024); identical to the download on all 434,909 overlapping minutes; the
  download's wider strikes merged in where both exist. Download (two days per expiry, `state/breeze/expiry_days/`):
  COMPLETE (checked 26 Nov 2026: 413 expiries downloaded, 0 to go; NIFTY weeks to 23 Nov 2026 filled).
  `breeze.yml` is manual only since 27 Nov 2026 (schedule off, ICICI sign-in removed from the phone). Then `diag.yml -f module=rule_real_fill`.
- **Strategy chart**: Buy / Sell labels on by default for Supertrend (others per indicator, button "Buy/Sell off").
- **Trading machine** `market-hub-trader` (Oracle Always Free Arm, 2 cores / 12 GB, Mumbai, Ubuntu 24.04): IBKR gateway
  in Docker (`/opt/trader/docker-compose.yml`, IBC, paper mode, API on 127.0.0.1:4002 only) logged in to the paper
  account; the trading program `trader.service` RUNNING since Sat 14 Nov 10:13 IST, watch only (manual mode, nothing
  switched on). Program code: `/opt/trader/app` (a clone of this repo; `git pull` there to update, then
  `sudo systemctl restart trader.service`, outside market hours). Journals `/opt/trader/journal/`, settings from the
  dashboard in `/opt/trader/strategies.json`, open positions' exits in `/opt/trader/protect.json`, STOP file
  `/opt/trader/STOP` (closes everything, no new entries for the day). Oracle free trial ends 12 Dec 2026: the machine
  is at the free size, so it should carry on; check it is still running on 13 Dec.
- **Trading program** (`trader/`): engine every 2 s in market hours; stop-loss with every option buy, held at IBKR;
  trailing after a gain; targets, exit-by time, day / good-till-cancelled stops; safety limits (1 lot an order, ₹10,000
  day's loss, 4 open legs, 20 orders a day, stale-price and wide-spread refusals; changeable on the page); paper only
  (refuses accounts not starting "DU"); charges = full Indian table (brokerage, STT, exchange, stamp, SEBI, GST).
- **Screens**: phone F&O tab > "Auto trading" card (Manual / Autopilot switch and Stop trading on its page, 17 Nov 2026); dashboard F&O > Paper trading > Auto trading (figures, two profit
  charts, Daily / Monthly / By strategy / Trades / Open / Pending orders) and Strategies (builder, back-tests,
  Manual / Autopilot). Data: `site/algo.json` in the private repo, from `algo-sync.yml`.
- **Strategy builder**: signals (seven quick ones + "compare any two data points": index, today / yesterday,
  opening range, EMA / SMA / RSI / ATR, % moves, option price, days to expiry, numbers), groups ("(A and B) or (C and
  D)"), exits, intraday / carry, per-strategy limits, "Market conditions" tags. Placeholders greyed out: put-call ratio,
  open interest change, futures VWAP. No strategies saved yet.
- **Autopilot trailing stop** (28 Dec 2026): the evening pick trails 10% behind once 20% in profit, no fixed target after that. Check
  the first "trail-on" journal line on a sold option: IBKR's own trailing order on a sold option has not been seen live.
- **Autopilot**: built and tested, not switched on. Checks 09:30 / 11:00 / 13:00; picks among strategies tagged for
  today's condition the best record there (10+ trades, in profit after charges; back-test + paper); else the
  fallback, else watch. Expect the fallback most days until back-tests cover every day.

### How it fits together
| Piece | Where | Runs |
|---|---|---|
| ICICI download | `hub/breeze_history.py`, `hub/breeze_index.py`, `breeze.yml` (SSH tunnel via `market-hub-trader`, fixed address) | manual only (27 Nov 2026); needs that day's ICICI sign-in |
| Trading program | `trader/` on `market-hub-trader`, `trader.service` | always; steps in market hours |
| Strategies to the machine, journals back | `algo-sync.yml` (relay `?mode=strategies`; machine address via `infra/oci_ip.py`) | every 10 min 08:30-15:20 weekdays, 15:35, 16:10, and at once after any switch on the page |
| On-time starts | `trader/kicker.py`, `kicker.timer` on `market-hub-trader` -> relay `?mode=kick` (`relay/Kick.gs`) | every minute; starts each scheduled job at its time |
| Back-tests | `trader/backtest.py`, `strategy-backtest.yml` (started by the page) | on request; results `state/backtests/` |
| Strategy storage, switches | `relay/Strategy.gs` (script properties STRAT_*) | relay |
| Screens | `relay/AdminPage.html` (Auto trading, Strategies), `docs/index.html` (phone) | relay / GitHub Pages |

### Routine (owner)
- No ICICI sign-in (27 Nov 2026: download finished, sign-in removed from the phone; new days come from the trading
  machine's IBKR recorder).
- No daily IBKR login: the machine signs in with the stored paper login (06:30 restart); `ibguard.timer` checks at
  06:50 / 08:20 / 08:50 IST on weekdays and restarts the gateway if it is signed out (16 Nov 2026, after the Sunday reset).
- During market hours do not log in to IBKR (main or paper) on the web or the app: IBKR allows one session, and a
  login there logs the trading machine out until it logs back in.
- To trade on paper: dashboard Strategies > New strategy > save > Back-test > Trade this (or tag conditions, choose a
  fallback, Autopilot).

### Monday 16 Nov 2026 (first market session with the program running)
1. From 09:15: live bid / ask arrive on the paper account (journal "mark" lines, Auto trading screen).
2. Jobs start on time (item 6): `gh run list` shows `workflow_dispatch` runs at 08:30, 08:40 ... (algo-sync, live),
   08:45 (market-loop), 09:08 (expiry-tape), 09:20 (close-estimate), with the late scheduled copies skipped.
3. The gateway's daily restart at 06:30 and the program reconnecting afterwards.

### Back-tests page, Range Filter, chart settings (14 Nov 2026, afternoon/evening)
- F&O > Back-tests: plain English -> Gemini (GEMINI_API_KEY saved via the page) -> five cards -> run. Runs on
  `market-hub-trader` (`bt-worker.service`, relay queue `?mode=bt_next`) outside 09:10-15:35 IST weekdays, else GitHub.
  Owner's both-ways Supertrend test: 21 s on the machine (was 245 s). `bt-worker-setup.yml` updates the
  machine (pull, worker restart; optional trading-program restart, refused in market hours).
- Range Filter (owner's TradingView script) in strategies, back-tests, chart and the English reader; chart and program
  give identical signals. Live program keeps 6 sessions of minute bars, back-tests 5 sessions before each expiry.
- Strategy chart: green / red defaults (Colours window), a settings window per indicator (Inputs / Style /
  Visibility), labels pointing at their candle with a details box on hover, collapsible legend, full screen / Normal
  view, ten warm-up sessions on intraday views.
- Both directions (14 Nov evening): one strategy buys the call on its call-side signals and the put on its put-side
  signals (`put_groups`); the opposite signal reverses. Checked on the owner's Supertrend sentence since Aug 2026: 92
  trades (46 calls, 46 puts, 37 reversals), 29% won, -Rs 17,638 after charges, 3 Aug - 9 Nov 2026; one day (9 Nov) hit the
  Rs 10,000 day's loss limit and closed. Exits now show 15:00 (fills stamped at their own minute, same prices).
  The strategy form edits both sides (Direction: One option / Trade both ways), 14 Nov 2026.
- Back-tests reader: gemini-3.5-flash-lite first (3.8-flash hung or was out of allowance in every timed call, 14 Nov);
  three live reads after the change answered in 10-20 s. AI summaries: 3.8-flash
  kept first but limited to 2 minutes (stopwatch thread), skipped for the run once it fails (owner, 14 Nov). First run
  after: all 15 documents in ~6 minutes (3.8-flash timed out at 120 s; flash-lite answered in 3-55 s each).
- Back-tests (14 Nov evening): ~10x faster (owner's both-ways test 245 s -> 21 s on the trading machine), fills at their own minute (15:00 not
  15:01), failed runs show "could not finish", option chart opens on the latest expiry. `bt-worker-setup.yml
  -f log_only=true` shows the worker's log without restarting it.
- To check: an earlier back-test was dispatched three times in a minute (two cancelled) -- confirm whether the owner
  clicked twice.
- Multi-leg trades (straddle, strangle, condor, spreads): built 14 Nov night (step 2 below); VWAP still later.

### Strategy bot (owner, 14 Nov 2026 night) -- steps 1 and 2 done, step 3 (the research bot) next
Goal: strategies with a real chance of making money live, found and tested by a bot; the bot RECOMMENDS, the owner
switches strategies on / off (paper). Gemini free tier as its AI. Steps: (1) data -- DONE 14 Nov: daily IBKR recording (`trader/recorder.py`), market
diary (`state/market_diary.json`), market history since 2022 (`hub/market_daily.py`: VIX, IV + percentile, put-call
ratio, OI, FII / retail / pro positions) and those as strategy signals (`trader/market.py`), event-day signal; (2) multi-leg trades -- DONE 14 Nov night: straddle, strangle,
iron condor, spreads in back-test, form and live program, managed as one position (first live check: Monday); (3) the bot: ideas must name who pays us
(volatility premium, time decay, event IV drop, gap / trend days); judged on post-Nov-2024 rules data, days-to-expiry
not weekday; a locked 6-month vault tested once; survival tests (neighbouring settings, without best 5 days, each
period, both indices, crash days incl. 4 Jun 2024, enough trades, a higher bar the more ideas tried); real costs from
the recorded bid / ask; portfolio of small uncorrelated strategies sharing the day's loss limit; (4) a written
"normal" range per strategy and an automatic switch-off plus email when paper results leave it.
- Recorder: first daily run Mon 16 Nov 15:50; check its log (`bt-worker-setup.yml -f log_only=true`) and the files in
  `state/ibkr/days/`. Backfill 31 Oct - 13 Nov running (started ~22:00 14 Nov, ~8 min per index-day, done ~01:30).
- NIFTY 31 Oct - 10 Nov option minutes: fetch from ICICI on a sign-in day (IBKR no longer serves expired options).
- Market history backfill (`market-daily.yml`) started 23:06 14 Nov, chains itself; check `state/market/daily.json`
  reaches 13 Nov 2026 and spot-check figures. Next: step 3 (the research bot). Watch the first paper multi-leg orders: IBKR's handling of sold NSE options (margin,
  short orders) is unverified until a live session.

### Sun 15 Nov 2026 (morning)
- Back-tests now charge measured costs (0.5% of the price a fill, not 2%; IBKR record median half-gap 0.14-0.24%).
  The research bot re-tests last night's 61 ideas under it tonight (18:40); all idea families now have their data.
- Strategy signals use official data only (owner): NSE (VIX, positions, put-call ratio, OI, DII from 14 Nov 2026),
  NSDL FPI flows and dollar rate and FRED US close from 2023 (`hub/diary_history.py`). News score, gold and crude out.
  Gold / crude may return from MCX's official daily closes (Kite) -- owner to decide.
- ICICI: the 00:10 run saved 16 expiries then stopped on a shared-file clash (fixed); restarted 06:15 with 3,425
  requests. NIFTY 4-5 Nov 2026 option minutes still to fetch (needs a small ICICI fill module).
- SEBI 7 Dec 2026 rules built in (verified from SEBI's circular PDF); first live check: the session after 7 Dec.

### Sun 15 Nov 2026 (evening)
- Research machine `market-hub-research` (AMD 8 OCPU / 24 GB, trial credits) running the bot back to back, 14 ideas at a
  time; deletes itself Wed 9 Dec 2026 22:00 IST (one-off timer on market-hub-trader -> oci-research-delete.yml).
  Check spend: `oci-ip.yml -f action=costs` (expect ~US$9 a day against the credits). `oci-research.yml -f action=log`.
- Gemini ideas fixed (Google's 503 "busy"; now 3 tries) -- the probe gave 3 usable ideas.
- Drill-down live: Back-tests > Research bot > What it has tried (every idea: settings, verdict, day by day, trades);
  details fill in as the bot re-runs the 171 earlier ideas.
- Data for strategies: official only (owner). NSDL FPI + rate, FRED US close, MCX gold / crude closes from 2023; NSE DII
  from 14 Nov 2026. No news.

### Tue 1 Dec 2026
- US close: live and back-tests now read the same figure (a session at least two days back; FRED is a day late).
  Trading machine restarted 09:00 (US rule) and 15:55 (opening gap from NSE's close): both live from Wed 2 Dec.
  Research re-tests were reading nothing until 16:15 (gzip files; it also used up the GitHub allowance at 15:41).
  Check: the research log's "ideas left on the old US rule" falls from 2,452 to 0 within the hour, and GitHub's
  allowance stays healthy.
- Day: strangle +₹255 (target 12:09); evening pick (Gap Down RSI put) stopped 12:16, -₹1,332; day -₹1,077.

### Thu 3 Dec 2026
- Gainers and losers built (phone Ideas > Movers, dashboard Market > Gainers and losers), with the undated-split and
  share-count fixes. Waiting for the owner's "release". After release: the next library run (06:15) and insights run
  must show AvenuesAI near ₹4,250 crore and JSW Dulux near ₹12,760 crore, and the screen must fill with real volumes.
- Follow-up: a renamed company (LTIMindtree -> LTM) has no year figure until a year under the new symbol; its history
  under the old symbol is not joined (stock page too).

### Open items, in order
0. Fixed 21:15 14 Nov: the machine starts `breeze.yml` as a manual run, whose default was the sign-in test
   (`diag_breeze`), so the 21:00 run downloaded nothing (no loss: the day's allowance was used, 5,140). Default is now
   `breeze_history`. Check Sun 15 Nov 16:00 run logs real downloads. Owner may delete the old back-test
   "Supertrend ATM Options Intraday" (pre-fix, no start date).
1. Monday checks above.
2. ICICI expiry download to finish (~5 sign-in days, mostly SENSEX), then `rule_real_fill` and the first serious
   strategy search (keep rule_review's discipline: walk-forward, full costs). Every session from 31 Oct 2026 on is not
   stored yet beyond the two expiry days: decide whether to record it (ICICI daily, or the trading machine's IBKR prices).
3. A back-test of autopilot itself (replaying its picks): every-day data now exists for NIFTY / BANK NIFTY 2024-26.
4. Options-data signals (put-call ratio, open interest change; futures VWAP) for the placeholders.
5. Decided (owner, 14 Nov): keep the current paper password; no change needed. (A separate paper password was
   offered as extra safety for the copy stored on the machine; `set-login.sh` changes it any time.)
6. GitHub schedules 6-9 hours late since 6 Nov 2026: fixed 14 Nov by `trader/kicker.py` (`kicker.timer` on
   `market-hub-trader` starts every scheduled job on time through the relay; late GitHub copies stop themselves).
   Check Mon 16 Nov: runs listed as `workflow_dispatch` at 08:30 (live, algo-sync), 08:45 (market-loop), 09:08, 09:20 ...
   and scheduled runs ending after the "gate" job. Machine log: `bt-worker-setup.yml -f log_only=true`.
7. Done 14 Nov 21:44: 130.210.31.37 moved to `market-hub-trader` (`oci-ip.yml`); ICICI checked through it. `market-hub-ip`
   is still running with no public address: owner to decide whether to delete it (free either way).

### Notes for the next session
- SSH to both Oracle machines with the owner's Oracle SSH key (the same key as the ORACLE_SSH_KEY secret); users
  `ubuntu` (trader) and `opc` (`market-hub-ip`). The trader's address is not in this public repo: `infra/oci_ip.py`.
- The gateway container runs as user 1000, the machine's user is 1001: the password file and `tws_settings` must
  belong to 1000 (`set-login.sh` does it).
- IBKR: index `NIFTY50` (trading class NIFTY) and `BANKNIFTY` on NSE; no SENSEX; multiplier 1 (quantities in units).
- The paper account's username and number stay out of this public repo (a commit naming them was blocked).
- GitHub's schedules are unreliable for new workflows; anything that must happen soon is started directly
  (`gh workflow run`, or the relay's dispatch).
- On this Windows laptop, long inline Python with quotes breaks the shell: write edit scripts to the scratchpad and run them.
- Strategy chart: green / red by default since 14 Nov 2026 (owner), changeable in its Colours window. Profit charts:
  colours were checked for colour-blind readers (dark #1f9a8e / #e06a36, light #067647 /
  #c4320a); keep them for any new profit / loss chart.
- Self-tests: `python -m trader.selftest` (95); relay `node relay/check.js`.



## Fri 13 Nov 2026
- Figures fixed: year-to-date read as a quarter (Coal India, Coforge, Hatsun...), P/E checked against profit. Library
  re-checks and re-fetches every company once over the next runs. Peers by BSE classification; chart range fix.
- Trading rules: both families tested and reviewed (expiry option selling; GIFT gap-follow, run after the 13 Nov Kite
  login). Every candidate rejected (results in the private repo, `state/rule_test/`). (14 Nov: a paper trading
  program now exists for strategies built on the dashboard; see the HANDOVER.)
- Second results-reader fix on `main` (evening): quarters tagged as year to date (Ingersoll-Rand, Dhanlaxmi Bank,
  Oswal Pumps) and a filing in the wrong scale (Metro Brands). Every company re-checked once more from NSE (free).
- Live audit (evening, Kite logged in): every phone tab and every dashboard page checked on real data, plus stock
  reports (Coal India, HDFC Bank, Antelopus, Titan). 13 faults fixed, listed in CHANGELOG (13 Nov, evening).
- ICICI Breeze history working (night): Oracle Always Free server `market-hub-ip`, fixed address 130.210.31.37, ICICI
  app registered; METHOD.md line-break bug fixed (rebuilt file pushed, `db24d5c`). IBKR paper trading started that night
  and finished on 14 Nov: see the 14 Nov HANDOVER above.
- Dashboard has the phone's Ideas and F&O (night): F&O section with Option ideas (NIFTY 50 stocks; the index trades were removed 16 Nov 2026 after losing money in a 2024-2026 test); Watchlist
  under Shortlist.
- To do, Sat 14 Nov 2026 morning, after the overnight library run and the insights rebuild:
  - already confirmed (22:40): Coal India insider total -5,549 cr (was -16,647 cr); option-price panel dated Nov expiries.
  - confirm on screen: Screens list growth from the filings (Antelopus +116%, InfoBeans +30.1%); Dhanlaxmi Bank and Metro Brands growth
    no longer in the thousands; 12M returns on the 365-day count.
  - recount companies with implausible growth after the v6 re-check (129 above +150% / below -70% before it, most
    genuine: small bases, acquisitions).
- Notes for the next session: ICICI reads request times as Indian clock time even with a trailing Z; ICICI's app
  form rejects long return links ("Resource not available."); Chrome's default Google account is the wrong one
  (ramghatage@gmail.com): switch to ramghatagedb1101 before any Apps Script page.
- Left alone: an old unfinished stash in the local clone ("WIP: GIFT rolling WF + job-progress check, based on stale
  main"), from another session; not merged, not deleted.

## Thu 12 Nov 2026
- GitHub keys expired 6 Nov 2026 (6 days of failed jobs). Renewed to Thu 11 Nov 2027; source check now warns 14 days ahead.

## Thu 5 Nov 2026
- First live expiry-meter check done. Fixed: the morning login's run overwrote the evening straddle (see CHANGELOG).

## Wed 4 Nov 2026
- Written brief fixed: moved to NVIDIA models that still answer (`hub/diag_nvidia.py` finds them; NVIDIA retires free models without notice); bulk-deal days sorted by date. First live
  test of the new expiry meter's odds: SENSEX expiry, Thu 5 Nov 2026.

## Outside review, Tue 27 Oct 2026 (owner asked for a critique, no code changed)

Five things worth fixing, in the owner's own words "note these in the documentation":

1. **Two forecast engines are running for the same question, and neither has a retirement date.** `hub/tracker.py`
   still calls `engine.forecast`/`learn`/`score` (the original ten-tool, learned-weight engine) every day, alongside
   the new GIFT-Nifty-led `hub/close_estimate.py`, which keeps its own separate log and track record. The 26 Oct plan
   ("let the new one replace the old once it has ~20 days of record") is the right call, but nothing enforces it --
   without a concrete date or trigger this becomes two systems, two track records, and two things to keep honest
   indefinitely.
   **Trigger set 27 Oct 2026:** at 20 scored days (about Tue 24 Nov 2026) the daily source check emails the comparison
   until the owner decides.
2. **The GIFT Nifty pivot trades ensemble robustness for average-case skill.** 69% direction over 724 sessions
   (first-half/second-half tested in `hub/diag_gift.py`; held-out half 72%) is a real result, but a single
   dominant external signal has one failure mode a ten-tool blend didn't: if GIFT/NIFTY's relationship shifts (a
   liquidity, settlement or policy change on either exchange), the estimate has nothing else to lean on. Worth a
   specific test: how the estimate does on the days GIFT and NIFTY's opens *disagree*, not just the aggregate hit
   rate.
   **Tested 27 Oct 2026** (`hub/diag_gift_open.py`): they disagree on about 1 day in 5, and on those days the pre-open
   estimate has no skill (47-53%); after the open GIFT adds nothing beyond the live level. See CHANGELOG 27 Oct.
   **Extended 29 Oct 2026** (`hub/diag_gift.py`, a second, independent session): a rolling walk-forward (retrain
   every 250 days, the same method `hub/us_cue_test.py` already uses for the S&P cue) added alongside this, as a
   complementary check on a different axis -- stability across *time*, not across GIFT/open disagreement. **Run 29 Oct:**
   71.5% / 68.3% / 70.2% over 477 days (refit daily on 250); GIFT alone beats GIFT + S&P.
3. **The recurring bug shape is "a job reports success while doing nothing," and it's happened at least three times
   in two weeks**: the all-zero library entries (8 Oct), the NIFTY 50 option screen silently 400-erroring for 9 days
   (14-23 Oct), and AI summaries cancelled with nothing saved for three straight days (20-23 Oct). Each was caught by
   the owner noticing something looked wrong, not by the system's own monitoring -- the monitoring was built
   *after* each incident. Worth making "can this job succeed while doing nothing?" a standing question for every new
   job, not a retrospective fix.
   **Applied 27 Oct 2026** to the close-estimate recorder, news score and expiry straddle (they now fail or are flagged).
   **Extended 29 Oct 2026** (a second, independent session, found while reconciling with the above): the 27 Oct
   fix relies on `check_jobs()` seeing the workflow run itself fail -- but `hub/stocks.py`'s step in `daily.yml` is
   deliberately `continue-on-error: true` (so one failure doesn't skip bulk deals/admin publish/the commit), and
   `hub/summaries.py`'s own `__main__` always calls `sys.exit(0)`. For these two, `check_jobs()` can never see a
   failure no matter what the job does internally. Added a second, file-based channel for exactly this case
   (`hub/source_health.py`'s `report_progress()`/`check_progress()`): each job writes its own ok/not-ok verdict to
   its own file every run (so a later success clears an earlier failure, and two jobs reporting at once can't
   race each other), checked daily alongside everything else. `hub/library.py` deliberately left out of this --
   "zero new filings today" is a normal, correct outcome there, not a bug.
4. **The METHOD.md public/private decision was made after merging it to `main`, not before**, which is what forced
   the 16 Oct full-history rewrite (`git filter-repo`, 645 commits renumbered). The resulting setup -- a local sparse
   clone of a second repo, a guard that checks out that repo a second way on GitHub, "push METHOD.md first, then the
   code" as an unenforced two-repo ordering rule -- is real, ongoing complexity for one file, and it already caused
   one false-failure bug (the inside-vs-outside checkout-layout mismatch, fixed 15 Oct). See "Decision needed" below
   for a concrete way to simplify this.
5. **Feature velocity is outrunning the free-tier budget it depends on.** Fifteen features in one day (16 Oct), two
   dashboard redesigns and three paper-trading rebuilds inside two weeks -- and GitHub Actions minutes are already
   at ~2,100 of the 2,000/month free allowance *before* the still-undecided move to a private repo (which has the
   same 2,000-minute free ceiling). The budget question in "Thu 15 Oct 2026, morning" below isn't a side item; it's
   the ceiling the free-tier premise already depends on.

**Done, Tue 27 Oct 2026: METHOD.md's cross-repo setup simplified, owner-approved.** The local git sparse-clone is
gone. `hub/method_check.py` now reads and writes METHOD.md straight over the GitHub API (`fetch_doc`/`push_doc`/
`doc_last_commit_ts`, the same `PRIVATE_REPO_TOKEN`-based pattern `hub/site_data.py` already uses) -- no
sparse-checkout flags, no "which path is my clone at" ambiguity (the old `find_doc()`'s three-path search is gone).
`python -m hub.method_check --pull` saves a local copy to `extras/METHOD.md` for editing; `--push extras/METHOD.md
"message"` commits it back; the coverage check now always asks the private repo's real GitHub history "was this
updated after the pushed range's base commit", never a local clone's possibly-stale idea of that. The CI workflow
(`.github/workflows/method-doc.yml`) dropped its second `actions/checkout` entirely -- one less step, no sparse
layout to get wrong. `hub/method_check_test.py` rewritten to match (23 cases, all pass, no network calls --
`fetch_doc`/`doc_last_commit_ts`/`pull_doc`/`push_doc` are monkeypatched). CLAUDE.md's instructions updated.
**Not yet done: a real end-to-end run.** I don't hold `PRIVATE_REPO_TOKEN` (never will -- it's a secret, the owner
adds it), so the actual API calls are untested against the real private repo; the first real check is the next push
to `main` (CI) or the owner running `--pull`/`--push` locally with their own token set. Watch the next
`method-doc` run on GitHub for a clean pass.

## Mon 26 Oct 2026 -- read this first
- **Phone close estimate rebuilt** (v45): before 09:15 the last close moved by last night's S&P 500 (only when it moved
  0.5% or more, with that size's past hit rate); after 09:15 the live level with a range that narrows towards 15:30. The
  ten forecast tools had no next-day skill; crude, USD/INR, dollar, yields, VIX, Asia added nothing over the S&P in a
  10-year test. Stored forecasts and the Desk record are unchanged. See CHANGELOG 26 Oct.
- **GIFT Nifty** now leads the pre-open estimate (69% direction for NIFTY over 724 sessions; phone v46, relay after 15:30).
  The estimate is recorded (`close-estimate.yml`) and scored; the card shows "Estimate record". Daily checks now compare
  forecast records with official closes and test the estimate's skill.
- **Card** (phone v48-49) shows direction odds, typical miss and strike odds; 80% range behind a tap. Market loop now
  starts 08:45. Next: once the new estimate has ~20 days of record, let it replace the old 10-signal forecast on the Desk
  tab and in the F&O/Brief ranges; refit the intraday range monthly from the recorder's live entries.
- **Holidays**: NSE's trading-holiday list now drives "the next session" (next: Tue 10 Nov, Tue 24 Nov 2026).
- **Evening update**: the afternoon market-loop run starts daily.yml at 18:05 IST (GitHub had delayed the 18:00
  schedule by 2.5 hours on 26 Oct). If the repo ever goes private, this idle wait costs Actions minutes.
- **Expiry meter (rebuilt 3 Nov 2026):** a morning call from GIFT Nifty at 09:00, fixed for the day, and the chance of
  settling above each strike (calibrated on 319 past expiries). Old "expected close" removed. Option-flow signals are
  tested from 60 recorded expiry days (7 on 3 Nov 2026; about mid-2027).
- **14:45 runs** (close estimate; expiry-day option screen on Mon/Tue) are started by the same afternoon loop (29 Oct
  2026: their schedules ran 35-45 minutes late, after the close).
- **News score** (Gemini, daily; headlines up to 09:00, so a late run scores the same; 14 Nov 2026: no longer needs an
  open session, missed day via close-estimate Run workflow `news_day`) is recorded only; review it after about 60 trading days (late Jan 2027).
- **SENSEX**: no Kite close for today before 15:35 IST (mid-session values had seeded forecasts on 5 days); 25 records fixed.
- **Live data audit** done (extras/data-audit/AUDIT.md on the laptop). Relay pushed 15:05: GIFT Nifty in the quote,
  dashboard 52-week range from highs/lows, paper chain refreshes every 30 s.

## Sun 25 Oct 2026 -- read this first
- **F&O positions** now update daily (were stuck on 15 Oct); **expiry-history.yml** runs weekly (Sat 07:30 IST) so the
  option-price rank stays current; weekend quotes labelled "Close · Fri …". See CHANGELOG 25 Oct.
- **Written brief** works again (failed 20-25 Oct; NVIDIA model fallbacks, keeps the last good brief). The daily check now
  reads inside the files (brief errors, stale sections). During any audit, read the private repo's state/source_health.json first.

## Sat 24 Oct 2026 -- read this first
- **US figures keep their live values when the quote fails** (phone v43, dashboard via relay): see CHANGELOG 24 Oct.
- **Data-point audit** under way (23 Oct fixes: NIFTY 50 option screen, AI summaries, data check). Live checks of the Indian
  figures planned for Mon 26 Oct 10:30 IST; the full table is on the laptop (`extras/data-audit/AUDIT.md`, outside this repo).
- **market-loop.yml** first full market day is Mon 26 Oct: expect about 75 paper/watch checks.

## Tue 20 Oct 2026 -- read this first
- **Paper trading v2** built (account, orders, charges, margin, positions/orders/trades/performance); see CHANGELOG.
  Dashboard redesign phases 1 and 2 are live; phase 4 (polish) optional.

## Sat 17 Oct 2026 -- read this first
- **Dashboard redesign** (plan: `extras/design-review/REVIEW.md` on the laptop, outside this repo; owner-approved): phase 1 live
  (design system, 14-item menu with tabs, theme switch). Next: phase 2 page by page, then paper trading v2 (must items;
  owner keeps typed prices and trade deletion).
- **Daily source check** (`source-health.yml`, 09:10 IST Mon-Sat): emails when a data file stops changing, an insights
  section goes empty or old, or a scheduled job fails. Insider trades now come from BSE's file (26 Oct 2026; NSE's list
  stopped 28 Apr 2026).

## Fri 16 Oct 2026 -- read this first
- **Public history cleaned** (19:20 IST): private files removed from every old commit; all commit ids changed. Any other
  clone (cloud session, other PC) must re-clone or `git fetch && git reset --hard origin/main`, never pull/merge.
- **15 new features built** (see CHANGELOG 16 Oct): data from `hub/insights.py` (workflow `insights.yml`, 08:05 IST),
  new dashboard pages, phone sections, portfolio and paper trades on the relay. Live since 16 Oct close (relay Version
  78); first real run worked for every source. Open: insider trades need a new source (NSE's list stops at 28 Apr 2026);
  My portfolio shows no holdings (owner to confirm the Kite account really holds none).

## Thu 15 Oct 2026, morning -- read this first
- **Screen and wording audit done (evening)**: overlap and sideways scrolling fixed, multibagger count fixed (4 gates),
  plain wording on dashboard, phone and relay messages (no provider or build terms). See CHANGELOG.
- **Dashboard Overview now shows the phone's Brief** (market tiles, moves, FII/DII, written brief; relay `adminBrief`).
  Deployed ~09:40 IST (Version 71, owner's go-ahead). The strip's quotes are tiles on the Overview (strip hidden there only).
- **METHOD.md now lives in the PRIVATE repo** `market-hub-private` (moved ~08:10 IST; local copy
  `C:\nse_fo_analyser\market-hub-private`; CLAUDE.md says how to update it). Its earlier copies stay in this public
  repo's history. **Pending owner decision:** make this repo private (Actions minutes: ~2,100 in the last 7 days vs
  2,000 a month free for private repos; options compared in chat 15 Oct: split repo, free Oracle runner, move jobs to
  the relay, or pay). If it goes private: move the iPhone install and notifications to `market-hub-4dq.pages.dev`
  first (GitHub Pages stops for private repos on a free account), and let Cloudflare Pages see private repos.
- **METHOD.md** (one document for the whole prediction method, 9 sections, settings table checked by
  code). Every push that changes a prediction-engine file must update it in the same push (guard:
  `.github/workflows/method-doc.yml`; run `python -m hub.method_check --base origin/main` before pushing;
  `[method: no change]` in the commit message when the method does not change). CHANGELOG 15 Oct.
- **One working folder**: `C:\nse_fo_analyser\forecast_hub`. Extras outside the repo: `C:\nse_fo_analyser\extras\`.
  One session at a time; pull before starting, push before stopping.
- **Old Claude "Kite login reminder" routine is off**; Market Hub's own push (`kite-reminder.yml`, 07:36 / 08:33 / 09:05 / 09:50 / 13:50 IST since 17 Dec 2026)
  replaces it. First real run: today.
- **Today: first live SENSEX expiry** with the walls record. Owner logs in to Kite 07:35-09:05; after 15:46 check
  `state/expiry/2026-10-15_SENSEX.json` exists (re-run `expiry-tape.yml` before ~21:30 IST if not).
- **Small open items from the METHOD.md drafting** (prose only, any session): STOCKS.md still says the stock screen
  does not book positions (fixed in code 8 Oct); CLAUDE.md's data-source list omits the free ECB/FRED/Alpha Vantage/NSE
  FII-DII feeds and `hub/context.py`'s docstring says no source needs a key (FRED/Alpha Vantage do); `live.yml`'s
  header says 16:30 IST, its cron runs to 17:25; `hub/expiry_day.py`'s docstring predates the 14 Oct pinning of the
  wall/max-pain weights to 0. The private repo's `method-doc-drafts` branch can be deleted (owner).

## HANDOVER -- Thu 15 Oct 2026, early morning (laptop session; its METHOD.md part is DONE -- merged to `main` ~07:40 IST, see above)

**In progress right now: METHOD.md** (branch `method-doc`, not yet merged to `main`). Owner asked for one
document explaining the whole prediction method, kept true as the code changes. A cloud session drafted 4 of
9 sections and built the keep-it-true guard (`hub/method_check.py`, `.github/workflows/method-doc.yml`) before
its credits ran out; this laptop session finished the other 5, assembled `METHOD.md` (1,779 lines, 189 settings
rows, all passing `python -m hub.method_check --settings-only`), spot-checked several load-bearing claims
directly against the code, and fixed five pieces of stale documentation they turned up (Yahoo-vs-NSE/Kite
comments, a backwards source-precedence comment, a stale tool count, a stale "not switched on live" docstring).
Full detail and exact remaining steps: `handover/METHOD_HANDOVER.md` (read this before doing anything else on
that branch -- it is the single source of truth for what is and isn't done). Short version of what is left:
a direct-against-code check of the 4 cloud-drafted sections (never independently verified) and the rest of the
5 new ones, CHANGELOG/STATUS entries beyond today's, removing `handover/`, merging to `main`, confirming the
`method-doc.yml` run on `main` is green.

**Owner approved, 15 Oct 2026 (in chat): one line for CLAUDE.md "Making changes"** (added here since a session
may not edit CLAUDE.md itself -- the owner should paste this in when convenient, or ask a session to read it
back and do it once method-doc is merged):
"- Update `METHOD.md` in the same push as any change to a prediction-engine file (its source map lists them);
run `python -m hub.method_check --base origin/main` before pushing."

## HANDOVER -- Wed 14 Oct 2026, for a new Claude session (e.g. the owner's second laptop)

**Start here (in order):**
1. Accounts: only Google `ramghatagedb1101@gmail.com`, GitHub `ramghatagedb1101-NSEFO`. The `gh` keyring on the
   owner's machines also holds `ramghatage-ux` and the *active* account can flip to it (it did on 14 Oct and a push got
   403). Never switch it globally; name the account in every command (see CLAUDE.md "Making changes"):
   `export GH_TOKEN=$(gh auth token -u ramghatagedb1101-NSEFO)` then check `gh api user --jq .login`.
   If that account is not logged in on this laptop: the owner runs `gh auth login` and picks ramghatagedb1101-NSEFO.
2. `git status` (tell the owner before touching anything uncommitted), then pull with rebase (CLAUDE.md command).
3. Market days: **no relay push (`relay/*`) between 09:15 and 15:30 IST** (pushing relay files deploys at once).
   Python/workflow changes are safe any time; `daily.yml` runs at 18:00 IST and right after each Kite login.
4. Clasp on a new laptop is not needed: relay deploys from GitHub (`relay-deploy.yml`). Run `node relay/check.js`
   (check its exit code) before every relay push.
5. **Browser automation (Claude-in-Chrome), Google side -- same account-mixup risk as GitHub, resurfaced 14 Oct
   despite a cloud session having fixed it before:** the owner has several Google accounts signed in at once
   (`ramghatagedb1101@gmail.com` plus others, e.g. `ramghatage@gmail.com`) and the extension can land on the
   wrong one -- it did, for `script.google.com`, 14 Oct. Before clicking anything on a Google-hosted page
   (`script.google.com`, the admin dashboard, Apps Script executions), check the account avatar button in the
   top-right corner first. If it is wrong, it is very likely **not** a different Chrome profile -- it is the
   same profile with multiple Google sessions, addressed by URL: try `.../u/0/...`, `/u/1/`, `/u/2/` etc. (the
   owner's account chooser page lists which slot is which) before assuming a full browser-profile switch
   (`list_connected_browsers`/`switch_browser`) is needed. Never use "Use another account" / type a password.

**Done today (all pushed, details in CHANGELOG 14 Oct 2026):**
- Kite audit fixes (commit 24be95d): one paced Kite client for every job (`hub/sources/kite.PacedKite`, also used by
  `rg/market_data.get_kite`): quote calls >= 1.05 s apart, "Too many requests" retried, quotes split at 500,
  instrument lists downloaded once a day (`.cache/kite_instruments/`). Expiry calendar from Kite's contract lists
  (`hub/expiries.py`; fallback `config.EXPIRY_RULE`: NIFTY weekly Tue, SENSEX weekly Thu, BANK NIFTY monthly last Tue;
  the old `EXPIRY_WEEKDAY` had BANK NIFTY Wed and SENSEX Mon). F&O chains read once; theta legs in one quote;
  `expiry-theta.yml` now Mon+Tue (NIFTY expires Mon 19 Oct and Mon 9 Nov 2026). Verified on GitHub: daily run
  38500211113 (no Kite refusals, nearest NIFTY expiry 2026-10-19).
- BharatStock shared budget (`hub/bs_budget.py`, ledger `state/bs_usage.json` in the private repo): library counts the
  other jobs; manual `multibagger.yml` and `backtest-multibagger.yml` stop at what is left of 9,000 (the back-test had
  no limit). BharatStock reports no usage (probe 14 Oct: no headers, no endpoint), so the count is ours.
- Expiry history kept in full: `state/expiry_history/records.json` (399 expiries: NIFTY 159, BANK NIFTY 82, SENSEX 158,
  Oct 2023 - Oct 2026), raw chains in `state/expiry_history/chains/<INDEX>_<YEAR>.json` (+-5% of spot, day before,
  two days before, next expiry), `summary.json`. Records are never dropped (older layouts kept until replaced).
  Analyses: `hub/expiry_history.py` (workflow `expiry-history.yml`, manual; NSE + BSE), `hub/expiry_patterns.py`,
  `hub/expiry_rules_test.py`.
- Findings (CHANGELOG 13-14 Oct): walls/max pain from the evening before do not beat the open as a point forecast for
  any index, even with per-index rules; real patterns: BANK NIFTY pins to max pain when the open is near it; SENSEX
  walls act as intraday barriers; NIFTY moves away from max pain from the previous close; expiry straddles overpriced
  (sellers keep 11-17%). Live meter starting weights = history fit (relay Version 65: NIFTY 0.18/-0.13/0.17,
  BANK NIFTY -0.23/0.19/0.04, SENSEX 0.18/0.10/-0.13).

**Also done today, same session continued (commits 259b09b pushed; 18f4960 and the push-notification
commit, held for market hours, then pushed and deployed after 15:30 as relay Version 66 -- see CHANGELOG 14 Oct):**
- Removed the one-off `hub/diag_quota_headers.py` probe; kept `diag.yml`'s `BHARATSTOCK_API_KEY` line
  (two other diag modules need it) and fixed its comment.
- Relay counts its own BharatStock calls (`relay/Code.gs`'s `bsCount_`/`bsUsage_`, `?mode=bs_usage`;
  counted in `Report.gs`, `Funds.gs`, `Research.gs`). Deployed 14 Oct ~15:35 IST (relay Version 66).
- Market Hub push notifications: phone app (`docs/sw.js`, `docs/index.html` Settings), relay
  (`relay/Push.gs`, new file), sender (`hub/push.py`, `kite-reminder.yml`). Code done, phone app half
  verified in a static preview; relay half deployed 14 Oct ~15:35 IST (Version 66); sender **not run** (needs
  the owner's VAPID keys first). Full detail in "Next up" 1 below.
- `rg/market_data.py`'s `prefetch_chain_data`: batches the whole stock universe's equity spots and
  option legs into 2 Kite calls instead of ~200 (one call per symbol, twice); `get_chain_snapshot` /
  `get_equity_spot` use the cache transparently, interfaces unchanged. 6-case standalone test, all
  pass. Pure Python, pushed. Not yet seen on a live run.

**Owner decisions on record:**
- Range calibration (a quarter narrower at the right hit rate on history): **wait for a few recorded expiries first**;
  then compare the live range's hit rate (state/expiry/) before changing it.
- Kite login reminder must come **from the Market Hub app** on the owner's **iPhone**, not from Claude. Switch off the
  claude.ai routine "Kite login reminder" (`trig_011gp21txucmWGZPKqpR2FEu`) **once a Market Hub push has reached the
  phone** (owner said yes). It ran today at 07:37 and "sent" a Claude-app push that never arrived.

**Next up -- build in this order:**
1. **Market Hub push notifications (iPhone PWA) -- code done 14 Oct, ~14:10 IST. Three things left, all
   the owner's: generate VAPID keys, add two GitHub secrets, and test on the phone (below).**
   - `docs/sw.js`: `push` handler (`showNotification` with title/body/icon, `data.url`) and
     `notificationclick` (always opens a new tab at `data.url` -- the Kite login link is an external
     site, same as the in-app button's `target="_blank"`, so focusing an already-open Market Hub tab
     instead would silently do nothing useful). Cache bumped to v31.
   - `docs/index.html` Settings: "Turn on notifications" button, wired to `refreshPushUi()` (checks
     support, an existing subscription, and `navigator.standalone === false` specifically -- iOS Safari
     not opened from the Home Screen -- to show "Add Market Hub to the Home Screen first (Share → Add to
     Home Screen), then open it from there" instead of a confusing failure) and `togglePush()`
     (`Notification.requestPermission()`, then `pushManager.subscribe({userVisibleOnly, applicationServerKey})`
     with the key from `app_push_key`, then `app_push_subscribe`). Stale text fixed too ("before the
     16:30 run" -> "after 07:35 and before 09:05 IST"). Verified in a plain static preview (gate overlay
     hidden via devtools, not a real sign-in): the button renders, `refreshPushUi()` runs with no
     console errors and correctly reports "no subscription yet" in a browser that supports the APIs.
     Real push delivery needs the owner's actual phone -- not something this preview can exercise.
   - `relay/Push.gs` (new file) + `Code.gs`/`Admin.gs` wiring: `app_push_key`/`app_push_subscribe`/
     `app_push_unsubscribe` (session-gated, routed through the existing `appApi_`), key-protected
     `push_state` (subscriptions + `kiteStatus_().state` + login link, for `hub/push.py`), `push_key`
     (POST: the sender workflow stores the public key here from its own secret -- the owner never opens
     Apps Script's script-properties page), `push_drop` (POST: drops endpoints Web Push reports gone).
     `PUSH_SUBS` script property, de-duplicated by endpoint, newest 5 kept. `node relay/check.js` clean.
     **Deployed 14 Oct ~15:35 IST (Version 66)**; it had been held for the market-hours rule (same as item 2 above) -- pushed
     after 15:30 today, alongside item 2's commit.
   - `hub/push.py` + workflow `kite-reminder.yml` (cron 02:06 and 03:03 UTC = 07:36 and 08:33 IST,
     Mon-Fri; `workflow_dispatch` with `mode=test` skips the holiday/already-logged-in checks): skips NSE
     holidays (`is_nse_holiday()`, NSE's own `holiday-master` API, same Akamai-cookie session as
     `hub/shareholding.py` -- **untested against a live response**, NSE blocks the laptop; fails toward
     *not* skipping on any error, since an occasional reminder on a holiday is a minor nuisance and a
     missed one on a real trading day is not), skips if Kite is already logged in today, sends "Log in to
     Kite" (tap opens the Kite login link) with `pywebpush`, drops 404/410 endpoints back to the relay.
     `pywebpush>=2.0` added to `requirements.txt`. Syntax-checked (`py_compile`); **not run end to end**
     (needs real VAPID keys and a real subscription -- can't be tested until the owner's steps below).
   - **DONE 14 Oct ~21:50 IST, confirmed by the owner on the iPhone: the test push arrives, and tapping it
     opens Market Hub on Settings with "Log in to Kite" highlighted (iOS does not open the outside link
     from a notification tap, so login is one more tap). First real reminders: Thu 15 Oct 2026, 07:36 and
     08:33 IST (skipped if already logged in or an NSE holiday). The old "Kite login reminder" routine was
     switched off 15 Oct 06:50 IST (laptop session); optionally word the VAPID exception into
     CLAUDE.md, and delete the merged branch `relay-held-vapid-keys` on GitHub (a cloud session's push
     cannot delete branches).**
   - **Steps, in this order (14 Oct evening: no key-copying any more -- owner chose relay-held keys;
     the phone reads the public key from the relay, so a workflow run must come before the tap):**
     1. Claude or owner: run `kite-reminder.yml` with `mode=test` once. Expected result annotation:
        `keys: "relay, created"`, `reason: "no subscribed devices"` (generates the pair, stores it on
        the relay). Later runs show `keys: "relay"`.
     2. Owner, on the iPhone: open Market Hub from the Home Screen (Add to Home Screen first if not
        done), Settings, tap "Turn on notifications", allow when iOS asks.
     3. Claude or owner: run `kite-reminder.yml` with `mode=test` again -- expect `sent: 1`; owner
        confirms the notification arrives and tapping it opens the Kite login page.
     4. Only after that's confirmed: the owner switches off the old "Kite login reminder" routine
        (`trig_011gp21txucmWGZPKqpR2FEu`) -- it is not visible to cloud sessions (list_triggers is empty
        there), so it lives in the desktop app or another scope.
     No GitHub secrets needed; `VAPID_PUBLIC_KEY`/`VAPID_PRIVATE_KEY` secrets, if ever added, override
     the relay pair -- the relay then clears stored subscriptions, and each device needs "Turn off
     notifications" then "Turn on notifications" once (the phone keeps showing "On" for the old key). Each run's result is a
     `::notice` annotation (readable via the check-runs API -- a cloud session cannot download logs).
2. **Code done 14 Oct, ~13:20 IST -- deployed ~15:35 IST (relay Version 66).** Relay counts its own BharatStock
   calls: `bsCount_(n)`/`bsUsage_(p)`/`utcDay_()` added to `Code.gs` (script property `BS_USAGE`
   `{date_utc, requests}`, reset on a new UTC day); `?mode=bs_usage` routed in `doGet`, key-protected like
   `handleCheck_`, returns `{date, requests}` -- matches `hub/bs_budget.relay_used()` exactly (already
   written, already calls this, already treats a missing/wrong-day response as 0). Counted at every real
   BharatStock fetch: `Report.gs` (`adminStock`: 2 upfront for fin+fina if the key is set, 1 per
   quarterly-pagination page), `Funds.gs` (`adminFunds`: 1 per mf-holdings page), `Research.gs`
   (`bsChart_`: 1 per prices page). `node relay/check.js` clean (exit 0): all files parse, no name clashes,
   all 22 `AdminPage.html` server calls still resolve. **Was held** (then pushed after 15:30 and deployed as Version 66) -- CLAUDE.md's
   market-hours rule (no `relay/*` push 09:15-15:30 IST; it deploys at once). Push after 15:30 today.
3. **Done 14 Oct**, ahead of item 2 (no real dependency between them -- `diag_quota_headers.py` was a
   finished one-off probe, not something item 2 needed first). The `diag.yml` key line stayed: two other
   diag modules still use it. See group A3 below.
4. **Done 14 Oct.** `rg/market_data.py`: new `prefetch_chain_data(symbols)` batches every symbol's
   equity spot and nearest-expiry option legs into **two** `kite.quote()` calls total (PacedKite
   already splits/paces any size into 500-instrument calls internally -- see `hub/sources/kite.py` --
   so one call per category is enough), instead of `get_chain_snapshot`'s own two calls **per symbol**.
   For a ~100-stock universe that was ~200 separately-paced round trips. `get_equity_spot`/
   `get_chain_snapshot` both check the resulting cache first and fall back to their own per-symbol
   call for whatever is missing -- their interfaces are unchanged, so no other caller (`rg/mtm.py`'s
   settlement-time spot lookup, any test) needed touching. Wired into `hub/stocks.py` right before
   `generate_recommendations`, skipped in replay mode (`prefetch_chain_data` already no-ops there too
   -- belt and braces). Shared a new `_chain_legs(symbol)` helper between `get_chain_snapshot` and the
   prefetch so the two can never resolve a different expiry for the same symbol. 6-case standalone
   test (fake Kite, no live calls): exactly 2 calls for 20 symbols; both functions read the cache with
   zero extra calls when it's warm; `get_equity_spot` still works with no prefetch at all (unchanged
   behaviour); a partially-warmed cache fetches only what's missing; replay mode makes no Kite call.
   All pass. **Not yet verified against a live run** -- next `python -m hub.stocks` (the 18:22 IST daily
   job, or a manual dispatch) is the first real check; watch its log for the new
   `[STOCKS] prefetched ...` line and a shorter wall-clock time than before.

## NEXT STEPS -- the full list (Wed 14 Oct 2026; replaces the 9 Oct "To-do, in order" further down)

Grouped by what each step waits for. "Build" items are detailed in "Next up" above.

**A. Build now (approved by the owner)**
1. **Code done 14 Oct** (phone app + relay + sender workflow); relay half deployed 14 Oct as Version 66 (it waited for the market
   hours). Owner still needed for VAPID keys, two GitHub secrets, and the on-phone test ("Next up" 1).
2. **Code done 14 Oct, deployed ~15:35 IST as Version 66** (market hours had blocked `relay/*` pushes until 15:30 IST -- see "Next up" 2).
3. **Done 14 Oct.** Removed the one-off `hub/diag_quota_headers.py`. Its `BHARATSTOCK_API_KEY` line in
   `diag.yml` stayed -- `diag_library_sample.py` and `diag_shareholding.py` both still need it; only the
   comment was wrong (named the deleted module), fixed to name the two real users.
4. **Done 14 Oct**, tested standalone, not yet seen on a live run (next `hub.stocks` run; "Next up" 4).

**B. Owner actions**
1. Thu 15 Oct 2026: log in to Kite between 07:35 and 09:05 IST (first live SENSEX expiry with the walls record).
2. **Push notifications: working on the iPhone (14 Oct).** Only left: switch off the old "Kite login
   reminder" routine in the Claude app (not visible to cloud sessions).
3. Still open from 6 Oct: rotate the credentials that were exposed then (owner's call; never done by Claude).
4. Optional: a weekly copy of the private repo onto the laptop as a second backup (offered 14 Oct, not decided).

**C. First live checks of today's changes (next few days)**
1. Once A1/A2 are pushed and deployed (after 15:30 today): open the dashboard's stock report / mutual
   funds / price chart once each (exercises `Report.gs`/`Funds.gs`/`Research.gs`), then check `?mode=bs_usage&key=...`
   returns a non-zero `requests` for today -- confirms the relay's own BharatStock counting is live, not
   just committed. Separately: `is_nse_holiday()` in `hub/push.py` has never run against a real NSE
   response (laptop-blocked); the first `kite-reminder.yml` run (test or scheduled) is the first real
   check that it parses `holiday-master`'s shape correctly -- read its log once.
2. Thu 15 Oct 06:15 library run: `state/bs_usage.json` appears in the private repo with the library's count
   (relay counts 0 until A2); tracker shows `others_today`.
3. Thu 15 Oct 18:00 daily run (and the post-login run): no Kite refusals, F&O expiries right (SENSEX expiry horizon
   targets Thu, BANK NIFTY Tue 27 Oct). Same run is the first live check of A4's `prefetch_chain_data`:
   look for `[STOCKS] prefetched ...` in `hub.stocks`'s log, 2 quote calls instead of ~200, and a
   shorter wall-clock time for that step than previous runs.
4. Mon 19 Oct 2026 (NIFTY's holiday-moved expiry): `expiry-theta.yml` runs on Monday and finds the expiry; the meter
   opens on NIFTY; `expiry-tape.yml` saves `state/expiry/2026-10-19_NIFTY.json`.
5. After every expiry day: the day file exists in `state/expiry/` (if not, re-run `expiry-tape.yml` before ~21:30 IST),
   and the track record shows the meter against the forward. The replay scoreboard (dashboard Expiry meter page, phone
   F&O tab, `docs/data/expiry_score.json`; 14 Oct) gains that expiry; Thu 15 Oct SENSEX is its first day with spot and
   range-band data. Range decision (D1): its "close in +-1 sd band" vs "0.88 sd band" rows are a warning light only --
   10 expiries cannot tell 68% from 80% coverage (research review, 14 Oct); a decision needs a pre-registered rule.

**D. Waiting for data (do not build before the data exists)**
1. After 3-5 recorded expiries per index: decide the range calibration (history: about a quarter narrower at the right
   2-in-3 hit rate; owner chose to wait). Compare the live +-1 sd range's hit rate first (`hub/expiry_rules_test.py`
   logic on `state/expiry/` days).
1b. After ~10 recorded NIFTY expiries (about late Dec 2026): re-run the private repo's buying-side research lead with
   REAL recorded option prices instead of estimates (details: market-hub-private `research/premium_test/README.md`).
2. After ~10 recorded expiry days: test wall movement within the day (rolls, reinforcement, abandonment) -- only our own
   record has it; check whether BANK NIFTY's near-max-pain pin and SENSEX's wall barriers also show within the day;
   re-fit the meter's weights on live readings.
3. Monthly (first: mid-Nov 2026): re-run `expiry-history.yml` (fetches only new expiries), then `expiry-intraday.yml`
   (adds those days' minute paths and re-runs `hub/expiry_intraday_test.py`; results in the private repo's
   `state/expiry_history/intraday_test.json`; findings so far: CHANGELOG 14 Oct "Expiry days, minute by minute"), then
   `hub/expiry_patterns.py` and `hub/expiry_rules_test.py`; re-test the BANK NIFTY / FII net index puts candidate
   (monthly expiries only, so slow).
4. Expiry theta: 50-100 settled sessions before any thought of more than 1 lot (`state/expiry_theta_log.json`).
5. Forecast track record: 20 settled outcomes per horizon before the app shows a verdict.
6. `sector_pe_vs_history`: 8 weekly observations (started 8 Oct; about early Dec 2026).

**E. Watch (outside events)**
1. SEBI circular on expiry settlement (expected Oct 2026): if it returns to a 30-minute average, set `EXP_SETTLE` in
   `relay/Expiry.gs` to `method: 'average'` with the window it names (built and tested, switched off). Now backed by
   399 expiries of minute data (14 Oct): under the old average, using its known part cut the error at 15:15 by about
   40% and at 15:25 by about 85% on all three indices.

**Owner decisions offered from the intraday test (14 Oct, none taken without the owner):**
1. **Done 14 Oct ~22:20 IST (owner):** meter wall, max-pain and next-week-wall weights (k, m, v) set to 0 and pinned
   (`relay/Expiry.gs`); the meter is now the forward plus the Europe/US terms, plus its range. CHANGELOG 14 Oct.
2. Expiry theta: 3x daily sigma never saw a NIFTY close beyond it in 159 expiries; 2.5x would collect more credit with
   0 closes beyond and 1 touch. Keep 3x until the 50-100 session paper record (D4), or paper-test 2.5x alongside?
2. Exchange expiry calendar changes and holidays: followed by themselves from Kite's lists now; nothing to do unless a
   check in C fails.
3. Since the closing auction (Aug 2026) NIFTY's close sat between the walls 4 of 10 expiries vs ~6 expected: keep an
   eye on it as expiries accumulate.
4. Relay storage (watch): the relay's script properties are capped at 500 KB in total, and the stored expiry-day
   readings (`EXPD_<index>_<date>`, ~5-6 KB a day, up to ~90 days kept) are the biggest user. Spot is now stored as a
   short offset and orphan days are deleted (14 Oct), but if the store nears the cap, move expiry readings to the
   private repo (the tape already saves the day there) and keep only the last few days in the relay.

**F. Started 14 Oct evening, owner's explicit go-ahead (was "not started, by design")**
1. **Done, 14 Oct ~18:30 IST.** ROCE gate on the multibagger screen (`hub/multibagger.py`'s `score()`):
   `roce_sustained`, true only if the last three annual years all clear 15% ROCE, false if any misses
   it, a gap if fewer than three annual rows exist or a required field is missing. Groundwork confirmed
   the fields are clean for non-financial companies (`diag_output/roce_fields.json`: RELIANCE/TCS/ITC/
   INFY all three years); financial-sector companies (HDFCBANK sampled) genuinely lack
   `borrowings_current`/`non_current` in this endpoint, so they stay a permanent, correct gap, not a
   wrong guess. Score range is 0-5 now (`rated_all_four_gates` -> `rated_all_five_gates` everywhere,
   `relay/AdminPage.html`'s three `score === 4` spots -> 5). Pushed, relay deployed (Version 67, commit
   e026678). Details: CHANGELOG 14 Oct, "ROCE gate added to the multi-bagger screen, Group F1".
   **Not yet seen on a live run** -- next `library.yml` batch is the first real check; `roce_sustained`
   gaps should cluster on financial-sector names, not spread randomly.
2. **Done, 14 Oct ~19:30 IST.** Adaptive band-learning step (`hub/engine.py`'s `learn()` takes an
   optional settlement count `n`; `n=None` reproduces the old fixed-step formula exactly). The
   walk-forward comparison (`hub/band_step_test.py`, `site/band_step_test.json` in the private repo) was
   not a clean global win: `day`/`expiry` (9 of 9 index/horizon pairs) already converged under the fixed
   step -- hold; `month` mixed (BANKNIFTY favours adaptive, NIFTY/SENSEX don't) -- hold; `year` showed
   the fixed step genuinely unstable on **all three indices** (`band_k` drifting 1.6-2.9x its start,
   extreme first/second-half coverage splits). **Owner confirmed switching the adaptive step on for
   `year` only.** `hub/tracker.py`'s `settle_due()` now passes `n` into `engine.learn()` only when
   `horizon == "year"` -- every other horizon's live behaviour is byte-for-byte unchanged (standalone
   test: fake Store, `n` is `None` for every `day` call and the correct count for every `year` call, all
   pass). Full reasoning and numbers: CHANGELOG 14 Oct, "Adaptive band step switched on live for the
   year horizon only" and "Band-learning step comparison run". **Not yet seen on a live run** -- a
   `year`-horizon settlement is rare by design (once a year per index); the first real check is whenever
   one next settles -- watch `state.json`'s `band` entry for that index move toward the comparison's
   adaptive numbers (1.44-1.53) rather than drifting further away.

**G. Still unverified (check when convenient)**
1. **Verified live, 14 Oct ~15:20 IST** (desktop browser, not literally a phone -- still a genuine live
   test, not inference from usage): opened the real public URL
   (`https://ramghatagedb1101-nsefo.github.io/market-hub/`), requested a sign-in code ("Code sent"),
   the owner read it from email, signed in -- Home (index forecasts with settled-outcome counts, "What
   changed for your stocks" with real shortlist moves) and F&O (live NIFTY/BANK NIFTY iron condor
   structures, credit/max-loss/breakevens) both loaded real data, no console errors. Signed out
   afterwards. Confirms the phone app's distinct sign-in path (`app_code`/`app_verify`/`app_data`,
   separate from the admin dashboard's `google.script.run`) works end-to-end on the live relay right
   now. (Hit an unrelated snag getting here: Claude-in-Chrome was connected to the wrong Google account
   profile -- see the HANDOVER's "Start here" item 5 above -- resolved by using the correct profile's `/u/N/`
   tab before touching anything.)
2. **Checked 14 Oct, ~14:15 IST (code review, no live test): the wording above was stale.** "Within six
   hours" described the old `CacheService`-based session; the dashboard moved to a 7-day
   `PropertiesService` session with the token in `localStorage` (not `sessionStorage`) on 9 Oct --
   confirmed still the live code just now (`relay/Admin.gs`'s `ADMIN_SESSION_DAYS = 7`,
   `relay/AdminPage.html`'s `localStorage.getItem('mh_admin_token')`). Verified so far: offline only
   (`test_sessions.js`, 13 cases, Apps Script services mocked -- valid at 6d23h, expired after 7d,
   expired entries swept, two devices independent, sign-out ends only that session, `app_logout`
   works). **Never verified against the real, live Apps Script backend with real elapsed time** -- that
   needs either the owner actually leaving a tab signed in for several days and reopening it, or a
   shorter live spot-check (sign in, close the tab, reopen -- confirms the `localStorage` mechanism
   itself works live, though not the full 7-day boundary). Neither was practical to do in this
   session (needs the owner's email code, or real elapsed days) -- left for the owner or a future
   check.
3. **Checked 14 Oct, ~13:55 IST (reading the private repo directly, no code change):** the write side is
   confirmed working live -- `state/stocks_positions.json` holds 3 real OPEN positions (SBIN rec'd
   8 Oct, RELIANCE 9 Oct, HCLTECH 13 Oct; three different sectors, consistent with the sector cap doing
   its job), and the published `site/stocks_track_record.json` matches it exactly
   (`total_recommended: 3, open: 3, closed: 0`, win-rate correctly gated at "0/10"). **Still genuinely
   unverified: the settlement half** (`evaluate_closed`) -- all three positions expire 2026-11-23, so
   nothing has reached expiry yet for it to have anything to do. Re-check after the first of these
   three settles (expect activity around 20-23 Nov), or sooner if a shorter-dated pick gets recommended
   and expires first.
4. **Checked, diagnosed and fixed, all 14 Oct.** Reading `library_compact.json` (2,574 companies) found
   `working_capital_days`/`working_capital_change`/`dividend_paid` a gap for **every single company,
   2574/2574, zero exceptions** -- confirmed not a broader annual-data problem (`cfo` and the other
   confirmed-field-name annual measures, same `fetch_annual()` response, were healthy: 1,809 met / 655
   not-met / only 110 gap). Ran a new one-off diag (`hub/diag_financials_fields.py`, `diag.yml`, pushed
   via a clean side-branch so it didn't drag the held relay commits onto `main`) against real
   RELIANCE/TCS/HDFCBANK responses:
   - **Working capital: a wrong guess, now fixed.** Real names are `trade_receivables_current` and
     `trade_payables_current` (`inventories` already matched). Old guesses kept as a fallback.
   - **Dividends: not a wrong guess -- confirmed the data isn't in this endpoint at all**, quarterly or
     annual, for any of the three companies. Removed the dead `dps()` guess from `cash_flow_values()`
     entirely (it could never have worked) and rewired `dividend_paid`/`dividend_policy_change` in
     `company_values()` to `hub.corporate_actions` instead -- the same confirmed-working NSE source
     `dividend_yield` already uses, no new network call (a second `ca.values()` at last year's `as_of`,
     pure local filtering over records already fetched for `dividend_yield`).
   - 5-case standalone test, all pass: correct computation with the real names; stays a gap without
     them; `cash_flow_values` no longer touches dividends (and the removal left no dangling reference,
     which would have been a `NameError` on every run); `company_values` computes both dividend fields
     correctly from fake corporate-actions records; stays a gap with none.
   - Pushed (`2722af8`, via the same clean side-branch trick). **Not yet seen on a live run** -- next
     `library.yml` batch (Saturday cron, or a manual dispatch) is the first real check; a spot-check of
     a handful of symbols in the next published `library_compact.json` should show real
     `working_capital_days`/`dividend_paid` values instead of an all-gap column.
5. Expiry theta's first real expiry-day behaviour (Mon 19 Oct is the next chance).

**Closed since the 9 Oct list:** first real email alert arrived (discovery email, 11 Oct, fact-checked by the owner);
the multibagger screen scores on live data (174 early multibaggers on the dashboard); the daily run and library batch
read and save `state/` and `site/` through the private repo (daily runs succeed and publish since 8 Oct); the Kite
login day starts 07:35 (13 Oct).

**Owner, Thu 15 Oct 2026 (first live SENSEX expiry with the walls record):** log in to Kite after 07:35 and before
09:05 (the Market Hub reminder will not exist yet). Then check: `expiry-tape.yml` ran (09:08 and 12:33 runs), the meter
shows both expiries' walls, and `state/expiry/2026-10-15_SENSEX.json` exists in the private repo after 15:46. If the
day file is missing, re-run `expiry-tape.yml` by hand before ~21:30 IST (the relay keeps the minute rows 6 hours).

**Not running:** the 13 Oct cloud session's 19:30 claude.ai routine ("Batch daily jobs' Kite and BharatStock calls",
`trig_01XasAeQgzBU9dsq3cQ3oY2A`) did not run and pushed nothing; its work was done in this session (above). Ignore
older notes that say to wait for it.

### Earlier handover notes (13 Oct 2026 and before; dated, partly superseded)

**Expiry meter items 1-3: LIVE (Tue 13 Oct 2026, ~17:52 IST, relay Version 62, commit b13c14e, deployed by relay-deploy run 38396704530; see CHANGELOG 13 Oct, "judged against the forward").** Track record now shows the meter beside the forward ("meter closer than the forward: X of Y"); each reading's uncertainty comes from its ATM straddle (stored from Thu 15 Oct 2026); the chart covers the whole session with Day / 2h / 1h / 30m and nothing after 15:30; after the close the meter shows the actual close. **Settlement averaging is built but OFF** (`EXP_SETTLE` in `relay/Expiry.gs`): since 3 Aug 2026 NIFTY, BANK NIFTY and SENSEX constituents close in a 15:15-15:35 auction at both NSE and BSE, so a 15:00-15:30 average does not match today's rule. **Watch for SEBI's circular on derivatives settlement (expected Oct 2026)**; if it returns to a 30-minute average, set `method: 'average'` and the window it names. On the one real expiry so far (13 Oct) the forward beat the meter at 14:00 and 15:00. Phone expiry range now labelled ±1 standard deviation (about 2 in 3), phone cache v30.

**Item 4 history test: DONE (13 Oct 2026 night, CHANGELOG "Expiry history test").** 240 expiries since Oct 2023: walls and max pain from the evening before do not beat the open (NIFTY: open 49.9 bp mean error, meter formula 50.2 fitted walk-forward, 52.3 with today's starting weights; close moved toward max pain 47.7% of days). **Starting weights set to the history fit (owner, 13 Oct 2026; relay Version 64):** NIFTY k 0.18 / m -0.13 / v 0.17, BANK NIFTY -0.23 / 0.19 / 0.04, SENSEX 0.18 / 0.10 / -0.13 (own BSE history fit, relay Version 65, 14 Oct 2026 ~01:15 IST; `EXP_START` in relay/Expiry.gs). SENSEX is in the history test (158 expiries from BSE's files): same answer, walls and max pain do not beat the open. Re-run `expiry-history.yml` monthly (fetches only new expiries).

**Step 5 signals: TESTED on history (13 Oct 2026 night, CHANGELOG "Step-5 signals").** Wall moves day over day, gamma, participant OI, event days: none beats the open; nothing added to the meter. One candidate to watch: FII net index puts vs BANK NIFTY (robust correlation -0.3 to -0.5, but walk-forward gain under 1 bp). Event days are already priced by the straddle. Still needs our own record (~10 expiry days): wall moves within the day.

**Second look at the history (14 Oct 2026, CHANGELOG "Expiry history, second look"):** four patterns hold in both halves: BANK NIFTY pins to max pain when the open is near it; SENSEX walls act as barriers through the day; NIFTY moves away from max pain from the previous close; expiry-day straddles overpriced on all three (sellers keep 11-17%). Next, if the owner agrees: index-specific meter rules, walk-forward tested before going live.

**Was:** (4) history test on NSE's free F&O end-of-day files (about 3 years of weekly expiries; morning walls and max pain from the previous day's OI against the open and the close; next week's chain from the day-before file), run on GitHub (NSE blocks the laptop); fit the starting weights from it. (5) Only after ~10 recorded expiry days: wall movement (rolls, reinforcement or abandonment), gamma exposure from the chain, NSE's participant-wise OI (client / FII / pro / DII), event days (wider range only).

**Still unverified:** rotation of the credentials exposed on 6 Oct; phone sign-in tested on the phone itself; position tracker full live run. In the 13 Oct cloud session the `gh` CLI token was invalid: pushes went through the session's git connection, and workflow results were read from GitHub's public API.

**Dashboard market strip (all pages, every 10 s in market hours): live 13 Oct 2026.** **Expiry meter for NIFTY, SENSEX and BANK NIFTY (dashboard, Analysis → Expiry meter; phone F&O tab): live 13 Oct 2026 evening.** Adapts by itself to whatever expires that day (stacked on double days); one Kite request; learns per index (Bayesian ridge, one expiry only nudges the weights). First NIFTY close recorded 13 Oct (22,721.95); first SENSEX run Thu 15 Oct 2026. **Option sellers' walls tracked through the day (13 Oct 2026 evening):** walls, max pain, sellers' settlement payout and the next expiry's walls recorded every minute (`expiry-tape.yml` keeps it going when nobody watches; each day saved to `state/expiry/` in the private repo). Next expiry's walls feed the learning with weight 0 until expiries show they help. First live run: SENSEX, Thu 15 Oct 2026; log in to Kite before 09:05 that day so OI changes are measured from the previous close.

**Kite 06:00 fix: LIVE (Tue 13 Oct 2026, relay Version 48, commit 166cd18), deployed by the new GitHub
relay deploy (`relay-deploy.yml`, run 38353884709), on both deployments.** A Kite login is now dated by
Kite's morning clear-out: the Kite day starts at 07:35 IST (corrected from 06:00 the same day; log in after 07:35). Relay changes now deploy by themselves on push to `main` (no approval step, owner's
choice); the laptop route still works. See CHANGELOG 13 Oct.

**Accounts:** act only as Google `ramghatagedb1101@gmail.com` and GitHub `ramghatagedb1101-NSEFO`. Never
`ramghatage@gmail.com` / `ramghatage-ux`. Claude in Chrome only reaches profiles signed in to this session's
Claude account -- check GitHub's `user-login` and the Apps Script account popup before acting. Details in
CHANGELOG 9 Oct, "Accounts and browser access".

**Admin login button: fixed and deployed (9 Oct, ~19:50 IST).** Cause was a browser-side syntax error
in the new Multibagger/Matured code (`screen's` inside the `ADMIN_HTML` template literal), not
authorization -- see CHANGELOG 9 Oct. Fix `d7578a5` (plus: admin session now survives tab closes,
`localStorage`) is deployed as a new version on **both** `AKfycbwQZxgg…` (admin bookmark) and
`AKfycbye12r6…` (live relay), done from the Profile 5 / ramghatagedb1101@gmail.com Chrome window.
Verified live from outside: both addresses serve the fixed page, and the page script Google actually
serves parses (the same check fails on the broken 9 Oct code). **Confirmed by the owner 9 Oct: "Email me a code"
delivers the code and login works.** Not yet confirmed: reopening the tab within six hours stays signed in.

**7-day sign-in: live (9 Oct, 22:18 IST, Version 24 on both `AKfycbwQZxgg…` and `AKfycbye12r6…`).**
Deployed with `clasp` as ramghatagedb1101@gmail.com (no Chrome). Verified live: both serve a page whose
script parses, `app_data` refuses an unknown session, `app_logout` answers, quotes still served. Each
device signs in once more (old six-hour sessions don't carry over), then lasts 7 days.

**Admin dashboard rebuilt (9 Oct, late):** research-terminal design, Proven compounders screen, clickable
stock report -- see CHANGELOG. Owner to add `BHARATSTOCK_API_KEY` to the relay's script properties for the
report's price and quarterly charts. Corporate actions, sectors and company names fill in as the weekly
batch revisits companies.

**Analysis tools added (10 Oct):** Factor rankings, Screener (saved screens on the relay), Scatter explorer,
What changed, Sectors, and factor profile + peers on each stock report -- see CHANGELOG 10 Oct. "What changed"
since-last-scoring events start once companies are re-scored by the batch.

**Stock library fetches only what changed (10 Oct).** BharatStock (10,000 requests/day) is now asked only
for companies that have filed new results at NSE, within a 9,000/day budget; prices come from NSE's free
daily price file; the library runs daily at 06:15 IST. Per-company stored figures and what each still needs
are in `state/library_state.json` (private repo); the summary is `tracker` in `library.json` and "Data
freshness" on the dashboard Overview. **Before adding any new BharatStock call, add it to the tracker's
stages (`needs()` in `hub/library.py`) with a refresh rule -- never fetch per company per run.** See
CHANGELOG 10 Oct.

**Stock report research tools (11 Oct):** interactive Kite charts, 10-year results, NSE documents and AI
summaries -- see CHANGELOG 11 Oct. AI summaries run on Gemini's free tier (`GEMINI_API_KEY` secret, present since 6 Oct); first real
summaries (Titan) confirmed 10 Oct.

**Chart indicators and email alerts (11 Oct):** RSI / MACD / Bollinger / 52-week lines on the stock report;
daily digest and watchlist-move emails, switchable on Overview. No Telegram (owner does not use it). See CHANGELOG 11 Oct.

**Relay deploys now go through `clasp`, not Chrome** -- see `relay/README.md`, "Deploying with clasp".

**Always run `node relay/check.js` before pasting/deploying relay code.** It catches browser-side errors
inside `ADMIN_HTML` that `node --check` cannot see.

**git push works** from the owner's machine as `ramghatagedb1101-NSEFO` (fixed 9 Oct).

## Structure and capabilities audit (owner's request, 8 Oct)

Going module by module for "claims vs. reality" bugs -- a config value, parameter, or feature documented or labeled as working but the code never actually reading it or doing it. Found and fixed so far: `rg/strategy.py`'s dead `CAP_DIAGNOSTIC_UNTIL` date-check, `hub/context.py`'s one-feed-failure discarding all headlines, `hub/narrate.py`'s non-functional Gemini fallback (details in `CHANGELOG.md`). Checked and confirmed working as designed: `hub/fno.py`, `multibagger.py` constants, `hub/bulkdeals.py`, the admin relay's large-file handling, `docs/index.html`'s sign-in contract. Deleted confirmed-dead code: `kite-login.yml`, `diag.yml` and their dependencies.

**`rg/tracker.py`/`rg/mtm.py` were confirmed dormant 8 Oct, activated the same day, and confirmed live 9 Oct.** A real question ("did the SBIN recommendation work out") showed the dormancy was itself a gap, not just an intentional boundary. Also found while activating it: `hub/stocks.py` already read from that tracker's open-position book to enforce the cross-run sector cap, but since nothing ever wrote to it, the book was permanently empty and the cap had silently been a no-op since this screen went live. See the "Stock credit-spread screen" entry in `CHANGELOG.md` for the full story. **Confirmed live 9 Oct**: the 00:43 IST daily run added SBIN as the first tracked position (`tracker: added 1, skipped 0, rejected 0`, no errors) and the admin dashboard's Back-tests tab shows the new `STOCK_TRACK_RECORD` card exactly as designed -- `total_recommended: 1`, `open: 1`, win-rate correctly gated ("too few settled trades (0/10)"), with no `Admin.gs` change needed.

**Live admin dashboard walk-through done 8 Oct (signed in).** All six tabs (Status/Library/Parameters/Registry/Bulk deals/Back-tests) render real data correctly. One real but minor gap found: tapping a library row to see its parameter detail worked, but the panel renders below the full 100-row page and the page never scrolled to it -- looked broken until scrolled all the way down. Fixed with `scrollIntoView` in `relay/Admin.gs` (`showStock()`); **needs the relay redeployed by hand** (`relay/README.md` has the steps) before it's live, same as every other `Admin.gs` change.

**Live phone-app walk-through done 8 Oct (signed in) found the data bundle call (`app_data`) failing hard.** Every signed-in screen (Brief, F&O, Multi-bagger, Desk) showed "not available"/"unavailable" -- live index quotes still worked (separate endpoint), but `app_data` returned a mix of HTTP 404 and 503 over several minutes of testing, confirmed via the browser's network log. Same transient-relay class already fixed today in five GitHub Actions workflows, just never applied to `docs/index.html`'s own relay call -- added the same 3-attempt retry, client-side only, no relay redeploy needed. **Confirmed resolved by the owner on their actual phone shortly after** (Brief and Multi-bagger both loaded); most likely this was load-related -- today's heavy admin-dashboard and phone-page testing hitting the same free-tier Apps Script deployment repeatedly -- rather than a standing break. The retry fix stays regardless: it is the same class of transient failure already proven to happen on this relay today. **F&O and Desk checked directly once things settled -- both render real data correctly too** (F&O's credit/breakeven figures, Desk's track-record `MIN_N` gate and 250-session chart). All four signed-in screens now confirmed working.

**The all-zero `library.json` entries turned out to be much larger than expected: 1,397 of 1,896 published entries (74%), one contiguous block, all carrying the exact 429-quota error -- found, fixed and confirmed 8 Oct.** Ran a one-off repair (`cursor_next` moved from 1896 back to 499, the earliest corrupted entry's position); confirmed via the workflow's own log output. The repair function and its one-off workflow were removed after the run, same lifecycle as `diag.yml` earlier today. Triggered a fresh library batch the same day to start the re-walk early -- it hit BharatStock's quota wall immediately (`processed: 0`), already exhausted by this morning's scheduled one-time catch-up run plus the rest of today's testing. The clean-stop fix handled it correctly: no new corruption, cursor held at 499. Real progress resumes once the quota resets (00:00 UTC / 05:30 IST) -- folds into the 9 Oct morning check already planned. Worth a spot-check on the admin dashboard's Library tab after a batch or two land to confirm the zero-data block is actually shrinking.

## Outside review of the methodology document (8 Oct)

Prepared a methodology write-up for an outside options/quant reviewer; their feedback confirmed the
existing 0.20-0.30 delta band trade-off (no change) and flagged two implementable gaps, both shipped
same day: a 12.5% slippage haircut on the credit-spread qualification gate (`rg/strategy.py`,
`CREDIT_SLIPPAGE_HAIRCUT_PCT`) so a thin-liquidity name can't qualify on a mid-price fill it's
unlikely to actually get, and a settled-session log for the expiry-theta module
(`state/expiry_theta_log.json`) so the reviewer's "50-100 settled sessions before scaling past 1 lot"
condition can eventually be checked against real data instead of nothing. Both tested standalone
before landing.

Two further recommendations needed groundwork first, started 14 Oct evening (owner's go-ahead) -- see
Group F above for current state: an ROCE gate on the multi-bagger screen (**done**, live), and an
adaptive band-learning step size in the core forecast engine (**groundwork built**, comparison run
pending before it reaches the live model). A third recommendation -- splitting
"Financial Services" into Private Banks/NBFCs/PSU Banks/Insurance/AMC sub-sectors for the concentration
cap -- was explicitly left as is by the owner: neither NSE's own constituent CSV nor BharatStock expose
that breakdown, and a prior hand-built sector taxonomy disagreed with NSE's own label on 24 of 25
names before it was removed for exactly that reason.

## Where we are

| Area | State |
|---|---|
| Forecast engine (NIFTY, BANK NIFTY, SENSEX) | Working. Day, expiry and month horizons. Ten analytical tools now (was six; the four missing since the original "ten tools" request were added 8 Oct: `macd_cross`, `bollinger_reversion`, `momentum_10d`, `turn_of_month`). |
| Daily job | Runs on schedule (weekdays 18:00 IST), via the Kite login relay. Daily brief confirmed healthy 8 Oct: NVIDIA primary, source field shows `nvidia/nemotron-3-super-120b-a12b`, no Gemini fallback needed. |
| Track record | Running, but still too early: 1 settled outcome per horizon so far, well short of the 20 needed before the app shows a verdict. |
| Live quotes | Working through the relay (`?mode=quote`), a few seconds delayed. |
| F&O suggestions | Published daily. Credit gate reads mid (limit/combo) price, not worst-case; `fill_risk` flag and stop-loss/profit-target prices show on each card. |
| Expiry-day theta harvest | **New 8 Oct, EXPERIMENTAL/UNVALIDATED.** `hub/expiry_theta.py`, a NIFTY 0-DTE iron condor, deliberately separate from the 30-66 DTE stock screen (different, higher risk profile -- severe gamma risk on expiry day). Runs three times on NIFTY's weekly expiry (10:00/12:30/14:45 IST, `expiry-theta.yml`). Risk parameters (3x daily-sigma OTM distance, 1.5x stop-loss, 1 lot) **reviewed and confirmed by the owner 8 Oct.** No backtest exists or is possible (no intraday historical options data). Not yet seen running on a real expiry day -- next NIFTY Tuesday expiry is the first live test. |
| Phone page | Live on GitHub Pages and Cloudflare Pages, signed in with the admin dashboard's email code (relay Version 19). **Owner confirmed 8 Oct: signed in, every tab loads.** Its data and `state/` live in the private repo `market-hub-private`. |
| Stock library (124+ parameters) | Built, batched weekly. The resumable-batching bug is confirmed fixed. **BharatStock's daily quota ran out 8 Oct** (plausibly from the day's own heavy live-batch testing) -- a company-by-company 429 was corrupting data (every company after the first failure got a worthless all-zero entry instead of being left for a retry) until a same-day fix stopped a batch cleanly on the first 429 instead. That fix then exposed a second bug (the auto-chain re-dispatching every ~45-70 seconds once batches started failing instantly) -- also fixed same-day, confirmed live: the chain is correctly **stopped** as of ~13:30 IST 8 Oct, and will stay stopped until manually restarted. A scheduled check will manually restart it the morning of 9 Oct once the quota resets (00:00 UTC) and confirm the multi-bagger-scoring fix (separate issue, zero-price-division bug) actually holds on a real successful batch -- it hasn't been proven yet, every run since that fix landed was quota-blocked before it could prove out. |
| Multi-bagger screen | Merged into the stock-library batch run (8 Oct). Scoring itself not yet confirmed working on live data -- see above. |
| Admin dashboard | Built (Google Apps Script, six-digit email code login, six-hour session). Status/Library/Parameters/Registry/Bulk deals/Back-tests tabs. |
| Smart-money (bulk deals) | Collecting daily; the `bulk_*`/`registry_buys_20d` parameters need more history before they're usable. |
| Email alerts | Built and deployed (relay Version 19). Not yet seen firing on a real batch. |
| News | Not built as a standalone feature; `hub.context` pulls FII/DII, FX, US markets and headlines for the daily brief. |

## To-do, in order (9 Oct 2026; SUPERSEDED by "NEXT STEPS" at the top, kept for history)

### A. Tomorrow morning (9 Oct), once BharatStock's quota resets
1. Manually restart the stock-library-weekly chain (stopped 8 Oct, won't auto-resume until Saturday's cron otherwise) -- scheduled.
2. Confirm the multibagger zero-price-division fix actually resolves `multibagger_batch_written: 0` on a real successful batch -- genuinely unproven so far, every run since the fix landed was quota-blocked first.
3. Confirm the best-effort BharatStock field-name guesses (`dividend_paid`, volume/delivery, working-capital receivable/inventory/payable) actually matched real field names — they fail safe (stay a gap) if wrong, worth confirming either way.
4. Confirm the first real email alert arrives after a library batch finds a qualifying tier 1/2 stock.

### B. Still pending
5. Confirm the expiry-theta workflow actually fires and behaves sanely on the next NIFTY Tuesday expiry — unvalidated by design, so the first live run is also the first real test of the code path itself.
6. Confirm the 18:00 daily run and the library batch are both correctly pulling/saving `state/` and `site/` from the private repo (first week on the new path).

### C. Housekeeping
7. `sector_pe_vs_history` needs 8 accumulated weekly observations before it produces a value (`state/sector_pe_history.json`, started 8 Oct) — nothing to do but wait.
8. `working_capital_days`/`working_capital_change` field-name guesses need confirming against a live BharatStock response (see A3).

## Known problems
- Track record has too little settled history to mean anything yet (by design).
- Data committed before 8 Oct (phone app files and `state/`) stays readable in this public repo's git history.
- The daily brief's reliability depends on NVIDIA/Gemini API availability, outside our control.
- Expiry-theta is deliberately unvalidated and higher-risk than the rest of this codebase's F&O suggestions — treat every output as a hypothesis, not a track record, until real expiry days accumulate.
- BharatStock's daily quota (10,000 requests) is easy to exhaust on a day with heavy manual/test batch runs, as happened 8 Oct. The pipeline now fails safe when it happens (clean stop, no chain hammering, no corrupted entries) but the quota itself is still a real, finite daily constraint.

## Decisions waiting on you
1. Email alerts: the trigger (tier 1/2 discovery + at least 60% of testable library gates passed) is a reasonable default, not yet confirmed against a real alert — easy to tighten/loosen once you've seen one fire.
