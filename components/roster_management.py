"""
Roster Management component for Fantasy Football Dashboard
Evaluates lineup efficiency by comparing actual vs optimal points
"""

import streamlit as st
import pandas as pd
from utils.roster_optimizer import calculate_season_roster_efficiency


def display_roster_management(year, year_rosters, games_df):
    """
    Display roster management efficiency analysis for a season

    Args:
        year (int): Season year
        year_rosters (DataFrame): Rosters data for this season
        games_df (DataFrame): All games data
    """
    st.subheader("Roster Management Efficiency")
    st.markdown("Evaluates how well each owner set their lineups by comparing actual points vs optimal possible points (Regular Season only)")

    # Check if roster data is available
    if year_rosters.empty or year < 2019:
        st.info(f"Roster data not available for {year}. Roster analysis is only available for 2019-2024 seasons.")
        return

    # Calculate efficiency metrics
    with st.spinner("Calculating optimal lineups..."):
        efficiency_df = calculate_season_roster_efficiency(year_rosters, games_df, year)

    if efficiency_df.empty:
        st.warning("No roster data available for regular season weeks")
        return

    # Apply min/max highlighting with schedule matrix colors
    # Define colors (matching schedule comparison matrix)
    GREEN_PASTEL = '#D4EDDA'  # Best values
    RED_PASTEL = '#F8D7DA'    # Worst values

    # Define numeric columns
    numeric_cols = ['ActualPoints', 'OptimalPoints', 'PointsLeftOnBench',
                    'Efficiency%', 'Decision%', 'AvgPointsPerWeek', 'AvgLeftOnBench']

    def highlight_min_max(series, inverse=False):
        """
        Highlight min/max values in a series with pastel colors

        Args:
            series: Pandas Series of numeric values
            inverse: If True, min is worst (red) and max is best (green)

        Returns:
            List of CSS style strings
        """
        if series.empty or len(series) < 2:
            return [''] * len(series)

        # Find min and max values
        min_val = series.min()
        max_val = series.max()

        # If all values are the same, no highlighting
        if min_val == max_val:
            return [''] * len(series)

        # Create style list
        styles = []
        for val in series:
            if pd.isna(val):
                styles.append('')
            elif inverse:
                # For inverse columns: min is good (green), max is bad (red)
                if val == min_val:
                    styles.append(f'background-color: {GREEN_PASTEL}; color: black; font-weight: bold')
                elif val == max_val:
                    styles.append(f'background-color: {RED_PASTEL}; color: black; font-weight: bold')
                else:
                    styles.append('')
            else:
                # For normal columns: max is good (green), min is bad (red)
                if val == max_val:
                    styles.append(f'background-color: {GREEN_PASTEL}; color: black; font-weight: bold')
                elif val == min_val:
                    styles.append(f'background-color: {RED_PASTEL}; color: black; font-weight: bold')
                else:
                    styles.append('')

        return styles

    # Apply styling
    styled_df = efficiency_df.style\
        .apply(lambda col: highlight_min_max(col, inverse=False), subset=['ActualPoints'], axis=0)\
        .apply(lambda col: highlight_min_max(col, inverse=False), subset=['OptimalPoints'], axis=0)\
        .apply(lambda col: highlight_min_max(col, inverse=True), subset=['PointsLeftOnBench'], axis=0)\
        .apply(lambda col: highlight_min_max(col, inverse=False), subset=['Efficiency%'], axis=0)\
        .apply(lambda col: highlight_min_max(col, inverse=False), subset=['Decision%'], axis=0)\
        .apply(lambda col: highlight_min_max(col, inverse=False), subset=['AvgPointsPerWeek'], axis=0)\
        .apply(lambda col: highlight_min_max(col, inverse=True), subset=['AvgLeftOnBench'], axis=0)\
        .format({
            'ActualPoints': '{:,.1f}',
            'OptimalPoints': '{:,.1f}',
            'PointsLeftOnBench': '{:,.1f}',
            'Efficiency%': '{:.2f}%',
            'Decision%': '{:.2f}%',
            'AvgPointsPerWeek': '{:.1f}',
            'AvgLeftOnBench': '{:.1f}'
        })

    # Display styled table
    st.dataframe(
        styled_df,
        width='stretch',
        hide_index=True
    )

    # Add interpretation
    st.markdown("**How to Read:**")
    st.markdown("- **ActualPoints**: Total points scored by starting lineups (regular season)")
    st.markdown("- **OptimalPoints**: Maximum possible points if optimal lineup was set each week")
    st.markdown("- **PointsLeftOnBench**: Total points left on bench (Optimal - Actual)")
    st.markdown("- **Efficiency%**: How efficiently lineups were set (Actual / Optimal × 100)")
    st.markdown("- **Decision%**: Percentage of optimal lineup players actually started (binary correct/incorrect)")
    st.markdown("- **AvgPointsPerWeek**: Average points scored per week")
    st.markdown("- **AvgLeftOnBench**: Average points left on bench per week")
    st.markdown("- **Color coding**: 🟢 Green = Best value, 🔴 Red = Worst value (only min/max highlighted)")

    # Highlight best/worst managers
    if len(efficiency_df) > 0:
        # Now sorted by ActualPoints, so best = highest scorer
        best_scorer = efficiency_df.iloc[0]
        worst_scorer = efficiency_df.iloc[-1]

        # Find best/worst by efficiency
        best_manager = efficiency_df.loc[efficiency_df['Efficiency%'].idxmax()]
        worst_manager = efficiency_df.loc[efficiency_df['Efficiency%'].idxmin()]

        st.markdown("---")
        col1, col2 = st.columns(2)

        with col1:
            st.success(f"🏆 **Highest Scorer**: {best_scorer['Owner']}")
            st.caption(f"{best_scorer['ActualPoints']:,.1f} total points ({best_scorer['AvgPointsPerWeek']:.1f} pts/week)")

            st.success(f"🎯 **Most Efficient Manager**: {best_manager['Owner']}")
            st.caption(f"{best_manager['Efficiency%']:.2f}% efficiency - Only left {best_manager['AvgLeftOnBench']:.1f} pts/week on bench")

        with col2:
            st.error(f"📉 **Lowest Scorer**: {worst_scorer['Owner']}")
            st.caption(f"{worst_scorer['ActualPoints']:,.1f} total points ({worst_scorer['AvgPointsPerWeek']:.1f} pts/week)")

            st.error(f"💩 **Least Efficient Manager**: {worst_manager['Owner']}")
            st.caption(f"{worst_manager['Efficiency%']:.2f}% efficiency - Left {worst_manager['AvgLeftOnBench']:.1f} pts/week on bench")
