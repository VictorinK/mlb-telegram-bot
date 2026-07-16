from os import stat
import pandas as pd
import statsapi
from datetime import datetime
from pybaseball import playerid_lookup, statcast_pitcher, pitching_stats
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)

#Fetch pitcher ID with name as input (Ex. Shohei Ohtani )
def get_pitcher_id(player_name):
  """Helper to safely fetch a player's MLBAM ID."""
  first_name, last_name = player_name.split(" ")
  try:
      lookup = playerid_lookup(last_name, first_name)
      if not lookup.empty:
          return int(lookup['key_mlbam'].values[0])
  except Exception:
      pass
  return None

#Combine the statsapi and the statcast_pitcher results into a dictionary
def combine_pitcher_metrics(player_name, season=datetime.today().strftime('%Y')):
    pitching_metrics = fetch_pitching_metrics(player_name, current_season=season)
    player_id = get_pitcher_id(player_name)
    statcast_metrics = fetch_statcast_metrics(player_id, year=int(season)) if player_id else {}

    if pitching_metrics and statcast_metrics:
        return pitching_metrics | statcast_metrics
    elif pitching_metrics:
        return pitching_metrics
    elif statcast_metrics:
        return statcast_metrics
    return {}

#Get today matchups
def get_today_matchup():
    # 1. Get today's date formatted as MM/DD/YYYY (required by statsapi)
    today_str = datetime.today().strftime('%m/%d/%Y')
    print(f"Fetching MLB Matchups for Today ({today_str})...\n")

    # 2. Fetch the schedule array for today
    games = statsapi.schedule(date=today_str)

    if not games:
        print("No MLB games scheduled for today.")
    else:
        # Print header layout
        print(f"{'AWAY TEAM':<24} @  {'HOME TEAM':<24} | {'STATUS':<12} | {'SCORE/PITCHERS'}")
        print("-" * 110)
        count = 1 

        for game in games:
            away = game.get('away_name')
            home = game.get('home_name')
            status = game.get('status')
            
            # Pull probable pitchers if they are announced yet
            away_pitcher = game.get('away_probable_pitcher') or "TBD"
            home_pitcher = game.get('home_probable_pitcher') or "TBD"
            
            # format display output based on whether the game has started or not
            if status in ['In Progress', 'Final', 'Completed Early']:
                away_score = game.get('away_score')
                home_score = game.get('home_score')
                matchup_details = f"Score: {away_score} - {home_score}"
            else:
                # If scheduled/pre-game, display the starting pitcher matchup
                matchup_details = f"Pitchers: {away_pitcher} vs {home_pitcher}"
                
            print(f"{count}. {away:<24} @  {home:<24} | {status:<12} | {matchup_details}")
            count += 1
    return games

# 1. Fetch a list of the matchups that is occuring today
def get_pitcher_matchup():
    # 1. Get today's date formatted as MM/DD/YYYY (required by statsapi)
    today_str = datetime.today().strftime('%m/%d/%Y')
    print(f"Fetching MLB Matchups for Today ({today_str})...\n")

    # 2. Fetch the schedule array for today
    games = statsapi.schedule(date=today_str)
    keyboard_result = []

    if not games:
        print("No MLB games scheduled for today.")
    else:
        
        for game in games:
            away = game.get('away_name')
            home = game.get('home_name')
            status = game.get('status')
            
            # Pull probable pitchers if they are announced yet
            away_pitcher = game.get('away_probable_pitcher') or "TBD"
            home_pitcher = game.get('home_probable_pitcher') or "TBD"
            
            # format display output based on whether the game has started or not
            if status in ['In Progress', 'Final', 'Completed Early']:
                away_score = game.get('away_score')
                home_score = game.get('home_score')
                matchup_details = f"Score: {away_score} - {home_score}"
            else:
                # If scheduled/pre-game, display the starting pitcher matchup
                matchup_details = f"Pitchers: {away_pitcher} vs {home_pitcher}"
                
            
            keyboard_result.append({f"{away} @ {home}" : (away_pitcher,home_pitcher) })
        
        return keyboard_result
            
# 2. Look up a player's official MLB pitcher
def fetch_pitching_metrics(player_name, current_season= datetime.today().strftime('%Y')):

    player_lookup = statsapi.lookup_player(player_name)

    if player_lookup:
        player_id = player_lookup[0]["id"]
        print(f"Found Player ID: {player_id}")

        # 2. Grab their pitching stats for a specific season
        # Valid groups: 'pitching', 'hitting', 'fielding'
        # Valid types: 'season', 'career', 'yearByYear'
        raw_stats = statsapi.player_stat_data(
            player_id, group="pitching", type="season", season=current_season
        )
        
        # 3. Extract the metrics into a clean dictionary
        if raw_stats.get("stats"):
            stats_dict = raw_stats["stats"][0]['stats']
            
            important_metrics = {
                "Pitcher": raw_stats["first_name"] + " " + raw_stats["last_name"],
                "Age": stats_dict.get("age"),
                "ERA": stats_dict.get("era"),
                "WHIP": stats_dict.get("whip"),
                "Wins": stats_dict.get("wins"),
                "Losses": stats_dict.get("losses"),
                "Strikeouts": stats_dict.get("strikeOuts"),
                "Innings Pitched": stats_dict.get("inningsPitched"),
                "Avg Opponent": stats_dict.get("avg"),
            }
            return important_metrics

            # Display using a clean Pandas Series
            #print(f"\n--- Pitcher {current_season} Season Stats ---")
            #print(pd.Series(important_metrics))
    else:
        print("Player not found.")
# 3. Look up a pitcher statcast metrics
def fetch_statcast_metrics(player_id, year=2026):
    """
    Fetches and calculates both standard and Statcast metrics for a pitcher.
    """
    

    # 2. Fetch Pitch-by-Pitch Statcast Data
    # Querying the 2026 Regular Season
    df = statcast_pitcher(start_dt=f"{year}-03-25", end_dt=f"{year}-10-01", player_id=player_id)
    
    if df.empty:
        return {
            "k_rate": "0.0%", "bb_rate": "0.0%",
            "aev": "0.0 MPH", "barrel": "0.0%", "swstr": "0.0%", "batted_ball": "N/A"
        }

    # Filter out pickoffs or non-tracking events
    df = df.dropna(subset=['description'])

    # Plate Appearances & Outcomes
    pa_df = df.dropna(subset=['events'])
    total_pa = len(pa_df)
    
    # K% and BB%
    k_count = len(pa_df[pa_df['events'] == 'strikeout'])
    bb_count = len(pa_df[pa_df['events'].isin(['walk', 'intent_walk'])])
    
    k_rate = f"{(k_count / total_pa) * 100:.1f}%" if total_pa > 0 else "0.0%"
    bb_rate = f"{(bb_count / total_pa) * 100:.1f}%" if total_pa > 0 else "0.0%"

    # Swinging Strike % (SwStr% = Swings & Misses / Total Pitches)
    swings_and_misses = ['swinging_strike', 'swinging_strike_blocked', 'foul_tip']
    total_pitches = len(df)
    swstr_count = len(df[df['description'].isin(swings_and_misses)])
    swstr_rate = f"{(swstr_count / total_pitches) * 100:.1f}%" if total_pitches > 0 else "0.0%"

    # Batted Ball Metrics (Filtered to events with contact output)
    batted_balls = df.dropna(subset=['launch_speed', 'launch_angle'])
    total_batted_balls = len(batted_balls)

    # Avg Exit Velocity
    avg_ev = f"{batted_balls['launch_speed'].mean():.1f} MPH" if total_batted_balls > 0 else "0.0 MPH"

    # Barrel % (Using standard statcast 'barrel' designation column flag if populated)
    # If the column marker is absent, we calculate total barrels manually or use the flag
    if 'barrel' in df.columns:
        barrels = df['barrel'].sum()
    else:
        # Fallback approximation logic based on launch speed/angle conditions
        barrels = len(batted_balls[(batted_balls['launch_speed'] >= 98) & 
                                   (batted_balls['launch_angle'].between(26, 30))]) # base optimization
    
    barrel_rate = f"{(barrels / total_batted_balls) * 100:.1f}%" if total_batted_balls > 0 else "0.0%"

    # Batted Ball Profile (Launch Angle Classifications)
    # Groundballs are typically < 10 degrees, Flyballs 25-50 degrees.
    if total_batted_balls > 0:
        gb_count = len(batted_balls[batted_balls['launch_angle'] < 10])
        fb_count = len(batted_balls[batted_balls['launch_angle'].between(25, 50)])
        
        gb_pct = (gb_count / total_batted_balls) * 100
        fb_pct = (fb_count / total_batted_balls) * 100
        
        if fb_pct > gb_pct:
            profile = f"Flyball ({fb_pct:.0f}%)"
        else:
            profile = f"Groundball ({gb_pct:.0f}%)"
    else:
        profile = "Balanced"

    return {
        "k_rate": k_rate,
        "bb_rate": bb_rate,
        "aev": avg_ev,
        "barrel": barrel_rate,
        "swstr": swstr_rate,
        "batted_ball": profile
    }
# 4. Fetch today matchup of starting pitcher and place in csv file. 
def get_today_matchups_to_csv():
  all_pitcher_data = []

  # Get today's probable pitcher matchups
  matchups = get_pitcher_matchup()

  if matchups:
      for game_data in matchups:
          for matchup_str, pitchers in game_data.items():
              away_pitcher_name, home_pitcher_name = pitchers

              # Process away pitcher
              if away_pitcher_name != "TBD":
                  print(f"\nProcessing away pitcher: {away_pitcher_name}")
                  all_pitcher_data.append(combine_pitcher_metrics(away_pitcher_name))


              else:
                print(f"Could not find MLBAM ID for {away_pitcher_name}")
                all_pitcher_data.append({away_pitcher_name : "TBD"})

              # Process home pitcher
              if home_pitcher_name != "TBD":
                  print(f"\nProcessing home pitcher: {home_pitcher_name}")
                  all_pitcher_data.append(combine_pitcher_metrics(home_pitcher_name))



              else:
                print(f"Could not find MLBAM ID for {home_pitcher_name}")
                all_pitcher_data.append({home_pitcher_name : "TBD"})

    # Create a Pandas DataFrame
  pitcher_database = pd.DataFrame(all_pitcher_data)
  return pitcher_database
