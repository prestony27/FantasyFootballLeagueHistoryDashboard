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
