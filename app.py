import streamlit as st
import streamlit.components.v1 as components
from utils.data_loader import load_data, load_roster_data, get_unique_years, get_unique_owners
from components.filters import create_multiselect_filters, apply_filters
from components.standings import create_alltime_standings, create_season_standings, display_standings_table, display_season_standings_with_styling, display_alltime_standings_with_styling
from components.playoff_bracket import create_playoff_bracket
from components.head_to_head import display_head_to_head_comparison
from components.schedule_comparison import display_schedule_comparison
from components.record_books import display_record_books_tab

# Page configuration
st.set_page_config(
    page_title="Fantasy Football League History",
    page_icon="🏈",
    layout="wide"
)

# Load data
games_df, teams_df = load_data()
rosters_df = load_roster_data()

# Title
st.title("🏈 Fantasy Football League History Dashboard")
st.markdown("---")

# Create tabs
available_years = get_unique_years(games_df)
tab_names = ["Summary", "League Records"] + [str(year) for year in available_years]
tabs = st.tabs(tab_names)

# ============================================================================
# SUMMARY TAB
# ============================================================================
with tabs[0]:
    st.header("All-Time League Standings")

    # Create filter components
    selected_filters = create_multiselect_filters(games_df)

    # Apply filters to games
    filtered_games = apply_filters(games_df, selected_filters)

    # Create and display all-time standings
    standings_df = create_alltime_standings(
        games_df,
        teams_df,
        filtered_games,
        selected_filters['owners'],
        selected_filters['years'],
        rosters_df  # Pass roster data for roster management stats
    )

    # Use styled display function
    display_alltime_standings_with_styling(standings_df)

    # Summary statistics
    st.markdown("---")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Games Played", len(filtered_games))

    with col2:
        st.metric("Total Seasons", len(available_years))

    with col3:
        st.metric("Total Owners", len(selected_filters['owners']) if selected_filters['owners'] else 0)

    with col4:
        total_points = filtered_games['HomeScore'].sum() + filtered_games['AwayScore'].sum()
        st.metric("Total Points Scored", f"{total_points:.0f}")

    # Head-to-Head Comparison
    st.markdown("---")
    all_owners = get_unique_owners(games_df, exclude_bye=True)
    display_head_to_head_comparison(games_df, all_owners)

# ============================================================================
# LEAGUE RECORDS TAB
# ============================================================================
with tabs[1]:
    display_record_books_tab(games_df, teams_df, rosters_df)

# ============================================================================
# SEASON TABS
# ============================================================================
for idx, year in enumerate(available_years, start=2):
    with tabs[idx]:
        st.header(f"{year} Season")

        # Filter data for this year
        year_games = games_df[games_df['Year'] == year]
        year_teams = teams_df[teams_df['Year'] == year]

        # Display season overview
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Season Champion")
            champion = year_teams[year_teams['Champion?'] == True]
            if not champion.empty:
                st.success(f"🏆 **{champion.iloc[0]['Owner']}** - {champion.iloc[0]['Team Name']}")
            else:
                st.info("No champion recorded")

        with col2:
            st.subheader("Sacko Winner")
            sacko = year_teams[year_teams['Sacko?'] == True]
            if not sacko.empty:
                st.error(f"💩 **{sacko.iloc[0]['Owner']}** - {sacko.iloc[0]['Team Name']}")
            else:
                st.info("No sacko recorded")

        st.markdown("---")

        # Season standings (Regular Season only)
        st.subheader(f"{year} Regular Season Standings")

        # Get roster data if available (2019+)
        year_rosters_for_standings = None
        if year >= 2019:
            year_rosters_for_standings = rosters_df[rosters_df['Year'] == year]

        # Create standings with roster data merged in
        season_standings = create_season_standings(year, year_games, year_teams, year_rosters_for_standings)

        # Display with styling
        display_season_standings_with_styling(season_standings, year)

        st.markdown("---")

        # Schedule Comparison
        display_schedule_comparison(year, year_games)

        st.markdown("---")

        # Playoff Bracket
        st.subheader("Playoff Bracket")
        playoff_html = create_playoff_bracket(year, year_games, year_teams)
        components.html(playoff_html, height=1200, scrolling=True)

        st.markdown("---")

        # Game log for the season
        st.subheader(f"{year} Game Log")

        # Format game log
        game_log = year_games[['Week', 'Game Type', 'AwayManager', 'AwayScore', 'HomeManager', 'HomeScore', 'Win', 'Tie?']].copy()
        game_log = game_log.sort_values(['Week', 'Game Type'])

        st.dataframe(
            game_log,
            width='stretch',
            hide_index=True
        )

st.markdown("---")
st.caption("Fantasy Football League History Dashboard - Data spans 2011-2025")
