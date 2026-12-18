"""Line icons (24x24, stroke based) and keyword matching for the infographic blocks."""
import re

ICONS = {
    "cart": '<circle cx="9" cy="20" r="1.5"/><circle cx="18" cy="20" r="1.5"/><path d="M2 3h3l2.6 12.4a1.5 1.5 0 0 0 1.5 1.1h8.6a1.5 1.5 0 0 0 1.5-1.2L21 7H6"/>',
    "truck": '<path d="M2 6h12v10H2z"/><path d="M14 9h4l3 3v4h-7"/><circle cx="6.5" cy="18" r="2"/><circle cx="17" cy="18" r="2"/>',
    "phone": '<rect x="7" y="2" width="10" height="20" rx="2"/><path d="M11 18h2"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    "chart": '<path d="M3 3v18h18"/><path d="M8 16v-5M13 16V8M18 16V6"/>',
    "trend": '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7M18 14a6 6 0 0 1 3.5 6"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
    "rupee": '<path d="M6 4h12M6 9h12M9 4c6 0 6 10 0 10H6l9 7"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "database": '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5"/><path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
    "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h6"/>',
    "table": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 10h18M3 15h18M9 4v16"/>',
    "server": '<rect x="3" y="3" width="18" height="7" rx="1.5"/><rect x="3" y="14" width="18" height="7" rx="1.5"/><path d="M7 6.5h.01M7 17.5h.01"/>',
    "cloud": '<path d="M7 18a5 5 0 1 1 1-9.9A6 6 0 0 1 19.5 10 4 4 0 0 1 18 18z"/>',
    "cpu": '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M10 10h4v4h-4zM9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
    "bolt": '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
    "stream": '<path d="M2 7c2.5-2 4.5 2 7 0s4.5 2 7 0 3.5-1 6 0M2 12c2.5-2 4.5 2 7 0s4.5 2 7 0 3.5-1 6 0M2 17c2.5-2 4.5 2 7 0s4.5 2 7 0 3.5-1 6 0"/>',
    "alert": '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18h.01"/>',
    "check": '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l2.5 2.5L16 9.5"/>',
    "cross": '<circle cx="12" cy="12" r="9"/><path d="M9 9l6 6M15 9l-6 6"/>',
    "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    "key": '<circle cx="8" cy="15" r="4"/><path d="M11 12l9-9M17 6l2 2M14.5 8.5l2 2"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="M21 21l-5-5"/>',
    "eye": '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "layers": '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
    "funnel": '<path d="M3 4h18l-7 8v7l-4 2v-9z"/>',
    "shuffle": '<path d="M3 6h4l10 12h4M3 18h4l3-3.6M14 9.6L17 6h4M19 4l2 2-2 2M19 16l2 2-2 2"/>',
    "merge": '<circle cx="6" cy="5" r="2"/><circle cx="6" cy="19" r="2"/><circle cx="18" cy="12" r="2"/><path d="M6 7v10M6 8c0 3 4 4 10 4"/>',
    "refresh": '<path d="M20 11a8 8 0 1 0-2.3 5.7"/><path d="M20 4v7h-7"/>',
    "play": '<circle cx="12" cy="12" r="9"/><path d="M10 8l6 4-6 4z"/>',
    "workflow": '<rect x="2" y="3" width="7" height="6" rx="1"/><rect x="15" y="15" width="7" height="6" rx="1"/><path d="M5.5 9v4a2 2 0 0 0 2 2H15"/>',
    "code": '<path d="M8 6l-6 6 6 6M16 6l6 6-6 6"/>',
    "terminal": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="M6 9l3 3-3 3M12 15h5"/>',
    "box": '<path d="M12 2l9 5v10l-9 5-9-5V7z"/><path d="M3 7l9 5 9-5M12 12v10"/>',
    "warehouse": '<path d="M3 21V9l9-6 9 6v12"/><path d="M7 21v-8h10v8M7 17h10"/>',
    "store": '<path d="M4 9l1-5h14l1 5"/><path d="M4 9a2.7 2.7 0 0 0 5.3 0 2.7 2.7 0 0 0 5.4 0 2.7 2.7 0 0 0 5.3 0"/><path d="M5 11v10h14V11"/>',
    "megaphone": '<path d="M3 10v4h4l8 5V5L7 10z"/><path d="M18 9a4 4 0 0 1 0 6"/>',
    "flask": '<path d="M9 3h6M10 3v6L4 19a1.5 1.5 0 0 0 1.3 2h13.4a1.5 1.5 0 0 0 1.3-2L14 9V3"/><path d="M7 15h10"/>',
    "bell": '<path d="M6 16v-5a6 6 0 0 1 12 0v5l2 2H4z"/><path d="M10 21h4"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    "link": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7L11.5 6.8"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1.5-1.5"/>',
    "gauge": '<path d="M4 18a9 9 0 1 1 16 0"/><path d="M12 15l4-6"/><circle cx="12" cy="15" r="1"/>',
    "book": '<path d="M4 4h6a3 3 0 0 1 2 1 3 3 0 0 1 2-1h6v15h-6a2 2 0 0 0-2 2 2 2 0 0 0-2-2H4z"/><path d="M12 5v16"/>',
    "tag": '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.5"/>',
    "history": '<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5M12 7v5l3 2"/>',
    "trash": '<path d="M4 7h16M9 7V4h6v3M6 7l1 14h10l1-14"/>',
    "list": '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>',
    "grid": '<rect x="3" y="3" width="8" height="8" rx="1"/><rect x="13" y="3" width="8" height="8" rx="1"/><rect x="3" y="13" width="8" height="8" rx="1"/><rect x="13" y="13" width="8" height="8" rx="1"/>',
    "idea": '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z"/>',
    "pin": '<path d="M12 22s7-6.5 7-12a7 7 0 0 0-14 0c0 5.5 7 12 7 12z"/><circle cx="12" cy="10" r="2.5"/>',
    "gear": '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1L7 17M17 7l2.1-2.1"/>',
    "arrow": '<circle cx="12" cy="12" r="9"/><path d="M8 12h8M13 8.5l3.5 3.5-3.5 3.5"/>',
    "pencil": '<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="M13 7l4 4"/>',
    "star": '<path d="M12 3l2.8 5.7 6.2.9-4.5 4.4 1 6.2L12 17.3 6.5 20.2l1-6.2L3 9.6l6.2-.9z"/>',
    "inbox": '<path d="M3 13l3-8h12l3 8v6a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1z"/><path d="M3 13h5l1 3h6l1-3h5"/>',
}

# first match wins; checked against the title first, then the whole text
KEYMAP = [
    (r"time travel|\bversions?\b|rollback|\bundo|history", "history"),
    (r"kafka|\bstream|\btopics?\b|\bevents?\b", "stream"),
    (r"real.?time|\blive\b|instant|\bseconds?\b", "bolt"),
    (r"\borders?\b|\bcart\b|checkout|purchase", "cart"),
    (r"\bship|deliver", "truck"),
    (r"\bwarehouse\b", "warehouse"),
    (r"\bapp\b|mobile|phone", "phone"),
    (r"\bweb\b|browser|website|http|url|internet", "globe"),
    (r"finance|revenue|₹|rupee|\bcosts?\b|price|money|\bbill|\bpay", "rupee"),
    (r"marketing|campaign", "megaphone"),
    (r"data science|\bscience|\bmodels?\b|\bml\b|\btrain", "flask"),
    (r"dashboard|\breports?\b|\bcharts?\b|analyst|\bbi\b|\bmetrics?\b|\bkpi", "chart"),
    (r"\bfail|\berror|\bcrash|\bbug|incident|\brisk|\bwrong|\bbad\b|\blost\b|\blose|danger|\bbreak", "alert"),
    (r"\bretr(y|ies)|rerun|idempot|recover|restart|replay|backfill", "refresh"),
    (r"quality|\bchecks?\b|\btests?\b|\bvalid|contract|expectation|assert|\bcorrect", "check"),
    (r"secur|\biam\b|\bpolic|permission|\baccess|\broles?\b|\bgrant|privilege", "shield"),
    (r"secret|password|credential|encrypt|\block", "lock"),
    (r"\bkeys?\b|\bhash", "key"),
    (r"monitor|observ|\blogs?\b|lineage|visib", "eye"),
    (r"\balert|notif|on.?call", "bell"),
    (r"partition|\bshard|\bsplit|\bbucket", "grid"),
    (r"shuffle|\bexchange|\bskew|\bsalt", "shuffle"),
    (r"\bjoin|\bmerge|upsert|\bcombine|\bunion", "merge"),
    (r"\bfilter|\bclean|dedup", "funnel"),
    (r"\blayers?\b|bronze|silver|\bgold\b|medallion|\btiers?\b", "layers"),
    (r"\bfresh|latency|\blate\b|\bhours?\b|\bminutes?\b|schedul|\bcron|\bdaily|nightly|\btime", "clock"),
    (r"\bdate\b|\bdays?\b|\bweeks?\b|\bmonths?\b|calendar", "calendar"),
    (r"\bdelta\b|lakehouse|\btables?\b|\bschema|\bcolumns?\b|\brows?\b", "table"),
    (r"database|storage|\bstore\b|\blake\b|\bdisk|\bs3\b", "database"),
    (r"\bfiles?\b|\bcsv|\bjson|parquet|\bformats?\b", "file"),
    (r"\bcloud|\baws\b|azure|\bgcp\b", "cloud"),
    (r"cluster|\bnodes?\b|executor|\bdriver|\bworkers?\b|machine|\bservers?\b|\bbroker", "server"),
    (r"\bcpu|\bcores?\b|\bmemory|\bram\b|\bcompute|\bspark|\btasks?\b|\bjobs?\b", "cpu"),
    (r"\bdags?\b|workflow|pipeline|orchestrat|airflow|\bflow", "workflow"),
    (r"\bcode\b|python|pyspark|\bfunction|\budf|\bapi\b|\bsql\b|\bquer(y|ies)", "code"),
    (r"\bcach|\bfast|\bspeed|perform|\btun(e|ing)|optimi|broadcast|\bscal(e|ing)|\bslow", "gauge"),
    (r"\busers?\b|customer|\bteams?\b|people|engineer|\bowners?\b|consumer|producer|student|\bgroups?\b", "users"),
    (r"\bdelete|\bdrop|vacuum|\bremove", "trash"),
    (r"catalog|govern|\bunity|\btags?\b|\blabels?\b", "tag"),
    (r"\btarget|\bgoals?\b|\bsla\b|\bslo\b|\baim\b", "target"),
    (r"\bsources?\b|\bingest|\bland(ing)?\b|\braw\b", "inbox"),
    (r"\bread|\bbook|\bchapter|\bdocs?\b", "book"),
    (r"\bruns?\b|\bexecute|\btrigger|\bstart", "play"),
    (r"\bcity\b|\bcities\b|\bregions?\b|\blocation", "pin"),
    (r"\bconfig|\bsettings?\b|\btools?\b", "gear"),
    (r"\bidea|\bwhy\b|\bthink|\btips?\b|\brules?\b|principle", "idea"),
]
_KM = [(re.compile(p, re.I), n) for p, n in KEYMAP]

def strip(t):
    return re.sub(r"[`*_]|\[([^\]]*)\]\([^)]*\)", r"\1", t)

def explicit(t):
    """':name: rest' -> (name, rest)"""
    m = re.match(r"^:([a-z]+):\s*(.*)$", t.strip(), re.S)
    if m and m.group(1) in ICONS:
        return m.group(1), m.group(2)
    return None, t

def _earliest(txt):
    best = None
    for k, (rx, n) in enumerate(_KM):
        m = rx.search(txt)
        if m and (best is None or (m.start(), k) < best[0]):
            best = ((m.start(), k), n)
    return best[1] if best else None

def pick(title, more=""):
    """icon for a label: earliest keyword wins; a short lead before ':' is tried first"""
    title, more = strip(title or ""), strip(more or "")
    if ":" in title[:40]:
        head = title.split(":", 1)[0]
        n = _earliest(head)
        if n: return n
    for txt in (title, more):
        if txt:
            n = _earliest(txt)
            if n: return n
    return None

def svg(name, cls="ic"):
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')

def g(name, x, y, size, color):
    k = size / 24
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({k:.3f})" fill="none" stroke="{color}" stroke-width="1.9" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')
