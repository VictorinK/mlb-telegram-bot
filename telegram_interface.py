'''
Fetch data from the MLB_interface.py and filter specific pitcher stats
'''
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
import asyncio
import time
from datetime import datetime
import os
from dotenv import load_dotenv
import pandas as pd
import asyncio
import logging
from mlb_interface import *

# Set up logging
logging.basicConfig(level=logging.INFO)


load_dotenv()  # Load environment variables from .env file

# Telegram Bot Configuration
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")  #bot token
CHAT_ID = os.getenv("CHAT_ID")  #chat ID

# maybe useless might delete
def clean_pitcher_metrics(pitcher1,pitcher2):
    #apppend both responses from fetch_pitching_metrics() and fetch_statcast_metrics()
    pitcher1_metrics = fetch_pitching_metrics(pitcher1) | fetch_statcast_metrics(get_pitcher_id(pitcher1))
    pitcher2_metrics = fetch_pitching_metrics(pitcher2) | fetch_statcast_metrics(get_pitcher_id(pitcher2))

    p1_expected_ra = float(pitcher1_metrics['ERA']) * 0.9 + (float(pitcher1_metrics['barrel'].replace("%","")) * 0.1) # Simplified proxy
    p2_expected_ra = float(pitcher2_metrics['ERA']) * 0.9 + (float(pitcher2_metrics['barrel'].replace("%","")) * 0.1)

    #getting total runs scored per them 

    # Basic Pythagenpat Win Projections (Assuming 4.5 runs scored per team)
    x_exp = (4.5 + p1_expected_ra) ** 0.287
    p1_win_prob = (4.5 ** x_exp) / ((4.5 ** x_exp) + (p1_expected_ra ** x_exp))
    p2_win_prob = 1 - p1_win_prob

    # Total Expected Runs
    projected_total_runs = p1_expected_ra + p2_expected_ra

    # 2. Build the flashy dashboard
    # Padding variables (:>5 or :<5) ensure numbers align perfectly even if lengths change
    message = (
        f"{pitcher1_metrics['Pitcher']}  vs  {pitcher2_metrics['Pitcher']}\n"
        f"═════════════\n"
        f"ERA:  {pitcher1_metrics['ERA']:>5}   ═ VS ═     {pitcher2_metrics['ERA']:<5}\n"
        f"WHIP: {pitcher1_metrics['WHIP']:>5}   ═ VS ═    {pitcher2_metrics['WHIP']:<5}\n"
        f"W:    {pitcher1_metrics['Wins']:>5}   ═ VS ═       {pitcher2_metrics['Wins']:<5}\n"
        f"L:    {pitcher1_metrics['Losses']:>5}   ═ VS ═       {pitcher2_metrics['Losses']:<5}\n"
        f"SO:   {pitcher1_metrics['Strikeouts']:>5}   ═ VS ═      {pitcher2_metrics['Strikeouts']:<5}\n"
        f"IP: {pitcher1_metrics['Innings Pitched']:>5}   ═ VS ═  {pitcher2_metrics['Innings Pitched']:<5}\n"
        f"K%: {pitcher1_metrics['k_rate']:>5}   ═ VS ═  {pitcher2_metrics['k_rate']:<5}\n"
        f"BB%: {pitcher1_metrics['bb_rate']:>5}   ═ VS ═  {pitcher2_metrics['bb_rate']:<5}\n"
        f"Average EV%: {pitcher1_metrics['aev']:>5}   ═ VS ═  {pitcher2_metrics['aev']:<5}\n"
        f"Barrel %: {pitcher1_metrics['barrel']:>5}   ═ VS ═  {pitcher2_metrics['barrel']:<5}\n"
        f"Batted Ball: {pitcher1_metrics['batted_ball']:>5}   ═ VS ═  {pitcher2_metrics['batted_ball']:<5}\n"
        f"Swing Strike %: {pitcher1_metrics['swstr']:>5}   ═ VS ═  {pitcher2_metrics['swstr']:<5}\n"
        f"--- \n"
        f"### 🎲 BASELINE MATHEMATICAL PROJECTIONS\n"
        f"* **Projected Total Game Runs:** {projected_total_runs:.2f}\n"
        f"* **{pitcher1_metrics['Pitcher']} Win Probability (Moneyline):** {p1_win_prob * 100:.1f}%\n"
        f"* **{pitcher2_metrics['Pitcher']} Win Probability (Moneyline):** {p2_win_prob * 100:.1f}%\n"
        
        
    )
    
    
    return message
# Fetchs data from the database of starting pitcher
def fetch_pitcher_metrics_from_db(pitcher1,pitcher2,pitcher_db):
    print(f"fetching {pitcher1} and {pitcher2} from ")
    df = pd.read_csv(pitcher_db)
    p1 = df[df['Pitcher'] == pitcher1].iloc[0] #!! need to change when run a new csv file, player is Pitcher now
    p2 = df[df['Pitcher'] == pitcher2].iloc[0]
    message = (
    f"{p1['Pitcher']}  vs  {p2['Pitcher']}\n"
    f"═════════════\n"
    f"ERA:  {p1['ERA']:>5}   ═ VS ═     {p2['ERA']:<5}\n"
    f"WHIP: {p1['WHIP']:>5}   ═ VS ═    {p2['WHIP']:<5}\n"
    f"W:    {p1['Wins']:>5}   ═ VS ═       {p2['Wins']:<5}\n"
    f"L:    {p1['Losses']:>5}   ═ VS ═       {p2['Losses']:<5}\n"
    f"SO:   {p1['Strikeouts']:>5}   ═ VS ═      {p2['Strikeouts']:<5}\n"
    f"IP: {p1['Innings Pitched']:>5}   ═ VS ═  {p2['Innings Pitched']:<5}\n"
    f"K%: {p1['k_rate']:>5}   ═ VS ═  {p2['k_rate']:<5}\n"
    f"BB%: {p1['bb_rate']:>5}   ═ VS ═  {p2['bb_rate']:<5}\n"
    f"Average EV%: {p1['aev']:>5}   ═ VS ═  {p2['aev']:<5}\n"
    f"Barrel %: {p1['barrel']:>5}   ═ VS ═  {p2['barrel']:<5}\n"
    f"Batted Ball: {p1['batted_ball']:>5}   ═ VS ═  {p2['batted_ball']:<5}\n"
    f"Swing Strike %: {p1['swstr']:>5}   ═ VS ═  {p2['swstr']:<5}\n"
    f"--- \n"
    )
    return message
# After user click matchup, return a comparison message 
async def handle_matchup_selection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()  # Removes the "loading" animation on the button
    
    # Extract Matchups
    data = query.data
    if data is not None:
        result = data.split(" : ")
        print(f"Pitcher 1: {result[0]}, Pitcher 2: {result[1]}")
        #clean_msg = clean_pitcher_metrics(str(result[0]),str(result[1]))
        #you will need to change the paremeters because the age, it should look more like the statement above
        clean_msg = fetch_pitcher_metrics_from_db(str(result[0]),str(result[1]),"pitcher_database.csv") 
    await query.edit_message_text(text=clean_msg)
# get the daily MLB matchup 
async def get_matchups(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = []
    matchup_result = get_pitcher_matchup()
    for i in range(len(matchup_result)):
        matchup = matchup_result[i]
        matchup_str = list(matchup.keys())[0]  # Get the matchup string
        matchup_data = matchup[matchup_str]  # Get the pitcher tuple
        keyboard_callback_data = f"{matchup_data[0]} : {matchup_data[1]}"  # Unique callback data for each button
        keyboard.append([InlineKeyboardButton(matchup_str, callback_data=keyboard_callback_data)])
    
        
    
    await update.message.reply_text("🚀MLB Started!\n")
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("Select a matchup:", reply_markup=reply_markup)
    
