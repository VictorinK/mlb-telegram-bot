from os import stat
import pandas as pd
import statsapi
from datetime import datetime
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from dotenv import load_dotenv
from telegram_interface import *

load_dotenv()
def run_cmd_interface():
    # Run locally in CMD Terminal
        print("Running locally in CMD Terminal...")
        print("Fetching today's matchups...\n")
        print("=========================================")
        matchup = get_today_matchup()
        while True:
            user_input = input("\nEnter the matchup number to see pitcher metrics (or 'exit' to quit): ").strip()
            if user_input.lower() == 'exit':
                print("Exiting...")
                break
            elif user_input.isdigit() and 1 <= int(user_input) <= len(matchup):
                selected_game = matchup[int(user_input) - 1]
                away_pitcher = selected_game.get('away_probable_pitcher') or "TBD"
                home_pitcher = selected_game.get('home_probable_pitcher') or "TBD"
                if home_pitcher == "TBD" or away_pitcher == "TBD":
                    print("Pitchers not announced yet for this matchup.")
                else:
                    print(away_pitcher)
                    print(home_pitcher)
                    clean_msg = fetch_pitcher_metrics_from_db(away_pitcher, home_pitcher,"pitcher_database.csv")
                    
                    print(clean_msg)
            else:
                print("Invalid input. Please enter a valid matchup number or 'exit'.")
def run_telegram_interface():
    # Run as an active Telegram Bot
    # Run the first update immediately
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    # Add command handlers
    application.add_handler(CommandHandler("get_matchups", get_matchups))
    application.add_handler(CallbackQueryHandler(handle_matchup_selection))
    

    print("Starting MLB bot...")
    
    application.run_polling()

def main():
    print("=========================================")
    print("   MLB PITCHER INTERFACE  ")
    print("=========================================")
    print("1 -> Run locally in CMD Terminal")
    print("2 -> Run as an active Telegram Bot")

    choice = int(input("Enter your choice (1 or 2): ").strip())
    if choice == 1:
        run_cmd_interface()
    elif choice == 2:
        run_telegram_interface()
    


if __name__ == "__main__":
    #create a CSV file with today's pitcher data
    get_today_matchups_to_csv().to_csv("pitcher_database.csv")
    main()

    
    