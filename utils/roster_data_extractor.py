"""
Roster Data Extractor for ESPN Fantasy Football API
Extracts player rosters, transactions, draft picks, and weekly lineups
"""

from utils.data_loader import standardize_owner_name, get_game_type


def is_starter_slot(slot_position):
    """
    Determine if a lineup slot is a starting position

    Args:
        slot_position (str): ESPN lineup slot position

    Returns:
        bool: True if starter, False if bench/IR
    """
    starter_slots = ['QB', 'RB', 'WR', 'TE', 'FLEX', 'D/ST', 'K', 'OP']
    return slot_position in starter_slots


def extract_weekly_rosters(league, year, week):
    """
    Extract detailed roster data for a specific week

    Args:
        league: ESPN League object
        year (int): Season year
        week (int): Week number

    Returns:
        list: List of roster dictionaries
    """
    rosters = []

    try:
        box_scores = league.box_scores(week)

        for matchup in box_scores:
            # Process home team roster
            if matchup.home_team:
                home_lineup = matchup.home_lineup
                home_owner_raw = matchup.home_team.owners[0]['firstName'] + ' ' + matchup.home_team.owners[0]['lastName']
                home_owner = standardize_owner_name(home_owner_raw)

                for player in home_lineup:
                    rosters.append({
                        'Year': year,
                        'Week': week,
                        'Owner': home_owner,
                        'TeamName': matchup.home_team.team_name,
                        'PlayerName': player.name,
                        'PlayerId': player.playerId,
                        'Position': player.position,
                        'ProTeam': player.proTeam,
                        'AcquisitionType': getattr(player, 'acquisitionType', 'UNKNOWN'),
                        'LineupSlot': player.slot_position,
                        'IsStarter': 'TRUE' if is_starter_slot(player.slot_position) else 'FALSE',
                        'PointsScored': player.points,
                        'ProjectedPoints': player.projected_points,
                        'InjuryStatus': getattr(player, 'injuryStatus', ''),
                        'PercentOwned': getattr(player, 'percent_owned', 0),
                        'SeasonTotalPoints': getattr(player, 'total_points', 0)
                    })

            # Process away team roster
            if matchup.away_team:
                away_lineup = matchup.away_lineup
                away_owner_raw = matchup.away_team.owners[0]['firstName'] + ' ' + matchup.away_team.owners[0]['lastName']
                away_owner = standardize_owner_name(away_owner_raw)

                for player in away_lineup:
                    rosters.append({
                        'Year': year,
                        'Week': week,
                        'Owner': away_owner,
                        'TeamName': matchup.away_team.team_name,
                        'PlayerName': player.name,
                        'PlayerId': player.playerId,
                        'Position': player.position,
                        'ProTeam': player.proTeam,
                        'AcquisitionType': getattr(player, 'acquisitionType', 'UNKNOWN'),
                        'LineupSlot': player.slot_position,
                        'IsStarter': 'TRUE' if is_starter_slot(player.slot_position) else 'FALSE',
                        'PointsScored': player.points,
                        'ProjectedPoints': player.projected_points,
                        'InjuryStatus': getattr(player, 'injuryStatus', ''),
                        'PercentOwned': getattr(player, 'percent_owned', 0),
                        'SeasonTotalPoints': getattr(player, 'total_points', 0)
                    })

    except Exception as e:
        print(f"Warning: Could not extract rosters for {year} Week {week}: {e}")

    return rosters


def extract_season_transactions(league, year):
    """
    Extract all transactions for a season (2019+ only due to ESPN API limitations)

    Args:
        league: ESPN League object
        year (int): Season year

    Returns:
        list: List of transaction dictionaries
    """
    transactions_list = []

    # Only attempt for 2019+ due to ESPN API limitations
    if year < 2019:
        print(f"Skipping transactions for {year} (not available before 2019)")
        return transactions_list

    try:
        activities = league.recent_activity(size=1000)

        for activity in activities:
            # recent_activity returns Activity objects
            # Each activity has actions (list of moves)
            if not hasattr(activity, 'actions'):
                continue

            for action in activity.actions:
                # Get owner info
                if hasattr(action, 'team') and action.team and action.team.owners:
                    owner_raw = action.team.owners[0]['firstName'] + ' ' + action.team.owners[0]['lastName']
                    owner = standardize_owner_name(owner_raw)
                    team_name = action.team.team_name
                else:
                    owner = 'UNKNOWN'
                    team_name = 'UNKNOWN'

                # Get player info
                player_name = action.player.name if hasattr(action, 'player') else 'UNKNOWN'
                player_id = action.player.playerId if hasattr(action, 'player') else 0
                position = action.player.position if hasattr(action, 'player') else ''
                pro_team = action.player.proTeam if hasattr(action, 'player') else ''

                transactions_list.append({
                    'Year': year,
                    'Week': getattr(activity, 'scoring_period', 0),
                    'ScoringPeriod': getattr(activity, 'scoring_period', 0),
                    'Date': getattr(activity, 'date', ''),
                    'Owner': owner,
                    'TeamName': team_name,
                    'TransactionType': getattr(activity, 'type', 'UNKNOWN'),
                    'ActionType': getattr(action, 'type', 'UNKNOWN'),
                    'PlayerName': player_name,
                    'PlayerId': player_id,
                    'Position': position,
                    'ProTeam': pro_team,
                    'BidAmount': getattr(activity, 'bid_amount', 0),
                    'Status': getattr(activity, 'status', 'EXECUTED')
                })

    except AttributeError:
        print(f"Warning: recent_activity() not available for {year}")
    except Exception as e:
        print(f"Warning: Could not extract transactions for {year}: {e}")

    return transactions_list


def extract_draft_picks(league, year):
    """
    Extract draft pick data for a season

    Args:
        league: ESPN League object
        year (int): Season year

    Returns:
        list: List of draft pick dictionaries
    """
    draft_picks = []

    try:
        if not hasattr(league, 'draft') or not league.draft:
            print(f"Warning: No draft data available for {year}")
            return draft_picks

        for pick in league.draft:
            # Get owner info
            if hasattr(pick, 'team') and pick.team and pick.team.owners:
                owner_raw = pick.team.owners[0]['firstName'] + ' ' + pick.team.owners[0]['lastName']
                owner = standardize_owner_name(owner_raw)
                team_name = pick.team.team_name
            else:
                owner = 'UNKNOWN'
                team_name = 'UNKNOWN'

            draft_picks.append({
                'Year': year,
                'Round': getattr(pick, 'round_num', 0),
                'PickNumber': getattr(pick, 'round_pick', 0),
                'Owner': owner,
                'TeamName': team_name,
                'PlayerName': getattr(pick, 'playerName', 'UNKNOWN'),
                'PlayerId': getattr(pick, 'playerId', 0),
                'Position': getattr(pick, 'position', 'UNKNOWN'),
                'ProTeam': getattr(pick, 'proTeam', ''),
                'BidAmount': getattr(pick, 'bid_amount', 0),
                'IsKeeper': 'TRUE' if getattr(pick, 'keeper_status', False) else 'FALSE'
            })

    except Exception as e:
        print(f"Warning: Could not extract draft data for {year}: {e}")

    return draft_picks


def extract_weekly_lineups(league, year, week):
    """
    Extract team-level lineup summaries for a week

    Args:
        league: ESPN League object
        year (int): Season year
        week (int): Week number

    Returns:
        list: List of lineup summary dictionaries
    """
    lineups = []

    try:
        box_scores = league.box_scores(week)
        playoffs_start = league.settings.reg_season_count + 1
        game_type = get_game_type(week, playoffs_start)

        for matchup in box_scores:
            # Process home team lineup summary
            if matchup.home_team and matchup.away_team:
                home_owner_raw = matchup.home_team.owners[0]['firstName'] + ' ' + matchup.home_team.owners[0]['lastName']
                home_owner = standardize_owner_name(home_owner_raw)

                away_owner_raw = matchup.away_team.owners[0]['firstName'] + ' ' + matchup.away_team.owners[0]['lastName']
                away_owner = standardize_owner_name(away_owner_raw)

                # Count starters vs bench for home team
                home_starters = sum(1 for p in matchup.home_lineup if is_starter_slot(p.slot_position))
                home_bench = len(matchup.home_lineup) - home_starters

                # Determine result for home team
                if matchup.home_score > matchup.away_score:
                    home_result = 'WIN'
                elif matchup.home_score < matchup.away_score:
                    home_result = 'LOSS'
                else:
                    home_result = 'TIE'

                lineups.append({
                    'Year': year,
                    'Week': week,
                    'Owner': home_owner,
                    'TeamName': matchup.home_team.team_name,
                    'Opponent': away_owner,
                    'PointsScored': matchup.home_score,
                    'ProjectedPoints': getattr(matchup, 'home_projected', 0),
                    'StarterCount': home_starters,
                    'BenchCount': home_bench,
                    'Result': home_result,
                    'MatchupType': game_type
                })

                # Count starters vs bench for away team
                away_starters = sum(1 for p in matchup.away_lineup if is_starter_slot(p.slot_position))
                away_bench = len(matchup.away_lineup) - away_starters

                # Determine result for away team (opposite of home)
                if matchup.away_score > matchup.home_score:
                    away_result = 'WIN'
                elif matchup.away_score < matchup.home_score:
                    away_result = 'LOSS'
                else:
                    away_result = 'TIE'

                lineups.append({
                    'Year': year,
                    'Week': week,
                    'Owner': away_owner,
                    'TeamName': matchup.away_team.team_name,
                    'Opponent': home_owner,
                    'PointsScored': matchup.away_score,
                    'ProjectedPoints': getattr(matchup, 'away_projected', 0),
                    'StarterCount': away_starters,
                    'BenchCount': away_bench,
                    'Result': away_result,
                    'MatchupType': game_type
                })

    except Exception as e:
        print(f"Warning: Could not extract lineups for {year} Week {week}: {e}")

    return lineups
