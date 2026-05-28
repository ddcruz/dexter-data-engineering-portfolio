import argparse

from src.scrapers import NyscefScraper


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Scrape NYSCEF docket page")
    parser.add_argument("--url", required=True, help="NYSCEF docket URL")
    parser.add_argument(
        "--output",
        default="nyscef_scrape",
        help="Output file prefix in data/raw/scraped",
    )
    args = parser.parse_args()

    scraper = NyscefScraper()
    result = scraper.scrape(url=args.url, output_name=args.output)
    print(f"NYSCEF scrape complete. Result JSON: {result['result_path']}")
