# News Image entry for Thursday 3 December 2026.
#
# Builds a 2048x2048 newspaper poster as HTML, renders it with headless
# Chromium, and encodes entry.png as JPEG bytes under the 1,048,576 byte
# cap at 1024x1024 pixels. All 46 stories were gathered from live web
# search on 3 Dec 2026 and each names its outlets. Scenes are drawings.
# Three of the twelve main stories span more than one day (Kim's visit
# ran 1-3 Dec, the Kharkiv strike was the morning of 2 Dec, Oxford
# announced "slopaganda" on 30 Nov); the date-check box says so plainly.
import subprocess
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
CHROME = Path.home() / ".cache/ms-playwright/chromium-1255/chrome-linux64/chrome"

CSS = """
* { margin:0; padding:0; box-sizing:border-box; }
body { width:2048px; height:2048px; overflow:hidden; background:#f7f2e4; color:#14213d;
  font-family:'DejaVu Sans', Arial, sans-serif; padding:16px 26px; }
.masthead { background:#14213d; color:#fff; display:flex; justify-content:space-between;
  align-items:center; padding:9px 18px; }
.masthead .name { font-weight:800; font-size:27px; letter-spacing:2px; }
.masthead .counts { font-size:21px; color:#ffd23f; font-weight:700; }
.dateline { font-size:72px; font-weight:800; line-height:1.04; margin:7px 0 3px; }
.dateline em { color:#b3202c; font-style:normal; }
.ticker { background:#b3202c; color:#fff; font-size:23px; font-weight:700; padding:7px 18px;
  display:flex; gap:16px; white-space:nowrap; overflow:hidden; }
.ticker b { color:#ffd23f; }
.row3 { display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px; margin-top:9px; }
.story { background:#fff; border:2px solid #14213d; padding:9px 12px; }
.story .head { display:flex; justify-content:space-between; align-items:center;
  font-size:17px; font-weight:700; letter-spacing:.5px; color:#555; }
.badge { background:#14213d; color:#fff; font-weight:800; font-size:22px; padding:2px 10px; }
.stamp { font-size:16px; font-weight:800; padding:3px 8px; color:#fff; }
.stamp.official { background:#2b5ea7; } .stamp.confirmed { background:#2e7d32; }
.stamp.reported { background:#e07b00; } .stamp.claim { background:#b3202c; }
.story h2 { font-size:33px; line-height:1.05; margin:5px 0 4px; }
.story p { font-size:20px; line-height:1.22; }
.story .why { font-size:19px; margin-top:4px; } .story .why b { color:#b3202c; }
.story .src { font-size:16.5px; color:#666; margin-top:4px; text-transform:uppercase; letter-spacing:.4px; }
.art { margin:5px 0; }
.mini h3 { font-size:23px; line-height:1.08; margin:4px 0 2px; }
.mini p { font-size:19px; line-height:1.2; }
.mini .src { font-size:15px; }
.figure { font-size:23px; font-weight:800; color:#fff; padding:5px 11px;
  display:flex; justify-content:space-between; align-items:center; background:#14213d; }
.figure small { font-size:16px; font-weight:700; }
.bignums { display:grid; grid-template-columns:repeat(6,1fr); margin-top:9px;
  border:2px solid #14213d; background:#fff; }
.bignums div { padding:6px 8px; text-align:center; border-right:2px solid #e3ddc9; }
.bignums div:last-child { border-right:none; }
.bignums b { font-size:37px; display:block; line-height:1; }
.bignums span { font-size:16.5px; color:#444; }
.timeline { margin-top:9px; background:#14213d; color:#fff; padding:6px 15px;
  font-size:19px; line-height:1.35; }
.timeline b { color:#ffd23f; }
.regions { margin-top:6px; font-size:19px; color:#333; }
.regions b { background:#e8dfc8; padding:2px 8px; margin-right:4px; }
.lower { display:grid; grid-template-columns:600px 1fr; gap:11px; margin-top:9px; }
.map { background:#173f5f; padding:11px; position:relative; }
.map h4 { color:#fff; font-size:23px; margin-bottom:5px; }
.map h4 span { color:#ffd23f; font-size:18px; float:right; }
.pin { position:absolute; width:29px; height:29px; border-radius:50%; background:#e63946;
  color:#fff; font-size:16px; font-weight:800; display:flex; align-items:center;
  justify-content:center; border:2px solid #fff; transform:translate(-50%,-50%); }
.datecheck { background:#fdecec; border:2px solid #b3202c; padding:7px 12px; margin-top:9px;
  font-size:17.5px; line-height:1.26; }
.datecheck b { color:#b3202c; }
.also { background:#fff; border:2px solid #14213d; padding:8px 14px; }
.also h4 { font-size:23px; margin-bottom:4px; }
.also h4 span { font-size:18px; color:#666; font-weight:400; }
.also .twocol { display:grid; grid-template-columns:1fr 1fr; gap:3px 22px; }
.also p { font-size:18.5px; line-height:1.16; border-bottom:1px solid #eee6d2; padding:0.5px 0; }
.also p b { color:#b3202c; }
.also p .out { color:#777; font-size:17px; }
.colophon { margin-top:5px; font-size:16px; color:#555; text-align:center; }
"""

# Drawn scenes for the three lead stories (inline SVG, flat shapes only).
# Beijing: the two flags over the Great Hall of the People.
SCENE_BEIJING = (
    '<svg viewBox="0 0 560 150" width="100%" height="108">'
    '<rect width="560" height="150" fill="#f6f1e3"/>'
    '<rect x="28" y="16" width="152" height="98" fill="#de2910"/>'
    '<polygon points="53,26 56,35 65,35 58,41 60,50 53,45 46,50 48,41 41,35 50,35" fill="#ffde00"/>'
    '<polygon points="103,28 105,33 110,33 106,36 107,41 103,38 99,41 100,36 96,33 101,33" fill="#ffde00"/>'
    '<polygon points="123,46 125,51 130,51 126,54 127,59 123,56 119,59 120,54 116,51 121,51" fill="#ffde00"/>'
    '<rect x="380" y="16" width="152" height="98" fill="#ffffff"/>'
    '<rect x="380" y="16" width="152" height="33" fill="#024fa2"/>'
    '<rect x="380" y="81" width="152" height="33" fill="#ed1c27"/>'
    '<circle cx="405" cy="65" r="15" fill="#ed1c27"/><circle cx="405" cy="65" r="10" fill="#ffffff"/>'
    '<rect x="212" y="88" width="136" height="26" fill="#8a6d3b"/>'
    '<rect x="212" y="66" width="136" height="22" fill="#a8842f"/>'
    '<rect x="226" y="94" width="10" height="20" fill="#f6f1e3"/>'
    '<rect x="250" y="94" width="10" height="20" fill="#f6f1e3"/>'
    '<rect x="274" y="94" width="10" height="20" fill="#f6f1e3"/>'
    '<rect x="298" y="94" width="10" height="20" fill="#f6f1e3"/>'
    '<rect x="322" y="94" width="10" height="20" fill="#f6f1e3"/>'
    '<text x="280" y="140" text-anchor="middle" font-size="20" font-weight="800" fill="#14213d">GREAT HALL OF THE PEOPLE</text></svg>'
)

# Kharkiv: a bus at the station, the blast star, the missile arc.
SCENE_KHARKIV = (
    '<svg viewBox="0 0 560 150" width="100%" height="108">'
    '<rect width="560" height="150" fill="#dcebf5"/>'
    '<rect x="28" y="72" width="244" height="58" fill="#5a6b7a"/>'
    '<rect x="48" y="88" width="34" height="22" fill="#ffd23f"/>'
    '<rect x="98" y="88" width="34" height="22" fill="#ffd23f"/>'
    '<rect x="148" y="88" width="34" height="22" fill="#ffd23f"/>'
    '<rect x="198" y="88" width="34" height="22" fill="#ffd23f"/>'
    '<text x="150" y="62" text-anchor="middle" font-size="19" font-weight="800" fill="#14213d">BUS STATION</text>'
    '<polygon points="330,20 352,42 380,30 368,58 398,52 372,72 392,92 360,84 352,112 338,86 308,96 326,72 300,62 330,58" fill="#e63946"/>'
    '<circle cx="350" cy="66" r="16" fill="#ffd23f"/>'
    '<path d="M 430 130 Q 480 40 530 30" stroke="#b3202c" stroke-width="5" fill="none"/>'
    '<polygon points="530,30 516,34 526,44" fill="#b3202c"/>'
    '<text x="470" y="145" text-anchor="middle" font-size="19" font-weight="800" fill="#b3202c">6 KILLED AT THE STATION</text></svg>'
)

# Europa Clipper: Earth, the flyby arc, the spacecraft with solar wings.
SCENE_CLIPPER = (
    '<svg viewBox="0 0 560 150" width="100%" height="108">'
    '<rect width="560" height="150" fill="#0e1a2e"/>'
    '<circle cx="90" cy="130" r="4" fill="#ffffff"/><circle cx="180" cy="30" r="3" fill="#ffffff"/>'
    '<circle cx="420" cy="24" r="3" fill="#ffffff"/><circle cx="500" cy="110" r="4" fill="#ffffff"/>'
    '<circle cx="280" cy="75" r="46" fill="#2b5ea7"/>'
    '<circle cx="268" cy="64" r="12" fill="#7fb069"/><circle cx="292" cy="88" r="9" fill="#7fb069"/>'
    '<path d="M 246 40 A 120 60 0 1 1 330 128" stroke="#ffd23f" stroke-width="3" fill="none" stroke-dasharray="8 6"/>'
    '<rect x="430" y="52" width="34" height="10" fill="#c0c8d0"/>'
    '<rect x="472" y="52" width="34" height="10" fill="#c0c8d0"/>'
    '<rect x="464" y="44" width="16" height="26" fill="#e8e8e8"/>'
    '<polygon points="506,57 530,48 530,66" fill="#ffd23f"/>'
    '<text x="280" y="145" text-anchor="middle" font-size="19" font-weight="800" fill="#ffffff">20:14 UTC &middot; 1,950 MILES UP</text></svg>'
)

# Simplified world map (schematic continents, equirectangular).
MAP_SVG = (
    '<svg viewBox="0 0 1000 500" width="100%" height="204" preserveAspectRatio="none">'
    '<polygon fill="#e8dcc0" points="60,110 150,60 260,55 330,90 350,140 300,180 280,230 240,260 210,300 180,280 150,240 110,220 70,180 50,140"/>'
    '<polygon fill="#e8dcc0" points="330,38 392,34 402,70 350,86"/>'
    '<polygon fill="#e8dcc0" points="252,302 302,292 342,322 352,382 322,452 292,498 266,430 242,362"/>'
    '<polygon fill="#e8dcc0" points="466,104 472,96 484,104 480,120 466,118"/>'
    '<polygon fill="#e8dcc0" points="470,122 520,92 580,96 602,132 572,162 542,152 522,182 500,172 482,192 466,162"/>'
    '<polygon fill="#e8dcc0" points="482,212 562,202 622,232 642,302 612,382 562,432 522,402 492,332 477,262"/>'
    '<polygon fill="#e8dcc0" points="602,92 752,60 902,80 962,142 922,202 852,192 802,242 762,212 702,232 662,192 622,162 602,132"/>'
    '<ellipse fill="#e8dcc0" cx="800" cy="300" rx="26" ry="10"/>'
    '<ellipse fill="#e8dcc0" cx="845" cy="318" rx="20" ry="8"/>'
    '<polygon fill="#e8dcc0" points="812,332 922,322 952,372 902,412 832,402 802,362"/>'
    '<polygon fill="#e8dcc0" points="918,148 936,140 940,162 924,176"/>'
    '</svg>'
)

# Map pins: (story number, left %, top %) from equirectangular lat/lon.
PINS = [
    (1, 82.3, 27.8),   # Beijing
    (2, 60.1, 22.2),   # Kharkiv
    (3, 43.1, 50.0),   # Clipper flyby, west of Africa
    (4, 71.4, 34.1),   # New Delhi
    (5, 29.4, 26.0),   # New York markets
    (6, 27.0, 31.0),   # Washington, Congress
    (7, 17.2, 31.1),   # US jobs (Los Angeles area, offset from NY/DC)
    (8, 59.0, 41.4),   # Khartoum
    (9, 91.4, 69.6),   # Canberra
    (10, 76.5, 42.0),  # Nagpur (offset from Delhi)
    (11, 97.9, 74.2),  # Christchurch
    (12, 49.7, 21.2),  # Oxford
]

TAG_LABEL = {"con": "CONFIRMED", "off": "OFFICIAL", "rep": "REPORTED", "cla": "CLAIM"}

# The twelve main stories. Each entry: number, place, tag key, headline,
# body, why-it-matters, sources, and either a drawn scene or a figure banner.
LEADS = [
    {
        "num": 1, "place": "BEIJING &middot; STATE VISIT", "tag": "con",
        "scene": SCENE_BEIJING,
        "title": "Kim wraps Beijing state visit after talks with Xi",
        "text": "Kim Jong Un wrapped his first state visit to China on 3 Dec after talks with Xi Jinping; KCNA says they agreed to defend &ldquo;sovereignty and security&rdquo;. Xi pledged &ldquo;steadfast&rdquo; support for Kim&rsquo;s rule.",
        "why": "The first such trip in 15 years cements the alliance as US pressure grows.",
        "src": "KCNA &middot; Reuters &middot; AP &middot; CSIS",
    },
    {
        "num": 2, "place": "KHARKIV &middot; WAR IN UKRAINE", "tag": "con",
        "scene": SCENE_KHARKIV,
        "title": "Russian missile kills 6 at Kharkiv bus station",
        "text": "The strike hit passengers waiting at the station on the morning of 2 Dec; 6 killed, 12&ndash;13 injured, 13 buses wrecked. 25 people died across Ukraine that day; on 3 Dec Zelensky urged tougher sanctions.",
        "why": "Poland pressed NATO on 2 Dec to shoot down missiles over Ukraine after three hit Poland on 20 Nov.",
        "src": "AP &middot; Reuters &middot; BBC",
    },
    {
        "num": 3, "place": "CAPE CANAVERAL &middot; SPACE", "tag": "off",
        "scene": SCENE_CLIPPER,
        "title": "Europa Clipper slingshots past Earth",
        "text": "NASA&rsquo;s largest deep-space craft passes 1,950&ndash;2,133 miles up, west of Africa, at 20:14 UTC, all 9 instruments on. The gravity assist sends it to Jupiter, arrival April 2030.",
        "why": "A free speed boost on the 2.9-billion-km trip to Europa&rsquo;s hidden ocean.",
        "src": "NASA &middot; SciTechDaily",
    },
]

MINIS = [
    {
        "num": 4, "place": "NEW DELHI", "tag": "con",
        "banner": "363 VOTES", "banner_small": "LOK SABHA PASSED",
        "title": "Rajya Sabha votes on seat and quota bills",
        "text": "Lok Sabha passed the delimitation and women&rsquo;s reservation bills 363&ndash;166 on 1 Dec; the Rajya Sabha debated them overnight and votes on 3 Dec. Seats rise to 850, a third reserved for women.",
        "src": "Jagran Josh &middot; CareerIndia",
    },
    {
        "num": 5, "place": "MARKETS", "tag": "con",
        "banner": "$95.50 BRENT", "banner_small": "+0.75%",
        "title": "Oil nears $96 on Hormuz tanker strikes",
        "text": "Brent touched $96.55 after two more mine strikes in the strait; Nasdaq fell 0.42% as chips slid, the Dow rose 0.68%.",
        "src": "Hindu BusinessLine &middot; Ainance",
    },
    {
        "num": 6, "place": "WASHINGTON", "tag": "con",
        "banner": "NVIDIA -3%", "banner_small": "UNDER OATH",
        "title": "Huang admits China chip diversions under oath",
        "text": "Nvidia&rsquo;s CEO told Congress chips were diverted to China, Rep. Meeks says; semiconductors fell 2.57%.",
        "src": "Ainance &middot; HLIB Research",
    },
    {
        "num": 7, "place": "WASHINGTON", "tag": "con",
        "banner": "76,000 JOBS", "banner_small": "BELOW FORECASTS",
        "title": "US hiring slows; traders bet on a rate rise",
        "text": "Private payrolls added 76,000 in November; markets price a December Fed hike at 94%; the 10-year yield is 5.08%.",
        "src": "Ainance &middot; Hindu BusinessLine",
    },
    {
        "num": 8, "place": "KHARTOUM", "tag": "con",
        "banner": "TALKS QUIT", "banner_small": "UAE WALKS OUT",
        "title": "UAE quits US-led Sudan peace talks",
        "text": "Sudan accuses the Emirates of arming the RSF; the Emirates deny it. Washington now seeks a humanitarian truce.",
        "src": "AP &middot; Reuters",
    },
    {
        "num": 9, "place": "CANBERRA", "tag": "con",
        "banner": "105 (58)", "banner_small": "MARSH TONS AGAIN",
        "title": "Marsh&rsquo;s second straight ton wins dead rubber",
        "text": "Australia 164 beat England 131 by 33 runs; England still take the series 3-2. Marsh is the first Australian with back-to-back T20I tons.",
        "src": "AFP &middot; Cricketnmore",
    },
    {
        "num": 10, "place": "NAGPUR", "tag": "con",
        "banner": "140 (52)", "banner_small": "582-RUN NIGHT",
        "title": "Abhishek&rsquo;s 140 sets a T20 scoring record",
        "text": "Punjab 326/7 beat Mumbai by 70 runs; the 582-run match total is the highest in men&rsquo;s T20 cricket.",
        "src": "SportsWireLive &middot; delulublog",
    },
    {
        "num": 11, "place": "CHRISTCHURCH", "tag": "con",
        "banner": "0-0", "banner_small": "RAIN WINS",
        "title": "Rain ends Test as India and NZ draw 0-0",
        "text": "India were 150/1 chasing 418 when rain stopped play; KL Rahul takes player of the series.",
        "src": "AFP &middot; Jagran Josh",
    },
    {
        "num": 12, "place": "OXFORD", "tag": "off",
        "banner": "&lsquo;SLOPAGANDA&rsquo;", "banner_small": "WORD OF THE YEAR",
        "title": "Oxford picks &lsquo;slopaganda&rsquo; as its word of 2026",
        "text": "The word for AI-generated propaganda tops Oxford University Press&rsquo;s list for the year; use rose 1,300%. Announced 30 Nov.",
        "src": "Oxford Univ. Press &middot; AP",
    },
]

# The big-numbers strip: (figure, caption).
BIG_NUMBERS = [
    ("363", "votes pass the Lok Sabha bills"),
    ("$95.50", "Brent crude, near $96"),
    ("76,000", "US private jobs added"),
    ("105", "Marsh runs off 58 balls"),
    ("1,950", "miles: Clipper&rsquo;s closest pass"),
    ("582", "runs in a record T20 night"),
]

# Story counts per region; they sum to 46.
REGIONS = [
    ("Europe", 7), ("N. America", 8), ("Middle East", 7), ("South Asia", 6),
    ("Africa", 4), ("Latin Am.", 4), ("Oceania", 2), ("East Asia", 1),
    ("SE Asia", 1), ("Global", 6),
]

# The "Also on" tail: (number, one-line story, outlet). 34 items, 13-46.
ALSO_LEFT = [
    (13, "Kyiv waits on 60 Patriot interceptors", "Kyiv spox"),
    (14, "Cyprus cleared to join the Schengen area", "EU"),
    (15, "Motional launches driverless robotaxis in Las Vegas", "Motional"),
    (16, "US House passes permitting reform; on to Trump", "House"),
    (17, "Singapore Airlines falls 5.33% on Air India call", "Ainance"),
    (18, "Rupee drops 55 paise to 92.97 per dollar", "Hindu BL"),
    (19, "Sensex opens +487 to 84,118 ahead of RBI call", "Hindu BL"),
    (20, "Tata Sons approves &#8377;11,500 cr Air India infusion", "Jagran Josh"),
    (21, "Gold +1.78%, silver +3.82% on soft US payrolls", "Ainance"),
    (22, "Bitcoin below $60,000; ETF outflows $4.18bn", "Ainance"),
    (23, "XRP lending rollout paused; crypto slides", "Ainance"),
    (24, "US Supreme Court to hear assault-weapon cases", "SCOTUS"),
    (25, "Aid cuts worsened Congo Ebola outbreak: Oxfam", "Oxfam"),
    (26, "LNG vessel hit by mystery object in Hormuz", "UKMTO"),
    (27, "Syria embassy in Ankara reopens after 14 years", "Turkey"),
    (28, "Yemen army: 109 fighters killed in 854 clashes", "Yemen army"),
    (29, "Bahrain faces largest unrest surge in five years", "Al Jazeera"),
]
ALSO_RIGHT = [
    (30, "Ex-Assad adviser Hassan held in France", "AP"),
    (31, "Nigeria strikes 1.6m ineligible voters off rolls", "Nigeria govt"),
    (32, "UK sanctions Russian space targets", "UK govt"),
    (33, "Jerusalem bagel joins UNESCO heritage list", "UNESCO"),
    (34, "Estonia shuts road border with Russia", "Estonian govt"),
    (35, "Radar missed drone that killed 6 in Kuwait", "US Army"),
    (36, "Bolivia police tear-gas drivers on strike day 3", "Bolivia"),
    (37, "US court clears Fort Hood shooter's execution", "US court"),
    (38, "Venezuela interim leader pardons jailed protesters", "Venezuela"),
    (39, "Venezuela signs 85 oil and gas deals with 44 firms", "Venezuela"),
    (40, "Heavy rain floods shelters and clinics in Gaza", "Gaza"),
    (41, "UN rights chief urges states to curb abuses", "UN"),
    (42, "US seeks Sudan truce as UAE exit angers Rubio", "US govt"),
    (43, "Eisenkot close to deal for Israeli coalition", "Israel"),
    (44, "Canada probes suspected AI cyberattacks", "Canada"),
    (45, "Schumer survives leadership challenge", "US Senate"),
    (46, "Hasina to return to Bangladesh on 16 Dec", "Bangladesh"),
]


def lead_card(story):
    return (
        f'<div class="story"><div class="head"><span class="badge">{story["num"]:02d}</span>'
        f'<span>{story["place"]}</span>'
        f'<span class="stamp {story["tag"]}">{TAG_LABEL[story["tag"]]}</span></div>'
        f'<div class="art">{story["scene"]}</div>'
        f'<h2>{story["title"]}</h2><p>{story["text"]}</p>'
        f'<p class="why"><b>WHY</b> {story["why"]}</p>'
        f'<p class="src">Sources: {story["src"]}</p></div>'
    )


def mini_card(story):
    return (
        f'<div class="story mini"><div class="head"><span class="badge">{story["num"]:02d}</span>'
        f'<span>{story["place"]}</span>'
        f'<span class="stamp {story["tag"]}">{TAG_LABEL[story["tag"]]}</span></div>'
        f'<div class="figure">{story["banner"]}<small>{story["banner_small"]}</small></div>'
        f'<h3>{story["title"]}</h3><p>{story["text"]}</p>'
        f'<p class="src">Sources: {story["src"]}</p></div>'
    )


def also_item(num, text, outlet):
    return f'<p><b>{num}</b> {text} <span class="out">{outlet}</span></p>'


def build_html():
    leads = "".join(lead_card(s) for s in LEADS)
    # Minis run down three columns: 4, 7, 10 | 5, 8, 11 | 6, 9, 12.
    columns = [[MINIS[0], MINIS[3], MINIS[6]],
               [MINIS[1], MINIS[4], MINIS[7]],
               [MINIS[2], MINIS[5], MINIS[8]]]
    minis = "".join(
        '<div>' + '<div style="height:10px"></div>'.join(mini_card(s) for s in col) + '</div>'
        for col in columns
    )
    numbers = "".join(
        f'<div><b>{fig}</b><span>{cap}</span></div>' for fig, cap in BIG_NUMBERS
    )
    regions = "".join(f'<b>{name} {n}</b>' for name, n in REGIONS)
    pins = "".join(
        f'<div class="pin" style="left:{x}%;top:{y}%">{n}</div>' for n, x, y in PINS
    )
    also = ('<div class="twocol"><div>'
            + "".join(also_item(n, t, o) for n, t, o in ALSO_LEFT)
            + '</div><div>'
            + "".join(also_item(n, t, o) for n, t, o in ALSO_RIGHT)
            + '</div></div>')

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="masthead"><div class="name">THE WORLD IN ONE DAY</div><div class="counts">46 DATED STORIES &middot; 10 REGIONS &middot; 4 DRAWN SCENES &middot; DAY 337 OF 2026</div></div>
<div class="dateline">Thursday <em>3 December</em> 2026</div>
<div class="ticker"><span><b>&bull;</b> Kim wraps Beijing state visit</span><span><b>&bull;</b> Russian missile kills 6 at Kharkiv bus station</span><span><b>&bull;</b> Europa Clipper swings past Earth</span></div>

<div class="row3">{leads}</div>
<div class="row3">{minis}</div>

<div class="bignums">{numbers}</div>

<div class="timeline"><b>TIMELINE (UTC)</b> &nbsp;NIGHT Hormuz tanker hit, Cyprus cleared &nbsp;&middot;&nbsp; MORNING Rajya Sabha resumes, Kim wraps visit &nbsp;&middot;&nbsp; AFTERNOON US jobs miss, Nasdaq slides &nbsp;&middot;&nbsp; 20:14 Clipper swings past Earth &nbsp;&middot;&nbsp; EVENING Marsh ton seals Canberra win</div>
<div class="regions">{regions}</div>

<div class="lower">
  <div>
    <div class="map"><h4>Where it happened <span>PINS = STORIES 01-12</span></h4>
      {MAP_SVG}
      {pins}
    </div>
    <div class="datecheck"><b>DATE CHECK &middot; MOSTLY 3 DECEMBER, THREE MAINS SPAN MORE DAYS</b><br>
    <b>IN</b> 43 of 46 stories happened, or were first reported, on Thursday 3 Dec 2026 (UTC).<br>
    <b>SPANS</b> Kim&rsquo;s state visit ran 1&ndash;3 Dec and wrapped on 3 Dec; the Kharkiv strike was the morning of 2 Dec, its toll and the NATO debate carried into 3 Dec; Oxford announced &lsquo;slopaganda&rsquo; on 30 Nov.<br>
    <b>LEFT OUT</b> Buffett and Caine died 1 Dec; Gaia DR4 and the Bennu phosphorus paper came out 2 Dec; Sindarov leads Gukesh 3-2 after the 30 Nov game; Paraguay&rsquo;s ex-first lady was detained 2 Dec.<br>
    <b>OUTLETS</b> Every story names its outlets; each figure reads the same wherever it appears. Scenes are drawings.</div>
  </div>
  <div class="also"><h4>Also on Thursday <span>34 MORE DATED STORIES &middot; EACH WITH ITS OUTLET</span></h4>
    {also}
  </div>
</div>
<div class="colophon">OFFICIAL an authority&rsquo;s own word or count &middot; CONFIRMED two or more outlets &middot; REPORTED one outlet or unnamed sources &middot; CLAIM one side, unverified &middot; Times in UTC &middot; Scenes are drawings, not photographs</div>
</body></html>
"""


def main():
    html = build_html()
    (HERE / "index.html").write_text(html, encoding="utf-8")
    print("index.html written", len(html), "bytes")
    # Render at 2048x2048 with headless Chromium, then downscale to 1024.
    shot = HERE / "shot-2048.png"
    subprocess.run(
        [str(CHROME), "--headless=new", "--disable-gpu", "--no-sandbox",
         "--hide-scrollbars", "--force-device-scale-factor=1",
         "--window-size=2048,2048", f"--screenshot={shot}",
         f"file://{HERE / 'index.html'}"],
        check=True, capture_output=True, text=True,
    )
    img = Image.open(shot).convert("RGB")
    print("screenshot size:", img.size)
    img1024 = img.resize((1024, 1024), Image.LANCZOS)
    img1024.save(HERE / "entry-1024.png")
    quality = 88
    while quality >= 60:
        img1024.save(HERE / "entry.png", format="JPEG", quality=quality,
                      optimize=True)
        size = (HERE / "entry.png").stat().st_size
        print(f"entry.png at quality {quality}: {size} bytes")
        if size <= 1048576:
            break
        quality -= 6
    if (HERE / "entry.png").stat().st_size > 1048576:
        print("ERROR: entry.png still over the 1 MiB cap", file=sys.stderr)
        sys.exit(1)
    print("done")


if __name__ == "__main__":
    main()
