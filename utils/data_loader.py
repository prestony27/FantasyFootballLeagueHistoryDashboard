"""
Data loading and caching utilities for Fantasy Football Dashboard
"""

import streamlit as st
import pandas as pd
from espn_api.football import League


# ESPN API credentials - loaded from Streamlit secrets
LEAGUE_ID = st.secrets["espn"]["LEAGUE_ID"]
CURRENT_SEASON = st.secrets["espn"]["CURRENT_SEASON"]
ESPN_S2 = st.secrets["espn"]["ESPN_S2"]
SWID = st.secrets["espn"]["SWID"]

# Owner name mapping: API format -> Historical format
OWNER_NAME_MAP = {
    'preston young': 'Preston',
    'Preston Browne': 'OP',
    'Tanner Nordeen': 'Tanner',
    'A.J. Wolfe': 'AJ',
    'Kyle Francis': 'Kyle',
    'Zaq Levick': 'Zaq',
    'Clayton Horan': 'Clayton',
    'Trask Bottum': 'Trask',
    'Teddy MacDonell': 'Teddy',
    'Clark Lee': 'Clark'
}


def standardize_owner_name(api_name):
    """
    Convert API owner name to standardized historical format

    Args:
        api_name (str): Owner name from ESPN API

    Returns:
        str: Standardized owner name
    """
    return OWNER_NAME_MAP.get(api_name, api_name)


def get_game_type(matchup_period_id, playoffs_week_start):
    """Determine game type based on matchup period"""
    if matchup_period_id < playoffs_week_start:
        return "Regular Season"
    else:
        rounds_into_playoffs = matchup_period_id - playoffs_week_start + 1
        if rounds_into_playoffs == 1:
            return "Round 1"
        elif rounds_into_playoffs == 2:
            return "Round 2"
        elif rounds_into_playoffs == 3:
            return "Round 3"
        else:
            return "Playoffs"


def pull_current_season_data():
    """
    Pull current season data from ESPN API

    Returns:
        tuple: (games_df, teams_df) DataFrames for current season
    """
    # Connect to league
    league = League(
        league_id=LEAGUE_ID,
        year=CURRENT_SEASON,
        espn_s2=ESPN_S2,
        swid=SWID
    )

    playoffs_week_start = league.settings.reg_season_count + 1
    last_completed_week = league.current_week - 1

    # Build Teams DataFrame
    teams_data = []
    for team in league.teams:
        api_owner_name = team.owners[0]['firstName'] + ' ' + team.owners[0]['lastName'] if team.owners else 'Unknown'
        standardized_owner_name = standardize_owner_name(api_owner_name)

        teams_data.append({
            'Team#': 0,  # Will be renumbered later
            'Year': CURRENT_SEASON,
            'PlayoffSeed': team.standing,
            'Owner': standardized_owner_name,
            'Team Name': team.team_name,
            'Champion?': '',
            'Sacko?': '',
            'RosterMoves': team.acquisitions if hasattr(team, 'acquisitions') else 0
        })

    teams_df = pd.DataFrame(teams_data)

    # Build Games DataFrame
    games_data = []
    for week in range(1, last_completed_week + 1):
        try:
            box_scores = league.box_scores(week)

            for matchup in box_scores:
                home_team = matchup.home_team
                away_team = matchup.away_team

                if not away_team:  # Skip bye weeks
                    continue

                home_score = matchup.home_score
                away_score = matchup.away_score

                # Determine winner/loser/tie
                home_api_name = home_team.owners[0]['firstName'] + ' ' + home_team.owners[0]['lastName']
                away_api_name = away_team.owners[0]['firstName'] + ' ' + away_team.owners[0]['lastName']

                home_owner = standardize_owner_name(home_api_name)
                away_owner = standardize_owner_name(away_api_name)

                if home_score > away_score:
                    winner = home_owner
                    loser = away_owner
                    is_tie = ''
                elif away_score > home_score:
                    winner = away_owner
                    loser = home_owner
                    is_tie = ''
                else:
                    winner = home_owner
                    loser = away_owner
                    is_tie = 'TRUE'

                game_type = get_game_type(week, playoffs_week_start)

                games_data.append({
                    'Game#': 0,  # Will be renumbered later
                    'Year': CURRENT_SEASON,
                    'Week': week,
                    'AwayTeamName': away_team.team_name,
                    'AwayScore': away_score,
                    'HomeScore': home_score,
                    'HomeTeamName': home_team.team_name,
                    'AwayManager': away_owner,
                    'HomeManager': home_owner,
                    'Win': winner,
                    'Loss': loser,
                    'Tie?': is_tie,
                    'Game Type': game_type
                })

        except Exception as e:
            print(f"Warning: Could not get data for week {week}: {e}")
            continue

    games_df = pd.DataFrame(games_data)

    return games_df, teams_df


@st.cache_data
def load_data():
    """
    Load historical CSV data and combine with current season API data

    Returns:
        tuple: (games_df, teams_df) Combined DataFrames
    """
    # Load historical data from CSV
    historical_games_df = pd.read_csv('Games.csv')
    historical_teams_df = pd.read_csv('Teams.csv')

    # Pull current season data from API
    current_games_df, current_teams_df = pull_current_season_data()

    # Renumber Team# for current season (start from max historical + 1)
    if not historical_teams_df.empty:
        max_team_num = historical_teams_df['Team#'].max()
        current_teams_df['Team#'] = range(max_team_num + 1, max_team_num + 1 + len(current_teams_df))
    else:
        current_teams_df['Team#'] = range(1, len(current_teams_df) + 1)

    # Renumber Game# for current season (start from max historical + 1)
    if not historical_games_df.empty:
        max_game_num = historical_games_df['Game#'].max()
        current_games_df['Game#'] = range(max_game_num + 1, max_game_num + 1 + len(current_games_df))
    else:
        current_games_df['Game#'] = range(1, len(current_games_df) + 1)

    # Combine historical and current season data
    games_df = pd.concat([historical_games_df, current_games_df], ignore_index=True)
    teams_df = pd.concat([historical_teams_df, current_teams_df], ignore_index=True)

    return games_df, teams_df


def get_playoff_seed(owner, year, teams_df):
    """
    Get the playoff seed for a specific owner in a specific year

    Args:
        owner (str): Owner name
        year (int): Season year
        teams_df (DataFrame): Teams data

    Returns:
        int: Playoff seed number, or 0 if not found
    """
    team = teams_df[(teams_df['Owner'] == owner) & (teams_df['Year'] == year)]
    if not team.empty:
        return int(team.iloc[0]['PlayoffSeed'])
    return 0


def get_team_name(owner, year, teams_df):
    """
    Get the team name for a specific owner in a specific year

    Args:
        owner (str): Owner name
        year (int): Season year
        teams_df (DataFrame): Teams data

    Returns:
        str: Team name, or 'Unknown' if not found
    """
    team = teams_df[(teams_df['Owner'] == owner) & (teams_df['Year'] == year)]
    if not team.empty:
        return team.iloc[0]['Team Name']
    return 'Unknown'


def get_unique_owners(games_df, exclude_bye=True):
    """
    Get list of unique owners from games data

    Args:
        games_df (DataFrame): Games data
        exclude_bye (bool): Whether to exclude 'BYE' from the list

    Returns:
        list: Sorted list of unique owner names
    """
    owners = pd.concat([games_df['HomeManager'], games_df['AwayManager']]).unique()
    if exclude_bye:
        owners = [owner for owner in owners if owner != 'BYE']
    return sorted(owners)


def get_unique_years(games_df):
    """
    Get list of unique years from games data

    Args:
        games_df (DataFrame): Games data

    Returns:
        list: Sorted list of unique years
    """
    return sorted(games_df['Year'].unique())


def get_unique_game_types(games_df):
    """
    Get list of unique game types from games data

    Args:
        games_df (DataFrame): Games data

    Returns:
        list: Sorted list of unique game types
    """
    return sorted(games_df['Game Type'].unique())


def standardize_roster_owner_names(rosters_df):
    """
    Standardize owner names in Rosters.csv to match historical format

    Args:
        rosters_df (DataFrame): Raw rosters data

    Returns:
        DataFrame: Rosters with standardized owner names
    """
    # Mapping for Rosters.csv owner names
    roster_owner_map = {
        'Evan Browne': 'AJ',
        # Add more mappings here if needed in the future
    }

    # Apply mapping
    rosters_df['Owner'] = rosters_df['Owner'].replace(roster_owner_map)

    return rosters_df


@st.cache_data
def load_roster_data():
    """
    Load roster data from CSV with standardized owner names

    Returns:
        DataFrame: Rosters data (2019-2024) with standardized names
    """
    try:
        rosters_df = pd.read_csv('Rosters.csv')
        rosters_df = standardize_roster_owner_names(rosters_df)
        return rosters_df
    except FileNotFoundError:
        return pd.DataFrame()
