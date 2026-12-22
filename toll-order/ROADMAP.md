# Toll Order (formerly Bridge Tycoon): version 5 roadmap

Renamed Toll Order on 30 Nov 2026 at David's request (v5.8). The address moved to /toll-order/ the same evening;
/bridge-tycoon/ redirects there and its old offline worker clears itself. Saves carry on (save keys keep the old name). Existing players see a one-off telegram about the new name.

Read this at the start of every session and update it at the end of every phase.
Each phase is built, tested, and published on its own to leighbedford.com/toll-order/ (noindex kept; was /bridge-tycoon/).
Never publish a phase that fails its tests. If time runs short, publish the last phase that passes and
record exactly where work stopped.

## The phases

| Phase | What | Status |
|---|---|---|
| 1 | Pausing contract notices, public opinion, government stance, elections, newspapers, Standing panel | **Done**, 29 Nov 2026 |
| 2 | Credit rating: measures, bands, Bank Rate plus spread, borrowing limit, bonds, minimum rating for contracts, rivals on the same system. Also, at David's request: a road register and a fix for tender roads whose panels broke | **Done**, 30 Nov 2026 |
| 3 | Screen and tariff: full-screen Office (paused) for the books, slimmer floating bar, full screen; company tariff (share of time saved, follows prices each January, real rises capped at 5% a year, own-price lock per road), maintenance standard and automatic resurfacing, local discounts and season tickets (moved from Phase 4) | **Done** with Phase 4, 30 Nov 2026 |
| 4 | Technology through time to 2030: money and prices to 2030 (decimal 1971), dated bridge and tunnel types, motorway standard, safety kit by year with "bring up to standard", vehicles and traffic mix, petrol and charging, eras 1965 and 1995 | **Done** with Phase 3, 30 Nov 2026 |
| 5 | Terrain (contours, cuttings, tunnels and viaducts) and the elastic control. Heavier lorries: each rise in the weight limit sends one letter listing bridges at risk; strengthen, weight-limit or accept the risk | **Done**, 30 Nov 2026 |
| 6 | Stock exchange listing (float once, share price from value and grade) and hostile bids as notices; final balance on Easy, Normal and Hard over 1905 to 1935 and 1905 to 1975. Also, at David's request: in-house reports (pay for advice, better the more you spend), Previous and Next on a road's page, a smaller elastic control, and the game opening in landscape | **Done**, 30 Nov 2026 |

Plan revised 30 Nov 2026 at David's request: the network grows large by 2030, so pricing and upkeep must work
company-wide before technology lengthens the game. **Rule for every phase:** history changes the world by itself,
and each phase adds no more than one or two new decisions for the player. **Test every phase:** a company of
about 50 roads left alone for ten normal years needs no routine taps (tolls keep pace with prices, surfaces are
kept up, opinion holds).

The full brief for each phase is the v5 prompt; the short version of what each needs is below under "Notes for later phases".

## Done

### Phase 1, 29 Nov 2026
Commit e90157c, "Bridge Tycoon v5 phase 1: standing, elections and contract notices".

- **Contract notices pause the game.** Government tenders, re-lets and invitations arrive as letters with a
  compact grid (cost and could-reach, risk, build time, traffic, term, closing date). Buttons: Not interested,
  Show on map, Review in Contracts. Review keeps the game paused with a "Paused to review" banner and Resume;
  closing the panel or pressing a speed also resumes. Notices queue; a notice whose contract has gone is skipped.
  Game letters (Select Committee, nationalisation, Bill thrown out, welcome) use the same queue and pause.
  Menu setting: "Contract notices: pop up and pause" or "telegram only".
- **Public opinion** (S.rep, kept under the old name so saves load) moves 5% of the gap a month towards a target:
  safety (vehicle-km weighted accident risk), value (car toll against the free-flow time saved: up to 50% fair,
  60% neutral, beyond that it rankles), price rises in the last year, reliability (condition, share of traffic on
  roads under 40%, closures, congestion), local effects (bypasses, cafés, lamps, junctions, demolition through
  city centres beyond the cities at each end, works), past conduct (memory of bad years, forgiven over about
  eight years, and a smaller goodwill from good service), and an "under inquiry" penalty while a Select
  Committee sits. Accidents and openings give jolts that fade; accident jolts shrink with network size.
  Effects: drivers' perceived delay and perceived toll (low opinion makes tolls feel up to 2.5 times dearer),
  services income, landowner objection and strike chances.
- **Government stance** (S.gov) moves 6% a month towards: party attitude, delivery record (D&B on time, roads
  handed back well, late penalties, rescues), fair dealing (tolls and safety; size only counts with high tolls
  or poor safety, and above half the traffic the fair-toll line tightens), national champion bonus, public
  opinion (weight 0.35, 0.55 in the year before an election, 0.2 just after), Parliamentary agent (+4 for a
  monthly fee), difficulty bias. Levels Calm, Watchful, Wary, Hostile replace the v4 Parliamentary mood.
  Effects: tender and re-let scores, invitations without tender (stance 72+, not above half the traffic),
  Bill time (+3 months when Wary, -1 at 70+), fees, refusals, caps on new roads, grants of 20% on the water
  section of great crossings (65+), Select Committees, nationalisation.
- **Select Committees** for any company: Hostile; or Watchful and opinion under 38; or opinion under 30
  whatever the government. Caps tolls at the suggested toll for up to ten years, re-based each January,
  new roads included. Lifted early after two years if stance is Calm and opinion 50+.
- **National champion**: share 20%+, fair tolls, safe roads, opinion 62+, stance 55+; loses it with slack.
  Never has a Bill thrown out, safe from nationalisation.
- **Elections**: dated table 1906 to 2024 (GOVTS in p11.js), parties with attitudes (private, neutral,
  coalition, public). A new government moves stance 40% of the way at once. After 2024 elections are
  scheduled every five years but the table has no results yet (Phase 3 must decide them).
- **Nationalisation**: only a government that favours public roads and has a majority; at most one proposal
  per government; picks the company in the worst standing with stance under 25 and three or more roads;
  small monthly chance; two years' notice; dropped at stance 35+, if the company becomes a champion, or if
  the government changes. Pays 70% of value; roads become free trunk roads; the company carries on.
- **Press**: headlines for big moves in opinion or stance (the component that moved most picks the story),
  elections, champions, committees, nationalisation. Kept in S.press (last 12) and shown in Standing.
- **Standing panel** from the opinion dial or government stamp in the top bar (and the menu): both scores with
  full working, mood scale, champion, committee and nationalisation cards, agent, press, rivals' scores.
  Finances now just summarises standing. Companies cards show opinion and stance.
- **Competition** (so the market stays a market): from 40% of toll traffic, investors back challengers
  (capital raised every 18 months, up to 7% of the leader's value) and rivals build alongside the leader's best
  roads; above half the traffic the government gives other bidders an edge in tenders and re-lets; above 60%
  no takeovers or mergers of rival companies.
- **Rivals**: keep a cash reserve, sell their weakest road at auction before folding, are rescued with a
  sustainable debt when three or fewer remain, widen jammed roads, cautious firms trim tolls when unpopular.
  A planned merger is dropped if it would leave fewer than three rivals.
- **Suggested toll** now uses the free-flow saving, so jams on your own road no longer lower it.
- **Random numbers** are seedable (BT.seedRandom) so bot runs repeat exactly.

### Phase 2, 30 Nov 2026
Commit: "Bridge Tycoon v5 phase 2: credit grades, road register and fixes" (see `git log -- bridge-tycoon`).

- **Bug fixed (reported by David):** roads won by tender stored their bill of quantities in a different shape,
  so the road panel crashed at "As built" and condition, upgrades, services and the contract section never
  showed. Tender roads now use the normal bill format, older saves are repaired on load, and a faulty section
  can no longer blank the rest of the panel. dev/sweep.py now opens every panel for every road, company and town
  after long bot games and presses the everyday buttons, so this kind of fault is caught.
- **Road register** (new Roads tab, engraved milestone icon): totals (roads, km, traffic, profit and return
  on cost, traffic-weighted condition, accidents this year, tolls against time saved), "Needs attention"
  grouped by road (closed, worn, maintenance off, jammed or busy, high accident risk, losing money, tolls
  over 60% of time saved, concessions ending, work stopped or late), then every road as a card sortable by
  profit, traffic, condition, risk or return, and roads being built with progress and overruns. Accidents
  are now logged by date (r.accLog); roads record their real opening date (r.opened).
- **Credit grade** (p12.js) for you and every rival, called the bank's credit grade before 1970 and a credit
  rating after. Measures with working in Finances (and for rivals in their company page): gearing (net
  debt over roads valued as in Companies plus cash, 40%), interest cover (30%), debt payback (30%, leaving
  out money in roads still being built). Notches: track record (months in debt, late months, rescue: -1;
  clean three years with three roads: +0.5), concentration (one road over 60% of income: -0.5; six roads
  under 15% each: +0.5), building (over 30% of value: -0.5, over 50%: -1), standing (Select Committee or
  nationalisation threat: -1, opinion under 35: -0.5, national champion: +0.5). A company with no roads open
  is BBB, or BB if heavily borrowed. The score is smoothed and the grade moves only when it passes 0.6
  beyond a boundary. Outlook from the trend over a year, with a warning telegram before a likely cut.
- **Interest**: dated Bank Rate table 1905 to 2025 (BANK_RATE in p12.js) plus spread AAA 0.5% to CCC 8%,
  repriced monthly for bank loans. Bank Rate moves of a point or more make the press.
- **Borrowing limit**: by grade, a multiple of yearly operating profit plus a share of road value
  (AAA 6x + 55% down to B 1x + 10%, CCC nothing), never below a starting facility (£50,000 in 1905 money,
  shrinking below BBB). The bank stands by the limit it had when you started a road until that road opens
  (e.crCommit), so a downgrade mid-build cannot strand you.
- **Bonds** from BBB: 20-year, fixed at Bank Rate plus your spread on the day of issue, at least £50,000
  in 1905 money, counted in the limit, repaid at maturity (the bank lends any shortfall), buy-back at 3%.
- **Contracts need a grade**: BB, or BBB for those costing £60,000 or more in 1905 money; shown on notices
  and in Contracts; rivals and invitations obey it.
- **Rivals** on the same system: interest, limits, merger choices (buyers BBB+, targets B or worse), offers
  (BB+). Their grades show on Companies cards and their company pages (reported figures; hidden debts unseen).
- **Sell a road**: ask the rivals for offers on any of your roads, once a year per road; they bid around
  its value. A lever for a company the bank has turned against.
- **Value follows opinion**: the multiple on yearly profit runs 7 to 11 with public opinion for you as well
  as rivals (it was a fixed 9 for you).
- **Rebalancing found by the bots**: public memory of bad conduct lasts about twelve years and is deepened by
  each committee and renewal; a sitting committee costs 9 points; committees are renewed for five years
  unless opinion is back to 42 (or lifted after two years at 46 with a Calm government); unmaintained roads
  cost a little; forced price cuts earn at most +2; opinion moves 6% of the gap a month. Competition help
  for challengers eased (pressFrom 0.45, challengeFund 0.05) because credit now reins in leaders.
- **Welcome letters**: version 4 saves get the version 5 letter (now mentioning roads and credit); Phase 1
  saves get a short "road register and credit grade" letter (S.v5p = 2).

### Phases 3 and 4, 30 Nov 2026
Commit: "Bridge Tycoon v5 phases 3 and 4: the Office, company tariff, sliders and technology to 2030". A test build
went up first at /bridge-tycoon-test/; David tried it and asked for sliders, then for the phases to be issued
with the two minor test misses below recorded as known issues. The test build has been removed.

- **Sliders** (David's request): tender bids, re-let premiums, auction bids, bank loans (one amount with Borrow
  and Repay) and bond issues have a slider for a rough figure, with + and − kept for fine-tuning (p14.js:
  slideRow, SLIDES; the figure updates while dragging and the page redraws on release).

- **The Office.** Roads, Contracts, Finances, Companies and Standing open full screen as tabs, with the game
  paused while it is open (p14.js: enterOffice, leaveOffice, officeBarHTML). Tapping a road there opens its page
  beside the map with "Back to Roads". The bottom bar is four floating buttons (Build, Bypass, Services, Office,
  with one badge) about 46px high, plus a full-screen button where the browser allows it (iPhone gets an "Add to
  Home Screen" note instead).
- **Company tariff** (S.tariff): price level as a share of what the time saved is worth (30% to 90%, Standard
  50%), lorry multiple, local discount (about -10% of car tolls, opinion +4), season tickets (about -8%, -4% in
  a slump, opinion +2). Each January tariff roads are repriced: they follow prices, and rise at most 5% a year
  on top (riseCap). A road pressed by hand keeps its own price (r.own) until put back on the tariff. Upkeep
  standard: maintenance all on or off with exceptions, automatic resurfacing below 40, 50 or 60%, and safety
  kit fitted when it becomes expected. Older saves start at the level their roads are priced at; roads priced
  well away from it keep their own price.
- **Money of the day.** CONFIG.costIndex is the price level to 2030 (90 times 1905), with real incomes from
  1935 (3.5 times by 2030). Building costs follow costIdx() (prices and three quarters of real wage growth).
  Tolls, running costs, services and what time is worth (tollIdx, runIdx, timeIdx) stay flat to 1935, as the
  game was balanced, and follow prices after. Contract caps, Parliament's caps and shadow tolls follow prices
  from signing. Old money (£ s d) until Decimal Day, 15 Feb 1971, then new pence. Whole-penny tolls before 1971.
- **Technology** (p15.js): dated traffic growth (wars, the post-war boom, slowdowns, 2008, 2020), lorry share
  and lorry speeds, faster and wider free roads from 1935, fewer and less harmful accidents per mile, electric
  cars from 2012 (rapid chargers beside petrol stations). New: Motorway standard from 1958 (70 mph, safer,
  two to four lanes); cheaper bridges from 1950, suspension bridges 1960, immersed tubes 1965, tunnel boring
  1985, wind-shielded bridges 1995; no new transporter bridges after 1939. Safety kit by year (white lines
  1925, cats' eyes 1935, emergency telephones 1959, crash barriers 1965 on motor roads, CCTV 1990, average speed
  cameras 2000), each expected ten years later; "Bring up to standard" per road and for all roads. Looks for
  1965 and 1995. Government events 1949 to 2020; elections after 2024 decided by time in office.
- **Competition.** From 1948 the Monopolies Commission blocks new road Bills for a company above 60% of toll
  traffic (70% before 1948). When the leader is above 60% and fewer than four rivals trade, a gone company is
  refloated with fresh money (at most every eight years). Rivals' price wars stop at half their own toll.
  Rivals bring old roads up to the standard of the day and fit safety kit (cheapskates late). Rival road cap
  25 before 1945, 45 after. Accident and building-site jolts to opinion shrink with network size.

**Tests, 30 Nov 2026.**
- 1905 to 1935, seeds 1 to 6, six bots: nine of ten targets met. Splurge: five of six recover; seed 5 picks weak
  roads, is CCC by 1918 and goes bust in 1922 (dev/health-p34.md).
- Holdout seeds 7 to 12 (fair, gouger, splurge): all met except one splurge (seed 9) caught by the 1920 Bank
  Rate spike (dev/health-p34-holdout.md).
- 1905 to 1975, seeds 1 to 3: all met (best bot fair 3.5 times the top rival, worst seven years above 70%).
- 1905 to 2030, seeds 1 and 2: all met except the fair giant's opinion, which ends at 60 against "above 60"
  (congestion: the fair bot does not widen to motorways).
- Hands-off (dev/handsoff.py): a 31 to 40 road company left alone 1960 to 1975 on the tariff and upkeep
  standard ends at opinion 62, AAA, tolls 40-43% of time saved, no worn roads, real profit up 2.3 to 2.5 times.
  The same company with tolls frozen and no standard ends at opinion 32 to 38, 17 to 27 worn roads, losses.
- Panel sweep after 25 and 125 years, and old saves (Phase 2 and version 4): no errors.

### Phase 5, 30 Nov 2026
Commit: "Bridge Tycoon v5 phase 5: terrain, heavier lorries and the elastic control". Brief: the Phase 5 prompt
(Claude doc), written with David on 30 Nov 2026.

- **Terrain map** (p16.js). A 1 km height grid built at load from the ground classes: smoothed, roughened where
  high (RELIEF_K 2), valleys carved within 4 km of rivers, and 23 named peaks anchored roughly in place (Ben Nevis
  to Snaefell, game heights). Painted into the map tiles as hill shading lit from the north-west with height
  tints, contours every 100 m (shown when zoomed in) and 300 m (heavier), and peak labels. The hill, mountain and
  moor shading and the £ cost map are gone; bog, marsh, floodplain and forest stay. The ground survey shows height.
- **Cuttings, tunnels and viaducts.** New plans sample heights every 250 m and fit the road to its standard's
  steepest gradient (1 in 12 to 1 in 25). Cuttings and embankments are paid by depth; cuttings over 25 m and
  embankments over 20 m are offered as Deep cutting or Tunnel, Embankment or Viaduct (cheapest by default), shown
  on the map and in the bill. Rough-ground rates are now hills 2.4, mountains 3.4 (were 3.0 and 4.5); the climb
  is paid in earthworks. Sharp bends at waypoints cap the design speed (over 20 degrees 45 mph, over 40 degrees
  35, over 70 degrees 30), so winding valley roads are cheap early and slow later. Lorries lose a minute per 200 m
  of climb. Existing roads keep their as-built analysis (TECH_EXIST).
- **Heavier lorries.** Limits rise to 32 t (1964), 38 t (1983), 44 t (2001). Each rise checks every road whose
  bridges were built for less: a chance per bridge by type and era (iron and early steel before 1930 high; short
  arches and 1950 to 1975 concrete medium; poor condition worse). Your roads come in one letter with Strengthen
  (30% of the crossings' cost, three months at 30 mph under traffic), Weight limit (lorries routed away) or Accept the risk (8%
  a year of a three-month emergency closure at twice the price), plus "all" buttons. Rivals answer by style.
  Flags on the road's page and in the Office.
- **Elastic control** for bids, re-lets, auctions, loans and bonds: a short track, the handle springs back; the
  further you pull the faster the figure moves (full pull crosses the range in about four seconds); hold to keep
  going; stops at its limits with a bump; arrow keys step.

**Tests, 30 Nov 2026** (dev/health-p5*.md, bridges-p5.md, valley-p5.md, handsoff-p5.md):
- 1905 to 1935: nine of ten as before (the same splurge seed 5 outlier). Cost calibration over 746 routes:
  median unchanged, hill routes 6% cheaper (limit 20%).
- Valley or direct: the valley route has the better payback in 1910 on 4 of 6 hill crossings; the direct line on
  3 of 5 in 1965 and 4 of 5 in 1975.
- Sweep after 25, 82 and 125 years (elastic controls, weight letter): no errors. Terrain built in about 0.1 s.
  A 1975 save from the live game (phases 3 and 4) loads and runs on.
- 1905 to 1975 (final build): two misses, both long-run balance for Phase 6. A rivals-only run (seed 3) has one
  company above 70% for 13 years (limit 10) as weaker rivals keep failing in the 1960s despite refloats; and the
  fair bot ends 4.3 times the top rival on average (band 1.5 to 4; 3.5 to 4.8 across builds, run-to-run noise).
  Refloats now come every five years, or whenever the leader is above 70%.
- 1905 to 2030: all met except the fair giant's opinion, 58 and 60 (known since Phase 4).
- Rivals answer a weight rise by strengthening when they can afford it, otherwise accepting the risk; only roads
  with under 100 lorries a day get a weight limit (the test bot does the same).
- Hands-off: as before (tariff company ends at opinion 64, AAA; frozen company at 38 with 29 worn roads).
- Bridge choices: whole-company worth (dev/bridges.py, three branches from the same 1963 company) differs by
  only a few per cent between policies, inside the game's run-to-run noise, because bridge bills are small
  beside a big company. So the check is now road by road (dev/bridgeroads.py): at the 1964 rise, on 53 roads
  at risk over three seeds, strengthening is the cheapest choice over 25 years on all 33 busy roads, accepting
  the risk costs 2.3 times as much, and a weight limit costs far more in lost lorry tolls. PASS. David asked for the bridge tuning, then issue, on
  30 Nov 2026; the long-run misses above go to Phase 6's final balance. The choice matters most to a company short of cash, which may defer with a risk.

### Phase 6, 30 Nov 2026
Commit: "Bridge Tycoon v5 phase 6: reports, the Stock Exchange and final balance". Brief: the roadmap's Phase 6
line plus David's requests of 30 Nov 2026 (landscape, click paths, a smaller elastic control, in-house reports).

- **Opening in landscape.** The homepage no longer says "best played on a phone held sideways". Starting or
  continuing a game on a touch screen goes full screen and locks landscape where the browser allows (Android
  Chrome, the installed app); iPhones keep the "turn your phone" card, as Safari cannot lock orientation.
- **Click paths.** Reviewed: building is Build, two taps, Confirm; tolls are on the road's own page; the Office
  holds the books. The one back-and-forth was reviewing roads one after another (open, Back to Roads, open the
  next). A road's page now has Previous and Next, in the register's sort order, or through the flagged roads when
  opened from Needs attention; Back to Roads stays. On narrow phones the floating bar drops its words beside an
  open panel so it no longer runs under it.
- **Elastic control** is smaller (78 by 18 px, 14 px handle) and sits on its own line under the figure.
- **Reports** (Office, new tab). Three levels, priced from your worth: a quick note (0.2%, a clerk picks a few
  routes from a long list more or less at random, rough figures, may miss things), a full report (0.6%, the eight
  best routes near your network, figures within about 20%, leaves out roads well beyond your means) and a
  thorough study (1.5%, sixteen routes, sound figures, only roads you could fund even if the build overran).
  Suggestions: new roads (Plan it opens the plan on the map), the tariff, widening, a higher standard, safety,
  resurfacing, weak bridges and loss-makers to sell, each with a button. Items count as done only when the work
  happens. A report is marked out of date after two years.
- **Stock Exchange** (Finances). Float once, with three open roads: sell 25%, 49% or 60%. Price: your worth times
  0.65 to 0.95 by credit grade, plus a premium for fast-growing profits (up to 1.6 times). Investors own that share
  of each year's profit and 30% of it is paid out each January; the dividend is passed if cash is short or the
  grade is BB or worse, and the share price suffers for a year. Share price from worth, grade, opinion and growth.
- **Hostile bids**, only when more than half is outside: a bidder offers 30% over the market, half the time
  when the shares look cheap (under 90% of worth), otherwise rarely. A pausing letter offers Accept (the game
  ends, taken over) or Fight (fees of 3% of worth; success from 45%, more with good opinion and grade).
- **Monopolies Commission** (from 1948): any company above 70% of toll traffic for three years running must sell
  roads (not its two busiest) at a fair valuation to smaller companies, or to newly floated ones, until it is
  near 60%. You get a letter listing the sales.
- **Balance.** Aggressive rivals only attack a player with three or more open roads (fledglings were being
  strangled on Hard). Hard: committees come sooner (opinion thresholds +6), rivals take ten years to reach full
  building pace, attack chance 0.25 (was 0.4). Easy: rivals build a little faster (0.22) and raise money as on
  Normal (0.07); a public outcry (opinion under 36) forces a committee even under a friendly government. All
  difficulties: a company with opinion under 20 loses government stance (public outcry). The fair test bot now
  upgrades jammed roads that are already at full width to the next standard (a good player's congestion relief).

**Tests, 30 Nov 2026** (dev/health-p6*.md, p6-reports.txt):
- 1905 to 1935, Normal, seeds 1 to 6, all six bots: 10 of 10, the first set where no splurge bot goes bust.
- Holdout seeds 7 to 12, Normal: 10 of 10. But over 30 years the gouger out-earns the fair bot here (1.7 against
  1.0 times the top rival; Phase 5 had 0.75 against 0.33): once capped it charges the suggested toll, as the fair
  bot does, and skimps on upkeep. Over 70 years gougers go bust or shrink.
- 1905 to 1975, Normal: 9 of 9. Fair bot 3.1 times the top rival (was 4.3); nobody above 70% (was 13 years).
- Easy, 1905 to 1935: 10 of 10. Easy, 1905 to 1975: 8 of 9; the fair bot ends 5.0 times the top rival (band 1.5 to 4).
- Hard, 1905 to 1935: 9 of 10 (splurge seed 2 ends CCC). Hard, 1905 to 1975: 9 of 9; the cautious bot leads
  (1.9 times), and the fair bot, which borrows to expand, goes bust in two of three.
- 1905 to 2030, fair bot: seed 2 ends 2.8 times the top rival at opinion 55 (target above 60, known since Phase 4);
  seed 1 goes bust in 1937 (as in its 70-year run).
- Reports (dev/p6.py reports: a bot that acts only on what reports say, seeds 1 to 6, 30 years): median worth
  £2.2m with quick notes, £3.3m with full reports, £5.6m with thorough studies, for £39k, £84k and £234k of
  reports. Spending more gives better advice; means are noisy because a bot that trusts a report can stall.
- Stock Exchange (dev/p6.py stock and stock2): floating cost the fair and aggressive bots worth (fair: median
  £3.0m to £4.7m against £5.5m unlisted, 40 years), because neither was short of money and dividends grow with
  profits. A gouger floating 60% was bid for and taken over in four runs of four; a well-run company never was.
- Hands-off (seeds 2 and 3): the tariff company ends 1975 at opinion 61 and 62, AAA, no worn roads; frozen 21 and
  42 with 26 and 20 worn. Seed 1 went bust while growing.
- Sweep after 25 and 82 years, with reports, plans from reports, road stepping, a float and a bid: no errors.
- David accepted the misses above and asked to publish, 30 Nov 2026.

### Phase 6.1, 30 Nov 2026
Commit: "Bridge Tycoon v5.7: junction tolls by distance, fairer competition, fewer interruptions". Brief: David's
requests of 30 Nov 2026 after Phase 6 (junction roads carrying little traffic; tolls by the share of road driven;
act on the accepted misses; rivals building on the same route; fewer notifications and contracts).

- **Junction roads.** A road ending at a junction was priced against a guessed free trip from the junction (a
  winding lane at 1905 speeds), which overstated its saving and set tolls too high. It is now priced from the
  journeys it serves: from its town, along it and the road it joins, to that road's end towns. Each saves the
  free-road time (today's speeds) less the time this way, and the road takes its share by distance driven.
  Drivers already paid the road they join pro rata. The tariff, the fairness check in opinion and the road's
  page use the same figure. Test: a 12 km branch to Wigan went from a 9d toll and 1,334 vehicles a day to 1d and
  3,325; a Mersey branch that really does save time kept a high toll.
- **Same-route competition.** Rivals (challengers to a dominant firm, and aggressive rivals) now build alongside
  an existing toll road only where it fails its users: tolls over 70% of the time saved, traffic above capacity,
  or a surface under 40%. The telegram says which. Rivals also now take a jammed road that is already at full
  width up a standard, as a good player would.
- **Fewer interruptions.** Government tenders every 18 to 30 months (was 8 to 16): contract letters halve.
  Routine news about others goes to a Business news list on the Office's Companies page, not a telegram: rival
  roads started and opened, capital raised, takeovers, rival committees and credit, tenders you did not bid for,
  end of winter or slump, road reopenings, Bank Rate when you have no loan. Bypass suggestions at most every two
  years, for towns your roads serve. One test game: telegrams 17 a year to 10, contract letters 29 to 14 in 30 years.
- **The accepted misses.** Select Committees cap tolls at 85% of the suggested toll (was 100%). The Monopolies
  Commission acts at 50% of traffic, not 70%, for a company with opinion under 25. Motorways can widen to five lanes
  each way from 2006 (all-lane running). Easy rivals start a little richer (0.85) and raise money a little faster
  (0.085); Hard rivals raise money a little slower (0.085).

**Tests, 30 Nov 2026** (dev/health-p61*.md):
- Also found and fixed: a road being widened ran at the 15 mph works limit, and pricing used that speed, so a
  road under works in January was repriced on the tariff to about 1d and could then only climb back 5% a year.
  Rivals read it as overpriced too. Pricing now uses the road's normal speed (a worn-out surface still counts).
  Hard rivals now take fifteen years to reach full building pace (was ten).
- 1905 to 1935, Normal, seeds 1 to 6, all bots: 10 of 10. Fair 1.7 against gouger 1.3 times the top rival.
- Holdout seeds 7 to 12: 10 of 10. Fair 1.8, gouger 0.7 (was 1.0 against 1.7 in Phase 6).
- 1905 to 1975, Normal: 9 of 9. 1905 to 2030: all met; the fair giant ends at opinion 60 and 62 (was 55).
- Easy, 1905 to 1935: 10 of 10. Hard, 1905 to 1935 (six seeds): 10 of 10, the gouger goes bust or nearly.
- Hard, 1905 to 1975: 9 of 9 (cautious 3.0 times the top rival).
- Easy, 1905 to 1975: 8 of 9. Over six seeds the cautious bot ends 6.3 times the top rival (target 1.5 to 4;
  seeds range 0 to 11.8), the fair bot 2.3 and the gouger 0.6. Easy rivals are weaker by design and in some
  games stay small, so a careful player runs away with it.
- Hands-off (seed 2): the tariff company ends 1975 at opinion 67, AAA, no worn roads; frozen 38 with 24 worn.
- Sweep after 25 and 82 years: no errors. Telegrams in one test game: 17 a year down to 10.
- David accepted the Easy 1905 to 1975 miss and asked to publish, 30 Nov 2026.

### Version 6, phases 6A to 6C, 30 Nov 2026
Commit: "Toll Order v6.0: upgrade programme, calmer map, chapters and scorecards". Brief: the version 6 prompt
(Claude doc, 30 Nov 2026). Issued together at David's request ("do 6a to 6c").

- **6A Upgrade programme** (p18.js, Office Roads page). Rules: widen above 85, 95 or 105% of capacity; go up a
  standard when full width and still jammed; bring roads over 800 vehicles a day up to the day's standard; answer
  lorry-weight rises (strengthen what carries lorries and can be afforded, limit quiet roads). Budget: 0 to 60% of
  last year's profit, default 30%, never borrows, a year's underspend carries over; jobs let each quarter, worst
  problem times traffic first; at most one road in eight under works and never two that meet; a job over twice the
  budget waits for you. "Next in the programme" list with Do it now and Skip this year; one telegram each January;
  "Leave as it is" on a road's page. Resurfacing and kit stay in the upkeep standard. Test bots keep their own
  upgrade logic (programme off), so market health is comparable with Phase 6.1.
- **6B Calmer map** (p19.js). The top-right button cycles Your roads, Problems, Traffic and Everything (default Your
  roads from ten roads). Others' roads faded; Problems shows one pin per flagged road (reason in a chip when zoomed
  in); Traffic shades toll roads green to red by use of capacity, no dots; zoomed out, a quarter of the dots and
  bigger towns only. A road's page now opens with "Needs attention" in one line.
- **6C Chapters and scorecards** (p20.js). The Motor Age 1905 to 1945, The Motorway Age 1945 to 1975, The Modern
  Network 1975 to 2030. Each ends with a pausing scorecard: grade A to E from worth against the biggest rival
  (40%; 1 times = 50, 3 times = 100), opinion, safety (120 less 80 times traffic-weighted risk) and towns over
  50,000 reached (35%, 55%, 70% of them hoped for), 20% each; opinion under 30 caps the grade at D. Carry on, or
  Finish here (the save is cleared, grades kept on the device and shown on the title screen). New games can start
  in 1945 or 1975 from a ready-made company (out/starts, built by dev/starts.py: the fair bot on the first seed that
  reaches 8 roads by 1945 and 20 by 1975) in the North West, Yorkshire, North East, Midlands or London and South East;
  the bots build nothing in the other four regions, so those starts are not offered. Goals are grouped by chapter
  and the goal pin points at the current chapter; three new late goals (ten motorway-standard roads, national
  champion, AAA), paid in the money of the day. A one-off "New in version 6" letter for existing saves, with the
  programme on at 30% and buttons to keep it, turn it off or open it.

**Tests, 30 Nov 2026** (dev/health-p6c-cards.json, dev/handsoff-v6.md, dev/laterstarts.md):
- Upgrade programme, hands-off 1960 to 1990 with no taps (dev/handsoff-v6.md): at 30% of profit, opinion 63 and 65
  against 57 and 62 with tolls alone, real profit 1.6 to 2.9 times higher, average use of capacity 1.35 to 1.39 against
  1.63 to 1.65, and fixable jams 10 and 0 against 23 and 21. At 45%, no fixable jams in either seed. The jams left are on
  roads already at full width and the best standard of their day (four-lane motorways before 2006), so the brief's
  "under 100% of capacity" cannot be met by the programme; it now does everything that can be done.
- Map views draw no slower than before (21 ms Everything, 16 Your roads, 17 Problems, 12 Traffic).
- Later starts (dev/laterstarts.md): all ten (1945 and 1975, five regions) run ten years left alone and with the fair
  bot with at least three rivals, no company above 70% of traffic, opinion 65 to 74 and no busts.
- Scorecards, 70 years Normal, seeds 1 to 6 (dev/health-p6c-cards.json): the fair bot gets B or better in both
  chapters in 4 of 6 (the two misses went bust early); the gouger D or worse in all 6; the aggressive bot mostly D in
  chapter 2. To 2030, seeds 1 and 2 (dev/health-p6c-2030.md): fair B, B, B and A, A, B; gouger E, E, E and D, E, E.
- Market health (programme off, as before): 30 years Normal, seeds 1 to 3 (dev/health-p6-v6.md), 70 years seeds 1 to
  6 and 125 years seeds 1 and 2: every target met. Fair giant at 2030 ends with opinion 60 and 62, two times the
  biggest rival, three rivals left.
- Sweeps at 25 and 82 years OK.

### Version 6.1, a finer map, 1 Dec 2026
David asked for more detail and fewer straight edges (coast, woods, moors, fens, railways, rivers), from real data
where possible, with build costs following the new shapes, plus smaller rivers, more woods and parks, and texture in
the lowland. The map is rebuilt by mapbuild/ (Python; the data is downloaded, not kept in the repo):
- **Coast**: OpenStreetMap land (geo-maps countries-land-100m, ODbL) for Great Britain, Ireland, Man and France,
  about 24,000 points against 3,900, with the Northern Ireland border taken from the same data. Narrow tidal water
  the finer coast opens up (harbours, creeks, the upper estuaries) would have counted as open sea and blocked roads,
  so mapbuild/inlets.py finds sea that open water cannot reach through a channel at least 2.5 km wide and adds it
  to the estuary it belongs to or to one of 38 named harbours and creeks (57 waters in all; estuaries now classes 32 to 127, lakes 128 up).
- **Rivers and canals**: the game's rivers traced on OS Open Rivers (OGL v3) by name, gaps bridged, with their
  navigable and floodplain stretches carried over; Northern Ireland's rivers, the canals and the Highland line are
  the hand lines smoothed. 456 smaller rivers (at least 100 km of river upstream) are added in three sizes that
  appear as you zoom in; they count as stream or river crossings and carve shallower, narrower valleys.
- **Railways**: the named main lines follow Natural Earth's track between the hand waypoints.
- **Woods, moors, hills, mountains, fens**: the hand outlines are smoothed and roughened with seeded noise, so heights,
  hill shading and costs follow natural edges. 62 woods and parks of about 1905 are added (royal forests, Caledonian
  pinewoods, deer parks and estates; no Forestry Commission plantations), all costed as forest. Trees are scattered
  rather than in a grid; parks are paler with sparse trees.
- **Lakes**: OpenStreetMap shores for the hand lakes and 24 more natural lakes and lochs (Natural Earth where the
  OpenStreetMap extract cuts a long loch into pieces).
- **Lowland**: a faint patchwork of fields from 2 px per km, drawn under the hill shading, which now lets it show in
  the lowland and hides it as the ground rises.
- **Crossings**: a spatial index finds them quickly; a road that crosses the same winding river or railway again
  within 4 km is counted as keeping to one bank (one bridge for an odd number of crossings, none for even).
- **Speed**: the coast is cut into short pieces so a tile strokes only nearby coast; new tiles render faster than in
  6.0 despite the extra detail. The map file is 238 kB (detail polyline-encoded).
- Credits for the data are in the menu.

- Follow-up the same day (draw only, no retest at David's request): woods, parks and fens are multiplied over the
  hill shading so slopes and contours show through them (a wood on a mountain reads as both); the free local roads
  (still fictional) are drawn along the easier ground between their towns, found on the 1 km height grid inside a
  corridor about the straight line, avoiding water and steep or high ground, with a gentle seeded meander, and cased
  like an old touring map when zoomed in. Traffic and journey times still use the old straight lines.

**Tests, 1 Dec 2026**: every market-health target met.
- 30 years Normal, seeds 1 to 3 (dev/health-map61.md); 70 years, seeds 1 to 6 (dev/health-map61-70y.md); 1905 to 2030,
  seeds 1 and 2 (dev/health-map61-2030.md). Fair giants end with opinion 62 to 76, at least three rivals in every run,
  no company above 70% of traffic for more than five years.
- Change to watch: the gouger bot now goes bust by about 1915 in five seeds of six (it used to survive with 12 to
  20 roads). Its first roads now cross the real, winding railways (Liverpool to Warrington crosses the Liverpool and
  Manchester line twice), and level-crossing delays cut the time saved, so its 1.5 times tolls look worse and
  opinion and credit fall sooner. Over all 105 town pairs 15 to 60 km apart, level crossings per 100 km are about
  the same as before (2.0 against 2.2), build cost per km is 2% lower, 1.9 stream bridges per 100 km are new and
  invalid straight routes fall from 13 to 8.
- Later starts rebuilt (out/starts); ten years from each: at least three rivals, opinion 68 to 77, no busts. The
  1945 North West company with the fair bot reaches 71% of traffic for four years (within the ten-year limit).
- Upgrade programme, hands-off 1960 to 1990 (dev/handsoff-v61.md): opinion 63 and 64 against 57 with tolls alone,
  real profit twice as high, fixable jams 10 and 8 against 29 and 32.
- A 25-year game from version 6.0 loads and runs on the new map; all its roads are still valid. Sweeps at 25 and
  82 years OK. Towns all on land; the Dartford and Tay crossings now sit on water as they should.

### Version 6.2: networks and tolls as a share of time saved, 1 Dec 2026
David's question: does Brighton to Southampton traffic use a road joined at a junction near Portsmouth, and do towns
linked through other towns trade through them? The routing always allowed both; what stopped it was price. Each road
charged its own toll, and Portsmouth had free roads only to London and Reading (it is on an island), so suggested tolls
round it were inflated and a through trip paid two of them. His direction: tolls as a share of time saved, shared
between the roads used, short costly crossings earning more per km, bypasses as hubs, and bots that build networks.
- **Free roads restored**: Portsmouth to Southampton (Fareham) and to Brighton (Chichester), Dundee to Perth, Stirling to
  Dunfermline, Edinburgh to Stirling and Birkenhead to Warrington along the shores. With these alone, 97 to 99% of
  Brighton to Southampton trips take a toll route through the junction, under the old rule too.
- **CONFIG.pricing** ('road' as before; 'saving'; 'savingKm'). Under 'saving' each journey pays each road on its toll
  route that road's rate times its share of the time the journey saves against its best free route; shares are by
  distance weighted by the road's own time saved per km (a short crossing that saves a lot earns more per km), or by
  distance only ('savingKm'). A road's rate is its posted toll over the time its users actually save (remembered month
  to month; new roads start from 70% of their end-to-end saving), so the posted toll is what an average journey along
  the whole road pays. At least 1d and at most twice the posted toll per road per journey. Bypasses take a share too.
  The tariff, opinion, caps and rivals' pricing still work on the posted toll. The road page shows the average paid.
- **First try failed**: rates set against each road's end-to-end saving undercharged by about a third (most journeys
  save less than the whole road does), companies stalled and the 70-year targets failed. Fixed as above.
- **Network bots**: rivals (CONFIG.rivalNetworks, half the time they look at building) and the test bots
  (opts.networks) consider branches off their own roads (a new junction at least 6 km from the ends and 5 km from
  other junctions, to a town 8 to 55 km away that their roads do not reach) and bypasses where two or more of their
  roads meet. Junction limit raised from 40 to 100 (rivals stop at 70).
- **Comparison** (dev/networks-compare.md, dev/health-*-net*-30.md and -70.md; 30 years seeds 1 to 3, 70 years
  seeds 1 to 6): old rule with today's bots misses the worth target at 70 years; old rule with network bots misses the
  70% share target (11 years); both share-of-time-saved rules meet every target. Toll journeys over two or more roads:
  12 to 29% now, 26 to 43% with network bots, 31 to 41% with the new rules. The fair bot ends 70 years with 83 roads
  ('saving') or 73 ('savingKm') against 62 now; the bots build many bypasses (fair 18, aggressive 24 in 70 years).
- **David chose the weighted rule** (bridges and other roads that save a lot for their length earn more per km). It is now
  the default, with rivals building networks; the test bots use the game's rules unless told otherwise
  (dev/bots.py --pricing road --networks 0 gives the old ones). Games under way get a one-off letter (S.v62).
  Later starts rebuilt under the new rules.
- **2030 check missed first** (fair giant ending at opinion 51 to 59 against "above 60"). The cause was bypass
  accounting: all through traffic at a town was loaded onto every stretch of its bypass and counted over the full ring,
  so busy bypasses showed 20 to 40 times capacity, which drove accidents (risk rises with crowding), closures and the
  reliability score. Now a bypass stretch carries the share of through traffic that matches the arc a through trip
  uses (the trip length over the ring length, 0.2 to 1), and accidents, opinion weights and traffic shares use the
  same vehicle km. Bots and rivals can now bring bypasses up a standard like other roads (they could only widen them),
  and reports suggest it. A jam premium also lifts a road's rate when it runs over 90% of capacity
  (CONFIG.jamPremium 2.5, up to double); it eased opinion a little and is kept. A floor of half the distance toll was
  tried and dropped (no effect on jams).
- **Tests** (dev/health-v62-30.md, -70.md, -2030.md, -2030b.md, laterstarts-v62.md): every target met. 30 years
  (none, fair, gouger, splurge; seeds 1 to 3): fair opinion 76 to 78, worst 2 years over 70%. 70 years (fair,
  cautious, aggressive, gouger; seeds 1 to 6): fair opinion 70 to 76, fair worth 3.3 times the top rival on average,
  one nationalisation in 24 runs (a poorly regarded rival, opinion 8, in 1950). 1905 to 2030 (fair and gouger, seeds
  1 to 4): fair giant ends at opinion 62 to 63 and Calm; that 1950 nationalisation is the only one in 8 runs. Later
  starts: 3 to 5 rivals, no years over 70%, opinion 68 to 82.

### Version 7.0: the late game, goals for each era, and new pictures, 22 Dec 2026

The third of the three releases agreed on 22 Dec. David's choices: colour pictures (style A of three shown on the real
map); bid to keep roads, with the player always told which ones their company runs before bidding again; the recent,
planned and never-built schemes; rivals mild on Easy, outbidding on Normal, outbidding and bidding for the whole
company on Hard.

- **Area rounds** (p35.js). A Highways Act in 1980 ends the right to run a toll road for ever. Areas are grouped into
  about six lots of the country, smallest first, and one group comes up every five years from October 1985.
  - Each company's roads in the group are one lot, so it is one decision however many roads there are. A fair bid goes
    in for your own lot by itself. Choices: let go, fair, strong, high, with the chance of winning in words.
  - Your own lot is marked "You run these now", with the year your company started there. The road pages say how long a
    road is yours, and a lost road says "Your company ran this road from ... to ...".
  - Money counts most; opinion, stance and the state of the roads help. The loser is paid two or three years' profit.
  - Prices come from a year's average profit (r.pa), because one month can hold a resurfacing bill.
- **Price reviews**, every five years from July 1987. The regulator compares five years' return after tax with what it
  thinks fair (6%, 4.5%, 4% by difficulty) and sets how fast tolls may move against prices (regCap). Accept, promise
  to invest, or appeal. Roads raised to a new standard or widened are priced afresh. Rivals face the same rule.
- **Big projects** (p36.js): eleven one-off schemes. Never built: the London Ringway 1967, Pennine motorway 1974,
  Solent tunnel 1981, Severn Barrage road 1989, North Channel link 1997. This century: Expressway 2004, Queensferry
  Crossing 2007, Mersey Gateway 2010, Stonehenge tunnel 2014, Oxford to Cambridge 2017, Lower Thames Crossing 2020.
  - The company pays the whole cost at real budgets of the day, and is paid a yearly sum on top of the tolls for 60
    years; the lowest ask wins. Overruns are shared with the government.
  - Forecasts settle the traffic on the whole network before quoting it (projForecast); a single pass said 120,000 a day
    for the Pennine motorway when it settles near 35,000. They also carry local journeys the 65-town map cannot show.
- **Rivals** (LATE in p35.js): how high and how many bid depends on difficulty. The Meridian Infrastructure Fund opens
  in 1993 on Normal and Hard. On Hard, from 1950, a rival can bid for your whole company, mostly when you look weak or
  it has outgrown you. Lose the fight and you give up about a fifth of the network, or sell up.
- **Goals for each era**: 12 more, shown for the present era first; the badge counts the present era. A company taken
  over in 1945 or 1975 is not shown goals from before its time.
- **New pictures** (p34.js): every town, industry and landmark, 41 drawings, stamped from sprites. Towns with a landmark
  are shown by it; others by size, changing with the years. picLayout places them once for each zoom step so that
  nothing overlaps or jumps. Names of works and landmarks appear close up. The same pictures are on the town pages.
- **uicheck.py** now draws the map at eight distances in three periods, and plays the late game through three times,
  answering every letter a different way.

**Test run** (51 games, five ready-made companies, later starts, sweep, hands-off, uicheck). No errors.
- Normal to 2030: fair bot worth 2.5 times the top rival (3.1, 2.7, 2.0, 2.3); at least three rivals survive; six companies
  share the big projects; one or two area rounds lost in a game.
- Hard: 1.9 times the top rival (1.8, 0.3, 3.5), the first time Hard has met the 1.5 to 4 target. Easy, one game: 3.1.
- Idle cash in the 2020s is down 60% on Normal and 50% on Hard against 6.9. The fair bot ends worth £23bn to £63bn on
  Normal (£59bn to £95bn in 6.9).
Misses, all small, accepted by David on 22 Dec:
- Return on capital: 1.6% in the 1960s for one Normal seed (6.9: 1.9%), 1.3% in the 2020s for one Hard seed, against 2%.
- Income against running costs and interest in the 1910s: 3.01 on Normal and 3.25 on Hard, against 3.

Tuning notes, for next time:
- The first Hard version ended a 45-year game on a 5% roll of the dice when a takeover bid succeeded. Losing the fight
  now costs part of the network, never the game.
- Rivals won projects by paying what they could and keeping all the income; they now share it with partners (r.share).
- The investment fund grew to £39bn by winning everyone's roads. It gets smaller top-ups, no rival bids while it carries a
  quarter of toll traffic, and rivals' new share capital is halved from 1980.
- The bots check their chances before bidding and pay for projects mostly from savings; borrowing for all of them halved
  their worth.

### Version 6.9: the map from far off, real bridges, and structures on upgrades, 22 Dec 2026

The second of the three releases agreed on 22 Dec. The drawing does not touch the simulation; the structures do, so
this phase had the full test run (results below).

- **Upgrades now pay for the bridges** (p31.js). Raising a road's standard or adding lanes used to charge for the
  surface alone. Now:
  - Motor roads (standard 3 up) may not have level crossings, motorways (standard 4) may not have opening bridges, and
    arterial roads (standard 2 up) may not have transporters. New roads are designed that way; old ones have theirs
    replaced as part of the upgrade.
  - The other bridges on the road are widened. Work on a live road costs 25% more than on a new one.
  - Each crossing swapped shuts the road for half a month, two months at most. Working at night keeps it open and
    makes the structures 25% dearer. The page asks which (worksAsk), with the bill, the time saved and the length of
    the works.
  - "Replace crossings" on the road page does the swap alone, for a road you do not want to raise.
  - Structures add about 2% to an upgrade in 1912, 8% to 13% from 1935 to 1978, and far more on estuary roads.
  - The upgrade programme, rivals and the bots all pay the same bill (raiseStd, addLane, stdPlan, lanePlan).
  - Saves from before 6.9 have old motorways' crossings replaced free of charge when loaded.
- **The map from far off** (p32.js). Below zoom 3.2 a road is one line: width for its traffic, colour for its owner
  (yours is deep red). Pale dashes drift along it in place of the carpet of vehicles. Between 3.2 and 4.6 the two
  styles blend. A 2026 map at zoom 1.6 now takes 20 ms a frame against 322 ms in 6.8.
- **Real bridges** (p33.js). Great crossings are drawn as the type their year and span call for: truss, steel arch,
  girder, cantilever, suspension, cable-stayed, swing or transporter (bridgeType). The road page has a picture of the
  bridge from the side. Service areas keep off bridges.
- **Close up**: carriageways are narrower and lane lines appear only when there is room. Two fast roads meet with
  slip roads; a fast road and a slower one meet at a roundabout with slips. Roads end at the bypass where a town has one. Toll
  plazas are smaller, and short links have one or none.
- **Fixes**: bypass shapes were worked out again every frame and could flicker as broken arcs (two pieces of code
  shared a key); a plan that crossed another road could show a price of "£NaN".

**Test run** (dev/suite.py, new: one file per game, so a stopped run picks up where it left off). 50 games, five
ready-made companies, later starts, sweep, hands-off and uicheck. No errors. 30 years on Normal: every target met.
Four small misses elsewhere, accepted by David on 22 Dec:
- Return on capital in the 1960s: 1.9% on Normal and just under 2.0% on Hard, one seed in each set, against 2% (6.7: 1.3%).
- Hard, fair bot worth 1.4 times the top rival against 1.5 (6.7: 1.2).
- Hard, income 3.25 times running costs and interest in the 1910s against 3 (6.7: 3.04).
- Nationalisation in 2 of 8 games (Normal to 2030) and 2 of 6 (Hard) against one in six; 6 of 50 over all games,
  1 of 50 in 6.7. It is always Caledonian, the penny-pinching rival, at public opinion 8 to 20: it shuts its roads by day
  for bridge works, and closures count against a company. Never the player.

What it did to the economy, against 6.7 and 6.8:
- Fair bot: yearly profit much the same in every decade, on more capital. Return on capital is about half a point lower
  up to the 1970s (1960s average 2.6% against 2.8%) and about two points lower from the 1980s on Normal (4.4% against 6.2% in
  the 1990s), one to two points on Hard.
- Left alone for 30 years from 1960: one company earned about the same as in 6.8, the other about half (it was already
  poorer in 1960). Both stayed AAA with opinion above 70 and nothing worn out.

### Version 6.8: a better start and a calmer desk, 22 Dec 2026

From David's request to assess the game (22 Dec). The assessment played the opening at phone size, looked at later
starts and ran one instrumented game from 1905 to 2030. 6.8 is the first of three releases agreed from it (see Next).
The simulation is unchanged: the bots give the same results as 6.7.

- **6.7.1, a fix made the same morning.** The Build button on a bypass plan did nothing in 6.7 (confirmBypass used `E`
  from the road plan). The bots build bypasses without the button, so no test saw it. **dev/uicheck.py** now presses
  one button of every kind on every page, from a new company and two later starts, and checks that a road, a bypass, a
  branch and a road with a call are really built. Run it every phase, after the bots.
- **The first road** (p30.js coach*). A new company gets one short welcome, then builds a real road step by step, with
  a pulsing marker on what to tap. Each step is worked out from the state of the game, so wandering off, undoing or
  reloading does not break it. The clock waits until the road is under way, and contracts wait until it is open.
  firstRoadPick chooses a road that pays, near home if there is one, using a small loan if need be. The eight
  text cards are still there under How to play.
- **Regions say how hard they are.** In 1905 the best first roads near the Midlands pay back in one to three years; near
  the West Country, South Wales, Central Scotland and Northern Ireland none pays within twelve. The region list now says so, and the
  coach starts those companies where the traffic is. Evening the regions out is a balance job for later.
- **One What's new letter at most** (NEWS, newsOnce), listing what changed since the player last played. A first-time
  player gets none (6.7 showed four). Add a line to NEWS for each version.
- **The plan opens with the money** (planTop, planFoot): cost, earnings after upkeep, payback with a verdict, opening
  date; Build always in reach at the foot; Borrow asks for what the plan needs, overruns included. The bill of
  quantities folds away. The map moves in to the route and back out again.
- **The forecast counts the road's own queues** (settledFlow). It used to give what an empty road would draw: 5,944
  vehicles a day for Leicester to Northampton in 1905 when 3,600 fit. It is now within about 30% of the second
  year's result for most early roads (it was up to 65% high); in a crowded late map it can still be two or three times
  out either way, and the plan says so when the road will be full. Bots and rivals still use the single pass.
- **Quieter telegrams** (routine(), p30.js). Accidents, price wars, weather, resurfacing, kit, Acts, council works, tax
  and repricing go to a log for the year. They still come as telegrams while the company has under six open roads, or
  when the road concerned brings in 8% of the income. From about 64 telegrams a year in 1995 to 4; 1935, 41 to 10.
  Menu setting: Telegrams, everything or only what matters.
- **The review of the year** arrives each January: profit, tax, traffic, opinion, what happened, the three roads to
  look at first, and the year's telegrams.
- **Look at these first** on the Roads page lists the worst five (attScore: money lost, then jams on busy roads), with
  the rest behind a button (it listed 103 of 115 roads in a 1975 start). The register shows twelve roads, then all.
- **Top bar and money.** Short figures (£21.2bn); four figures from ten million up everywhere else; the company name
  keeps two lines. The map is lettered in the game's own typeface, not the phone's.
- **Drawing.** Rival roads in Your roads view were wide grey bars; they are now slim lines in the rival's colour.
  Government trunk roads follow the land and are green. Level crossings are gates, not red crosses, and small marks
  wait until the map is close enough. Closed roads have thin red dashes and barriers.
- **Later starts** open with two months' running costs in hand (the 1975 Midlands start opened £9,581 overdrawn).
- **Tests**: 30 years (none, fair, gouger, splurge; seeds 1 to 3) and 70 years (fair, aggressive; seed 1): identical to
  6.7. dev/uicheck.py: no errors. Opening played by touch at 667, 844 and 932 wide.
- **Found on the way, not fixed:** by 2026, 121 of 265 motorways still have a level crossing, 83 opening bridges carry
  motorways and one motorway uses a transporter bridge, because an upgrade does not touch the structures (6.9).
  About 60% of toll roads are dead straight, because in flat country the straight line is cheapest (6.5).

### Version 6.7: roads that call at a town, 18 Dec 2026

The gameplay half of David's 6.6 requests: build London to Oxford as one road calling at Reading.
- **How it works** (p29.js). In the road planner, tap a town on the way and the plan panel offers "Carry on past
  Reading": the town becomes a stop and you pick the next town. The road runs along the edge of the town it calls
  at (the call point is on the edge at 0.9 of the town's radius, on the side the road passes, kept on land), with a
  junction there and a short link road into the centre (named "Reading Link"). The town's own traffic joins at the
  junction; through traffic stays on the road and keeps out of the town's centre and its jams. The link is costed as
  improving the town's streets (60% of open-ground cost, no town-land charge) and tolled at 60% of its suggested toll.
  The plan panel lists each call with its link's length and cost, and a "Don't call at" button; the forecast counts
  the link roads' traffic and income. Under the hood this is the road plus a branch at a junction, the same pieces
  the network already had (6.2), so tolls are shared by time saved as on any route.
- Roads that end in a town still connect there: London to Reading plus Reading to Oxford carries London to Oxford
  traffic through Reading's centre, sharing one payment between the two roads.
- **Rivals call at towns too** (p29.js rivalCallPlan, p7.js rivalTry). The first full test run had the test bots
  calling at towns and rivals not, and the player pulled away: the aggressive bot ended worth 4.6 times the top rival
  on average over 70 years (6.5: 3.2) and the fair bot held over 70% of toll traffic for 13 years in one run. So a
  rival planning a town-to-town road now looks for up to two towns on the way (the same test as the bots), plans the
  road through their edges with junctions and link roads, forecasts its traffic and income, and builds that version
  when it costs no more than 35% extra, fits the company's budget and pays back sooner than going straight past.
  Not for branches or for roads built to compete with yours. Rival link roads are tolled at 60% of the company's
  usual rate. Rivals stop adding calls at 70 junctions on the map, as for branches.
- **Test bots** (dev/bots.js): when a bot builds a road whose straight line passes within 1.6 town radii plus 1 km of
  another town (between 15% and 85% of the way), it calls at up to two such towns if the plan stays valid, costs no
  more than 35% extra and the forecast (road plus link roads) pays back sooner. The networks table reports "Towns
  your roads call at" and "Towns rivals call at".
- **Tests** (dev/health-v67-30.md, -70.md, -2030.md, -hard.md, laterstarts-v67.md, sweep-v67.md, handsoff-v67.md),
  run after rivals were given calls. 30 years (none, fair, gouger, splurge; seeds 1 to 3): all 15 targets met, fair
  worth 2.0 times the top rival, calls 2 to 6 a run. 70 years (fair, cautious, aggressive, gouger; seeds 1 to 6): the
  two misses of the first run are gone (aggressive now 3.3 times the top rival on average, no company over 70% of
  traffic for more than 2 years); fair 2.6 times, opinion 77 to 83, the bots call at 6 to 17 towns a run and rivals
  at 9 to 17. One miss: fair seed 1 earns 1.3% on capital in the 1960s (target 2% to 15%); that seed ends worth 0.8
  times a rival that called at more towns. 1905 to 2030 (fair and gouger, seeds 1 to 4): the same seed 1 1960s miss
  and nothing else; return on capital otherwise 2.2% to 8.3%, London 9.8m to 10.2m, no nationalisations. Hard (fair
  and gouger, seeds 1 to 3): two misses, fair ends worth 1.2 times the top rival (target 1.5 to 4; seeds 1.9, 0.6,
  1.0; 6.5 was 2.0) and income 3.04 times costs in seed 1's 1910s (target 3). Later starts (1945 and 1975, regions
  0 to 4): 3 to 5 rivals alive, no years over 70%, no errors. Contract sweep and hands-off runs: no problems.
  A month's update takes about 10% longer than in 6.6 (93 against 85 ms on average from a 1945 start).

### Version 6.6: British towns, roads into town, industry in its place, 18 Dec 2026

David's requests after 6.5: towns looked American and grid-like and should loosely follow the real town; roads
seemed not to join at towns (he asked whether London to Oxford via Reading carries London to Oxford traffic: it does,
over both roads through Reading's centre, paying one toll shared by time saved; the drawing hid it); the industry
pictures were poor. He chose real routes with hand-set character, plus tracing for the biggest cities; links drawn
through town, real-shaped bypasses, and roads that call at a town (gameplay, for 6.7); period illustrations and
industrial land in place. Looks only: no change to traffic, money or the tests (30-year bots identical to 6.5).

- **Towns** (p25.js, replacing the 6.4 street generator in p22.js). Main streets are the real routes out of town
  (the free roads and any toll roads), so the street pattern follows the place. Lesser roads fork off them wherever the
  gap between main roads grows wider than about 1.2 km, splitting again further out, like a real fan of roads.
  Ground between neighbouring roads is laid out a builder's plot at a time (Victorian and Edwardian): in some plots
  terraced streets run across from one road to the next, in others alongside them; now and then a plot is left open.
  Beyond the 1919 extent come interwar crescents, closes and avenues off the main roads; beyond 1939, postwar estates
  on loop roads with cul-de-sacs round a green; after 1970, distributor roads with closes branching off. Era extents
  come from population, with more land per head after 1919. On steep ground streets turn to run along the slope.
  An old core of lanes round a market place. No streets cross rivers or the sea; rivers and canals are now painted
  over the town (wider up close, at their true width) and main roads cross them on bridges. Town shapes grow less
  spiky along roads (ribbons rather than spikes).
- **Character and the big cities** (p26.js, TOWN_FEATURES, from real longitudes and latitudes, approximate): real
  parks for London (Hyde Park, Regent's Park, Hampstead Heath, Richmond Park and others), Birmingham, Glasgow,
  Liverpool, Manchester, Leeds, Sheffield, Edinburgh, Bristol and Newcastle, named up close; ring roads with their
  dates (North and South Circular 1925, Birmingham Inner Ring 1965, Glasgow's M8 1970, Queens Drive 1910, Coventry's
  ring road 1974 and others); Georgian grids with garden squares (the West End, Edinburgh New Town, Glasgow centre,
  Liverpool, Aberdeen, Middlesbrough, Birkenhead, Coventry's postwar precinct); walls (York, Chester, Derry, Exeter,
  Colchester, Carlisle, Southampton); castles; Bath's and Brighton's crescents; college quads at Oxford and
  Cambridge; promenades and piers (Brighton, Ryde, Douglas, Southsea, Swansea, Aberdeen, Sunderland, Dover); parks
  for about 25 more towns. Landmarks now stand where they really are (Tower Bridge on the Thames, and so on).
- **Roads at towns** (p27.js). Up close a toll road carries on from its roundabout into the centre as a town street,
  with traffic going in and out, so roads that meet at a town are seen to join. Bypasses are drawn following the edge
  of town (no closer than the model's ring), round the side where the roads meet: where no road comes from one side
  (a gap of more than about 130 degrees) that side is left out. The model is unchanged.
- **Industry** (p28.js). Each works is drawn where it really was, at about its real size, as land seen from above:
  docks with basins, quays and cranes; shipyards with slipways and hulls; steelworks, pits with spoil heaps,
  mills, potbanks, car works with parked cars, airports with runways (grass strips before 1955), power stations with
  cooling towers, refineries with tanks, offices, science parks, naval dockyards, ferry and fishing ports. About 150
  sites (IND_SITE); zoomed out they are drawn up to four times life so they can still be read. A new period
  illustration stands on the main site of each. When a works closes it goes grey and quiet for twelve years; then
  the ground is cleared, pit heaps grass over, and docks keep their water.
- **Tests** (dev/health-v66-30.md): the 30-year bots give exactly the 6.5 results, all 12 runs, every figure (the 1920s
  income hairline of 3.00, accepted in 6.5, is unchanged). The first comparison differed: a new helper in p25.js
  shared its name with the road-crossing test in p2.js and replaced it; renamed (segCross) and the runs then matched. No draw errors at zooms 0.5 to 32 in all three map views
  on three later starts; a tile with London's streets paints in 2 to 6 ms.

### Version 6.5: roads that follow the land, industry and landmarks, 17 Dec 2026

The gameplay half of David's visuals request (he chose curved alignments that change costs and timings, and
industry and landmarks that affect play).

- **Alignments** (p23.js). A new road's line between its ends and waypoints is found like an engineered trunk road:
  a search over the height grid within a corridor (a third of the length either side, up to 16 km) that prices
  length, gradient (gentler for motor roads and motorways), other towns' built-up areas and rough ground, then
  smoothed to long curves and checked to stay on land. Faster standards weigh length more (1.5 for macadam up to
  3.5 for motorways) and keep longer straights between bends, so motorways hold straighter and take more cuttings.
  Where the curved line is no cheaper than the straight one on the same pricing it stays straight, so flat routes
  do not wander. Water crossings stay where the straight line crosses (the planned bridges and tunnels do not
  move); only the land between is re-routed. Samples (motorway standard): Carlisle to Newcastle 85 km straight,
  90 km following the land, cost down 40%, climb 679 m down to 212 m; Perth to Inverness 130 to 148 km, cost
  down 32%; Manchester to Sheffield 53 to 55 km, round Kinder Scout; London to Birmingham, Glasgow to Edinburgh
  and York to Leeds stay straight. The plan panel offers "Follow the land" or "Straight" with each length; the
  choice is kept on the road (choices.align). Rivals, the test bots and the adviser's report use the same lines.
  Roads already built keep their lines.
- **Bends** (p2.js). The sharp-bend speed limit now looks at the largest curve that fits each change of direction
  (half of the shorter straight either side), against desirable minimum radii in the style of the DMRB: 720 m for
  70 mph, 510 m for 60, 360 m for 50, 255 m for 45, 180 m for 35, below that 30. The old rule looked at the angle
  at each point, so a gentle curve drawn as many short pieces counted as a string of sharp bends: in the first
  test run it capped 6 in 10 curved motorways at 45 mph and companies built about a fifth fewer roads. Waypoint
  corners with long straights either side no longer slow a road either.
- **Industry** (p24.js, INDUSTRY and IND_KIND): about 90 works in 55 towns with opening, decline and closing years
  from history (mills, pits, steelworks, shipyards, docks, car works, potteries, power stations, refineries,
  chemical works, airports, offices and banks, science, the North Sea oil base, naval dockyards, ferry and fishing
  ports, aero works). While working each lifts its town's output per head (3% to 12%) and its lorry traffic,
  measured against the national average each year, so industry moves output and lorries between towns rather than
  lifting the whole country. Towns under 500 thousand also draw people (output lift to the power 0.8); big cities'
  size stays with the big-city table. Decline and closure take the lift away over the economy's ten-year lag. Openings
  and closures make the news; closures in towns your roads serve get a telegram. Drawn on the edge of town (docks,
  yards and ferries by the water), greyed out for twelve years after closing; listed on the town page.
- **Landmarks**: 32, from Tower Bridge and Edinburgh Castle to Blackpool Tower (by Preston) and the Forth Bridge
  (by Dunfermline), with appeal 1 to 5. Visitors add to a town's weight in the traffic model: appeal x 15 thousand
  people's worth, times a leisure factor rising from 0.4 before 1920 to 2.2 by 2005. Half of those trips count as
  new leisure travel and half as trips drawn from elsewhere, so every other town gives up that half. Drawn as small
  illustrations, named up close.
- **Found in testing.** The first full run met every target over 30 and 70 years but missed three from 1905 to 2030:
  the fair bot's return reached 15% to 20% from the 2000s (industry and visitors had been adding to the country's
  traffic instead of moving it, and slowed curved roads meant fewer rivals), London reached 10.9m, and the output
  lift reached 27% (it counted industry as the roads' doing). Fixed as above; the town page's "owed to the roads"
  also leaves industry out now. The second run still had one seed at 16% to 17% from the 2010s. Its fair bot
  owned a Northampton bypass earning £1.4bn a year on £23m of capital: the town centre was jammed at the old
  ceiling of 13 times its free-flowing crossing time (151 minutes), so every journey round it "saved" two and a
  half hours and paid accordingly. The 6.3 runs had the same thing at Gloucester (128 minutes) on a smaller
  scale. Changes:
  - A jammed town centre is now at most about 4 times slower than free-flowing (townBprCap 2.15 on the
    congestion curve; open roads keep their own limit).
  - Building and upkeep grow dearer faster from the 1980s (costCreep 1.1 in 1980, 1.3 in 1995, 1.55 in 2010,
    1.75 in 2030, was 1.08, 1.2, 1.3, 1.4; Hard and Easy scale the rise as before), which also makes Hard
    clearly harder late on.
  - Big cities recover a little less after 2000 (big-city table 0.73 in 2001 to 0.78 in 2030, was 0.74 to
    0.8), keeping London under 10.5m.
- **Tests** (dev/health-v65-30.md, -70.md, -2030.md, -hard.md, laterstarts-v65.md, sweep-v65.md, handsoff-v65.md),
  third full run, after the fixes above. 1905 to 2030 (fair and gouger, seeds 1 to 4): the fair bot's return
  after tax 2.3% to 9.7% (late decades 4% to 10%, down from 8% to 10% in 6.3), London 7.8m to 10.2m, output
  lifted 5% to 14%, fair opinion 79 to 82, no bridge failures. Hard (seeds 1 to 3): late returns about 4% to 5%,
  now clearly below Normal. Later starts, the 80-year sweep and the hands-off check all clean. Three hairline
  misses, all before 1970: the fair bot's income was 3.002 times its costs in the 1920s on seed 2 (limit 3; the
  same run appears in the 30-year, 70-year and 2030 tables); its return dipped to 1.7% in the 1960s on 70-year
  seed 5 (6.3 had 1.8% on the same seed) and to 1.9% on Hard seed 2 (limit 2%). One thing to watch: in one 2030
  run a rival ('gw') charged three times the suggested toll on a Birmingham to Gloucester motorway for years
  without a committee, ending worth twice the fair bot; the target on worth is an average and was met (1.9x).

### Version 6.4: roads and towns drawn properly, 17 Dec 2026

David asked for better roads and town graphics (the background map and theme stay). He chose all of it; 6.4 is the
looks-only part, 6.5 brings the parts that change play (curved alignments, industry and landmarks).

- **Roads by standard** (p22.js drawRoadBody): roads keep their standard's colour; from zoom 7 macadam is a pale
  stone road with stone edges and hedgerows (zoom 9), tarmac grey with a centre line, dual roads (arterial and up
  with two lanes or more) two carriageways with a green central reservation and barrier, motorways with hard
  shoulders and lane lines; roads are wider up close (roadWidth up to 1.8 times from zoom 10). Rivals' roads keep
  their colour as an edging; yours a cream edging with a dark line up close.
- **Ends and junctions**: from zoom 5 roads stop at the edge of a town's streets, with a roundabout there from zoom 8
  (no two piled on each other); junctions get a roundabout, beneath the road where a motorway or motor road runs on
  through, on top otherwise.
- **Corridors and clutter**: roads between the same two places sit side by side; crossing prices and toll chips
  only on the selected road; service areas drawn beside the road (slip road, car park, building, fuel canopy) from
  zoom 6, a small coloured dot from 2.5.
- **Structures**: bridge and viaduct decks up close carry the road's lanes with parapets and a shadow; cuttings and
  embankments drawn with tapered hachures (the route analysis now keeps cuts and fills); toll points by era from
  zoom 8: toll house and gate to 1950, booths under a canopy to 2008, then an overhead gantry; period car colours;
  articulated lorries from 1960.
- **Towns** (painted into the cached map tiles, under railways and free roads): a built-up shape from the
  population, stretched along the roads out of town and stopped by sea, lakes and high ground (more than 140 m above
  the centre); core and inner tints; from zoom 7 main roads out, ring streets, and patches of side streets each at
  its own angle, winding estate roads beyond the 1905 town after 1950, parks and a market place; from zoom 16 rows
  of terraces and semis. Tiles round a town repaint when its shape changes. A jammed town keeps its red outline.
  Labels show a green or red arrow when a town grew more than 6% or shrank over ten years.
- **Checks**: no drawing errors at zooms 0.5 to 32 in every map view after 10 years from the 1975 start; drawing
  time about the same as 6.3 (median 77 ms against 69 for a cold jump to a new view, 3 to 30 ms with tiles cached);
  panel sweep after 60 years: OK. No change to the money or the tests.

### Version 6.3: towns that grow with their roads, tax and ageing structures, 17 Dec 2026

David found the game too easy to get rich in, even on Hard, especially late. A money trace (fair bot, Hard, 1905 to
2030) showed the economy balanced until about 1965 and then running away: by 2029 income was nearly 12 times running
costs, a year's profit would buy about 6,500 basic 30 km roads, and cash reached about 80,000 roads' worth. Causes:
towns compounded 0.7% to 1.8% a year forever (London passed 19m by 1975) and trips rise with population to the
power 1.7; no tax; no renewals. David chose: towns grow with their roads (clear but bounded), tax following history
but keeping companies viable, older games not carried over, and structures handled as strategy rather than bridge
by bridge.

- **Towns** (p21.js, CONFIG popIndex, bigCity, access settings). The towns together follow the Great Britain census
  (1905 = 1, 1.75 by 2030). Each town's share follows its access: what it can reach by road, weighted by population
  and output and by (minutes + 10)^-1.5, with the toll roads against the free roads alone (from the traffic model:
  the better of the free and toll routes, tolls counted as time, so jams, closures and high tolls cut it). Access
  is capped at 2.2 times; people follow it to the power 0.55 over about fifteen years, output per head to the power
  0.35 over ten. The great cities (over 500k in 1905) lose people to suburbs and new towns after the war and recover
  from the 1990s. Trips use population times output per head to the power 0.5; lorries follow output. demandK rose
  from 105 to 170 to keep the early game's money, and the post-war car boom carries more of the growth (5% a year
  1946 to 1974, 3.5% to 1991, slower after 2014). The town page shows output per head, ten-year growth and what the
  town owes to the roads; towns that prosper on a company's roads add up to 3 points of its local opinion.
- **Tax**: each January on last year's profit after interest, less capital allowances (a tenth of the unwritten
  pool a year, with first-year allowances of 20% from 1945 and 50% in 1972 to 1983), losses carried forward.
  Rates follow history, simplified to one rate (5% in 1905 rising through the wars, 45% to 50% from 1941 to 1964,
  corporation tax 40% from 1965, 52% 1973 to 1982, falling to 19% by 2017 and 25% from 2023). Excess Profits Duty
  (1915 to 1921) and Excess Profits Tax (1939 to 1946) take a share of profit above the pre-war standard (the
  average of the three pre-war years, or 6% or 8% of capital); a fifth of the 100% tax comes back as a post-war
  credit. Rivals pay the same. A new party in office (from 1945) may levy a windfall tax on a company whose return
  after tax on its roads at today's prices averaged above 18%, 15% or 10% (Easy, Normal, Hard) over four years: it
  takes 25%, 30% or 50% of four years' profit above that. Shown on the Finances page.
- **Capital at today's prices**: each road's spending is kept in 1905 money at the prices of the month it was spent
  (r.rc), so returns can be measured against what the network would cost now.
- **Costs**: building and upkeep grow dearer than prices from 1970 (1.08 by 1980, 1.4 by 2030: land compensation,
  inquiries, environmental work, safety rules, traffic management). The rise is 0.6 times as steep on Easy and 1.6
  times on Hard; the early years are the same on every level.
- **Ageing structures**: each road's bridges, viaducts and tunnels lose health with age (0.6 to 3.2 points a year),
  faster for steel, slower for masonry, faster with heavy lorries and for 1950 to 1977 concrete from 1980 (salt).
  One policy per company: Patch and mend (40% of what they need), Planned renewal (100%), Thorough (150%, which
  restores old structures but wastes money once they are sound), paid month by month in running costs at 0.6% of
  their value today per point, dearer on busy roads; night and weekend working costs a quarter more but shuts far
  fewer lanes by day (lane closures cost a little toll income). Under 55 inspectors close roads for emergency
  repairs now and then; under 40 they impose a weight limit (lifted at 50); under 25 a structure can fail: eighteen
  months shut, rebuilding at 60% of the value, compensation, a fine from 1974 (heavier from 2008, corporate
  manslaughter), and opinion falls. A review letter comes every five years (and whenever things are serious) with
  the policy choices and a button to clear the backlog; with the upgrade programme handling bridges it comes as a
  short telegram unless something is serious. Rivals: cheapskates patch, cautious rivals are thorough. Strengthening
  for heavier lorries restores health to 85.
- **Saves**: games from before 6.3 do not carry on (loadGame needs S.v63); the start screen says so. A letter
  explains 6.3 once on each device.
- **Balance after the change.** Without the old population boom the 1950s to 1980s got tight (two fair bots went bust
  in early trials), so the car boom now carries more growth (above), free roads improve a little more gently in the
  1950s and 1960s (FREE_CAP 1.65 by 1965, was 2), the 1958 state motorways improve the free roads beside the busiest
  toll roads by 15% (was 25%), and investment allowances (two fifths first-year) apply from 1954 to 1965.
- **Money now** (fair bot, Normal, 1905 to 2030, seeds 1 to 4): return after tax on the network at today's prices
  3% to 5% in the 1950s to 1970s, 8% to 10% in the 2020s (was far above); income about 2.2 times running costs and
  interest in the 2020s (was nearly 12); a year's profit after tax worth about 240 to 280 basic 30 km roads in the
  2020s (was about 6,500); about 23% of profit goes in tax. The bots still bank most of it (2,000 to 3,000 basic
  roads by 2030, was about 80,000): they run out of good roads to build, which the next phase's late projects and
  concessions should address.
- **Tests** (dev/health-v63-30.md, -70.md, -2030.md, -hard.md, laterstarts-v63.md, sweep-v63.md, handsoff-v63.md).
  New targets in dev/bots.py: the fair bot's return after tax on capital at today's prices 2% to 15% in every
  decade from 1950; income no more than 3 times running costs and interest; towns within 5% of the census;
  London 6.5m to 10.5m from 1940; well-served towns no more than about 60% bigger than with no toll roads; roads
  lift national output 3% to 20%; no bridge failures for fair or cautious bots. Results: 30 years (none, fair,
  gouger, splurge; seeds 1 to 3) all met. 1905 to 2030 (fair and gouger, seeds 1 to 4) all met: fair opinion 80 to
  82, return 2.7% to 9.7%, London 7.7m to 10.3m, output lifted 9% to 17%. 70 years (fair, cautious, aggressive,
  gouger; seeds 1 to 6): all met but one: seed 5's 1960s return averaged 1.8% against 2% (the 1958 state motorways
  and dear money; the bot recovers to 4.2% in the 1970s). Hard 1905 to 2030 (fair and gouger, seeds 1 to 3): all
  met but nationalisation, 2 of 6 runs, both of rivals at opinion 1 and 3. Hard is harder but not by much: late
  returns 7.3% against 8.2% on Normal, a year's profit 15% lower, worth 1.7 times the top rival against 2.0.
  Later starts rebuilt: 3 to 5 rivals, no years over 70%, opinion 76 to 86. Panel sweep after 80 years: no errors.
  Hands-off 1960 to 1990: the programme beats the tariff alone (opinion 75 and 73 against 73 and 71).
  David accepted these three misses on 17 Dec 2026 and asked to publish; making Hard clearly harder goes with the next
  phase (price reviews and concessions).

## Next

Agreed with David, 22 Dec 2026, after the assessment:
- **6.9**: done, see above.
- **7.0**: done, see above.
- **After that**: villages, lanes and hedges close up.

Earlier notes:

Version 6: phases 6A to 6C are live (v6.0), the finer map (v6.1), networks with tolls by time saved (v6.2), and
towns, tax and ageing structures (v6.3), roads and towns drawn properly (v6.4), and roads that follow the land with industry and landmarks (v6.5).
Next (agreed with David): concessions that end (a term per
Act, then the road returns to the state or goes out to tender against rivals; council buy-outs to free a bridge),
price reviews from the 1980s (toll rises capped at inflation minus a set amount, based on the capital invested),
late mega-projects (see 6D), and rivals spending their cash (takeover bids, buying roads, 1990s infrastructure
funds). Still to do from the version 6 prompt: 6D big late projects (a few
large schemes after 1960 such as estuary crossings and orbitals, tendered against rivals) and 6E simple mode on
Easy (hide bonds and the Stock Exchange, politics detail and routine letters). Open: Easy over 70 years lets a
careful player run far ahead when rivals stay small (accepted). Since 6.2 the bots and rivals build bypasses and branches off their own roads; they still never buy roads, so a
human can do better than any of them. By 2030 the busiest motorways run far over capacity even at five lanes (the
bots never build relief roads alongside); opinion still holds above 60.

## Known issues

- Version 6.3: Hard is only a little harder than Normal for your own money (late returns 7.3% against 8.2%);
  the 1950s and 1960s are tight (one fair bot in six averaged 1.8% in the 1960s); and the bots bank most of
  their late profit because they run out of good roads to build.
- Later starts inherit the goals their ready-made company already met, so a 1975 start has almost none of
  chapter 3's goals left and the goal pin falls back to small early ones (a petrol station). 6D's big late
  projects should give late chapters goals of their own.
- Phases 3 and 4 (accepted by David as minor): one splurge bot in six goes bust in each seed set (main seed 5
  picks weak roads and is CCC by 1918; holdout seed 9 is caught by the 1920 Bank Rate spike); in 1905 to 2030
  runs the fair giant ends at opinion 60 against "above 60", because the bot does not widen its roads into
  motorways as traffic grows. A good player can; consider making congestion relief part of Phase 6 balance.
- Seed 3 is a hard start for several bots (an early price war on the first road). Price wars now stop at half
  the rival's own toll.

- Easy lets a gouger off lightly (one Easy run ended at opinion 38, before Phase 2). Phase 5 balances Easy and Hard.
- 50-year runs (to 1955) with Phase 2: all targets met except one fair giant ending at opinion 58, because
  traffic growth keeps lifting the suggested toll and the bot follows it up (price rises), plus congestion.
  Phase 3's 1905 to 1975 check must watch this, and the 70% share rule.
- Under credit, bots that hit trouble early can end as small zombies (one to four roads, CCC) for decades.
  A careful player can sell roads and pay down debt; Phase 5's share issue will give another way out.
- A bot that borrows to the limit right up to 1920 can be bankrupted by the 1920 Bank Rate spike (seen in
  Phase 2 tuning, seed 3). That is intended as a hazard; the splurge test bot stops in 1918 so it tests the
  grade's fall and recovery rather than that one shock.
- Nationalisation never fired in normal bot play; it was tested in forced scenarios (executed, dropped on
  recovery, dropped by a new government, never for a champion). Phase 3 runs to 1975 will exercise 1945 to 1951
  and 1964 to 1979.
- Elections after 2024 have dates but no results.
- The bots build straight town-to-town roads, never bypasses or branches; a human can do better.
- Rival AI can be rescued repeatedly (MT twice in four years in one run before Phase 2). With credit grades a
  rescued rival is B or worse and cannot borrow much, which has made this rare.

## Market health, Phase 2 (30 Nov 2026)

30 years from 1905, Normal, seeds 1 to 6, bots none, cautious, aggressive, fair, gouger, splurge.
Run: `python3 dev/bots.py --strategies none,cautious,aggressive,fair,gouger,splurge --seeds 1,2,3,4,5,6 --years 30`.

| Target | Met | Result |
|---|---|---|
| At least three rivals survive in every run | yes | lowest 3 |
| No company above 70% of toll traffic for more than ten years | yes | worst 1 year |
| Best bot ends worth 1.5 to 4 times the biggest rival | yes | aggressive averages 1.7×, fair 1.7× |
| Average tolls 0.6 to 1.3 times the suggested toll | yes | 0.89 to 1.01 |
| No more than one or two rival busts every 30 years | yes | average 0.1 |
| Nationalisation in no more than one run in six, never a fair, well-regarded company | yes | 0 of 36 runs |
| Fair giant: opinion above 60, stance neutral or better | yes | 64/72, 62/70, 70/64, 67/68, 65/70, 70/74 |
| Gouger: opinion below 35, faces caps or a committee | yes | 19, 15, 18, 17, 19, 8, all capped |
| Borrowing to the limit drops to BB or B, then recovers once it stops (splurge bot) | yes | lows B or BB in 1905 to 1908, all end AAA |
| Interest clearly differs between ratings (average spread over Bank Rate paid) | yes | AAA 0.50%, AA 0.75%, A 1.00%, BBB 1.75%, BB 3.00%, B 5.00%, CCC 8.00% |

Fair beats greedy on worth too: fair averages 1.7× the top rival (2.2× on holdout seeds), the gouger 0.2×
(0.4×), and the gouger goes bust in about half its runs. Holdout seeds 7 to 12 (not used for tuning):
all targets met. 50 years (seeds 1 to 3): all met but one fair giant at opinion 58 (see known issues).
Full tables: dev/health-p2.md, dev/health-p2-holdout.md, dev/health-p2-50y.md.

Performance: credit adds about 0.03 ms to a month tick; the register and Finances panels draw in about 1 ms.

## Market health, Phase 1 (29 Nov 2026)

30 years from 1905, Normal, seeds 1 to 6. Run: `python3 dev/bots.py --seeds 1,2,3,4,5,6 --years 30`.

| Target | Met | Result |
|---|---|---|
| At least three rivals survive in every run | yes | lowest 3 |
| No company above 70% of toll traffic for more than ten years | yes | worst 5 years |
| Best bot ends worth 1.5 to 4 times the biggest rival | yes | fair averages 2.6× |
| Average tolls 0.6 to 1.3 times the suggested toll | yes | 0.96 to 1.02 |
| No more than one or two rival busts every 30 years | yes | average 0.4 |
| Nationalisation in no more than one run in six, never a fair, well-regarded company | yes | 0 of 30 runs |
| Fair giant: opinion above 60, stance neutral or better | yes | 65/71, 64/67, 66/67, 67/69, 65/67, 67/69 |
| Gouger: opinion below 35, faces caps or a committee | yes | 33, 32, 30, 32, 33, 30, all capped |

Also run 50 years (none, fair, gouger, aggressive; seeds 1 to 3): all targets met. Hard (seeds 1 and 2): all met.
Full per-run tables are in dev/health-p1.md.

Performance: standing adds about 0.05 ms to a 33 ms month tick on a 61-road game; drawing unchanged.

## Notes for later phases

**Files.** Source lives in parts and is joined by build.sh:
`p1 v1_utils p2 p3 p6 p7 p8 p11 p12 p13 p14 p15 p16 p17 p18 p19 p20 p9 p10 p4 p5`, wrapped in head2.html with style4.css spliced into its
`<style>` block. p11.js is Standing (Phase 1), p12.js credit and bonds (Phase 2), p13.js the road register,
p14.js prices, the tariff, the Office, full screen and sliders (Phase 3), p15.js technology to 2030 (Phase 4),
p16.js terrain, earthworks and heavier lorries (Phase 5), p17.js reports, the Stock Exchange, hostile bids and the Monopolies Commission (Phase 6). map-uk.js now exports bng() for the peaks. CONFIG stays at the top
of p1.js. Keep the noindex meta when copying index.html to the site, and bump VERSION in sw.js.

**Version 6.3 state.** S.v63 (required to load), S.pop0Tot, S.tx {p, pool, cap, loss, hist [{y, p, tax, cap}], paid,
credit, rate, std, stdWar} (rivals co.tx the same), S.wfParty, S.strPol (0 to 2), S.strNight, S.strAsked; towns pop0,
pm, econ, acc, ph (yearly populations); roads rc and costSeen (spending in 1905 money), sh (structures health),
sv0 and svMix (structures value in 1905 money and its mix), strLim, chlDone, strSpend and strLost (monthly).
S.history entries carry tax. lastYearProfit() is after tax.

**Saves.** Still key `bridgeTycoon.save.v3` with `v: 3`. New fields are filled in by `standingInit()` in
`initState`; S.v5 marks that the version 5 welcome letter has been shown. Every phase must add its own
defaults the same way so version 4 saves and earlier phases load.

**State added in Phase 1.** S.gov, S.rec, S.mem, S.good, S.agent, S.champion, S.committee {from, until, why},
S.lastCommittee, S.govt (index into GOVTS), S.govtFrom, S.nat {id, at}, S.natGov, S.press, S.pressRef,
S.pressAt. Rivals carry the same fields (co.rep, co.gov, co.rec, co.mem, co.good, co.agent, co.champion,
co.committee). Roads carry r.tRef (smoothed toll for price changes), r.shut (smoothed closures), r.comCap.

**Credit (Phase 2).** State: e.cr {s score, n notch 0 CCC to 6 AAA, h history, out outlook, warned},
e.trk {neg, late} (months), e.crCommit {amt, until}, S.bonds [{id, amt, rate, from, due}], rivals' co.op12
and co.int12 (smoothed yearly operating profit and interest), S.lastBR. Functions: creditBook(id) (all the
measures), creditLimit(id), loanLimit() (bank loan room for you), rateFor(id), notchOf(id), ratingOf(co),
meetsRating(id, t), commitCredit(id, r) (call whenever any company starts a road), bankRate(). Phase 3
must extend BANK_RATE past 2025 if needed and keep costIdx() in the limits. Phase 5's listing should add a
share-issue route to equity and can use the grade in the share price.

**Notices.** `notice({ contract, kicker, title, html, btns, alive, short, onTap, kind })` queues a pausing letter;
`letter(title, html, btns, short)` for game letters. In test mode (window.BT_TEST or localStorage
`bridgeTycoon.test` = 1) they become telegrams. Phase 5's hostile bids should use notice() with contract: true.

**Bots.** dev/bots.js holds runBot(strategy, seed, diff, months, opts); dev/bots.py runs them in headless Chrome
and prints the table. Strategies: none, cautious, aggressive, fair, gouger, splurge (borrows to the limit
until 1918, then stops and pays down). Bots match a rival's toll on the same route, pay down debt when their
grade slips to BB, and sell their weakest road when the bank stops lending and interest cover is under 1.2.
Serve the game folder first. The targets are coded in bots.py. Always also run holdout seeds (7 to 12) that
were not used for tuning. dev/sweep.py opens every panel after long games and presses the everyday buttons;
run it every phase.

**Settings** in CONFIG. Competition: pressFrom 0.45 (full at 0.6), challengeFund 0.05, spreadWork 1.0,
mergerCap 0.6. Opinion: opinionSpeed 0.06, opinionTollWeight 1.5, memoryKeep 0.993, goodwill 0.35,
committeeOpinion 38, outcryOpinion 30, liftOpinion 42, reformOpinion 46 (inquiry penalty 9 is in p11.js).
Nationalisation: natStance 25, natSpare 35, natPrice 0.7, natChance 0.0025. Credit: loanBaseLimit 50000,
coBaseLimit 10000, bondMin 50000, bondYears 20, bondCall 0.03, bigContract 60000, valMultMin 7, valMultMax 11.

**Phases 3 and 4.** State: S.tariff {lv, lorry, local, season, maint, resurf, kit}; roads r.own, r.maintOwn,
r.tB and r.tBi (January base for the 5% rise cap), r.kit {lines, cats, phones, cctv, cams}, r.shield; contracts
c.cix and Parliament caps r.tcix (price index at signing); S.xg (elections after 2024), S.refloatAt,
S.tRefReal. Money: costIdx() builds, tollIdx()/runIdx()/timeIdx() for tolls, running costs and time (flat to
1935). Rivals reprice freely to their style's share of the suggested toll (Phase 2 behaviour); only the
player's January tariff repricing is capped. Bots re-apply their tariff in full at each review, as a player can.
dev/handsoff.py is the 50-road check. Phase 5 should add its lorry-weight letters with notice() and a single
choice per bridge.

**Phase 3 reminders (done).** Extend GOVTS beyond 2024 with a rule for results; extend costIndex and Bank Rate; add
eras 1965 and 1995 to ERAS in p10.js; run market health over 1905 to 1975 too.
