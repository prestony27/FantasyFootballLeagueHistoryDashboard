"""
Record calculation utilities for League Record Books
All calculations exclude BYE and Playoff Purgatory game types
"""

import pandas as pd
import streamlit as st


def filter_valid_games(games_df):
    """
    Filter out BYE and Playoff Purgatory games

    Args:
        games_df (DataFrame): Games data

    Returns:
        DataFrame: Filtered games excluding BYE and Playoff Purgatory
    """
    return games_df[
        (games_df['Game Type'] != 'BYE') &
        (games_df['Game Type'] != 'Playoff Purgatory')
    ].copy()


@st.cache_data
def calculate_most_regular_season_wins(games_df, teams_df):
    """
    Calculate most wins in a single regular season

    Returns:
        list: List of dicts with owner, value, season, details
    """
    filtered_games = filter_valid_games(games_df)
    regular_season_games = filtered_games[filtered_games['Game Type'] == 'Regular Season']

    records = []

    # Get all unique year-owner combinations
    all_owners = pd.concat([regular_season_games['HomeManager'], regular_season_games['AwayManager']]).unique()
    all_years = regular_season_games['Year'].unique()

    for year in all_years:
        year_games = regular_season_games[regular_season_games['Year'] == year]

        for owner in all_owners:
            # Count wins for this owner in this season
            home_wins = len(year_games[(year_games['HomeManager'] == owner) & (year_games['Win'] == owner)])
            away_wins = len(year_games[(year_games['AwayManager'] == owner) & (year_games['Win'] == owner)])
            total_wins = home_wins + away_wins

            if total_wins > 0:  # Only include if they had wins
                # Get team name
                team_info = teams_df[(teams_df['Year'] == year) & (teams_df['Owner'] == owner)]
                team_name = team_info.iloc[0]['Team Name'] if not team_info.empty else ""

                records.append({
                    'owner': owner,
                    'value': total_wins,
                    'season': int(year),
                    'details': f"{team_name}" if team_name else ""
                })

    # Sort by value descending
    records.sort(key=lambda x: x['value'], reverse=True)

    return records


@st.cache_data
def calculate_highest_scoring_game(games_df):
    """
    Calculate highest scoring individual game by an owner

    Returns:
        list: List of dicts with owner, value, season, details
    """
    filtered_games = filter_valid_games(games_df)

    records = []

    # Check home scores
    for _, game in filtered_games.iterrows():
        if game['HomeManager'] != 'BYE':
            records.append({
                'owner': game['HomeManager'],
                'value': game['HomeScore'],
                'season': int(game['Year']),
                'details': f"Week {int(game['Week'])} vs {game['AwayManager']} ({game['Game Type']})"
            })

        if game['AwayManager'] != 'BYE':
            records.append({
                'owner': game['AwayManager'],
                'value': game['AwayScore'],
                'season': int(game['Year']),
                'details': f"Week {int(game['Week'])} @ {game['HomeManager']} ({game['Game Type']})"
            })

    # Sort by value descending
    records.sort(key=lambda x: x['value'], reverse=True)

    return records


@st.cache_data
def calculate_lowest_scoring_game(games_df):
    """
    Calculate lowest scoring individual game by an owner

    Returns:
        list: List of dicts with owner, value, season, details
    """
    filtered_games = filter_valid_games(games_df)

    records = []

    # Check home scores
    for _, game in filtered_games.iterrows():
        if game['HomeManager'] != 'BYE':
            records.append({
                'owner': game['HomeManager'],
                'value': game['HomeScore'],
                'season': int(game['Year']),
                'details': f"Week {int(game['Week'])} vs {game['AwayManager']} ({game['Game Type']})"
            })

        if game['AwayManager'] != 'BYE':
            records.append({
                'owner': game['AwayManager'],
                'value': game['AwayScore'],
                'season': int(game['Year']),
                'details': f"Week {int(game['Week'])} @ {game['HomeManager']} ({game['Game Type']})"
            })

    # Sort by value ascending (lowest first)
    records.sort(key=lambda x: x['value'])

    return records


@st.cache_data
def calculate_highest_scoring_matchup(games_df):
    """
    Calculate highest combined score in a single matchup

    Returns:
        list: List of dicts with owner (matchup description), value, season, details
    """
    filtered_games = filter_valid_games(games_df)

    records = []

    for _, game in filtered_games.iterrows():
        if game['HomeManager'] != 'BYE' and game['AwayManager'] != 'BYE':
            combined_score = game['HomeScore'] + game['AwayScore']
            matchup_desc = f"{game['HomeManager']} vs {game['AwayManager']}"

            records.append({
                'owner': matchup_desc,
                'value': combined_score,
                'season': int(game['Year']),
                'details': f"Week {int(game['Week'])} - {game['HomeScore']:.1f} to {game['AwayScore']:.1f} ({game['Game Type']})"
            })

    # Sort by value descending
    records.sort(key=lambda x: x['value'], reverse=True)

    return records


@st.cache_data
def calculate_lowest_scoring_matchup(games_df):
    """
    Calculate lowest combined score in a single matchup

    Returns:
        list: List of dicts with owner (matchup description), value, season, details
    """
    filtered_games = filter_valid_games(games_df)

    records = []

    for _, game in filtered_games.iterrows():
        if game['HomeManager'] != 'BYE' and game['AwayManager'] != 'BYE':
            combined_score = game['HomeScore'] + game['AwayScore']
            matchup_desc = f"{game['HomeManager']} vs {game['AwayManager']}"

            records.append({
                'owner': matchup_desc,
                'value': combined_score,
                'season': int(game['Year']),
                'details': f"Week {int(game['Week'])} - {game['HomeScore']:.1f} to {game['AwayScore']:.1f} ({game['Game Type']})"
            })

    # Sort by value ascending (lowest first)
    records.sort(key=lambda x: x['value'])

    return records
