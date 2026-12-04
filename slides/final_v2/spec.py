"""Final talk v2 (12/16, 10 min, English): slide content for the placeholder deck. Same content as PPT_SPEC.md 1-3.

Each slide: id, part (A/B/C or None), title, key line, figure placeholders [(what goes here, source)], time, owner.
Numbers come from results/*.md or the paper; a placeholder names its source file.
"""

PUNCH = ("Re-running a float's triggers over its flash log", "One answer per page, from the fewest reads")
PARTS = {"A": "A float keeps what it cannot send",
         "B": "Fix where each page's warm-up starts",
         "C": "Put it on the read path"}

SLIDES = [
    dict(id="S01", kind="title", time="0:15", owner="HJJ"),
    dict(id="S02", part="A", title="The Problem", time="0:40", owner="HJJ",
         key="A drifting float sent 10 of the 213 earthquakes it had recorded: a trigger fixed before deployment "
             "decided what reached shore.",
         figs=[("Float -> flash buffer -> fixed trigger -> satellite; 213 recorded vs 10 sent", "pipat2022 (paper Intro)")],
         note="MERMAID: a free-drifting float with one hydrophone that surfaces to send by satellite"),
    dict(id="S03", part="A", title="The Link", time="0:30", owner="HJJ",
         key="The satellite link carries a few hundred bytes a day: an event list fits, the raw record does not.",
         figs=[("Table: answer sizes vs daily link shares (SBD 72 B/day, dial-up 4 MB/day)", "paper Table 'Answer sizes'")],
         note="SBD: Iridium short-burst data, a satellite message of a few hundred bytes"),
    dict(id="S04", kind="outline", part="A", time="0:06", owner="HJJ"),
    dict(id="S05", part="A", title="The System", time="0:40", owner="HJJ",
         key="Keep the raw record in flash; the shore sends an interval and a trigger configuration, and the node "
             "returns only the event list.",
         figs=[("System diagram: flash pages, query (stream, interval, theta), re-run, event list over the link",
                "paper Fig. 1 (figs/fig_system.pdf)")]),
    dict(id="S06", part="A", title="Why It Is Hard", time="0:50", owner="HJJ",
         key="A recursive trigger carries state from every past sample, so where a page's run starts changes its answer.",
         figs=[("Same page, two queries with different start pages -> different events (illustration; define before drawing)",
                "new figure")],
         note="Recursive: the running average carries state from all past samples"),
    dict(id="S07", part="A", title="What a Float Needs", time="0:40", owner="HJJ",
         key="Answers arrive in pieces over several surfacings, so each page must give one answer in every query.",
         figs=[("Lost message -> re-query only its pages -> stitch", "paper Protocol"),
               ("Stitched list differs: continuous warm-up 7.9 % of station-days, fixed start 0 %", "results/X149_consistency.md")]),
    dict(id="S08", kind="outline", part="B", time="0:06", owner="HJJ"),
    dict(id="S09", part="B", title="Fix the Start", time="0:50", owner="HJJ",
         key="Start each page's warm-up at a fixed function of the page number.",
         figs=[("Schedule c(k): two queries share each page's start page", "paper Fig. schedule (figs/fig_schedule.pdf)")]),
    dict(id="S10", part="B", title="Fewest Reads", time="0:50", owner="HJJ",
         key="With m state slots a q-page query reads q + L + ceil(L/(m-1)) pages, and no recomputation without "
             "stored state reads fewer.",
         figs=[("Formula (xelatex image) with every symbol defined", "paper Prop. opt"),
               ("Table: LUT / FF per slot count m = 1-4 (Artix-7, 50 MHz)", "results/X85_slots_pareto.md")]),
    dict(id="S11", kind="outline", part="C", time="0:06", owner="HJJ"),
    dict(id="S12", part="C", title="The Datapath", time="0:50", owner="HJJ (review LJH)",
         key="A read-path datapath runs the schedule beside the flash; the firmware only steps the start pages.",
         figs=[("Datapath diagram: page buffer, statistics passes, FIR, slots, events", "paper Fig. datapath (figs/fig_datapath.pdf)")]),
    dict(id="S13", part="C", title="On the Board", time="0:50", owner="HJJ",
         key="On pressure-channel earthquake lookups, all 460 board requests matched the host model bit for bit, "
             "within the read bound.",
         figs=[("460 requests bit-exact; reads median 6-11 pages <= q + L + s; midnight restart reads 124x more",
                "results/X150_board_pressure.md")]),
    dict(id="S14", part="C", title="Same Events as Streaming", time="0:40", owner="HJJ",
         key="On the float's kind of signal, the fixed start gives the streaming trigger's events.",
         figs=[("Event agreement J per deployment, 20 pressure channels (eps 0.005 vs 0.05)", "results/X151_pressure_j_tele.md (pending)")],
         note="J: matched events / all events of either trigger"),
    dict(id="S15", part="C", title="One Answer per Page", time="0:40", owner="HJJ",
         key="Stitched answers equal one-shot answers with the fixed start; a continuous warm-up differs on 7.9 % of "
             "station-days.",
         figs=[("Bars: stitched list differs, fixed start 0 % vs continuous 7.9 %; picks equal streaming 27/27",
                "results/X149_consistency.md")]),
    dict(id="S16", part=None, title="Limits", time="0:30", owner="HJJ",
         key="On a float, reads cost about 2 % of the energy budget, and the recall gain comes from keeping the record.",
         figs=[("Daily energy budget bar: flash reads, firmware, datapath shares", "paper Cost section, results/X141_writetime_log.md")]),
    dict(id="S17", kind="summary", time="0:20", owner="HJJ"),
]

BACKUP = [
    ("B1", "How much energy does a lookup cost?", "paper Cost section, results/X150_board_pressure.md"),
    ("B2", "What about the vertical seismometers?", "results/X135 (20 stations, proxy sensor)"),
    ("B3", "How is eps chosen? Is 0.99 significant?", "results/X144_disjoint_eps.md, results/X145_j_ci.md"),
    ("B4", "Why not start each page from itself?", "results/X148_pressure.md (page-local), paper Lemma"),
    ("B5", "Why not a longer continuous warm-up?", "results/X149_consistency.md, results/X142_continuous_c2.md"),
    ("B6", "Why not store every configuration's state?", "results/X143_checkpoint_model.md"),
    ("B7", "Does re-running raise recall?", "results/X132, results/X141_writetime_log.md"),
    ("B8", "How does this differ from prior work?", "paper Related Work"),
    ("B9", "Were the tests chosen after the fact?", "supplement ledger"),
]
