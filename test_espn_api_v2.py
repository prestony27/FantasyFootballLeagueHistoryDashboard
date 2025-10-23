"""
Test script using espn-api package for ESPN Fantasy Football API connection
"""

from espn_api.football import League


def test_espn_api_package():
    """Test ESPN API connection using espn-api package"""

    # Your league credentials
    LEAGUE_ID = 20930
    SEASON = 2025
    # URL-decoded cookie values
    ESPN_S2 = "AEB2+rG4BoPbM61+11VQ3rLOiSaIfWu96YP+HRnnsNjpTtmZxARCEL5Wr8dOCMDnCERNW6k1EGQ4wMDEYXT9ZYkBj6ZCqcPiUbPZjeJ63KHVDlWCt2ncKYXL+LioPxgLmI46jX47EAucY3MsQFaR+niuk1n6yhaTGeZIR5V/iV/oMIuS27uUezUuOTKaR4udSVnXBqC8dLBVykiLOx8tqOYwzqkTkbLKRaiMxSDKrUeXmJMkorY53HKJ/t98JB+3t7OYtkB7Hbf28xCn+S0RJ2iACndi0NjN79FKik8giJriL2zgIlV6jCFy/0u0v0GKFmM="
    SWID = "{43BA9BF1-6B30-4BBE-AF0D-3E9BF199235F}"

    print("=" * 80)
    print("ESPN Fantasy Football API Connection Test (using espn-api package)")
    print("=" * 80)
    print(f"\nLeague ID: {LEAGUE_ID}")
    print(f"Season: {SEASON}")
    print()

    try:
        # Create league object
        print("-" * 80)
        print("Connecting to ESPN Fantasy Football league...")
        print("-" * 80)

        league = League(
            league_id=LEAGUE_ID,
            year=SEASON,
            espn_s2=ESPN_S2,
            swid=SWID
        )

        print("✓ Successfully connected to league!")
        print()

        # Display league information
        print("-" * 80)
        print("LEAGUE INFORMATION")
        print("-" * 80)
        print(f"League Name: {league.settings.name if hasattr(league.settings, 'name') else 'N/A'}")
        print(f"Season: {league.year}")
        print(f"Number of Teams: {len(league.teams)}")
        print(f"Current Week: {league.current_week}")
        print(f"Scoring Type: {league.settings.scoring_type if hasattr(league.settings, 'scoring_type') else 'N/A'}")
        print()

        # Display teams
        print("-" * 80)
        print("TEAMS")
        print("-" * 80)
        for team in league.teams:
            owner_name = team.owners[0]['firstName'] + ' ' + team.owners[0]['lastName'] if team.owners else 'Unknown'
            print(f"  - {team.team_name} (Owner: {owner_name})")
            print(f"    Record: {team.wins}-{team.losses}" + (f"-{team.ties}" if team.ties > 0 else ""))
            print(f"    Points For: {team.points_for:.2f}")
            print(f"    Points Against: {team.points_against:.2f}")
            print()

        # Display current week matchups
        print("-" * 80)
        print(f"WEEK {league.current_week} MATCHUPS")
        print("-" * 80)

        # Get current matchups
        box_scores = league.box_scores(league.current_week)

        for matchup in box_scores:
            home_team = matchup.home_team
            away_team = matchup.away_team

            if away_team:  # Not a bye week
                print(f"  {home_team.team_name} ({matchup.home_score:.2f}) vs {away_team.team_name} ({matchup.away_score:.2f})")
            else:
                print(f"  {home_team.team_name} - BYE")

        print()
        print("=" * 80)
        print("✓ ALL TESTS PASSED - API CONNECTION SUCCESSFUL!")
        print("=" * 80)

    except Exception as e:
        print("\n" + "=" * 80)
        print("✗ ERROR OCCURRED")
        print("=" * 80)
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_espn_api_package()
