# Bridge Tycoon: version 5 roadmap

Read this at the start of every session and update it at the end of every phase.
Each phase is built, tested, and published on its own to leighbedford.com/bridge-tycoon/ (noindex kept).
Never publish a phase that fails its tests. If time runs short, publish the last phase that passes and
record exactly where work stopped.

## The five phases

| Phase | What | Status |
|---|---|---|
| 1 | Pausing contract notices, public opinion, government stance, elections, newspapers, Standing panel | **Done**, 29 Nov 2026 |
| 2 | Credit rating: measures, bands, Bank Rate plus spread, borrowing limit, bonds, minimum rating for contracts, rivals on the same system | Next |
| 3 | Technology through time to 2030: bridges and tunnels, road standards by year, safety tech, petrol and charging, vehicles, eras 1965 and 1995 | To do |
| 4 | Heavier lorries with bridge assessment and strengthening; season tickets and local discounts | To do |
| 5 | Stock exchange listing and hostile bids; final balance on Easy, Normal and Hard over 1905 to 1935 and 1905 to 1975 | To do |

The full brief for each phase is the v5 prompt; the short version of what each needs is below under "Notes for later phases".

## Done

### Phase 1, 29 Nov 2026
Commit: "Bridge Tycoon v5 phase 1: standing, elections and contract notices" (see `git log -- bridge-tycoon`).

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

## Next

Phase 2: credit rating. Hooks are already in place (see notes). Expect it to curb the fair giant's early,
nearly all-debt sprint; re-run the market-health table and re-tune the competition settings if the best bot
drops below 1.5 times the biggest rival.

## Known issues

- Easy lets a gouger off lightly (one Easy run ended at opinion 38). Phase 5 balances Easy and Hard.
- In 50-year runs a fair giant can sit above 70% of traffic for over ten years (seen once in three seeds before
  the last tuning; the final 50-year run passed). Phase 3's 1905 to 1975 check must watch this.
- Nationalisation never fired in normal bot play; it was tested in forced scenarios (executed, dropped on
  recovery, dropped by a new government, never for a champion). Phase 3 runs to 1975 will exercise 1945 to 1951
  and 1964 to 1979.
- Elections after 2024 have dates but no results.
- The bots build straight town-to-town roads, never bypasses or branches; a human can do better.
- Rival AI can be rescued repeatedly (MT twice in four years in one run). Phase 2's ratings should stop rivals
  re-borrowing straight after a rescue.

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
`p1 v1_utils p2 p3 p6 p7 p8 p11 p12 p9 p10 p4 p5`, wrapped in head2.html with style4.css spliced into its
`<style>` block. p11.js is Standing (Phase 1). p12.js is reserved for credit (Phase 2). CONFIG stays at the top
of p1.js. Keep the noindex meta when copying index.html to the site, and bump VERSION in sw.js.

**Saves.** Still key `bridgeTycoon.save.v3` with `v: 3`. New fields are filled in by `standingInit()` in
`initState`; S.v5 marks that the version 5 welcome letter has been shown. Every phase must add its own
defaults the same way so version 4 saves and earlier phases load.

**State added in Phase 1.** S.gov, S.rec, S.mem, S.good, S.agent, S.champion, S.committee {from, until, why},
S.lastCommittee, S.govt (index into GOVTS), S.govtFrom, S.nat {id, at}, S.natGov, S.press, S.pressRef,
S.pressAt. Rivals carry the same fields (co.rep, co.gov, co.rec, co.mem, co.good, co.agent, co.champion,
co.committee). Roads carry r.tRef (smoothed toll for price changes), r.shut (smoothed closures), r.comCap.

**Hooks for Phase 2.** These are called only if they exist:
- `tenderMinRating(t)` sets t.minRating when a tender or re-let is created.
- `minRatingCell(t)` replaces the "Bids close" cell on notices when t.minRating is set.
- `minRatingPanelRow(t)` adds a row to tender cards in Contracts.
- `ratingOf(co)` (co may be null for you) shows in the Companies card and in the bot output.
Phase 2 should replace `loanLimit()`, `loanRateNow()`, `debtLimit(co)`, `creditRoom(co)` and CONFIG.coDebtRate,
and hide tenders from firms below the minimum rating (rivalBids, reletBids, submitBid).

**Notices.** `notice({ contract, kicker, title, html, btns, alive, short, onTap, kind })` queues a pausing letter;
`letter(title, html, btns, short)` for game letters. In test mode (window.BT_TEST or localStorage
`bridgeTycoon.test` = 1) they become telegrams. Phase 5's hostile bids should use notice() with contract: true.

**Bots.** dev/bots.js holds runBot(strategy, seed, diff, months, opts); dev/bots.py runs them in headless Chrome
and prints the table. Strategies: none, cautious, aggressive, fair, gouger. Serve the game folder first.
The table's targets are coded in bots.py, so later phases only need to add columns (credit rating is already
printed if ratingOf exists).

**Competition settings** in CONFIG: pressFrom 0.4 (full at 0.55), challengeFund 0.07, spreadWork 1.0,
mergerCap 0.6. Opinion settings: opinionTollWeight 1.5, memoryKeep 0.99, goodwill 0.35, committeeOpinion 38,
outcryOpinion 30. Nationalisation: natStance 25, natSpare 35, natPrice 0.7, natChance 0.0025.

**Phase 3 reminders.** Extend GOVTS beyond 2024 with a rule for results; extend costIndex and Bank Rate; add
eras 1965 and 1995 to ERAS in p10.js; run market health over 1905 to 1975 too.
