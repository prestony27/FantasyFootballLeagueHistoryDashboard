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


def create_alltime_standings(games_df, teams_df, filtered_games, selected_owners, selected_years, rosters_df=None):
    """
    Create all-time standings table

    Args:
        games_df (DataFrame): Full games data
        teams_df (DataFrame): Teams data
        filtered_games (DataFrame): Filtered games based on year/game type filters
        selected_owners (list): List of selected owners
        selected_years (list): List of selected years
        rosters_df (DataFrame, optional): Roster data for roster management stats (2019+ only)

    Returns:
        DataFrame: Unformatted standings dataframe ready for styling
    """
    standings_data = []

    for owner in selected_owners:
        # Calculate all stats for this owner
        # Pass full games_df for BYE calculation, filtered_games for other stats
        stats = calculate_all_owner_stats(owner, filtered_games, teams_df, selected_years, games_df, rosters_df)
        standings_data.append(stats)

    # Create standings dataframe
    standings = pd.DataFrame(standings_data)

    # Sort by winning percentage (descending)
    standings = standings.sort_values('Win %', ascending=False).reset_index(drop=True)

    # Return UNFORMATTED dataframe so styling can be applied
    return standings


def create_season_standings(year, year_games, year_teams, year_rosters=None):
    """
    Create season standings table (regular season only)

    Args:
        year (int): Season year
        year_games (DataFrame): Games from this season
        year_teams (DataFrame): Teams from this season
        year_rosters (DataFrame, optional): Rosters data for this season (2019+ only)

    Returns:
        DataFrame: Unformatted season standings dataframe ready for styling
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

    # Add roster management data if available (2019+)
    if year_rosters is not None and not year_rosters.empty and year >= 2019:
        from utils.roster_optimizer import calculate_season_roster_efficiency

        efficiency_df = calculate_season_roster_efficiency(year_rosters, year_games, year)

        if not efficiency_df.empty:
            # Merge efficiency data with standings
            # Select only columns we want to add
            efficiency_cols = efficiency_df[['Owner', 'OptimalPoints', 'Efficiency%',
                                              'Decision%', 'PointsLeftOnBench', 'AvgLeftOnBench']]

            season_standings = season_standings.merge(efficiency_cols, on='Owner', how='left')

    # Return UNFORMATTED dataframe so styling can be applied
    return season_standings


def display_season_standings_with_styling(standings_df, year):
    """
    Display season standings with color-coded styling

    Args:
        standings_df (DataFrame): Unformatted standings data
        year (int): Season year (for conditional display of roster columns)
    """
    # Define pastel colors for highlighting
    GREEN_PASTEL = '#D4EDDA'  # Best values
    RED_PASTEL = '#F8D7DA'    # Worst values

    def highlight_min_max(series, inverse=False):
        """
        Highlight min/max values with color coding

        Args:
            series: Pandas Series of numeric values
            inverse: If True, min=best (green), max=worst (red)

        Returns:
            List of CSS style strings
        """
        if series.empty or len(series) < 2:
            return [''] * len(series)

        min_val = series.min()
        max_val = series.max()

        if min_val == max_val:
            return [''] * len(series)

        styles = []
        for val in series:
            if pd.isna(val):
                styles.append('')
            elif inverse:
                if val == min_val:
                    styles.append(f'background-color: {GREEN_PASTEL}; color: black; font-weight: bold')
                elif val == max_val:
                    styles.append(f'background-color: {RED_PASTEL}; color: black; font-weight: bold')
                else:
                    styles.append('')
            else:
                if val == max_val:
                    styles.append(f'background-color: {GREEN_PASTEL}; color: black; font-weight: bold')
                elif val == min_val:
                    styles.append(f'background-color: {RED_PASTEL}; color: black; font-weight: bold')
                else:
                    styles.append('')

        return styles

    # Check if roster columns exist
    has_roster_data = 'OptimalPoints' in standings_df.columns

    # Start building styled dataframe
    styled_df = standings_df.style

    # Apply color coding to existing columns
    styled_df = styled_df\
        .apply(lambda col: highlight_min_max(col, inverse=False), subset=['Points For'], axis=0)\
        .apply(lambda col: highlight_min_max(col, inverse=True), subset=['Points Against'], axis=0)\
        .apply(lambda col: highlight_min_max(col, inverse=False), subset=['PF/Game'], axis=0)\
        .apply(lambda col: highlight_min_max(col, inverse=True), subset=['PA/Game'], axis=0)\
        .apply(lambda col: highlight_min_max(col, inverse=False), subset=['Win %'], axis=0)

    # Apply color coding to roster columns if they exist
    if has_roster_data:
        styled_df = styled_df\
            .apply(lambda col: highlight_min_max(col, inverse=False), subset=['OptimalPoints'], axis=0)\
            .apply(lambda col: highlight_min_max(col, inverse=False), subset=['Efficiency%'], axis=0)\
            .apply(lambda col: highlight_min_max(col, inverse=False), subset=['Decision%'], axis=0)\
            .apply(lambda col: highlight_min_max(col, inverse=True), subset=['PointsLeftOnBench'], axis=0)\
            .apply(lambda col: highlight_min_max(col, inverse=True), subset=['AvgLeftOnBench'], axis=0)

    # Apply number formatting
    format_dict = {
        'Win %': lambda x: f"{x*100:.1f}%",
        'Points For': '{:,.0f}',
        'Points Against': '{:,.0f}',
        'PF/Game': '{:.2f}',
        'PA/Game': '{:.2f}'
    }

    # Add roster column formatting if they exist
    if has_roster_data:
        format_dict.update({
            'OptimalPoints': '{:,.0f}',
            'Efficiency%': '{:.2f}%',
            'Decision%': '{:.2f}%',
            'PointsLeftOnBench': '{:,.0f}',
            'AvgLeftOnBench': '{:.1f}'
        })

    styled_df = styled_df.format(format_dict)

    # Display styled table
    st.dataframe(
        styled_df,
        width='stretch',
        hide_index=True
    )

    # Add interpretation text if roster data exists
    if has_roster_data:
        st.markdown("---")
        st.markdown("**How to Read Roster Management Columns:**")
        st.markdown("- **OptimalPoints**: Maximum possible points if optimal lineup was set each week (regular season)")
        st.markdown("- **Efficiency%**: How efficiently lineups were set (Points For / OptimalPoints × 100)")
        st.markdown("- **Decision%**: Percentage of optimal lineup players actually started")
        st.markdown("- **PointsLeftOnBench**: Total points left on bench (OptimalPoints - Points For)")
        st.markdown("- **AvgLeftOnBench**: Average points left on bench per week")
        st.markdown("- **Color Coding**: 🟢 Green = Best, 🔴 Red = Worst (only min/max highlighted)")


def display_alltime_standings_with_styling(standings_df):
    """
    Display all-time standings with color-coded styling

    Args:
        standings_df (DataFrame): Unformatted standings data
    """
    # Define pastel colors for highlighting
    GREEN_PASTEL = '#D4EDDA'  # Best values
    RED_PASTEL = '#F8D7DA'    # Worst values

    def highlight_min_max(series, inverse=False):
        """
        Highlight min/max values with color coding

        Args:
            series: Pandas Series of numeric values
            inverse: If True, min=best (green), max=worst (red)

        Returns:
            List of CSS style strings
        """
        if series.empty or len(series) < 2:
            return [''] * len(series)

        min_val = series.min()
        max_val = series.max()

        if min_val == max_val:
            return [''] * len(series)

        styles = []
        for val in series:
            if pd.isna(val):
                styles.append('')
            elif inverse:
                if val == min_val:
                    styles.append(f'background-color: {GREEN_PASTEL}; color: black; font-weight: bold')
                elif val == max_val:
                    styles.append(f'background-color: {RED_PASTEL}; color: black; font-weight: bold')
                else:
                    styles.append('')
            else:
                if val == max_val:
                    styles.append(f'background-color: {GREEN_PASTEL}; color: black; font-weight: bold')
                elif val == min_val:
                    styles.append(f'background-color: {RED_PASTEL}; color: black; font-weight: bold')
                else:
                    styles.append('')

        return styles

    # Check if roster columns exist
    has_roster_data = 'OptimalPoints' in standings_df.columns

    # Start building styled dataframe
    styled_df = standings_df.style

    # Apply color coding to existing columns
    styled_df = styled_df\
        .apply(lambda col: highlight_min_max(col, inverse=False), subset=['Avg PF/Game'], axis=0)\
        .apply(lambda col: highlight_min_max(col, inverse=True), subset=['Avg PA/Game'], axis=0)\
        .apply(lambda col: highlight_min_max(col, inverse=False), subset=['Championships'], axis=0)\
        .apply(lambda col: highlight_min_max(col, inverse=True), subset=['Sackos'], axis=0)\
        .apply(lambda col: highlight_min_max(col, inverse=False), subset=['Byes'], axis=0)\
        .apply(lambda col: highlight_min_max(col, inverse=False), subset=['RS Scoring Titles'], axis=0)\
        .apply(lambda col: highlight_min_max(col, inverse=False), subset=['Roster Moves'], axis=0)\
        .apply(lambda col: highlight_min_max(col, inverse=False), subset=['Avg Roster Moves'], axis=0)\
        .apply(lambda col: highlight_min_max(col, inverse=False), subset=['Avg Seed'], axis=0)
    # Apply color coding to roster columns if they exist
    if has_roster_data:
        styled_df = styled_df\
            .apply(lambda col: highlight_min_max(col, inverse=False), subset=['OptimalPoints'], axis=0)\
            .apply(lambda col: highlight_min_max(col, inverse=False), subset=['Efficiency%'], axis=0)\
            .apply(lambda col: highlight_min_max(col, inverse=False), subset=['Decision%'], axis=0)\
            .apply(lambda col: highlight_min_max(col, inverse=True), subset=['PointsLeftOnBench'], axis=0)\
            .apply(lambda col: highlight_min_max(col, inverse=True), subset=['AvgLeftOnBench'], axis=0)

    # Apply number formatting
    format_dict = {
        'Win %': lambda x: f"{x*100:.1f}%",
        'Points For': '{:,.0f}',
        'Points Against': '{:,.0f}',
        'Avg PF/Game': '{:.2f}',
        'Avg PA/Game': '{:.2f}',
        'Avg Roster Moves': '{:.1f}',
        'Avg Seed': '{:.2f}'
    }

    # Add roster column formatting if they exist
    if has_roster_data:
        format_dict.update({
            'OptimalPoints': '{:,.0f}',
            'Efficiency%': '{:.2f}%',
            'Decision%': '{:.2f}%',
            'PointsLeftOnBench': '{:,.0f}',
            'AvgLeftOnBench': '{:.1f}'
        })

    styled_df = styled_df.format(format_dict)

    # Display styled table
    st.dataframe(
        styled_df,
        width='stretch',
        hide_index=True
    )

    # Add interpretation text if roster data exists
    if has_roster_data:
        st.markdown("---")
        st.markdown("**How to Read Roster Management Columns:**")
        st.markdown("- **OptimalPoints**: Maximum possible points if optimal lineup was set each week (regular season only)")
        st.markdown("- **Efficiency%**: How efficiently lineups were set (Actual / Optimal × 100)")
        st.markdown("- **Decision%**: Percentage of optimal lineup players actually started")
        st.markdown("- **PointsLeftOnBench**: Total points left on bench (Optimal - Actual)")
        st.markdown("- **AvgLeftOnBench**: Average points left on bench per week")
        st.markdown("- **Color Coding**: 🟢 Green = Best, 🔴 Red = Worst (only min/max highlighted)")
        st.markdown("- **Note**: Roster data only available going back to 2019 season")


def display_standings_table(standings_df):
    """
    Display a standings dataframe using Streamlit

    Args:
        standings_df (DataFrame): Formatted standings data
    """
    st.dataframe(
        standings_df,
        width='stretch',
        hide_index=True
    )
