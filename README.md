# Local Business Demo Agency (Path A)

Zero-capital system to earn ₹2,000+ in under 7 days by building and pitching tailored, live preview websites to local businesses that lack a dedicated website.

## How It Works
1. **Find Leads (`scripts/lead_finder.py`)**: Queries OpenStreetMap (Overpass API, free/no key) for local businesses with contact numbers and no website (or social-only links).
2. **Generate Live Demos (`scripts/generate_demo.py`)**: Builds tailored, mobile-first single-page sites under `docs/demos/<slug>/index.html` with WhatsApp booking/inquiry buttons pre-filled for each business.
3. **Generate Pitches (`scripts/generate_outreach.py`)**: Produces personalized WhatsApp/Email/Instagram outreach drafts with each prospect's live demo URL.
4. **Host & Automate Free**: Serve `docs/` via GitHub Pages (₹0) and schedule `lead_finder.py` + `generate_demo.py` via GitHub Actions so discovery runs even when your Mac is off.
