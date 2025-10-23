"""
Playoff bracket visualization components for Fantasy Football Dashboard
Uses HTML/CSS to create traditional tournament-style brackets
"""

from utils.data_loader import get_playoff_seed


def format_score(score, year):
    """
    Format score based on year (no decimals for 2011-2021, decimals for 2022+)

    Args:
        score (float): The score to format
        year (int): The season year

    Returns:
        str: Formatted score string
    """
    if year <= 2021:
        return f"{score:.0f}"
    else:
        return f"{score:.1f}"


def get_bracket_css():
    """
    Return CSS styles for playoff brackets
    """
    return """
    <style>
        .bracket-section {
            background: #fafafa;
            padding: 20px;
            border-radius: 10px;
            margin: 20px 0;
        }

        .bracket-title {
            text-align: center;
            color: #333;
            margin-bottom: 20px;
            font-size: 24px;
            font-weight: bold;
        }

        .bracket-container {
            display: flex;
            justify-content: space-around;
            gap: 40px;
            padding: 20px;
        }

        .round-column {
            display: flex;
            flex-direction: column;
            justify-content: space-evenly;
            min-width: 200px;
        }

        .round-header {
            text-align: center;
            color: #666;
            font-weight: bold;
            margin-bottom: 20px;
            font-size: 16px;
        }

        .matchup-container {
            position: relative;
            margin: 30px 0;
        }

        .matchup {
            background: #ffffff;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 2px 6px rgba(0,0,0,0.1);
            border: 2px solid #e0e0e0;
        }

        .matchup.championship {
            border: 3px solid #FFD700;
            box-shadow: 0 4px 12px rgba(255, 215, 0, 0.3);
        }

        .team-slot {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 12px 16px;
            background: white;
            border-left: 4px solid #ddd;
            transition: all 0.2s;
            min-height: 45px;
        }

        .team-slot:hover {
            background: #f9f9f9;
        }

        .team-slot.winner {
            border-left-color: #4CAF50;
            background: #f1f8f4;
            font-weight: 600;
        }

        .team-slot.loser {
            opacity: 0.6;
        }

        .team-slot.champion {
            background: #fffbea;
            border-left-color: #FFD700;
        }

        .seed {
            font-size: 11px;
            color: #666;
            min-width: 25px;
            font-weight: bold;
        }

        .owner-name {
            flex: 1;
            margin: 0 10px;
            font-size: 14px;
        }

        .score {
            font-weight: bold;
            font-size: 16px;
            color: #333;
            min-width: 50px;
            text-align: right;
        }

        .score.winning {
            color: #4CAF50;
        }

        .trophy {
            margin-left: 8px;
            font-size: 18px;
        }

        .bye-slot {
            font-style: italic;
            color: #999;
            padding: 12px 16px;
            background: #f9f9f9;
            border-left: 4px solid #ffc107;
            border-radius: 4px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .week-badge {
            position: absolute;
            top: -10px;
            left: 50%;
            transform: translateX(-50%);
            background: #2196F3;
            color: white;
            padding: 3px 10px;
            border-radius: 12px;
            font-size: 11px;
            font-weight: bold;
            z-index: 10;
        }

        .sacko-section {
            background: #fff5f5;
        }

        .sacko-title {
            color: #d32f2f;
        }

        .sacko-matchup {
            border-color: #ffcdd2;
        }

        .sacko-badge {
            background: #d32f2f;
        }

        .sacko-winner-box {
            text-align: center;
            margin-top: 20px;
            padding: 15px;
            background: #ffebee;
            border-radius: 8px;
            border: 2px solid #d32f2f;
        }

        .sacko-winner-text {
            font-size: 18px;
            font-weight: bold;
            color: #d32f2f;
        }

        .purgatory-section {
            background: #fff9e6;
        }

        .purgatory-title {
            color: #ff9800;
        }

        .purgatory-badge {
            background: #ff9800;
        }

        .purgatory-games {
            display: flex;
            flex-wrap: wrap;
            justify-content: center;
            gap: 15px;
        }

        .aggregate-box {
            background: #fff3e0;
            border: 2px solid #ff9800;
            border-radius: 8px;
            padding: 15px;
            margin-top: 15px;
        }

        .aggregate-header {
            text-align: center;
            font-weight: bold;
            margin-bottom: 10px;
            color: #ff9800;
        }

        .aggregate-row {
            display: flex;
            justify-content: space-between;
            padding: 8px;
            border-bottom: 1px solid #ffe0b2;
        }

        .aggregate-row:last-child {
            border-bottom: none;
        }

        .aggregate-row.loser {
            font-weight: bold;
            color: #d32f2f;
        }
    </style>
    """


def build_winners_bracket_html(year, year_games, year_teams):
    """
    Build the winners bracket HTML for a specific year

    Args:
        year (int): Season year
        year_games (DataFrame): Games from this season
        year_teams (DataFrame): Teams from this season

    Returns:
        str: HTML string for winners bracket
    """
    # Get playoff games
    round1 = year_games[year_games['Game Type'] == 'Round 1'].sort_values('Week')
    round2 = year_games[year_games['Game Type'] == 'Round 2'].sort_values('Week')
    championship = year_games[year_games['Game Type'] == 'Round 3']
    byes = year_games[year_games['Game Type'] == 'BYE']

    html = """
    <div class="bracket-section">
        <div class="bracket-title">🏆 Winners Bracket</div>
        <div class="bracket-container">
    """

    # ROUND 1
    html += """
            <div class="round-column">
                <div class="round-header">Round 1</div>
    """

    # Collect Round 1 games and BYEs, then interleave them in bracket order
    # Traditional bracket order: #1 BYE, 4v5 game, #2 BYE, 3v6 game

    # Collect Round 1 games with seeds
    round1_games = {}
    for idx, game in round1.iterrows():
        home_seed = get_playoff_seed(game['HomeManager'], year, year_teams)
        away_seed = get_playoff_seed(game['AwayManager'], year, year_teams)
        # Identify game by lowest seed (3v6 has min=3, 4v5 has min=4)
        min_seed = min(home_seed, away_seed)
        round1_games[min_seed] = game

    # Collect BYEs
    bye_teams = {}
    for idx, bye_game in byes.iterrows():
        bye_team = bye_game['Win']
        bye_seed = get_playoff_seed(bye_team, year, year_teams)
        bye_teams[bye_seed] = (bye_game, bye_team)

    # Display in bracket order: #1 BYE, 4v5, 3v6, #2 BYE
    bracket_order = []

    # Add #1 BYE if exists
    if 1 in bye_teams:
        bracket_order.append(('bye', 1))

    # Add 4v5 game if exists
    if 4 in round1_games:
        bracket_order.append(('game', 4))

    # Add 3v6 game if exists
    if 3 in round1_games:
        bracket_order.append(('game', 3))

    # Add #2 BYE if exists (at bottom)
    if 2 in bye_teams:
        bracket_order.append(('bye', 2))

    # Render in the determined order
    for item_type, seed in bracket_order:
        if item_type == 'bye':
            bye_game, bye_team = bye_teams[seed]
            html += f"""
                <div class="matchup-container">
                    <div class="week-badge">Week {bye_game['Week']}</div>
                    <div class="bye-slot">
                        <div>
                            <span class="seed">#{seed}</span>
                            <span class="owner-name">{bye_team}</span>
                        </div>
                        <span style="color: #ffc107; font-weight: bold;">BYE</span>
                    </div>
                </div>
            """
        else:  # game
            game = round1_games[seed]
            winner = game['Win']
            home_won = game['HomeManager'] == winner
            home_seed = get_playoff_seed(game['HomeManager'], year, year_teams)
            away_seed = get_playoff_seed(game['AwayManager'], year, year_teams)

            html += f"""
                <div class="matchup-container">
                    <div class="week-badge">Week {game['Week']}</div>
                    <div class="matchup">
                        <div class="team-slot {'winner' if home_won else 'loser'}">
                            <span class="seed">#{home_seed}</span>
                            <span class="owner-name">{game['HomeManager']}</span>
                            <span class="score {'winning' if home_won else ''}">{format_score(game['HomeScore'], year)}</span>
                        </div>
                        <div class="team-slot {'winner' if not home_won else 'loser'}">
                            <span class="seed">#{away_seed}</span>
                            <span class="owner-name">{game['AwayManager']}</span>
                            <span class="score {'winning' if not home_won else ''}">{format_score(game['AwayScore'], year)}</span>
                        </div>
                    </div>
                </div>
            """

    html += """
            </div>
    """

    # ROUND 2
    html += """
            <div class="round-column">
                <div class="round-header">Round 2</div>
    """

    # Sort Round 2 games by lowest seed (1 seed game at top, 2 seed game at bottom)
    round2_with_seeds = []
    for idx, game in round2.iterrows():
        home_seed = get_playoff_seed(game['HomeManager'], year, year_teams)
        away_seed = get_playoff_seed(game['AwayManager'], year, year_teams)
        min_seed = min(home_seed, away_seed)
        round2_with_seeds.append((min_seed, game))

    # Sort by minimum seed ascending (so #1 seed game appears first)
    round2_with_seeds.sort(key=lambda x: x[0])

    for min_seed, game in round2_with_seeds:
        winner = game['Win']
        home_won = game['HomeManager'] == winner

        html += f"""
                <div class="matchup-container">
                    <div class="week-badge">Week {game['Week']}</div>
                    <div class="matchup">
                        <div class="team-slot {'winner' if home_won else 'loser'}">
                            <span class="owner-name">{game['HomeManager']}</span>
                            <span class="score {'winning' if home_won else ''}">{format_score(game['HomeScore'], year)}</span>
                        </div>
                        <div class="team-slot {'winner' if not home_won else 'loser'}">
                            <span class="owner-name">{game['AwayManager']}</span>
                            <span class="score {'winning' if not home_won else ''}">{format_score(game['AwayScore'], year)}</span>
                        </div>
                    </div>
                </div>
        """

    html += """
            </div>
    """

    # CHAMPIONSHIP
    html += """
            <div class="round-column">
                <div class="round-header">Championship</div>
    """

    if not championship.empty:
        game = championship.iloc[0]
        winner = game['Win']
        home_won = game['HomeManager'] == winner

        html += f"""
                <div class="matchup-container">
                    <div class="week-badge">Week {game['Week']}</div>
                    <div class="matchup championship">
                        <div class="team-slot {'winner champion' if home_won else 'loser'}">
                            <span class="owner-name">{game['HomeManager']}</span>
                            <span class="score {'winning' if home_won else ''}">{format_score(game['HomeScore'], year)}</span>
                            {'<span class="trophy">🏆</span>' if home_won else ''}
                        </div>
                        <div class="team-slot {'winner champion' if not home_won else 'loser'}">
                            <span class="owner-name">{game['AwayManager']}</span>
                            <span class="score {'winning' if not home_won else ''}">{format_score(game['AwayScore'], year)}</span>
                            {'<span class="trophy">🏆</span>' if not home_won else ''}
                        </div>
                    </div>
                </div>
        """

    html += """
            </div>
        </div>
    </div>
    """

    return html


def build_sacko_bracket_html(year, year_games):
    """
    Build Sacko Bowl bracket - format varies by year

    Args:
        year (int): Season year
        year_games (DataFrame): Games from this season

    Returns:
        str: HTML string for Sacko bracket
    """
    sacko_games = year_games[year_games['Game Type'] == 'Sacko Bowl'].sort_values('Week')

    if year == 2011:
        # 2011: Seeds 7 & 8, Single week
        return build_single_week_sacko(sacko_games, year)
    elif 2012 <= year <= 2013:
        # 2012-2013: Seeds 7 & 8, Best 2 of 3
        return build_best_of_3_sacko(sacko_games, year)
    elif year == 2014:
        # 2014: Seeds 9 & 10, 2-week aggregate
        return build_aggregate_sacko(year_games, year)
    elif 2015 <= year <= 2021:
        # 2015-2021: Seeds 9 & 10, Best 2 of 3
        return build_best_of_3_sacko(sacko_games, year)
    else:
        # 2022+: Seeds 9 & 10, Single week
        return build_single_week_sacko(sacko_games, year)


def build_best_of_3_sacko(sacko_games, year):
    """Build best of 3 Sacko Bowl format"""
    if sacko_games.empty:
        return ""

    html = """
    <div class="bracket-section sacko-section">
        <div class="bracket-title sacko-title">💩 Sacko Bowl - Best 2 of 3</div>
        <div style="display: flex; justify-content: center; gap: 20px; flex-wrap: wrap;">
    """

    # Get the two teams
    team1 = sacko_games.iloc[0]['HomeManager']
    team2 = sacko_games.iloc[0]['AwayManager']

    wins = {team1: 0, team2: 0}

    # Process each game
    for idx, game in sacko_games.iterrows():
        winner = game['Win']
        home_won = game['HomeManager'] == winner

        # Determine if this game mattered BEFORE updating wins
        # Game matters if neither team has clinched (won 2 games) yet
        game_matters = wins[team1] < 2 and wins[team2] < 2

        # Update wins count AFTER checking if game matters
        if winner in wins:
            wins[winner] += 1

        html += f"""
            <div class="matchup-container" style="min-width: 250px; {'opacity: 0.5;' if not game_matters else ''}">
                <div class="week-badge sacko-badge">Week {game['Week']}</div>
                <div class="matchup sacko-matchup">
                    <div class="team-slot {'winner' if home_won else 'loser'}">
                        <span class="owner-name">{game['HomeManager']}</span>
                        <span class="score {'winning' if home_won else ''}">{format_score(game['HomeScore'], year)}</span>
                    </div>
                    <div class="team-slot {'winner' if not home_won else 'loser'}">
                        <span class="owner-name">{game['AwayManager']}</span>
                        <span class="score {'winning' if not home_won else ''}">{format_score(game['AwayScore'], year)}</span>
                    </div>
                </div>
                <div style="text-align: center; margin-top: 5px; font-size: 12px; color: #666;">
                    Series: {wins[team1]}-{wins[team2]}
                </div>
            </div>
        """

    # Show final result - Sacko "Winner" is the one who LOST the series (fewer wins)
    sacko_winner = min(wins, key=wins.get)
    html += f"""
        </div>
        <div class="sacko-winner-box">
            <div class="sacko-winner-text">
                💩 Sacko "Winner": {sacko_winner}
            </div>
            <div style="font-size: 14px; color: #666; margin-top: 5px;">
                Final Series: {wins[team1]}-{wins[team2]}
            </div>
        </div>
    </div>
    """

    return html


def build_aggregate_sacko(year_games, year):
    """2014 special format: 2-week aggregate"""
    sacko_games = year_games[year_games['Game Type'] == 'Sacko Bowl'].sort_values('Week')

    if sacko_games.empty:
        return ""

    # Calculate aggregate scores
    team_totals = {}
    for _, game in sacko_games.iterrows():
        team_totals[game['HomeManager']] = team_totals.get(game['HomeManager'], 0) + game['HomeScore']
        team_totals[game['AwayManager']] = team_totals.get(game['AwayManager'], 0) + game['AwayScore']

    html = """
    <div class="bracket-section sacko-section">
        <div class="bracket-title sacko-title">💩 Sacko Bowl - 2 Week Aggregate</div>
        <div style="display: flex; flex-direction: column; align-items: center; gap: 15px;">
    """

    # Show individual weeks
    for idx, game in sacko_games.iterrows():
        html += f"""
        <div class="matchup-container" style="min-width: 300px;">
            <div class="week-badge sacko-badge">Week {game['Week']}</div>
            <div class="matchup sacko-matchup">
                <div class="team-slot">
                    <span class="owner-name">{game['HomeManager']}</span>
                    <span class="score">{format_score(game['HomeScore'], year)}</span>
                </div>
                <div class="team-slot">
                    <span class="owner-name">{game['AwayManager']}</span>
                    <span class="score">{format_score(game['AwayScore'], year)}</span>
                </div>
            </div>
        </div>
        """

    # Show aggregate totals
    if team_totals:
        teams = list(team_totals.keys())
        loser = min(teams, key=lambda t: team_totals[t])

        html += f"""
        <div class="aggregate-box" style="min-width: 300px;">
            <div class="aggregate-header">Aggregate Totals</div>
            <div class="aggregate-row {'loser' if teams[0] == loser else ''}">
                <span>{teams[0]}</span>
                <span>{format_score(team_totals[teams[0]], year)}</span>
            </div>
            <div class="aggregate-row {'loser' if teams[1] == loser else ''}">
                <span>{teams[1]}</span>
                <span>{format_score(team_totals[teams[1]], year)}</span>
            </div>
        </div>
        <div class="sacko-winner-box">
            <div class="sacko-winner-text">
                💩 Sacko "Winner": {loser}
            </div>
            <div style="font-size: 14px; color: #666; margin-top: 5px;">
                {format_score(team_totals[loser], year)} total points
            </div>
        </div>
        """

    html += """
        </div>
    </div>
    """

    return html


def build_single_week_sacko(sacko_games, year):
    """2022+ format: Single week"""
    if sacko_games.empty:
        return ""

    game = sacko_games.iloc[0]
    loser = game['Loss']
    home_lost = game['HomeManager'] == loser

    html = f"""
    <div class="bracket-section sacko-section">
        <div class="bracket-title sacko-title">💩 Sacko Bowl - Championship Week</div>
        <div style="display: flex; justify-content: center;">
            <div class="matchup-container" style="min-width: 300px;">
                <div class="week-badge sacko-badge">Week {game['Week']}</div>
                <div class="matchup sacko-matchup championship">
                    <div class="team-slot {'winner' if home_lost else 'loser'} {'champion' if home_lost else ''}">
                        <span class="owner-name">{game['HomeManager']}</span>
                        <span class="score">{format_score(game['HomeScore'], year)}</span>
                        {'<span class="trophy">💩</span>' if home_lost else ''}
                    </div>
                    <div class="team-slot {'winner' if not home_lost else 'loser'} {'champion' if not home_lost else ''}">
                        <span class="owner-name">{game['AwayManager']}</span>
                        <span class="score">{format_score(game['AwayScore'], year)}</span>
                        {'<span class="trophy">💩</span>' if not home_lost else ''}
                    </div>
                </div>
            </div>
        </div>
        <div class="sacko-winner-box">
            <div class="sacko-winner-text">
                💩 Sacko "Winner": {loser}
            </div>
        </div>
    </div>
    """

    return html


def build_purgatory_html(year_games, year):
    """
    Show Playoff Purgatory games (games outside winners/sacko)

    Args:
        year_games (DataFrame): Games from this season
        year (int): Season year

    Returns:
        str: HTML string for purgatory games
    """
    purgatory = year_games[year_games['Game Type'] == 'Playoff Purgatory'].sort_values('Week')

    if purgatory.empty:
        return ""

    html = """
    <div class="bracket-section purgatory-section">
        <div class="bracket-title purgatory-title">⚡ Playoff Purgatory</div>
        <div class="purgatory-games">
    """

    for idx, game in purgatory.iterrows():
        winner = game['Win']
        home_won = game['HomeManager'] == winner

        html += f"""
        <div class="matchup-container" style="min-width: 250px;">
            <div class="week-badge purgatory-badge">Week {game['Week']}</div>
            <div class="matchup">
                <div class="team-slot {'winner' if home_won else 'loser'}">
                    <span class="owner-name">{game['HomeManager']}</span>
                    <span class="score {'winning' if home_won else ''}">{format_score(game['HomeScore'], year)}</span>
                </div>
                <div class="team-slot {'winner' if not home_won else 'loser'}">
                    <span class="owner-name">{game['AwayManager']}</span>
                    <span class="score {'winning' if not home_won else ''}">{format_score(game['AwayScore'], year)}</span>
                </div>
            </div>
        </div>
        """

    html += """
        </div>
    </div>
    """

    return html


def create_playoff_bracket(year, year_games, year_teams):
    """
    Create complete playoff visualization with all brackets

    Args:
        year (int): Season year
        year_games (DataFrame): Games from this season
        year_teams (DataFrame): Teams from this season

    Returns:
        str: Complete HTML string for all playoff brackets
    """
    # Build each section
    winners_html = build_winners_bracket_html(year, year_games, year_teams)
    purgatory_html = build_purgatory_html(year_games, year)
    sacko_html = build_sacko_bracket_html(year, year_games)

    # Combine with styling
    full_html = get_bracket_css() + winners_html

    if purgatory_html:
        full_html += purgatory_html

    if sacko_html:
        full_html += sacko_html

    return full_html
