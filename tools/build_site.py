import json, html, sys
from pathlib import Path
from PIL import Image

ROOT = Path(r"C:\Users\ADMIN\hermes-work\hannahcivilengineering.github.io")
P = json.load(open(ROOT / "tools" / "projects.json", encoding="utf-8"))
e = lambda s: html.escape(s, quote=True)

def size(name):
    return Image.open(ROOT / "assets" / "work" / name).size

# split "Place · Council" into two facts (gate 63: no middle-dot meta strings)
for p in P:
    place, council = [s.strip() for s in p["loc"].split("·")]
    p["place"], p["council"] = place, council
    p["scope"] = [s.replace("–", " to ").replace("—", ", ") for s in p["scope"]]
    for k in ("title", "blurb", "place", "council"): p[k] = p[k].replace("'", "’")
    p["scope"] = [s.replace("'", "’") for s in p["scope"]]

byid = {p["id"]: p for p in P}

# hero index: six lead projects with one outcome fact each (facts already in each project's scope)
LEAD = [
    ("4u-osd-endorsed", "4 units", "Drainage and OSD", "Endorsed for construction"),
    ("townhouses-32u-raingarden", "32 townhouses", "WSUD plan", "Raingardens and tanks"),
    ("warehouse-15-outfall", "15 warehouses", "Drainage and outfall", "Estate-wide pit schedule"),
    ("childcare", "Childcare centre", "OSD in 750 mm pipes", "<span class=\"num\">12.41</span> m³ against <span class=\"num\">12.35</span> m³"),
    ("fia-report", "2 dwellings, LSIO", "Flood Impact Assessment", "<span class=\"num\">640</span> mm above the 1% AEP level"),
    ("pump-pit-dual", "6 units", "OSD with dual pumps", "<span class=\"num\">10.33</span> m³ in the pump chamber"),
]

def hero_rows():
    out = []
    for i, (pid, what, scope, fact) in enumerate(LEAD):
        p = byid[pid]
        w, h = size(pid + "_th.jpg")
        out.append(f'''<tr data-preview="assets/work/{pid}_th.jpg" data-w="{w}" data-h="{h}" data-alt="{e(p['title'])}">
          <th scope="row"><a href="#p-{pid}" data-open="{pid}">{e(what)}</a></th>
          <td>{e(p['place'])}</td>
          <td>{e(scope)}</td>
          <td class="fact">{fact}</td>
        </tr>''')
    return "\n".join(out)

def cards():
    out = []
    for p in P:
        w, h = size(p["id"] + "_th.jpg")
        W, H = size(p["id"] + ".jpg")
        scope = "".join(f"<li>{e(s)}</li>" for s in p["scope"])
        tags = ", ".join(p["tags"])
        out.append(f'''<li class="work" id="p-{p['id']}" data-cat="{e(p['cat'])}">
        <a class="work__link" href="#p-{p['id']}" data-open="{p['id']}">
          <span class="work__pic"><img src="assets/work/{p['id']}_th.jpg" width="{w}" height="{h}" loading="lazy" alt=""></span>
          <span class="work__text"><h3 class="work__title">{e(p["title"])}</h3>
          <span class="work__where">{e(p['place'])}, {e(p['council'])}</span></span>
          <span class="work__tags">{e(", ".join(p["tags"]))}</span>
        </a>
        <template>
          <figure class="case__fig"><img src="assets/work/{p['id']}.jpg" width="{W}" height="{H}" alt="{e(p['title'])}, drawing excerpt"></figure>
          <div class="case__text">
            <p class="case__where">{e(p['place'])}, {e(p['council'])}</p>
            <h3 class="case__title">{e(p['title'])}</h3>
            <p>{e(p['blurb'])}</p>
            <ul class="case__scope">{scope}</ul>
            <p class="case__tags">{e(tags)}</p>
            <p class="case__more"><a href="assets/work/{p['id']}.jpg">Open the full drawing</a></p>
          </div>
        </template>
      </li>''')
    return "\n".join(out)

YEARS = [(2019, 8), (2020, 12), (2021, 29), (2022, 155), (2023, 125), (2024, 56), (2025, 58), (2026, 138)]
COUNCILS = [("Merri-bek", 42), ("Moonee Valley", 38), ("Darebin", 22), ("Hobsons Bay", 22), ("Manningham", 18), ("Hume", 17), ("Boroondara", 16), ("Maribyrnong", 14)]
ALSO = ["Kingston", "Mornington Peninsula", "Glen Eira", "Latrobe", "Greater Geelong", "Brimbank", "Frankston", "Banyule", "Bayside", "Yarra Ranges", "Knox", "Monash", "Stonnington", "Greater Dandenong", "Yarra", "Wyndham", "Whittlesea", "Casey", "Surf Coast", "Whitehorse", "Melton", "Maroondah", "Mitchell", "Port Phillip", "Nillumbik", "Melbourne", "Cardinia", "Mount Alexander", "Loddon", "Mansfield", "Ballarat"]

def chart():
    W, H, L, R, T, B = 1000, 380, 56, 24, 44, 52
    mx = 160
    xs = [L + i * (W - L - R) / (len(YEARS) - 1) for i in range(len(YEARS))]
    ys = [T + (1 - n / mx) * (H - T - B) for _, n in YEARS]
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
    grid = "".join(f'<line class="chart__grid" x1="{L}" x2="{W-R}" y1="{T + (1 - v/mx)*(H-T-B):.1f}" y2="{T + (1 - v/mx)*(H-T-B):.1f}"/><text class="chart__axis" x="{L-10}" y="{T + (1 - v/mx)*(H-T-B)+4:.1f}" text-anchor="end">{v}</text>' for v in (0, 50, 100, 150))
    marks = "".join(f'<circle class="chart__pt" cx="{x:.1f}" cy="{y:.1f}" r="4"/><text class="chart__val" x="{x:.1f}" y="{y-12:.1f}" text-anchor="middle">{n}</text><text class="chart__axis" x="{x:.1f}" y="{H-16}" text-anchor="middle">{yr}</text>' for (yr, n), x, y in zip(YEARS, xs, ys))
    return f'''<svg class="chart" viewBox="0 0 {W} {H}" role="img" aria-label="Chart: jobs opened per year, 2019 to 2026, rising from 8 to a peak of 155 in 2022 and 138 in 2026">
      {grid}<polyline class="chart__series" points="{pts}"/>{marks}</svg>'''

def council_rows():
    return "\n".join(f'<tr><th scope="row">{c}</th><td class="num">{n}</td></tr>' for c, n in COUNCILS)

year_rows = "".join(f"<tr><th scope=\"row\">{y}</th><td>{n}</td></tr>" for y, n in YEARS)

first = byid[LEAD[0][0]]
fw, fh = size(LEAD[0][0] + "_th.jpg")
case = byid["townhouses-32u-raingarden"]
cw, ch = size("townhouses-32u-raingarden.jpg")

page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hannah Pham, stormwater and civil drainage design in Victoria</title>
<meta name="description" content="Civil drainage engineer preparing council-ready stormwater plans, OSD, WSUD, soakage and flood impact reports for Victorian developments.">
<meta property="og:title" content="Hannah Pham, stormwater and civil drainage design">
<meta property="og:description" content="580+ jobs since 2019 across 35+ Victorian council areas: drainage plans, OSD, WSUD, flood reports, roof drainage.">
<meta property="og:image" content="assets/work/townhouses-32u-raingarden.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@500;600&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="site.css">
<script>document.documentElement.classList.add('js');</script>
</head>
<body id="top">
<a class="skip" href="#main">Skip to content</a>

<header class="slab">
  <div class="container slab__row">
    <a class="wordmark" href="#top" aria-label="Hannah Pham, home">Hannah Pham<span>civil drainage engineer</span></a>
    <nav aria-label="Main">
      <ul class="slab__links">
        <li><a href="#work">Work</a></li>
        <li><a href="#services">Services</a></li>
        <li><a href="#numbers">Record</a></li>
        <li><a href="#contact">Contact</a></li>
      </ul>
    </nav>
    <a class="btn btn--primary slab__act" href="mailto:hannah.civil.engineering@gmail.com?subject=Civil%20drainage%20enquiry">Email Hannah</a>
  </div>
</header>

<main id="main">
<section class="hero">
  <div class="container hero__grid">
    <h1 class="hero__head">Stormwater drainage for 35 Victorian councils.</h1>
    <div class="hero__side">
      <p class="lead">Drainage plans, OSD, WSUD and flood reports for builders, architects and engineers.</p>
      <p class="hero__acts">
        <a class="btn btn--primary" href="mailto:hannah.civil.engineering@gmail.com?subject=Civil%20drainage%20enquiry">Send your plans</a>
        <a class="textlink" href="#work">See all eighteen projects</a>
      </p>
    </div>
    <div class="sheet hero__sheet">
      <table class="lead-index">
        <caption class="visually-hidden">Six recent projects with their council area, scope and one outcome</caption>
        <thead><tr><th scope="col">Project</th><th scope="col">Where</th><th scope="col">Scope</th><th scope="col">Outcome</th></tr></thead>
        <tbody>
        {hero_rows()}
        </tbody>
      </table>
      <figure class="hero__preview">
        <span class="hero__frame"><img id="preview" src="assets/work/{LEAD[0][0]}_th.jpg" width="{fw}" height="{fh}" alt="{e(first['title'])}, drawing excerpt" fetchpriority="high"></span>
        <figcaption id="preview-cap">{e(first['place'])}, {e(first['council'])}</figcaption>
      </figure>
    </div>
  </div>
</section>

<section class="opened" aria-labelledby="opened-h">
  <div class="container">
    <div class="split-head">
      <h2 id="opened-h">Thirty-two townhouses, one WSUD plan.</h2>
      <p class="lead">Every roof and paved area on a 4,941 m² Hobsons Bay site, sent to a raingarden, a tank or permeable paving for the STORM assessment.</p>
    </div>
    <figure class="drawing">
      <a href="#p-townhouses-32u-raingarden" data-open="townhouses-32u-raingarden"><img src="assets/work/townhouses-32u-raingarden.jpg" width="{cw}" height="{ch}" loading="lazy" alt="WSUD site delineation for 32 townhouses: roof catchments, raingardens, tanks and permeable paving"></a>
    </figure>
    <dl class="facts">
      <div><dt>Roof to raingardens</dt><dd><span class="num">1,145.5</span> m², townhouses 1 to 16</dd></div>
      <div><dt>Roof to rainwater tanks</dt><dd><span class="num">1,317.5</span> m², townhouses 17 to 32</dd></div>
      <div><dt>Pervious and permeable paving</dt><dd><span class="num">1,430</span> m²</dd></div>
    </dl>
  </div>
</section>

<section class="record" id="numbers" aria-labelledby="record-h">
  <div class="container">
    <div class="split-head">
      <h2 id="record-h">580 jobs since 2019.</h2>
      <p class="lead">Counted from my own job folders: 35+ Victorian council areas, plus NSW and QLD, and 100+ council RFIs answered.</p>
    </div>
    <div class="record__grid">
      <figure class="sheet record__chart">
        {chart()}
        <figcaption>Jobs opened each year. The 2022 peak and the 2026 climb are the two busiest stretches.</figcaption>
      </figure>
      <div class="sheet record__table">
        <table>
          <caption class="visually-hidden">Council areas with the most jobs</caption>
          <thead><tr><th scope="col">Council area</th><th scope="col" class="num">Jobs</th></tr></thead>
          <tbody>{council_rows()}</tbody>
        </table>
      </div>
    </div>
    <p class="record__also">Also in {", ".join(ALSO)}, and interstate in NSW and QLD.</p>
  </div>
</section>

<section class="worklist" id="work" aria-labelledby="work-h">
  <div class="container">
    <div class="worklist__head">
      <h2 id="work-h">Eighteen projects, cropped from issued sets.</h2>
      <div class="filters" role="group" aria-label="Filter projects">
        <button type="button" class="chip" aria-pressed="true" data-cat="All">All</button>
        <button type="button" class="chip" aria-pressed="false" data-cat="Multi-unit">Multi-unit</button>
        <button type="button" class="chip" aria-pressed="false" data-cat="Commercial &amp; Industrial">Commercial and industrial</button>
        <button type="button" class="chip" aria-pressed="false" data-cat="Specialist">Specialist</button>
        <button type="button" class="chip" aria-pressed="false" data-cat="Reports">Reports</button>
      </div>
    </div>
    <ul class="works">
{cards()}
    </ul>
    <p class="note">Title blocks, client names and street numbers are removed. Each project opens with its scope and a full-size drawing.</p>
  </div>
</section>

<section class="when band-2" id="services" aria-labelledby="when-h">
  <div class="container when__grid">
    <h2 id="when-h">When council asks for drainage.</h2>
    <dl class="when__rows">
      <div><dt>The permit asks for an engineered drainage plan</dt><dd>Layout, pit schedule, long-sections and computations to AS/NZS 3500.3.</dd></div>
      <div><dt>Two or more dwellings on the lot</dt><dd>OSD by OSD4 or the council’s method, in tanks, pipes, pits or a pump-out.</dd></div>
      <div><dt>No piped point of discharge</dt><dd>A soakage pit or dispersion trench sized to the site.</dd></div>
      <div><dt>The lot is in a flood overlay</dt><dd>A Flood Impact Assessment for the Melbourne Water referral.</dd></div>
      <div><dt>Council wants a WSUD response</dt><dd>A STORM report with raingardens, tanks and treatment.</dd></div>
      <div><dt>Roofs, crossovers and carparks</dt><dd>Box gutters, charged pipes, levels, kerbs, permeable paving and a clean civil base drawing.</dd></div>
    </dl>
  </div>
</section>

<section class="about" aria-labelledby="about-h">
  <div class="container about__grid">
    <div>
      <h2 id="about-h">Seven years on Australian drainage.</h2>
      <ol class="timeline">
        <li><span class="yr">2022 to now</span><span>Freelance drainage design for Victorian builders, designers and civil consultancies</span></li>
        <li><span class="yr">2023 to now</span><span>Drainage and civil engineer, Melbourne civil and structural consultancy</span></li>
        <li><span class="yr">2019 to 2023</span><span>Drainage and civil engineer, Melbourne engineering group</span></li>
        <li><span class="yr">2018</span><span>Structural engineering drafter, Australian housing</span></li>
        <li><span class="yr">2017</span><span>Bachelor of Civil Engineering, Ho Chi Minh City University of Technology</span></li>
      </ol>
    </div>
    <dl class="tools">
      <div><dt>Software</dt><dd>AutoCAD, Civil 3D, OSD4, STORM, Insite Water, Revit, Bluebeam and Excel calculation sheets.</dd></div>
      <div><dt>Standards</dt><dd>AS/NZS 3500.3:2021, council LPOD and OSD policies, BoM IFD and ARR, DELWP 2019 flood guidelines, WSUD Engineering Procedures.</dd></div>
      <div><dt>Methods</dt><dd>Rational method, Manning, Hazen-Williams and hydraulic grade line checks.</dd></div>
    </dl>
  </div>
</section>

<section class="close band-ink" id="contact" aria-labelledby="contact-h">
  <div class="container close__grid">
    <div>
      <h2 id="contact-h">Plans tonight, a fixed fee within 24 hours.</h2>
      <p class="lead">Fee and turnaround confirmed by email. Trial jobs are welcome.</p>
      <p class="close__mail"><a href="mailto:hannah.civil.engineering@gmail.com?subject=Civil%20drainage%20enquiry">hannah.civil.engineering@gmail.com</a></p>
    </div>
    <div id="process">
      <h3>What to send</h3>
      <ul class="sendlist">
        <li>Architectural plans, PDF or DWG</li>
        <li>Feature and level survey, DWG</li>
        <li>The council’s LPOD report</li>
        <li>The planning permit</li>
      </ul>
      <p class="close__after">Then a preliminary set, council RFIs answered until endorsement, and a construction issue. Based in Ho Chi Minh City (GMT+7): files sent at the end of a Melbourne day are usually worked on overnight. Metro and regional Victoria; NSW and QLD on request.</p>
    </div>
  </div>
</section>
</main>

<footer class="mast">
  <div class="container">
    <p class="mast__word">Hannah Pham</p>
    <ul class="mast__links">
      <li><a href="#work">Work</a></li>
      <li><a href="#services">Services</a></li>
      <li><a href="#numbers">Record</a></li>
      <li><a href="#contact">Contact</a></li>
    </ul>
    <p class="mast__legal">&copy; <span id="y">2026</span> Hannah Pham. Drawing excerpts are shown for portfolio purposes only and are not for construction. Projects were delivered within engineering teams and certified by the responsible engineers. Client names and title blocks have been removed.</p>
  </div>
</footer>

<dialog class="case" id="case" aria-labelledby="case-title">
  <div class="case__bar"><button type="button" class="btn btn--quiet" data-close>Close</button></div>
  <div class="case__body" id="case-body"></div>
</dialog>

<script>
(() => {{
  const y = document.getElementById('y'); y.textContent = new Date().getFullYear();
  // hero preview follows the row in hover or focus
  const prev = document.getElementById('preview'), cap = document.getElementById('preview-cap');
  document.querySelectorAll('.lead-index tbody tr').forEach((tr) => {{
    const show = () => {{
      document.querySelectorAll('.lead-index tbody tr').forEach((r) => r.removeAttribute('aria-current'));
      tr.setAttribute('aria-current', 'true');
      prev.src = tr.dataset.preview; prev.width = +tr.dataset.w; prev.height = +tr.dataset.h; prev.alt = tr.dataset.alt + ', drawing excerpt';
      cap.textContent = tr.children[1].textContent;
    }};
    tr.addEventListener('pointerenter', show); tr.addEventListener('focusin', show);
  }});
  document.querySelector('.lead-index tbody tr').setAttribute('aria-current', 'true');
  // filters
  const chips = document.querySelectorAll('.chip');
  chips.forEach((c) => c.addEventListener('click', () => {{
    chips.forEach((o) => o.setAttribute('aria-pressed', String(o === c)));
    document.querySelectorAll('.work').forEach((w) => {{ w.hidden = !(c.dataset.cat === 'All' || w.dataset.cat === c.dataset.cat); }});
  }}));
  // project dialog with a link per project (#p-id)
  const dlg = document.getElementById('case'), body = document.getElementById('case-body');
  const open = (id) => {{
    const t = document.querySelector(`#p-${{CSS.escape(id)}} template`); if (!t) return;
    body.replaceChildren(t.content.cloneNode(true));
    body.querySelector('.case__title').id = 'case-title';
    const fig = body.querySelector('.case__fig');
    fig.addEventListener('click', () => fig.classList.toggle('is-zoomed'));
    if (!dlg.open) dlg.showModal();
    if (location.hash !== '#p-' + id) history.replaceState(null, '', '#p-' + id);
  }};
  document.addEventListener('click', (ev) => {{
    const a = ev.target.closest('[data-open]'); if (!a) return;
    ev.preventDefault(); open(a.dataset.open);
  }});
  dlg.querySelector('[data-close]').addEventListener('click', () => dlg.close());
  dlg.addEventListener('click', (ev) => {{ if (ev.target === dlg) dlg.close(); }});
  dlg.addEventListener('close', () => {{ if (location.hash.startsWith('#p-')) history.replaceState(null, '', '#work'); }});
  if (location.hash.startsWith('#p-')) open(location.hash.slice(3));
}})();
</script>
</body>
</html>
'''
(ROOT / "index.html").write_text(page, encoding="utf-8")
print("index.html", len(page))
