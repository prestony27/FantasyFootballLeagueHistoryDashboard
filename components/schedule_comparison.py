"""
Schedule comparison component for Fantasy Football Dashboard
Compares how two owners would have performed with each other's schedules
"""

import streamlit as st
import pandas as pd


def calculate_schedule_swap_record(owner, other_owner, other_owner_schedule, year_games):
    """
    Calculate what an owner's record would be with another owner's schedule

    Args:
        owner (str): The owner whose scores we're using
        other_owner (str): The owner whose schedule we're using
        other_owner_schedule (list): List of (week, opponent, opponent_score) tuples
        year_games (DataFrame): All games from the season (regular season only)

    Returns:
        dict: {'wins': int, 'losses': int, 'ties': int}
    """
    wins = 0
    losses = 0
    ties = 0

    for week, opponent, opponent_score in other_owner_schedule:
        # Get owner's actual score for this week
        owner_game = year_games[
            ((year_games['HomeManager'] == owner) | (year_games['AwayManager'] == owner)) &
            (year_games['Week'] == week)
        ]

        if owner_game.empty:
            continue

        # Get owner's score for this week
        if owner_game.iloc[0]['HomeManager'] == owner:
            owner_score = owner_game.iloc[0]['HomeScore']
        else:
            owner_score = owner_game.iloc[0]['AwayScore']

        # Check if the opponent in other_owner's schedule is actually the owner we're calculating for
        if opponent == owner:
            # They actually played each other this week - use the actual result
            # But we need to get it from the correct perspective
            if owner_game.iloc[0]['Win'] == owner:
                wins += 1
            elif owner_game.iloc[0]['Loss'] == owner:
                losses += 1
            elif owner_game.iloc[0]['Tie?'] == True:
                ties += 1
        else:
            # Hypothetical matchup - compare owner's score against other_owner's opponent's score
            if owner_score > opponent_score:
                wins += 1
            elif owner_score < opponent_score:
                losses += 1
            else:
                ties += 1

    return {'wins': wins, 'losses': losses, 'ties': ties}


def get_owner_schedule(owner, year_games):
    """
    Get an owner's schedule for the season (their opponents and opponent scores)

    Args:
        owner (str): Owner name
        year_games (DataFrame): All games from the season

    Returns:
        list: List of (week, opponent, opponent_score) tuples
    """
    schedule = []

    owner_games = year_games[
        (year_games['HomeManager'] == owner) | (year_games['AwayManager'] == owner)
    ].sort_values('Week')

    for _, game in owner_games.iterrows():
        week = game['Week']

        if game['HomeManager'] == owner:
            opponent = game['AwayManager']
            opponent_score = game['AwayScore']
        else:
            opponent = game['HomeManager']
            opponent_score = game['HomeScore']

        schedule.append((week, opponent, opponent_score))

    return schedule


def get_actual_record(owner, year_games):
    """
    Get an owner's actual record for the season

    Args:
        owner (str): Owner name
        year_games (DataFrame): All games from the season

    Returns:
        dict: {'wins': int, 'losses': int, 'ties': int}
    """
    owner_games = year_games[
        (year_games['HomeManager'] == owner) | (year_games['AwayManager'] == owner)
    ]

    wins = len(owner_games[owner_games['Win'] == owner])
    losses = len(owner_games[owner_games['Loss'] == owner])
    ties = len(owner_games[owner_games['Tie?'] == True])

    return {'wins': wins, 'losses': losses, 'ties': ties}


def display_schedule_comparison(year, year_games):
    """
    Display schedule comparison component

    Args:
        year (int): Season year
        year_games (DataFrame): Games from this season
    """
    st.subheader("Schedule Strength Comparison")
    st.markdown("Compare how two owners would have performed with each other's schedules (Regular Season only)")

    # Filter to regular season games only
    regular_season_games = year_games[year_games['Game Type'] == 'Regular Season']

    # Get unique owners from the season (exclude BYE)
    season_owners = pd.concat([regular_season_games['HomeManager'], regular_season_games['AwayManager']]).unique()
    season_owners = sorted([owner for owner in season_owners if owner != 'BYE'])

    if len(season_owners) < 2:
        st.info("Not enough owners to compare schedules")
        return

    # Create two columns for owner selection
    col1, col2 = st.columns(2)

    with col1:
        owner_1 = st.selectbox(
            "Select First Owner:",
            options=season_owners,
            key=f"schedule_owner_1_{year}"
        )

    with col2:
        # Filter out owner_1 from second dropdown
        owner_2_options = [o for o in season_owners if o != owner_1]
        owner_2 = st.selectbox(
            "Select Second Owner:",
            options=owner_2_options,
            key=f"schedule_owner_2_{year}"
        )

    if owner_1 and owner_2:
        # Get schedules (regular season only)
        owner_1_schedule = get_owner_schedule(owner_1, regular_season_games)
        owner_2_schedule = get_owner_schedule(owner_2, regular_season_games)

        # Get actual records (regular season only)
        owner_1_actual = get_actual_record(owner_1, regular_season_games)
        owner_2_actual = get_actual_record(owner_2, regular_season_games)

        # Calculate hypothetical records
        owner_1_with_2_schedule = calculate_schedule_swap_record(owner_1, owner_2, owner_2_schedule, regular_season_games)
        owner_2_with_1_schedule = calculate_schedule_swap_record(owner_2, owner_1, owner_1_schedule, regular_season_games)

        # Display results
        st.markdown("---")

        # Create comparison table
        comparison_data = {
            'Owner': [owner_1, owner_2],
            'Actual Record': [
                f"{owner_1_actual['wins']}-{owner_1_actual['losses']}-{owner_1_actual['ties']}" if owner_1_actual['ties'] > 0 else f"{owner_1_actual['wins']}-{owner_1_actual['losses']}",
                f"{owner_2_actual['wins']}-{owner_2_actual['losses']}-{owner_2_actual['ties']}" if owner_2_actual['ties'] > 0 else f"{owner_2_actual['wins']}-{owner_2_actual['losses']}"
            ],
            'With Other\'s Schedule': [
                f"{owner_1_with_2_schedule['wins']}-{owner_1_with_2_schedule['losses']}-{owner_1_with_2_schedule['ties']}" if owner_1_with_2_schedule['ties'] > 0 else f"{owner_1_with_2_schedule['wins']}-{owner_1_with_2_schedule['losses']}",
                f"{owner_2_with_1_schedule['wins']}-{owner_2_with_1_schedule['losses']}-{owner_2_with_1_schedule['ties']}" if owner_2_with_1_schedule['ties'] > 0 else f"{owner_2_with_1_schedule['wins']}-{owner_2_with_1_schedule['losses']}"
            ],
            'Win Difference': [
                f"{owner_1_with_2_schedule['wins'] - owner_1_actual['wins']:+d}",
                f"{owner_2_with_1_schedule['wins'] - owner_2_actual['wins']:+d}"
            ]
        }

        comparison_df = pd.DataFrame(comparison_data)

        st.dataframe(
            comparison_df,
            use_container_width=True,
            hide_index=True
        )

        # Add interpretation
        st.markdown("**Interpretation:**")

        owner_1_diff = owner_1_with_2_schedule['wins'] - owner_1_actual['wins']
        owner_2_diff = owner_2_with_1_schedule['wins'] - owner_2_actual['wins']

        if owner_1_diff > 0:
            st.markdown(f"- **{owner_1}** would have won **{owner_1_diff} more game(s)** with {owner_2}'s schedule (easier schedule)")
        elif owner_1_diff < 0:
            st.markdown(f"- **{owner_1}** would have won **{abs(owner_1_diff)} fewer game(s)** with {owner_2}'s schedule (harder schedule)")
        else:
            st.markdown(f"- **{owner_1}** would have had the same record with {owner_2}'s schedule")

        if owner_2_diff > 0:
            st.markdown(f"- **{owner_2}** would have won **{owner_2_diff} more game(s)** with {owner_1}'s schedule (easier schedule)")
        elif owner_2_diff < 0:
            st.markdown(f"- **{owner_2}** would have won **{abs(owner_2_diff)} fewer game(s)** with {owner_1}'s schedule (harder schedule)")
        else:
            st.markdown(f"- **{owner_2}** would have had the same record with {owner_1}'s schedule")
