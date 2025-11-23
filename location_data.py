# location_data.py (Canada only)

def get_countries():
    return ["Canada"]

def get_states(country):
    if country.lower() != "canada":
        return []

    return [
        "Ontario",
        "Quebec",
        "British Columbia",
        "Alberta",
        "Manitoba",
        "Saskatchewan",
        "Nova Scotia",
        "New Brunswick",
        "Newfoundland and Labrador",
        "Prince Edward Island",
        "Yukon",
        "Northwest Territories",
        "Nunavut"
    ]

def get_cities(country, state):
    if country.lower() != "canada":
        return []
    if not state:
        return []

    cities = {
        "Ontario": [
            {"name": "Toronto", "lat": 43.6532, "lon": -79.3832},
            {"name": "Ottawa", "lat": 45.4215, "lon": -75.6972},
            {"name": "Mississauga", "lat": 43.5890, "lon": -79.6441},
            {"name": "Hamilton", "lat": 43.2557, "lon": -79.8711},
            {"name": "London", "lat": 42.9849, "lon": -81.2453}
        ],
        "Quebec": [
            {"name": "Montreal", "lat": 45.5017, "lon": -73.5673},
            {"name": "Quebec City", "lat": 46.8139, "lon": -71.2080},
            {"name": "Laval", "lat": 45.6066, "lon": -73.7124},
            {"name": "Gatineau", "lat": 45.4765, "lon": -75.7013}
        ],
        "British Columbia": [
            {"name": "Vancouver", "lat": 49.2827, "lon": -123.1207},
            {"name": "Victoria", "lat": 48.4284, "lon": -123.3656},
            {"name": "Surrey", "lat": 49.1044, "lon": -122.8011},
            {"name": "Kelowna", "lat": 49.8879, "lon": -119.4960}
        ],
        "Alberta": [
            {"name": "Calgary", "lat": 51.0447, "lon": -114.0719},
            {"name": "Edmonton", "lat": 53.5461, "lon": -113.4938},
            {"name": "Red Deer", "lat": 52.2681, "lon": -113.8112},
            {"name": "Lethbridge", "lat": 49.6956, "lon": -112.8418}
        ],
        "Manitoba": [
            {"name": "Winnipeg", "lat": 49.8951, "lon": -97.1384},
            {"name": "Brandon", "lat": 49.8485, "lon": -99.9501}
        ],
        "Saskatchewan": [
            {"name": "Saskatoon", "lat": 52.1579, "lon": -106.6702},
            {"name": "Regina", "lat": 50.4452, "lon": -104.6189}
        ],
        "Nova Scotia": [
            {"name": "Halifax", "lat": 44.6488, "lon": -63.5752},
            {"name": "Sydney", "lat": 46.1368, "lon": -60.1942}
        ],
        "New Brunswick": [
            {"name": "Moncton", "lat": 46.0878, "lon": -64.7782},
            {"name": "Fredericton", "lat": 45.9636, "lon": -66.6431},
            {"name": "Saint John", "lat": 45.2733, "lon": -66.0633}
        ],
        "Newfoundland and Labrador": [
            {"name": "St. John's", "lat": 47.5615, "lon": -52.7126},
            {"name": "Corner Brook", "lat": 48.9520, "lon": -57.9519}
        ],
        "Prince Edward Island": [
            {"name": "Charlottetown", "lat": 46.2382, "lon": -63.1311},
            {"name": "Summerside", "lat": 46.3930, "lon": -63.7854}
        ],
        "Yukon": [{"name": "Whitehorse", "lat": 60.7212, "lon": -135.0568}],
        "Northwest Territories": [{"name": "Yellowknife", "lat": 62.4540, "lon": -114.3718}],
        "Nunavut": [{"name": "Iqaluit", "lat": 63.7467, "lon": -68.5170}]
    }

    # Perform case-insensitive matching for state names so clients can send
    # 'ontario', 'Ontario' or 'ONTARIO' and still receive the correct cities.
    state_norm = state.strip().lower()
    for key, vals in cities.items():
        if key.lower() == state_norm:
            return vals

    # Fallback: try title-casing the state (handles 'newfoundland and labrador')
    return cities.get(state.title(), [])


def get_popular_regions():
    """Return a list of popular Canadian agricultural regions with coords."""
    return [
        {"name": "Prairie Wheat Belt (Saskatchewan/Alberta)", "lat": 52.1332, "lon": -106.6700, "state": "Saskatchewan", "crops": "Wheat, Canola"},
        {"name": "Ontario Corn Belt", "lat": 43.7000, "lon": -79.4000, "state": "Ontario", "crops": "Corn, Soybeans"},
        {"name": "Quebec Dairy & Maple Region", "lat": 46.8139, "lon": -71.2080, "state": "Quebec", "crops": "Dairy, Maple"},
        {"name": "Okanagan Fruit Region", "lat": 49.8880, "lon": -119.4960, "state": "British Columbia", "crops": "Apples, Cherries"},
        {"name": "Peace River Agriculture", "lat": 56.2350, "lon": -117.2990, "state": "Alberta", "crops": "Canola, Barley"},
        {"name": "Maritime Mixed Farms", "lat": 45.2733, "lon": -66.0633, "state": "New Brunswick", "crops": "Potatoes, Forage"},
        {"name": "Niagara Fruit & Grape Belt", "lat": 43.0896, "lon": -79.0849, "state": "Ontario", "crops": "Grapes, Tender Fruit"},
    ]

