"""
Roster Optimizer for Fantasy Football Dashboard
Calculates optimal lineups and evaluates roster management efficiency
"""

import streamlit as st
import pandas as pd


def get_eligible_slots(position):
    """
    Get all lineup slots a player position can fill

    Args:
        position (str): Player position (QB, RB, WR, TE, K, D/ST)

    Returns:
        list: List of eligible LineupSlot values
    """
    eligibility = {
        'QB': ['QB'],
        'RB': ['RB', 'RB/WR', 'RB/WR/TE'],
        'WR': ['WR', 'RB/WR', 'RB/WR/TE'],
        'TE': ['TE', 'RB/WR/TE'],
        'K': ['K'],
        'D/ST': ['D/ST']
    }
    return eligibility.get(position, [])


def get_lineup_requirements(year_rosters, owner, week):
    """
    Determine how many of each lineup slot the owner has

    Args:
        year_rosters: Rosters dataframe for a season
        owner (str): Owner name
        week (int): Week number

    Returns:
        dict: {slot: count} for each lineup slot type

    Example: {'QB': 1, 'RB': 2, 'WR': 2, 'TE': 1, 'K': 1, 'D/ST': 1, 'RB/WR': 1, 'RB/WR/TE': 1}
    """
    # Get owner's actual lineup for the week
    owner_roster = year_rosters[
        (year_rosters['Owner'] == owner) &
        (year_rosters['Week'] == week)
    ]

    # Count slots used (exclude bench and IR)
    starting_slots = owner_roster[~owner_roster['LineupSlot'].isin(['BE', 'IR'])]
    slot_counts = starting_slots['LineupSlot'].value_counts().to_dict()

    return slot_counts


def calculate_optimal_lineup(year_rosters, owner, week):
    """
    Calculate the optimal lineup for an owner in a specific week

    Uses greedy algorithm with position priority:
    1. Fill single-position slots first (QB, K, D/ST, RB, WR, TE)
    2. Fill flex slots with remaining highest scorers

    Args:
        year_rosters: Rosters dataframe for a season
        owner (str): Owner name
        week (int): Week number

    Returns:
        dict: {
            'optimal_points': float,
            'optimal_lineup': list of player dicts,
            'actual_points': float,
            'actual_lineup': list of player dicts,
            'points_left_on_bench': float,
            'efficiency': float (0-100%)
        }
    """
    # Get owner's entire roster for the week
    owner_roster = year_rosters[
        (year_rosters['Owner'] == owner) &
        (year_rosters['Week'] == week)
    ].copy()

    if owner_roster.empty:
        return None

    # Get lineup requirements (how many of each slot)
    slot_requirements = get_lineup_requirements(year_rosters, owner, week)

    # Calculate actual points (all non-bench, non-IR players)
    actual_starters = owner_roster[~owner_roster['LineupSlot'].isin(['BE', 'IR'])]
    actual_points = actual_starters['PointsScored'].sum()

    # Sort all available players by points scored (descending)
    available_players = owner_roster.sort_values('PointsScored', ascending=False).to_dict('records')

    # Initialize optimal lineup
    optimal_lineup = []
    used_players = set()
    filled_slots = {slot: 0 for slot in slot_requirements.keys()}

    # PHASE 1: Fill single-position slots first (highest priority)
    single_position_slots = ['QB', 'K', 'D/ST', 'RB', 'WR', 'TE']

    for slot in single_position_slots:
        if slot not in slot_requirements:
            continue

        slots_needed = slot_requirements[slot]

        # Find best players for this slot
        for player in available_players:
            if filled_slots[slot] >= slots_needed:
                break

            player_id = player['PlayerId']
            if player_id in used_players:
                continue

            # Check if player is eligible for this slot
            eligible_slots = get_eligible_slots(player['Position'])
            if slot in eligible_slots:
                optimal_lineup.append(player)
                used_players.add(player_id)
                filled_slots[slot] += 1

    # PHASE 2: Fill flex slots (RB/WR, RB/WR/TE) with best remaining players
    flex_slots = ['RB/WR', 'RB/WR/TE']

    for slot in flex_slots:
        if slot not in slot_requirements:
            continue

        slots_needed = slot_requirements[slot]

        # Find best eligible players for this flex slot
        for player in available_players:
            if filled_slots[slot] >= slots_needed:
                break

            player_id = player['PlayerId']
            if player_id in used_players:
                continue

            # Check if player is eligible for this slot
            eligible_slots = get_eligible_slots(player['Position'])
            if slot in eligible_slots:
                optimal_lineup.append(player)
                used_players.add(player_id)
                filled_slots[slot] += 1

    # Calculate optimal points
    optimal_points = sum(p['PointsScored'] for p in optimal_lineup)

    # Calculate metrics
    points_left_on_bench = optimal_points - actual_points
    efficiency = (actual_points / optimal_points * 100) if optimal_points > 0 else 100

    # Calculate correct decisions (how many optimal players were actually started)
    optimal_player_ids = set(p['PlayerId'] for p in optimal_lineup)
    actual_starter_ids = set(p['PlayerId'] for p in actual_starters.to_dict('records'))
    correct_decisions = len(optimal_player_ids & actual_starter_ids)  # Intersection
    total_decisions = len(optimal_lineup)  # Should be 10
    decision_pct = (correct_decisions / total_decisions * 100) if total_decisions > 0 else 100

    return {
        'optimal_points': optimal_points,
        'optimal_lineup': optimal_lineup,
        'actual_points': actual_points,
        'actual_lineup': actual_starters.to_dict('records'),
        'points_left_on_bench': points_left_on_bench,
        'efficiency': efficiency,
        'correct_decisions': correct_decisions,
        'total_decisions': total_decisions,
        'decision_pct': decision_pct
    }


@st.cache_data
def calculate_season_roster_efficiency(year_rosters, games_df, year):
    """
    Calculate roster management efficiency for all owners in a season (regular season only)

    Args:
        year_rosters: Rosters dataframe for the season
        games_df: Games dataframe
        year (int): Season year

    Returns:
        pd.DataFrame: Aggregated roster efficiency by owner
        Columns: Owner, ActualPoints, OptimalPoints, PointsLeftOnBench,
                 Efficiency%, Weeks, AvgPointsPerWeek, AvgLeftOnBench
    """
    # Get regular season weeks for this year
    regular_season_games = games_df[
        (games_df['Year'] == year) &
        (games_df['Game Type'] == 'Regular Season')
    ]

    if regular_season_games.empty:
        return pd.DataFrame()

    regular_season_weeks = sorted(regular_season_games['Week'].unique())

    # Get unique owners
    owners = sorted(year_rosters['Owner'].unique())

    # Calculate weekly optimal lineups
    results = []

    for owner in owners:
        total_actual = 0
        total_optimal = 0
        total_left_on_bench = 0
        total_correct_decisions = 0
        total_decisions = 0
        weeks_calculated = 0

        for week in regular_season_weeks:
            optimal_result = calculate_optimal_lineup(year_rosters, owner, week)

            if optimal_result:
                total_actual += optimal_result['actual_points']
                total_optimal += optimal_result['optimal_points']
                total_left_on_bench += optimal_result['points_left_on_bench']
                total_correct_decisions += optimal_result['correct_decisions']
                total_decisions += optimal_result['total_decisions']
                weeks_calculated += 1

        if weeks_calculated > 0:
            overall_efficiency = (total_actual / total_optimal * 100) if total_optimal > 0 else 100
            overall_decision_pct = (total_correct_decisions / total_decisions * 100) if total_decisions > 0 else 100

            results.append({
                'Owner': owner,
                'ActualPoints': total_actual,
                'OptimalPoints': total_optimal,
                'PointsLeftOnBench': total_left_on_bench,
                'Efficiency%': overall_efficiency,
                'Decision%': overall_decision_pct,
                'TotalCorrectDecisions': total_correct_decisions,
                'TotalDecisions': total_decisions,
                'WeeksCalculated': weeks_calculated,
                'AvgPointsPerWeek': total_actual / weeks_calculated,
                'AvgLeftOnBench': total_left_on_bench / weeks_calculated
            })

    return pd.DataFrame(results).sort_values('ActualPoints', ascending=False)
