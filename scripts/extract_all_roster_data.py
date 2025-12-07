"""
Script to extract all historical roster data from ESPN API
Attempts to pull data for seasons 2011-2024

Run this script from the project root directory:
    python3 scripts/extract_all_roster_data.py
"""

import sys
import os
import time

# Add parent directory to path to import project modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from espn_api.football import League
from utils.roster_data_extractor import (
    extract_weekly_rosters,
    extract_season_transactions,
    extract_draft_picks,
    extract_weekly_lineups
)
import pandas as pd
from datetime import datetime
import streamlit as st

# ESPN API credentials from Streamlit secrets
try:
    LEAGUE_ID = st.secrets["espn"]["LEAGUE_ID"]
    ESPN_S2 = st.secrets["espn"]["ESPN_S2"]
    SWID = st.secrets["espn"]["SWID"]
except Exception:
    print("ERROR: Could not load ESPN credentials from Streamlit secrets")
    print("Make sure Streamlit secrets are configured with ESPN API credentials")
    sys.exit(1)


def get_fantasy_season_weeks(year):
    """
    Determine the last week of the fantasy season

    2019-2020: Fantasy season ends week 16 (before NFL 17-game season)
    2021+: Fantasy season ends week 17 (after NFL expanded to 18 weeks)

    Returns:
        int: Last fantasy week number
    """
    if year <= 2020:
        return 16  # Fantasy ends week 16 for 2019-2020
    else:
        return 17  # Fantasy ends week 17 for 2021+


def main():
    """Main extraction function"""
    all_rosters = []
    all_transactions = []
    all_drafts = []
    all_lineups = []

    # Track success/failure by season
    successful_seasons = []
    failed_seasons = []

    print("=" * 80)
    print("ESPN API Historical Roster Data Extraction")
    print("=" * 80)
    print(f"Started at: {datetime.now()}")
    print(f"League ID: {LEAGUE_ID}")
    print()

    # Extract data for each season
    for year in range(2011, 2026):  # Include 2025
        print(f"\n{'=' * 80}")
        print(f"EXTRACTING DATA FOR {year} SEASON")
        print(f"{'=' * 80}\n")

        try:
            # Connect to league for this year
            print(f"Connecting to ESPN API for {year}...")
            league = League(
                league_id=LEAGUE_ID,
                year=year,
                espn_s2=ESPN_S2,
                swid=SWID
            )
            print(f"✓ Connected successfully!")
            print(f"  League: {league.settings.name if hasattr(league.settings, 'name') else 'N/A'}")
            print(f"  Teams: {len(league.teams)}")

            # Determine weeks to extract using hardcoded fantasy season limits
            fantasy_season_end = get_fantasy_season_weeks(year)

            print(f"  Regular Season Weeks: {league.settings.reg_season_count}")
            print(f"  Fantasy Season End: Week {fantasy_season_end}")

            # For current season (2025), only pull completed weeks
            if year == 2025:
                # Use current week to determine how many weeks are completed
                current_week = league.current_week
                last_completed_week = current_week - 1

                # Don't go beyond fantasy season end OR completed weeks
                weeks_to_pull = min(fantasy_season_end, last_completed_week)

                print(f"  Current Week: {current_week}")
                print(f"  Last Completed Week: {last_completed_week}")
                print(f"  Weeks to Pull: {weeks_to_pull} (limited by completed weeks)")
            else:
                # For historical seasons, pull all fantasy season weeks
                weeks_to_pull = fantasy_season_end
                print(f"  Weeks to Pull: {weeks_to_pull}")

            # Extract weekly rosters
            print(f"\nExtracting weekly rosters...")
            roster_count = 0
            for week in range(1, weeks_to_pull + 1):
                rosters = extract_weekly_rosters(league, year, week)
                all_rosters.extend(rosters)
                roster_count += len(rosters)
                print(f"  Week {week}: {len(rosters)} roster entries")
                # Small delay to avoid rate limiting
                time.sleep(0.1)

            # Extract transactions
            print(f"\nExtracting transactions...")
            transactions = extract_season_transactions(league, year)
            all_transactions.extend(transactions)
            print(f"  Transactions: {len(transactions)} entries")

            # Extract draft picks
            print(f"\nExtracting draft picks...")
            draft = extract_draft_picks(league, year)
            all_drafts.extend(draft)
            print(f"  Draft: {len(draft)} picks")

            # Extract weekly lineups
            print(f"\nExtracting weekly lineups...")
            lineup_count = 0
            for week in range(1, weeks_to_pull + 1):
                lineups = extract_weekly_lineups(league, year, week)
                all_lineups.extend(lineups)
                lineup_count += len(lineups)
                # Small delay to avoid rate limiting
                time.sleep(0.1)
            print(f"  Lineups: {lineup_count} team-weeks")

            print(f"\n✓ Successfully extracted data for {year}")
            print(f"  Summary: {roster_count} rosters, {len(transactions)} transactions, {len(draft)} draft picks, {lineup_count} lineups")
            successful_seasons.append(year)

        except Exception as e:
            print(f"\n✗ ERROR: Could not extract data for {year}")
            print(f"  Reason: {str(e)}")
            print(f"  Continuing to next season...")
            failed_seasons.append((year, str(e)))
            continue

    # Save all data to CSV files
    print(f"\n{'=' * 80}")
    print("SAVING DATA TO CSV FILES")
    print(f"{'=' * 80}\n")

    if all_rosters:
        df = pd.DataFrame(all_rosters)
        df.insert(0, 'Roster#', range(1, len(df) + 1))
        df.to_csv('Rosters.csv', index=False)
        print(f"✓ Rosters.csv: {len(df):,} rows")
    else:
        print("⚠ No roster data extracted")

    if all_transactions:
        df = pd.DataFrame(all_transactions)
        df.insert(0, 'Transaction#', range(1, len(df) + 1))
        df.to_csv('Transactions.csv', index=False)
        print(f"✓ Transactions.csv: {len(df):,} rows")
    else:
        print("⚠ No transaction data extracted")

    if all_drafts:
        df = pd.DataFrame(all_drafts)
        df.insert(0, 'Pick#', range(1, len(df) + 1))
        df.to_csv('DraftPicks.csv', index=False)
        print(f"✓ DraftPicks.csv: {len(df):,} rows")
    else:
        print("⚠ No draft data extracted")

    if all_lineups:
        df = pd.DataFrame(all_lineups)
        df.insert(0, 'Lineup#', range(1, len(df) + 1))
        df.to_csv('WeeklyLineups.csv', index=False)
        print(f"✓ WeeklyLineups.csv: {len(df):,} rows")
    else:
        print("⚠ No lineup data extracted")

    # Print summary report
    print(f"\n{'=' * 80}")
    print("EXTRACTION SUMMARY")
    print(f"{'=' * 80}\n")

    print(f"Successful seasons ({len(successful_seasons)}): {', '.join(map(str, successful_seasons))}")

    if failed_seasons:
        print(f"\nFailed seasons ({len(failed_seasons)}):")
        for year, error in failed_seasons:
            print(f"  {year}: {error}")
    else:
        print("\nAll seasons extracted successfully!")

    print(f"\n{'=' * 80}")
    print("EXTRACTION COMPLETE")
    print(f"{'=' * 80}")
    print(f"Finished at: {datetime.now()}")


if __name__ == "__main__":
    main()
