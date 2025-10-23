"""
League Record Books component for Fantasy Football Dashboard
"""

import streamlit as st
import pandas as pd
from utils.record_calculations import (
    calculate_most_regular_season_wins,
    calculate_highest_scoring_game,
    calculate_lowest_scoring_game,
    calculate_highest_scoring_matchup,
    calculate_lowest_scoring_matchup
)


# Define all available record categories
RECORD_CATEGORIES = {
    'Most Regular Season Wins': {
        'function': calculate_most_regular_season_wins,
        'value_label': 'Wins',
        'format': 'int'
    },
    'Highest Scoring Game': {
        'function': calculate_highest_scoring_game,
        'value_label': 'Points',
        'format': 'float'
    },
    'Lowest Scoring Game': {
        'function': calculate_lowest_scoring_game,
        'value_label': 'Points',
        'format': 'float'
    },
    'Highest Scoring Matchup': {
        'function': calculate_highest_scoring_matchup,
        'value_label': 'Combined Points',
        'format': 'float'
    },
    'Lowest Scoring Matchup': {
        'function': calculate_lowest_scoring_matchup,
        'value_label': 'Combined Points',
        'format': 'float'
    }
}


def format_value(value, format_type):
    """Format value based on type"""
    if format_type == 'int':
        return f"{int(value)}"
    elif format_type == 'float':
        return f"{value:.2f}"
    return str(value)


def get_top_by_owner(records):
    """
    Get each owner's personal best for a metric

    Args:
        records (list): List of record dicts

    Returns:
        list: Filtered list with each owner's best record
    """
    owner_bests = {}

    for record in records:
        owner = record['owner']
        if owner not in owner_bests or record['value'] > owner_bests[owner]['value']:
            owner_bests[owner] = record

    # Convert back to list and sort by value
    result = list(owner_bests.values())
    result.sort(key=lambda x: x['value'], reverse=True)

    return result


def display_top_5(records, value_label, format_type):
    """Display top 5 records"""
    st.subheader("🏆 Top 5 All-Time")

    if not records:
        st.info("No records found")
        return

    top_5 = records[:5]

    for idx, record in enumerate(top_5, 1):
        col1, col2, col3 = st.columns([1, 3, 2])

        with col1:
            if idx == 1:
                st.markdown(f"### 🥇")
            elif idx == 2:
                st.markdown(f"### 🥈")
            elif idx == 3:
                st.markdown(f"### 🥉")
            else:
                st.markdown(f"### #{idx}")

        with col2:
            st.markdown(f"**{record['owner']}**")
            if record['details']:
                st.caption(record['details'])

        with col3:
            st.metric(value_label, format_value(record['value'], format_type))
            st.caption(f"Season: {record['season']}")


def display_top_by_owner_section(records, value_label, format_type):
    """Display each owner's personal best"""
    st.markdown("---")
    st.subheader("👤 Top by Owner")

    if not records:
        st.info("No records found")
        return

    top_by_owner = get_top_by_owner(records)

    # Create a dataframe for display
    display_data = []
    for record in top_by_owner:
        display_data.append({
            'Owner': record['owner'],
            value_label: format_value(record['value'], format_type),
            'Season': record['season'],
            'Details': record['details']
        })

    df = pd.DataFrame(display_data)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )


def display_top_20_table(records, value_label, format_type):
    """Display full top 20 table"""
    st.markdown("---")
    st.subheader("📊 Top 20 Records")

    if not records:
        st.info("No records found")
        return

    top_20 = records[:20]

    # Create a dataframe for display
    display_data = []
    for idx, record in enumerate(top_20, 1):
        display_data.append({
            'Rank': idx,
            'Owner': record['owner'],
            value_label: format_value(record['value'], format_type),
            'Season': record['season'],
            'Details': record['details']
        })

    df = pd.DataFrame(display_data)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )


def display_record_books_tab(games_df, teams_df):
    """
    Display the League Record Books tab

    Args:
        games_df (DataFrame): Games data
        teams_df (DataFrame): Teams data
    """
    st.header("📖 League Record Books")

    st.markdown("Explore historical league records across various categories. All records exclude BYE and Playoff Purgatory games.")

    st.markdown("---")

    # Dropdown to select record category
    selected_category = st.selectbox(
        "Select a Record Category:",
        options=list(RECORD_CATEGORIES.keys()),
        key="record_category_selector"
    )

    if selected_category:
        category_info = RECORD_CATEGORIES[selected_category]

        # Calculate records
        with st.spinner(f"Calculating {selected_category}..."):
            # Check if function needs teams_df
            if selected_category == 'Most Regular Season Wins':
                records = category_info['function'](games_df, teams_df)
            else:
                records = category_info['function'](games_df)

        value_label = category_info['value_label']
        format_type = category_info['format']

        # Display the three sections
        display_top_5(records, value_label, format_type)
        display_top_by_owner_section(records, value_label, format_type)
        display_top_20_table(records, value_label, format_type)
