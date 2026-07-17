MLB Telegram Bot

A simple Telegram bot for MLB info lookup and notifications. Currently only work on pitcher comparison. 

## Project overview

This repository implements a lightweight Telegram bot that serves Major League Baseball (MLB) data and utilities. It includes a small local database of pitchers and interfaces for Telegram and other integrations.

## Files

- `main.py`: Bot entrypoint / runner.
- `telegram_interface.py`: Telegram integration and update handlers.
- `mlb_interface.py`: MLB data access and helper functions.
- `pitcher_database.csv`: Static CSV database of pitchers used by the bot.
- `pyproject.toml`: Project metadata and Python dependencies.

## Requirements

### General

- Python 3.13+ (as declared in `pyproject.toml`)
- Git
- A Telegram bot token and chat ID
- A virtual environment is recommended for local development

### macOS

- Install Homebrew if needed:

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

- Install Python 3.13+:

```bash
brew install python@3.13
```

- If the command line tools are not installed yet, run:

```bash
xcode-select --install
```

- Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Linux

- Install Python 3.13+ and the required build tools. On Debian/Ubuntu systems, for example:

```bash
sudo apt update
sudo apt install -y python3-pip python3-venv build-essential
```

- If your distribution does not provide Python 3.13 by default, install it with `pyenv` or your package manager's newer repository.

- Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install dependencies

You can install dependencies with `pip` using the provided `requirements.txt` or with the `uv` package manager.

Install with `pip`:

```bash
pip install -r requirements.txt
```

Install with `uv` (preferred in this repo):

```bash
uv sync
uv install
```

### Run

Set your environment variables and start the bot:

```bash
export TELEGRAM_BOT_TOKEN="<your-token-here>"
export CHAT_ID="<chat-id-here>"
uv run python main.py
```

## Configuration

The bot expects any required credentials (for example a Telegram bot token) to be provided via environment variables or a local config file. Check `telegram_interface.py` for exact variable names used by this project.

Example (PowerShell):

```powershell
$env:TELEGRAM_BOT_TOKEN = "<your-token-here>"
$env:CHAT_ID = "<chat-id-here>"
python main.py
```

## Run

Start the bot with:

```bash
python main.py
```

or

```bash
uv run main.py
```


If the project uses an ASGI server or alternative runner, follow the invocation in `pyproject.toml` or project docs.

## Data

`pitcher_database.csv` contains pitcher records used by `mlb_interface.py`. Update the CSV with caution and before each run.

## Roadmap

### Complete

- The pitcher comparison command and Telegram bot experience to help users compare stats of starting MLB pitchers through the command line or Telegram bot.

### Upcoming
- Adding Odd from the API for betting 
- Add a UI using Streamlit or a Django/React interface to provide visual charts and other GUI components.
- Add pitcher vs. batter comparison.
- Add historical data fetching for a machine learning model to support game and player prop predictions.

## Contributing

Contributions welcome — open an issue or a pull request with changes. Keep PRs focused and include tests where appropriate.

## License

This project does not include a license file. If you intend to publish or share this repository, add a LICENSE describing usage permissions.
