import json
import logging
import os
import time
from typing import Dict, List, Optional
from urllib.parse import urlencode

import requests

from config import (
    SCRAPINGANT_API_URL,
    RENTLER_API_BASE_URL,
    PROXY_COUNTRY,
    BROWSER,
    DEFAULT_TIMEOUT,
    MAX_RETRIES,
    RETRY_DELAY,
)
from models import Listing
from utils import format_address, parse_amenities, get_thumbnail

logger = logging.getLogger(__name__)


class RentlerScraper:
    def __init__(
        self,
        api_key: str,
        timeout: int = DEFAULT_TIMEOUT,
    ):
        self.api_key = api_key or os.environ.get("SCRAPINGANT_API_KEY", "")
        if not self.api_key:
            raise ValueError(
                "ScrapingAnt API key required. Set SCRAPINGANT_API_KEY env var or use --api-key."
            )
        self.timeout = timeout
        self.session = requests.Session()

    def _build_search_url(
        self,
        bounds: List[float],
        property_types: Optional[List[str]] = None,
        page: int = 1,
        **filters,
    ) -> str:
        """Build the Rentler search API URL.

        Uses doseq=True for multi-value params (bounds appears 4 times,
        propertytypes can repeat).
        """
        params = []

        # bounds must appear as separate repeated params
        for val in bounds:
            params.append(("bounds", str(val)))

        if property_types:
            for pt in property_types:
                params.append(("propertytypes", pt))

        params.append(("page", str(page)))

        # Optional filters
        filter_map = {
            "min_price": "minprice",
            "max_price": "maxprice",
            "min_bedrooms": "minbedrooms",
            "max_bedrooms": "maxbedrooms",
            "min_bathrooms": "minbathrooms",
            "max_bathrooms": "maxbathrooms",
            "keywords": "keywords",
        }
        for key, param_name in filter_map.items():
            value = filters.get(key)
            if value is not None:
                params.append((param_name, str(value)))

        return f"{RENTLER_API_BASE_URL}?{urlencode(params, doseq=True)}"

    def _fetch_page(self, url: str) -> Optional[Dict]:
        """Fetch a page via ScrapingAnt and return parsed JSON."""
        sa_params = {
            "url": url,
            "x-api-key": self.api_key,
            "browser": BROWSER,
            "proxy_country": PROXY_COUNTRY,
        }

        for attempt in range(MAX_RETRIES):
            try:
                logger.debug(f"Fetching (attempt {attempt + 1}): {url}")
                response = self.session.get(
                    SCRAPINGANT_API_URL,
                    params=sa_params,
                    timeout=self.timeout,
                )

                if response.status_code == 429:
                    wait = RETRY_DELAY * (2 ** attempt)
                    logger.warning(f"Rate limited (429). Waiting {wait}s...")
                    time.sleep(wait)
                    continue

                response.raise_for_status()
                data = json.loads(response.text)
                return data

            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse JSON response: {e}")
                logger.debug(f"Response text: {response.text[:500]}")
                return None
            except requests.exceptions.RequestException as e:
                logger.warning(
                    f"Attempt {attempt + 1}/{MAX_RETRIES} failed: {e}"
                )
                if attempt < MAX_RETRIES - 1:
                    time.sleep(RETRY_DELAY * (attempt + 1))
                else:
                    logger.error(f"All {MAX_RETRIES} attempts failed for {url}")
                    return None

        return None

    def _parse_listings(self, data: Dict) -> List[Listing]:
        """Extract Listing objects from Rentler API JSON response."""
        items = data.get("listings", [])
        listings = []

        for item in items:
            try:
                listing = Listing(
                    listing_id=str(item.get("listingId", "")),
                    property_type=item.get("uiPropertyType", item.get("propertyType", "")),
                    address=format_address(
                        item.get("address1", ""),
                        item.get("address2", ""),
                        item.get("city", ""),
                        item.get("state", ""),
                        item.get("zip", ""),
                    ),
                    city=item.get("city", ""),
                    state=item.get("state", ""),
                    zip_code=item.get("zip", ""),
                    price_min=item.get("minPrice"),
                    price_max=item.get("maxPrice"),
                    price_display=item.get("uiPrice", ""),
                    bedrooms=item.get("uiBedrooms", ""),
                    bathrooms=item.get("uiBathrooms", ""),
                    lat=item.get("lat"),
                    lon=item.get("lon"),
                    url=item.get("url", ""),
                    title=item.get("title", ""),
                    amenities=parse_amenities(item.get("amenities")),
                    thumbnail_url=get_thumbnail(item.get("thumbnailUrls")),
                )
                listings.append(listing)
            except Exception as e:
                logger.warning(f"Failed to parse listing: {e}")
                continue

        return listings

    def scrape(
        self,
        bounds: List[float],
        property_types: Optional[List[str]] = None,
        page: int = 1,
        max_pages: int = 0,
        **filters,
    ) -> List[Listing]:
        """Scrape Rentler listings. If max_pages > 0, paginate through results."""
        all_listings = []
        current_page = page

        while True:
            url = self._build_search_url(
                bounds, property_types, current_page, **filters
            )
            logger.info(f"Fetching page {current_page}")

            data = self._fetch_page(url)
            if not data:
                logger.error("Failed to fetch data, stopping.")
                break

            listings = self._parse_listings(data)
            if not listings:
                logger.info("No more listings found, stopping.")
                break

            all_listings.extend(listings)
            total_pages = data.get("totalPages", 1)
            total_count = data.get("totalCount", 0)
            logger.info(
                f"Page {current_page}/{total_pages}: got {len(listings)} listings "
                f"(total so far: {len(all_listings)}/{total_count})"
            )

            # Check pagination
            has_next = data.get("hasNextPage", False)
            if not has_next:
                logger.info("No more pages available.")
                break

            if max_pages > 0 and (current_page - page + 1) >= max_pages:
                logger.info(f"Reached max pages limit ({max_pages}).")
                break

            current_page += 1

        logger.info(f"Scraping complete. Total listings: {len(all_listings)}")
        return all_listings
