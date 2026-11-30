"""
Turns a place name into map coordinates, and works out the straight-line
distance between two points. Used to estimate how far a market is from a
farmer's village so travel cost can be weighed against the price on offer.

Uses OpenStreetMap's free Nominatim search - no API key needed, but it's a
shared public service, so: always send a real User-Agent, keep requests to
about one per second, and never call it in a tight loop over many rows
without a delay (see the geocode_markets management command).
"""
from math import atan2, cos, radians, sin, sqrt

import requests

NOMINATIM_URL = 'https://nominatim.openstreetmap.org/search'
USER_AGENT = 'SericAI-college-project/1.0'
EARTH_RADIUS_KM = 6371.0


def geocode_place(place_text, timeout=6):
    """
    Look up a place name (e.g. "Ramanagara, Karnataka, India") and return
    (latitude, longitude), or None if it can't be found or the lookup fails.
    Never raises - a failed lookup is a normal, expected outcome here.
    """
    if not place_text or not place_text.strip():
        return None
    try:
        response = requests.get(
            NOMINATIM_URL,
            params={'q': place_text, 'format': 'json', 'limit': 1, 'countrycodes': 'in'},
            headers={'User-Agent': USER_AGENT},
            timeout=timeout,
        )
        response.raise_for_status()
        results = response.json()
        if not results:
            return None
        return float(results[0]['lat']), float(results[0]['lon'])
    except (requests.RequestException, ValueError, KeyError, IndexError, TypeError):
        return None


def haversine_km(lat1, lon1, lat2, lon2):
    """Straight-line ("as the crow flies") distance in km between two points."""
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2))
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return EARTH_RADIUS_KM * 2 * atan2(sqrt(a), sqrt(1 - a))