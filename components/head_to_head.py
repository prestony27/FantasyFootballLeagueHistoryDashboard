"""
Head-to-Head comparison component for Fantasy Football Dashboard
"""

import streamlit as st
import pandas as pd


def calculate_head_to_head_stats(owner1, owner2, games_df):
    """
    Calculate head-to-head statistics between two owners

    Args:
        owner1 (str): First owner name
        owner2 (str): Second owner name
        games_df (DataFrame): Games data

    Returns:
        dict: Head-to-head statistics
    """
    # Find all games between these two owners
    h2h_games = games_df[
        ((games_df['HomeManager'] == owner1) & (games_df['AwayManager'] == owner2)) |
        ((games_df['HomeManager'] == owner2) & (games_df['AwayManager'] == owner1))
    ].copy()

    if h2h_games.empty:
        return None

    # Overall Record: Exclude Playoff Purgatory games
    overall_games = h2h_games[h2h_games['Game Type'] != 'Playoff Purgatory']
    overall_owner1_wins = len(overall_games[overall_games['Win'] == owner1])
    overall_owner2_wins = len(overall_games[overall_games['Win'] == owner2])
    overall_total_games = len(overall_games)

    overall_owner1_win_pct = overall_owner1_wins / overall_total_games if overall_total_games > 0 else 0
    overall_owner2_win_pct = overall_owner2_wins / overall_total_games if overall_total_games > 0 else 0

    # Elimination Games Record: Exclude Playoff Purgatory and Regular Season
    elimination_games = h2h_games[
        (h2h_games['Game Type'] != 'Playoff Purgatory') &
        (h2h_games['Game Type'] != 'Regular Season')
    ]
    elim_owner1_wins = len(elimination_games[elimination_games['Win'] == owner1])
    elim_owner2_wins = len(elimination_games[elimination_games['Win'] == owner2])
    elim_total_games = len(elimination_games)

    elim_owner1_win_pct = elim_owner1_wins / elim_total_games if elim_total_games > 0 else 0
    elim_owner2_win_pct = elim_owner2_wins / elim_total_games if elim_total_games > 0 else 0

    # Calculate total games (all h2h games excluding Playoff Purgatory)
    total_games = overall_total_games

    # Calculate points scored by each owner in h2h matchups
    owner1_points = 0
    owner2_points = 0

    for _, game in h2h_games.iterrows():
        if game['HomeManager'] == owner1:
            owner1_points += game['HomeScore']
            owner2_points += game['AwayScore']
        else:
            owner1_points += game['AwayScore']
            owner2_points += game['HomeScore']

    # Calculate points per game
    owner1_ppg = owner1_points / total_games if total_games > 0 else 0
    owner2_ppg = owner2_points / total_games if total_games > 0 else 0

    return {
        'owner1': owner1,
        'owner2': owner2,
        # Overall record (excludes Playoff Purgatory)
        'overall_owner1_wins': overall_owner1_wins,
        'overall_owner2_wins': overall_owner2_wins,
        'overall_total_games': overall_total_games,
        'overall_owner1_win_pct': overall_owner1_win_pct,
        'overall_owner2_win_pct': overall_owner2_win_pct,
        # Elimination games record (excludes Playoff Purgatory and Regular Season)
        'elim_owner1_wins': elim_owner1_wins,
        'elim_owner2_wins': elim_owner2_wins,
        'elim_total_games': elim_total_games,
        'elim_owner1_win_pct': elim_owner1_win_pct,
        'elim_owner2_win_pct': elim_owner2_win_pct,
        # Points stats (across all games)
        'total_games': total_games,
        'owner1_points': owner1_points,
        'owner2_points': owner2_points,
        'owner1_ppg': owner1_ppg,
        'owner2_ppg': owner2_ppg
    }


def get_head_to_head_games(owner1, owner2, games_df):
    """
    Get all head-to-head games between two owners

    Args:
        owner1 (str): First owner name
        owner2 (str): Second owner name
        games_df (DataFrame): Games data

    Returns:
        DataFrame: Head-to-head games
    """
    h2h_games = games_df[
        ((games_df['HomeManager'] == owner1) & (games_df['AwayManager'] == owner2)) |
        ((games_df['HomeManager'] == owner2) & (games_df['AwayManager'] == owner1))
    ].copy()

    # Sort by year and week
    h2h_games = h2h_games.sort_values(['Year', 'Week'], ascending=[False, False])

    # Create a formatted table for display
    display_games = []

    for _, game in h2h_games.iterrows():
        # Determine which owner is home/away for this game
        if game['HomeManager'] == owner1:
            owner1_score = game['HomeScore']
            owner2_score = game['AwayScore']
            owner1_home = True
        else:
            owner1_score = game['AwayScore']
            owner2_score = game['HomeScore']
            owner1_home = False

        # Use winner from data (ignore tie flag, use tiebreaker winner)
        if game['Win'] == owner1:
            result = owner1
        else:
            result = owner2

        display_games.append({
            'Year': str(int(game['Year'])),  # Convert to string to avoid comma separator
            'Week': int(game['Week']),
            'Game Type': game['Game Type'],
            owner1: f"{owner1_score:.1f}" + (" (H)" if owner1_home else " (A)"),
            owner2: f"{owner2_score:.1f}" + (" (H)" if not owner1_home else " (A)"),
            'Winner': result
        })

    return pd.DataFrame(display_games)


def display_head_to_head_comparison(games_df, all_owners):
    """
    Display head-to-head comparison component with owner selectors

    Args:
        games_df (DataFrame): Games data
        all_owners (list): List of all owner names
    """
    st.header("Head-to-Head Comparison")

    # Create two columns for owner selection
    col1, col2 = st.columns(2)

    with col1:
        owner1 = st.selectbox(
            "Select First Owner:",
            options=all_owners,
            key="h2h_owner1"
        )

    with col2:
        # Filter out the first owner from second dropdown
        available_owners2 = [o for o in all_owners if o != owner1]
        owner2 = st.selectbox(
            "Select Second Owner:",
            options=available_owners2,
            key="h2h_owner2"
        )

    # Calculate and display statistics
    stats = calculate_head_to_head_stats(owner1, owner2, games_df)

    if stats is None:
        st.info(f"No head-to-head matchups found between {owner1} and {owner2}")
        return

    # Display summary statistics
    st.subheader(f"{owner1} vs {owner2}")

    # First row: Overall and Elimination records
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Overall Record",
            f"{stats['overall_owner1_wins']}-{stats['overall_owner2_wins']}",
            help=f"{owner1}'s record vs {owner2} (excludes Playoff Purgatory)"
        )

    with col2:
        st.metric(
            "Elimination Game Record",
            f"{stats['elim_owner1_wins']}-{stats['elim_owner2_wins']}",
            help=f"{owner1}'s record in playoff games (excludes Regular Season and Playoff Purgatory)"
        )

    with col3:
        st.metric(
            f"{owner1} Overall Win %",
            f"{stats['overall_owner1_win_pct']*100:.1f}%"
        )

    with col4:
        st.metric(
            f"{owner1} Elim Win %",
            f"{stats['elim_owner1_win_pct']*100:.1f}%" if stats['elim_total_games'] > 0 else "N/A",
            help="Win % in elimination games"
        )

    # Second row of stats
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Total Games",
            stats['total_games'],
            help="All head-to-head games excluding Playoff Purgatory"
        )

    with col2:
        st.metric(
            "Elimination Games",
            stats['elim_total_games'],
            help="Playoff games excluding Playoff Purgatory"
        )

    with col3:
        st.metric(
            f"{owner1} PPG",
            f"{stats['owner1_ppg']:.2f}",
            help=f"Points per game in head-to-head matchups"
        )

    with col4:
        st.metric(
            f"{owner2} PPG",
            f"{stats['owner2_ppg']:.2f}",
            help=f"Points per game in head-to-head matchups"
        )

    st.markdown("---")

    # Display head-to-head game history
    st.subheader("Head-to-Head Game History")

    h2h_games_table = get_head_to_head_games(owner1, owner2, games_df)

    if not h2h_games_table.empty:
        st.dataframe(
            h2h_games_table,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No games found")
