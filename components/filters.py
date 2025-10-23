"""
Filter components for Fantasy Football Dashboard
"""

import streamlit as st
from utils.data_loader import get_unique_owners, get_unique_years, get_unique_game_types


def create_multiselect_filters(games_df):
    """
    Create multi-select filter components for owners, years, and game types

    Args:
        games_df (DataFrame): Games data

    Returns:
        dict: Dictionary with selected values for 'owners', 'years', 'game_types'
    """
    st.subheader("Filters")
    col1, col2, col3 = st.columns(3)

    # Get all unique values for filters
    all_owners = get_unique_owners(games_df, exclude_bye=True)
    all_years = get_unique_years(games_df)
    all_game_types = get_unique_game_types(games_df)

    # Define default exclusions
    excluded_owners = ['Blake (Gums)', 'Brandon', 'Frank', 'Evan', 'Rajan']
    excluded_game_types = ['BYE', 'Playoff Purgatory']

    # Calculate default selections
    default_owners = [owner for owner in all_owners if owner not in excluded_owners]
    default_game_types = [gt for gt in all_game_types if gt not in excluded_game_types]

    with col1:
        selected_owners = st.multiselect(
            "Select Owners:",
            options=all_owners,
            default=default_owners,
            help="Select one or more owners to include in the standings"
        )

    with col2:
        selected_years = st.multiselect(
            "Select Years:",
            options=all_years,
            default=all_years,
            help="Select one or more years to include"
        )

    with col3:
        selected_game_types = st.multiselect(
            "Select Game Types:",
            options=all_game_types,
            default=default_game_types,
            help="Select one or more game types to include"
        )

    st.markdown("---")

    return {
        'owners': selected_owners,
        'years': selected_years,
        'game_types': selected_game_types
    }


def apply_filters(games_df, selected_filters):
    """
    Apply filters to games dataframe

    Args:
        games_df (DataFrame): Games data
        selected_filters (dict): Dictionary with 'years' and 'game_types' keys

    Returns:
        DataFrame: Filtered games dataframe
    """
    filtered_games = games_df.copy()

    # Apply year filter
    if selected_filters.get('years'):
        filtered_games = filtered_games[filtered_games['Year'].isin(selected_filters['years'])]

    # Apply game type filter
    if selected_filters.get('game_types'):
        filtered_games = filtered_games[filtered_games['Game Type'].isin(selected_filters['game_types'])]

    return filtered_games
