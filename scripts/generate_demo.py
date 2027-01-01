#!/usr/bin/env python3
"""Generate rich, interactive, mobile-first demo websites for local business leads."""

from __future__ import annotations

import argparse
import csv
import html
import re
from pathlib import Path
from urllib.parse import quote

NICHE_CONFIG: dict[str, dict[str, object]] = {
    "clinic": {
        "accent": "#0f766e",
        "accent_dark": "#115e59",
        "accent_soft": "#ccfbf1",
        "hero_bg": "linear-gradient(135deg, #042f2e 0%, #0f766e 100%)",
        "label": "Healthcare & Clinic",
        "tagline": "Trusted Care & Instant WhatsApp Appointments",
        "cta": "Book Appointment",
        "hours": "Mon–Sat · 9:30 AM – 8:00 PM",
        "highlights": [("Same-Day Slots", "Quick confirmations"), ("Verified Care", "Experienced doctors"), ("Zero Wait", "Pre-book on WhatsApp")],
        "services": [
            ("General Consultation", "₹400+", "Thorough diagnosis, clear prescriptions, and follow-up guidance."),
            ("Preventive Health Check", "₹999+", "Routine screenings, vitals, and personalized wellness advice."),
            ("Follow-Up & Reports", "15 mins", "Fast review of lab reports and treatment adjustments."),
            ("Family Care Plans", "Custom", "Dedicated support for children, adults, and seniors."),
        ],
        "faqs": [
            ("How do I confirm an appointment?", "Pick your preferred service and time slot below to send a pre-filled WhatsApp request directly to our reception desk."),
            ("Are walk-ins accepted?", "Yes, walk-ins are welcome during clinic hours, though pre-booked WhatsApp slots get priority."),
        ],
    },
    "salon": {
        "accent": "#9d174d",
        "accent_dark": "#831843",
        "accent_soft": "#fce7f3",
        "hero_bg": "linear-gradient(135deg, #500724 0%, #9d174d 100%)",
        "label": "Salon, Hair & Beauty",
        "tagline": "Signature Styling, Grooming & Self-Care",
        "cta": "Reserve Your Slot",
        "hours": "Tue–Sun · 10:00 AM – 8:30 PM",
        "highlights": [("Hygienic Studio", "Sanitized tools"), ("Top Stylists", "Tailored looks"), ("Instant Booking", "1-tap WhatsApp")],
        "services": [
            ("Precision Haircut & Wash", "₹499+", "Consultation, cut, blow-dry, and styling matched to your face shape."),
            ("Glow Facial & Skin Ritual", "₹1,299+", "Gentle cleansing, exfoliation, and hydration with tested products."),
            ("Hair Spa & Keratin Care", "₹1,499+", "Deep nourishment and frizz control for long-lasting shine."),
            ("Bridal & Event Makeover", "Custom", "Trial sessions and full party/bridal grooming packages."),
        ],
        "faqs": [
            ("Should I book ahead for weekends?", "Yes, weekend slots fill up quickly—select your service below to lock in a time on WhatsApp."),
            ("Do you offer bridal or group packages?", "Yes, message us your event date and requirements for a custom quote."),
        ],
    },
    "fitness": {
        "accent": "#c2410c",
        "accent_dark": "#9a3412",
        "accent_soft": "#ffedd5",
        "hero_bg": "linear-gradient(135deg, #431407 0%, #c2410c 100%)",
        "label": "Gym & Fitness Studio",
        "tagline": "Strength, Conditioning & Guided Coaching",
        "cta": "Book a Free Trial",
        "hours": "Mon–Sat · 5:30 AM – 10:00 PM",
        "highlights": [("Free Trial Pass", "Visit before joining"), ("Guided Coaching", "Form & progress checks"), ("Flexible Batches", "Morning & evening")],
        "services": [
            ("1-Day Trial & Assessment", "Free", "Tour the facility, meet a coach, and get a baseline fitness check."),
            ("Monthly Membership", "₹1,500+", "Full access to strength, cardio, and functional training zones."),
            ("Personal Transformation", "Custom", "1-on-1 coaching with weekly workout and nutrition check-ins."),
            ("Small-Group Conditioning", "45 mins", "High-energy circuit and mobility sessions for every level."),
        ],
        "faqs": [
            ("Can beginners join?", "Absolutely. Every new member gets an orientation and starter routine tailored to their fitness level."),
            ("How do I book a trial session?", "Use the booking form below to pick a morning or evening slot via WhatsApp."),
        ],
    },
    "cafe": {
        "accent": "#92400e",
        "accent_dark": "#78350f",
        "accent_soft": "#fef3c7",
        "hero_bg": "linear-gradient(135deg, #451a03 0%, #92400e 100%)",
        "label": "Café, Coffee & Bakes",
        "tagline": "Fresh Brews, Artisan Bites & Cozy Seating",
        "cta": "Reserve Table / Pre-Order",
        "hours": "Daily · 8:30 AM – 11:00 PM",
        "highlights": [("Freshly Brewed", "Specialty coffee"), ("All-Day Menu", "Bakes & snacks"), ("Quick Pre-Order", "Skip the wait")],
        "services": [
            ("Specialty Coffee & Cold Brews", "₹180+", "Freshly ground espresso, pour-overs, and signature iced blends."),
            ("Artisan Sandwiches & Bowls", "₹260+", "Made-to-order sourdough melts, wraps, and wholesome plates."),
            ("Fresh Pastries & Desserts", "₹160+", "Daily small-batch bakes paired with your favorite brew."),
            ("Table & Group Pre-Orders", "Instant", "Reserve seating or send takeaway orders ahead on WhatsApp."),
        ],
        "faqs": [
            ("Can I pre-order for quick pickup?", "Yes—choose your items and pickup time in the form below to send your order directly on WhatsApp."),
            ("Do you accept group table bookings?", "Yes, message us your party size and preferred time slot."),
        ],
    },
    "coaching": {
        "accent": "#1d4ed8",
        "accent_dark": "#1e40af",
        "accent_soft": "#dbeafe",
        "hero_bg": "linear-gradient(135deg, #172554 0%, #1d4ed8 100%)",
        "label": "Academy & Learning Center",
        "tagline": "Focused Mentorship & Measurable Results",
        "cta": "Book a Demo Class",
        "hours": "Mon–Sat · 8:00 AM – 8:00 PM",
        "highlights": [("Small Batches", "Personal attention"), ("Weekly Tests", "Progress tracking"), ("Free Demo", "Try before enrolling")],
        "services": [
            ("Free Demo & Counselling", "Free", "15-minute level assessment and batch recommendation."),
            ("Foundation & School Batches", "Monthly", "Concept clarity, doubt sessions, and structured homework."),
            ("Exam & Skill Intensive", "Cohort", "Focused practice tests with mentor feedback."),
            ("Weekend Workshop Track", "Flexible", "Designed for busy students and working learners."),
        ],
        "faqs": [
            ("Can I attend a trial class before enrolling?", "Yes, pick a preferred batch timing below to book a free demo class on WhatsApp."),
            ("How big are the batches?", "We keep batch sizes small so every student gets individual doubt resolution."),
        ],
    },
    "service": {
        "accent": "#0369a1",
        "accent_dark": "#075985",
        "accent_soft": "#e0f2fe",
        "hero_bg": "linear-gradient(135deg, #0c4a6e 0%, #0369a1 100%)",
        "label": "Local Business & Services",
        "tagline": "Trusted Local Quality & Fast WhatsApp Support",
        "cta": "Send Inquiry",
        "hours": "Mon–Sat · 9:30 AM – 8:00 PM",
        "highlights": [("Fast Response", "Direct on WhatsApp"), ("Transparent Quotes", "Clear pricing"), ("Bengaluru Local", "Verified location")],
        "services": [
            ("Core Products & Services", "Popular", "Explore our flagship offerings tailored for Bengaluru customers."),
            ("Custom Quotes & Orders", "Instant", "Share your exact requirement on WhatsApp for quick pricing."),
            ("Walk-In & Scheduled Visits", "Flexible", "Visit our store/office or book a convenient time slot ahead."),
            ("Support & After-Sales", "Dedicated", "Direct phone and WhatsApp assistance whenever you need help."),
        ],
        "faqs": [
            ("How quickly do you reply to inquiries?", "Tap the WhatsApp form below with your requirement and our team responds promptly during business hours."),
            ("Can I visit your location directly?", "Yes, tap Open in Google Maps below for exact directions and timings."),
        ],
    },
}

DEFAULT_NICHE = NICHE_CONFIG["service"]


def wa_digits(phone: str) -> str:
    """Normalize phone into WhatsApp digits when valid."""
    digits = re.sub(r"\D", "", phone)
    if len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    if len(digits) == 10:
        digits = f"91{digits}"
    return digits if len(digits) >= 10 else ""


def maps_link(lead: dict[str, str]) -> str:
    """Build a Google Maps search or coordinate link."""
    lat, lon = lead.get("lat", ""), lead.get("lon", "")
    if lat and lon:
        return f"https://www.google.com/maps/search/?api=1&query={lat},{lon}"
    q = f"{lead.get('name', '')} {lead.get('address', '')}".strip()
    return f"https://www.google.com/maps/search/?api=1&query={quote(q)}"


def render_demo_html(lead: dict[str, str]) -> str:
    """Render an interactive, responsive HTML preview page for a single lead."""
    cfg = NICHE_CONFIG.get(lead.get("niche", ""), DEFAULT_NICHE)
    name = html.escape(lead["name"])
    locality = html.escape(lead.get("locality") or lead.get("city") or "Bengaluru")
    city = html.escape(lead.get("city") or "Bengaluru")
    address = html.escape(lead.get("address") or f"{locality}, {city}")
    phone_raw = lead.get("phone") or ""
    phone_display = html.escape(phone_raw or "Available on request")
    digits = wa_digits(phone_raw)
    wa_msg = f"Hi {lead['name']}, I visited your website and would like to inquire."
    base_wa = f"https://wa.me/{digits}?text={quote(wa_msg)}" if digits else "#book"
    tel_clean = re.sub(r"[^\d+]", "", phone_raw)
    tel_href = f"tel:{tel_clean}" if phone_raw else "#contact"
    map_href = html.escape(maps_link(lead))

    accent = str(cfg["accent"])
    accent_dark = str(cfg["accent_dark"])
    accent_soft = str(cfg["accent_soft"])
    hero_bg = str(cfg["hero_bg"])
    label = html.escape(str(cfg["label"]))
    tagline = html.escape(str(cfg["tagline"]))
    cta_label = html.escape(str(cfg["cta"]))
    hours = html.escape(str(cfg["hours"]))

    highlights_html = "\n".join(
        f"""        <div class="stat">
          <strong>{html.escape(title)}</strong>
          <span>{html.escape(sub)}</span>
        </div>"""
        for title, sub in cfg["highlights"]  # type: ignore[index]
    )

    services_html = "\n".join(
        f"""        <div class="svc-card">
          <div class="svc-top">
            <h3>{html.escape(title)}</h3>
            <span class="price-pill">{html.escape(price)}</span>
          </div>
          <p>{html.escape(desc)}</p>
        </div>"""
        for title, price, desc in cfg["services"]  # type: ignore[index]
    )

    service_options = "\n".join(
        f'              <option value="{html.escape(title)}">{html.escape(title)}</option>'
        for title, _, _ in cfg["services"]  # type: ignore[index]
    )

    faqs_html = "\n".join(
        f"""      <details class="faq-item">
        <summary>{html.escape(q)}</summary>
        <p>{html.escape(a)}</p>
      </details>"""
        for q, a in cfg["faqs"]  # type: ignore[index]
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{name} · {locality}</title>
  <style>
    :root {{
      --accent: {accent};
      --accent-dark: {accent_dark};
      --accent-soft: {accent_soft};
      --ink: #0f172a;
      --muted: #475569;
      --bg: #f8fafc;
      --card: #ffffff;
      --border: #e2e8f0;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      color: var(--ink);
      background: var(--bg);
      line-height: 1.6;
      padding-bottom: 4.5rem;
    }}
    .preview-bar {{
      background: #0f172a;
      color: #e2e8f0;
      font-size: 0.8rem;
      padding: 0.6rem 1rem;
      text-align: center;
    }}
    .preview-bar strong {{ color: #ffffff; }}
    .wrap {{ max-width: 1020px; margin: 0 auto; padding: 0 1.25rem; }}
    header {{
      position: sticky;
      top: 0;
      z-index: 20;
      background: rgba(255, 255, 255, 0.94);
      backdrop-filter: blur(10px);
      border-bottom: 1px solid var(--border);
    }}
    .nav {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 1rem;
      padding: 0.85rem 0;
    }}
    .brand {{ font-weight: 800; font-size: 1.1rem; letter-spacing: -0.02em; }}
    .nav-links {{ display: flex; gap: 1.1rem; align-items: center; }}
    .nav-links a {{
      text-decoration: none;
      color: var(--muted);
      font-size: 0.9rem;
      font-weight: 500;
    }}
    .nav-links a.nav-cta {{
      background: var(--accent);
      color: #fff;
      padding: 0.45rem 0.9rem;
      border-radius: 8px;
      font-weight: 600;
    }}
    .hero {{
      background: {hero_bg};
      color: #ffffff;
      padding: 3.25rem 0 3.5rem;
    }}
    .hero-grid {{
      display: grid;
      grid-template-columns: 1.25fr 0.95fr;
      gap: 2rem;
      align-items: center;
    }}
    .pill {{
      display: inline-block;
      background: rgba(255, 255, 255, 0.16);
      border: 1px solid rgba(255, 255, 255, 0.25);
      color: #ffffff;
      font-size: 0.78rem;
      font-weight: 600;
      padding: 0.3rem 0.75rem;
      border-radius: 999px;
      margin-bottom: 0.9rem;
    }}
    .hero h1 {{
      font-size: clamp(1.9rem, 4.2vw, 2.9rem);
      line-height: 1.12;
      letter-spacing: -0.025em;
      margin-bottom: 0.9rem;
    }}
    .hero p {{
      color: rgba(255, 255, 255, 0.88);
      font-size: 1.03rem;
      margin-bottom: 1.5rem;
    }}
    .actions {{ display: flex; gap: 0.75rem; flex-wrap: wrap; }}
    .btn {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      text-decoration: none;
      font-weight: 600;
      padding: 0.85rem 1.3rem;
      border-radius: 10px;
      border: none;
      cursor: pointer;
      font-size: 0.95rem;
    }}
    .btn-light {{ background: #ffffff; color: var(--ink); }}
    .btn-ghost {{
      background: rgba(255, 255, 255, 0.12);
      color: #ffffff;
      border: 1px solid rgba(255, 255, 255, 0.35);
    }}
    .btn-accent {{ background: var(--accent); color: #ffffff; width: 100%; }}
    .btn-accent:hover {{ background: var(--accent-dark); }}
    .hero-card {{
      background: rgba(255, 255, 255, 0.1);
      border: 1px solid rgba(255, 255, 255, 0.22);
      border-radius: 16px;
      padding: 1.4rem;
      backdrop-filter: blur(8px);
    }}
    .hero-card h2 {{ font-size: 1rem; margin-bottom: 0.9rem; color: #fff; }}
    .stat-list {{ display: grid; gap: 0.75rem; }}
    .stat {{
      background: rgba(15, 23, 42, 0.25);
      padding: 0.7rem 0.9rem;
      border-radius: 10px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 0.5rem;
    }}
    .stat strong {{ font-size: 0.9rem; }}
    .stat span {{ font-size: 0.82rem; color: rgba(255, 255, 255, 0.8); }}
    section {{ padding: 2.75rem 0; }}
    .sec-head {{ margin-bottom: 1.35rem; }}
    .sec-head span {{
      color: var(--accent);
      font-weight: 700;
      font-size: 0.78rem;
      text-transform: uppercase;
      letter-spacing: 0.06em;
    }}
    .sec-head h2 {{ font-size: 1.55rem; margin-top: 0.25rem; letter-spacing: -0.02em; }}
    .sec-head p {{ color: var(--muted); font-size: 0.92rem; margin-top: 0.25rem; }}
    .svc-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
      gap: 1rem;
    }}
    .svc-card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 1.3rem;
      box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }}
    .svc-top {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 0.5rem;
      margin-bottom: 0.5rem;
    }}
    .svc-top h3 {{ font-size: 1.02rem; }}
    .price-pill {{
      background: var(--accent-soft);
      color: var(--accent);
      font-size: 0.78rem;
      font-weight: 700;
      padding: 0.2rem 0.55rem;
      border-radius: 999px;
      white-space: nowrap;
    }}
    .svc-card p {{ color: var(--muted); font-size: 0.9rem; }}
    .split {{
      display: grid;
      grid-template-columns: 1.05fr 0.95fr;
      gap: 1.5rem;
      align-items: start;
    }}
    .panel {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 1.5rem;
    }}
    .form-grid {{ display: grid; gap: 0.9rem; }}
    label {{ display: block; font-size: 0.85rem; font-weight: 600; margin-bottom: 0.3rem; }}
    input, select {{
      width: 100%;
      padding: 0.7rem 0.85rem;
      border: 1px solid #cbd5e1;
      border-radius: 10px;
      font-size: 0.95rem;
      background: #fff;
    }}
    .info-row {{ padding: 0.85rem 0; border-bottom: 1px solid var(--border); }}
    .info-row:last-child {{ border-bottom: none; }}
    .info-lbl {{ font-size: 0.76rem; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted); }}
    .info-val {{ font-weight: 600; margin-top: 0.2rem; }}
    .faq-list {{ display: grid; gap: 0.75rem; }}
    .faq-item {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 1rem 1.2rem;
    }}
    .faq-item summary {{ font-weight: 600; cursor: pointer; }}
    .faq-item p {{ color: var(--muted); font-size: 0.92rem; margin-top: 0.6rem; }}
    .upgrade-note {{
      background: var(--accent-soft);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 1.25rem 1.4rem;
      font-size: 0.92rem;
    }}
    .upgrade-note strong {{ color: var(--accent-dark); }}
    footer {{
      padding: 2rem 0 1rem;
      color: var(--muted);
      font-size: 0.85rem;
      text-align: center;
    }}
    .mobile-bar {{
      display: none;
      position: fixed;
      bottom: 0;
      left: 0;
      right: 0;
      background: #ffffff;
      border-top: 1px solid var(--border);
      padding: 0.65rem 1rem;
      gap: 0.65rem;
      z-index: 30;
    }}
    @media (max-width: 780px) {{
      .hero-grid, .split {{ grid-template-columns: 1fr; }}
      .nav-links a:not(.nav-cta) {{ display: none; }}
      .mobile-bar {{ display: flex; }}
    }}
  </style>
</head>
<body>
  <div class="preview-bar">
    <strong>Interactive Preview</strong> prepared by VithiPages for <strong>{name}</strong> &middot; Final version includes your real photos, exact pricing &amp; Google reviews.
  </div>

  <header>
    <div class="wrap nav">
      <div class="brand">{name}</div>
      <nav class="nav-links">
        <a href="#services">Services</a>
        <a href="#book">Book</a>
        <a href="#faq">FAQ</a>
        <a class="nav-cta" href="#book">{cta_label}</a>
      </nav>
    </div>
  </header>

  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <span class="pill">{label} &middot; {locality}</span>
        <h1>{name}</h1>
        <p>{tagline}. Explore our services, check timings, and send a booking request in one tap.</p>
        <div class="actions">
          <a class="btn btn-light" href="#book">{cta_label}</a>
          <a class="btn btn-ghost" href="{map_href}" target="_blank" rel="noopener">Get Directions</a>
        </div>
      </div>
      <div class="hero-card">
        <h2>Why Customers Visit Us</h2>
        <div class="stat-list">
{highlights_html}
        </div>
      </div>
    </div>
  </section>

  <main class="wrap">
    <section id="services">
      <div class="sec-head">
        <span>Sample Services &amp; Menu</span>
        <h2>Popular Offerings</h2>
        <p>Sample layout below — replaced with your exact service names, prices, and photos in the final site.</p>
      </div>
      <div class="svc-grid">
{services_html}
      </div>
    </section>

    <section id="book">
      <div class="split">
        <div class="panel">
          <div class="sec-head">
            <span>Instant Booking</span>
            <h2>Request a Slot</h2>
            <p>Sends your selected service &amp; preferred time straight to WhatsApp.</p>
          </div>
          <form class="form-grid" onsubmit="return sendBooking(event)">
            <div>
              <label for="custName">Your Name</label>
              <input id="custName" type="text" placeholder="Enter your name" required />
            </div>
            <div>
              <label for="svcSelect">Select Service</label>
              <select id="svcSelect">
{service_options}
              </select>
            </div>
            <div>
              <label for="slotInput">Preferred Day / Time</label>
              <input id="slotInput" type="text" placeholder="e.g. Tomorrow at 5:30 PM" required />
            </div>
            <button class="btn btn-accent" type="submit">{cta_label} via WhatsApp</button>
          </form>
        </div>

        <div class="panel" id="contact">
          <div class="sec-head">
            <span>Location &amp; Hours</span>
            <h2>Visit {name}</h2>
          </div>
          <div class="info-row">
            <div class="info-lbl">Address</div>
            <div class="info-val">{address}</div>
          </div>
          <div class="info-row">
            <div class="info-lbl">Phone / WhatsApp</div>
            <div class="info-val">{phone_display}</div>
          </div>
          <div class="info-row">
            <div class="info-lbl">Hours</div>
            <div class="info-val">{hours}</div>
          </div>
          <div class="info-row">
            <a class="btn btn-accent" href="{map_href}" target="_blank" rel="noopener">Open in Google Maps</a>
          </div>
        </div>
      </div>
    </section>

    <section id="faq">
      <div class="sec-head">
        <span>Quick Answers</span>
        <h2>Frequently Asked Questions</h2>
      </div>
      <div class="faq-list">
{faqs_html}
      </div>
    </section>

    <section>
      <div class="upgrade-note">
        <strong>What gets added in your final live website:</strong> Your real business photos &amp; logo, exact service list/pricing, embedded Google Maps + customer reviews, custom SEO title/meta tags for Bengaluru searches, and removal of this preview banner.
      </div>
    </section>
  </main>

  <footer>
    &copy; {name} &middot; {locality}, {city} &middot; Preview by VithiPages
  </footer>

  <div class="mobile-bar">
    <a class="btn btn-accent" style="flex:1" href="{html.escape(base_wa)}" target="_blank" rel="noopener">WhatsApp</a>
    <a class="btn" style="flex:1;border:1px solid #cbd5e1;color:#0f172a;background:#fff" href="{html.escape(tel_href)}">Call Now</a>
  </div>

  <script>
    function sendBooking(e) {{
      e.preventDefault();
      var digits = "{digits}";
      var cust = document.getElementById("custName").value.trim();
      var svc = document.getElementById("svcSelect").value;
      var slot = document.getElementById("slotInput").value.trim();
      var msg = "Hi {html.escape(lead['name'])} team, my name is " + cust + ". I would like to book: " + svc + " (" + slot + ").";
      if (!digits) {{
        alert(msg + "\\n(Add your WhatsApp number here in the final site!)");
        return false;
      }}
      window.open("https://wa.me/" + digits + "?text=" + encodeURIComponent(msg), "_blank", "noopener");
      return false;
    }}
  </script>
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
  <title>VithiPages — Live Business Previews</title>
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
  <h1>VithiPages — Live Website Previews</h1>
  <p>Custom mobile-first landing pages prepared for Bengaluru local businesses.</p>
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
    parser.add_argument("--limit", type=int, default=50)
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
