#!/usr/bin/env python3
"""Generate personalized WhatsApp and email outreach packs for leads."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from urllib.parse import quote


def format_whatsapp_number(phone: str) -> str:
    """Normalize Indian/international digits for wa.me links."""
    digits = "".join(ch for ch in phone if ch.isdigit())
    if len(digits) == 10:
        return f"91{digits}"
    return digits


def build_pitch(lead: dict[str, str], base_url: str, price_inr: int, sender_name: str, upi_note: str) -> str:
    """Create a concise, zero-risk outreach message with live preview link."""
    demo_url = f"{base_url.rstrip('/')}/demos/{lead['slug']}/"
    locality = lead.get("locality") or lead.get("city") or "your area"
    name = lead["name"]
    sign_off = f"\n- {sender_name}" if sender_name else ""
    pay_line = f" ({upi_note})" if upi_note else ""

    return (
        f"Hi {name} team,\n"
        f"I noticed customers searching for {name} in {locality} don't have a dedicated booking website yet, "
        f"so I built a free live mobile preview for you:\n"
        f"{demo_url}\n\n"
        f"It already has your location map and direct WhatsApp inquiry button. "
        f"If you'd like me to customize it with your photos/prices and make it permanently yours, "
        f"it's just ₹{price_inr} one-time{pay_line} — pay only after you approve the final version."
        f"{sign_off}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate outreach messages and click-to-chat links.")
    parser.add_argument("--leads", default="data/leads.csv")
    parser.add_argument("--base-url", required=True, help="Public GitHub Pages/Vercel base URL, e.g. https://user.github.io/repo")
    parser.add_argument("--price-inr", type=int, default=2000)
    parser.add_argument("--sender-name", default="VithiPages")
    parser.add_argument("--upi-note", default="via UPI")
    parser.add_argument("--out", default="outreach/daily_outreach.md")
    args = parser.parse_args()

    leads_path = Path(args.leads)
    if not leads_path.exists():
        raise SystemExit(f"Leads file not found: {leads_path}")

    with leads_path.open("r", newline="", encoding="utf-8") as fh:
        leads = list(csv.DictReader(fh))

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    sections = ["# Daily Outreach Queue (VithiPages)\n"]
    for idx, lead in enumerate(leads, start=1):
        pitch = build_pitch(lead, args.base_url, args.price_inr, args.sender_name, args.upi_note)
        wa_digits = format_whatsapp_number(lead.get("phone", ""))
        wa_click = f"https://wa.me/{wa_digits}?text={quote(pitch)}" if len(wa_digits) >= 10 else "N/A"
        demo_url = f"{args.base_url.rstrip('/')}/demos/{lead['slug']}/"
        subject = f"Live website preview for {lead['name']} ({lead['locality']})"
        email_addr = lead.get("email") or "N/A"

        sections.append(
            f"## {idx}. {lead['name']} ({lead['niche']} · {lead['locality']})\n"
            f"- **Phone:** {lead.get('phone') or 'N/A'}\n"
            f"- **Email:** {email_addr}\n"
            f"- **Email Subject:** {subject}\n"
            f"- **Live Demo:** {demo_url}\n"
            f"- **Click-to-WhatsApp:** {wa_click}\n\n"
            f"```text\n{pitch}\n```\n"
        )

    out_path.write_text("\n".join(sections), encoding="utf-8")
    print(f"Wrote {len(leads)} outreach drafts to {out_path}.")


if __name__ == "__main__":
    main()
