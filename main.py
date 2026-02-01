"""Main module to fetch and display top 10 Nifty Index gainers."""

import os
import json
from api_client import NiftyAPIClient
from logger_config import setup_logging


def display_gainers(title: str, result):
    """Display gainers in a formatted table."""
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)
    print(f"Fetched at: {result.timestamp}")
    print(f"Total stocks analyzed: {result.total_stocks_analyzed}")
    print("=" * 90 + "\n")

    # Print table header
    print(
        f"{'Rank':<6} {'Symbol':<15} {'Name':<30} {'Current Price':<15} {'Gain %':<10}"
    )
    print("-" * 90)

    # Print top gainers
    if not result.top_gainers:
        print("No gainers found or data unavailable")
    else:
        for idx, stock in enumerate(result.top_gainers, 1):
            print(
                f"{idx:<6} {stock.symbol:<15} {stock.name:<30} "
                f"₹{stock.current_price:<14.2f} {stock.gain_percent:>8.2f}%"
            )

    print("\n" + "=" * 90)


def save_results_to_json(filename: str, data):
    """Save results to JSON file."""
    os.makedirs("results", exist_ok=True)
    filepath = f"results/{filename}"
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)


def main():
    """Main function to fetch and display top 10 Nifty gainers from NSE and BSE."""
    # Setup logging
    logger = setup_logging(log_level="INFO", log_file="logs/apiclient.log")

    logger.info("Starting Nifty Index top gainers analysis")

    # Create API client
    client = NiftyAPIClient()

    # Fetch NSE top gainers
    logger.info("Fetching NSE top gainers...")
    nse_result = client.get_nse_top_gainers(limit=10)
    display_gainers("TOP 10 NSE (National Stock Exchange) GAINERS", nse_result)
    logger.info(f"NSE: Found {len(nse_result.top_gainers)} top gainers")

    # Fetch BSE top gainers
    logger.info("Fetching BSE top gainers...")
    bse_result = client.get_bse_top_gainers(limit=10)
    display_gainers("TOP 10 BSE (Bombay Stock Exchange) GAINERS", bse_result)
    logger.info(f"BSE: Found {len(bse_result.top_gainers)} top gainers")

    # Fetch combined top gainers
    logger.info("Fetching combined top gainers...")
    combined_result = client.get_top_gainers(limit=10)
    display_gainers("TOP 10 NIFTY INDEX GAINERS (COMBINED)", combined_result)
    logger.info(f"Combined: Found {len(combined_result.top_gainers)} top gainers")

    # Save results to JSON files
    try:
        # NSE results
        nse_data = {
            "exchange": "NSE",
            "timestamp": nse_result.timestamp.isoformat(),
            "total_stocks_analyzed": nse_result.total_stocks_analyzed,
            "top_gainers": [
                {
                    "symbol": stock.symbol,
                    "name": stock.name,
                    "current_price": stock.current_price,
                    "previous_close": stock.previous_close,
                    "gain_amount": stock.gain_amount,
                    "gain_percent": stock.gain_percent,
                }
                for stock in nse_result.top_gainers
            ],
        }
        save_results_to_json("nse_top_gainers.json", nse_data)
        logger.info("NSE results saved to results/nse_top_gainers.json")

        # BSE results
        bse_data = {
            "exchange": "BSE",
            "timestamp": bse_result.timestamp.isoformat(),
            "total_stocks_analyzed": bse_result.total_stocks_analyzed,
            "top_gainers": [
                {
                    "symbol": stock.symbol,
                    "name": stock.name,
                    "current_price": stock.current_price,
                    "previous_close": stock.previous_close,
                    "gain_amount": stock.gain_amount,
                    "gain_percent": stock.gain_percent,
                }
                for stock in bse_result.top_gainers
            ],
        }
        save_results_to_json("bse_top_gainers.json", bse_data)
        logger.info("BSE results saved to results/bse_top_gainers.json")

        # Combined results
        combined_data = {
            "exchange": "Combined (NSE + BSE)",
            "timestamp": combined_result.timestamp.isoformat(),
            "total_stocks_analyzed": combined_result.total_stocks_analyzed,
            "top_gainers": [
                {
                    "symbol": stock.symbol,
                    "name": stock.name,
                    "current_price": stock.current_price,
                    "previous_close": stock.previous_close,
                    "gain_amount": stock.gain_amount,
                    "gain_percent": stock.gain_percent,
                }
                for stock in combined_result.top_gainers
            ],
        }
        save_results_to_json("top_gainers_combined.json", combined_data)
        logger.info("Combined results saved to results/top_gainers_combined.json")

        print("\n✅ All results saved to results/ directory")
    except Exception as e:
        logger.error(f"Error saving results: {str(e)}")
        print(f"\n❌ Error saving results: {str(e)}")


if __name__ == "__main__":
    main()
