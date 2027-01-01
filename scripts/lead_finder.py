#!/usr/bin/env python3
"""Discover local businesses without dedicated websites via OpenStreetMap Overpass API."""

from __future__ import annotations

import argparse
import csv
import json
import re
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

OVERPASS_URL = "https://overpass-api.de/api/interpreter"

# City bounding boxes: (south, west, north, east)
CITY_BBOXES: dict[str, tuple[float, float, float, float]] = {
    "bengaluru": (12.8340, 77.4601, 13.1436, 77.7840),
    "mumbai": (18.8928, 72.7758, 19.2716, 72.9919),
    "delhi": (28.4041, 76.8388, 28.8834, 77.3474),
    "pune": (18.4135, 73.7394, 18.6357, 73.9865),
    "hyderabad": (17.2912, 78.2371, 17.5612, 78.6355),
    "jaipur": (26.7824, 75.6911, 27.0207, 75.9255),
    "ahmedabad": (22.9225, 72.4631, 23.1419, 72.7141),
    "chennai": (12.9231, 80.1235, 13.2044, 80.3204),
}

NICHE_TAGS: dict[str, list[tuple[str, str]]] = {
    "clinic": [("amenity", "clinic"), ("amenity", "dentist"), ("amenity", "doctors")],
    "salon": [("shop", "hairdresser"), ("shop", "beauty")],
    "fitness": [("leisure", "fitness_centre"), ("leisure", "sports_centre")],
    "cafe": [("amenity", "cafe"), ("shop", "bakery")],
    "coaching": [("amenity", "coaching"), ("amenity", "music_school"), ("office", "educational_institution")],
}

SOCIAL_ONLY_DOMAINS = ("instagram.com", "facebook.com", "fb.com", "justdial.com", "wa.me", "linktr.ee")
CHAIN_KEYWORDS = (
    "apollo", "manipal", "fortis", "cult.fit", "gold's gym", "snap fitness",
    "ylg", "lakme", "naturals", "green trends", "vlcc", "starbucks", "ccd",
    "cafe coffee day", "ibaco", "base educational", "nationwide", "beyond smiles",
    "smart bazaar", "big bazaar", "ktm",
)
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

CSV_FIELDS = [
    "slug",
    "name",
    "niche",
    "city",
    "locality",
    "address",
    "phone",
    "is_mobile",
    "email",
    "existing_url",
    "lat",
    "lon",
    "osm_id",
    "status",
    "discovered_at",
]


def slugify(text: str) -> str:
    """Create a URL-safe lowercase slug."""
    cleaned = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return cleaned[:48] or "business"


def normalize_phone(raw: str) -> str:
    """Extract a clean primary phone string."""
    first = re.split(r"[;/,]", raw)[0].strip()
    digits = re.sub(r"[^\d+]", "", first)
    return digits


def is_indian_mobile(phone: str) -> bool:
    """Return True if phone looks like an Indian 10-digit WhatsApp-capable mobile number."""
    digits = re.sub(r"\D", "", phone)
    # Reject explicit STD landline prefixes like 080..., +9180..., +91080..., 022..., 011..., 044..., 040...
    if digits.startswith(("080", "9180", "91080", "011", "9111", "022", "9122", "044", "9144", "040", "9140", "020", "9120")):
        return False
    if digits.startswith("91") and len(digits) == 12:
        digits = digits[2:]
    elif digits.startswith("0") and len(digits) == 11:
        digits = digits[1:]
    return len(digits) == 10 and digits[0] in "6789"


def is_missing_or_social_website(tags: dict[str, str]) -> tuple[bool, str]:
    """Return (qualifies, existing_url) when a business has no real website."""
    url = (tags.get("website") or tags.get("contact:website") or tags.get("url") or "").strip()
    if not url:
        return True, ""
    lower = url.lower()
    if any(domain in lower for domain in SOCIAL_ONLY_DOMAINS):
        return True, url
    return False, url


def build_overpass_query(bbox: tuple[float, float, float, float], niche: str) -> str:
    """Construct an Overpass QL query for one niche in the selected city bbox."""
    s, w, n, e = bbox
    clauses: list[str] = []
    for key, val in NICHE_TAGS.get(niche, []):
        clauses.append(f'  node["{key}"="{val}"]({s},{w},{n},{e});')
        clauses.append(f'  way["{key}"="{val}"]({s},{w},{n},{e});')
    joined = "\n".join(clauses)
    return f"[out:json][timeout:45];\n(\n{joined}\n);\nout center tags;"


def build_broad_email_query(bbox: tuple[float, float, float, float]) -> str:
    """Query any Bengaluru local business with an email tag in OSM."""
    s, w, n, e = bbox
    return (
        f"[out:json][timeout:45];\n(\n"
        f'  node["email"]["name"]({s},{w},{n},{e});\n'
        f'  way["email"]["name"]({s},{w},{n},{e});\n'
        f'  node["contact:email"]["name"]({s},{w},{n},{e});\n'
        f'  way["contact:email"]["name"]({s},{w},{n},{e});\n'
        f");\nout center tags;"
    )


def infer_niche(tags: dict[str, str]) -> str:
    """Map OSM tags back to a friendly template niche."""
    for niche, pairs in NICHE_TAGS.items():
        for key, val in pairs:
            if tags.get(key) == val:
                return niche
    amenity = tags.get("amenity", "")
    shop = tags.get("shop", "")
    if amenity in ("restaurant", "fast_food", "ice_cream") or shop in ("confectionery", "pastry"):
        return "cafe"
    if amenity in ("hospital", "pharmacy", "veterinary") or tags.get("healthcare"):
        return "clinic"
    if amenity in ("school", "college", "kindergarten", "training"):
        return "coaching"
    if tags.get("leisure") or tags.get("sport"):
        return "fitness"
    if shop in ("cosmetics", "jewelry", "boutique", "tailor", "tattoo"):
        return "salon"
    return "service"


def format_address(tags: dict[str, str], city: str) -> tuple[str, str]:
    """Return (locality, full_address) from OSM address tags without duplicate tokens."""
    locality = (
        tags.get("addr:suburb")
        or tags.get("addr:neighbourhood")
        or tags.get("addr:district")
        or city.title()
    ).strip()
    raw_parts = [
        tags.get("addr:housenumber", ""),
        tags.get("addr:street", ""),
        locality,
        tags.get("addr:city", city.title()),
    ]
    seen: set[str] = set()
    parts: list[str] = []
    for p in raw_parts:
        clean = p.strip()
        if clean and clean.lower() not in seen:
            seen.add(clean.lower())
            parts.append(clean)
    return locality, ", ".join(parts)


def query_overpass(query: str) -> list[dict]:
    """Execute an Overpass API query and return elements."""
    data = urllib.parse.urlencode({"data": query}).encode("utf-8")
    req = urllib.request.Request(
        OVERPASS_URL,
        data=data,
        headers={"User-Agent": "LocalBizDemoAgency/1.0"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    return payload.get("elements", [])


def fetch_leads(
    city: str,
    niches: list[str],
    limit: int,
    mobile_only: bool = True,
    require_email: bool = False,
    broad_email: bool = False,
    existing_slugs: set[str] | None = None,
) -> list[dict[str, str]]:
    """Fetch qualifying independent businesses balanced across requested niches."""
    bbox = CITY_BBOXES[city.lower()]
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    per_niche = max(1, (limit + len(niches) - 1) // len(niches))
    results: list[dict[str, str]] = []
    seen_slugs: set[str] = set(existing_slugs or ())

    queries: list[tuple[str, int]] = (
        [("broad", limit)]
        if broad_email
        else [(niche, per_niche) for niche in niches]
    )

    for qname, q_limit in queries:
        ql = build_broad_email_query(bbox) if qname == "broad" else build_overpass_query(bbox, qname)
        elements = query_overpass(ql)
        niche_count = 0
        for elem in elements:
            tags = elem.get("tags", {})
            name = (tags.get("name") or "").strip()
            if not name or any(chain in name.lower() for chain in CHAIN_KEYWORDS):
                continue

            raw_phone = tags.get("phone") or tags.get("contact:phone") or tags.get("contact:mobile") or ""
            phone = normalize_phone(raw_phone)
            mobile = is_indian_mobile(phone)
            raw_email = (tags.get("email") or tags.get("contact:email") or "").strip()
            email = raw_email if EMAIL_RE.match(raw_email) else ""
            if (require_email or broad_email) and not email:
                continue
            if mobile_only and not require_email and not broad_email and not mobile:
                continue
            if not phone and not email:
                continue

            qualifies, existing_url = is_missing_or_social_website(tags)
            if not qualifies:
                continue

            base_slug = slugify(f"{name}-{city}")
            slug = base_slug
            if slug in seen_slugs:
                continue
            seen_slugs.add(slug)

            center = elem.get("center", {})
            lat = str(elem.get("lat") or center.get("lat") or "")
            lon = str(elem.get("lon") or center.get("lon") or "")
            locality, address = format_address(tags, city)

            results.append(
                {
                    "slug": slug,
                    "name": name,
                    "niche": infer_niche(tags),
                    "city": city.title(),
                    "locality": locality,
                    "address": address,
                    "phone": phone,
                    "is_mobile": "yes" if mobile else "no",
                    "email": email,
                    "existing_url": existing_url,
                    "lat": lat,
                    "lon": lon,
                    "osm_id": f"{elem.get('type', 'node')}/{elem.get('id', '')}",
                    "status": "new",
                    "discovered_at": now,
                }
            )
            niche_count += 1
            if niche_count >= q_limit or len(results) >= limit:
                break
        if len(results) >= limit:
            break

    return results


def merge_and_save(leads: list[dict[str, str]], out_dir: Path) -> tuple[int, int]:
    """Merge new leads into data/leads.csv and data/leads.json without overwriting statuses."""
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "leads.csv"
    json_path = out_dir / "leads.json"

    existing: dict[str, dict[str, str]] = {}
    if csv_path.exists():
        with csv_path.open("r", newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                existing[row["slug"]] = row

    added = 0
    for lead in leads:
        if lead["slug"] not in existing:
            existing[lead["slug"]] = lead
            added += 1

    ordered = list(existing.values())
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        for row in ordered:
            writer.writerow({field: row.get(field, "") for field in CSV_FIELDS})

    json_path.write_text(json.dumps(ordered, indent=2, ensure_ascii=False), encoding="utf-8")
    return added, len(ordered)


def main() -> None:
    parser = argparse.ArgumentParser(description="Find local businesses without dedicated websites.")
    parser.add_argument("--city", default="bengaluru", choices=sorted(CITY_BBOXES))
    parser.add_argument("--niches", nargs="+", default=["clinic", "salon", "fitness", "cafe", "coaching"], choices=sorted(NICHE_TAGS))
    parser.add_argument("--limit", type=int, default=25)
    parser.add_argument("--include-landline", action="store_true")
    parser.add_argument("--require-email", action="store_true")
    parser.add_argument("--broad-email", action="store_true")
    parser.add_argument("--out-dir", default="data")
    args = parser.parse_args()

    existing_slugs: set[str] = set()
    csv_path = Path(args.out_dir) / "leads.csv"
    if csv_path.exists():
        with csv_path.open("r", newline="", encoding="utf-8") as fh:
            existing_slugs = {r["slug"] for r in csv.DictReader(fh) if r.get("slug")}

    leads = fetch_leads(
        args.city,
        args.niches,
        args.limit,
        mobile_only=not args.include_landline,
        require_email=args.require_email,
        broad_email=args.broad_email,
        existing_slugs=existing_slugs,
    )
    added, total = merge_and_save(leads, Path(args.out_dir))
    print(f"Fetched {len(leads)} qualifying leads in {args.city}; added {added} new (total {total}).")


if __name__ == "__main__":
    main()
