"""Fly748 mirror builder: generates the static site (pages, sitemap, robots).
Run: python scripts/build.py  (from the project root)"""
import html, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://fly748-richy.pages.dev"
IMG = "https://fly748.com/cdn/shop/files/"
PHONE1 = "0700000000"
PHONE2 = "0700000000"
LASTMOD = "2026-12-31"

PAGES = []  # (path, title, desc, image, image_alt, priority)


def esc(s):
    return html.escape(str(s), quote=True)


def img_url(file, w=1200):
    return IMG + file + (f"&width={w}" if "width=" not in file else "")


AIRLINE = {
    "@context": "https://schema.org",
    "@type": "Airline",
    "@id": SITE + "/#airline",
    "name": "Fly748",
    "alternateName": "748 Air Services",
    "url": SITE + "/",
    "logo": SITE + "/logo.png",
    "telephone": "+254700000000",
    "priceRange": "KES",
    "address": [
        {"@type": "PostalAddress", "streetAddress": "Hangar 23, Wilson Airport", "addressLocality": "Nairobi", "addressCountry": "KE"},
        {"@type": "PostalAddress", "streetAddress": "Jomo Kenyatta International Airport, Terminal 2", "addressLocality": "Nairobi", "addressCountry": "KE"},
    ],
    "contactPoint": [
        {"@type": "ContactPoint", "telephone": "+254700000000", "contactType": "reservations", "areaServed": "KE", "availableLanguage": ["en", "sw"]},
    ],
    "areaServed": [{"@type": "City", "name": "Mombasa"}, {"@type": "City", "name": "Ukunda (Diani)"}, {"@type": "City", "name": "Nairobi"}],
}

WEBSITE = {
    "@context": "https://schema.org",
    "@type": "WebSite",
    "@id": SITE + "/#website",
    "url": SITE + "/",
    "name": "Fly748",
    "description": "Scheduled flights from Nairobi (JKIA) to Mombasa and Ukunda (Diani) with Fly748 — reliable schedules, affordable fares and safety first.",
    "inLanguage": "en-KE",
    "publisher": {"@id": SITE + "/#airline"},
}


def breadcrumb(crumbs):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u}
            for i, (n, u) in enumerate(crumbs)
        ],
    }


def faq_schema(items):
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in items
        ],
    }


def airport_schema(code, name, city, lat, lon):
    return {
        "@context": "https://schema.org",
        "@type": "Airport",
        "name": name,
        "iataCode": code,
        "address": {"@type": "PostalAddress", "addressLocality": city, "addressCountry": "KE"},
        "geo": {"@type": "GeoCoordinates", "latitude": lat, "longitude": lon},
    }


def head(path, title, desc, image, image_alt, extra_schema=None):
    canonical = SITE + path
    schemas = [AIRLINE, WEBSITE, breadcrumb([("Home", "/")] + ([(title.split(" | ")[0].split(" – ")[0], path)] if path != "/" else []))]
    if extra_schema:
        schemas += extra_schema
    ld = "\n".join(
        f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schemas
    )
    return f"""<!DOCTYPE html>
<html lang="en-KE">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canonical)}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
<meta name="theme-color" content="#0094d9">
<meta name="author" content="Fly748">
<meta name="geo.region" content="KE-30">
<meta name="geo.placename" content="Nairobi, Kenya">
<link rel="alternate" hreflang="en-KE" href="{esc(canonical)}">
<link rel="alternate" hreflang="x-default" href="{esc(canonical)}">
<link rel="icon" href="/favicon.ico" sizes="32x32 48x48">
<link rel="icon" type="image/png" href="/favicon.png" sizes="64x64">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="preconnect" href="{esc(IMG)}" crossorigin>
<link rel="preconnect" href="https://wa.me">
<link rel="stylesheet" href="/css/styles.css">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Fly748">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{esc(image)}">
<meta property="og:image:alt" content="{esc(image_alt)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="en_KE">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{esc(image)}">
<meta name="twitter:image:alt" content="{esc(image_alt)}">
{ld}
</head>"""


def plane_icon(size=22, color="#0077b6"):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="{color}" aria-hidden="true">'
            '<path d="M21.5 15.5v-2l-8.5-5V3.2a1.2 1.2 0 0 0-2.4 0v5.3l-8.5 5v2l8.5-2.6v5.4l-2.3 1.6v1.6l3.5-1 3.5 1v-1.6L13 18.3v-5.4z"/></svg>')


def header():
    return f"""<body>
<a class="sr-only" href="#main">Skip to content</a>
<header class="site-header">
  <div class="topbar">
    <div class="wrap">
      <a class="tb-book" href="/book/">BOOK ON FLY748.COM</a>
      <span class="tb-right">
        <a href="tel:+254700000000">Call Center: {PHONE1}</a>
      </span>
    </div>
  </div>
  <div class="wrap header-inner">
    <a class="logo-brand" href="/" aria-label="Fly748 home">
      <img class="logo-img" src="/logo-header.png" width="574" height="325" alt="Fly748">
    </a>
    <nav class="main-nav" aria-label="Primary">
      <ul class="nav-list">
        <li class="has-drop"><a class="nav-link" href="/schedule/">Fly to <span class="caret">▾</span></a>
          <div class="drop">
            <a href="/mombasa/">{plane_icon(18)} Mombasa</a>
            <a href="/ukunda/">{plane_icon(18)} Ukunda</a>
          </div></li>
        <li class="has-drop"><a class="nav-link" href="/about-us/">About Us <span class="caret">▾</span></a>
          <div class="drop">
            <a href="/about-us/">{plane_icon(18)} Who we Are</a>
            <a href="/csr/">{plane_icon(18)} CSR</a>
          </div></li>
        <li><a class="nav-link" href="/schedule/">Schedule</a></li>
        <li class="has-drop"><a class="nav-link" href="/baggage-policy/">Travel Info <span class="caret">▾</span></a>
          <div class="drop">
            <a href="/baggage-policy/">{plane_icon(18)} Baggage Policy</a>
            <a href="/unaccompanied-minors-policy/">{plane_icon(18)} Unaccompanied Minors Policy</a>
            <a href="/expectant-mothers-travel-policy/">{plane_icon(18)} Expectant Mothers’ Travel Policy</a>
            <a href="/special-assistance/">{plane_icon(18)} Special Assistance &amp; Pet Policy</a>
            <a href="/firearms-policy/">{plane_icon(18)} Firearm Policy</a>
          </div></li>
        <li><a class="nav-link" href="/press-room/">Press Room</a></li>
        <li><a class="signin" href="/book/">Sign In</a></li>
      </ul>
    </nav>
    <button class="burger" aria-label="Open menu" aria-expanded="false"><span></span><span></span><span></span></button>
  </div>
  <nav class="mobile-drawer" aria-label="Mobile">
    <a href="/mombasa/">Fly to Mombasa</a>
    <a href="/ukunda/">Fly to Ukunda</a>
    <a href="/about-us/">About Us — Who we Are</a>
    <a href="/csr/">CSR</a>
    <a href="/schedule/">Schedule</a>
    <div class="md-sub">
      <a href="/baggage-policy/">Baggage Policy</a>
      <a href="/unaccompanied-minors-policy/">Unaccompanied Minors Policy</a>
      <a href="/expectant-mothers-travel-policy/">Expectant Mothers’ Travel Policy</a>
      <a href="/special-assistance/">Special Assistance &amp; Pet Policy</a>
      <a href="/firearms-policy/">Firearm Policy</a>
    </div>
    <a href="/press-room/">Press Room</a>
    <a href="/book/">Book a Flight / Sign In</a>
  </nav>
</header>"""


def footer():
    return f"""<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div>
        <a class="logo-brand" href="/" aria-label="Fly748 home" style="display:inline-block;margin-bottom:1.1rem">
          <img class="logo-img logo-img--footer" src="/logo.png" width="800" height="450" alt="Fly748">
        </a>
        <p>Scheduled flights connecting Nairobi with Mombasa and Ukunda (Diani) — reliable schedules, affordable fares, experienced crew, safety first.</p>
      </div>
      <nav aria-label="Quick links">
        <h3>Quick Links</h3>
        <ul>
          <li><a href="/about-us/">About Us</a></li>
          <li><a href="/baggage-policy/">Travel Info</a></li>
          <li><a href="/schedule/">Schedule</a></li>
          <li><a href="/contact/">Contact</a></li>
          <li><a href="/press-room/">Press Room</a></li>
          <li><a href="/terms-and-conditions/">Terms &amp; Conditions</a></li>
          <li><a href="/privacy-policy/">Privacy Policy</a></li>
          <li><a href="/group-fare-policy/">Group Fare Policy</a></li>
          <li><a href="/fly748-rewards-terms-conditions/">Fly748 Rewards Terms &amp; Conditions</a></li>
        </ul>
      </nav>
      <nav aria-label="Destinations and travel info">
        <h3>Destinations</h3>
        <ul>
          <li><a href="/mombasa/">Mombasa</a></li>
          <li><a href="/ukunda/">Ukunda</a></li>
        </ul>
        <h3 style="margin-top:1.4rem">Travel Info</h3>
        <ul>
          <li><a href="/baggage-policy/">Baggage Policy</a></li>
          <li><a href="/unaccompanied-minors-policy/">Unaccompanied Minors Policy</a></li>
          <li><a href="/expectant-mothers-travel-policy/">Expectant Mothers’ Travel Policy</a></li>
          <li><a href="/special-assistance/">Special Assistance &amp; Pet Policy</a></li>
          <li><a href="/firearms-policy/">Firearms Policy</a></li>
        </ul>
      </nav>
      <div class="footer-contact">
        <h3>Contact</h3>
        <p>Fly 748 — Hangar 23, Wilson Airport<br>Fly 748 — JKIA, Terminal 2</p>
        <p><strong style="color:#fff">OFFICE LINES</strong><br>
          <a href="tel:+254700000000">{PHONE1}</a><br>Call us from: 5:00AM – 10:00PM</p>
      </div>
    </div>
    <div class="footer-bottom">
      <span>© 2026 Fly 748. All rights reserved.</span>
      <span>Nairobi (NBO) · Mombasa (MBA) · Ukunda (UKA)</span>
    </div>
  </div>
</footer>
<a class="chat-btn" href="https://wa.me/254700000000?text=Hello%20Fly748%2C%20I%20would%20like%20to%20make%20an%20enquiry." target="_blank" rel="noopener" aria-label="Chat with Fly748 on WhatsApp">
  <svg width="28" height="28" viewBox="0 0 24 24" fill="#fff" aria-hidden="true"><path d="M20 2H4a2 2 0 0 0-2 2v18l4-4h14a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2zm-2 12H6.5L4 16.5V4h16z"/></svg>
</a>
<script src="/js/main.js" defer></script>
</body>
</html>"""


def page(path, title, desc, image, image_alt, body, extra_schema=None, priority="0.8"):
    PAGES.append((path, image, priority))
    out = ROOT / (path.lstrip("/").rstrip("/") or ".")
    if path == "/":
        out = ROOT / "index.html"
    else:
        out.mkdir(parents=True, exist_ok=True)
        out = out / "index.html"
    html_text = head(path, title, desc, image, image_alt, extra_schema) + "\n" + header() + "\n" + body + "\n" + footer()
    out.write_text(html_text, encoding="utf-8")
    print("wrote", path)


def hero_img():
    return f'<img class="hero-bg" src="{esc(img_url("Home.jpg?v=1777943588", 2000))}" alt="Fly748 aircraft connecting Kenya — scheduled flights to Mombasa and Diani" fetchpriority="high">'


def booking_widget():
    airports = [("NBO", "Nairobi (NBO) — JKIA"), ("MBA", "Mombasa (MBA) — Moi Intl"), ("UKA", "Ukunda (UKA) — Diani")]
    def opts(sel):
        return "".join(f'<option value="{c}"{" selected" if c == sel else ""}>{n}</option>' for c, n in airports)
    plane = '<svg viewBox="0 0 24 24" fill="#fff" aria-hidden="true"><path d="M21.5 15.5v-2l-8.5-5V3.2a1.2 1.2 0 0 0-2.4 0v5.3l-8.5 5v2l8.5-2.6v5.4l-2.3 1.6v1.6l3.5-1 3.5 1v-1.6L13 18.3v-5.4z"/></svg>'
    doc = '<svg viewBox="0 0 24 24" fill="#fff" aria-hidden="true"><path d="M6 2h9l5 5v15H6zm8 1.5V8h4.5zM8 12h8v2H8zm0 4h8v2H8zm0-8h5v2H8z"/></svg>'
    return f"""<div class="booking-zone">
  <div class="booking-tabs" role="tablist" aria-label="Booking options">
    <button class="btab active" data-mode="book" role="tab" aria-selected="true">{plane} Book Flight</button>
    <button class="btab" data-mode="manage" role="tab" aria-selected="false">{doc} Find Reservation</button>
  </div>
  <form class="booking-card" id="bookingForm" novalidate>
    <div class="trip-radios" role="radiogroup" aria-label="Trip type">
      <label><input type="radio" name="trip" value="roundtrip" checked> Roundtrip</label>
      <label><input type="radio" name="trip" value="oneway"> One-way</label>
    </div>
    <div class="manage-fields" id="manageFields" style="grid-template-columns:1fr 1fr;gap:12px;margin-bottom:12px">
      <div class="field"><label for="bkName">Passenger name</label><input id="bkName" type="text" autocomplete="name" placeholder="Full name"></div>
      <div class="field"><label for="bkRef">Booking reference</label><input id="bkRef" type="text" placeholder="e.g. XK42AB"></div>
    </div>
    <div class="route-row">
      <div class="field"><label for="bkFrom">From</label><select id="bkFrom">{opts("NBO")}</select></div>
      <button type="button" class="swap" id="bkSwap" aria-label="Swap departure and destination">⇄</button>
      <div class="field"><label for="bkTo">To</label><select id="bkTo">{opts("MBA")}</select></div>
    </div>
    <div class="rest-row">
      <div class="field"><label for="bkDepart">Depart</label><input id="bkDepart" type="date"></div>
      <div class="field" id="bkReturnField"><label for="bkReturn">Return</label><input id="bkReturn" type="date"></div>
      <div><label style="display:block;font-size:.72rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:#dff3fd;margin-bottom:6px">Passengers</label>
        <div class="passger"><button type="button" data-step="-1" aria-label="Fewer passengers">−</button><b id="bkCount">1 Passenger</b><button type="button" data-step="1" aria-label="More passengers">+</button></div></div>
      <button class="btn btn-navy" id="bkSearchBtn" type="submit">Find Flights</button>
    </div>
    <p class="booking-msg" id="bookingMsg" role="status"></p>
  </form>
</div>"""


def feat_icon(kind):
    paths = {
        "clock": '<circle cx="12" cy="12" r="9" fill="none" stroke="#0094d9" stroke-width="2.4"/><path d="M12 7v5l3.5 2" stroke="#0094d9" stroke-width="2.4" fill="none" stroke-linecap="round"/>',
        "tag": '<path d="M3 12V4h8l9 9-8 8z" fill="none" stroke="#0094d9" stroke-width="2.4"/><circle cx="8" cy="9" r="1.8" fill="#0094d9"/>',
        "crew": '<circle cx="9" cy="8" r="3.4" fill="none" stroke="#0094d9" stroke-width="2.4"/><path d="M2.5 20c1.2-3.6 3.6-5.4 6.5-5.4s5.3 1.8 6.5 5.4" fill="none" stroke="#0094d9" stroke-width="2.4" stroke-linecap="round"/><circle cx="17.5" cy="9" r="2.6" fill="none" stroke="#0094d9" stroke-width="2.2"/>',
        "shield": '<path d="M12 2.5 4 5.5v6c0 5 3.4 8.4 8 10 4.6-1.6 8-5 8-10v-6z" fill="none" stroke="#0094d9" stroke-width="2.4"/><path d="m8.8 12 2.2 2.2 4.2-4.4" stroke="#0094d9" stroke-width="2.4" fill="none" stroke-linecap="round"/>',
    }
    return f'<svg width="46" height="46" viewBox="0 0 24 24" aria-hidden="true">{paths[kind]}</svg>'


FAQS = [
    ("How much baggage can I carry with Fly748?",
     "Each passenger may carry one piece of hand baggage up to 5 kg (max 55 × 35 × 25 cm). Checked baggage allowance is 10 kg per passenger, and Smart Fares include up to 23 kg of checked baggage. Infants without a seat are not entitled to a baggage allowance."),
    ("Which routes does Fly748 fly?",
     "Fly748 operates scheduled flights between Nairobi JKIA (NBO) and Mombasa (MBA) up to three times daily, and between Nairobi JKIA and Ukunda (UKA) for Diani Beach daily."),
    ("How do I book a Fly748 flight?",
     "Book online via the booking widget on this site, or call 0700000000 between 5:00AM and 10:00PM. Our Fly748 offices are at JKIA Terminal 2 and Hangar 23, Wilson Airport."),
    ("Where does Fly748 depart from in Nairobi?",
     "Fly748 scheduled services depart from Jomo Kenyatta International Airport (JKIA), Terminal 2, Nairobi. Our Wilson Airport hangar is Hangar 23."),
    ("What aircraft does Fly748 fly?",
     "Fly748 operates Bombardier Dash 8-Q400 aircraft (72–78 seats) and Cessna Grand Caravan aircraft (12 passengers) on scheduled and charter services."),
]

MBA_WEEKDAY = ["6:30 – 7:45", "12:30 – 13:45", "17:00 – 18:15"]
MBA_BACK_WD = ["8:45 – 10:00", "14:45 – 16:00", "19:15 – 20:15"]
MBA_WEEKEND = ["9:00 – 10:15", "13:00 – 14:15", "17:00 – 18:15"]
MBA_BACK_WE = ["11:00 – 12:15", "15:00 – 16:15", "19:15 – 20:15"]
UKA_OUT = ["11:00 – 12:10"]
UKA_BACK = ["13:10 – 14:20"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def sched_table(title, out_label, out_times_fn, back_label):
    rows = "".join(
        f"<tr><td><strong>{d}</strong></td><td>{'<br>'.join(out_times_fn(d))}</td><td>{'<br>'.join(out_times_fn(d, back=True))}</td></tr>"
        for d in DAYS
    )
    return (f"<h2>{title}</h2><div class=\"tbl-scroll\"><table class=\"sched\">"
            f"<thead><tr><th>Day</th><th>{out_label}</th><th>{back_label}</th></tr></thead>"
            f"<tbody>{rows}</tbody></table></div>")


def mba_times(day, back=False):
    weekend = day in ("Saturday", "Sunday")
    if back:
        return MBA_BACK_WE if weekend else MBA_BACK_WD
    return MBA_WEEKEND if weekend else MBA_WEEKDAY


def uka_times(day, back=False):
    return UKA_BACK if back else UKA_OUT


FLEET = [
    {
        "name": "Bombardier Dash 8-Q400",
        "img": "1_1.png?v=1771352039",
        "alt": "Fly748 Bombardier Dash 8-Q400 aircraft",
        "desc": "The Bombardier Dash 8-Q400 is our most popular commuter aircraft, with cabin configurations of 72, 74 and 76 passengers for maximum comfort — the preferred choice for corporate, business and VIP flights.",
        "specs": [("Crew", "5 (2 pilots, 2 cabin crew, 1 engineer)"), ("Capacity", "72 – 78 seats"),
                  ("Engine", "Pratt & Whitney turboprop"), ("Range", "1,100 NM"),
                  ("Cruise speed", "330 knots"), ("Takeoff weight", "28,988 kg"),
                  ("Dimensions (L/W/H)", "32.8 m / 28.4 m / 8.3 m")],
    },
    {
        "name": "Cessna Grand Caravan",
        "img": "480490569_2593027660899541_112670031562261007_n.jpg?v=1771279352",
        "alt": "Fly748 Cessna Grand Caravan aircraft",
        "desc": "The Cessna Grand Caravan is the standard for small aircraft charters and the preferred choice for small group travel and light cargo. Its larger cabin carries up to 12 passengers and one pilot, with configurations for cargo, passengers and medical evacuation.",
        "specs": [("Crew", "2 (2 pilots)"), ("Capacity", "12 passengers"),
                  ("Engine", "Pratt & Whitney turboprop"), ("Range", "900 NM"),
                  ("Cruise speed", "140 knots"), ("Takeoff weight", "4,119 kg (9,062 lb)"),
                  ("Dimensions (L/W/H)", "12.67 m / 15.87 m / 4.71 m")],
    },
]


def fleet_cards():
    cards = []
    for f in FLEET:
        specs = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in f["specs"])
        cards.append(
            f'<article class="spec-card"><img class="spec-img" src="{esc(img_url(f["img"]))}" alt="{esc(f["alt"])}" loading="lazy">'
            f'<div class="spec-body"><h3>{f["name"]}</h3><p>{f["desc"]}</p><table>{specs}</table></div></article>'
        )
    return "".join(cards)


def page_hero(title, image, image_alt, crumbs_text):
    return (f'<section class="hero page-hero"><img class="hero-bg" src="{esc(img_url(image, 2000))}" alt="{esc(image_alt)}" fetchpriority="high">'
            f'<div class="wrap" style="position:relative;z-index:2;width:100%">'
            f'<nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">Home</a> · {esc(crumbs_text)}</nav>'
            f"<h1>{title}</h1></div></section>")


def other_dests(current):
    cards = {
        "mombasa": ("Mombasa_3.png?v=1772605315", "Mombasa", "Coastal • Breezy", "/mombasa/"),
        "ukunda": ("Ukunda_3.png?v=1772605315", "Ukunda", "Relaxing • Diani Beach", "/ukunda/"),
    }
    out = ['<section class="section section--sky"><div class="wrap"><h2>Other <span style="color:var(--blue)">Destinations</span></h2><div class="grid grid-2">']
    for key, (img, name, tags, href) in cards.items():
        if key == current:
            continue
        out.append(
            f'<a class="dest-card" href="{href}"><img src="{esc(img_url(img, 1000))}" alt="Fly748 flights to {name}" loading="lazy">'
            f'<div class="dc-body"><h3>{name}</h3><div class="dc-tags">{tags}</div><span class="dc-cta">Book Flight →</span></div></a>')
    out.append("</div></div></section>")
    return "".join(out)


def home_body():
    deal_data = [
        ("1_16.jpg?v=1770931701", "Mombasa", "Coastal • Breezy", "/mombasa/", "Mombasa beach and Fort Jesus — Fly748 flights from Nairobi to Mombasa"),
        ("beautiful-tropical-beach-sea-ocean-with-coconut-palm-tree-umbrella-chair-blue-sky.jpg?v=1771885771", "Ukunda", "Relaxing • Diani Beach", "/ukunda/", "Diani Beach, Ukunda — Fly748 flights from Nairobi to Ukunda"),
        ("fort-jesus-museum-mombasa-kenya-east-africa-fort-jesus-is-portuguese-fortification-mombasa-kenya.jpg?v=1771872225", "Fort Jesus, Mombasa", "History • Heritage", "/mombasa/", "Fort Jesus historic fortification in Mombasa"),
        ("two-chairs-parasol-tropical-beach.jpg?v=1771885769", "Diani Beach", "White Sands • Turquoise Sea", "/ukunda/", "Beach chairs and parasol on Diani Beach, Ukunda"),
        ("sea-sunset-2026-01-09-13-12-21-utc_960865f2-c26c-4100-83d0-4ee0c44fdd8e.jpg?v=1771872223", "Coastal Sunsets", "Indian Ocean • Golden Hour", "/mombasa/", "Sunset over the Indian Ocean near Mombasa"),
    ]
    dest_cards = "".join(
        f'<a class="dest-card" href="{href}"><img src="{esc(img_url(img, 1000))}" alt="{esc(alt)}" loading="lazy">'
        f'<div class="dc-body"><h3>{name}</h3><div class="dc-tags">{tags}</div><span class="dc-cta">Book Flight →</span></div></a>'
        for img, name, tags, href, alt in deal_data)
    why = "".join(
        f'<div class="feat">{feat_icon(k)}<h3>{t}</h3><p>{d}</p></div>'
        for k, t, d in [
            ("clock", "Reliable Schedules", "Multiple daily flights between Nairobi, Mombasa and Ukunda that fit around your day."),
            ("tag", "Affordable Fares", "Honest fares with Smart options for extra checked baggage when you need it."),
            ("crew", "Experienced Crew", "Professional, proudly Kenyan crew backed by 748 Air Services’ operational strength."),
            ("shield", "Safety First", "A strong safety culture and well-maintained Dash 8-Q400 and Caravan fleet."),
        ])
    support = [
        ("business-trip-afro-businessman-airport-terminal-boarding-gate-looking-through-window-free-space.jpg?v=1771246478",
         "Baggage Allowance", "Important information about checked and cabin baggage requirements", "/baggage-policy/"),
        ("rear-view-girl-sitting-airport.jpg?v=1771246477",
         "Unaccompanied Minors", "Policies for safe travel of unaccompanied minors travelling without a guardian", "/unaccompanied-minors-policy/"),
        ("059A8038.jpg?v=1772605622",
         "Assisted Passengers", "Passengers with disability, unaccompanied children & incapacitated persons", "/special-assistance/"),
        ("envato-labs-image-edit_22.png?v=1772416796",
         "Expectant Mothers", "Travel guidance and medical requirements during pregnancy", "/expectant-mothers-travel-policy/"),
        ("people-wait-to-travel-with-luggage-and-face-masks.jpg?v=1771001132",
         "Firearms Policy", "How sporting and hunting firearms are declared and carried in the hold", "/firearms-policy/"),
    ]
    support_cards = "".join(
        f'<a class="support-card" href="{href}"><img src="{esc(img_url(img, 800))}" alt="{esc(t)}" loading="lazy"><div class="sc-body"><h3>{t}</h3><p>{d}</p></div></a>'
        for img, t, d, href in support)
    faq_items = "".join(
        f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQS)
    return f"""<main id="main">
<section class="hero">
  {hero_img()}
  <div class="hero-inner">
    <span class="eyebrow">Welcome Aboard</span>
    <h1>Connecting Kenya</h1>
    <p>Scheduled flights to Mombasa, Diani, and beyond.</p>
  </div>
</section>
{booking_widget()}
<section class="section" style="padding-top:44px">
  <div class="wrap">
    <span class="eyebrow">Deals from Nairobi</span>
    <h2>Where to next?</h2>
    <p class="lead">Discover where your next journey could take you.</p>
    <div class="carousel" data-carousel style="margin-top:1.4rem">
      <button class="carousel-btn prev" aria-label="Previous deals">‹</button>
      <div class="carousel-track">{dest_cards}</div>
      <button class="carousel-btn next" aria-label="Next deals">›</button>
      <div class="carousel-dots" aria-hidden="false"></div>
    </div>
  </div>
</section>
<section class="section section--sky">
  <div class="wrap">
    <span class="eyebrow">Why Fly748</span>
    <h2>Travel with confidence</h2>
    <div class="grid grid-4" style="margin-top:1.6rem">{why}</div>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <span class="eyebrow">Travel Info</span>
    <h2>Supporting your next journey</h2>
    <p class="lead">What you need to know ahead of your next journey with us.</p>
    <div class="carousel" data-carousel style="margin-top:1.4rem">
      <button class="carousel-btn prev" aria-label="Previous travel info">‹</button>
      <div class="carousel-track">{support_cards}</div>
      <button class="carousel-btn next" aria-label="Next travel info">›</button>
      <div class="carousel-dots"></div>
    </div>
  </div>
</section>
<section class="section fleet-band">
  <img class="bg" src="{esc(img_url("Our_Fleet.jpg?v=1777943589", 2000))}" alt="Fly748 fleet at Nairobi" loading="lazy">
  <div class="wrap">
    <span class="eyebrow" style="color:#bfe6fa">Our Fleet</span>
    <h2 style="color:#fff">Modern turboprops, proudly Kenyan</h2>
    <p style="color:#d6edf9;max-width:640px;margin-bottom:1.8rem">A fleet built for Kenyan skies — from 78-seat Dash 8-Q400 services to flexible Cessna Grand Caravan charters.</p>
    <div class="spec-grid">{fleet_cards()}</div>
    <p style="margin-top:1.6rem"><a class="btn" href="/fleet/">View Our Fleet</a></p>
  </div>
</section>
<section class="section section--sky faq">
  <div class="wrap">
    <span class="eyebrow">Good to know</span>
    <h2>Frequently asked questions</h2>
    <div style="margin-top:1.4rem">{faq_items}</div>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <span class="eyebrow">Our Social Corner</span>
    <h2>Follow the journey</h2>
    <p class="lead">@748airservices — flight moments, destinations and crew stories from across Kenya’s Coast.</p>
    <div class="social-grid">
      <a href="https://www.instagram.com/748airservices" target="_blank" rel="noopener" aria-label="Fly748 on Instagram"><img src="{esc(img_url("480508460_2591153591086948_5957275747274119329_n.jpg?v=1770795620", 800))}" alt="Fly748 aircraft and crew moments" loading="lazy"></a>
      <a href="https://www.instagram.com/748airservices" target="_blank" rel="noopener" aria-label="Fly748 on Instagram"><img src="{esc(img_url("Home_21_433b92e3-e588-4be6-b315-4f59924588d8.png?v=1777944554", 800))}" alt="Fly748 Dash 8-Q400 in flight" loading="lazy"></a>
      <a href="https://www.instagram.com/748airservices" target="_blank" rel="noopener" aria-label="Fly748 on Instagram"><img src="{esc(img_url("two-chairs-parasol-tropical-beach.jpg?v=1771885769", 800))}" alt="Diani Beach moments with Fly748" loading="lazy"></a>
    </div>
    <p style="margin-top:1.2rem"><a class="btn btn-navy" href="https://www.instagram.com/748airservices" target="_blank" rel="noopener">Follow @748airservices</a></p>
  </div>
</section>
<section class="section cta-band">
  <div class="wrap">
    <h2>Ready to fly?</h2>
    <p>Book online, or call us on {PHONE1} between 5:00AM and 10:00PM — we reply on WhatsApp too.</p>
    <a class="btn" href="/book/">Book Your Flight</a>
    <a class="btn btn-outline" href="/schedule/" style="margin-left:.6rem">View the Schedule</a>
  </div>
</section>
</main>"""


def destination_body(slug, name, code, discover_html, gallery, hero_file, hero_alt):
    gal = "".join(f'<img src="{esc(img_url(g, 900))}" alt="{esc(a)}" loading="lazy">' for g, a in gallery)
    if slug == "mombasa":
        sched = sched_table("JKIA (NBO) – MOMBASA (MBA) SCHEDULE", "NBO → MBA", mba_times, "MBA → NBO")
        schema = airport_schema("MBA", "Moi International Airport", "Mombasa", -4.035, 39.594)
    else:
        sched = sched_table("JKIA (NBO) – UKUNDA (UKA) SCHEDULE", "NBO → UKA", uka_times, "UKA → NBO")
        schema = airport_schema("UKA", "Ukunda Airstrip", "Ukunda", -4.283, 39.574)
    return f"""<main id="main">
{page_hero(f"{name} flights from Nairobi", hero_file, hero_alt, name)}
<section class="section"><div class="wrap prose">
{sched}
</div></section>
<section class="section section--sky"><div class="wrap prose">
<h2>Discover <span style="color:var(--blue)">{name}</span></h2>
{discover_html}
<div class="gallery">{gal}</div>
<p><a class="btn" href="/book/?from=NBO&to={code}">Book Flight to {name}</a>
<a class="btn btn-navy" href="/schedule/" style="margin-left:.6rem">Full Schedule</a></p>
</div></section>
{other_dests(slug)}
</main>""", schema


def policy_body(title, hero_file, hero_alt, inner):
    return f"""<main id="main">
{page_hero(title, hero_file, hero_alt, "Travel Info")}
<section class="section"><div class="wrap prose">{inner}</div></section>
</main>"""


# ---------------- pages ----------------
page("/", "Fly748 | Flights from Nairobi to Mombasa & Ukunda (Diani) – Connecting Kenya",
     "Fly748 connects Nairobi (JKIA) with Mombasa and Ukunda (Diani) with reliable daily schedules, affordable fares and safety first. Book flights: +254 700 748 748.",
     img_url("Home.jpg?v=1777943588", 1200), "Fly748 aircraft — Connecting Kenya",
     home_body(), extra_schema=[faq_schema(FAQS)], priority="1.0")

mba_gallery = [
    ("sea-sunset-2026-01-09-13-12-21-utc_960865f2-c26c-4100-83d0-4ee0c44fdd8e.jpg?v=1771872223", "Sunset over the Indian Ocean near Mombasa"),
    ("fort-jesus-museum-mombasa-kenya-east-africa-fort-jesus-is-portuguese-fortification-mombasa-kenya.jpg?v=1771872225", "Fort Jesus, Mombasa"),
    ("swimming-pool-in-tropical-resort-with-palm-trees-2026-01-09-06-20-36-utc.jpg?v=1771872228", "Tropical resort pool with palm trees in Mombasa"),
]
body, schema = destination_body(
    "mombasa", "Mombasa", "MBA",
    "<p>Mombasa is Kenya’s signature coastal escape — where white sandy beaches meet the warm, turquoise Indian Ocean.</p>"
    "<p>Steeped in Swahili heritage and elevated by modern luxury, the city blends iconic history — like Fort Jesus — with upscale resorts, private villas, sunset dhow cruises, refined coastal cuisine, and serene spa experiences. From culture to calm, Mombasa delivers tropical elegance at its finest.</p>",
    mba_gallery, "Mombasa_1_0324022f-aef9-4335-8583-18541e97779b.png?v=1772524153", "Mombasa beach and coastline")
page("/mombasa/", "Flights to Mombasa from Nairobi | Fly748",
     "Fly up to three times daily from Nairobi JKIA to Mombasa with Fly748. See flight times, discover Mombasa and book your coastal escape today.",
     img_url("Mombasa_1_0324022f-aef9-4335-8583-18541e97779b.png?v=1772524153", 1200), "Mombasa, Kenya coastline",
     body, extra_schema=[schema], priority="0.9")

uka_gallery = [
    ("two-chairs-parasol-tropical-beach.jpg?v=1771885769", "Beach chairs and parasol on Diani Beach, Ukunda"),
    ("beautiful-tropical-beach-sea-ocean-with-coconut-palm-tree-umbrella-chair-blue-sky.jpg?v=1771885771", "Palm-fringed beach at Ukunda, Diani"),
    ("tropical-beach-at-sunset-goa-india-2026-01-05-00-52-56-utc.jpg?v=1771885767", "Sunset over the ocean at Ukunda"),
]
body, schema = destination_body(
    "ukunda", "Ukunda", "UKA",
    "<p>Ukunda is the stylish gateway to Diani Beach — where pristine white sands meet the turquoise Indian Ocean.</p>"
    "<p>Framed by luxury resorts, exclusive villas, and curated ocean adventures, it’s a destination made for easy, elevated escapes — think dhow cruises, water sports, beachside dining, and slow, sun-soaked days. Ukunda delivers effortless coastal glamour with a truly tropical feel.</p>",
    uka_gallery, "Ukunda_810d5ed1-b1a2-4498-83b9-b68c6af6acff.png?v=1771885291", "Ukunda and Diani Beach")
page("/ukunda/", "Flights to Ukunda (Diani Beach) from Nairobi | Fly748",
     "Fly daily from Nairobi JKIA to Ukunda for Diani Beach with Fly748. See flight times, discover Ukunda and book your beach escape today.",
     img_url("Ukunda_810d5ed1-b1a2-4498-83b9-b68c6af6acff.png?v=1771885291", 1200), "Ukunda, Diani Beach",
     body, extra_schema=[schema], priority="0.9")

schedule_body = f"""<main id="main">
{page_hero("Flight Schedule", "MBS_UKUNDA.png?v=1772604816", "Fly748 route artwork for Mombasa and Ukunda", "Schedule")}
<section class="section"><div class="wrap prose">
<p class="lead">Scheduled flights from Nairobi JKIA (NBO) to Mombasa (MBA) and Ukunda (UKA). Times shown in local time (EAT). Schedules may change — confirm at booking.</p>
{sched_table("JKIA (NBO) – MOMBASA (MBA) SCHEDULE", "NBO → MBA", mba_times, "MBA → NBO")}
<div style="height:2rem"></div>
{sched_table("JKIA (NBO) – UKUNDA (UKA) SCHEDULE", "NBO → UKA", uka_times, "UKA → NBO")}
<div class="info-box"><strong>Booking:</strong> online, or on <a href="tel:+254700000000">{PHONE1}</a> (5:00AM – 10:00PM). Offices at JKIA Terminal 2 and Hangar 23, Wilson Airport.</div>
</div></section>
{other_dests("")}
</main>"""
page("/schedule/", "Fly748 Flight Schedule | Nairobi – Mombasa & Ukunda Times",
     "Fly748 schedule: Nairobi JKIA to Mombasa up to 3× daily and to Ukunda daily. Full flight times for every day of the week.",
     img_url("MBS_UKUNDA.png?v=1772604816", 1200), "Fly748 Mombasa and Ukunda routes",
     schedule_body, priority="0.9")

about_body = f"""<main id="main">
{page_hero("Who We Are", "Who_We_Are.jpg?v=1777943588", "Fly748 team and aircraft", "About Us")}
<section class="section"><div class="wrap prose">
<h2>Who We Are</h2>
<p>Fly748 is a Kenyan airline with a proud heritage and a clear purpose: to connect people and opportunity through safe, reliable travel. Backed by the operational strength of 748 Air Services, we deliver scheduled domestic flights shaped by a strong safety culture, professional crew, and service that feels personal.</p>
<p>We connect you to key destinations including Mombasa and Ukunda (Diani), so whether you are travelling for business, leisure, or a special moment, you can count on a journey that is smooth, confident, and on time.</p>
</div></section>
<section class="section section--sky"><div class="wrap">
<div class="grid grid-4">
<div class="feat">{feat_icon('clock')}<h3>Reliable Schedules</h3><p>Multiple daily flights between Nairobi, Mombasa and Ukunda.</p></div>
<div class="feat">{feat_icon('tag')}<h3>Affordable Fares</h3><p>Honest fares with Smart options for extra baggage.</p></div>
<div class="feat">{feat_icon('crew')}<h3>Experienced Crew</h3><p>Professional, proudly Kenyan crew on every flight.</p></div>
<div class="feat">{feat_icon('shield')}<h3>Safety First</h3><p>A strong safety culture across our fleet and operations.</p></div>
</div>
</div></section>
<section class="section"><div class="wrap">
<span class="eyebrow">Our Fleet</span>
<h2>Our Fleet</h2>
<p class="lead" style="margin-bottom:1.6rem">The company prides itself in owning aircraft of different types and specifications.</p>
<div class="spec-grid">{fleet_cards()}</div>
</div></section>
</main>"""
page("/about-us/", "About Fly748 | Kenyan Airline Connecting Nairobi, Mombasa & Diani",
     "Fly748 is a Kenyan airline backed by 748 Air Services, flying Bombardier Dash 8-Q400 and Cessna Grand Caravan aircraft between Nairobi, Mombasa and Ukunda.",
     img_url("Who_We_Are.jpg?v=1777943588", 1200), "Fly748 — Who We Are",
     about_body, priority="0.8")

fleet_body = f"""<main id="main">
{page_hero("Our Fleet", "Our_Fleet.jpg?v=1777943589", "Fly748 fleet", "Fleet")}
<section class="section"><div class="wrap">
<span class="eyebrow">Our Fleet</span>
<h2>Two aircraft types, one standard: safety</h2>
<p class="lead" style="margin-bottom:1.6rem">The company prides itself in owning aircraft of different types and specifications — the Bombardier Dash 8-Q400 for scheduled services and the flexible Cessna Grand Caravan for charters, groups and light cargo.</p>
<div class="spec-grid">{fleet_cards()}</div>
</div></section>
</main>"""
page("/fleet/", "Fly748 Fleet | Bombardier Dash 8-Q400 & Cessna Grand Caravan",
     "Meet the Fly748 fleet: Bombardier Dash 8-Q400 (72–78 seats) and Cessna Grand Caravan (12 passengers) — specifications, range and cruise speeds.",
     img_url("Our_Fleet.jpg?v=1777943589", 1200), "Fly748 fleet",
     fleet_body, priority="0.8")

csr_body = f"""<main id="main">
{page_hero("CSR", "Who_We_Are.jpg?v=1777943588", "Fly748 community support", "CSR")}
<section class="section"><div class="wrap prose">
<h2>Corporate Social Responsibility</h2>
<p>For Fly748 and 748 Air Services, giving back is part of how we fly. As a Kenyan airline connecting people and opportunity, we support the communities beneath our wings — through education, health access and support for young people pursuing careers in aviation.</p>
<h2>What we stand for</h2>
<ul>
<li><strong>Community first:</strong> partnerships that create real opportunities where we operate.</li>
<li><strong>Education &amp; aviation:</strong> encouraging the next generation of Kenyan aviators.</li>
<li><strong>Responsible flying:</strong> safe, reliable operations that respect the people and places we serve.</li>
</ul>
<p>Partner with us or request support: <a href="tel:+254700000000">{PHONE1}</a></p>
</div></section>
</main>"""
page("/csr/", "CSR | Fly748 Community Commitment",
     "Fly748 and 748 Air Services’ corporate social responsibility: community support, education and responsible flying across Kenya.",
     img_url("Who_We_Are.jpg?v=1777943588", 1200), "Fly748 CSR", csr_body, priority="0.6")

baggage_inner = """<h2>Baggage Allowance</h2>
<h3>Hand (cabin) baggage</h3>
<p>All passengers are permitted one (1) piece of hand baggage subject to the following limits:</p>
<ul><li>Maximum weight: <strong>5 kg</strong></li><li>Maximum dimensions: <strong>55 cm × 35 cm × 25 cm</strong></li></ul>
<p>Hand baggage exceeding these dimensions but within the allowable weight must be checked in as hold baggage and will attract the applicable charge.</p>
<h3>Checked (hold) baggage</h3>
<ul><li>Fly748 allows <strong>10 kg of checked baggage</strong> per passenger.</li>
<li><strong>Smart Fares</strong> allow up to <strong>23 kg</strong> of checked baggage per passenger.</li>
<li><strong>Infants</strong> not occupying a seat are not entitled to any baggage allowance.</li></ul>
<h3>Electrical and electronic devices</h3>
<ul><li>You must be able to <strong>activate electronic devices</strong> (laptops, cameras, CD players) at the security checkpoint.</li>
<li>Devices that cannot be activated must be placed in checked baggage.</li>
<li>Mobile phones must be switched off at all times during the flight.</li></ul>
<p>Permitted electronic devices onboard include voice recorders, calculators, laptop computers, handheld CD players, portable electronic games and photographic equipment.</p>
<h3>Restricted carry-on items</h3>
<p>For safety and security reasons, the following are not permitted in hand baggage and should be checked in: knives, swords and pocketknives; scissors and sharp or bladed objects; weapons such as batons, whips or stun guns; toy guns or gun-shaped items including handcuffs; sporting equipment (bats, golf clubs, hockey sticks, billiard cues); devices containing spillable batteries; liquids and aerosols exceeding <strong>100 ml</strong>; baby strollers; and any item deemed a security risk under local regulations.</p>
<p class="info-box"><strong>Note:</strong> items confiscated at the boarding gate by local authorities may not be returned. Permitted personal items include electronic devices, non-metallic nail files, and syringes/needles for personal medical use with needle guard in place, accompanied by medication in its original labeled container.</p>
<h3>For your convenience</h3>
<p>Verify hand baggage size, weight and quantity before the departure area — baggage sizers are available at check-in counters and departure hall entrances. Non-conforming hand baggage may be denied access to the departure area, requiring a return to the check-in counter.</p>
<div class="info-box"><strong>Important:</strong> un-booked or additional baggage is charged at a higher airport rate (double the published rates). Please book baggage in advance.</div>
<h2>Damaged Baggage Policy</h2>
<h3>Reporting damage on arrival</h3>
<p>If your baggage is damaged on arrival, report it <strong>immediately</strong> and sign the Damaged or Lost Baggage Form at the airport. Claims made later will not be accepted. Each case is reviewed individually.</p>
<p><strong>Not considered damage:</strong> scratches, scuffs, minor dents, and open or misaligned zippers are not eligible for compensation.</p>
<h3>Compensation limit</h3>
<p>Liability for damaged baggage will not exceed <strong>USD 100 per bag</strong>.</p>
<h3>Items not covered</h3>
<p>The company is not responsible for cash, credit cards, jewelry, cameras, computers or other valuables packed inside checked baggage — please carry valuables in your hand baggage.</p>"""
page("/baggage-policy/", "Fly748 Baggage Policy | Hand & Checked Baggage Allowance",
     "Fly748 baggage allowance: 5 kg cabin baggage (55×35×25 cm), 10 kg checked on standard fares and 23 kg on Smart Fares. Damaged baggage policy and restricted items.",
     img_url("suitcases-conveyor-belt-airport.jpg?v=1772416148", 1200), "Airport baggage conveyor",
     policy_body("Baggage Allowance", "suitcases-conveyor-belt-airport.jpg?v=1772416148", "Baggage at the airport", baggage_inner), priority="0.7")

minors_inner = """<h2>Who can travel?</h2>
<h3>Children aged 12 and above</h3>
<ul><li>Can book an <strong>adult ticket</strong></li><li>Can <strong>travel alone</strong> without any special service</li></ul>
<h3>Children under 12</h3>
<ul><li><strong>Ages 5–11:</strong> can travel alone using our <strong>Unaccompanied Minor Service</strong> (mandatory) — please contact us to book this service.</li>
<li><strong>Ages 2–4:</strong> must travel with an adult aged 16 or older.</li></ul>
<h2>Check-in &amp; airport assistance</h2>
<p>Our friendly ground staff will meet your child at check-in and guide them through a smooth, fast and stress-free process. Please ensure the adult bringing your child to the airport stays until the flight has taken off.</p>
<h2>Information needed when booking</h2>
<ul><li>Your child’s age</li>
<li>Names, addresses and phone numbers for parents, guardians and contact persons</li>
<li>Any special needs or requirements (e.g. allergies, medical needs)</li></ul>
<h2>Your child’s bags</h2>
<p>Your child’s luggage will receive special tags for quick identification, and our staff will help your child with their bags. We stay with your child until they are met by you or your designated representative in the arrivals hall.</p>
<h2>Keeping you updated</h2>
<p>We call both you and your child’s representative at departure and arrival, so you always know the expected arrival time. Please make sure someone you trust is arranged to meet your child at the destination airport.</p>
<div class="info-box">To book the Unaccompanied Minor Service, contact us at <a href="tel:+254700000000">0700000000</a> before travel.</div>"""
page("/unaccompanied-minors-policy/", "Fly748 Unaccompanied Minors Policy | Children Travelling Alone",
     "Fly748 unaccompanied minor service for ages 5–11, adult-ticket travel for 12+, and supervision rules for younger children. How we keep your child safe.",
     img_url("rear-view-girl-sitting-airport.jpg?v=1771246477", 1200), "Child travelling at the airport",
     policy_body("Unaccompanied Minors", "rear-view-girl-sitting-airport_04837cc1-2f27-48ff-a5c5-47876b0a4059.jpg?v=1772416281", "Young passenger at the airport", minors_inner), priority="0.7")

expectant_inner = """<h2>Before 28 weeks of pregnancy</h2>
<p>Expectant mothers below 28 weeks may travel <strong>without a doctor’s letter</strong>. However, they must inform the airline if they have any pregnancy-related complications, or are expecting multiple babies (twins or more).</p>
<h2>Between 28 and 34 weeks</h2>
<p>Expectant mothers in this stage may travel, but should inform the airline of any complications or multiple pregnancy. A <strong>doctor’s letter confirming fitness to fly is required once a passenger reaches 34 weeks</strong>.</p>
<h2>34 weeks and above</h2>
<p>A pregnant passenger who is 34 weeks or more must declare any complications or multiple pregnancy and provide a <strong>medical certificate</strong> stating she is fit to travel by air.</p>
<h2>Within 7 days of expected delivery</h2>
<p>Expectant mothers are <strong>not allowed to fly within 7 days</strong> of their estimated date of delivery.</p>
<div class="info-box"><strong>At check-in:</strong> if you do not have a doctor’s letter, you will be required to sign an indemnity form at the check-in counter before travelling.</div>
<p>Questions? Contact us at <a href="tel:+254700000000">0700000000</a>.</p>"""
page("/expectant-mothers-travel-policy/", "Fly748 Expectant Mothers’ Travel Policy | Pregnancy & Flying",
     "Fly748 pregnancy travel policy: no doctor’s letter under 28 weeks, fitness-to-fly certificate from 34 weeks, and no travel within 7 days of delivery.",
     img_url("envato-labs-image-edit_22.png?v=1772416796", 1200), "Expectant mother travelling",
     policy_body("Expectant Mothers’ Travel Policy", "envato-labs-image-edit_22.png?v=1772416796", "Expectant mother at the airport", expectant_inner), priority="0.7")

special_inner = """<h2>Travel support for passengers with special needs</h2>
<p>At Fly748, we are committed to providing comfortable and seamless travel for customers with special needs.</p>
<p>To help us serve you better, please let us know of any required assistance by contacting our Customer Care Team at least <strong>48 hours before departure</strong>. Providing this information in advance allows us to prepare and ensure you have the best possible experience with us.</p>
<h2>Use of personal wheelchairs &amp; mobility aids</h2>
<p>We welcome passengers travelling with their own wheelchairs or mobility aids. To help us prepare, kindly share the following details with our Customer Care team in advance on <a href="tel:+254700000000">0700000000</a>:</p>
<ul><li>Dimensions (length × width × height)</li><li>Total weight</li><li>Battery type (if applicable)</li></ul>
<p>Your equipment will be carefully handled and securely stowed in the aircraft hold, and our team will assist you throughout check-in and boarding.</p>
<h2>Battery guidelines</h2>
<ul><li>Wet cell or spillable batteries are not permitted for air travel.</li>
<li>Damaged or leaking batteries cannot be accepted.</li>
<li>Dry cell and gel (non-spillable) batteries are generally permitted.</li></ul>
<h3>Lithium-ion batteries</h3>
<ul><li>If built into the wheelchair and not easily removable, the battery may remain attached provided it is protected from accidental activation.</li>
<li>If removable, it must be carried in cabin baggage with terminals protected (covered or in protective packaging), within permitted limits (typically up to 300Wh, or two batteries up to 160Wh each).</li>
<li>Spare batteries must always travel in cabin baggage, not checked luggage.</li></ul>
<p>If you are unsure about your battery type, our Customer Care team will be happy to assist you before travelling.</p>
<h2>Pet policy</h2>
<p>At 748 Air Services, we understand that pets are part of the family. However, we are currently unable to transport pets or live animals on any of our flights — both in the cabin and as checked baggage. We kindly ask all passengers to make alternative travel arrangements for their pets before flying with us.</p>"""
page("/special-assistance/", "Fly748 Special Assistance & Pet Policy | Assisted Travel",
     "Fly748 special assistance policy: notify us 48 hours before departure, wheelchair and mobility-aid battery rules, and our pet travel policy.",
     img_url("059A8038.jpg?v=1772605622", 1200), "Assisted passenger boarding",
     policy_body("Special Assistance", "059A8038.jpg?v=1772605622", "Passenger assistance at Fly748", special_inner), priority="0.7")

firearms_inner = """<h2>Firearms &amp; weapons policy for passengers</h2>
<h3>Before you travel</h3>
<ul><li><strong>Declare your firearm or weapon</strong> to Airport Security and airline staff before check-in.</li>
<li>Firearms must be <strong>unloaded</strong>, with no ammunition in the chamber.</li>
<li>Ammunition must be packed separately in approved containers.</li></ul>
<h3>At the airport</h3>
<ul><li>Airport Security will inspect and verify that your weapon is safe and unloaded.</li>
<li>You will complete a firearm declaration form.</li>
<li>Once accepted, the firearm will be secured in the aircraft hold — never accessible to passengers.</li></ul>
<h3>What is allowed</h3>
<ul><li>Only small arms used for sporting or hunting.</li>
<li>Cartridges must meet UN standards (UN0012 / UN0014).</li>
<li>Weapons must be in a strong, secure case.</li></ul>
<h3>What is not allowed</h3>
<ul><li>Carrying any firearm or ammunition in the aircraft cabin unless you have official government authorization.</li>
<li>Ammunition or firearms that do not meet safety requirements.</li></ul>
<h3>On arrival</h3>
<p>A security officer will hand over the firearm to you at the destination, following verification procedures.</p>
<div class="info-box"><strong>Important:</strong> failure to declare a weapon may result in security action or travel disruption. All documentation is kept for regulatory compliance.</div>"""
page("/firearms-policy/", "Fly748 Firearms Policy | Declaring Firearms & Ammunition",
     "Fly748 firearms policy: declare before check-in, firearms unloaded and secured in the hold, UN-standard cartridges, and arrival verification.",
     img_url("480502084_2597240910478216_4316927080384464067_n.jpg?v=1771273676", 1200), "Passenger at airport security",
     policy_body("Firearms & Weapons Policy", "480502084_2597240910478216_4316927080384464067_n.jpg?v=1771273676", "Traveller with luggage at the airport", firearms_inner), priority="0.7")

press_body = f"""<main id="main">
{page_hero("Press Room", "Who_We_Are.jpg?v=1777943588", "Fly748 aircraft and crew", "Press Room")}
<section class="section"><div class="wrap prose">
<h2>Media enquiries</h2>
<p>Members of the press are welcome to contact the Fly748 team for interviews, images, fleet facts and route information.</p>
<div class="info-box"><strong>Press contact:</strong> <a href="tel:+254700000000">{PHONE1}</a></div>
<h2>About Fly748</h2>
<p>Fly748 is a Kenyan airline backed by the operational strength of 748 Air Services. We operate scheduled flights between Nairobi JKIA and Mombasa (up to three times daily) and Ukunda (Diani) daily, with a fleet of Bombardier Dash 8-Q400 and Cessna Grand Caravan aircraft.</p>
<h2>Brand assets</h2>
<p>For the Fly748 logo and approved photography, please call <a href="tel:+254700000000">{PHONE1}</a> and our team will share the press kit.</p>
</div></section>
</main>"""
page("/press-room/", "Fly748 Press Room | Media & Brand Assets",
     "Fly748 press room: media contact details, company facts, fleet information and brand assets for journalists and partners.",
     img_url("Who_We_Are.jpg?v=1777943588", 1200), "Fly748 press room", press_body, priority="0.6")

contact_body = f"""<main id="main">
{page_hero("Contact Us", "Home_21_433b92e3-e588-4be6-b315-4f59924588d8.png?v=1777944554", "Fly748 aircraft in flight", "Contact")}
<section class="section"><div class="wrap">
<div class="grid grid-2">
<div class="prose">
<h2>Fly748 offices</h2>
<p><strong>Fly 748 — Hangar 23, Wilson Airport</strong><br><strong>Fly 748 — JKIA, Terminal 2</strong></p>
<h2>Office lines</h2>
<p>Call Center: <a href="tel:+254700000000">{PHONE1}</a><br>
Call us from: 5:00AM – 10:00PM, daily.</p>
<h2>WhatsApp us</h2>
<p>Fastest replies: message us on WhatsApp at <a href="https://wa.me/254700000000" target="_blank" rel="noopener">{PHONE1}</a>.</p>
</div>
<div>
<div class="booking-card" style="border-radius:16px">
<form id="contactForm">
<h3 style="color:#fff">Send an enquiry</h3>
<div class="field" style="margin-bottom:12px"><label for="cfName">Your name</label><input id="cfName" type="text" required autocomplete="name"></div>
<div class="field" style="margin-bottom:12px"><label for="cfMsg">Message</label><input id="cfMsg" type="text" required placeholder="How can we help?"></div>
<button class="btn" type="submit" style="width:100%;justify-content:center">Send via WhatsApp</button>
<p class="booking-msg" id="cfMsg2" role="status"></p>
</form>
</div>
</div>
</div>
</div></section>
<script>
document.getElementById('contactForm').addEventListener('submit',function(e){{e.preventDefault();
var n=document.getElementById('cfName').value.trim(),m=document.getElementById('cfMsg').value.trim();
if(!n||!m){{document.getElementById('cfMsg2').textContent='Please enter your name and message.';return;}}
window.open('https://wa.me/254700000000?text='+encodeURIComponent('Hello Fly748, I am '+n+'. '+m),'_blank');}});
</script>
</main>"""
page("/contact/", "Contact Fly748 | Call Center +254 700 748 748 & WhatsApp",
     "Contact Fly748: call center 0700000000 (5AM–10PM). Offices at JKIA Terminal 2 and Wilson Airport Hangar 23.",
     img_url("Home_21_433b92e3-e588-4be6-b315-4f59924588d8.png?v=1777944554", 1200), "Fly748 contact",
     contact_body, priority="0.8")

book_body = f"""<main id="main">
{page_hero("Book Your Flight", "Home.jpg?v=1777943588", "Fly748 aircraft in the sky", "Book")}
<section class="section" style="padding-top:36px"><div class="wrap">
<p class="lead" style="text-align:center;margin:0 auto 1.6rem">Choose your flights on the <a href="/">homepage search</a>, then complete your booking below. We confirm availability and send secure payment details (M-Pesa, card or bank transfer) on WhatsApp before your ticket is issued.</p>
<form id="bkFlow" novalidate>
  <div class="bk-steps" role="tablist" aria-label="Booking steps">
    <div class="bk-tab active" id="bkTab1">1 · Passenger Details</div>
    <div class="bk-tab" id="bkTab2">2 · Review &amp; Confirm</div>
    <div class="bk-tab" id="bkTab3">3 · Confirmed</div>
  </div>

  <div class="bk-panel active" id="bkStep1">
    <div class="info-box" style="margin-top:0"><strong>Your flight:</strong> <span id="bkJourney">Nairobi → Mombasa</span> · <a href="/">Change search</a></div>
    <div class="bk-error" id="bkError" hidden></div>
    <div class="field"><label for="bkFullName">Full name *</label><input id="bkFullName" type="text" autocomplete="name" required placeholder="Passenger full name"></div>
    <div class="grid grid-2" style="gap:12px">
      <div class="field"><label for="bkPhone">Phone / WhatsApp *</label><input id="bkPhone" type="tel" autocomplete="tel" required placeholder="+254 …"></div>
      <div class="field"><label for="bkIdPass">ID / Passport number *</label><input id="bkIdPass" type="text" autocomplete="off" required placeholder="National ID or passport no."></div>
    </div>
    <div class="grid grid-2" style="gap:12px">
      <div class="field"><label for="bkBaggage">Extra baggage</label>
        <select id="bkBaggage"><option value="">Standard allowance (10 kg checked)</option>
        <option value="Extra 10 kg checked baggage">Add extra 10 kg checked baggage</option>
        <option value="Smart Fare — 23 kg checked baggage">Smart Fare — 23 kg checked baggage</option></select></div>
      <div class="field"><label for="bkPayment">Preferred payment</label>
        <select id="bkPayment"><option value="M-Pesa">M-Pesa</option><option value="Card">Card</option><option value="Bank transfer">Bank transfer</option><option value="">Advise me — send payment options</option></select></div>
    </div>
    <div class="field"><label for="bkNotes">Special requests</label><input id="bkNotes" type="text" placeholder="Assistance, unaccompanied minor, expectant mother…"></div>
    <div class="bk-actions"><span style="color:var(--muted);font-size:.88rem">Step 1 of 3 · All * fields required</span>
    <button type="button" class="btn" id="bkToReview">Review Booking →</button></div>
  </div>

  <div class="bk-panel" id="bkStep2">
    <h2 style="font-size:1.5rem">Review your booking</h2>
    <p class="lead" style="margin-bottom:1.2rem">Check the details below, then confirm on WhatsApp. Our reservations team confirms availability, the final fare and sends secure payment details — we only issue your ticket once payment is confirmed.</p>
    <div class="ticket" id="bkReview"></div>
    <div class="wa-preview">
      <div class="wa-preview-title">Message that will be sent to Fly748 on WhatsApp (+254 700 748 748)</div>
      <pre id="bkWaPreview">Your booking message will appear here.</pre>
    </div>
    <div class="bk-actions"><button type="button" class="btn-back" id="bkBack">← Back</button>
    <button type="button" class="btn-whatsapp" id="bkConfirm">Confirm on WhatsApp · Ask for Payment Details</button></div>
  </div>

  <div class="bk-panel" id="bkStep3">
    <div class="bk-done">
      <div class="tick" aria-hidden="true">✓</div>
      <h2 style="font-size:1.6rem">Booking enquiry ready</h2>
      <p style="color:var(--muted);max-width:520px;margin:0 auto 1.4rem">We opened WhatsApp with your booking message. Fly748 reservations will confirm availability and send the payment details — your ticket is issued once payment is confirmed. If WhatsApp didn’t open, call us on <a href="tel:+254700000000">{PHONE1}</a>.</p>
      <button type="button" class="btn-whatsapp" id="bkAgain">Make Another Booking</button>
      <p style="margin-top:1rem"><a href="/schedule/">View flight schedule</a> · <a href="/baggage-policy/">Baggage policy</a></p>
    </div>
  </div>
</form>
<div class="info-box" style="max-width:820px;margin:1.6rem auto 0"><strong>Prefer to talk?</strong> Call <a href="tel:+254700000000">{PHONE1}</a> (5:00AM – 10:00PM). Our offices are at JKIA Terminal 2 and Hangar 23, Wilson Airport.</div>
</div></section>
{other_dests("")}
<script src="/js/booking.js" defer></script>
</main>"""
page("/book/", "Book a Flight | Fly748 Nairobi to Mombasa & Ukunda",
     "Book Fly748 flights from Nairobi JKIA to Mombasa and Ukunda (Diani). Search flights, manage your booking, or call +254 700 748 748.",
     img_url("Home.jpg?v=1777943588", 1200), "Book with Fly748",
     book_body, priority="0.9")

terms_inner = """<h2>Terms &amp; Conditions</h2>
<p>By booking or travelling with Fly748, passengers agree to these conditions of carriage and our published travel policies, including the <a href="/baggage-policy/">Baggage Policy</a>, <a href="/unaccompanied-minors-policy/">Unaccompanied Minors Policy</a>, <a href="/expectant-mothers-travel-policy/">Expectant Mothers’ Travel Policy</a>, <a href="/special-assistance/">Special Assistance &amp; Pet Policy</a> and <a href="/firearms-policy/">Firearms Policy</a>.</p>
<h2>Booking &amp; payment</h2>
<ul><li>A booking is confirmed once payment is received and a booking reference issued.</li>
<li>Please check passenger names match your travel documents exactly.</li>
<li>Fares, schedules and services may change until ticketed.</li></ul>
<h2>Travel documents</h2>
<ul><li>Passengers must carry valid identification and any visas or permits required for travel.</li>
<li>Children travelling alone or with one parent may be asked for supporting documentation.</li></ul>
<h2>Delays &amp; cancellations</h2>
<p>Fly748 may delay, reschedule or cancel flights due to weather, operational or safety reasons. We will always aim to rebook affected passengers on the next available service. Schedules shown on this website are indicative and may change without notice.</p>
<h2>Liability</h2>
<p>Carriage is subject to applicable Kenyan aviation regulations and the Montreal Convention where applicable. Full conditions of carriage are available from our customer desk — call <a href="tel:+254700000000">0700000000</a>.</p>"""
page("/terms-and-conditions/", "Terms & Conditions | Fly748",
     "Fly748 terms and conditions of carriage — bookings, travel documents, delays and liability. Read before you fly with Fly748.",
     img_url("Home.jpg?v=1777943588", 1200), "Fly748 terms",
     policy_body("Terms & Conditions", "Home.jpg?v=1777943588", "Fly748 aircraft in flight", terms_inner), priority="0.5")

privacy_inner = """<h2>Privacy Policy</h2>
<p>Fly748 respects your privacy. This policy explains what personal data we collect when you book or enquire, and how we use it.</p>
<h2>Data we collect</h2>
<ul><li>Booking details: passenger names, contact phone/email, travel dates and routes.</li>
<li>Enquiry messages sent by phone, email, WhatsApp or our website forms.</li>
<li>Technical data such as pages visited, used to improve our website.</li></ul>
<h2>How we use it</h2>
<ul><li>To process bookings, send confirmations and service messages.</li>
<li>To assist with special needs, unaccompanied minors and travel requests.</li>
<li>To comply with aviation security and regulatory requirements.</li></ul>
<h2>Sharing</h2>
<p>We do not sell personal data. We share only the information needed with airports, handlers and regulators to operate your flight safely.</p>
<h2>Your rights</h2>
<p>You may request access to, correction of, or deletion of your personal data at any time by calling <a href="tel:+254700000000">0700000000</a>.</p>"""
page("/privacy-policy/", "Privacy Policy | Fly748",
     "How Fly748 collects, uses and protects your personal data when you book flights or contact us. Your privacy rights explained.",
     img_url("Home.jpg?v=1777943588", 1200), "Fly748 privacy",
     policy_body("Privacy Policy", "Home.jpg?v=1777943588", "Fly748 aircraft in flight", privacy_inner), priority="0.5")

group_inner = """<h2>Group Fare Policy</h2>
<p>Travelling with a group? Fly748 offers group arrangements for teams, schools, events and family travel between Nairobi, Mombasa and Ukunda.</p>
<h2>How group fares work</h2>
<ul><li>Groups of 10 or more passengers travelling together on the same flights may qualify for group fares.</li>
<li>Group bookings are confirmed once payment is received for the full group.</li>
<li>Passenger names can be finalized closer to travel, subject to availability.</li></ul>
<h2>Book a group</h2>
<p>Call <a href="tel:+254700000000">0700000000</a> with your route, dates and passenger count and we’ll prepare a quotation.</p>"""
page("/group-fare-policy/", "Group Fare Policy | Fly748 Group Travel",
     "Fly748 group fare policy: discounted group travel for 10+ passengers between Nairobi, Mombasa and Ukunda. Get a group quotation today.",
     img_url("Home.jpg?v=1777943588", 1200), "Fly748 group travel",
     policy_body("Group Fare Policy", "Home.jpg?v=1777943588", "Fly748 aircraft in flight", group_inner), priority="0.6")

rewards_inner = """<h2>Fly748 Rewards Terms &amp; Conditions</h2>
<p>Fly748 Rewards recognises our regular travellers. Benefits and joining arrangements may vary by campaign; joining is free unless stated otherwise.</p>
<h2>How it works</h2>
<ul><li>Members earn recognition on qualifying Fly748 scheduled flights booked under their name.</li>
<li>Rewards and offers are personal, non-transferable and subject to availability.</li>
<li>Fly748 may vary, pause or end the programme with reasonable notice.</li></ul>
<h2>Fair use</h2>
<ul><li>Accounts may not be shared or used commercially without Fly748 approval.</li>
<li>Abuse of the programme may result in removal of benefits.</li></ul>
<p>Questions? Contact us on <a href="tel:+254700000000">0700000000</a>.</p>"""
page("/fly748-rewards-terms-conditions/", "Fly748 Rewards Terms & Conditions",
     "Terms and conditions for Fly748 Rewards — how members earn, redeem and keep their benefits.", 
     img_url("Home.jpg?v=1777943588", 1200), "Fly748 Rewards",
     policy_body("Fly748 Rewards Terms & Conditions", "Home.jpg?v=1777943588", "Fly748 aircraft in flight", rewards_inner), priority="0.5")

# ---------------- sitemap / robots / headers ----------------
def build_sitemap():
    entries = []
    for path, image, priority in PAGES:
        loc = SITE + path
        imgs = ""
        if path in ("/", "/mombasa/", "/ukunda/", "/fleet/", "/schedule/"):
            imgs = f"<image:image><image:loc>{esc(image)}</image:loc></image:image>"
        entries.append(
            f"<url><loc>{esc(loc)}</loc><lastmod>{LASTMOD}</lastmod><changefreq>weekly</changefreq><priority>{priority}</priority>{imgs}</url>")
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
           'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
           + "\n".join(entries) + "\n</urlset>\n")
    (ROOT / "sitemap.xml").write_text(xml, encoding="utf-8")
    print("wrote sitemap.xml with", len(PAGES), "urls")


build_sitemap()
(ROOT / "robots.txt").write_text(
    f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
(ROOT / "_headers").write_text(
    "/*\n"
    "  X-Content-Type-Options: nosniff\n"
    "  Referrer-Policy: strict-origin-when-cross-origin\n"
    "  X-Frame-Options: SAMEORIGIN\n"
    "/css/*\n  Cache-Control: public, max-age=604800\n"
    "/js/*\n  Cache-Control: public, max-age=604800\n"
    "/images/*\n  Cache-Control: public, max-age=2592000, immutable\n", encoding="utf-8")
(ROOT / "manifest.webmanifest").write_text(json.dumps({
    "name": "Fly748", "short_name": "Fly748", "start_url": "/", "display": "standalone",
    "background_color": "#0094d9", "theme_color": "#0094d9",
    "icons": [{"src": "/favicon.png", "sizes": "64x64", "type": "image/png"}],
}, indent=2), encoding="utf-8")
(ROOT / "_redirects").write_text(
    "/pages/mombasa /mombasa/ 301\n"
    "/pages/ukunda /ukunda/ 301\n"
    "/pages/schedule /schedule/ 301\n"
    "/pages/about-us /about-us/ 301\n"
    "/pages/csr /csr/ 301\n"
    "/pages/baggage-policy /baggage-policy/ 301\n"
    "/pages/unaccompanied-minors-policy /unaccompanied-minors-policy/ 301\n"
    "/pages/expectant-mothers-travel-policy /expectant-mothers-travel-policy/ 301\n"
    "/pages/special-assistance /special-assistance/ 301\n"
    "/pages/firearms-policy /firearms-policy/ 301\n"
    "/pages/press-room /press-room/ 301\n"
    "/pages/contact /contact/ 301\n"
    "/pages/terms-and-conditions /terms-and-conditions/ 301\n"
    "/pages/privacy-policy /privacy-policy/ 301\n"
    "/pages/group-fare-policy /group-fare-policy/ 301\n"
    "/pages/fly748-rewards-terms-conditions /fly748-rewards-terms-conditions/ 301\n"
    "/pages/maasai-mara /ukunda/ 301\n", encoding="utf-8")
print("done:", len(PAGES), "pages")
