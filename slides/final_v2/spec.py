"""Final talk v2 (12/16, 10 min, English), NQE402-Final style: slide content for the placeholder deck and SLIDES.md.

    python3 slides/final_v2/make_placeholders.py   -> final_v2_placeholders.pdf (PDF only; the pptx is a temporary intermediate), SLIDES.md

Fields per slide
  id, sec (target seconds), topic (short Title Case), key (navy claim sentence, one line), show (what the visual is),
  ev (one evidence line at the bottom, numbers only here), foot (grey line beside the page number: abbreviations,
  metric definitions, sources), loc (system part 1-6 highlighted in the bottom-right locator), src (where the numbers
  come from; checked before drawing), status ("draft" until agreed).
Numbers marked (verify) are to be checked against results/ before the final deck.
"""

ACRONYM = "PACT"
# board demo video on YouTube (uploaded by HJJ); linked from the conclusion slide. Empty = link not set yet
DEMO_URL = "https://youtu.be/BmwdzA1iSO8"
TITLE = ("PACT: One Answer per Page,", "from the Fewest Flash Reads")
SUBTITLE = "Re-running a MERMAID float's triggers over its flash log"
EXPAND = "**P**age-aligned starts · **A**nswers repeat · **C**ertified fewest reads · **T**riggers in hardware"
PUNCHLINE = "Start each page's warm-up at a fixed page: one answer per page, from the fewest reads."
PRESENTERS = "Jeongjin Han, Jeehwan Lee"
COURSE = "EE.50078 Digital SoC · Final Presentation"
DATE = "Team 16 · 2026.12.16"

# System parts: numbered on S05 and in the locator (bottom-right of part slides)
PARTS = [(1, "Hydrophone"), (2, "Flash log"), (3, "Datapath"), (4, "Firmware"), (5, "Satellite link"), (6, "Shore query")]

SLIDES = [
    dict(id="S01", who="Joint", kind="title", sec=15),
    dict(id="S03", who="LJH", sec=30, topic="A Float Keeps What It Cannot Send",
         key="A float sent 10 of the 213 earthquakes it recorded; the rest stayed in flash.",
         show="left: application picture; right: service table (signals, users, service level, use, data)",
         picture="float_scene.png",
         panel=[("Item", "MERMAID float service"),
                ("Signals", "Earthquakes, ocean sound, etc."),
                ("Users", "Seismologists,\nocean-noise studies"),
                ("Service", "Find 95 % of events,\n20 % of the link"),
                ("In use", "About 100 floats since 2018"),
                ("Data", "Public: FDSN network MH")],
         ev="The satellite link carries a few hundred bytes per surfacing: an event list fits, raw data does not.",
         foot="Sources: Pipatprathanporn 2022 · EarthScope-Oceans 2025",
         src="pipat2022 (10 of 213); EarthScope-Oceans, OOS2025-378 abstract ('Around 100 MERMAIDS have been deployed "
             "so far, and many have been operating continuously for over six years'); EarthScope FDSN station service, "
             "network MH (doi:10.7914/SN/MH): 19 floats archived 12/5, open end times, first 2018-06-26, one added 2025; "
             "service levels: S04; picture: make_illustration.py"),
    dict(id="S05", who="LJH", sec=30, topic="PACT: The System in Two Stages",
         key="Stage 1 on the float is general; stage 2 on shore does the detail.",
         show="system diagram with numbered parts. Float: (1) hydrophone -> (2) flash log -> (3) read-path datapath, "
              "(4) firmware = stage 1, one general trigger re-run with settings chosen at query time; "
              "(5) satellite link; (6) shore = stage 2: classify, match floats, pick arrival times",
         ev="One query: an interval and a trigger setting. One answer: the event list.",
         foot="stage 1: one-channel trigger · stage 2: classify, match floats",
         src="paper Fig. 1 (figs/fig_system.pdf); ARGUMENT 22, 32, 83", system=True),
    dict(id="S04", who="LJH", sec=25, topic="What a Re-run Must Do",
         key="A re-run of stage 1 must do five things; three are service levels.",
         show="five numbered sentences, one per line; service level at the right",
         lines=[("①", "Re-run with new settings", "", "plain", "Where: ② Flash log, ⑥ Shore query", (2, 6)), ("②", "Fit the link", "Link: 20 % a day", "plain", "Where: ⑤ Satellite link", (5,)), ("③", "Same events as streaming", "Find 95 % of events", "plain", "Where: ③ Datapath", (3,)), ("④", "One answer per page", "Reproducible", "plain", "Where: ② Flash log", (2,)), ("⑤", "Fewest reads", "", "plain", "Where: ② Flash log, ③ Datapath", (2, 3))],
         ev="Energy does not bind: a full-day scan costs at most about 2 % of a 74 J daily budget.",
         foot="streaming: one run over all data as it arrives",
         src="paper System and Service Levels (S1, S2, R; energy 2 % of 74 J); ARGUMENT 25, 31, 84; Prop. opt (reads)"),
    dict(id="S18", who="LJH", sec=25, topic="What Prior Work Covers",
         key="Prior work covers the first three needs; the last two stay open.",
         show="the same five sentences, each with its prior work in small type below; covered ones grey, open ones navy",
         lines=[("①", "Re-run with new settings", "Flash log, Shore query", "covered", "VoxNet 2008: new programs over stored audio · MERMAID: raw from its 1-year buffer (Simon 2022)", (2, 6)), ("②", "Fit the link", "Satellite link", "covered", "Floats send event lists (Sukhovich 2015) · Lance 2008: best raw first · buoys: 8 kB/h (Baumgartner 2019)", (5,)), ("③", "Same events as streaming", "Datapath", "covered", "Split into blocks with a warm-up: Belletti 2015 · exact splits: Nehab 2011 · shared windows: panes 2005", (3,)), ("④", "One answer per page", "Flash log", "open", "Filters inside storage give it only when they keep no state: Summarizer 2017, Biscuit 2016", (2,)), ("⑤", "Fewest reads", "Flash log, Datapath", "open", "No limit on pages read for a recursive trigger, in the works we examined", (2, 3))],
         ev="A recursive trigger keeps state across pages, and split recursions run on servers.",
         foot="Detail per scheme: Backup 30",
         src="see B21 (matrix with the source of every cell); paper Related Work; PDFs in tmp/me/paper/refs"),
    dict(id="S19", who="HJJ", sec=30, topic="Background: How a Recursive Trigger Works",
         key="A recursive trigger remembers the past, so where it starts matters.",
         show="real sea-floor pressure record with an M3.1 earthquake; STA/LTA warmed up from 09:00 (one event, the quake) "
              "vs started cold at 180 s (a false event at once). Below: the two prior fixes.",
         img=("s19_background.png", 0.65, 3.45, 12.0),
         eq_top=("s19_top.png", "center", 1.92),
         ev="Started cold, the trigger fires before the quake; warmed up, it fires on the quake.",
         foot="Real record (Gorda, 2014)",
         src="host/realdata/obsP_obs_gorda/GB220_HDH_20140221.mseed; USGS ComCat nc72172021 (M3.08, 09:03:02 UTC); "
             "figure: make_hjj_figs.py s19 (cold run crosses k at 183.7 s, warm run first at 211.6 s); "
             "Belletti 2015; Nehab 2011"),
    dict(id="S20", who="HJJ", sec=25, topic="Background: Two Prior Fixes",
         key="Prior fixes split one long run; a float's queries don't line up with it.",
         show="three rows of numbered pages, each with a caption: warm-up blocks (Belletti 2015), carried state "
              "(Nehab 2011), a float's short overlapping queries",
         img=("s20_prior.png", 0.5, 1.95, 12.3),
         ev="So which page should each query warm up from? That choice is what we fix.",
         foot="Differences in detail: Backup 31",
         src="paper Related Work; Belletti 2015 (overlapping blocks with padding); Nehab 2011 (exact carries between blocks); "
             "figure: make_hjj_figs.py s20 (schematic)"),
    dict(id="S06", who="HJJ", sec=25, topic="Observation: The Start Matters",
         key="The start changes answers, and restarting costs reads.",
         show="two observation sentences, each with its measurement in small type below",
         lines=[("④", "Two requests, same page, different events", "Flash log", "open",
                 "After a lost message, the list we ask for again differs on 33 of 420 days (20 sea-floor pressure channels)", (2,)),
                ("⑤", "Midnight restart: same answer, far more reads", "Flash log, Datapath", "open",
                 "Median over 276 lookups: 124 times as many pages as our method reads (6~11 pages)", (2, 3))],
         img=("s06_start.png", 0.5, 3.7, 12.3),
         figure="same page, two overlapping queries that start at different pages: the running average differs, so one "
                "event is in one answer and not in the other; a third bar, restart at midnight, reads from 00:00",
         ev="7.9 % of days differ; restarting at midnight reads 124× the pages.",
         foot="days: one station, one day",
         src="results/X149_consistency.md (B CW 0.079, 33 of 420); results/X150_board_pressure.md (P5: median over all 276 lookups, 230 on the board + 46 reference-only, = 124; per-deployment median reads 6~11); figure: make_hjj_figs.py"),
    dict(id="S02", who="HJJ", sec=20, topic="Our Answer",
         key="Fix where each page's warm-up starts: one answer per page, fewest reads.",
         show="left: three stacked boxes joined by down arrows (fix each page's start -> one answer per page in every query "
              "-> the fewest reads, proved, and a datapath runs it); "
              "right: reads per query vs query length, fixed start against restart at midnight",
         steps=["Warm up each page from a fixed page", "④ One answer per page, in every query", "⑤ Fewest reads, proved, built in hardware"],
         img=("s02_reads.png", 6.75, 2.05, 6.2),
         ev="Board: 460 of 460 requests bit-exact; median 6~11 pages read, 1/124 of a midnight restart.",
         foot="Chart: 276 queries = 23 earthquakes × 12 settings",
         src="results/X150_board_pressure.md; figure: make_hjj_figs.py (all 276 lookups)"),
    dict(id="S07", who="HJJ", sec=30, topic="P: Page-Aligned Starts",
         key="Each page k warms up from a fixed page c(k), the same in every query.",
         show="schedule c(k): page axis; two queries of different extent share the start page of every page; "
              "warm-up L pages, start step s",
         img=("s07_schedule.png", 0.5, 1.98, 12.3),
         why=("s07_steps.png", 0.85, 4.85, 11.6),
         foot="k: page · L: warm-up · s: start step · How L, s are set: Backup 4",
         src="paper Sec. schedule; figs/fig_schedule.pdf"),
    dict(id="S08", who="HJJ", sec=30, topic="C: Certified Fewest Reads",
         key="A query reads one step, one warm-up and its pages; no schedule reads fewer.",
         show="left: the bound (xelatex image) and a bar of the three kinds of pages one query reads; "
              "right: bar chart, pages read vs slots m (one slot re-warms every page; two reach the bound)",
         bound=True,
         side_table=([("m", "Reads", "LUT", "FF"), ("1", "256", "3,708", "3,382"), ("2", "69", "4,447", "3,511"),
                      ("3", "68", "4,876", "3,649")], [0.7, 1.15, 1.35, 1.35]),
         ev="On 64 adjacent pages, one slot reads 256 and two read 69; a single page gains nothing.",
         foot="Chart: 64 adjacent pages · roles: Backup 9 · when: Backup 11",
         src="paper Prop. opt; results/X85_slots_pareto.md; figure: make_hjj_figs.py s08_slots"),
    dict(id="S09", who="HJJ", sec=25, topic="T: Triggers in Hardware",
         key="A datapath beside the flash runs the trigger; firmware sets each start.",
         show="datapath diagram: page buffer -> averages passes -> filter -> state slots -> events; "
              "firmware sets the start page of each page",
         datapath=True,
         side_table=([("Item", "Value"), ("Time per page", "142 µs"), ("Clock", "50 MHz"), ("FPGA", "Artix-7")], [2.75, 1.8]),
         ev="142 µs per page read on the board, page open and firmware included.",
         foot="m: slots; each slot holds one run's state",
         src="paper Fig. datapath and caption; paper Section board test (median 142 us per page read incl. emulated page open and firmware; = median (t_dev - t_tx)/reads over 230 board rows of results/X150_rows.jsonl / 50 MHz); X85", loc=3),
    dict(id="S21", who="HJJ", sec=25, topic="T: Slots Keep the Runs",
         key="Each slot keeps one run; overlapping runs share every page read.",
         show="left: state slot vs page (L 4, s 2, m 3): warming up, answering, load marks; right: implementation table",
         img=("s21_slots.png", 0.3, 1.98, 7.6),
         side_table=([("Item", "Value"), ("LUT / FF, Artix-7", "5,528 / 3,832"), ("Extra slot", "+429~739 LUT"),
                      ("Cycles per page", "6,506 (3 slots)"), ("Page-local start", "6,079"),
                      ("Bit-exact runs", "284 of 284"), ("sky130 area", "1.58 mm²")], [2.6, 2.2]),
         ev="m = 3 reads adjacent pages once, with half the start step of m = 2; scattered pages gain nothing.",
         foot="What a run is: Backup 6 · when it helps: Backup 11",
         src="paper Implementation (5,528 LUT, 3,832 FF at 50 MHz; 284 of 284 runs; 6,506 vs 6,079 cycles per page, "
             "L = 2 on three slots; sky130 1.58 mm2 at 50 MHz) and Design (430~740 LUT per slot; m = L + 1 about two to "
             "four times larger); results/X85_slots_pareto.md; Prop. query-shape proof (slot (c/s) mod m); "
             "figure: make_hjj_figs.py s21_slots"),
    dict(id="S10", who="LJH", sec=25, topic="Board: Bit for Bit",
         key="On sea-floor pressure data, the board matched the PC model bit for bit.",
         show="left: the board video's last frame (the video plays at the end, S14); right: table data / lookups / "
              "settings / requests / bit-exact / pages read",
         still=("fpga_demo_poster.png", 0.5, 2.05, 7.6),
         side_table=([("Item", "Value"), ("Data", "Sea-floor pressure"), ("Lookups", "23 at 12 stations"),
                      ("Settings", "10 per lookup"), ("Requests", "460, two per setting"), ("Bit-exact", "460 of 460"),
                      ("Pages read", "median 6~11")], [1.75, 2.9]),
         ev="460 requests, all bit-exact; median 6~11 pages, within the bound.",
         foot="PC model: the same trigger in software, bit for bit",
         src="results/X150_board_pressure.md (P1-P3 supported; median reads per deployment 6~11); results/X150_rows.jsonl "
             "rechecked 12/9: 276 rows = 23 lookups x 12 settings, 230 on the board (10 settings per lookup) x 2 "
             "overlapping requests = 460, bitexact and bitexact2 all 1, 12 stations, reads <= q + L + s in every row"),
    dict(id="S11", who="LJH", sec=25, topic="Same Events as Streaming",
         key="On pressure sensors and hydrophones, the fixed start finds the streaming events.",
         show="dots: agreement J per deployment (median, whisker to the lowest setting), ε 0.005 and 0.05; "
              "moored hydrophones NRS02 / NRS04 over 84 days at ε 0.005; right: distant earthquakes, same pick",
         img=("s11_agree.png", 0.4, 2.0, 8.0),
         side=["Blue: ε = 0.005 (adopted)", "Grey: ε = 0.05, shorter warm-up", "",
               "Distant quakes, same pick:", "sea floor 99.8 % (382 P)", "hydrophone 100 % (62 P)", "",
               "Rules set before each run:", "every judged check met"],
         ev="At ε 0.005, median agreement 0.9992~1.0000 on all four deployments and both hydrophones.",
         foot="J: shared events / events of either · ε: allowed state error",
         src="results/X151_pressure_j_tele.md (A1, A2, B1, B2 supported; 20 channels = 4+4+4+8; P: M >= 5, 30~95 deg); "
             "results/X153_nrs.md + results/X154_nrs_long.md (NRS02/NRS04, 4 x 21 days, 1,498 of 1,498 picks same); "
             "figure: make_hjj_figs.py s11"),
    dict(id="S12", who="LJH", sec=25, topic="One Answer per Page",
         key="Answers joined after a lost message match only with the fixed start.",
         show="left: how an answer is joined after a lost message (one query; the first reply loses its last part; "
              "those pages are asked again and joined); right: bars, days whose joined list differs from the one-query "
              "list, warm-up from the request's start 7.9 % vs fixed start 0 %",
         draw="s12",
         img=("s12_join.png", 7.45, 2.0, 5.6),
         credit="420 days: 20 sea-floor pressure channels × 21 days · each differing day: 1~5 events",
         ev="Warm-up from the request's start: 33 of 420 days differ. Fixed start: 0 of 420.",
         foot="joined: pages re-asked after a loss, added to the first answer",
         src="results/X149_consistency.md (B CW 0.079 = 33 of 420, events differing median 1, max 5; B GLs 0 of 420); "
             "paper Consistency section (cut at a random page, the pages from the cut on asked again; one to five "
             "events); figure: make_ljh_figs.py s12"),
    dict(id="S13", who="LJH", sec=20, topic="What It Buys a Float",
         key="Reads are known before each query, so a full-day scan fits the daily budget.",
         show="three rows: reads known before a query runs (the bound, S08); a full-day scan at most about 2 % of the "
              "74 J daily budget; no query state on the float, a lost message is re-asked by page (S12)",
         draw="s13",
         rows=[("Reads are known before each query", "the bound (C) fixes them before the query runs"),
               ("A full-day scan fits a small budget", "its energy is known in advance, within the daily budget"),
               ("No query state on the float", "a lost message is asked again by its pages (A)")],
         ev="A lookup reads a median 6~11 pages; even a full-day scan uses at most about 2 % of a 74 J day.",
         src="paper Cost section; paper Prop. opt"),
    dict(id="S14", who="LJH", sec=35, topic="Conclusion",
         key="Fix where each page's warm-up starts: one answer per page, fewest reads.",
         show="PACT, one row per letter: what we showed and the slides that show it (page links); what comes next; "
              "the demo link below",
         draw="s14",
         pact=[("**P**age-aligned starts", "each page k warms up from a fixed page c(k)", ("S07",)),
               ("**A**nswers repeat", "joined answers equal the one-query answer", ("S12",)),
               ("**C**ertified fewest reads", "reads are known before each query", ("S08",)),
               ("**T**riggers in hardware", "the board matches the PC model bit for bit", ("S09", "S21", "S10"))],
         next="Next: real NAND flash, a satellite modem, and a float's own record.",
         demo="▶ Demo: the board running (14 s video)"),
]

BACKUP = [
    # group, id, question (= title after 'Backup N:'), one-line answer (key), evidence, source, locator part
    ("Method", "B1", "Why not start each page from itself?", "A recursive trigger then loses its warm-up and its events.",
     "page-local start vs fixed start on pressure channels", "results/X148_pressure.md; paper Lemma", None),
    ("Method", "B2", "Why not a longer continuous warm-up?", "Overlapping requests then disagree on 7.9 % of station-days.",
     "stitched-list differences, continuous vs fixed start", "results/X149_consistency.md", None),
    ("Method", "B3", "Why not store every setting's state?", "A checkpoint grid costs 48 B per page for each setting.",
     "checkpoint storage vs settings", "results/X143_checkpoint_model.md", None),
    ("Evidence", "B21", "How is ε chosen? Is 0.99 significant?", "ε 0.005 was set on one sample; on three new windows, all intervals exceed 0.999.",
     "table: window / J at ε 0.005 [95 % interval] / J at ε 0.05 [95 % interval]",
     "results/X144_disjoint_eps.md (E1, E2 supported; 27 settings, stations pooled per setting); results/X145_j_ci.md "
     "(station bootstrap, 2,000 draws, seed 1; median over settings of pooled J); paper (eps 0.005 adopted on one "
     "ocean-bottom sample, confirmed on three windows not used to choose it; vertical channels)", None),
    ("Evidence", "B22", "What about the vertical seismometers?", "They agree too, but they are a proxy: the float records pressure.",
     "table: test on vertical channels / result",
     "paper Introduction (contribution 2) and Evaluation: bytes at recall 0.95 within 5 % on 19 of 20 stations, lower on "
     "the 20th, SNR >= 5 (X116b, X120, X123, X129b W1); results/X127_event_agreement.md (pooled 0.9915, min 0.9789); "
     "results/X145_j_ci.md ([0.9870, 0.9955]); results/X144_disjoint_eps.md (0.9998)", None),
    ("Evidence", "B23", "Does re-running raise recall?", "Keeping the record raises recall; the fixed start keeps those answers exact.",
     "table: case / fixed trigger / lookups in the record",
     "paper Evaluation, 'Looking up the stored record within a short-burst-data share' (13 of 45 vs 42 of 45; 0.70 vs "
     "0.72; 0.50 vs 0.93, write-time log 0.93); results/X117_targeted_requery.md, X128_fair_lookup.md, "
     "X132_lookup_tuned.md, X141_writetime_log.md", None),
    ("Evidence", "B26", "Were the tests chosen after the fact?", "No: each rule was committed before its data; failed tests are reported too.",
     "ledger rows: test / rule committed / result committed / verdict",
     "paper supplement ledger (rule commit and time: X149 2b5d3fb, X150 a142b96, X151 a35672e, X153 4c01047, "
     "X154 a0eb4bd, X148 fff1b25); result commits from git log (fde7f97, 47ebd64, 038ec6e, 3d21199, dabbe45, 7ce7a8a)", None),
    ("Prior work", "B30", "How does each prior scheme compare?", "Each line of work meets some needs; ④ with ⑤ for a recursion is left.",
     "table: pane / overlap-save / PRESTO vs this work", "paper Related Work", None),
    ("Cost", "B28", "How much energy does a lookup cost?", "A one-page lookup costs under 1 mJ; a full-day scan, at most about 2 % of 74 J.",
     "table: item / energy / how it is known",
     "paper Cost section (one-page interval query, T_max 8,192, L* 12, s 6: at most 19 reads, 0.59 mJ flash + 0.22 mJ "
     "datapath, 1.4 mJ in firmware; full day at 100 Hz, three components: flash 0.17~0.53 %, firmware 1.2 %, datapath "
     "0.2 % of 74 J), Table 'What is measured' (per-page energies), Discussion (midnight restart about 0.1 J a lookup)", None),
    ("Parts", "B12", "① Hydrophone: what is recorded?", "One hydrophone at about 40 Hz, a year of it kept in flash.",
     "why: sensor, rate, pages a day; table: test data standing in for the float's record / why (not)",
     "paper Introduction (1,500 m, hydrophone, a year of continuous 40 Hz data in flash), Cost (1,688 pages a day at "
     "40 Hz), Limitations (the MH archive holds only the windows each float sent); Pipatprathanporn 2022 p.2 (nominal "
     "40 Hz, Nyquist 20 Hz)", 1),
    ("Evidence", "B20", "What does stage 1 target, on what data?", "Distant and local earthquakes, on sea-floor pressure and moored hydrophones.",
     "table data / where and when / used for: pressure channels of 20 ocean-bottom stations (Cascadia 2013, Gorda 2014, "
     "Alaska Jul and Aug 2018, 21 days each); NOAA NRS02 and NRS04 moored hydrophones (84 days each); vertical channels "
     "of the same stations (a proxy); truth: USGS ComCat",
     "paper Evaluation and Data Availability; results/X151, X153, X154, X149, X150", None),
    ("Cost", "B27", "What is measured, and what modeled?", "Answers and reads are measured; energy and the link are modeled.",
     "table", "paper Table 'What is measured'", None),
    ("Evidence", "B24", "What does bit-exact mean?", "The board's event list equals the PC model's, bit for bit, in every request.",
     "table: what is compared and the result",
     "results/X150_board_pressure.md + host/exp2/x150.py (sorted event lists of board and host reference compared whole; shared pages of the two requests); paper Implementation (284 of 284 runs, Q.16)", None),
    ("Evidence", "B25", "How general is it?", "The guarantees hold for any signal; accuracy was checked on float-like signals.",
     "table: claim, what it holds for, shown by",
     "paper Prop. 2, 3; Discussion 'Beyond ocean nodes' and Limitations; S11; Backup 20, 12", None),
    ("Method", "B4", "Where do L and s come from?", "L: pages for a cold start to fade below ε; s: the step m slots allow.",
     "formulas for c(k), L and s; L = 22 pages at the default ε = 0.005 and the slowest time constant", "paper Prop. 1 (warm-up), Prop. 2 (schedule)", None),
    ("Method", "B6", "What is a run?", "A run: one pass of the trigger from a start page forward, in one slot.",
     "table: runs started at pages 4, 6, 8 with warm-up, answered pages and slot (L = 4, s = 2, m = 3)",
     "paper Prop. 2 (schedule; slot (c/s) mod m) and Fig. schedule (L = 4, s = 2, m = 3)", None),
    ("Method", "B9", "What do s, L, q and m each do?", "Only q comes from the query; s, L and m are fixed in the design.",
     "table: each symbol, what it is, what sets it, what it costs or gives",
     "paper Prop. 1 (L), Prop. 2 (s, slots, reads), Prop. 3 (fewest reads); results/X85_slots_pareto.md (reads, LUT)", None),
    ("Method", "B11", "When does our design help?", "Every query gets the same answers; slots cut reads only for adjacent pages.",
     "table: query shape, same answer, pages read with 1, 2, 3 slots (L = 3)",
     "results/X85_slots_pareto.md (reads per query, m = 1-4; L = 3, 6); paper Prop. 2, 3 (s = L / (m - 1), up; fewest reads q + L + L / (m - 1), up)", None),
    ("Prior work", "B32", "Do deployed systems already work in two stages?", "Yes: they detect on the node and decide on shore.",
     "MERMAID float: detects and screens P waves; a person checks each record · whale buoy: fixed detector; an analyst "
     "reviews daily · volcano network: triggers, then fetches windows", "Sukhovich 2015 p.4; Simon 2022 p.14; "
     "Baumgartner 2019 p.2; Werner-Allen 2006 p.4 (was main slide S15 until 12/6)", None),
    ("Prior work", "B31", "How do we differ from split recursions?", "Prior splits fix the start per run or carry state; we fix it per page, for every query.",
     "table", "paper Related Work; Belletti 2015; Nehab 2011; Li 2005; Koo 2017; Gu 2016", None),
    ("Parts", "B13", "① What else does a float hear?", "Below 20 Hz: earthquakes, eruptions, ships and ocean noise.",
     "table signal / who uses it / source: teleseismic P and PKP (mantle tomography; Simon 2022, Nolet 2019); "
     "T-phases and local earthquakes (catalogs; Pipatprathanporn 2022); volcanic eruptions (Hunga Tonga 2022 recorded "
     "by more than two dozen floats; Simon et al., JGR Solid Earth 131(1), 2026); ships, ocean ambient noise and microseisms (Pipatprathanporn 2022, "
     "sec. 3.2); whale calls: 'frequencies above 20 Hz are filtered out by the acquisition module, which effectively "
     "avoids whale vocalizations' (Pipatprathanporn 2022, p. 2; ARGUMENT 34.4)",
     "Pipat. 2022 · Simon 2022 · Nolet 2019 · ESO 2025", None),
    ("Parts", "B14", "② Flash log: how are pages laid out?", "Fixed-size pages in time order, one stream per page.",
     "why: page size, descriptor, page number = time; table: alternative / why not",
     "paper System (each stream to its own pages of 2,048 16-bit samples, 4 KB, spare-area descriptor: stream, sequence "
     "number, time, rate), Introduction (a write-time sketch fixes which statistics exist and costs energy on every "
     "page), Discussion (checkpoints give R only for settings fixed before deployment)", 2),
    ("Parts", "B15", "③ Datapath: what is inside?", "One buffer holds one page; every live run reads it there.",
     "block diagram + LUT / FF table", "results/X85_slots_pareto.md", 3),
    ("Parts", "B17", "④ Firmware: what does it do?", "It sets each run's start and collects the events.",
     "firmware loop", "paper Implementation", 4),
    ("Parts", "B18", "⑤ Link: what fits in a message?", "An event list fits; raw data does not.",
     "why: message and entry sizes, link shares; table: what is sent / size / fits",
     "paper Table 'Answer Sizes Against Daily Link Shares' and System Protocol (8-byte entries, 20-byte trailer, "
     "340-byte messages)", 5),
    ("Parts", "B19", "⑥ Shore query: what does it carry?", "A stream, an interval and a trigger setting, in one short message.",
     "why: query fields and size, lost messages; table: alternative / why not",
     "paper System Queries and Protocol (12-byte request + 32 bytes of Q15 taps, about 50 B with framing, one short-burst "
     "message; lost message re-queried by its pages, no query state), Introduction (a changed trigger applies only to "
     "data recorded afterwards; raw windows expensive, about 75 USD per float and month on Iridium)", 6),
    ("Method", "B5", "How is L set?", "L: pages until the start error is below ε, from the slowest time constant.",
     "start error left after n pages for T_max = 8,192 (4 pages); L = 12 at ε 0.05, 22 at ε 0.005",
     "paper Prop. 1 (warm-up length), Section VI cost (T_max = 8,192, L* = 22); curve analytic", None),
    ("Cost", "B29", "Where do energy numbers come from?", "Nothing is metered: board counts times datasheet energy per page or cycle.",
     "table: part / counted on the board / energy per unit / per page",
     "paper Table 'What is measured', Section VI cost; results/X64_energy_sources.md (156 pJ = 52 uA/MHz x 3 V; "
     "W25N01GV 9.7~31 uJ per 4 KB; 2 AA 2,500 mAh x 3 V = 27 kJ)", None),
    ("Method", "B10", "How were ε, L, s and m chosen?", "Only ε and m are choices; L and s follow, and each is checked against a need.",
     "table: fixed value / requirement / criterion / value / met?",
     "paper Prop. 1, 2; Section VI cost (L* = 22, s = 11, at most 34 reads one page; 33 extra on 4,219 pages); "
     "results/X144_disjoint_eps.md (eps confirmed); X85 slots (+429 LUT); board 460 requests within q + L + s", None),
    ("Method", "B8", "What does a run's state hold?", "Per run: a baseline, a long and a short average, 32 bits each; the rest is shared.",
     "table: what is kept / what it is / width / where (per slot vs shared)",
     "SPEC/02-algorithm.md 3.6, 3.7 (Bm, Sd, As; Q.16); isp_accel.v rm_b, rm_s, rm_a per slot, c_hist/w_hist (15 samples), "
     "coef (16 taps), rm_k, tau; event FIFO f_pos, f_peak", None),
    ("Method", "B7", "What about the first pages of the record?", "Before page L, runs start at page 0: a shorter warm-up, the same in every query.",
     "table: page k / rule gives / start / warm-up / filter history (L = 4, s = 2)",
     "golden.py (s = max(0, a - L)); firmware isp_hw.c hw_detect_range_stagger (c0 = start >= L ? ... : 0; history only if c0 > 0); "
     "SPEC 02 3.6.4 (slot starts from its start page's statistics)", None),
    ("Parts", "B16", "③ What carries a page, step by step?", "Two memories: a 64-page flash emulator and a one-page buffer in the datapath.",
     "table: step / block / what it holds or carries / memory",
     "RVCORE_TOP_AHB.v (flash_emu on M9 AHB port A; DMAC memory port = flash DMA port B; DMAC IO_PORT1 = accel stream); "
     "flash_emu.v (256 KB true dual-port BRAM, tR); isp_accel.v (pbuf 1,024 x 32, replay); "
     "hw/vivado/reports_slots/utilization_hier.rpt (u_flash 64 RAMB36, u_accel 1 RAMB36, total 81)", None),
]

# Presenter split (HJJ 12/5): LJH problem, system (two stages, service levels, targets), prior work
#   -> HJJ where prior work stops (our difference), punchline, design -> LJH evaluation
FLOW = [("LJH", "Problem, system and prior work", ["S03", "S05", "S04", "S18"]),
        ("HJJ", "Background, observation, gap, punchline and design", ["S19", "S20", "S06", "S02", "S07", "S08", "S09", "S21"]),
        ("LJH", "Evaluation", ["S10", "S11", "S12", "S13", "S14"])]
# backup owner = who answers it: method and design -> HJJ; system parts, prior work and evaluation -> LJH
BACKUP_OWNER = {"B1": "HJJ", "B2": "HJJ", "B3": "HJJ", "B21": "LJH", "B22": "LJH", "B23": "LJH", "B26": "LJH", "B30": "LJH",
                "B28": "LJH", "B12": "LJH", "B14": "LJH", "B15": "HJJ", "B17": "HJJ", "B18": "LJH", "B19": "LJH", "B13": "LJH", "B20": "LJH", "B27": "HJJ", "B31": "HJJ", "B32": "LJH", "B4": "HJJ", "B24": "HJJ", "B25": "HJJ", "B6": "HJJ", "B9": "HJJ", "B11": "HJJ", "B5": "HJJ", "B29": "HJJ", "B10": "HJJ", "B8": "HJJ", "B7": "HJJ", "B16": "HJJ"}
# transition cue, bottom right of each main slide: what the next slide is, in the words the speaker uses to bridge
PACT_OF = {"S07": "P", "S12": "A", "S08": "C", "S09": "T", "S21": "T", "S10": "T"}  # locator, top left
NEXT = {"S03": "the two-stage system", "S05": "what a re-run must do", "S04": "prior work",
        "S18": "Jeongjin · background", "S19": "two prior fixes", "S20": "what we observed",
        "S06": "our answer", "S02": "P, C and T", "S07": "C · fewest reads", "S08": "T · hardware",
        "S09": "slots", "S21": "Jeehwan · the board", "S10": "same as streaming",
        "S11": "one answer per page", "S12": "what it buys", "S13": "conclusion"}
BACKUP_EQ = {}
BACKUP_SPLIT = {"B5": dict(left="b29_decay.png", left_w=5.2, right=["b29_eqs.png", "b29_defs.png"], right_x=5.75, right_w=7.3,
                           notes=["From the time constant and ε only,", "not from the query or the signal.",
                                  "Prototype: L ≤ 15; L = 22 ran on PC."]),
                "B4": dict(left="s08_example.png", left_w=5.0, right=["b4_eqs.png", "b4_defs.png"],
                           right_x=5.5, right_w=7.6,
                           notes=["Default ε = 0.005: L = 22", "Adjacent pages, worst case:", "m = 2: least state", "m = L+1: fewest reads"])}
BACKUP_FIG = {"B8": ("b7_state.png", ["Yellow: what a slot keeps between pages; each run has its own, 3 slots = 3 sets.",
                                       "Grey: the filter window, one copy; everything else comes with the request.",
                                       "Firmware fills a slot when its run starts; nothing is kept between queries."]),
              "B15": ("b23_flow.png", ["One BRAM (1,024 words of 32 bits) holds one page; pages stream through it, so any q fits.",
                                       "3 slots = 3 sets of 32-bit state registers (Backup 8), not 3 buffers; each keeps a run.",
                                       "The 15-sample filter window also carries over; events wait in a 64-entry FIFO.",
                                       "Prototype limits, not the datapath's: 64 pages in the flash emulator, L ≤ 15 in a request."])}

# Key numbers: (what, value, slide id); each slide number links to that slide
KEYNUM = {
    "B33": ("Problem and method (1/2)", [
        ("Float", "10 of 213 earthquakes sent", "S03"),
        ("Service level", "recall 0.95 at most 1.05× streaming bytes; 20 % of the link", "S04"),
        ("Energy", "full-day scan: at most about 2 % of 74 J", "S04"),
        ("Link", "a few hundred bytes per surfacing", "S03"),
        ("Schedule", "each page starts at a fixed earlier page", "S07"),
        ("Warm-up", "set by the slowest time constant and ε", "S07"),
        ("Reads", "one step, one warm-up, pages asked; none fewer", "S08"),
        ("Slot cost", "429~739 LUT, about 135 FF per slot", "S08"),
    ]),
    "B34": ("Evidence and hardware (2/2)", [
        ("Board", "460 of 460 requests bit-exact", "S10"),
        ("Reads", "median 6~11 pages; 1/124 of a midnight restart", "S02"),
        ("Time", "142 µs per page read, all included", "S09"),
        ("Agreement", "median J 0.9992~1.0000 at ε 0.005, every window", "S11"),
        ("Picks", "same P pick: 99.8 % sea floor, 100 % water column", "S11"),
        ("Joined lists", "differ on 33 of 420 days; fixed start 0 of 420", "S12"),
        ("Energy", "full-day scan: at most about 2 % of 74 J", "S13"),
    ]),
}

# Backups drawn as a final table instead of a placeholder
BACKUP_TABLE = {
    "B16": ([("Step", "Block", "Holds or carries", "Memory"),
             ("1. Load", "host → core → flash emulator", "64 pages of 4 KB", "64 BRAMs"),
             ("2. Open", "flash emulator", "50 µs wait per page", "-"),
             ("3. Move", "DMA, on the flash's own port", "1,024 words of 32 bits", "-"),
             ("4. Keep", "page buffer, in the datapath", "one page, written once", "1 BRAM"),
             ("5. Run", "passes 1~3, filter, slots", "window and slot registers", "registers"),
             ("6. Answer", "event FIFO → firmware", "8 B per event", "64 entries")], [1.7, 4.4, 3.8, 2.4]),
    "B7": ([("Page k", "Rule gives", "Start", "Warm-up", "Filter history"),
            ("0", "−4", "page 0", "none", "zeros"),
            ("3", "−2", "page 0", "3 pages", "zeros"),
            ("4 = L", "0", "page 0", "4 pages (L)", "zeros"),
            ("6", "2", "page 2", "4 pages", "page 1")], [1.8, 2.2, 2.2, 3.0, 3.1]),
    "B10": ([("Fixed", "Requirement", "Criterion", "Value", "Met: evidence"),
             ("ε", "events match streaming", "set on one sample first", "0.005", "J > 0.999, new windows"),
             ("L", "start error below ε", "slowest time constant", "22 pages", "Prop. 1, any signal"),
             ("s", "reads known in advance", "smallest step for m slots", "11 pages", "board reads ≤ q + L + s"),
             ("m", "small hardware", "fewest slots to halve s", "3 slots", "+429 LUT")], [0.9, 3.3, 3.3, 1.5, 3.3]),
    "B29": ([("Part", "Counted on the board", "Energy per unit", "Per page"),
             ("Flash read", "page reads (request log)", "datasheet: W25N01GV", "9.7~31 µJ"),
             ("Firmware", "cycles (cycle counter)", "nRF52840: 156 pJ a cycle", "72.7 µJ"),
             ("Datapath", "cycles", "sky130 post-layout power", "9.0~11.8 µJ"),
             ("Daily budget", "-", "2 AA cells, 27 kJ over a year", "74 J a day")], [2.4, 3.6, 3.9, 2.4]),
    "B11": ([("Query", "Same answer", "1 slot", "2 slots", "3 slots"),
            ("One page", "yes", "4", "6", "5"),
            ("n scattered pages, > L + s apart", "yes", "4n", "6n", "5n"),
            ("64 adjacent pages", "yes", "256", "69", "68")], [4.6, 2.0, 1.9, 1.9, 1.9]),
    "B24": ([("Check", "What is compared", "Result"),
            ("Board vs PC model, each request", "every event: page, sample, value", "460 of 460"),
            ("Two overlapping requests", "the events on their shared pages", "230 of 230 pairs"),
            ("All datapath modes", "board vs PC model", "284 of 284 runs")], [4.4, 4.9, 3.0]),
    "B25": ([("Claim", "Holds for", "Shown by"),
            ("Same answers, fewest reads", "any signal: no signal values used", "Prop. 2, 3"),
            ("Board bit-exact", "any signal: same integer arithmetic", "460 of 460 (Backup 24)"),
            ("Same events as streaming", "float signals: pressure, hydrophones", "slide 15")], [3.8, 4.9, 3.6]),
    "B9": ([("Symbol", "What it is", "Set by", "What it costs or gives"),
             ("s", "s pages share one run", "L / (m − 1), rounded up", "up to s more reads"),
             ("L", "warm-up pages", "time constant and ε", "error below ε; L reads"),
             ("q", "pages asked", "the query", "q reads; only q varies"),
             ("m", "runs alive at once (slots)", "429~739 LUT each", "adjacent pages: 68, not 256")], [1.4, 3.6, 3.6, 3.7]),
    "B6": ([("Run (start)", "Filter history", "Warm-up: L = 4", "Answers: s = 2", "Pages it uses", "Slot"),
             ("page 4", "page 3", "pages 4~7", "pages 8, 9", "3~9 (7)", "2"),
             ("page 6", "page 5", "pages 6~9", "pages 10, 11", "5~11 (7)", "0"),
             ("page 8", "page 7", "pages 8~11", "pages 12, 13", "7~13 (7)", "1")], [2.3, 1.95, 2.55, 2.35, 2.0, 0.85]),
    # HJJ backups (12/9); every cell from the source named in BACKUP[...][5] or BACKUP_FOOT
    "B1": ([("Case", "Page-local start", "Warm-up start"),
            ("Gorda M3.1, pressure (slide 6)", "a false event first", "the quake only"),
            ("Alaska OBS: bytes, recall 0.95", "2.76× streaming; not reached on 1", "1.00× on 3 of 4"),
            ("Pages read, q-page query", "q", "at most s + L + q")], [4.3, 4.8, 3.2]),
    "B2": ([("Start", "Pages read", "Same in every query", "Joined lists differ"),
            ("Continuous warm-up", "1 + L + q", "no: depends on its start", "33 of 420 days"),
            ("Restart each midnight", "up to a day + q", "yes", "0; 124× the pages"),
            ("Fixed start (ours)", "at most s + L + q", "yes", "0 of 420 days")], [3.3, 2.9, 3.4, 2.7]),
    "B3": ([("Stored at write time", "Pages read", "Cost per setting", "Settings it covers"),
            ("Checkpoints of a setting grid", "q + 1", "48 B per page", "fixed in advance"),
            ("Low-threshold event log", "the log", "every written page", "its detector only"),
            ("Fixed start (ours)", "at most s + L + q", "nothing stored", "any, chosen later")], [3.9, 2.6, 3.3, 2.5]),
    # LJH backups (12/9); every cell from the source named in BACKUP[...][5]
    "B21": ([("Window, vertical channels", "ε 0.005: J [95 %]", "ε 0.05: J [95 %]"),
            ("Alaska, second window", "0.9998 [0.9997, 0.9999]", "0.9904 [0.9885, 0.9934]"),
            ("Blanco, first window", "0.9998 [0.9997, 0.9999]", "0.9947 [0.9889, 0.9954]"),
            ("Blanco, second window", "0.9998 [0.9996, 0.9999]", "0.9951 [0.9883, 0.9965]")], [3.9, 4.2, 4.2]),
    "B22": ([("Test on vertical channels", "Result"),
            ("Bytes at recall 0.95, 20 stations", "within 5 % of streaming on 19, lower on 1"),
            ("Agreement J, 12 stations", "0.992 pooled, every station at least 0.979"),
            ("Agreement J, 3 new windows, ε 0.005", "median 0.9998"),
            ("Why only a proxy", "the float records pressure, not ground motion")], [5.2, 7.1]),
    "B23": ([("Case (visible earthquakes)", "Fixed trigger", "Lookups in the record"),
            ("Cascadia, 4 stations (45)", "13 of 45", "42 of 45"),
            ("12 stations, the whole link share", "0.70", "0.72"),
            ("8 new Alaska stations", "0.50", "0.93; write-time log 0.93")], [4.7, 2.6, 5.0]),
    "B26": ([("Test", "Rule fixed", "Result", "Verdict"),
            ("Joined lists after a lost message", "12-04 22:45", "12-05 01:10", "supported"),
            ("Board, 460 requests", "12-04 22:56", "12-05 00:47", "supported"),
            ("Same events, sea-floor pressure", "12-05 00:25", "12-05 02:58", "supported"),
            ("Water column, first 21 days", "12-05 10:33", "12-05 13:12", "J supported; too few P"),
            ("Water column, next 63 days", "12-05 13:22", "12-05 14:32", "supported"),
            ("Bytes at recall 0.95, pressure", "12-04 22:31", "12-05 00:24", "not supported")], [4.6, 2.1, 2.1, 3.5]),
    "B28": ([("Item", "Energy", "How it is known"),
            ("Flash read, per 4 KiB page", "9.7~31 µJ", "datasheet values"),
            ("Datapath, per page", "9.0~11.8 µJ", "sky130 post-layout"),
            ("Firmware, per page", "72.7 µJ", "board cycles × MCU power"),
            ("One-page lookup, ≤ 19 reads", "0.59 + 0.22 mJ", "flash + datapath"),
            ("Full-day scan, 3 × 100 Hz", "at most about 2 % of 74 J", "flash, firmware, datapath"),
            ("Midnight restart, one lookup", "at most about 0.1 J", "124× the pages")], [4.4, 3.8, 4.1]),
    "B13": ([("Signal", "Who uses it", "Source"),
             ("Distant quakes: P, PKIKP", "Seismologists: mantle images", "Simon 2022 · Nolet 2019"),
             ("T-phases", "Seismologists: events at sea", "Pipatprathanporn 2022"),
             ("Volcanic eruptions", "Hunga Tonga 2022, many floats", "Simon 2026"),
             ("Ships, microseisms", "Ocean-noise studies", "Pipatprathanporn 2022"),
             ("Whale calls", "Mostly filtered out above 20 Hz", "Pipatprathanporn 2022")], [3.9, 4.8, 3.6]),
    "B20": ([("Data", "Where", "Used for"),
             ("Sea-floor pressure, 20 stations", "Cascadia, Gorda, Alaska (2)", "agreement, picks,\nboard, joined lists"),
             ("Moored hydrophones, 2 sites", "NE Pacific, off Hawaii", "agreement, picks"),
             ("Vertical channels, same sites", "same windows", "bytes at recall 0.95 (proxy)"),
             ("Earthquake truth", "USGS ComCat", "distant: M ≥ 5, 30~95°")], [4.25, 3.85, 4.2]),
    "B32": ([("System", "Stage 1: on the node", "Stage 2: on shore"),
             ("MERMAID float", "Detects and screens P waves", "A person checks each record"),
             ("Whale buoy", "Detects calls, fixed detector", "An analyst reviews daily"),
             ("Volcano network", "Triggers on events", "Fetches windows, analyses")], [2.7, 4.8, 4.8]),
    "B31": ([("Method", "Splits", "Each part starts", "Many short queries"),
             ("Warm-up, Belletti 2015", "Fixed blocks", "Padding before it", "Blocks fixed per run"),
             ("Carries, Nehab 2011", "GPU blocks", "Block before it", "Needs all earlier"),
             ("Panes, Li 2005", "Windows", "Partial sums", "Sums, no recursion"),
             ("In-storage filters", "Pages", "No state kept", "Stateless only"),
             ("Ours", "Pages", "One fixed page", "Yes, fewest reads")], [3.5, 2.3, 3.0, 3.5]),
    "B27": ([("Quantity", "How", "Why this way"),
             ("Answers, bit-exactness", "Measured", "Artix-7 board vs PC model"),
             ("Pages read per query", "Measured", "Board request log"),
             ("Device time, 142 µs per read", "Measured", "Board cycle counters"),
             ("Flash page open, 50 µs", "Emulated", "No flash chip on the board"),
             ("Flash read energy", "Modeled", "Datasheet and measured values"),
             ("Firmware energy", "Measured × model", "Board cycles × MCU power"),
             ("Datapath energy", "Estimated", "Post-layout chip power (sky130)"),
             ("Link rate and shares", "Modeled", "Field reports (MERMAID, buoys)"),
             ("Accuracy, recall, bytes", "Computed", "PC model on recorded field data")], [4.3, 2.6, 5.4]),
    "B30": ([("Line of work", "① Re-run", "② Link", "③ Same", "④ One", "⑤ Reads"),
            ("Floats, buoys", "no", "yes", "yes", "–", "–"),
            ("Raw on request", "on shore", "part", "yes", "–", "–"),
            ("Re-run in flash", "yes", "no", "–", "no", "no"),
            ("Read-path filters", "yes", "yes", "no", "yes", "yes"),
            ("Split recursions", "–", "–", "yes", "part", "no")], [3.3, 1.8, 1.8, 1.8, 1.8, 1.8]),
}

# LJH backups: sentences under the table (20 pt), part backups (why lines, alternative table), public footers
BACKUP_NOTE = {
    "B16": ["Separate BRAMs: the emulator stands in for flash; the buffer belongs to the datapath."],
    "B7": ["A start before page 0 is moved to page 0: there is no earlier data.",
           "Pages before L warm up less, but start at the same page in every query.",
           "Pages 0~4 asked: one run from page 0, 5 reads, no history page."],
    "B10": ["Energy is no criterion: a full-day scan is about 2 % of 74 J (Backup 29).",
            "Not shown: m = 3 helps only long adjacent queries; no measured lookup was that long."],
    "B29": ["No power meter: board counts of reads and cycles, priced per unit; FPGA power unused.",
            "Full-day scan at 100 Hz: flash 0.17~0.53 %, firmware 1.2 % of 74 J (Backup 28)."],
    "B11": ["A slot holds one run; runs share reads only where they overlap: adjacent pages.",
           "Scattered pages need a run each, so slots don't help; two slots read adjacent pages once.",
           "Known float requests: 240 s, about 5 pages; scans are assumed (no request logs)."],
    "B24": ["Same event list to the bit: one extra event, or one sample off, fails.",
           "Possible because all arithmetic is fixed point (Q.16): equal inputs, equal bits.",
           "It shows the board computes the model; agreement with streaming is J (slide 15)."],
    "B25": ["Float signals, below 20 Hz: distant quakes, T-phases, ocean noise (Backup 13).",
           "Not tested: a float's own record, drift and flow noise, NAND, Iridium.",
           "Other nodes with a stored record keep the guarantees; accuracy needs their data."],
    "B9": ["Two kinds of sharing: s pages share one warm-up; slots share each page read among runs.",
            "Runs never share state: each starts cold at its page, so every query gets the same answer."],
    "B6": ["Each run uses L + s + 1 pages, but a query reads each page once for every live run.",
            "Pages 8 and 9 come from the run started at page 4: computed once, same in every query.",
            "Each run lives L + s pages and one starts every s, so 3 are alive at once (slide 13).",
            "Record start (k < L): runs start at page 0, a shorter warm-up (Backup 7)."],
    "B4": ["Default ε 0.005 with the slowest time constant: L = 22 pages.",
            "s is the smallest step m slots allow: no slot is reused while its run still answers.",
            "m = 2 keeps the least state (s = L); m = L + 1 reads the least (s = 1)."],
    "B1": ["An event on the page raises its own starting long average, so the threshold rises (Lemma).",
           "Cascadia lookups: page-local recall 0.69, 0.27 below streaming (vertical channels)."],
    "B2": ["A longer warm-up shrinks the start error but not to zero: events near the threshold flip.",
           "Distant-quake picks agreed (0 of 27 differ); the differing events: 1 to 5 a day.",
           "Coincidence catalogs from joined lists, 84 days: continuous 9.5 %, fixed start 0."],
    "B3": ["A checkpoint is exact only on its grid: no other band, detector or time constant.",
           "Its write cost pays off only above about 102~325 lookups a day (100 Hz, 3 channels)."],
    "B21": ["Smaller ε means a longer warm-up; these windows were not used to set ε.",
           "At ε 0.05 the intervals reach below 0.99; at ε 0.005 all stay above 0.999."],
    "B22": ["On pressure channels the byte test was not supported: it held on 9 of 11 stations.",
           "With a median of two visible quakes per station, one event moves the bytes a lot."],
    "B23": ["The gain comes from keeping the record; the fixed start makes those answers repeat.",
           "Lookup: one pick per cataloged earthquake, from the pages around its P arrival."],
    "B26": ["Rule: data, method, metric and pass mark, committed before download or scoring."],
    "B28": ["Run in firmware instead of the datapath, the trigger part costs 1.4 mJ.",
           "A 40 Hz hydrophone writes 1,688 pages a day, eight times fewer than this scan."],
    "B13": ["Its filter removes sound above 20 Hz: it 'effectively avoids whale vocalizations'."],
    "B20": ["Each window: 21 days (2013~2018); each hydrophone site: 84 days.",
            "MERMAID's own continuous record is not public: its archive keeps only what floats sent."],
    "B32": ["Stage 1 settings can be tuned by satellite, but its algorithm is fixed before deployment."],
}
BACKUP_PART = {
    "B15": (["A page is read once by DMA into a 4 KB buffer; passes 1 and 2 replay it for statistics.",
             "Pass 3: 16-tap FIR (its 15-sample history costs one page), then the recursion on 3 slots.",
             "In the SoC: 5,528 LUT and 3,832 FF at 50 MHz; bit-exact in 284 of 284 board runs."],
            [("Slots m", "LUT", "FF"), ("1", "3,708", "3,382"), ("2", "4,447", "3,511"),
             ("3", "4,876", "3,649"), ("4", "5,515", "3,787")], [2.2, 2.0, 2.0]),
    "B17": (["For each page it takes the start c(k) and the slot (c / s) mod m of that run.",
             "It loads a start state only when a run begins; otherwise the slot keeps its state.",
             "It collects the events from the datapath for the answer message.",
             "With L = 2 and three slots, a page takes 6,506 cycles; a page-local start, 6,079."],
            [("Alternative", "Why not"), ("Trigger in firmware", "1.4 mJ a lookup for the trigger"),
             ("Query state on the float", "lost messages re-asked by page")], [3.3, 4.3]),
    "B12": (["A MERMAID float carries one hydrophone at 1,500 m, sampled at about 40 Hz.",
             "It keeps a year of continuous data in flash: 1,688 pages a day.",
             "Its band ends at 20 Hz: earthquakes and ocean noise (Backup 13)."],
            [("Test data", "Why (not)"), ("MERMAID archive (MH)", "Keeps only what floats sent"),
             ("Sea-floor pressure", "Used: the float's kind of sensor"), ("Moored hydrophones", "Used: open water, like a float"),
             ("Vertical seismometers", "Proxy: not the float's sensor")], [3.45, 4.4]),
    "B14": (["Each stream is written to its own 4 KB pages: 2,048 samples of 16 bits.",
             "A spare area keeps the stream, sequence number, time and rate.",
             "So a page number fixes its time, and the page its warm-up starts from."],
            [("Alternative", "Why not"), ("Store trigger state per page", "Only for settings fixed\nbefore deployment"),
             ("Store a summary per page", "Fixed at write time;\ncosts energy per page")],
            [3.95, 3.9]),
    "B18": (["Answers go in 340-byte messages: 8 bytes per event and a 20-byte trailer.",
             "The service may use 20 % of a day's link: 72 B on short-burst data, 4 MB on dial-up."],
            [("What is sent", "Size", "Fits"), ("Query with a new filter", "about 50 B", "short-burst"),
             ("Pick per cataloged quake", "10~21 B a day", "short-burst"), ("Quake list at recall 0.95", "≤ 3.3 KB a day", "dial-up"),
             ("Raw window, ±60 s", "12 KB per event", "neither")], [3.65, 2.4, 1.8]),
    "B19": (["A query names a stream, an interval and the trigger setting, start included.",
             "The request is 12 bytes; a new 16-tap filter adds 32: about 50 B, one message.",
             "A lost answer message is asked again by its pages; the float keeps no query state."],
            [("Alternative", "Why not"), ("Change the float's trigger", "Applies only to later data"),
             ("Ask for raw windows", "≈ 170× a day's share, each")], [3.65, 4.2]),
}
BACKUP_FOOT = {
    "B16": "81 BRAMs in all; the other 16: processor memory",
    "B7": "L = 4, s = 2 as on slide 10 · averages start from page 0",
    "B8": "Hardware: shifts, 16 fraction bits · about 135 FF per slot",
    "B10": "Formulas: Backup 4, 5 · ε: Backup 21 · reads: Backup 11",
    "B5": "Start error: what is left of the cold start · ε chosen: Backup 21",
    "B29": "Flash: 104 vs 32 MHz SPI · 156 pJ = 52 µA/MHz × 3 V",
    "B11": "Pages read, L = 3 · board lookups: 1~2 pages",
    "B24": "23 lookups × 10 settings × 2 requests, sea-floor pressure",
    "B25": "Paper: Discussion, Limitations · data: Backup 20",
    "B9": "68 vs 256: 3 slots vs 1, 64 adjacent pages, L = 3 · default L = 22",
    "B6": "Same example as slides 10, 11, 13: L = 4, s = 2, m = 3",
    "B1": "Sources: record of slide 6 · paper: OBS table, Lemma",
    "B2": "Joined: re-asked pages added to the first answer",
    "B3": "48 B: 1.2 % of a 4 KB page · model: X143",
    "B15": "Numbers 1~11: order · LUT per slot: Backup 9",
    "B17": "Cycles: a page of a 32-page query, 50 MHz",
    "B4": "Left: slide 11 example · L: Backup 5 · criteria: Backup 10",
    "B21": "8 stations per window · rules fixed before computing",
    "B22": "Byte test at SNR ≥ 5 · J: shared events / events of either",
    "B23": "Short-burst share: about nine 8-byte entries a day",
    "B26": "Times: KST, 2026 · full ledger: paper supplement",
    "B28": "Daily budget 74 J: a 27 kJ battery over a year",
    "B12": "Sources: paper; Pipatprathanporn 2022",
    "B14": "4 KB page: 2,048 samples × 16 bits",
    "B18": "Shares: 20 % of 360 B or 20 MB a day",
    "B19": "Q15: 16-bit fixed-point filter taps",
    "B13": "Quote: Pipatprathanporn and Simons 2022, p. 2",
    "B20": "Data: EarthScope FDSN 7D, XO, Z5 · NOAA NRS · ComCat",
    "B32": "Sukhovich 2015 · Simon 2022 · Baumgartner 2019 · OSDI 2006",
}

# References slide (cited on the slides; full entries as in the paper bibliography), two columns
REFS = [
    [("Problem and field systems", [
        "S. Pipatprathanporn, F. J. Simons, “One year of sound recorded by a MERMAID float in the Pacific,” Geophys. J. Int., 228(1), 2022.",
        "J. D. Simon, F. J. Simons, J. C. E. Irving, “Recording earthquakes for tomographic imaging of the mantle\nbeneath the South Pacific by autonomous MERMAID floats,” Geophys. J. Int., 228(1), 2022.",
        "A. Sukhovich et al., “Seismic monitoring in the oceans by autonomous floats,” Nature Commun., 6, 8027, 2015.",
        "G. Nolet et al., “Imaging the Galápagos mantle plume with an unconventional\napplication of floating seismometers,” Sci. Rep., 9, 1326, 2019.",
        "EarthScope-Oceans, abstract OOS2025-378, One Ocean Science Congress, 2025.",
        "M. F. Baumgartner et al., “Persistent near real-time passive acoustic monitoring\nfor baleen whales from a moored buoy,” Methods Ecol. Evol., 10(9), 2019.",
        "G. Werner-Allen et al., “Fidelity and yield in a volcano monitoring sensor network,” USENIX OSDI, 2006."]),
     ("Data", [
        "MERMAID network MH (doi:10.7914/SN/MH), EarthScope Consortium.",
        "Ocean-bottom pressure channels, via EarthScope FDSN services:\n7D (Cascadia Initiative; Wilcock et al., Oceanography, 2016),\nXO (AACSE), Z5 (Gorda), X9 (Blanco).",
        "Water-column hydrophones: NOAA Ocean Noise Reference Stations\nNRS02, NRS04, NOAA passive bioacoustic archive.",
        "Earthquake catalog: USGS ComCat."])],
    [("Prior work on stored records", [
        "G. Werner-Allen, S. Dawson-Haggerty, M. Welsh, “Lance: Optimizing high-resolution signal collection in wireless sensor networks,” ACM SenSys, 2008.",
        "M. Allen et al., “VoxNet: An interactive, rapidly-deployable acoustic monitoring platform,” ACM/IEEE IPSN, 2008.",
        "G. Koo et al., “Summarizer: Trading communication with computing near storage,” IEEE/ACM MICRO, 2017.",
        "B. Gu et al., “Biscuit: A framework for near-data processing of big data workloads,” ACM/IEEE ISCA, 2016."]),
     ("Split recursions and warm-up", [
        "F. Belletti, E. Sparks, M. Franklin, A. M. Bayen, “Embarrassingly parallel time series analysis\nfor large scale weak memory systems,” arXiv:1511.06493, 2015.",
        "D. Nehab, A. Maximo, R. S. Lima, H. Hoppe, “GPU-efficient recursive filtering and summed-area tables,” ACM Trans. Graph., 30(6), 2011.",
        "J. Li et al., “No pane, no gain:\nEfficient evaluation of sliding-window aggregates over data streams,” SIGMOD Rec., 34(1), 2005."]),
     ("Eruptions heard by floats", [
        "J. D. Simon et al., “Hydroacoustic observations of the 15 January 2022\nHunga Tonga-Hunga Ha'apai eruption,” J. Geophys. Res. Solid Earth, 131(1), 2026."]),
     ("Pictures", ["All drawings and charts: ours (scripts in slides/final_v2)."])],
]
