# RentlerScraper

Scrape rental listings from [Rentler.com](https://www.rentler.com) using the ScrapingAnt API.

## Setup

```bash
pip install -r requirements.txt
```

## Usage

```bash
python main.py \
  --bounds -81.16 34.92 -80.48 35.61 \
  --property-types house townhome \
  --max-pages 2 \
  --api-key "YOUR_SCRAPINGANT_API_KEY" \
  --verbose
```

### Required Arguments

| Argument | Description |
|----------|-------------|
| `--bounds WEST SOUTH EAST NORTH` | Map bounding box (4 floats) |

### Optional Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--property-types` | all | Property types (house, townhome, apartment, etc.) |
| `--page` | 1 | Starting page number |
| `--max-pages` | 0 (all) | Max pages to fetch |
| `--min-price` | - | Minimum price filter |
| `--max-price` | - | Maximum price filter |
| `--min-bedrooms` | - | Minimum bedrooms |
| `--max-bedrooms` | - | Maximum bedrooms |
| `--min-bathrooms` | - | Minimum bathrooms |
| `--max-bathrooms` | - | Maximum bathrooms |
| `--keywords` | - | Search keywords |
| `--output` / `-o` | `output/rentler_listings.csv` | Output CSV path |
| `--json` | false | Also export as JSON |
| `--api-key` | env var | ScrapingAnt API key |
| `--verbose` / `-v` | false | Enable verbose logging |

## Output

CSV file with fields: listing_id, property_type, address, city, state, zip_code, price_min, price_max, price_display, bedrooms, bathrooms, lat, lon, url, title, amenities, thumbnail_url, date_scraped.

## How It Works

1. Builds Rentler search API URLs with geographic bounds and filters
2. Sends requests through ScrapingAnt proxy (browser=false, proxy_country=US)
3. Parses JSON responses (no HTML parsing needed)
4. Paginates using page-based navigation (hasNextPage flag)
5. Deduplicates listings by listing_id
6. Exports to CSV/JSON
