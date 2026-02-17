import os

# ScrapingAnt API
SCRAPINGANT_API_URL = "https://api.scrapingant.com/v2/general"
SCRAPINGANT_API_KEY = os.environ.get("SCRAPINGANT_API_KEY", "")

# Rentler API
RENTLER_API_BASE_URL = "https://www.rentler.com/places-for-rent/api/search"

# ScrapingAnt request settings
PROXY_COUNTRY = "US"
BROWSER = "false"

# Request settings
DEFAULT_TIMEOUT = 120
MAX_RETRIES = 3
RETRY_DELAY = 2

# Rentler API default page size (fixed by API)
DEFAULT_PAGE_SIZE = 25

# Output
DEFAULT_OUTPUT_PATH = "output/rentler_listings.csv"

CSV_FIELDS = [
    "listing_id",
    "property_type",
    "address",
    "city",
    "state",
    "zip_code",
    "price_min",
    "price_max",
    "price_display",
    "bedrooms",
    "bathrooms",
    "lat",
    "lon",
    "url",
    "title",
    "amenities",
    "thumbnail_url",
    "date_scraped",
]
