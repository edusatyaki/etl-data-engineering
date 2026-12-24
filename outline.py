"""The course outline page (30 classes, two projects) and the post-class quiz pages."""
import html, json, re
import setup_guides as SG
from pathlib import Path

from plan_data import ROWS, COLS

CO = json.loads((Path(__file__).resolve().parent / "class_outlines.json").read_text())   # books, and one outline per class

# shown after the class with this number
MARKS = {8: "Project 1 starts with the tables built in this class", 11: "Project 1, part 1: Graded assignment 1, due before Class 12",
         16: "Project 1, part 2: Graded assignment 2, due before Class 17", 19: "Project 1 submission, before Class 20",
         21: "Project 2 starts with the zones and role built in this class", 23: "Project 2, part 1: Graded assignment 3, due before Class 24",
         27: "Project 2 proposal, one page, due before Class 28", 30: "Project 2 demonstration and viva, in class"}

PROJECTS = [
 {"name": "Project 1: BazaarKart sales lakehouse", "when": "Classes 8 to 19 · individual",
  "goal": "Turn raw order files into Gold tables that finance can trust, on Databricks and Delta Lake. The load must be incremental, safe to rerun and scheduled.",
  "steps": [("8", "Clean orders, order lines, customer orders and top products as four tables"),
            ("10 and 11", "A baseline, then three measured speed-ups with Spark UI evidence. **Graded assignment 1 (10 marks)**"),
            ("12 and 13", "The same pipeline on Databricks, with a reason for the storage layout"),
            ("15 and 16", "Bronze, Silver and Gold in Delta, with layer rules, a quarantine table and one Gold table. **Graded assignment 2 (10 marks)**"),
            ("17 and 18", "Incremental load with MERGE; a rerun leaves the counts unchanged"),
            ("19", "A scheduled job with retries, and read access to Gold for analysts")],
  "submit": ["Git repository with the notebooks or jobs", "One-page README: diagram, layer rules, the definition of revenue", "Proof of a rerun: row counts before and after"],
  "marks": "Marks come from Graded assignments 1 and 2, which are parts of this project."},
 {"name": "Project 2: a daily pipeline that runs itself", "when": "Classes 21 to 30 · capstone, with a live demonstration",
  "goal": "Build a full pipeline from landing files to a dashboard table: Airflow runs it every day, a quality gate stops bad data, and it recovers from a failure. Use BazaarKart or another dataset of similar size.",
  "steps": [("21", "S3 zones and a pipeline role with least privilege"),
            ("22 to 24", "A daily DAG with retries, a backfill and a recovered failure. **Graded assignment 3 (10 marks)**"),
            ("25 and 26", "A data contract, a quality gate before Gold, run metrics and a freshness alert"),
            ("27", "One-page proposal: use case, data sources, architecture"),
            ("28", "The five slices: Bronze, Silver, Gold, DAG, checks"),
            ("29", "Evidence: reconciliation, rerun test, one before and after timing; rehearsal"),
            ("30", "Five-minute demonstration with a planted failure, then viva")],
  "submit": ["Git repository with `dags/`, `jobs/`, `tests/` and a README", "Architecture diagram and a table of decisions with reasons", "Incident report and run metrics"],
  "marks": "100 marks: transformation 20, architecture 15, ingestion 15, orchestration 15, quality and contracts 15, observability 10, demonstration and viva 10. The full rubric is in the Extra tab of Class 28."},
]

def shell(title, cls, body, ver, up=""):
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title>'
            f'<link rel="stylesheet" href="{up}assets/pages.css?v={ver}"></head><body>{body.replace("@@", cls)}</body></html>')

def outline_page(entries, course, inline, ver, mins, mc, mp, midsem):
    assert len(entries) == len(ROWS), "plan_data.py and sessions/ have different class counts"
    rows = ""
    for e, (n, _, mod, topic, subs, imp, know) in zip(entries, ROWS):
        assert n == int(e["lecture"])
        li = "".join(f"<li>{html.escape(x)}</li>" for x in subs)
        rows += (f'<tr class="b{n % 2}"><td class="n">{n}</td><td><b>{html.escape(mod)}</b></td><td><b>{html.escape(topic)}</b><span class="l"><a href="index.html#{e["id"]}" target="_top">Slides, {mc} MCQs</a><a href="index.html#{e["id"]}-quiz" target="_top">Post-class, {mp} MCQs</a></span></td>'
                 f'<td><ul>{li}</ul></td><td>{html.escape(imp)}</td><td>{html.escape(know)}</td></tr>')
        if n in MARKS: rows += f'<tr class="ms"><td colspan="6">{MARKS[n]}</td></tr>'
        if n == midsem: rows += f'<tr class="ex"><td colspan="6">Mid-semester examination · Classes 1 to {midsem}</td></tr>'
    N = len(entries)
    facts = [(N, "classes"), (f"{mins} min", "each class"), (mc * N, f"MCQs in class, {mc} each"), (mp * N, f"MCQs after class, {mp} each"), (len(PROJECTS), "projects")]
    plan = [(4, "Check-in", "attendance, homework"), (2, "Story", "a scene at BazaarKart"), (24, "Concepts", "photos, examples and 5 timed MCQs"), (4, "Quick quiz", "5 more MCQs"), (12, "Hands-on", "notebook or worksheet"), (4, "Wrap-up", "takeaways, homework")]
    assert sum(p[0] for p in plan) == mins
    proj = ""
    for p in PROJECTS:
        st = "".join(f'<tr><td style="white-space:nowrap"><b>{a}</b></td><td>{inline(t)}</td></tr>' for a, t in p["steps"])
        proj += (f'<section class="proj"><h3>{html.escape(p["name"])}</h3><div class="when">{html.escape(p["when"])}</div><p>{inline(p["goal"])}</p>'
                 f'<table><tr><th>Class</th><th>What you build</th></tr>{st}</table><b>What you submit</b><ul>{"".join(f"<li>{inline(x)}</li>" for x in p["submit"])}</ul><p style="margin-top:12px">{inline(p["marks"])}</p></section>')
    body = (f'<div class="tools"><a href="outline.pdf" target="_blank">Download PDF</a></div><main class="page @@"><h1>Course outline</h1><p class="sub">{html.escape(course)}, B.Tech CS &amp; DS. One running case, BazaarKart, goes from raw orders to Gold tables that run on a schedule.</p>'
            f'<div class="facts">{"".join(f"<div><b>{v}</b><span>{l}</span></div>" for v, l in facts)}</div>'
            f'<h2>How a {mins}-minute class runs</h2><div class="plan">{"".join(f"<div style=flex:{max(m, 7)}><b>{m} min</b>{t}: {x}</div>" for m, t, x in plan)}</div>'
            f'<p>This is the usual split. The plan slide of each class shows its exact minutes. Each MCQ in class has a 10-second timer. The post-class quiz has no timer and explains every answer.</p>'
            f'<h2>The {N} lectures</h2><table class="lp"><tr>{"".join(f"<th>{c}</th>" for c in COLS)}</tr>{rows}</table>'
            f'<h2 class="newpage">The two projects</h2><p>The three graded assignments are parts of the projects, so the projects build on work done in class.</p>{proj}</main>')
    return shell(f"Course outline · {course}", "wide", body, ver)

def _ul(items): return "<ul>" + "".join(f"<li>{html.escape(x)}</li>" for x in items) + "</ul>"
def _cmp(c): return "Comparison" if c["compare"].startswith("a viva") else "Comparisons"

def class_page(meta, plan, course, ver, midsem):
    """sNN/outline.html: the outline of one class"""
    c = CO["classes"][int(meta["lecture"]) - 1]; e = html.escape; id_ = meta["id"]
    assert c["n"] == int(meta["lecture"])
    start, rows = 0, ""
    for t, m, _ in plan:
        rows += f'<tr><td class="t">{start} to {start + m}</td><td>{e(re.sub(r"[*`]", "", t))}</td><td class="t">{m} min</td></tr>'; start += m
    books = "".join(f"<li><b>{k}</b> {e(CO['books'][k])}</li>" for k in dict.fromkeys(re.findall(r"\b[TRO]\d\b", c["reading"])))
    note = [MARKS[c["n"]]] if c["n"] in MARKS else []
    if c["n"] == midsem: note.append(f"Mid-semester examination: Classes 1 to {midsem}")
    link = lambda h, t: f'<a href="../index.html#{id_}{h}" target="_top">{t}</a>'
    g = SG.BY_LEC.get(c["n"]); setup = f'<a class="su" href="../index.html#setup-{g["id"]}" target="_top">Install first: {e(g["name"])}</a>' if g else ""
    body = (f'<main class="page @@"><p class="mod">{e(c["module"])}</p><h1>Lecture {c["n"]}. {e(c["title"])}</h1><p class="sub">Class outline · {start} minutes · {e(c["co"])}</p>'
            f'<p class="go">{link("", "Slides")}{link("-sheet", "Worksheet")}{link("-quiz", "Post-class quiz")}{setup}<a href="../index.html#lectures" target="_top">All 30 classes</a></p>'
            f'<div class="two"><section><h2>What this class covers</h2>{_ul(c["topics"])}<h2>Opening story</h2><p>{e(c["story"])}</p><p><b>{_cmp(c)}:</b> {e(c["compare"])}</p></section>'
            f'<section><h2>Minute by minute</h2><table class="run">{rows}</table></section></div>'
            f'<div class="two"><section><h2>In class</h2><p>{e(c["inclass"])}</p></section><section><h2>After class</h2><p>{e(c["after"])}</p></section></div>'
            + "".join(f'<p class="due">{e(x)}</p>' for x in note)
            + f'<h2>Reading: {e(c["reading"])}</h2><ul class="books">{books}</ul></main>')
    return shell(f'Class outline · L{c["n"]} {c["title"]}', "cls", body, ver, "../")

def lectures_page(entries, course, ver, mins, mc, mp, midsem):
    """lectures.html: the lecture outline, one table per module"""
    e = html.escape; assert len(entries) == len(CO["classes"])
    mods = list(dict.fromkeys(c["module"] for c in CO["classes"])); body = ""
    for mod in mods:
        cs = [c for c in CO["classes"] if c["module"] == mod]; rows = ""
        for c in cs:
            i = entries[c["n"] - 1]["id"]
            rows += (f'<tr class="b{c["n"] % 2}"><td class="n">{c["n"]}</td><td><b>{e(c["title"])}</b><small>{e(c["co"])}<br>Reading: {e(c["reading"])}</small><span class="l"><a href="index.html#{i}" target="_top">Slides</a><a href="index.html#{i}-outline" target="_top">Class outline</a></span></td>'
                     f'<td>{e(c["story"])}<p class="cmp"><b>{_cmp(c)}:</b> {e(c["compare"])}</p></td><td>{_ul(c["topics"])}</td><td>{e(c["inclass"])}</td><td>{e(c["after"])}</td></tr>')
            if c["n"] == midsem: rows += f'<tr class="ex"><td colspan="6">Mid-semester examination · Classes 1 to {midsem}</td></tr>'
        a, b = cs[0]["n"], cs[-1]["n"]
        heads = "".join(f"<th>{h}</th>" for h in ("Lec", "Lecture", "Opening story", "Topics covered", "In class", "After class"))
        body += f'<h2>{e(mod)} (Lectures {a} {"and" if b == a + 1 else "to"} {b})</h2><table class="lp lo"><thead><tr>{heads}</tr></thead><tbody>{rows}</tbody></table>'
    books = "".join(f"<li><b>{k}</b> {e(v)}</li>" for k, v in CO["books"].items())
    body = (f'<div class="tools"><a href="lectures.pdf" target="_blank">Download PDF</a></div><main class="page @@"><h1>Lecture outline</h1><p class="sub">{e(course)}. {len(entries)} classes of {mins} minutes, all built on one case: BazaarKart, an online retail store. '
            f'A class opens with a short story, explains each idea with a real-life comparison, asks {mc} timed questions and ends with a practical activity. A {mp}-question quiz follows after class.</p>{body}<h2>Reading list</h2><ul class="books">{books}</ul></main>')
    return shell(f"Lecture outline · {course}", "wide", body, ver)

QUIZ_JS = r'''
const F=document.getElementById('f'),out=document.getElementById('out'),key='etl-quiz-'+F.dataset.id,sets=[...F.querySelectorAll('fieldset')];
let store={get(){try{return localStorage.getItem(key)}catch(e){return null}},set(v){try{localStorage.setItem(key,v)}catch(e){}}};
const count=()=>{const n=F.querySelectorAll('input:checked').length,b=store.get();out.textContent=n+' of '+sets.length+' answered'+(b!==null?' · best score '+b+' of '+sets.length:'')};
F.onchange=count;count();
F.onsubmit=e=>{e.preventDefault();if(F.classList.contains('done'))return;
  const miss=sets.find(s=>!s.querySelector('input:checked'));if(miss){out.textContent='Answer question '+(sets.indexOf(miss)+1)+' first';miss.scrollIntoView({block:'center'});miss.querySelector('input').focus({preventScroll:true});return}
  let ok=0;sets.forEach(s=>{const a=s.dataset.a;s.querySelectorAll('label').forEach(l=>{const i=l.querySelector('input'),t=document.createElement('em');
    if(i.value===a){l.classList.add('ok');t.textContent=i.checked?'Correct':'Right answer';if(i.checked)ok++}else if(i.checked){l.classList.add('no');t.textContent='Your answer'}
    if(t.textContent)l.append(t);i.disabled=true})});
  F.classList.add('done');store.set(Math.max(ok,+(store.get()||0)));out.textContent='You scored '+ok+' of '+sets.length;document.getElementById('go').hidden=true;document.getElementById('re').hidden=false;scrollTo({top:0,behavior:'smooth'})};
document.getElementById('re').onclick=()=>{F.reset();F.classList.remove('done');F.querySelectorAll('label').forEach(l=>{l.className='';l.querySelector('em')?.remove();l.querySelector('input').disabled=false});document.getElementById('go').hidden=false;document.getElementById('re').hidden=true;count();scrollTo({top:0})};
'''

def quiz_page(meta, course, inline, ver):
    fs = ""
    for k, q in enumerate(meta["bank"]["post"], 1):
        o = "".join(f'<label><input type="radio" name="q{k}" value="{"ABCD"[i]}"><span>{inline(x)}</span></label>' for i, x in enumerate(q["opts"]))
        fs += f'<fieldset data-a="{q["ans"]}"><legend><i>{k}.</i>{inline(q["q"])}</legend><div>{o}</div><p class="why"><b>Why: </b>{inline(q["why"])}</p></fieldset>'
    n = len(meta["bank"]["post"])
    body = (f'<main class="page @@"><h1>Post-class quiz: Lecture {meta["lecture"]}</h1><p class="sub">{inline(meta["title"])}. {n} questions, about 10 minutes, no timer. Your best score is saved in this browser only.</p>'
            f'<form id="f" data-id="{meta["id"]}">{fs}<div class="end"><p id="out" role="status"></p><button class="btn" id="go">Check my answers</button><button class="btn alt" type="button" id="re" hidden>Try again</button></div></form></main><script>{QUIZ_JS}</script>')
    t = re.sub(r"[*`]", "", meta["title"])
    return shell(f'Quiz · L{meta["lecture"]} {t}', "quiz", body, ver, "../")
