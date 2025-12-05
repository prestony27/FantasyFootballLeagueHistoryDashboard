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


def format_matrix_cell(record, win_diff, is_diagonal, has_ties):
    """
    Format a single matrix cell's display text

    Args:
        record (dict): {'wins': int, 'losses': int, 'ties': int}
        win_diff (int): Difference from actual wins
        is_diagonal (bool): Whether this is the owner's actual record
        has_ties (bool): Whether to always show ties column

    Returns:
        str: Formatted cell text (e.g., "12-1 (+3)" or "12-1")
    """
    # Format record as "W-L" or "W-L-T" if ties exist
    if record['ties'] > 0 or has_ties:
        record_str = f"{record['wins']}-{record['losses']}-{record['ties']}"
    else:
        record_str = f"{record['wins']}-{record['losses']}"

    # Diagonal shows actual record without difference
    if is_diagonal:
        return record_str

    # Show win difference with +/- sign
    diff_str = f"({win_diff:+d})"
    return f"{record_str} {diff_str}"


def build_schedule_matrix_data(season_owners, regular_season_games):
    """
    Build complete matrix data for all owner schedule comparisons

    Args:
        season_owners (list): List of owner names (excluding BYE)
        regular_season_games (DataFrame): Regular season games only

    Returns:
        dict: {
            'matrix_data': dict[owner][owner] -> {record, win_diff, is_diagonal},
            'owners': list of owners (sorted by win %),
            'actual_records': dict[owner] -> {wins, losses, ties}
        }
    """
    # Calculate actual records for all owners
    actual_records = {}
    for owner in season_owners:
        actual_records[owner] = get_actual_record(owner, regular_season_games)

    # Sort owners by win percentage (best to worst)
    sorted_owners = sorted(
        season_owners,
        key=lambda o: (actual_records[o]['wins'] + 0.5 * actual_records[o]['ties']) /
                      (actual_records[o]['wins'] + actual_records[o]['losses'] + actual_records[o]['ties']),
        reverse=True
    )

    # Build matrix: for each owner (rows), calculate record with each schedule (columns)
    matrix_data = {}
    for row_owner in sorted_owners:
        matrix_data[row_owner] = {}
        for col_owner in sorted_owners:
            col_schedule = get_owner_schedule(col_owner, regular_season_games)
            hypothetical = calculate_schedule_swap_record(row_owner, col_owner, col_schedule, regular_season_games)
            win_diff = hypothetical['wins'] - actual_records[row_owner]['wins']

            matrix_data[row_owner][col_owner] = {
                'record': hypothetical,
                'win_diff': win_diff,
                'is_diagonal': (row_owner == col_owner)
            }

    return {
        'matrix_data': matrix_data,
        'owners': sorted_owners,
        'actual_records': actual_records
    }


def create_matrix_dataframe(matrix_result):
    """
    Create formatted DataFrame with color-coded cell backgrounds for matrix display

    Args:
        matrix_result (dict): Output from build_schedule_matrix_data()

    Returns:
        pandas.io.formats.style.Styler: Styled DataFrame with background colors
            - Yellow: Diagonal cells (actual records)
            - Green: Positive win difference (easier schedule)
            - Red: Negative win difference (harder schedule)
            - White: Zero win difference (same result)
    """
    owners = matrix_result['owners']
    matrix_data = matrix_result['matrix_data']

    # Define color palette (light/pastel shades for readability)
    COLORS = {
        'diagonal': '#FFF4CC',      # Light yellow - actual records
        'positive': '#D4EDDA',      # Light green - easier schedule
        'negative': '#F8D7DA',      # Light red - harder schedule
        'neutral': '#FFFFFF'        # White - same result
    }

    # Check if any games have ties
    has_ties = any(
        matrix_data[row][col]['record']['ties'] > 0
        for row in owners
        for col in owners
    )

    # Build DataFrame with formatted cells
    data = {}
    for col_owner in owners:
        data[col_owner] = [
            format_matrix_cell(
                matrix_data[row_owner][col_owner]['record'],
                matrix_data[row_owner][col_owner]['win_diff'],
                matrix_data[row_owner][col_owner]['is_diagonal'],
                has_ties
            )
            for row_owner in owners
        ]

    df = pd.DataFrame(data, index=owners)
    df.index.name = "Owner's Scores →"

    # Apply background colors and text color using pandas Styler
    def apply_background_color(data):
        """Apply background colors and black text to entire DataFrame based on cell metadata"""
        styled = pd.DataFrame('', index=data.index, columns=data.columns)

        for row_idx, row_owner in enumerate(data.index):
            for col_idx, col_owner in enumerate(data.columns):
                cell_data = matrix_data[row_owner][col_owner]

                if cell_data['is_diagonal']:
                    bg_color = COLORS['diagonal']  # Yellow for actual records
                elif cell_data['win_diff'] > 0:
                    bg_color = COLORS['positive']  # Green for better
                elif cell_data['win_diff'] < 0:
                    bg_color = COLORS['negative']  # Red for worse
                else:
                    bg_color = COLORS['neutral']   # White for same

                # Apply background color with black centered text for readability
                styled.iloc[row_idx, col_idx] = f'background-color: {bg_color}; color: black; text-align: center !important'

        return styled

    # Create and return Styler object with background colors and centered text
    styler = df.style.apply(apply_background_color, axis=None).set_properties(**{'text-align': 'center'})

    return styler


def display_schedule_comparison(year, year_games):
    """
    Display schedule comparison matrix

    Args:
        year (int): Season year
        year_games (DataFrame): Games from this season
    """
    st.subheader("Schedule Strength Comparison Matrix")

    # Filter to regular season games only
    regular_season_games = year_games[year_games['Game Type'] == 'Regular Season']

    # Get unique owners from the season (exclude BYE)
    season_owners = pd.concat([regular_season_games['HomeManager'], regular_season_games['AwayManager']]).unique()
    season_owners = sorted([owner for owner in season_owners if owner != 'BYE'])

    if len(season_owners) < 2:
        st.info("Not enough owners to compare schedules")
        return
    st.markdown("""
    This matrix shows what record each owner (rows) would have achieved with every owner's regular season schedule (columns).

    - **Rows**: Owner whose scores are being evaluated
    - **Columns**: Owner whose schedule is being used
    - **Diagonal** (bold): Owner's actual record with their own schedule
    - **Green**: Positive win difference (easier schedule)
    - **Red**: Negative win difference (harder schedule)
    - Format: `Record (±Win Difference)`
    """)

    # Build matrix data
    with st.spinner("Calculating schedule matrix..."):
        matrix_result = build_schedule_matrix_data(season_owners, regular_season_games)

    # Create and display DataFrame
    matrix_df = create_matrix_dataframe(matrix_result)

    # Display with styling hints via markdown
    st.markdown("**Schedule Comparison Matrix** (Regular Season only)")
    st.dataframe(
        matrix_df,
        width='stretch'
    )

    st.caption("How to read: Cell [A, B] = Record that Owner A would have with Owner B's schedule")
