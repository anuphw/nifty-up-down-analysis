#!/usr/bin/env python3
"""Script to pull and cache historical data for all Indian stock indices."""

import sys
from data import INDICES, ensure_historical_data, get_data_status

def pull_all_data():
    """Pull historical data for all supported indices."""
    print("📊 Pulling historical data for Indian stock indices...")
    print("=" * 60)

    success_count = 0
    total_count = len(INDICES)

    for key, config in INDICES.items():
        symbol = config["symbol"]
        name = config["name"]

        print(f"\n--- Processing {name} ({symbol}) ---")

        try:
            success = ensure_historical_data(symbol)
            if success:
                success_count += 1
                print(f"✅ Successfully cached data for {name}")
            else:
                print(f"❌ Failed to cache data for {name}")

        except Exception as e:
            print(f"❌ Error processing {name}: {e}")

        print("-" * 50)

    print(f"\n📈 Data pulling completed: {success_count}/{total_count} successful")

    # Show final status
    print("\n=== Final Database Status ===")
    status = get_data_status()
    for key, info in status.items():
        if info['total_records'] > 0:
            print(f"{info['name']}: {info['total_records']} records "
                  f"({info['earliest_date']} to {info['latest_date']})")
        else:
            print(f"{info['name']}: No data")

def pull_specific_index(index_key: str):
    """Pull data for a specific index."""
    if index_key not in INDICES:
        print(f"❌ Unknown index: {index_key}")
        print(f"Available indices: {', '.join(INDICES.keys())}")
        return

    config = INDICES[index_key]
    symbol = config["symbol"]
    name = config["name"]

    print(f"📊 Pulling historical data for {name} ({symbol})...")

    try:
        success = ensure_historical_data(symbol)
        if success:
            status = get_data_status()[index_key]
            print(f"✅ Successfully cached {status['total_records']} records for {name}")
            print(f"📅 Date range: {status['earliest_date']} to {status['latest_date']}")
        else:
            print(f"❌ Failed to cache data for {name}")

    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    """Main function to handle command line arguments."""
    if len(sys.argv) > 1:
        index_key = sys.argv[1].lower()
        pull_specific_index(index_key)
    else:
        pull_all_data()

if __name__ == "__main__":
    main()