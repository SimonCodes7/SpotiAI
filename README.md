# SpotiAI — AI-Powered Spotify Playlist Generator

I got tired of manually building playlists on Spotify, so I built a tool that does it for me. You just describe what you want in plain English — like "50 MF DOOM tracks from all his aliases" or "chill 90s jazz for studying" — and it figures out the rest, searches Spotify, and drops a ready-to-play playlist straight into your account.

## What it does

The app takes your natural language request and runs it through a 3-stage pipeline:

1. **Understanding** — OpenAI's GPT-3.5 parses your request. It picks up on artist aliases (e.g. knows that "DOOM" means MF DOOM, Madvillain, Viktor Vaughn...), corrects misspellings, identifies genres, moods, eras, and cultural references like "boom bap" or "Atlanta trap."

2. **Song planning** — Before even touching Spotify, the AI generates a specific list of songs that match your request. This way it's not just throwing random search results at you — it actually knows what tracks to look for.

3. **Spotify search & playlist creation** — It searches Spotify for each target song using multiple query strategies (exact match, quoted search, reversed order, etc.), matches results intelligently, then creates the playlist on your account and gives you the link.

## How to run it

There are three ways to use it:

- **`chatbot.py`** — Interactive terminal chatbot. Make as many playlists as you want in one session, with colored output and session summaries.
- **`smart_playlist_generator.py`** — GUI version built with Tkinter. Same 3-stage pipeline but with a visual interface showing real-time progress.
- **`main.py`** — Simple one-shot script. Enter a request, get a playlist.

## Tech stack

- **Python 3.13**
- **OpenAI API** (GPT-3.5-turbo) — for natural language understanding, song list generation, and request parsing
- **Spotify Web API** via **Spotipy** — for searching tracks, creating playlists, managing user library
- **Tkinter** — for the desktop GUI version
- **Colorama** — for the colored terminal chatbot interface
- **python-dotenv** — for managing API credentials securely

## Setup

1. Clone the repo
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill in your API keys:
   - **Spotify**: Create an app at [developer.spotify.com/dashboard](https://developer.spotify.com/dashboard/) to get your Client ID and Secret
   - **OpenAI**: Grab an API key from [platform.openai.com](https://platform.openai.com/api-keys)
4. Run whichever version you prefer:
   ```
   python chatbot.py
   ```

## Project structure

```
SpotiAI/
├── chatbot.py                    # Interactive terminal chatbot
├── smart_playlist_generator.py   # Tkinter GUI version (3-stage pipeline)
├── main.py                       # Simple one-shot script
├── ai_generator.py               # OpenAI integration — request parsing, song generation, ranking
├── spotify_client.py             # Spotify API wrapper — search, playlist CRUD, user library
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variables template
└── README.md
```

## What I learned

This was a fun one. Chaining AI outputs into real API actions turned out to be more nuanced than expected — especially handling edge cases like artist aliases, partial song title matches, and Spotify's search quirks. The 3-stage approach (understand → plan → execute) made the results way more accurate than just throwing raw search queries at Spotify.

## License

MIT — use it however you want.
