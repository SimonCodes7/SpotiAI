import os
from dotenv import load_dotenv
from ai_generator import AIPlaylistGenerator
from spotify_client import SpotifyClient

# Load environment variables from .env file
load_dotenv()


def main():
    ai_generator = AIPlaylistGenerator()
    spotify_client = SpotifyClient()

    print("Welcome to the Spotify Playlist Generator!")
    request = input("Enter your playlist request (e.g., 'Create a workout playlist with 20 songs from Taylor Swift'): ")

    # Parse request to understand user's intent
    parsed_request = ai_generator.parse_request(request)
    print(f"Parsed Request: {parsed_request}")

    # Generate search queries
    search_queries = ai_generator.generate_search_queries(parsed_request)
    print(f"Search Queries: {search_queries}")

    # Gather tracks from Spotify
    all_tracks = []
    for query in search_queries:
        tracks = spotify_client.search_tracks(query=query, limit=50)
        all_tracks.extend(tracks)

    # Rank and select tracks
    ranked_tracks = ai_generator.rank_tracks(all_tracks, parsed_request)
    selected_tracks = ranked_tracks[:parsed_request['song_count']]

    # Create a new playlist
    playlist_id = spotify_client.create_playlist(
        name=parsed_request['playlist_name'],
        description=parsed_request['description'],
        public=True
    )

    if playlist_id:
        # Add tracks to the playlist
        track_uris = [track['uri'] for track in selected_tracks]
        spotify_client.add_tracks_to_playlist(playlist_id, track_uris)

        # Provide summary and playlist link
        summary = ai_generator.generate_playlist_summary(parsed_request['playlist_name'], selected_tracks)
        playlist_url = spotify_client.get_playlist_url(playlist_id)
        print(summary)
        print(f"✨ Playlist created successfully! Find it here: {playlist_url}")
    else:
        print("Failed to create playlist. Please check your credentials and try again.")


if __name__ == "__main__":
    main()
