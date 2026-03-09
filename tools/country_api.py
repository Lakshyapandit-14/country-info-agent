# tools/country_api.py

import requests
from logger import get_logger

logger = get_logger(__name__)


def _flatten(obj, prefix=""):
    """
    Recursively flatten a nested dict/list into a single-level dict
    with human-readable keys.

    Examples
    --------
    {"name": {"common": "India", "official": "Republic of India"}}
    →  {"name_common": "India", "name_official": "Republic of India"}

    {"capital": ["New Delhi"]}
    →  {"capital": "New Delhi"}
    """
    items = {}

    if isinstance(obj, dict):
        for key, value in obj.items():
            new_key = f"{prefix}_{key}" if prefix else key

            if isinstance(value, dict):
                items.update(_flatten(value, new_key))
            elif isinstance(value, list):
                # Lists of primitives → join as string
                # Lists with one element → unwrap
                if len(value) == 1 and not isinstance(value[0], (dict, list)):
                    items[new_key] = value[0]
                elif all(isinstance(v, (str, int, float, bool)) for v in value):
                    items[new_key] = ", ".join(str(v) for v in value)
                else:
                    # List of dicts – flatten each with an index
                    for i, item in enumerate(value):
                        if isinstance(item, dict):
                            items.update(_flatten(item, f"{new_key}_{i}"))
                        else:
                            items[f"{new_key}_{i}"] = item
            else:
                items[new_key] = value

    return items


def get_country_data(country: str):
    """
    Fetch country data from REST Countries API and return a **flat**
    key-value dict built dynamically from whatever the API returns.

    No hardcoded field list — every key present in the API response
    is included automatically.
    """
    url = f"https://restcountries.com/v3.1/name/{country}"
    logger.info("get_country_data | Requesting data for country=%r | url=%s", country, url)

    try:
        response = requests.get(url)
        logger.debug("get_country_data | HTTP status=%d for country=%r", response.status_code, country)

        if response.status_code != 200:
            logger.warning(
                "get_country_data | Non-200 response (status=%d) for country=%r — returning None",
                response.status_code, country
            )
            return None

        data = response.json()

        if not data:
            logger.warning("get_country_data | Empty response body for country=%r — returning None", country)
            return None

        raw = data[0]

        # Flatten the entire raw response dynamically
        flat = _flatten(raw)

        logger.info(
            "get_country_data | Successfully fetched & flattened data | keys=%d | sample_keys=%r",
            len(flat), list(flat.keys())[:10]
        )

        return flat

    except Exception as e:
        logger.exception("get_country_data | Unexpected error fetching data for country=%r: %s", country, e)
        print("API Error:", e)
        return None