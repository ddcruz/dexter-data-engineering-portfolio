import argparse

from src.scrapers import PacerScraper


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Scrape PACER docket page")
    parser.add_argument("--url", required=True, help="PACER docket URL")
    parser.add_argument(
        "--output",
        default="pacer_scrape",
        help="Output file prefix in data/raw/scraped",
    )
    args = parser.parse_args()

    scraper = PacerScraper()
    result = scraper.scrape(url=args.url, output_name=args.output)
    print(f"PACER scrape complete. Result JSON: {result['result_path']}")
