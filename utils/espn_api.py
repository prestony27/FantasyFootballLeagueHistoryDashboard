"""
ESPN Fantasy Football API connection module
"""

import requests
from typing import Optional, Dict, Any


class ESPNFantasyAPI:
    """
    ESPN Fantasy Football API client for accessing league data
    """

    def __init__(self, league_id: int, season: int, espn_s2: str = None, swid: str = None):
        """
        Initialize ESPN Fantasy Football API client

        Args:
            league_id (int): ESPN league ID
            season (int): Season year
            espn_s2 (str): ESPN S2 cookie for private leagues
            swid (str): SWID cookie for private leagues
        """
        self.league_id = league_id
        self.season = season
        self.espn_s2 = espn_s2
        self.swid = swid

        # Base URL for ESPN Fantasy API
        self.base_url = "https://fantasy.espn.com/apis/v3/games/ffl/seasons"

        # Setup cookies for authentication
        self.cookies = {}
        if espn_s2 and swid:
            self.cookies = {
                'espn_s2': espn_s2,
                'SWID': swid
            }

    def _make_request(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Make a request to ESPN Fantasy API

        Args:
            endpoint (str): API endpoint path
            params (dict): Query parameters

        Returns:
            dict: JSON response data
        """
        url = f"{self.base_url}/{self.season}/segments/0/leagues/{self.league_id}"

        if endpoint:
            url = f"{url}/{endpoint}"

        # Add headers to avoid redirects
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json'
        }

        try:
            response = requests.get(
                url,
                params=params,
                cookies=self.cookies,
                headers=headers
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error making request to ESPN API: {e}")
            print(f"URL attempted: {url}")
            print(f"Status code: {response.status_code if 'response' in locals() else 'N/A'}")
            if 'response' in locals():
                print(f"Response text (first 500 chars): {response.text[:500]}")
            raise

    def get_league_info(self) -> Dict[str, Any]:
        """
        Get basic league information

        Returns:
            dict: League information
        """
        params = {
            'view': 'mSettings'
        }
        return self._make_request('', params=params)

    def get_teams(self) -> Dict[str, Any]:
        """
        Get all teams in the league

        Returns:
            dict: Teams data
        """
        params = {
            'view': 'mTeam'
        }
        return self._make_request('', params=params)

    def get_matchups(self, week: Optional[int] = None) -> Dict[str, Any]:
        """
        Get matchups for a specific week or all weeks

        Args:
            week (int): Specific week number (optional)

        Returns:
            dict: Matchup data
        """
        params = {
            'view': 'mMatchup'
        }

        if week:
            params['scoringPeriodId'] = week

        return self._make_request('', params=params)

    def get_standings(self) -> Dict[str, Any]:
        """
        Get current league standings

        Returns:
            dict: Standings data
        """
        params = {
            'view': ['mTeam', 'mStandings']
        }
        return self._make_request('', params=params)

    def get_roster(self, team_id: int, week: Optional[int] = None) -> Dict[str, Any]:
        """
        Get roster for a specific team

        Args:
            team_id (int): Team ID
            week (int): Specific week number (optional)

        Returns:
            dict: Roster data
        """
        params = {
            'view': 'mRoster'
        }

        if week:
            params['scoringPeriodId'] = week

        return self._make_request('', params=params)

    def get_all_data(self, week: Optional[int] = None) -> Dict[str, Any]:
        """
        Get comprehensive league data including teams, matchups, and standings

        Args:
            week (int): Specific week number (optional)

        Returns:
            dict: Complete league data
        """
        params = {
            'view': ['mTeam', 'mMatchup', 'mSettings', 'mStandings', 'mRoster']
        }

        if week:
            params['scoringPeriodId'] = week

        return self._make_request('', params=params)


def create_espn_client(league_id: int, season: int, espn_s2: str = None, swid: str = None) -> ESPNFantasyAPI:
    """
    Factory function to create ESPN Fantasy API client

    Args:
        league_id (int): ESPN league ID
        season (int): Season year
        espn_s2 (str): ESPN S2 cookie for private leagues
        swid (str): SWID cookie for private leagues

    Returns:
        ESPNFantasyAPI: Configured API client
    """
    return ESPNFantasyAPI(league_id, season, espn_s2, swid)
