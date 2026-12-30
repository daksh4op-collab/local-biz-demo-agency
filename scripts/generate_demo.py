#!/usr/bin/env python3
"""Generate tailored, mobile-first demo websites for local business leads."""

from __future__ import annotations

import argparse
import csv
import html
import re
from pathlib import Path

NICHE_CONFIG: dict[str, dict[str, object]] = {
    "clinic": {
        "accent": "#0f766e",
        "accent_soft": "#ccfbf1",
        "tagline": "Trusted Care & Easy Appointment Booking",
        "cta": "Book Appointment on WhatsApp",
        "hours": "Mon–Sat: 9:30 AM – 8:00 PM",
        "services": [
            ("Same-Day Consultations", "Clear diagnosis, transparent pricing, and minimal wait times."),
            ("Preventive Checkups", "Routine screenings and personalized care plans for families."),
            ("Instant WhatsApp Booking", "Confirm or reschedule your slot in under 30 seconds."),
        ],
    },
    "salon": {
        "accent": "#9d174d",
        "accent_soft": "#fce7f3",
        "tagline": "Signature Styling, Grooming & Self-Care",
        "cta": "Reserve Your Slot on WhatsApp",
        "hours": "Tue–Sun: 10:00 AM – 8:30 PM",
        "services": [
            ("Haircut & Styling", "Precision cuts, blowouts, and occasion styling tailored to you."),
            ("Skin & Facial Rituals", "Hygienic treatments using dermatologist-tested products."),
            ("Bridal & Party Packages", "Custom pre-bookable grooming and makeover sessions."),
        ],
    },
    "fitness": {
        "accent": "#c2410c",
        "accent_soft": "#ffedd5",
        "tagline": "Strength, Conditioning & Guided Coaching",
        "cta": "Book a Free Trial on WhatsApp",
        "hours": "Mon–Sat: 5:30 AM – 10:00 PM",
        "services": [
            ("Personal Training", "Structured strength and fat-loss programs with weekly tracking."),
            ("Group Conditioning", "High-energy small-group sessions for all fitness levels."),
            ("Trial Pass Booking", "Lock in an introductory walkthrough and assessment via WhatsApp."),
        ],
    },
    "cafe": {
        "accent": "#92400e",
        "accent_soft": "#fef3c7",
        "tagline": "Fresh Brews, Artisan Bites & Cozy Seating",
        "cta": "Order or Reserve Table on WhatsApp",
        "hours": "Daily: 8:30 AM – 11:00 PM",
        "services": [
            ("Freshly Roasted Coffee", "Handcrafted espresso, pour-overs, and cold brews made to order."),
            ("All-Day Kitchen & Bakes", "Warm sourdough sandwiches, pastries, and light plates."),
            ("Quick Pickup & Pre-Orders", "Skip the queue by messaging your order ahead on WhatsApp."),
        ],
    },
    "coaching": {
        "accent": "#1d4ed8",
        "accent_soft": "#dbeafe",
        "tagline": "Focused Mentorship & Measurable Results",
        "cta": "Book a Demo Class on WhatsApp",
        "hours": "Mon–Sat: 8:00 AM – 8:00 PM",
        "services": [
            ("Small-Batch Classes", "Personal attention and doubt-clearing in focused cohorts."),
            ("Weekly Assessments", "Regular progress tests with clear parent/student feedback."),
            ("Free Counselling Call", "Schedule a 15-minute level check directly on WhatsApp."),
        ],
    },
}

DEFAULT_NICHE = {
    "accent": "#0f766e",
    "accent_soft": "#ccfbf1",
    "tagline": "Reliable Local Service & Fast Booking",
    "cta": "Message Us on WhatsApp",
    "hours": "Mon–Sat: 9:30 AM – 8:00 PM",
    "services": [
        ("Quality Local Service", "Friendly, dependable support trusted by nearby customers."),
        ("Transparent Pricing", "Upfront estimates with zero hidden charges."),
        ("Direct WhatsApp Support", "Instant answers, quotes, and appointment confirmation."),
    ],
}


def wa_link(phone: str, business_name: str) -> str:
    """Build a WhatsApp deep link when a 10+ digit phone exists."""
    digits = re.sub(r"\D", "", phone)
    if len(digits) == 10:
        digits = f"91{digits}"
    if len(digits) < 10:
        return "#contact"
    msg = f"Hi {business_name}, I found your page and would like to book an appointment / inquire."
    from urllib.parse import quote

    return f"https://wa.me/{digits}?text={quote(msg)}"


def maps_link(lead: dict[str, str]) -> str:
    """Build a Google Maps search or coordinate link."""
    lat, lon = lead.get("lat", ""), lead.get("lon", "")
    if lat and lon:
        return f"https://www.google.com/maps/search/?api=1&query={lat},{lon}"
    from urllib.parse import quote

    q = f"{lead.get('name', '')} {lead.get('address', '')}".strip()
    return f"https://www.google.com/maps/search/?api=1&query={quote(q)}"


def render_demo_html(lead: dict[str, str]) -> str:
    """Render a self-contained responsive HTML preview page for a single lead."""
    cfg = NICHE_CONFIG.get(lead.get("niche", ""), DEFAULT_NICHE)
    name = html.escape(lead["name"])
    locality = html.escape(lead.get("locality") or lead.get("city") or "Your Area")
    city = html.escape(lead.get("city") or "")
    address = html.escape(lead.get("address") or f"{locality}, {city}".strip(", "))
    phone_display = html.escape(lead.get("phone") or "Available on request")
    tagline = html.escape(str(cfg["tagline"]))
    cta_label = html.escape(str(cfg["cta"]))
    hours = html.escape(str(cfg["hours"]))
    accent = str(cfg["accent"])
    accent_soft = str(cfg["accent_soft"])

    wa_href = html.escape(wa_link(lead.get("phone", ""), lead["name"]))
    map_href = html.escape(maps_link(lead))

    cards_html = "\n".join(
        f"""        <div class="card">
          <h3>{html.escape(title)}</h3>
          <p>{html.escape(desc)}</p>
        </div>"""
        for title, desc in cfg["services"]  # type: ignore[index]
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{name} | {locality}</title>
  <style>
    :root {{
      --accent: {accent};
      --accent-soft: {accent_soft};
      --ink: #0f172a;
      --muted: #475569;
      --bg: #f8fafc;
      --card: #ffffff;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      color: var(--ink);
      background: var(--bg);
      line-height: 1.6;
    }}
    .preview-banner {{
      background: #0f172a;
      color: #f8fafc;
      text-align: center;
      font-size: 0.85rem;
      padding: 0.55rem 1rem;
    }}
    .wrap {{ max-width: 960px; margin: 0 auto; padding: 0 1.25rem; }}
    header {{
      background: var(--card);
      border-bottom: 1px solid #e2e8f0;
      padding: 1rem 0;
    }}
    .nav {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 1rem;
      flex-wrap: wrap;
    }}
    .brand {{ font-weight: 700; font-size: 1.15rem; }}
    .badge {{
      background: var(--accent-soft);
      color: var(--accent);
      font-weight: 600;
      font-size: 0.8rem;
      padding: 0.3rem 0.7rem;
      border-radius: 999px;
    }}
    .hero {{
      padding: 3.5rem 0 2.75rem;
    }}
    .hero h1 {{
      font-size: clamp(1.9rem, 4vw, 2.75rem);
      line-height: 1.15;
      margin: 0.8rem 0 1rem;
    }}
    .hero p {{
      color: var(--muted);
      font-size: 1.08rem;
      max-width: 640px;
      margin-bottom: 1.6rem;
    }}
    .actions {{ display: flex; gap: 0.85rem; flex-wrap: wrap; }}
    .btn {{
      display: inline-block;
      text-decoration: none;
      font-weight: 600;
      padding: 0.85rem 1.35rem;
      border-radius: 10px;
      transition: transform 0.15s ease;
    }}
    .btn:hover {{ transform: translateY(-1px); }}
    .btn-primary {{ background: var(--accent); color: #ffffff; }}
    .btn-secondary {{
      background: var(--card);
      color: var(--ink);
      border: 1px solid #cbd5e1;
    }}
    section {{ padding: 2.25rem 0; }}
    .section-title {{ font-size: 1.4rem; margin-bottom: 1.1rem; }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
      gap: 1rem;
    }}
    .card {{
      background: var(--card);
      border: 1px solid #e2e8f0;
      border-radius: 14px;
      padding: 1.35rem;
    }}
    .card h3 {{ font-size: 1.05rem; margin-bottom: 0.45rem; }}
    .card p {{ color: var(--muted); font-size: 0.95rem; }}
    .contact-box {{
      background: var(--card);
      border: 1px solid #e2e8f0;
      border-radius: 16px;
      padding: 1.6rem;
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 1.2rem;
    }}
    .label {{ font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); }}
    .val {{ font-weight: 600; margin-top: 0.25rem; }}
    footer {{
      padding: 2rem 0 2.5rem;
      color: var(--muted);
      font-size: 0.85rem;
      text-align: center;
    }}
  </style>
</head>
<body>
  <div class="preview-banner">
    Live Website Preview prepared for <strong>{name}</strong> ({locality})
  </div>

  <header>
    <div class="wrap nav">
      <div class="brand">{name}</div>
      <span class="badge">{locality}{f", {city}" if city and city.lower() != locality.lower() else ""}</span>
    </div>
  </header>

  <main class="wrap">
    <section class="hero">
      <span class="badge">{tagline}</span>
      <h1>Welcome to {name}</h1>
      <p>
        Serving {locality} with reliable, customer-first care. View our key services, check timings,
        and reach us directly on WhatsApp in one tap.
      </p>
      <div class="actions">
        <a class="btn btn-primary" href="{wa_href}" target="_blank" rel="noopener">{cta_label}</a>
        <a class="btn btn-secondary" href="{map_href}" target="_blank" rel="noopener">Get Directions</a>
      </div>
    </section>

    <section>
      <h2 class="section-title">How We Can Help</h2>
      <div class="grid">
{cards_html}
      </div>
    </section>

    <section id="contact">
      <h2 class="section-title">Visit or Contact Us</h2>
      <div class="contact-box">
        <div>
          <div class="label">Address</div>
          <div class="val">{address}</div>
        </div>
        <div>
          <div class="label">Phone / WhatsApp</div>
          <div class="val">{phone_display}</div>
        </div>
        <div>
          <div class="label">Typical Hours</div>
          <div class="val">{hours}</div>
        </div>
      </div>
    </section>
  </main>

  <footer>
    &copy; {name} &middot; {locality}
  </footer>
</body>
</html>
"""


def render_index_html(leads: list[dict[str, str]]) -> str:
    """Render a portfolio index listing all generated demo previews."""
    rows = "\n".join(
        f'<li><a href="demos/{html.escape(l["slug"])}/">{html.escape(l["name"])}</a> '
        f'<span>({html.escape(l["niche"])} &middot; {html.escape(l["locality"])})</span></li>'
        for l in leads
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Local Business Web Previews</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; max-width: 760px; margin: 3rem auto; padding: 0 1.25rem; color: #0f172a; }}
    h1 {{ margin-bottom: 0.5rem; }}
    p {{ color: #475569; margin-bottom: 1.5rem; }}
    ul {{ list-style: none; display: grid; gap: 0.75rem; }}
    li {{ padding: 0.9rem 1rem; border: 1px solid #e2e8f0; border-radius: 10px; }}
    a {{ font-weight: 600; color: #0f766e; text-decoration: none; }}
    span {{ color: #64748b; font-size: 0.9rem; }}
  </style>
</head>
<body>
  <h1>Live Website Previews</h1>
  <p>Custom mobile-first landing pages ready for local businesses.</p>
  <ul>
    {rows}
  </ul>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate demo HTML previews from leads.csv.")
    parser.add_argument("--leads", default="data/leads.csv")
    parser.add_argument("--out-dir", default="docs")
    parser.add_argument("--limit", type=int, default=20)
    args = parser.parse_args()

    leads_path = Path(args.leads)
    if not leads_path.exists():
        raise SystemExit(f"Leads file not found: {leads_path}")

    with leads_path.open("r", newline="", encoding="utf-8") as fh:
        leads = list(csv.DictReader(fh))[: args.limit]

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for lead in leads:
        demo_dir = out_dir / "demos" / lead["slug"]
        demo_dir.mkdir(parents=True, exist_ok=True)
        (demo_dir / "index.html").write_text(render_demo_html(lead), encoding="utf-8")

    (out_dir / "index.html").write_text(render_index_html(leads), encoding="utf-8")
    print(f"Generated {len(leads)} demo sites in {out_dir / 'demos'}.")


if __name__ == "__main__":
    main()
