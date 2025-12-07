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

    # Calculate points scored by each owner in h2h matchups (excluding Playoff Purgatory)
    owner1_points = 0
    owner2_points = 0

    for _, game in overall_games.iterrows():
        if game['HomeManager'] == owner1:
            owner1_points += game['HomeScore']
            owner2_points += game['AwayScore']
        else:
            owner1_points += game['AwayScore']
            owner2_points += game['HomeScore']

    # Calculate points per game (excluding Playoff Purgatory)
    total_games = overall_total_games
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


@st.cache_data
def build_h2h_matrix_data(all_owners_tuple, games_df):
    """
    Build complete matrix data for all head-to-head matchups

    Args:
        all_owners_tuple (tuple): Tuple of all owner names (for caching)
        games_df (DataFrame): All games data

    Returns:
        dict: {
            'matrix_data': dict[owner1][owner2] -> {record_text, has_games, is_diagonal},
            'owners': list of owners (sorted by custom order)
        }
    """
    # Convert tuple back to list for processing
    all_owners = list(all_owners_tuple)
    # Define custom ordering for matrix display
    CUSTOM_ORDER = [
        'Zaq', 'Clark', 'OP', 'Tanner', 'Preston',
        'Trask', 'Clayton', 'AJ', 'Teddy', 'Kyle',
        'Evan', 'Frank', 'Brandon', 'Rajan', 'Blake'
    ]

    # Calculate overall records for all owners (exclude Playoff Purgatory)
    overall_games = games_df[games_df['Game Type'] != 'Playoff Purgatory']
    owner_records = {}

    for owner in all_owners:
        owner_games = overall_games[
            (overall_games['HomeManager'] == owner) | (overall_games['AwayManager'] == owner)
        ]
        wins = len(owner_games[owner_games['Win'] == owner])
        losses = len(owner_games[owner_games['Loss'] == owner])
        ties = len(owner_games[owner_games['Tie?'] == True])
        total = wins + losses + ties

        if total > 0:
            win_pct = (wins + 0.5 * ties) / total
        else:
            win_pct = 0

        owner_records[owner] = {
            'wins': wins,
            'losses': losses,
            'ties': ties,
            'win_pct': win_pct
        }

    # Sort owners by custom order (owners not in list appear at end alphabetically)
    order_map = {owner: i for i, owner in enumerate(CUSTOM_ORDER)}
    sorted_owners = sorted(
        all_owners,
        key=lambda o: (0, order_map[o]) if o in order_map else (1, o)
    )

    # Build matrix: for each owner pair, get their head-to-head record
    matrix_data = {}
    for row_owner in sorted_owners:
        matrix_data[row_owner] = {}
        for col_owner in sorted_owners:
            # Check if diagonal (same owner)
            if row_owner == col_owner:
                matrix_data[row_owner][col_owner] = {
                    'record_text': '',
                    'has_games': False,
                    'is_diagonal': True
                }
            else:
                # Use existing function to get head-to-head stats
                h2h_stats = calculate_head_to_head_stats(row_owner, col_owner, games_df)

                # Check if they ever played each other (in overall record)
                if h2h_stats is None or h2h_stats['overall_total_games'] == 0:
                    # Never played
                    matrix_data[row_owner][col_owner] = {
                        'record_text': '',
                        'has_games': False,
                        'is_diagonal': False
                    }
                else:
                    # Format record as "W-L"
                    record_text = f"{h2h_stats['overall_owner1_wins']}-{h2h_stats['overall_owner2_wins']}"
                    matrix_data[row_owner][col_owner] = {
                        'record_text': record_text,
                        'has_games': True,
                        'is_diagonal': False
                    }

    return {
        'matrix_data': matrix_data,
        'owners': sorted_owners
    }


def create_h2h_matrix_dataframe(matrix_result):
    """
    Create formatted DataFrame with color-coded cell backgrounds for H2H matrix display

    Args:
        matrix_result (dict): Output from build_h2h_matrix_data()

    Returns:
        pandas.io.formats.style.Styler: Styled DataFrame with background colors
            - Black: Diagonal cells (same owner) or never played
            - White: Has games between owners
    """
    owners = matrix_result['owners']
    matrix_data = matrix_result['matrix_data']

    # Build DataFrame with formatted cells
    data = {}
    for col_owner in owners:
        data[col_owner] = [
            matrix_data[row_owner][col_owner]['record_text']
            for row_owner in owners
        ]

    df = pd.DataFrame(data, index=owners)
    df.index.name = "vs"

    # Apply background colors and text color using pandas Styler
    def apply_background_color(data):
        """Apply background colors and text to entire DataFrame based on cell metadata"""
        styled = pd.DataFrame('', index=data.index, columns=data.columns)

        for row_idx, row_owner in enumerate(data.index):
            for col_idx, col_owner in enumerate(data.columns):
                cell_data = matrix_data[row_owner][col_owner]

                if cell_data['is_diagonal'] or not cell_data['has_games']:
                    # Black background, white text for diagonal or never played
                    styled.iloc[row_idx, col_idx] = 'background-color: #000000; color: white; text-align: center !important'
                else:
                    # White background, black text for actual matchups
                    styled.iloc[row_idx, col_idx] = 'background-color: #FFFFFF; color: black; text-align: center !important'

        return styled

    # Create and return Styler object with background colors and centered text
    styler = df.style.apply(apply_background_color, axis=None).set_properties(**{'text-align': 'center'})

    return styler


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
            width='stretch',
            hide_index=True
        )
    else:
        st.info("No games found")

    # Add separator
    st.markdown("---")
    st.subheader("All-Time Head-to-Head Matrix")

    st.markdown("""
    This matrix shows all-time head-to-head records between every pair of owners.

    - **Black cells**: Owners never played each other (or same owner)
    - **Format**: `Wins-Losses`
    - Excludes Playoff Purgatory games (matches existing H2H calculation)
    """)

    # Build and display matrix
    with st.spinner("Calculating head-to-head matrix..."):
        matrix_result = build_h2h_matrix_data(tuple(all_owners), games_df)

    matrix_df = create_h2h_matrix_dataframe(matrix_result)

    st.dataframe(
        matrix_df,
        width='stretch'
    )

    st.caption("How to read: Cell [Row Owner, Column Owner] = Row Owner's record against Column Owner")
