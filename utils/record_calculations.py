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


def calculate_streaks_for_owner(owner, games_sorted, win_or_loss):
    """
    Helper function to calculate win or loss streaks for an owner

    Args:
        owner (str): Owner name
        games_sorted (DataFrame): Games sorted by Year, Week
        win_or_loss (str): 'Win' or 'Loss'

    Returns:
        list: List of streak dicts
    """
    streaks = []
    current_streak = 0
    streak_start_year = None
    streak_start_week = None
    streak_end_year = None
    streak_end_week = None

    for _, game in games_sorted.iterrows():
        # Check if owner participated in this game
        if game['HomeManager'] == owner:
            result = game['Win'] == owner if win_or_loss == 'Win' else game['Loss'] == owner
        elif game['AwayManager'] == owner:
            result = game['Win'] == owner if win_or_loss == 'Win' else game['Loss'] == owner
        else:
            continue  # Owner not in this game

        if result:
            if current_streak == 0:
                streak_start_year = game['Year']
                streak_start_week = game['Week']
            current_streak += 1
            streak_end_year = game['Year']
            streak_end_week = game['Week']
        else:
            # Streak ended
            if current_streak > 0:
                streaks.append({
                    'owner': owner,
                    'value': current_streak,
                    'season': int(streak_start_year),
                    'details': f"Week {int(streak_start_week)} {int(streak_start_year)} - Week {int(streak_end_week)} {int(streak_end_year)}"
                })
            current_streak = 0

    # Handle streak that extends to end of data
    if current_streak > 0:
        streaks.append({
            'owner': owner,
            'value': current_streak,
            'season': int(streak_start_year),
            'details': f"Week {int(streak_start_week)} {int(streak_start_year)} - Week {int(streak_end_week)} {int(streak_end_year)}"
        })

    return streaks


@st.cache_data
def calculate_longest_winning_streak(games_df):
    """Calculate longest winning streak across all games"""
    filtered_games = filter_valid_games(games_df)
    games_sorted = filtered_games.sort_values(['Year', 'Week']).reset_index(drop=True)

    all_owners = pd.concat([games_sorted['HomeManager'], games_sorted['AwayManager']]).unique()
    all_owners = [o for o in all_owners if o != 'BYE']

    all_streaks = []
    for owner in all_owners:
        owner_streaks = calculate_streaks_for_owner(owner, games_sorted, 'Win')
        all_streaks.extend(owner_streaks)

    all_streaks.sort(key=lambda x: x['value'], reverse=True)
    return all_streaks


@st.cache_data
def calculate_longest_losing_streak(games_df):
    """Calculate longest losing streak across all games"""
    filtered_games = filter_valid_games(games_df)
    games_sorted = filtered_games.sort_values(['Year', 'Week']).reset_index(drop=True)

    all_owners = pd.concat([games_sorted['HomeManager'], games_sorted['AwayManager']]).unique()
    all_owners = [o for o in all_owners if o != 'BYE']

    all_streaks = []
    for owner in all_owners:
        owner_streaks = calculate_streaks_for_owner(owner, games_sorted, 'Loss')
        all_streaks.extend(owner_streaks)

    all_streaks.sort(key=lambda x: x['value'], reverse=True)
    return all_streaks


@st.cache_data
def calculate_longest_regular_season_winning_streak(games_df):
    """Calculate longest winning streak in regular season only"""
    filtered_games = filter_valid_games(games_df)
    regular_season = filtered_games[filtered_games['Game Type'] == 'Regular Season']
    games_sorted = regular_season.sort_values(['Year', 'Week']).reset_index(drop=True)

    all_owners = pd.concat([games_sorted['HomeManager'], games_sorted['AwayManager']]).unique()
    all_owners = [o for o in all_owners if o != 'BYE']

    all_streaks = []
    for owner in all_owners:
        owner_streaks = calculate_streaks_for_owner(owner, games_sorted, 'Win')
        all_streaks.extend(owner_streaks)

    all_streaks.sort(key=lambda x: x['value'], reverse=True)
    return all_streaks


@st.cache_data
def calculate_longest_regular_season_losing_streak(games_df):
    """Calculate longest losing streak in regular season only"""
    filtered_games = filter_valid_games(games_df)
    regular_season = filtered_games[filtered_games['Game Type'] == 'Regular Season']
    games_sorted = regular_season.sort_values(['Year', 'Week']).reset_index(drop=True)

    all_owners = pd.concat([games_sorted['HomeManager'], games_sorted['AwayManager']]).unique()
    all_owners = [o for o in all_owners if o != 'BYE']

    all_streaks = []
    for owner in all_owners:
        owner_streaks = calculate_streaks_for_owner(owner, games_sorted, 'Loss')
        all_streaks.extend(owner_streaks)

    all_streaks.sort(key=lambda x: x['value'], reverse=True)
    return all_streaks


@st.cache_data
def calculate_longest_playoff_winning_streak(games_df):
    """Calculate longest winning streak in playoff games only"""
    filtered_games = filter_valid_games(games_df)
    playoff_games = filtered_games[filtered_games['Game Type'] != 'Regular Season']
    games_sorted = playoff_games.sort_values(['Year', 'Week']).reset_index(drop=True)

    all_owners = pd.concat([games_sorted['HomeManager'], games_sorted['AwayManager']]).unique()
    all_owners = [o for o in all_owners if o != 'BYE']

    all_streaks = []
    for owner in all_owners:
        owner_streaks = calculate_streaks_for_owner(owner, games_sorted, 'Win')
        all_streaks.extend(owner_streaks)

    all_streaks.sort(key=lambda x: x['value'], reverse=True)
    return all_streaks


@st.cache_data
def calculate_longest_playoff_losing_streak(games_df):
    """Calculate longest losing streak in playoff games only"""
    filtered_games = filter_valid_games(games_df)
    playoff_games = filtered_games[filtered_games['Game Type'] != 'Regular Season']
    games_sorted = playoff_games.sort_values(['Year', 'Week']).reset_index(drop=True)

    all_owners = pd.concat([games_sorted['HomeManager'], games_sorted['AwayManager']]).unique()
    all_owners = [o for o in all_owners if o != 'BYE']

    all_streaks = []
    for owner in all_owners:
        owner_streaks = calculate_streaks_for_owner(owner, games_sorted, 'Loss')
        all_streaks.extend(owner_streaks)

    all_streaks.sort(key=lambda x: x['value'], reverse=True)
    return all_streaks


@st.cache_data
def calculate_highest_scoring_season_total(games_df, teams_df):
    """Calculate highest total points scored in a regular season (excludes 2025)"""
    filtered_games = filter_valid_games(games_df)
    # Only regular season games
    regular_season_games = filtered_games[filtered_games['Game Type'] == 'Regular Season']

    records = []
    all_years = regular_season_games['Year'].unique()
    # Exclude 2025 since season isn't complete
    all_years = [y for y in all_years if y != 2025]

    for year in all_years:
        year_games = regular_season_games[regular_season_games['Year'] == year]
        all_owners = pd.concat([year_games['HomeManager'], year_games['AwayManager']]).unique()
        all_owners = [o for o in all_owners if o != 'BYE']

        for owner in all_owners:
            home_games = year_games[year_games['HomeManager'] == owner]
            away_games = year_games[year_games['AwayManager'] == owner]

            total_points = home_games['HomeScore'].sum() + away_games['AwayScore'].sum()
            num_games = len(home_games) + len(away_games)

            if num_games > 0:
                # Get team name
                team_info = teams_df[(teams_df['Year'] == year) & (teams_df['Owner'] == owner)]
                team_name = team_info.iloc[0]['Team Name'] if not team_info.empty else ""

                records.append({
                    'owner': owner,
                    'value': total_points,
                    'season': int(year),
                    'details': f"{num_games} games - {team_name}" if team_name else f"{num_games} games"
                })

    records.sort(key=lambda x: x['value'], reverse=True)
    return records


@st.cache_data
def calculate_lowest_scoring_season_total(games_df, teams_df):
    """Calculate lowest total points scored in a regular season (excludes 2025)"""
    filtered_games = filter_valid_games(games_df)
    # Only regular season games
    regular_season_games = filtered_games[filtered_games['Game Type'] == 'Regular Season']

    records = []
    all_years = regular_season_games['Year'].unique()
    # Exclude 2025 since season isn't complete
    all_years = [y for y in all_years if y != 2025]

    for year in all_years:
        year_games = regular_season_games[regular_season_games['Year'] == year]
        all_owners = pd.concat([year_games['HomeManager'], year_games['AwayManager']]).unique()
        all_owners = [o for o in all_owners if o != 'BYE']

        for owner in all_owners:
            home_games = year_games[year_games['HomeManager'] == owner]
            away_games = year_games[year_games['AwayManager'] == owner]

            total_points = home_games['HomeScore'].sum() + away_games['AwayScore'].sum()
            num_games = len(home_games) + len(away_games)

            if num_games > 0:
                # Get team name
                team_info = teams_df[(teams_df['Year'] == year) & (teams_df['Owner'] == owner)]
                team_name = team_info.iloc[0]['Team Name'] if not team_info.empty else ""

                records.append({
                    'owner': owner,
                    'value': total_points,
                    'season': int(year),
                    'details': f"{num_games} games - {team_name}" if team_name else f"{num_games} games"
                })

    records.sort(key=lambda x: x['value'])
    return records


@st.cache_data
def calculate_highest_scoring_playoffs(games_df, teams_df):
    """Calculate highest total points scored in playoffs (Round 1, Round 2, Round 3, Sacko Bowl only)"""
    filtered_games = filter_valid_games(games_df)
    # Only playoff games (Round 1, Round 2, Round 3, Sacko Bowl)
    playoff_types = ['Round 1', 'Round 2', 'Round 3', 'Sacko Bowl']
    playoff_games = filtered_games[filtered_games['Game Type'].isin(playoff_types)]

    records = []
    all_years = playoff_games['Year'].unique()

    for year in all_years:
        year_games = playoff_games[playoff_games['Year'] == year]
        all_owners = pd.concat([year_games['HomeManager'], year_games['AwayManager']]).unique()
        all_owners = [o for o in all_owners if o != 'BYE']

        for owner in all_owners:
            home_games = year_games[year_games['HomeManager'] == owner]
            away_games = year_games[year_games['AwayManager'] == owner]

            total_points = home_games['HomeScore'].sum() + away_games['AwayScore'].sum()
            num_games = len(home_games) + len(away_games)

            if num_games > 0:
                # Get team name
                team_info = teams_df[(teams_df['Year'] == year) & (teams_df['Owner'] == owner)]
                team_name = team_info.iloc[0]['Team Name'] if not team_info.empty else ""

                records.append({
                    'owner': owner,
                    'value': total_points,
                    'season': int(year),
                    'details': f"{num_games} playoff games - {team_name}" if team_name else f"{num_games} playoff games"
                })

    records.sort(key=lambda x: x['value'], reverse=True)
    return records


@st.cache_data
def calculate_lowest_scoring_playoffs(games_df, teams_df):
    """Calculate lowest total points scored in playoffs (Round 1, Round 2, Round 3, Sacko Bowl only)"""
    filtered_games = filter_valid_games(games_df)
    # Only playoff games (Round 1, Round 2, Round 3, Sacko Bowl)
    playoff_types = ['Round 1', 'Round 2', 'Round 3', 'Sacko Bowl']
    playoff_games = filtered_games[filtered_games['Game Type'].isin(playoff_types)]

    records = []
    all_years = playoff_games['Year'].unique()

    for year in all_years:
        year_games = playoff_games[playoff_games['Year'] == year]
        all_owners = pd.concat([year_games['HomeManager'], year_games['AwayManager']]).unique()
        all_owners = [o for o in all_owners if o != 'BYE']

        for owner in all_owners:
            home_games = year_games[year_games['HomeManager'] == owner]
            away_games = year_games[year_games['AwayManager'] == owner]

            total_points = home_games['HomeScore'].sum() + away_games['AwayScore'].sum()
            num_games = len(home_games) + len(away_games)

            if num_games > 0:
                # Get team name
                team_info = teams_df[(teams_df['Year'] == year) & (teams_df['Owner'] == owner)]
                team_name = team_info.iloc[0]['Team Name'] if not team_info.empty else ""

                records.append({
                    'owner': owner,
                    'value': total_points,
                    'season': int(year),
                    'details': f"{num_games} playoff games - {team_name}" if team_name else f"{num_games} playoff games"
                })

    records.sort(key=lambda x: x['value'])
    return records


@st.cache_data
def calculate_highest_scoring_season_avg(games_df, teams_df):
    """Calculate highest average points per game in a season"""
    filtered_games = filter_valid_games(games_df)

    records = []
    all_years = filtered_games['Year'].unique()

    for year in all_years:
        year_games = filtered_games[filtered_games['Year'] == year]
        all_owners = pd.concat([year_games['HomeManager'], year_games['AwayManager']]).unique()
        all_owners = [o for o in all_owners if o != 'BYE']

        for owner in all_owners:
            home_games = year_games[year_games['HomeManager'] == owner]
            away_games = year_games[year_games['AwayManager'] == owner]

            total_points = home_games['HomeScore'].sum() + away_games['AwayScore'].sum()
            num_games = len(home_games) + len(away_games)

            if num_games > 0:
                avg_points = total_points / num_games

                # Get team name
                team_info = teams_df[(teams_df['Year'] == year) & (teams_df['Owner'] == owner)]
                team_name = team_info.iloc[0]['Team Name'] if not team_info.empty else ""

                records.append({
                    'owner': owner,
                    'value': avg_points,
                    'season': int(year),
                    'details': f"{num_games} games, {total_points:.1f} total pts - {team_name}" if team_name else f"{num_games} games, {total_points:.1f} total pts"
                })

    records.sort(key=lambda x: x['value'], reverse=True)
    return records


@st.cache_data
def calculate_lowest_scoring_season_avg(games_df, teams_df):
    """Calculate lowest average points per game in a season"""
    filtered_games = filter_valid_games(games_df)

    records = []
    all_years = filtered_games['Year'].unique()

    for year in all_years:
        year_games = filtered_games[filtered_games['Year'] == year]
        all_owners = pd.concat([year_games['HomeManager'], year_games['AwayManager']]).unique()
        all_owners = [o for o in all_owners if o != 'BYE']

        for owner in all_owners:
            home_games = year_games[year_games['HomeManager'] == owner]
            away_games = year_games[year_games['AwayManager'] == owner]

            total_points = home_games['HomeScore'].sum() + away_games['AwayScore'].sum()
            num_games = len(home_games) + len(away_games)

            if num_games > 0:
                avg_points = total_points / num_games

                # Get team name
                team_info = teams_df[(teams_df['Year'] == year) & (teams_df['Owner'] == owner)]
                team_name = team_info.iloc[0]['Team Name'] if not team_info.empty else ""

                records.append({
                    'owner': owner,
                    'value': avg_points,
                    'season': int(year),
                    'details': f"{num_games} games, {total_points:.1f} total pts - {team_name}" if team_name else f"{num_games} games, {total_points:.1f} total pts"
                })

    records.sort(key=lambda x: x['value'])
    return records


@st.cache_data
def calculate_longest_playoff_streak(games_df, teams_df):
    """
    Calculate longest streak of consecutive playoff appearances
    Making playoffs = playing in Round 1 or having a BYE
    Skip seasons where owner didn't participate
    """
    records = []
    all_owners = teams_df['Owner'].unique()

    for owner in all_owners:
        owner_teams = teams_df[teams_df['Owner'] == owner].sort_values('Year')

        current_streak = 0
        streak_start_year = None
        streak_end_year = None

        for _, team in owner_teams.iterrows():
            year = team['Year']

            # Check if owner played in Round 1 or had a BYE
            year_games = games_df[games_df['Year'] == year]
            round1_games = year_games[year_games['Game Type'] == 'Round 1']
            bye_games = year_games[year_games['Game Type'] == 'BYE']

            # Check if owner played in Round 1
            played_round1 = ((round1_games['HomeManager'] == owner) |
                           (round1_games['AwayManager'] == owner)).any()

            # Check if owner had a BYE
            had_bye = ((bye_games['HomeManager'] == owner) |
                      (bye_games['AwayManager'] == owner)).any()

            made_playoffs = played_round1 or had_bye

            if made_playoffs:
                if current_streak == 0:
                    streak_start_year = year
                current_streak += 1
                streak_end_year = year
            else:
                # Streak ended
                if current_streak > 0:
                    records.append({
                        'owner': owner,
                        'value': current_streak,
                        'season': int(streak_start_year),
                        'details': f"{int(streak_start_year)} - {int(streak_end_year)}" if streak_start_year != streak_end_year else f"{int(streak_start_year)}"
                    })
                current_streak = 0

        # Handle streak that extends to end of data
        if current_streak > 0:
            records.append({
                'owner': owner,
                'value': current_streak,
                'season': int(streak_start_year),
                'details': f"{int(streak_start_year)} - {int(streak_end_year)}" if streak_start_year != streak_end_year else f"{int(streak_start_year)}"
            })

    records.sort(key=lambda x: x['value'], reverse=True)
    return records


@st.cache_data
def calculate_longest_playoff_drought(games_df, teams_df):
    """
    Calculate longest streak of consecutive seasons missing playoffs
    Missing playoffs = did NOT play in Round 1 and did NOT have a BYE
    Skip seasons where owner didn't participate
    """
    records = []
    all_owners = teams_df['Owner'].unique()

    for owner in all_owners:
        owner_teams = teams_df[teams_df['Owner'] == owner].sort_values('Year')

        current_streak = 0
        streak_start_year = None
        streak_end_year = None

        for _, team in owner_teams.iterrows():
            year = team['Year']

            # Check if owner played in Round 1 or had a BYE
            year_games = games_df[games_df['Year'] == year]
            round1_games = year_games[year_games['Game Type'] == 'Round 1']
            bye_games = year_games[year_games['Game Type'] == 'BYE']

            # Check if owner played in Round 1
            played_round1 = ((round1_games['HomeManager'] == owner) |
                           (round1_games['AwayManager'] == owner)).any()

            # Check if owner had a BYE
            had_bye = ((bye_games['HomeManager'] == owner) |
                      (bye_games['AwayManager'] == owner)).any()

            missed_playoffs = not (played_round1 or had_bye)

            if missed_playoffs:
                if current_streak == 0:
                    streak_start_year = year
                current_streak += 1
                streak_end_year = year
            else:
                # Streak ended
                if current_streak > 0:
                    records.append({
                        'owner': owner,
                        'value': current_streak,
                        'season': int(streak_start_year),
                        'details': f"{int(streak_start_year)} - {int(streak_end_year)}" if streak_start_year != streak_end_year else f"{int(streak_start_year)}"
                    })
                current_streak = 0

        # Handle streak that extends to end of data
        if current_streak > 0:
            records.append({
                'owner': owner,
                'value': current_streak,
                'season': int(streak_start_year),
                'details': f"{int(streak_start_year)} - {int(streak_end_year)}" if streak_start_year != streak_end_year else f"{int(streak_start_year)}"
            })

    records.sort(key=lambda x: x['value'], reverse=True)
    return records


@st.cache_data
def calculate_biggest_blowout(games_df):
    """Calculate biggest margin of victory (blowout wins)"""
    filtered_games = filter_valid_games(games_df)

    records = []

    for _, game in filtered_games.iterrows():
        home_score = game['HomeScore']
        away_score = game['AwayScore']
        margin = abs(home_score - away_score)

        # Determine winner and loser
        if game['Win'] == game['HomeManager']:
            winner = game['HomeManager']
            winner_score = home_score
            loser = game['AwayManager']
            loser_score = away_score
        else:
            winner = game['AwayManager']
            winner_score = away_score
            loser = game['HomeManager']
            loser_score = home_score

        records.append({
            'owner': winner,
            'value': margin,
            'season': int(game['Year']),
            'details': f"Week {int(game['Week'])} - {winner} {winner_score:.1f}, {loser} {loser_score:.1f}"
        })

    records.sort(key=lambda x: x['value'], reverse=True)
    return records


@st.cache_data
def calculate_all_ties(games_df):
    """List all tied games in league history"""
    filtered_games = filter_valid_games(games_df)

    # Filter to only tie games
    tie_games = filtered_games[filtered_games['Tie?'] == True]

    records = []

    for _, game in tie_games.iterrows():
        home_manager = game['HomeManager']
        away_manager = game['AwayManager']
        score = game['HomeScore']  # Both scores are the same in a tie

        # Determine who won the tiebreaker
        if game['Win'] == home_manager:
            tiebreaker_winner = home_manager
        else:
            tiebreaker_winner = away_manager

        records.append({
            'owner': tiebreaker_winner,  # Use tiebreaker winner as the "owner" for display
            'value': score,
            'season': int(game['Year']),
            'details': f"Week {int(game['Week'])} - {home_manager} vs {away_manager} ({score:.1f}-{score:.1f})"
        })

    # Sort by year (descending) then week (descending) to show most recent first
    records.sort(key=lambda x: (x['season'], int(x['details'].split('Week ')[1].split(' ')[0])), reverse=True)
    return records


# ========================
# ROSTER-BASED RECORDS (Data goes back to 2019)
# ========================

@st.cache_data
def calculate_highest_scoring_player(rosters_df):
    """
    Find highest single-week player performance
    (Roster data available going back to 2019)
    """
    records = []

    # Only count players who actually played (exclude bench and IR)
    starters = rosters_df[~rosters_df['LineupSlot'].isin(['BE', 'IR'])].copy()

    for _, row in starters.iterrows():
        if row['PointsScored'] > 0:
            records.append({
                'owner': row['Owner'],
                'value': row['PointsScored'],
                'season': int(row['Year']),
                'details': f"Week {int(row['Week'])} - {row['PlayerName']} ({row['Position']})"
            })

    records.sort(key=lambda x: x['value'], reverse=True)
    return records


@st.cache_data
def calculate_highest_scoring_player_by_position(rosters_df, position):
    """
    Helper function to find highest single-week player performance by position

    Args:
        rosters_df: DataFrame with roster data
        position: Position to filter (QB, RB, WR, TE, K, D/ST)

    Returns:
        List of records sorted by points scored
    """
    records = []

    # Only count players who actually played (exclude bench and IR)
    starters = rosters_df[~rosters_df['LineupSlot'].isin(['BE', 'IR'])].copy()

    # Filter by position
    position_players = starters[starters['Position'] == position].copy()

    for _, row in position_players.iterrows():
        if row['PointsScored'] > 0:
            records.append({
                'owner': row['Owner'],
                'value': row['PointsScored'],
                'season': int(row['Year']),
                'details': f"Week {int(row['Week'])} - {row['PlayerName']}"
            })

    records.sort(key=lambda x: x['value'], reverse=True)
    return records


@st.cache_data
def calculate_highest_scoring_qb(rosters_df):
    """Find highest single-week QB performance"""
    return calculate_highest_scoring_player_by_position(rosters_df, 'QB')


@st.cache_data
def calculate_highest_scoring_rb(rosters_df):
    """Find highest single-week RB performance"""
    return calculate_highest_scoring_player_by_position(rosters_df, 'RB')


@st.cache_data
def calculate_highest_scoring_wr(rosters_df):
    """Find highest single-week WR performance"""
    return calculate_highest_scoring_player_by_position(rosters_df, 'WR')


@st.cache_data
def calculate_highest_scoring_te(rosters_df):
    """Find highest single-week TE performance"""
    return calculate_highest_scoring_player_by_position(rosters_df, 'TE')


@st.cache_data
def calculate_highest_scoring_k(rosters_df):
    """Find highest single-week K performance"""
    return calculate_highest_scoring_player_by_position(rosters_df, 'K')


@st.cache_data
def calculate_highest_scoring_dst(rosters_df):
    """Find highest single-week D/ST performance"""
    return calculate_highest_scoring_player_by_position(rosters_df, 'D/ST')


@st.cache_data
def calculate_highest_scoring_incorrectly_benched(rosters_df, games_df):
    """
    Find highest-scoring benched players that SHOULD have been started
    These are players in the optimal lineup who were left on the bench
    (Most costly incorrect decisions)
    (Roster data available going back to 2019)
    """
    from utils.roster_optimizer import calculate_optimal_lineup

    records = []

    # Process each year
    for year in sorted(rosters_df['Year'].unique()):
        year_rosters = rosters_df[rosters_df['Year'] == year]
        year_games = games_df[games_df['Year'] == year]
        regular_season_weeks = sorted(
            year_games[year_games['Game Type'] == 'Regular Season']['Week'].unique()
        )

        # Process each owner and week
        for owner in year_rosters['Owner'].unique():
            for week in regular_season_weeks:
                # Calculate optimal lineup
                optimal_result = calculate_optimal_lineup(year_rosters, owner, week)

                if not optimal_result:
                    continue

                # Get optimal player IDs and actual starter IDs
                optimal_ids = {p['PlayerId'] for p in optimal_result['optimal_lineup']}
                actual_ids = {p['PlayerId'] for p in optimal_result['actual_lineup']}

                # Find players in optimal but NOT started (the mistakes!)
                benched_optimal_ids = optimal_ids - actual_ids

                if not benched_optimal_ids:
                    continue  # No mistakes this week

                # Get details of these incorrectly benched optimal players
                week_roster = year_rosters[
                    (year_rosters['Owner'] == owner) &
                    (year_rosters['Week'] == week)
                ]

                for _, player in week_roster.iterrows():
                    if player['PlayerId'] in benched_optimal_ids:
                        records.append({
                            'owner': owner,
                            'value': player['PointsScored'],
                            'season': int(year),
                            'details': f"Week {int(week)} - {player['PlayerName']} ({player['Position']}) - {player['PointsScored']:.1f} pts benched"
                        })

    records.sort(key=lambda x: x['value'], reverse=True)
    return records


@st.cache_data
def calculate_best_roster_efficiency_season(rosters_df, games_df):
    """
    Find best roster management efficiency by season
    (Roster data available going back to 2019)
    """
    from utils.roster_optimizer import calculate_season_roster_efficiency

    records = []

    for year in sorted(rosters_df['Year'].unique()):
        year_rosters = rosters_df[rosters_df['Year'] == year]
        efficiency_df = calculate_season_roster_efficiency(year_rosters, games_df, year)

        if not efficiency_df.empty:
            for _, row in efficiency_df.iterrows():
                records.append({
                    'owner': row['Owner'],
                    'value': row['Efficiency%'],
                    'season': int(year),
                    'details': f"{row['ActualPoints']:.1f} of {row['OptimalPoints']:.1f} possible points"
                })

    records.sort(key=lambda x: x['value'], reverse=True)
    return records


@st.cache_data
def calculate_best_decision_pct_season(rosters_df, games_df):
    """
    Find best lineup decision % by season
    (Roster data available going back to 2019)
    """
    from utils.roster_optimizer import calculate_season_roster_efficiency

    records = []

    for year in sorted(rosters_df['Year'].unique()):
        year_rosters = rosters_df[rosters_df['Year'] == year]
        efficiency_df = calculate_season_roster_efficiency(year_rosters, games_df, year)

        if not efficiency_df.empty:
            for _, row in efficiency_df.iterrows():
                # Calculate total weeks
                total_weeks = int(row['ActualPoints'] / row['AvgPointsPerWeek']) if row['AvgPointsPerWeek'] > 0 else 0
                records.append({
                    'owner': row['Owner'],
                    'value': row['Decision%'],
                    'season': int(year),
                    'details': f"{total_weeks} weeks - {row['Efficiency%']:.1f}% efficiency"
                })

    records.sort(key=lambda x: x['value'], reverse=True)
    return records


@st.cache_data
def calculate_highest_potential_win_diff(games_df):
    """
    Find seasons with highest potential win differential
    (Games that could have been won with different schedule)
    """
    from components.schedule_comparison import (
        calculate_schedule_swap_record,
        get_owner_schedule,
        get_actual_record
    )

    records = []

    # Process each season
    for year in sorted(games_df['Year'].unique()):
        year_games = games_df[games_df['Year'] == year]
        regular_season = year_games[year_games['Game Type'] == 'Regular Season']

        if regular_season.empty:
            continue

        owners = pd.concat([
            regular_season['HomeManager'],
            regular_season['AwayManager']
        ]).unique()
        owners = [o for o in owners if o != 'BYE']

        # For each owner, calculate max possible wins with any schedule
        for owner in owners:
            actual = get_actual_record(owner, regular_season)
            actual_wins = actual['wins']

            max_wins = actual_wins
            best_schedule_owner = owner

            # Try each other owner's schedule
            for other_owner in owners:
                if other_owner == owner:
                    continue

                other_schedule = get_owner_schedule(other_owner, regular_season)
                hypothetical = calculate_schedule_swap_record(
                    owner, other_owner, other_schedule, regular_season
                )

                if hypothetical['wins'] > max_wins:
                    max_wins = hypothetical['wins']
                    best_schedule_owner = other_owner

            # Win differential = max possible - actual
            win_diff = max_wins - actual_wins

            records.append({
                'owner': owner,
                'value': win_diff,
                'season': int(year),
                'details': f"Actual: {actual_wins} wins, Could have won {max_wins} with {best_schedule_owner}'s schedule"
            })

    records.sort(key=lambda x: x['value'], reverse=True)
    return records


@st.cache_data
def calculate_lowest_potential_win_diff(games_df):
    """
    Find seasons with lowest potential win differential
    (Biggest DECREASE in wins with worst-case schedule)

    Captures negative differentials where owners would have performed worse
    with a different schedule. Example: 9-5 actual → 4-10 with harder schedule = -5 differential
    """
    from components.schedule_comparison import (
        calculate_schedule_swap_record,
        get_owner_schedule,
        get_actual_record
    )

    records = []

    # Process each season
    for year in sorted(games_df['Year'].unique()):
        year_games = games_df[games_df['Year'] == year]
        regular_season = year_games[year_games['Game Type'] == 'Regular Season']

        if regular_season.empty:
            continue

        owners = pd.concat([
            regular_season['HomeManager'],
            regular_season['AwayManager']
        ]).unique()
        owners = [o for o in owners if o != 'BYE']

        # For each owner, calculate MIN possible wins with any schedule
        for owner in owners:
            actual = get_actual_record(owner, regular_season)
            actual_wins = actual['wins']

            min_wins = actual_wins
            worst_schedule_owner = owner

            # Try each other owner's schedule
            for other_owner in owners:
                if other_owner == owner:
                    continue

                other_schedule = get_owner_schedule(other_owner, regular_season)
                hypothetical = calculate_schedule_swap_record(
                    owner, other_owner, other_schedule, regular_season
                )

                # Track MINIMUM wins (worst case scenario)
                if hypothetical['wins'] < min_wins:
                    min_wins = hypothetical['wins']
                    worst_schedule_owner = other_owner

            # Win differential = min possible - actual (can be NEGATIVE)
            win_diff = min_wins - actual_wins

            records.append({
                'owner': owner,
                'value': win_diff,
                'season': int(year),
                'details': f"Actual: {actual_wins} wins, Would have won only {min_wins} with {worst_schedule_owner}'s schedule ({win_diff:+d} differential)"
            })

    # Sort by value ascending (lowest differential first = most negative)
    records.sort(key=lambda x: x['value'])
    return records
