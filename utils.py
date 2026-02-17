from typing import List, Optional


def format_address(
    address1: str = "",
    address2: str = "",
    city: str = "",
    state: str = "",
    zip_code: str = "",
) -> str:
    """Build a full address string from components."""
    parts = [p for p in [address1, address2] if p]
    street = ", ".join(parts)
    city_state_zip = ", ".join(
        p for p in [city, f"{state} {zip_code}".strip()] if p
    )
    if street and city_state_zip:
        return f"{street}, {city_state_zip}"
    return street or city_state_zip


def parse_amenities(amenities: Optional[List[str]]) -> str:
    """Join amenity list into a readable comma-separated string."""
    if not amenities:
        return ""
    return ", ".join(amenities)


def get_thumbnail(thumbnail_urls: Optional[List[str]]) -> str:
    """Return the first thumbnail URL or empty string."""
    if not thumbnail_urls:
        return ""
    return thumbnail_urls[0]
