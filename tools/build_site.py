"""Builds index.html for hannahcivil.com (GitHub Pages) (Hallmark, theme Furrow).
Edit tools/projects.json for the project list, then run:
    uv run --with pillow python -I tools/build_site.py
"""
from urllib.parse import quote
import json, html, hashlib
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
P = json.load(open(ROOT / "tools" / "projects.json", encoding="utf-8"))
e = lambda s: html.escape(s, quote=True)
MAIL = "mailto:hannah@hannahcivil.com?subject=Civil%20drainage%20enquiry"
_ep = ROOT / "tools" / "form_endpoint.txt"
FORM_ENDPOINT = _ep.read_text(encoding="utf-8").strip() if _ep.exists() else ""
JOBS = ["2U to 4U units", "Townhouses, 5U+", "OSD only", "Basement or pump pit", "WSUD or raingarden", "MUSIC modelling", "Stormwater management plan", "Flood report", "Earthworks or grading", "Something else"]
TIMES = ["This week", "Within 2 weeks", "Just pricing"]
def chips(name, items, req=False):
    return "\n".join(f'<label class="pick"><input type="radio" name="{name}" value="{html.escape(v)}"{" required" if req and i == 0 else ""}><span>{html.escape(v)}</span></label>' for i, v in enumerate(items))

def ver(*names):
    h = hashlib.sha1()
    for n in names: h.update((ROOT / n).read_bytes())
    return h.hexdigest()[:8]

def size(name):
    return Image.open(ROOT / "assets" / "work" / name).size

for p in P:
    place, council = [s.strip() for s in p["loc"].split("·")]
    p["place"], p["council"] = place, council
    for k in ("title", "blurb", "place", "council"):
        p[k] = p[k].replace("'", "’")
    p["scope"] = [s.replace("–", " to ").replace("—", ", ").replace("'", "’") for s in p["scope"]]
byid = {p["id"]: p for p in P}
APPROVED = {"4u-osd-endorsed": "Endorsed", "dispersion-trench": "Council approved"}

# ---- hero plate: a sample 2-unit layout, its pits pinned (sample values, labelled as a sample) ----
PITS = [
    # id, label, shape, x, y (viewBox 100 x 70), kind, size, CL, IL, depth, outlet
    ("p3", "Pit 3", "disc", 52, 21, "Grated pit", "450 × 450", "86.35", "85.47", "0.88", "100 mm to Pit 2"),
    ("p2", "Pit 2", "disc", 64, 31, "Grated pit", "450 × 450", "86.10", "85.04", "1.06", "150 mm to Pit 1"),
    ("p1", "Pit 1", "disc", 64, 53, "Junction pit", "600 × 900", "86.00", "84.94", "1.06", "150 mm to the OSD"),
    ("pa", "Pit A", "triangle", 80, 65, "Council side-entry pit", "existing", "85.95", "84.75", "1.20", "Legal point of discharge"),
]

def plate_pins():
    out = []
    for i, (pid, label, shape, x, y, kind, sz, cl, il, dep, outlet) in enumerate(PITS):
        cur = ' aria-current="true"' if pid == "p1" else ""
        flip = {"p3": " pin--left", "pa": " pin--left", "p1": " pin--under"}.get(pid, "")  # tags stay clear of the pipes
        out.append(f'''<button type="button" class="pin pin--{shape}{flip}" style="--x:{x}; --y:{y}; --i:{i}" data-pit="{pid}"{cur} aria-label="{label}, invert out {il}">
            <span class="pin__mark" aria-hidden="true"></span><span class="pin__tag">{label} <span class="num">IL {il}</span></span></button>''')
    return "\n".join(out)

def pit_data():
    return json.dumps({pid: dict(label=l, kind=k, size=s, cl=cl, il=il, depth=d, outlet=o)
                       for (pid, l, sh, x, y, k, s, cl, il, d, o) in PITS}, ensure_ascii=False)

def rows():
    out = []
    for p in P:
        w, h = size(p["id"] + "_th.jpg")
        chip = f'<span class="chip chip--green">{APPROVED[p["id"]]}</span>' if p["id"] in APPROVED else ""
        if p.get("clear"): chip += '<span class="chip chip--clear">Clear drawings</span>'
        chips_row = f'<span class="chips">{chip}</span>' if chip else ""
        scope = "".join(f"<li>{e(s)}</li>" for s in p["scope"])
        facts = "".join(f"<dt>{lab}</dt><dd>{e(p[k])}</dd>" for k, lab in (("brief", "Requirement"), ("timing", "Timing")) if p.get(k))
        facts = f'<dl class="entry__facts">{facts}</dl>' if facts else ""
        # "sheets": optional list of [file stem, label]; the first is the thumbnail drawing
        sheets = p.get("sheets") or [[p["id"], ""]]
        figs, links = "", ""
        n = -1  # place among the drawings the viewer can open
        for f, lab in sheets:
            if not p.get("clear") and f not in p.get("open", []):
                W, H = size(f + "_lock.jpg")
                name = " ".join(w if w.isupper() else w.lower() for w in lab.split()) or "drawing"
                ask = "mailto:hannah@hannahcivil.com?subject=" + quote(f"Drawing request: {name}") + "&body=" + quote(f"Hi Hannah,\n\nCould you send me a clear copy of this sheet?\nProject: {p['title']}\nDrawing: {name}\n\nMy project: ")
                figs += (f'<p class="entry__sheet">{e(lab)}</p>' if lab else "") + f'''<div class="lock" style="--ar:{W}/{H}"><img src="assets/work/{f}_lock.jpg" width="{W}" height="{H}" alt="{e(name)}, blurred preview">
                  <button type="button" class="lock__key" data-lock aria-expanded="false" aria-label="Locked drawing: {e(name)}. Contact me to see it"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7.5 10.5V7.5a4.5 4.5 0 0 1 9 0v3"/><rect x="4.5" y="10.5" width="15" height="10" rx="1.5"/><path d="M12 14.5v2.5"/></svg></button>
                  <div class="lock__card" role="group" aria-label="Contact me" hidden><p class="lock__title">Contact me</p><p>Want to see this sheet clearly? Tell me about your project and I’ll reply by email.</p><p class="lock__keys"><a class="btn btn--primary" href="#enquiry" data-cta="lock" data-ask="{e(p['title'])}, {e(name)}">Send an enquiry</a><a class="btn" href="{html.escape(ask)}" data-cta="lock-email">Email me</a></p></div></div>'''
                continue
            n += 1
            W, H = size(f + ".jpg")
            cap = f'<p class="entry__sheet">{e(lab)}</p>' if lab else ""
            figs += f'{cap}<div class="entry__frame"><figure class="entry__fig"><img src="assets/work/{f}.jpg" width="{W}" height="{H}" alt="{e(p["title"])}, {e(" ".join(w if w.isupper() else w.lower() for w in lab.split()) or "drawing excerpt")}"></figure><button type="button" class="entry__full" data-full="{n}" aria-label="Full screen: {e(" ".join(w if w.isupper() else w.lower() for w in lab.split()) or "drawing")}" title="Full screen"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 4h6v6M20 4l-7 7M10 20H4v-6M4 20l7-7"/></svg></button></div>'
            links += f' <a href="assets/work/{f}.jpg" data-view>Open the {e(" ".join(w if w.isupper() else w.lower() for w in lab.split()) or "full drawing")}</a>'
        out.append(f'''<tr class="work" id="p-{p['id']}" data-cat="{e(p['cat'])}"{" data-clear" if p.get("clear") else ""}>
          <td class="work__pic"><a href="#p-{p['id']}" data-open="{p['id']}" aria-label="Open {e(p['title'])}"><img src="assets/work/{p['id']}_th.jpg" width="{w}" height="{h}" loading="lazy" alt=""></a></td>
          <th scope="row"><h3 class="work__title">{e(p['title'])}</h3>{chips_row}</th>
          <td>{e(p['place'])}<span class="work__council">{e(p['council'])}</span></td>
          <td class="work__tags">{e(", ".join(p["tags"]))}
            <template>
              <div class="entry__head"><span>{e(p['place'])}, {e(p['council'])}</span><span>{e(p['cat'])}</span></div>
              <div class="entry__body">
                <div class="entry__figs">{figs}</div>
                <div class="entry__text">
                  <h3 class="entry__title">{e(p['title'])}</h3>
                  <p>{e(p['blurb'])}</p>
                  {facts}
                  <ul class="entry__scope">{scope}</ul>
                  <p class="entry__more"><a class="btn btn--primary" href="#enquiry" data-cta="case" data-like="{e(p['title'])}">Price a job like this</a>{links}</p>
                </div>
              </div>
            </template>
          </td>
        </tr>''')
    return "\n".join(out)

# civil and drainage jobs per year: job folders of every client plus own jobs on earlier team job lists, 23 Dec 2026 (sum 978, repeats and quote folders removed)
YEARS = [(2019, 36), (2020, 88), (2021, 93), (2022, 257), (2023, 179), (2024, 88), (2025, 85), (2026, 152)]
# the chart shows the running total; the caption must say so
TOTALS = [(yr, sum(n for y, n in YEARS if y <= yr)) for yr, _ in YEARS]
# council of every job, from the suburb in the folder name or in the job files; same job list as YEARS
COUNCILS = [["Merri-bek", 71], ["Moonee Valley", 69], ["Whittlesea", 41], ["Wyndham", 40], ["Brimbank", 39], ["Darebin", 39], ["Hume", 39], ["Hobsons Bay", 38], ["Kingston", 35], ["Mornington Peninsula", 33], ["Manningham", 32], ["Greater Geelong", 31], ["Boroondara", 30], ["Knox", 28], ["Glen Eira", 27], ["Monash", 27], ["Yarra Ranges", 26], ["Melton", 25], ["Frankston", 24], ["Maribyrnong", 22], ["Whitehorse", 22], ["Banyule", 20], ["Greater Dandenong", 16], ["Maroondah", 16], ["Bayside", 15], ["Stonnington", 15], ["Casey", 14], ["Latrobe", 13], ["Yarra", 11], ["Mitchell", 8], ["Cardinia", 5], ["Greater Bendigo", 5], ["Macedon Ranges", 5], ["Port Phillip", 4], ["Surf Coast", 4], ["Ballarat", 3], ["East Gippsland", 3], ["Hepburn", 3], ["Moorabool", 3], ["Nillumbik", 3], ["Bass Coast", 2], ["Golden Plains", 2], ["Greater Shepparton", 2], ["Mansfield", 2], ["Melbourne", 2], ["Strathbogie", 2], ["Baw Baw", 1], ["Benalla", 1], ["Colac Otway", 1], ["Loddon", 1], ["Mount Alexander", 1], ["Moyne", 1], ["Murrindindi", 1], ["Warrnambool", 1], ["Wellington", 1]]
INTERSTATE, UNRECORDED = 12, 41
TOP = 8
assert sum(n for _, n in COUNCILS) + INTERSTATE + UNRECORDED == sum(n for _, n in YEARS)
ALSO = [c for c, _ in COUNCILS[TOP:]]

def chart():
    W, H, L, R, T, B = 1000, 600, 56, 28, 48, 52
    mx = 1100
    xs = [L + i * (W - L - R) / (len(YEARS) - 1) for i in range(len(YEARS))]
    ys = [T + (1 - n / mx) * (H - T - B) for _, n in TOTALS]
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
    area = f"{xs[0]:.1f},{H-B} " + pts + f" {xs[-1]:.1f},{H-B}"
    grid = "".join(f'<line class="chart__grid" x1="{L}" x2="{W-R}" y1="{T + (1 - v/mx)*(H-T-B):.1f}" y2="{T + (1 - v/mx)*(H-T-B):.1f}"/><text class="chart__axis" x="{L-12}" y="{T + (1 - v/mx)*(H-T-B)+5:.1f}" text-anchor="end">{v}</text>' for v in (0, 250, 500, 750, 1000))
    marks = "".join(f'<circle class="chart__pt{" chart__pt--now" if yr == 2026 else ""}" cx="{x:.1f}" cy="{y:.1f}" r="{7 if yr == 2026 else 4.5}"/><text class="chart__val" x="{x + (14 if yr == 2019 else -12):.1f}" y="{y-16:.1f}" text-anchor="middle">{n}</text><text class="chart__axis" x="{x:.1f}" y="{H-18}" text-anchor="middle">{yr}</text>' for (yr, n), x, y in zip(TOTALS, xs, ys))
    return f'''<svg class="chart" viewBox="0 0 {W} {H}" role="img" aria-label="Chart: running total of jobs since 2019, from {TOTALS[0][1]} at the end of 2019 to {TOTALS[-1][1]} in 2026">
      {grid}<polygon class="chart__area" points="{area}"/><polyline class="chart__series" points="{pts}"/>{marks}</svg>'''

council_rows = "\n".join(f'<tr><th scope="row">{c}<span class="bar" style="--w:{n/COUNCILS[0][1]*100:.0f}%" aria-hidden="true"></span></th><td class="num">{n}</td></tr>' for c, n in COUNCILS[:TOP])
case = byid["4u-osd-endorsed"]; cw, ch = size("4u-osd-endorsed-case.jpg")
SHAPES = ["disc", "diamond", "triangle"] * 3

NUM = "None One Two Three Four Five Six Seven Eight Nine Ten Eleven Twelve".split()  # clear projects, counted for the lead
SERVICES = [
    ("The permit asks for an engineered drainage plan", "Layout, pit schedule, long-sections and computations to AS/NZS 3500.3."),
    ("Two or more dwellings on the lot", "OSD by OSD4 or the council’s method, in tanks, pipes, pits or a pump-out."),
    ("No piped point of discharge", "A soakage pit or dispersion trench sized to the site."),
    ("The lot is in a flood overlay", "A Flood Impact Assessment for council or the Melbourne Water referral."),
    ("Council wants a WSUD response", "A STORM report with raingardens, tanks and treatment."),
    ("Council wants water quality proven in MUSIC", "MUSIC modelling of the roofs, paving, tanks and raingardens, with results set against council’s pollutant targets."),
    ("The application needs a Stormwater Management Plan", "An SWMP covering the point of discharge, detention, water quality and maintenance, with the concept drainage plan."),
    ("The site has to be cut, filled or regraded", "A 3D design surface with cut and fill volumes, design levels and sections."),
    ("Roofs, crossovers and carparks", "Box gutters, charged pipes, levels, kerbs, permeable paving and a clean civil base drawing."),
]
services = "\n".join(f'<li class="mark mark--{SHAPES[i]}"><b>{a}</b><span>{b}</span></li>' for i, (a, b) in enumerate(SERVICES))

page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hannah Pham, stormwater, 3D earthworks and grading design across Australia</title>
<meta name="description" content="Civil drainage designer, BEng (Civil), preparing council-ready stormwater plans, OSD, WSUD, MUSIC modelling, stormwater management plans (SWMP), soakage and flood reports, plus 3D civil, earthworks and site grading optimisation, for projects across Australia (VIC, NSW, QLD).">
<meta property="og:title" content="Hannah Pham, stormwater and civil drainage design">
<meta property="og:description" content="Projects across Australia (VIC, NSW, QLD), 970+ jobs since 2019: drainage plans, OSD, WSUD, flood reports, roof drainage. Earthworks and grading modelled in 3D.">
<meta property="og:image" content="https://hannahcivil.com/assets/work/wsud-27u.jpg">
<meta property="og:url" content="https://hannahcivil.com/">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="https://hannahcivil.com/">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Red+Hat+Display:wght@600&family=Red+Hat+Text:wght@400;500&family=Red+Hat+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="site.css?v={ver("site.css", "tokens.css", "base.css")}">
<script>document.documentElement.classList.add('js');</script>
</head>
<body id="top">
<a class="skip" href="#main">Skip to content</a>

<header class="masthead">
  <div class="container masthead__row">
    <nav aria-label="Main">
      <ul class="masthead__links">
        <li><a href="#earthworks">Earthworks</a></li>
        <li><a href="#work">Work</a></li>
        <li><a href="#services">Services</a></li>
        <li><a href="#numbers">Record</a></li>
        <li><a href="#contact">Contact</a></li>
      </ul>
    </nav>
    <a class="wordmark" href="#top" aria-label="Hannah Civil, home">Hannah Civil</a>
    <a class="btn btn--primary masthead__act" href="#enquiry" data-cta="nav">Get a fixed fee</a>
  </div>
</header>

<main id="main">
<section class="hero" data-map>
  <canvas class="hero__survey" data-survey="hero" aria-hidden="true"></canvas>
  <div class="container hero__field">
    <figure class="plate" aria-label="Diagram: a sample two-unit drainage layout with four pits, OSD and the line to the council pit. Rain runs off each roof into its rainwater tank, and the full tank overflows to a pit.">
      <svg class="plate__svg" viewBox="0 0 100 70" aria-hidden="true">
        <defs>
          <pattern id="hatch" width="1.6" height="1.6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="1.6" class="hatch"/></pattern>
          <clipPath id="tank-2"><circle cx="54" cy="12" r="2.6"/></clipPath><clipPath id="tank-1"><circle cx="54" cy="38" r="2.6"/></clipPath>
        </defs>
        <rect class="road" x="-200" y="59" width="500" height="11"/>
        <line class="kerb" x1="-200" y1="60.5" x2="300" y2="60.5"/>
        <path class="drain" d="M-200 66.4 L0 66.5 C 20 65.5, 40 67.5, 60 66.4 S 90 65.6, 100 66.2 L300 66.2"/>
        <polyline class="nbr" points="12,3 -10,2.5"/><polyline class="nbr" points="14,58 -12,58"/><polyline class="nbr" points="88,5 110,5.5"/><polyline class="nbr" points="86,58 112,58"/>
        <polygon class="lot lot--edge" points="12,3 88,5 86,58 14,58"/>
        <polygon class="lot" points="12,3 88,5 86,58 14,58"/>
        <rect class="drive" x="58" y="6" width="14" height="52"/>
        <rect class="unit" x="20" y="9" width="30" height="18"/>
        <rect class="unit" x="20" y="35" width="30" height="17"/>
                <rect class="osd" x="75" y="49" width="8" height="7"/>
        <polyline class="pipe" points="52,21 64,21 64,53 79,52.5 80,65"/>
        <polyline class="pipe pipe--over" points="54,14.6 54,18 52,21"/><polyline class="pipe pipe--over" points="54,40.6 54,53 64,53"/>
        <g class="rain__flow"></g>
        <line class="inlet" x1="50" y1="12" x2="51.6" y2="12"/><line class="inlet" x1="50" y1="38" x2="51.6" y2="38"/>
        <circle class="tank" cx="54" cy="12" r="2.6"/><circle class="tank" cx="54" cy="38" r="2.6"/>
        <path class="tank__water" data-x="54" data-y="12" clip-path="url(#tank-2)" d="M51.4 9.4H56.6V14.6H51.4Z"/><path class="tank__water" data-x="54" data-y="38" clip-path="url(#tank-1)" d="M51.4 35.4H56.6V40.6H51.4Z"/>
        <circle class="tank tank--rim" cx="54" cy="12" r="2.6"/><circle class="tank tank--rim" cx="54" cy="38" r="2.6"/>
        <text class="plate__name plate__name--s tank__name" x="46.5" y="8.2">RWT</text><text class="plate__name plate__name--s tank__name" x="46.5" y="34.2">RWT</text>
        <text class="plate__name plate__name--s" x="55.6" y="46.4" transform="rotate(90 55.6 46.4)">Overflow</text>
        <g class="rain__sky"></g>
        <text class="plate__name" x="28" y="19">Unit 2</text>
        <text class="plate__name" x="28" y="44.5">Unit 1</text>
        <text class="plate__name plate__name--v" x="67.5" y="35" transform="rotate(90 67.5 35)">Driveway</text>
        <text class="plate__name" x="30" y="64">Street frontage</text>
        <text class="plate__name plate__name--s" x="79" y="47.5">OSD</text>
      </svg>
      {plate_pins()}
      <button type="button" class="rainkey" hidden><svg viewBox="0 0 12 12" aria-hidden="true"><path class="rainkey__pause" d="M2.5 1.5h2.4v9H2.5zM7.1 1.5h2.4v9H7.1z"/><path class="rainkey__play" d="M2.8 1.2v9.6L10.6 6z"/></svg><span class="rainkey__txt">Pause rain</span></button>
    </figure>
    <article class="entry entry--pit" aria-live="polite">
      <div class="entry__head"><span id="pit-kind">Junction pit</span><span id="pit-size">600 × 900</span></div>
      <div class="entry__fig-num"><span class="entry__big" id="pit-il">84.94</span><span class="entry__unit">invert out, m</span></div>
      <dl class="cells">
        <div><dt>Pit</dt><dd id="pit-label">Pit 1</dd></div>
        <div><dt>Cover level</dt><dd class="num" id="pit-cl">86.00</dd></div>
        <div><dt>Depth</dt><dd><span class="num" id="pit-depth">1.06</span> m</dd></div>
        <div><dt>Outlet</dt><dd id="pit-out">150 mm to the OSD</dd></div>
      </dl>
      <div class="entry__keys">
        <button type="button" class="key" data-step="-1" aria-label="Previous pit">Prev</button>
        <span class="chip chip--green">On the pit schedule</span>
        <button type="button" class="key" data-step="1" aria-label="Next pit">Next</button>
      </div>
    </article>
  </div>
  <div class="container hero__base">
    <h1>Need a drainage plan for council?</h1>
    <div class="hero__side">
      <p class="lead">Drainage, OSD, WSUD and flood reports across Australia: 970+ jobs since 2019. Earthworks and grading in 3D.</p>
      <p class="hero__keys">
        <a class="btn btn--primary" href="#enquiry" data-cta="hero">Get a fixed fee</a>
        <a class="btn" href="{MAIL}" data-cta="hero-email">Email your plans</a>
      </p>
      <p class="hero__note">One-minute form, fixed fee within 24 hours. The lot above is a sample.</p>
    </div>
  </div>
</section>

<section class="qa qa--earth" id="earthworks" aria-labelledby="earth-h">
  <div class="container">
    <div class="qa__head">
      <h2 id="earth-h">3D civil, earthworks and site grading optimisation</h2>
      <p class="lead">I model the ground in Civil 3D, then set the levels so the site drains and less soil has to be moved or carted. Try it on this sample lot.</p>
    </div>
    <div class="earth">
      <figure class="sheet earth__sheet">
        <canvas class="earth__view" data-ew="view" role="img" aria-label="3D model of a sample lot with a graded pad. Cut is orange, fill is blue."></canvas>
        <p class="earth__key"><span class="earth__cut">Cut</span><span class="earth__fill">Fill</span><span class="earth__old">Existing ground</span></p>
        <canvas class="earth__section" data-ew="section" role="img" aria-label="Section through the middle of the pad: existing ground dashed, design surface solid"></canvas>
        <figcaption>Drag the model to turn it. The lower drawing is a section through the middle of the pad. Heights are exaggerated in both.</figcaption>
      </figure>
      <div class="earth__panel">
        <label class="earth__set" for="ew-level"><span>Pad level</span><output class="num" for="ew-level"><span data-ew="level">52.050</span> m</output></label>
        <input class="earth__range" id="ew-level" type="range" min="51.8" max="52.4" step="0.005" value="52.05">
        <label class="earth__set" for="ew-fall"><span>Pad fall</span><output class="num" for="ew-fall" data-ew="fall">1 in 100</output></label>
        <input class="earth__range" id="ew-fall" type="range" min="30" max="100" step="5" value="100">
        <button class="btn btn--ink earth__balance" type="button" data-ew="balance">Balance cut and fill</button>
        <dl class="earth__sums">
          <div><dt>Cut</dt><dd><span data-ew="cut">169</span> m³</dd></div>
          <div><dt>Fill</dt><dd><span data-ew="fill">100</span> m³</dd></div>
          <div class="earth__net"><dt data-ew="netlabel">To cart away</dt><dd><span data-ew="net">69</span> m³</dd></div>
        </dl>
        <p class="earth__note">Sample site, not a client’s. Volumes are in place, before bulking, topsoil strip and pavement depth.</p>
      </div>
    </div>
    <article class="cpark" id="carpark" aria-labelledby="cpark-h">
      <div class="cpark__head">
        <h3 id="cpark-h">On a real job: a carpark graded into a garden swale</h3>
        <p>A one-way loop with six bays and a bus bay, for an energy site in the Latrobe Valley. The bays, the bus bay and the aisle beside them fall into a planted swale instead of a row of pits. Compared with my first option, that saves two pits, about 40 m of pipe and 65 m³ of fill.</p>
      </div>
      <figure class="sheet cpark__sheet">
        <div class="cpark__stage">
          <canvas class="cpark__view" data-cp="view" role="img" aria-label="3D model of the carpark in rain. Water runs down the pavement into the swale and the kerb, through four new pits and their pipes, and out to an existing pit."></canvas>
          <button type="button" class="rainkey rainkey--view" data-cp="key" hidden><svg viewBox="0 0 12 12" aria-hidden="true"><path class="rainkey__pause" d="M2.5 1.5h2.4v9H2.5zM7.1 1.5h2.4v9H7.1z"/><path class="rainkey__play" d="M2.8 1.2v9.6L10.6 6z"/></svg><span class="rainkey__txt">Pause</span></button>
        </div>
        <p class="earth__key"><span class="cpark__con">Design contours, 50 mm apart</span><span class="cpark__pipe">New pipes, at design depth</span><span class="earth__fill cpark__water">Runoff</span></p>
        <figcaption>Drag to turn it. Drawn from the design levels in the December 2026 preliminary set, not for construction. Cut and fill are to the finished surface, before pavement depth. Ground heights are exaggerated 8 times; buildings and vehicles are indicative.</figcaption>
      </figure>
      <dl class="facts cpark__facts">
        <div><dt>New pavement</dt><dd><span class="num">1,730</span> m²</dd></div>
        <div><dt>Cut and fill</dt><dd><span class="num">30</span> and <span class="num">19</span>&nbsp;m³</dd></div>
        <div><dt>New pits and pipe</dt><dd><span class="num">4</span> and <span class="num">89</span>&nbsp;m</dd></div>
        <div><dt>10% AEP peak flow</dt><dd><span class="num">81</span> L/s</dd></div>
      </dl>
    </article>
    <div class="earth__out">
      <h3>What you get</h3>
      <ul>
        <li>Existing and design surfaces built from your survey</li>
        <li>Design contours, spot levels and grades</li>
        <li>Cut and fill plan with a volume table</li>
        <li>Long sections and cross sections</li>
        <li>Pits and pipes in 3D, checked against the new levels</li>
      </ul>
      <p><a class="btn btn--primary" href="#enquiry" data-cta="earthworks" data-job="Earthworks or grading">Price a grading job</a></p>
    </div>
  </div>
</section>

<section class="qa" id="work" aria-labelledby="work-h">
  <div class="container">
    <div class="qa__head">
      <h2 id="work-h">Which jobs have you drawn?</h2>
      <p class="lead">Thirty-nine so far. {NUM[sum(bool(p.get('clear')) for p in P)]} can be viewed in full. The rest are blurred: click the padlock on a drawing to ask for it. Drawings are cropped from issued sets.</p>
    </div>
    <div class="seg" role="group" aria-label="Filter projects">
      <button type="button" aria-pressed="true" data-cat="All">All</button>
      <button type="button" aria-pressed="false" data-cat="Clear">Clear drawings</button>
      <button type="button" aria-pressed="false" data-cat="Multi-unit">Multi-unit</button>
      <button type="button" aria-pressed="false" data-cat="Commercial &amp; Industrial">Commercial</button>
      <button type="button" aria-pressed="false" data-cat="Subdivision">Subdivision</button>
      <button type="button" aria-pressed="false" data-cat="Hydrant &amp; Hose Reel">Hydrant &amp; hose reel</button>
      <button type="button" aria-pressed="false" data-cat="Specialist">Specialist</button>
      <button type="button" aria-pressed="false" data-cat="Reports">Reports</button>
    </div>
    <div class="sheet book">
      <table class="book__table">
        <caption class="visually-hidden">Thirty-nine projects with drawing, title, place and scope</caption>
        <thead><tr><th scope="col"><span class="visually-hidden">Drawing</span></th><th scope="col">Project</th><th scope="col">Where</th><th scope="col">Scope</th></tr></thead>
        <tbody>
{rows()}
        </tbody>
      </table>
    </div>
  </div>
</section>

<section class="qa qa--services" id="services" aria-labelledby="svc-h">
  <div class="container qa__split">
    <div class="qa__head">
      <h2 id="svc-h">What does the council’s letter ask for?</h2>
      <p class="lead">Whatever the permit or the LPOD report asks for, drawn to AS/NZS 3500.3.</p>
    </div>
    <ul class="marks">
{services}
    </ul>
  </div>
</section>

<section class="qa qa--case" aria-labelledby="case-h">
  <div class="container">
    <div class="qa__head">
      <h2 id="case-h">What does a finished job look like?</h2>
      <p class="lead">Four dwellings in Bayswater: detention held in pipes, pits and tanks, released through one orifice pit, and endorsed by council.</p>
    </div>
    <figure class="folded">
      <a href="#p-4u-osd-endorsed" data-open="4u-osd-endorsed"><img src="assets/work/4u-osd-endorsed-case.jpg" width="{cw}" height="{ch}" loading="lazy" alt="Drainage plan for four dwellings: detention pipes in red, numbered pits, rainwater tanks and the outlet to the council pit"></a>
    </figure>
    <dl class="facts">
      <div><dt>Site</dt><dd><span class="num">988</span> m²</dd></div>
      <div><dt>Detention required</dt><dd><span class="num">20.81</span> m³</dd></div>
      <div><dt>Detention provided</dt><dd><span class="num">20.90</span> m³</dd></div>
      <div><dt>Discharge limit</dt><dd><span class="num">4.1</span> L/s</dd></div>
    </dl>
  </div>
</section>

<section class="qa qa--record" id="numbers" aria-labelledby="record-h">
  <div class="container">
    <div class="qa__head">
      <h2 id="record-h">How many jobs, and where?</h2>
      <p class="lead">Counted from my own job folders and job lists, 2019 to 2026.</p>
    </div>
    <dl class="figures">
      <div><dt>Jobs since 2019</dt><dd class="fig">970+</dd></div>
      <div><dt>Council areas</dt><dd class="fig">50+</dd></div>
      <div><dt>Council RFIs answered</dt><dd class="fig">100+</dd></div>
      <div><dt>Years on Australian drainage</dt><dd class="fig">7</dd></div>
    </dl>
    <div class="record__grid">
      <div class="sheet record__chart">
      <figure>
        {chart()}
        <figcaption>Total jobs since 2019, added up year by year.</figcaption>
      </figure>
      <p class="record__also">The other council areas: {", ".join(ALSO)}. Interstate: NSW, QLD, SA and the ACT.</p>
      </div>
      <div class="sheet record__table">
        <table class="ruled">
          <caption class="visually-hidden">Council areas with the most jobs</caption>
          <thead><tr><th scope="col">Council area</th><th scope="col" class="num">Jobs</th></tr></thead>
          <tbody>{council_rows}</tbody>
          <tfoot>
            <tr><th scope="row">{len(ALSO)} other Victorian council areas</th><td class="num">{sum(n for _, n in COUNCILS[TOP:])}</td></tr>
            <tr><th scope="row">Interstate</th><td class="num">{INTERSTATE}</td></tr>
            <tr><th scope="row">Council not recorded</th><td class="num">{UNRECORDED}</td></tr>
            <tr class="ruled__total"><th scope="row">All jobs since 2019</th><td class="num">{TOTALS[-1][1]}</td></tr>
          </tfoot>
        </table>
      </div>
    </div>
  </div>
</section>

<!-- from Hannah's Upwork profile, only the Vietnamese first name changed to Hannah; source copy in 06 - TESTIMONIALS/upwork-reviews.md -->
<section class="qa qa--reviews" id="reviews" aria-labelledby="reviews-h">
  <div class="container">
    <div class="qa__head">
      <h2 id="reviews-h">What do clients say?</h2>
      <p class="lead">Reviews from my Upwork clients. Every job they rated got 5.0. Where a client used my Vietnamese name, it is shown here as Hannah.</p>
    </div>
    <div class="reviews">
      <figure class="sheet review review--lead">
        <p class="review__score">5.0 out of 5</p>
        <blockquote><p>&ldquo;Hannah is really great to work with, has a good focus on detail. She is also happy to challenge items I suggest that may be incorrect. I find that as a good quality in an engineer&rdquo;</p></blockquote>
        <figcaption>Stormwater design for a shed<span>Upwork client, August 2026</span></figcaption>
      </figure>
      <figure class="sheet review">
        <p class="review__score">5.0 out of 5</p>
        <blockquote><p>&ldquo;Fantastic work from Hannah, she is very professional&rdquo;</p></blockquote>
        <figcaption>Verandah design plans<span>Upwork client, April 2026</span></figcaption>
      </figure>
      <figure class="sheet review">
        <p class="review__score">5.0 out of 5</p>
        <blockquote><p>&ldquo;Hannah is the best in the business&rdquo;</p></blockquote>
        <figcaption>Drafting<span>Upwork client, April 2026</span></figcaption>
      </figure>
      <figure class="sheet review">
        <p class="review__score">5.0 out of 5</p>
        <blockquote><p>&ldquo;Number 1 draftsperson&rdquo;</p></blockquote>
        <figcaption>Drafting<span>Upwork client, April 2026</span></figcaption>
      </figure>
    </div>
  </div>
</section>

<section class="qa qa--about" aria-labelledby="about-h">
  <div class="container qa__split">
    <div class="qa__head">
      <h2 id="about-h">Who answers the council RFIs?</h2>
      <p class="lead">Hannah Pham, BEng (Civil), seven years on Australian drainage.</p>
      <dl class="tools">
        <div><dt>Software</dt><dd>Civil 3D, AutoCAD, OSD4, STORM, Insite Water, Revit, Bluebeam, Excel calculation sheets</dd></div>
        <div><dt>Standards</dt><dd>AS/NZS 3500.3:2021, council LPOD and OSD policies, BoM IFD and ARR, DELWP 2019 flood guidelines</dd></div>
        <div><dt>Methods</dt><dd>Rational method, Manning, Hazen-Williams, hydraulic grade line checks, cut and fill by surface comparison</dd></div>
      </dl>
    </div>
    <div class="about__body">
      <ol class="timeline">
        <li><span class="yr">2022 to now</span><span>Freelance drainage design for builders, designers and civil consultancies across Australia</span></li>
        <li><span class="yr">2023 to now</span><span>Drainage and civil engineer, Melbourne civil and structural consultancy</span></li>
        <li><span class="yr">2019 to 2023</span><span>Drainage and civil engineer, Melbourne engineering group</span></li>
        <li><span class="yr">2018</span><span>Structural engineering drafter, Australian housing</span></li>
        <li><span class="yr">2017</span><span>Bachelor of Civil Engineering, Ho Chi Minh City University of Technology</span></li>
      </ol>
    </div>
  </div>
</section>

<section class="close" id="contact" aria-labelledby="contact-h" data-map>
  <canvas class="close__survey" data-survey="close" aria-hidden="true"></canvas>
  <div class="container close__grid">
    <div class="close__head">
      <h2 id="contact-h">What should I send?</h2>
      <p class="lead">Three answers here and I’ll come back with a fixed fee within 24 hours. Trial jobs are welcome.</p>
    </div>
    <div class="close__aside" id="process">
      <p class="close__alt">Rather send the plans straight away?</p>
      <p class="close__mailkey"><a class="btn btn--ink" href="{MAIL}" data-cta="close-email">Email the plans</a> <span class="close__addr">hannah@hannahcivil.com</span></p>
      <p class="close__after">Useful to attach, by form reply or email:</p>
      <ul class="sendlist">
        <li>Architectural plans, PDF or DWG</li>
        <li>Feature and level survey, DWG</li>
        <li>The council’s LPOD report</li>
        <li>The planning permit</li>
      </ul>
      <p class="close__after">Then a preliminary set, council RFIs answered until endorsement, and a construction issue. Based in Ho Chi Minh City (GMT+7): files sent at the end of a Melbourne day are usually worked on overnight. Projects across Australia: most are in Victoria, with others in NSW, QLD, SA and the ACT.</p>
    </div>
    <div class="enquiry entry" id="enquiry-card">
      <form id="enquiry" class="enquiry__form" data-endpoint="{html.escape(FORM_ENDPOINT)}" novalidate>
        <fieldset class="enquiry__set">
          <legend>What’s the job?</legend>
          <div class="picks">{chips("job", JOBS, True)}</div>
        </fieldset>
        <div class="enquiry__row">
          <label class="field"><span>Suburb</span><input name="suburb" autocomplete="address-level2" placeholder="Glenroy" maxlength="80"></label>
          <fieldset class="enquiry__set enquiry__set--inline">
            <legend>When</legend>
            <div class="picks picks--s">{chips("timing", TIMES)}</div>
          </fieldset>
        </div>
        <div class="enquiry__row">
          <label class="field"><span>Your name</span><input name="name" autocomplete="name" required maxlength="80"></label>
          <label class="field"><span>Email</span><input name="email" type="email" autocomplete="email" required maxlength="120" inputmode="email"></label>
        </div>
        <details class="enquiry__more">
          <summary>Add a phone number or a note (optional)</summary>
          <div class="enquiry__row">
            <label class="field"><span>Phone</span><input name="phone" type="tel" autocomplete="tel" maxlength="40"></label>
            <label class="field"><span>Company</span><input name="company" autocomplete="organization" maxlength="100"></label>
          </div>
          <label class="field"><span>Note</span><textarea name="message" rows="3" maxlength="2000" placeholder="Council, number of units, anything the LPOD report asks for"></textarea></label>
        </details>
        <label class="enquiry__hp" aria-hidden="true">Website <input name="website" tabindex="-1" autocomplete="off"></label>
        <div class="enquiry__send">
          <button type="submit" class="btn btn--primary">Send enquiry</button>
          <p class="enquiry__fine">Goes straight to my inbox. No newsletter.</p>
        </div>
        <p class="enquiry__status" role="status" aria-live="polite"></p>
      </form>
      <div class="enquiry__done" hidden tabindex="-1">
        <p class="enquiry__done-h">Got it, thank you.</p>
        <p>Your reference is <b class="num" data-ref></b>. A confirmation is on its way to <b data-mail></b>; reply to it with the plans and survey whenever they’re ready.</p>
        <p>I’ll come back with a fixed fee within 24 hours.</p>
      </div>
    </div>
  </div>
</section>
</main>

<footer class="colophon">
  <div class="container colophon__row">
    <p class="colophon__word">Hannah Civil</p>
    <ul class="colophon__links">
      <li><a href="#work">Work</a></li>
      <li><a href="#services">Services</a></li>
      <li><a href="#numbers">Record</a></li>
      <li><a href="#contact">Contact</a></li>
    </ul>
    <p class="colophon__legal">&copy; <span id="y">2026</span> Hannah Pham. Drawing excerpts are shown for portfolio purposes only and are not for construction. Projects were delivered within engineering teams and certified by the responsible engineers. Client names, title blocks and boundary dimensions have been removed, and computation values are hidden.</p>
  </div>
</footer>

<a class="floatkey" href="#enquiry" data-cta="float" aria-label="Get a fixed fee"><span class="floatkey__long">Get a fixed fee</span><span class="floatkey__short">Fixed fee</span><svg viewBox="0 0 12 12" aria-hidden="true"><path d="M6 1.5v8.6M2.4 6.6 6 10.2l3.6-3.6"/></svg></a>

<dialog class="entry entry--case" id="case" aria-labelledby="case-title">
  <div class="case__bar"><button type="button" class="btn" data-close>Close</button></div>
  <div class="case__scroll" id="case-body" tabindex="-1"></div>
</dialog>

<dialog class="viewer" id="viewer" aria-labelledby="viewer-title">
  <div class="viewer__bar">
    <button type="button" class="btn" data-back aria-label="Back to project">Back<span class="viewer__more">to project</span></button>
    <p class="viewer__title" id="viewer-title"></p>
    <button type="button" class="btn" data-zoom aria-pressed="false">Zoom in</button>
  </div>
  <div class="viewer__pan" tabindex="0" role="region" aria-label="Drawing, scroll to move around"><img id="viewer-img" alt=""></div>
  <div class="viewer__nav" id="viewer-nav">
    <button type="button" class="btn" data-turn="-1" aria-label="Previous drawing">Prev</button>
    <p class="viewer__count num" id="viewer-count" aria-live="polite"></p>
    <button type="button" class="btn" data-turn="1" aria-label="Next drawing">Next</button>
  </div>
</dialog>

<script src="assets/map.js?v={ver("assets/map.js")}" defer></script>
<script src="assets/rain.js?v={ver("assets/rain.js")}" defer></script>
<script src="assets/carpark-data.js?v={ver("assets/carpark-data.js")}" defer></script>
<script src="assets/carpark.js?v={ver("assets/carpark.js")}" defer></script>
<script src="assets/earthworks.js?v={ver("assets/earthworks.js")}" defer></script>
<script src="assets/enquiry.js?v={ver("assets/enquiry.js")}" defer></script>
<script>
(() => {{
  document.getElementById('y').textContent = new Date().getFullYear();
  // the pit card follows the pins and the keys
  const PITS = {pit_data()};
  const order = Object.keys(PITS);
  const pins = document.querySelectorAll('.pin');
  const set = (id) => {{
    const p = PITS[id]; if (!p) return;
    pins.forEach((b) => b.toggleAttribute('aria-current', b.dataset.pit === id));
    for (const [k, v] of [['kind', p.kind], ['size', p.size], ['il', p.il], ['label', p.label], ['cl', p.cl], ['depth', p.depth], ['out', p.outlet]])
      document.getElementById('pit-' + k).textContent = v;
  }};
  pins.forEach((b) => {{ b.addEventListener('click', () => set(b.dataset.pit)); b.addEventListener('pointerenter', () => set(b.dataset.pit)); }});
  document.querySelectorAll('.key[data-step]').forEach((k) => k.addEventListener('click', () => {{
    const cur = document.querySelector('.pin[aria-current]')?.dataset.pit || 'p1';
    set(order[(order.indexOf(cur) + Number(k.dataset.step) + order.length) % order.length]);
  }}));
  // pins land once, in order, when the map is in view
  const hero = document.querySelector('.hero');
  new IntersectionObserver((es, io) => es.forEach((en) => {{ if (en.isIntersecting) {{ hero.classList.add('is-in'); io.disconnect(); }} }})).observe(hero);
  // the quiet corner key: after the hero, until the form or the footer is on screen
  const corner = document.querySelector('.floatkey'), busy = new Set([hero]);
  const watch = new IntersectionObserver((es) => {{ es.forEach((en) => busy[en.isIntersecting ? 'add' : 'delete'](en.target)); corner.classList.toggle('is-on', busy.size === 0); }});
  [hero, document.getElementById('contact'), document.querySelector('.colophon')].forEach((n) => watch.observe(n));
  // filters
  const segs = document.querySelectorAll('.seg button');
  segs.forEach((c) => c.addEventListener('click', () => {{
    segs.forEach((o) => o.setAttribute('aria-pressed', String(o === c)));
    document.querySelectorAll('.work').forEach((w) => {{ w.hidden = !(c.dataset.cat === 'All' || (c.dataset.cat === 'Clear' && 'clear' in w.dataset) || w.dataset.cat === c.dataset.cat); }});
  }}));
  // the project entry, one link per project (#p-id)
  const dlg = document.getElementById('case'), body = document.getElementById('case-body');
  const open = (id) => {{
    const t = document.querySelector(`#p-${{CSS.escape(id)}} template`); if (!t) return;
    body.replaceChildren(t.content.cloneNode(true));
    body.querySelector('.entry__title').id = 'case-title';
    body.querySelectorAll('.entry__fig').forEach((fig) => fig.addEventListener('click', () => fig.classList.toggle('is-zoomed')));
    if (!dlg.open) dlg.showModal();
    body.scrollTop = 0;
    if (location.hash !== '#p-' + id) history.replaceState(null, '', '#p-' + id);
  }};
  document.addEventListener('click', (ev) => {{
    const a = ev.target.closest('[data-open]'); if (!a) return;
    ev.preventDefault(); open(a.dataset.open);
  }});
  dlg.querySelector('[data-close]').addEventListener('click', () => dlg.close());
  dlg.addEventListener('click', (ev) => {{ if (ev.target === dlg) dlg.close(); }});
  dlg.addEventListener('close', () => {{ if (location.hash.startsWith('#p-')) history.replaceState(null, '', '#work'); }});
  // the full drawing opens over the project; the button, Esc and the browser back key all return to it
  const view = document.getElementById('viewer'), pan = view.querySelector('.viewer__pan'), pic = document.getElementById('viewer-img'), zoomKey = view.querySelector('[data-zoom]');
  const zoom = (on, fx = 0.5, fy = 0.5) => {{
    pan.classList.toggle('is-zoomed', on);
    zoomKey.setAttribute('aria-pressed', String(on));
    zoomKey.textContent = on ? 'Zoom out' : 'Zoom in';
    pan.scrollTo(on ? fx * pan.scrollWidth - pan.clientWidth / 2 : 0, on ? fy * pan.scrollHeight - pan.clientHeight / 2 : 0);
  }};
  // the drawings of the open project: Prev and Next, the arrow keys, or a sideways swipe
  let drawings = [], at = 0;
  const show = (i) => {{
    at = (i + drawings.length) % drawings.length;
    const a = drawings[at], label = a.textContent.replace(/^Open the /, '');
    zoom(false);
    pic.src = a.getAttribute('href');
    pic.alt = body.querySelector('.entry__title').textContent + ', ' + label;
    document.getElementById('viewer-title').textContent = label.charAt(0).toUpperCase() + label.slice(1);
    document.getElementById('viewer-count').textContent = (at + 1) + ' of ' + drawings.length;
    document.getElementById('viewer-nav').hidden = drawings.length < 2;
    if (drawings.length > 1) [1, -1].forEach((d) => {{ new Image().src = drawings[(at + d + drawings.length) % drawings.length].getAttribute('href'); }});
  }};
  const turn = (d) => {{ if (drawings.length > 1) show(at + d); }};
  view.querySelectorAll('[data-turn]').forEach((b) => b.addEventListener('click', () => turn(Number(b.dataset.turn))));
  view.addEventListener('keydown', (ev) => {{
    const d = {{ ArrowLeft: -1, ArrowRight: 1 }}[ev.key];
    if (!d || ev.altKey || ev.ctrlKey || ev.metaKey || ev.shiftKey) return;
    ev.preventDefault();
    if (pan.classList.contains('is-zoomed')) pan.scrollBy(d * 160, 0); else turn(d);
  }});
  // fitted: no scroll gesture, so a swipe never goes back a page; pinched: free to move around
  if (window.visualViewport) visualViewport.addEventListener('resize', () => pan.classList.toggle('is-pinched', visualViewport.scale > 1.01));
  let from = null;
  pan.addEventListener('touchstart', (ev) => {{ from = ev.touches.length === 1 && !pan.classList.contains('is-zoomed') && !(window.visualViewport && visualViewport.scale > 1.01) ? [ev.touches[0].clientX, ev.touches[0].clientY] : null; }}, {{ passive: true }});
  pan.addEventListener('touchend', (ev) => {{
    if (!from) return;
    const dx = ev.changedTouches[0].clientX - from[0], dy = ev.changedTouches[0].clientY - from[1]; from = null;
    if (Math.abs(dx) > 50 && Math.abs(dx) > 1.5 * Math.abs(dy)) turn(dx < 0 ? 1 : -1);
    // a tap right after a swipe gets no click event in Chrome, so taps on the fitted drawing are read here
    else if (ev.target === pic && ev.cancelable && Math.hypot(dx, dy) < 10) {{ ev.preventDefault(); zoomAt(ev.changedTouches[0]); }}
  }});
  // a locked drawing: the padlock swaps for the contact card, one open at a time
  body.addEventListener('click', (ev) => {{
    const key = ev.target.closest('[data-lock]');
    body.querySelectorAll('.lock').forEach((l) => {{
      if (!key && l.contains(ev.target)) return;
      const k = l.querySelector('[data-lock]'), on = k === key;
      k.hidden = on; k.setAttribute('aria-expanded', String(on)); l.querySelector('.lock__card').hidden = !on; l.classList.toggle('is-open', on);
      if (on) l.querySelector('.lock__card a').focus({{ preventScroll: true }});
    }});
  }});
  body.addEventListener('click', (ev) => {{
    const a = ev.target.closest('[data-view], [data-full]'); if (!a || ev.ctrlKey || ev.metaKey || ev.shiftKey) return;
    ev.preventDefault();
    drawings = [...body.querySelectorAll('[data-view]')];
    view.showModal(); show(a.dataset.full ? Number(a.dataset.full) : drawings.indexOf(a));
    history.pushState({{ view: true }}, '');
  }});
  view.querySelector('[data-back]').addEventListener('click', () => view.close());
  zoomKey.addEventListener('click', () => zoom(!pan.classList.contains('is-zoomed')));
  const zoomAt = (pt) => {{ const r = pic.getBoundingClientRect(); zoom(!pan.classList.contains('is-zoomed'), (pt.clientX - r.left) / r.width, (pt.clientY - r.top) / r.height); }};
  pic.addEventListener('click', zoomAt);
  view.addEventListener('close', () => {{ pic.removeAttribute('src'); if (history.state && history.state.view) history.back(); }});
  addEventListener('popstate', () => {{ if (view.open) view.close(); }});
  if (location.hash.startsWith('#p-')) open(location.hash.slice(3));
}})();
</script>
</body>
</html>
'''
(ROOT / "index.html").write_text(page, encoding="utf-8")

# cache-bust the stylesheet imports so a browser never mixes an old tokens.css with a new page
import re
css_path = ROOT / "site.css"
css = css_path.read_text(encoding="utf-8")
for name in ("tokens.css", "base.css"):
    css = re.sub(r'@import url\("\./' + re.escape(name) + r'(\?v=[0-9a-f]+)?"\);', f'@import url("./{name}?v={ver(name)}");', css)
css_path.write_text(css, encoding="utf-8")
print("index.html", len(page))
