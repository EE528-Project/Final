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
                ("Signals", "Earthquakes, whale calls, etc."),
                ("Users", "Seismologists, biologists"),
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
         foot="Detail per scheme: Backup 8",
         src="see B8 (matrix with the source of every cell); paper Related Work; PDFs in tmp/me/paper/refs"),
    dict(id="S19", who="HJJ", sec=30, topic="Background: Where a Trigger Starts",
         key="A recursive trigger remembers the past, so where it starts matters.",
         show="real sea-floor pressure record with an M3.1 earthquake; STA/LTA warmed up from 09:00 (one event, the quake) "
              "vs started cold at 180 s (a false event at once). Below: the two prior fixes.",
         img=("s19_background.png", 0.5, 3.0, 12.3),
         eq_top=("s19_top.png", "center", 1.92),
         ev="Started cold, the trigger fires before the quake; warmed up, it fires on the quake.",
         foot="Real record (Gorda, 2014)",
         src="host/realdata/obsP_obs_gorda/GB220_HDH_20140221.mseed; USGS ComCat nc72172021 (M3.08, 09:03:02 UTC); "
             "figure: make_hjj_figs.py s19 (cold run crosses k at 183.7 s, warm run first at 211.6 s); "
             "Belletti 2015; Nehab 2011"),
    dict(id="S20", who="HJJ", sec=30, topic="Background: Two Prior Fixes",
         key="Prior fixes split one long run; a float's queries don't line up with it.",
         show="three rows of numbered pages, each with a caption: warm-up blocks (Belletti 2015), carried state "
              "(Nehab 2011), a float's short overlapping queries",
         img=("s20_prior.png", 0.5, 1.95, 12.3),
         ev="So which page should each query warm up from? That choice is what we fix.",
         foot="Differences in detail: Backup 21",
         src="paper Related Work; Belletti 2015 (overlapping blocks with padding); Nehab 2011 (exact carries between blocks); "
             "figure: make_hjj_figs.py s20 (schematic)"),
    dict(id="S06", who="HJJ", sec=25, topic="Observation: The Start Matters",
         key="Observed: the start changes answers, and restarting costs reads.",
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
         ev="Board: 460 of 460 requests bit-exact; median 6~11 pages read, 1/124 of restarting at midnight.",
         src="results/X150_board_pressure.md; figure: make_hjj_figs.py (all 276 lookups)"),
    dict(id="S07", who="HJJ", sec=30, topic="Warm Up from a Fixed Page",
         key="Each page k warms up from a fixed page c(k), the same in every query.",
         show="schedule c(k): page axis; two queries of different extent share the start page of every page; "
              "warm-up L pages, start step s",
         img=("s07_schedule.png", 0.5, 1.98, 12.3),
         why=("s07_steps.png", 1.8, 4.92, 9.73),
         foot="k: page · L: warm-up · s: start step · How L, s are set: Backup 23",
         src="paper Sec. schedule; figs/fig_schedule.pdf"),
    dict(id="S08", who="HJJ", sec=30, topic="Fewest Reads",
         key="A query reads its pages, one warm-up and one start step; none reads fewer.",
         show="left: the bound (xelatex image) and a bar of the three kinds of pages one query reads; "
              "right: bar chart, pages read vs saved states m (one state re-warms every page; two reach the bound)",
         bound=True,
         side_table=([("m", "Reads", "LUT", "FF"), ("1", "256", "3,708", "3,382"), ("2", "69", "4,447", "3,511"),
                      ("3", "68", "4,876", "3,649")], [0.7, 1.15, 1.35, 1.35]),
         ev="One saved state needs 256 reads; two need 69; more add only logic.",
         foot="Chart: q = 64, L = 3 · m: saved states (S21)",
         src="paper Prop. opt; results/X85_slots_pareto.md; figure: make_hjj_figs.py s08_slots"),
    dict(id="S09", who="HJJ", sec=25, topic="③ Datapath on the Read Path",
         key="A datapath beside the flash runs the trigger; firmware sets each start.",
         show="datapath diagram: page buffer -> averages passes -> filter -> state slots -> events; "
              "firmware sets the start page of each page",
         datapath=True,
         side_table=([("Item", "Value"), ("Time per page", "142 µs"), ("Clock", "50 MHz"), ("FPGA", "Artix-7")], [2.75, 1.8]),
         ev="142 µs per page read on the board, page open and firmware included.",
         foot="m: saved trigger states, one per start in use",
         src="paper Fig. datapath and caption; paper Section board test (median 142 us per page read incl. emulated page open and firmware; = median (t_dev - t_tx)/reads over 230 board rows of results/X150_rows.jsonl / 50 MHz); X85", loc=3),
    dict(id="S21", who="HJJ", sec=20, topic="③ Datapath: Slots Keep the Runs",
         key="Each slot keeps one run across pages; firmware loads it only when a run starts.",
         show="left: state slot vs page (L 4, s 2, m 3): warming up, answering, load marks; right: implementation table",
         img=("s21_slots.png", 0.3, 1.98, 7.6),
         side_table=([("Item", "Value"), ("LUT / FF, Artix-7", "5,528 / 3,832"), ("Extra slot", "+430~740 LUT"),
                      ("Cycles per page", "6,506 (3 slots)"), ("No warm-up", "6,079"),
                      ("Bit-exact runs", "284 of 284"), ("sky130 area", "1.58 mm²")], [2.6, 2.2]),
         ev="Three slots add 7 % cycles per page; a slot per warm-up page (L + 1) would make it 2~4× larger.",
         foot="slot of run c: (c / s) mod m · keep bit: the slot holds its state",
         src="paper Implementation (5,528 LUT, 3,832 FF at 50 MHz; 284 of 284 runs; 6,506 vs 6,079 cycles per page, "
             "L = 2 on three slots; sky130 1.58 mm2 at 50 MHz) and Design (430~740 LUT per slot; m = L + 1 about two to "
             "four times larger); results/X85_slots_pareto.md; Prop. query-shape proof (slot (c/s) mod m); "
             "figure: make_hjj_figs.py s21_slots"),
    dict(id="S10", who="LJH", sec=25, topic="Board: Bit for Bit",
         key="On sea-floor pressure data, the board matched the PC model bit for bit.",
         show="right: table, stations / lookups / requests / bit-exact / reads",
         still=("fpga_demo_poster.png", 0.5, 2.05, 7.6),
         ev="460 requests, all bit-exact; median 6~11 pages, within the bound.",
         foot="PC model: the same trigger in software, bit for bit",
         src="results/X150_board_pressure.md"),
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
         show="bars: station-days whose stitched list differs, continuous warm-up 7.9 % vs fixed start 0 %; "
              "inset: picks equal the streaming picks 27 of 27",
         ev="Warm-up from the request's start: 33 of 420 days differ. Fixed start: 0 of 420.",
         foot="joined: pages re-asked after a loss, added to the first answer",
         src="results/X149_consistency.md"),
    dict(id="S13", who="LJH", sec=20, topic="What It Buys a Float",
         key="Reads are known before each query; a full-day scan costs at most 2 % of energy.",
         show="three rows: reads known before a query runs (the bound, S08); a full-day scan at most about 2 % of the "
              "74 J daily budget; no query state on the float, a lost message is re-asked by page (S12)",
         ev="A lookup reads a median 6~11 pages; even a full-day scan uses at most about 2 % of a 74 J day.",
         src="paper Cost section; paper Prop. opt"),
    dict(id="S14", who="LJH", sec=35, topic="Conclusion",
         key="Start each page's warm-up at a fixed page: one answer per page, fewest reads.",
         show="chain of four boxes: a float keeps what it cannot send -> fix the start -> fewest reads (proved) -> "
              "bit-exact on the board; open items under it",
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
    ("Method", "B4", "How is ε chosen? Is 0.99 significant?", "ε is fixed by rule; at 0.005 every lower bound is at least 0.9992.",
     "station-bootstrap intervals of J", "results/X144_disjoint_eps.md; results/X145_j_ci.md", None),
    ("Evidence", "B5", "What about the vertical seismometers?", "They are a proxy; the float records pressure.",
     "J on 20 vertical channels", "results/X135 (verify file)", None),
    ("Evidence", "B6", "Does re-running raise recall?", "Keeping the record raises recall; the schedule keeps answers exact.",
     "recall with and without the record", "results/X132; results/X141_writetime_log.md", None),
    ("Evidence", "B7", "Were the tests chosen after the fact?", "Each rule was committed before its run.",
     "ledger: rule commit time vs result time", "supplement ledger", None),
    ("Prior work", "B8", "How does each prior scheme compare?", "Each line of work meets some needs; ④ with ⑤ for a recursion is left.",
     "table: pane / overlap-save / PRESTO vs this work", "paper Related Work", None),
    ("Evidence", "B9", "How much energy does a lookup cost?", "(verify) a lookup reads a few pages; reads are a small share.",
     "energy per lookup vs daily budget", "paper Cost section; results/X150_board_pressure.md", None),
    ("Parts", "B10", "① Hydrophone: what is recorded?", "One hydrophone at about 40 Hz.",
     "sensor, rate, page size", "paper System", 1),
    ("Evidence", "B19", "What does stage 1 target, on what data?", "Earthquakes and calls below 20 Hz, on 20 pressure channels.",
     "table signal / why users want it / test data: teleseismic P and T-phase (tomography picks); local earthquakes "
     "(catalogs); fin and blue whale calls below 20 Hz (presence). Test data: pressure channels of 20 ocean-bottom "
     "stations (hydrophone / DPG, 40~125 Hz), Cascadia 7D, Alaska XO, Gorda Z5, Blanco X9; truth: USGS ComCat",
     "EarthScope FDSN 7D, XO, Z5, X9 · USGS ComCat", None),
    ("Evidence", "B20", "What is measured, and what modelled?", "Answers and reads are measured; energy and the link are modelled.",
     "table", "paper Table 'What is measured'", None),
    ("Method", "B23", "Where do L and s come from?", "L: pages for a cold start to fade below ε; s: the step m saved states allow.",
     "formulas for c(k), L and s; L = 22 pages at the default ε = 0.005 and the slowest time constant", "paper Prop. 1 (warm-up), Prop. 2 (schedule)", None),
    ("Prior work", "B22", "Do deployed systems already work in two stages?", "Yes: they detect on the node and decide on shore.",
     "MERMAID float: detects and screens P waves; a person checks each record · whale buoy: fixed detector; an analyst "
     "reviews daily · volcano network: triggers, then fetches windows", "Sukhovich 2015 p.4; Simon 2022 p.14; "
     "Baumgartner 2019 p.2; Werner-Allen 2006 p.4 (was main slide S15 until 12/6)", None),
    ("Prior work", "B21", "How do we differ from split recursions?", "Prior splits fix the start per run or carry state; we fix it per page, for every query.",
     "table", "paper Related Work; Belletti 2015; Nehab 2011; Li 2005; Koo 2017; Gu 2016", None),
    ("Parts", "B18", "① What else does a float hear?", "Every sound below 20 Hz: quakes, eruptions, whales, ocean noise.",
     "table signal / who uses it / source: teleseismic P and PKP (mantle tomography; Simon 2022, Nolet 2019); "
     "T-phases and local earthquakes (catalogs; Pipatprathanporn 2022); volcanic eruptions (Hunga Tonga 2022 recorded "
     "network-wide; EarthScope-Oceans 2025); fin and blue whale calls below 20 Hz (presence); ocean ambient noise and "
     "microseisms (Sukhovich 2015, Pipatprathanporn 2022). Out of band: sperm whale clicks (kHz)",
     "Pipat. 2022 · Simon 2022 · Nolet 2019 · ESO 2025", None),
    ("Parts", "B11", "② Flash log: how are pages laid out?", "Fixed-size pages in time order.",
     "page layout", "paper System; host/isp/defs.py", 2),
    ("Parts", "B12", "③ Datapath: what is inside?", "Page buffer, averages, filter and state slots.",
     "block diagram + LUT / FF table", "results/X85_slots_pareto.md", 3),
    ("Parts", "B13", "④ Firmware: what does it do?", "It steps the start pages and reads the events.",
     "firmware loop", "paper Implementation", 4),
    ("Parts", "B14", "⑤ Link: what fits in a message?", "An event list fits; raw data does not.",
     "answer sizes vs message size", "paper Table 'Answer sizes'", 5),
    ("Parts", "B15", "⑥ Shore query: what does it carry?", "A stream, an interval and a trigger setting.",
     "query fields", "paper Protocol", 6),
]

# Presenter split (HJJ 12/5): LJH problem, system (two stages, service levels, targets), prior work
#   -> HJJ where prior work stops (our difference), punchline, design -> LJH evaluation
FLOW = [("LJH", "Problem, system and prior work", ["S03", "S05", "S04", "S18"]),
        ("HJJ", "Background, observation, gap, punchline and design", ["S19", "S20", "S06", "S02", "S07", "S08", "S09", "S21"]),
        ("LJH", "Evaluation", ["S10", "S11", "S12", "S13", "S14"])]
# backup owner = who answers it: method and design -> HJJ; system parts, prior work and evaluation -> LJH
BACKUP_OWNER = {"B1": "HJJ", "B2": "HJJ", "B3": "HJJ", "B4": "LJH", "B5": "LJH", "B6": "LJH", "B7": "LJH", "B8": "LJH",
                "B9": "LJH", "B10": "LJH", "B11": "LJH", "B12": "HJJ", "B13": "HJJ", "B14": "LJH", "B15": "LJH", "B18": "LJH", "B19": "LJH", "B20": "HJJ", "B21": "HJJ", "B22": "LJH", "B23": "HJJ"}
# transition cue, bottom right of each main slide: what the next slide is, in the words the speaker uses to bridge
PACT_OF = {"S07": "P", "S12": "A", "S08": "C", "S09": "T", "S21": "T", "S10": "T"}  # locator, top left
NEXT = {"S03": "the two-stage system", "S05": "what a re-run must do", "S04": "prior work",
        "S18": "Jeongjin · background", "S19": "two prior fixes", "S20": "what we observed",
        "S06": "our answer", "S02": "P, C and T", "S07": "C · fewest reads", "S08": "T · hardware",
        "S09": "state slots", "S21": "Jeehwan · the board", "S10": "same as streaming",
        "S11": "one answer per page", "S12": "what it buys", "S13": "conclusion"}
BACKUP_EQ = {"B23": ("s07_eq.png", 0.66, "b23_defs.png")}

# Key numbers: (what, value, slide id); each slide number links to that slide
KEYNUM = {
    "B16": ("Problem and method (1/2)", [
        ("Float", "10 of 213 earthquakes sent", "S03"),
        ("Service level", "recall 0.95 at most 1.05× streaming bytes; 20 % of the link", "S04"),
        ("Energy", "full-day scan: at most about 2 % of 74 J", "S04"),
        ("Link", "a few hundred bytes per surfacing", "S03"),
        ("Schedule", "each page starts at a fixed earlier page", "S07"),
        ("Warm-up", "set by the slowest time constant and ε", "S07"),
        ("Reads", "pages asked, one warm-up, one step; none fewer", "S08"),
        ("Slot cost", "430~740 LUT, about 135 FF per slot", "S08"),
    ]),
    "B17": ("Evidence and hardware (2/2)", [
        ("Board", "460 of 460 requests bit-exact", "S10"),
        ("Reads", "median 6~11 pages; 1/124 of a midnight restart", "S02"),
        ("Time", "142 µs per page read, all included", "S09"),
        ("Consistency", "stitched lists differ: 7.9 % vs 0 %", "S12"),
        ("Picks", "27 of 27 equal streaming", "S12"),
        ("Agreement", "median J 0.9992~1.0000 at ε 0.005; 2,687 of 2,689 picks same", "S11"),
    ]),
}

# Backups drawn as a final table instead of a placeholder
BACKUP_TABLE = {
    "B21": ([("Method", "Splits", "Each part starts", "Many short queries"),
             ("Warm-up, Belletti 2015", "Fixed blocks", "Padding before it", "Blocks fixed per run"),
             ("Carries, Nehab 2011", "GPU blocks", "Block before it", "Needs all earlier"),
             ("Panes, Li 2005", "Windows", "Partial sums", "Sums, no recursion"),
             ("In-storage filters", "Pages", "No state kept", "Stateless only"),
             ("Ours", "Pages", "One fixed page", "Yes, fewest reads")], [3.5, 2.3, 3.0, 3.5]),
    "B20": ([("Quantity", "How", "Why this way"),
             ("Answers, bit-exactness", "Measured", "Artix-7 board vs PC model"),
             ("Pages read per query", "Measured", "Board request log"),
             ("Device time, 142 µs per read", "Measured", "Board cycle counters"),
             ("Flash page open, 50 µs", "Emulated", "No flash chip on the board"),
             ("Flash read energy", "Modelled", "Datasheet and measured values"),
             ("Firmware energy", "Measured × model", "Board cycles × MCU power"),
             ("Datapath energy", "Estimated", "Post-layout chip power (sky130)"),
             ("Link rate and shares", "Modelled", "Field reports (MERMAID, buoys)"),
             ("Accuracy, recall, bytes", "Computed", "PC model on recorded field data")], [4.3, 2.6, 5.4]),
    "B8": ([("Line of work", "① Re-run", "② Link", "③ Same", "④ One", "⑤ Reads"),
            ("Floats, buoys", "no", "yes", "yes", "–", "–"),
            ("Raw on request", "on shore", "part", "yes", "–", "–"),
            ("Re-run in flash", "yes", "no", "–", "no", "no"),
            ("Read-path filters", "yes", "yes", "no", "yes", "yes"),
            ("Split recursions", "–", "–", "yes", "part", "no")], [3.3, 1.8, 1.8, 1.8, 1.8, 1.8]),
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
     ("Pictures", ["All drawings and charts: ours (scripts in slides/final_v2)."])],
]
