"""
Statistical calculation utilities for Fantasy Football Dashboard
"""

import streamlit as st
import pandas as pd


def calculate_win_percentage(wins, losses, ties):
    """
    Calculate winning percentage (ties count as 0.5 wins)

    Args:
        wins (int): Number of wins
        losses (int): Number of losses
        ties (int): Number of ties

    Returns:
        float: Winning percentage (0.0 to 1.0)
    """
    total_games = wins + losses + ties
    if total_games > 0:
        return (wins + 0.5 * ties) / total_games
    return 0.0


def count_byes(owner, games_df):
    """
    Count the number of playoff byes for an owner

    Args:
        owner (str): Owner name
        games_df (DataFrame): Games data

    Returns:
        int: Total number of byes
    """
    bye_games_home = games_df[(games_df['HomeManager'] == owner) & (games_df['AwayManager'] == 'BYE')]
    bye_games_away = games_df[(games_df['AwayManager'] == owner) & (games_df['HomeManager'] == 'BYE')]
    return len(bye_games_home) + len(bye_games_away)


def calculate_owner_record(owner, games_df):
    """
    Calculate wins, losses, and ties for an owner

    Args:
        owner (str): Owner name
        games_df (DataFrame): Games data

    Returns:
        dict: {'wins': int, 'losses': int, 'ties': int}
    """
    home_games = games_df[games_df['HomeManager'] == owner]
    away_games = games_df[games_df['AwayManager'] == owner]

    # Calculate wins
    home_wins = len(home_games[home_games['Win'] == owner])
    away_wins = len(away_games[away_games['Win'] == owner])
    total_wins = home_wins + away_wins

    # Calculate losses
    home_losses = len(home_games[home_games['Loss'] == owner])
    away_losses = len(away_games[away_games['Loss'] == owner])
    total_losses = home_losses + away_losses

    # Calculate ties (pandas converts 'TRUE' strings to boolean True)
    home_ties = len(home_games[home_games['Tie?'] == True])
    away_ties = len(away_games[away_games['Tie?'] == True])
    total_ties = home_ties + away_ties

    return {
        'wins': total_wins,
        'losses': total_losses,
        'ties': total_ties
    }


def calculate_owner_points(owner, games_df):
    """
    Calculate points for and points against for an owner

    Args:
        owner (str): Owner name
        games_df (DataFrame): Games data

    Returns:
        dict: {'points_for': float, 'points_against': float}
    """
    home_games = games_df[games_df['HomeManager'] == owner]
    away_games = games_df[games_df['AwayManager'] == owner]

    # Calculate points scored
    home_points = home_games['HomeScore'].sum()
    away_points = away_games['AwayScore'].sum()
    total_points_for = home_points + away_points

    # Calculate points against
    home_points_against = home_games['AwayScore'].sum()
    away_points_against = away_games['HomeScore'].sum()
    total_points_against = home_points_against + away_points_against

    return {
        'points_for': total_points_for,
        'points_against': total_points_against
    }


def calculate_owner_team_stats(owner, teams_df, selected_years=None):
    """
    Calculate team-based statistics for an owner (championships, sackos, etc.)

    Args:
        owner (str): Owner name
        teams_df (DataFrame): Teams data
        selected_years (list, optional): List of years to filter by

    Returns:
        dict: Statistics including championships, sackos, roster moves, etc.
    """
    # Filter teams by owner
    owner_teams = teams_df[teams_df['Owner'] == owner]

    # Apply year filter if provided
    if selected_years:
        owner_teams = owner_teams[owner_teams['Year'].isin(selected_years)]

    # Count championships and sackos (pandas converts 'TRUE' strings to boolean True)
    championships = len(owner_teams[owner_teams['Champion?'] == True])
    sackos = len(owner_teams[owner_teams['Sacko?'] == True])

    # Count seasons
    num_seasons = len(owner_teams)

    # Total roster moves
    total_roster_moves = owner_teams['RosterMoves'].sum()

    # Average roster moves per season
    avg_roster_moves = total_roster_moves / num_seasons if num_seasons > 0 else 0

    # Average playoff seed
    avg_seed = owner_teams['PlayoffSeed'].mean()

    return {
        'championships': championships,
        'sackos': sackos,
        'num_seasons': num_seasons,
        'total_roster_moves': int(total_roster_moves),
        'avg_roster_moves': avg_roster_moves,
        'avg_seed': avg_seed
    }


@st.cache_data
def calculate_owner_roster_stats(owner, rosters_df, games_df, selected_years):
    """
    Calculate aggregated roster management statistics across multiple seasons

    Only includes seasons >= 2019 (when roster data exists) AND in selected_years

    Args:
        owner (str): Owner name
        rosters_df (DataFrame): Full roster data
        games_df (DataFrame): Full games data
        selected_years (tuple): Years selected in filters (MUST be tuple for caching)

    Returns:
        dict or None: {
            'OptimalPoints': float,
            'Efficiency%': float,
            'Decision%': float,
            'PointsLeftOnBench': float,
            'AvgLeftOnBench': float
        }
        Returns None if no roster data available
    """
    from utils.roster_optimizer import calculate_season_roster_efficiency

    # Filter to years that have roster data (2019+) AND are in selected_years
    available_years = [year for year in selected_years if year >= 2019]

    if not available_years or rosters_df is None or rosters_df.empty:
        return None

    # Check if owner has ANY roster data
    owner_rosters = rosters_df[rosters_df['Owner'] == owner]
    if owner_rosters.empty:
        return None

    # Initialize aggregation variables
    total_actual = 0
    total_optimal = 0
    total_points_left_on_bench = 0
    total_correct_decisions = 0
    total_decisions = 0
    total_weeks = 0

    # Aggregate across each year with roster data
    for year in available_years:
        # Check if owner has roster data for this year
        year_owner_rosters = owner_rosters[owner_rosters['Year'] == year]
        if year_owner_rosters.empty:
            continue

        # Get year-specific data
        year_rosters = rosters_df[rosters_df['Year'] == year]
        year_games = games_df[games_df['Year'] == year]

        # Calculate season efficiency
        efficiency_df = calculate_season_roster_efficiency(year_rosters, year_games, year)

        if efficiency_df.empty:
            continue

        # Get this owner's row
        owner_row = efficiency_df[efficiency_df['Owner'] == owner]

        if owner_row.empty:
            continue

        owner_row = owner_row.iloc[0]

        # Aggregate
        total_actual += owner_row['ActualPoints']
        total_optimal += owner_row['OptimalPoints']
        total_points_left_on_bench += owner_row['PointsLeftOnBench']
        total_correct_decisions += owner_row['TotalCorrectDecisions']
        total_decisions += owner_row['TotalDecisions']
        total_weeks += owner_row['WeeksCalculated']

    # If no data was found, return None
    if total_weeks == 0:
        return None

    # Recalculate percentages from totals
    efficiency_pct = (total_actual / total_optimal * 100) if total_optimal > 0 else 0
    decision_pct = (total_correct_decisions / total_decisions * 100) if total_decisions > 0 else 0
    avg_left_on_bench = total_points_left_on_bench / total_weeks if total_weeks > 0 else 0

    return {
        'OptimalPoints': total_optimal,
        'Efficiency%': efficiency_pct,
        'Decision%': decision_pct,
        'PointsLeftOnBench': total_points_left_on_bench,
        'AvgLeftOnBench': avg_left_on_bench
    }


def count_rs_scoring_titles(owner, full_games_df):
    """
    Count how many times an owner has led the league in regular season scoring

    Args:
        owner (str): Owner name
        full_games_df (DataFrame): Full unfiltered games data

    Returns:
        int: Number of times owner led the league in regular season scoring
    """
    # Get all regular season games
    rs_games = full_games_df[full_games_df['Game Type'] == 'Regular Season']

    # Get all unique years
    all_years = rs_games['Year'].unique()

    titles = 0

    for year in all_years:
        year_games = rs_games[rs_games['Year'] == year]

        # Get all owners for this year (exclude BYE)
        all_owners = pd.concat([year_games['HomeManager'], year_games['AwayManager']]).unique()
        all_owners = [o for o in all_owners if o != 'BYE']

        # Calculate total points for each owner
        owner_points = {}
        for o in all_owners:
            home_games = year_games[year_games['HomeManager'] == o]
            away_games = year_games[year_games['AwayManager'] == o]
            total_points = home_games['HomeScore'].sum() + away_games['AwayScore'].sum()
            owner_points[o] = total_points

        # Find the owner with the most points
        if owner_points:
            max_points = max(owner_points.values())
            # Check if this owner has the max points (accounting for ties)
            if owner in owner_points and owner_points[owner] == max_points:
                titles += 1

    return titles


def calculate_all_owner_stats(owner, games_df, teams_df, selected_years=None, full_games_df=None, rosters_df=None):
    """
    Calculate comprehensive statistics for an owner

    Args:
        owner (str): Owner name
        games_df (DataFrame): Games data (may be filtered)
        teams_df (DataFrame): Teams data
        selected_years (list, optional): List of years to filter by
        full_games_df (DataFrame, optional): Full unfiltered games data for BYE calculation and RS scoring titles
        rosters_df (DataFrame, optional): Roster data for calculating roster management stats (2019+ only)

    Returns:
        dict: Complete statistics for the owner
    """
    # Get record
    record = calculate_owner_record(owner, games_df)

    # Get points
    points = calculate_owner_points(owner, games_df)

    # Calculate win percentage
    win_pct = calculate_win_percentage(record['wins'], record['losses'], record['ties'])

    # Calculate averages - don't include ties in game count since they already have a winner/loser
    total_games = record['wins'] + record['losses']
    avg_points_for = points['points_for'] / total_games if total_games > 0 else 0
    avg_points_against = points['points_against'] / total_games if total_games > 0 else 0

    # Get team stats
    team_stats = calculate_owner_team_stats(owner, teams_df, selected_years)

    # Count byes - use full_games_df if provided, otherwise use filtered games_df
    bye_games_df = full_games_df if full_games_df is not None else games_df
    total_byes = count_byes(owner, bye_games_df)

    # Count RS scoring titles - use full_games_df if provided, otherwise use filtered games_df
    rs_titles_df = full_games_df if full_games_df is not None else games_df
    rs_scoring_titles = count_rs_scoring_titles(owner, rs_titles_df)

    # Calculate roster management stats if data available
    roster_stats = None
    if rosters_df is not None and not rosters_df.empty:
        games_for_roster = full_games_df if full_games_df is not None else games_df
        roster_stats = calculate_owner_roster_stats(
            owner,
            rosters_df,
            games_for_roster,
            tuple(selected_years) if selected_years else ()
        )

    # Combine all stats - build dict in stages to ensure proper column order
    stats_dict = {
        'Owner': owner,
        'Seasons': team_stats['num_seasons'],
        'Wins': record['wins'],
        'Losses': record['losses'],
        'Ties': record['ties'],
        'Win %': win_pct,
        'Points For': points['points_for'],
        'Points Against': points['points_against'],
        'Avg PF/Game': avg_points_for,
        'Avg PA/Game': avg_points_against,
    }

    # Add roster stats if available (will be None if no data for this owner)
    if roster_stats is not None:
        stats_dict.update({
            'OptimalPoints': roster_stats['OptimalPoints'],
            'Efficiency%': roster_stats['Efficiency%'],
            'Decision%': roster_stats['Decision%'],
            'PointsLeftOnBench': roster_stats['PointsLeftOnBench'],
            'AvgLeftOnBench': roster_stats['AvgLeftOnBench']
        })

    # Add remaining stats
    stats_dict.update({
        'Championships': team_stats['championships'],
        'Sackos': team_stats['sackos'],
        'Byes': total_byes,
        'RS Scoring Titles': rs_scoring_titles,
        'Roster Moves': team_stats['total_roster_moves'],
        'Avg Roster Moves': team_stats['avg_roster_moves'],
        'Avg Seed': team_stats['avg_seed']
    })

    return stats_dict
