"""Where an IP address is, as the sites an account visits are likely to see it.

Anti-fraud systems overwhelmingly use MaxMind's GeoIP databases, so the free
GeoLite2-City database is the reference when it is installed. ip-api.com,
which the proxy probe already queries, is the fallback - and a second opinion:
the two disagreeing is worth knowing, because the persona's clock follows
whichever is used.

Install GeoLite2 (free MaxMind account): download GeoLite2-City.mmdb and put it
at backend/data/GeoLite2-City.mmdb, or point GEOIP_DB in backend/.env at it.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Optional

BACKEND = Path(__file__).resolve().parents[2]
DEFAULT_DB = BACKEND / "data" / "GeoLite2-City.mmdb"


@dataclass(frozen=True)
class Place:
    country_code: str
    timezone: str
    city: str = ""
    source: str = ""


def db_path() -> Path:
    return Path(os.environ.get("GEOIP_DB") or DEFAULT_DB)


@lru_cache(maxsize=1)
def _reader(path: str):
    import maxminddb
    return maxminddb.open_database(path)


def maxmind(ip: str) -> Optional[Place]:
    """GeoLite2's answer, or None when the database is missing or the address
    is not in it."""
    path = db_path()
    if not path.is_file():
        return None
    try:
        record = _reader(str(path)).get(ip) or {}
    except Exception:
        return None
    country = (record.get("country") or {}).get("iso_code")
    timezone = (record.get("location") or {}).get("time_zone")
    if not country or not timezone:
        return None
    city = ((record.get("city") or {}).get("names") or {}).get("en", "")
    return Place(country.upper(), timezone, city, "maxmind")


def from_ip_api(geo: dict) -> Place:
    return Place((geo.get("countryCode") or "").upper(), geo.get("timezone") or "",
                 geo.get("city") or "", "ip-api")


def locate(ip: str, ip_api: Optional[dict] = None) -> tuple[Place, Optional[str]]:
    """The place to present for `ip`, and a note when the sources disagree.
    MaxMind wins when it knows the address."""
    fallback = from_ip_api(ip_api) if ip_api else None
    reference = maxmind(ip)
    if reference is None:
        if fallback is None:
            raise ValueError(f"no location known for {ip}")
        return fallback, None
    note = None
    if fallback and (fallback.country_code, fallback.timezone) != (reference.country_code, reference.timezone):
        note = (f"location sources disagree for {ip}: MaxMind says {reference.country_code} "
                f"{reference.timezone}, ip-api says {fallback.country_code} {fallback.timezone}; using MaxMind")
    return reference, note
