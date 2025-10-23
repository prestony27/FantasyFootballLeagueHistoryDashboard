"""
Standings table components for Fantasy Football Dashboard
"""

import streamlit as st
import pandas as pd
from utils.calculations import calculate_all_owner_stats
from utils.data_loader import get_playoff_seed, get_team_name


def format_standings_display(standings_df):
    """
    Format standings dataframe for display with proper number formatting

    Args:
        standings_df (DataFrame): Standings data

    Returns:
        DataFrame: Formatted standings dataframe
    """
    display_standings = standings_df.copy()

    # Format Win % as percentage
    display_standings['Win %'] = display_standings['Win %'].apply(lambda x: f"{x*100:.1f}%")

    # Format Points For and Against with commas, no decimals
    display_standings['Points For'] = display_standings['Points For'].apply(lambda x: f"{x:,.0f}")
    display_standings['Points Against'] = display_standings['Points Against'].apply(lambda x: f"{x:,.0f}")

    # Format averages
    display_standings['Avg PF/Game'] = display_standings['Avg PF/Game'].apply(lambda x: f"{x:.2f}")
    display_standings['Avg PA/Game'] = display_standings['Avg PA/Game'].apply(lambda x: f"{x:.2f}")
    display_standings['Avg Roster Moves'] = display_standings['Avg Roster Moves'].apply(lambda x: f"{x:.1f}")
    display_standings['Avg Seed'] = display_standings['Avg Seed'].apply(lambda x: f"{x:.2f}")

    return display_standings


def create_alltime_standings(games_df, teams_df, filtered_games, selected_owners, selected_years):
    """
    Create all-time standings table

    Args:
        games_df (DataFrame): Full games data
        teams_df (DataFrame): Teams data
        filtered_games (DataFrame): Filtered games based on year/game type filters
        selected_owners (list): List of selected owners
        selected_years (list): List of selected years

    Returns:
        DataFrame: Formatted standings dataframe ready for display
    """
    standings_data = []

    for owner in selected_owners:
        # Calculate all stats for this owner
        # Pass full games_df for BYE calculation, filtered_games for other stats
        stats = calculate_all_owner_stats(owner, filtered_games, teams_df, selected_years, games_df)
        standings_data.append(stats)

    # Create standings dataframe
    standings = pd.DataFrame(standings_data)

    # Sort by winning percentage (descending)
    standings = standings.sort_values('Win %', ascending=False).reset_index(drop=True)

    # Format for display
    display_standings = format_standings_display(standings)

    return display_standings


def create_season_standings(year, year_games, year_teams):
    """
    Create season standings table (regular season only)

    Args:
        year (int): Season year
        year_games (DataFrame): Games from this season
        year_teams (DataFrame): Teams from this season

    Returns:
        DataFrame: Formatted season standings dataframe ready for display
    """
    # Filter to only regular season games
    regular_season_games = year_games[year_games['Game Type'] == 'Regular Season']

    season_standings_data = []
    season_owners = pd.concat([regular_season_games['HomeManager'], regular_season_games['AwayManager']]).unique()

    # Filter out BYE
    season_owners = [owner for owner in season_owners if owner != 'BYE']

    for owner in season_owners:
        # Get regular season games for this owner
        home_games = regular_season_games[regular_season_games['HomeManager'] == owner]
        away_games = regular_season_games[regular_season_games['AwayManager'] == owner]

        # Calculate wins/losses
        home_wins = len(home_games[home_games['Win'] == owner])
        away_wins = len(away_games[away_games['Win'] == owner])
        total_wins = home_wins + away_wins

        home_losses = len(home_games[home_games['Loss'] == owner])
        away_losses = len(away_games[away_games['Loss'] == owner])
        total_losses = home_losses + away_losses

        # Ties (pandas converts 'TRUE' strings to boolean True)
        home_ties = len(home_games[home_games['Tie?'] == True])
        away_ties = len(away_games[away_games['Tie?'] == True])
        total_ties = home_ties + away_ties

        # Points
        home_points = home_games['HomeScore'].sum()
        away_points = away_games['AwayScore'].sum()
        total_points_for = home_points + away_points

        home_points_against = home_games['AwayScore'].sum()
        away_points_against = away_games['HomeScore'].sum()
        total_points_against = home_points_against + away_points_against

        # Get team info
        team_name = get_team_name(owner, year, year_teams)
        playoff_seed = get_playoff_seed(owner, year, year_teams)

        team_info = year_teams[year_teams['Owner'] == owner]
        roster_moves = team_info.iloc[0]['RosterMoves'] if not team_info.empty else 0

        # Calculate win percentage
        total_games = total_wins + total_losses + total_ties
        win_pct = (total_wins + 0.5 * total_ties) / total_games if total_games > 0 else 0

        # Calculate points per game - don't include ties in game count since they already have a winner/loser
        games_for_avg = total_wins + total_losses
        ppg_for = total_points_for / games_for_avg if games_for_avg > 0 else 0
        ppg_against = total_points_against / games_for_avg if games_for_avg > 0 else 0

        season_standings_data.append({
            'Seed': int(playoff_seed),
            'Owner': owner,
            'Team Name': team_name,
            'Wins': total_wins,
            'Losses': total_losses,
            'Ties': total_ties,
            'Win %': win_pct,
            'Points For': total_points_for,
            'Points Against': total_points_against,
            'PF/Game': ppg_for,
            'PA/Game': ppg_against,
            'Roster Moves': int(roster_moves)
        })

    # Create season standings dataframe
    season_standings = pd.DataFrame(season_standings_data)
    season_standings = season_standings.sort_values('Seed').reset_index(drop=True)

    # Format for display
    display_season_standings = season_standings.copy()
    display_season_standings['Win %'] = display_season_standings['Win %'].apply(lambda x: f"{x*100:.1f}%")
    display_season_standings['Points For'] = display_season_standings['Points For'].apply(lambda x: f"{x:,.0f}")
    display_season_standings['Points Against'] = display_season_standings['Points Against'].apply(lambda x: f"{x:,.0f}")
    display_season_standings['PF/Game'] = display_season_standings['PF/Game'].apply(lambda x: f"{x:.2f}")
    display_season_standings['PA/Game'] = display_season_standings['PA/Game'].apply(lambda x: f"{x:.2f}")

    return display_season_standings


def display_standings_table(standings_df):
    """
    Display a standings dataframe using Streamlit

    Args:
        standings_df (DataFrame): Formatted standings data
    """
    st.dataframe(
        standings_df,
        use_container_width=True,
        hide_index=True
    )
