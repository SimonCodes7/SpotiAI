import spotipy
from spotipy.oauth2 import SpotifyOAuth
import os
from typing import List, Dict, Optional
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class SpotifyClient:
    def __init__(self):
        """Initialize Spotify client with OAuth"""
        self.scope = "playlist-modify-public playlist-modify-private user-library-read"
        self.sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
            client_id=os.getenv('SPOTIFY_CLIENT_ID'),
            client_secret=os.getenv('SPOTIFY_CLIENT_SECRET'),
            redirect_uri=os.getenv('SPOTIFY_REDIRECT_URI'),
            scope=self.scope
        ))
        self.user_id = self.sp.current_user()['id']
    
    def search_tracks(self, query: str, limit: int = 50) -> List[Dict]:
        """Search for tracks on Spotify"""
        try:
            results = self.sp.search(q=query, type='track', limit=limit)
            tracks = []
            
            for track in results['tracks']['items']:
                track_info = {
                    'id': track['id'],
                    'name': track['name'],
                    'artist': ', '.join([artist['name'] for artist in track['artists']]),
                    'album': track['album']['name'],
                    'uri': track['uri'],
                    'popularity': track['popularity'],
                    'preview_url': track['preview_url']
                }
                tracks.append(track_info)
            
            return tracks
        except Exception as e:
            print(f"Error searching tracks: {e}")
            return []
    
    def search_artist_tracks(self, artist_name: str, limit: int = 50) -> List[Dict]:
        """Search for tracks by a specific artist"""
        try:
            # First, search for the artist
            artist_results = self.sp.search(q=f"artist:{artist_name}", type='artist', limit=1)
            if not artist_results['artists']['items']:
                print(f"Artist '{artist_name}' not found")
                return []
            
            artist_id = artist_results['artists']['items'][0]['id']
            
            # Get artist's top tracks
            top_tracks = self.sp.artist_top_tracks(artist_id)['tracks']
            
            # Get artist's albums and their tracks
            albums = self.sp.artist_albums(artist_id, album_type='album,single', limit=20)
            
            all_tracks = []
            
            # Add top tracks first
            for track in top_tracks:
                track_info = {
                    'id': track['id'],
                    'name': track['name'],
                    'artist': ', '.join([artist['name'] for artist in track['artists']]),
                    'album': track['album']['name'],
                    'uri': track['uri'],
                    'popularity': track['popularity'],
                    'preview_url': track['preview_url']
                }
                all_tracks.append(track_info)
            
            # Add album tracks
            for album in albums['items']:
                album_tracks = self.sp.album_tracks(album['id'])
                for track in album_tracks['items']:
                    if len(all_tracks) >= limit:
                        break
                    
                    # Avoid duplicates
                    if track['id'] not in [t['id'] for t in all_tracks]:
                        track_info = {
                            'id': track['id'],
                            'name': track['name'],
                            'artist': ', '.join([artist['name'] for artist in track['artists']]),
                            'album': album['name'],
                            'uri': track['uri'],
                            'popularity': 0,  # Album tracks don't have popularity in this endpoint
                            'preview_url': track['preview_url']
                        }
                        all_tracks.append(track_info)
            
            return all_tracks[:limit]
        except Exception as e:
            print(f"Error searching artist tracks: {e}")
            return []
    
    def get_user_saved_tracks(self, limit: int = 50) -> List[Dict]:
        """Get user's saved tracks"""
        try:
            results = self.sp.current_user_saved_tracks(limit=limit)
            tracks = []
            
            for item in results['items']:
                track = item['track']
                track_info = {
                    'id': track['id'],
                    'name': track['name'],
                    'artist': ', '.join([artist['name'] for artist in track['artists']]),
                    'album': track['album']['name'],
                    'uri': track['uri'],
                    'popularity': track['popularity'],
                    'preview_url': track['preview_url']
                }
                tracks.append(track_info)
            
            return tracks
        except Exception as e:
            print(f"Error getting saved tracks: {e}")
            return []
    
    def create_playlist(self, name: str, description: str = "", public: bool = True) -> Optional[str]:
        """Create a new playlist"""
        try:
            playlist = self.sp.user_playlist_create(
                user=self.user_id,
                name=name,
                public=public,
                description=description
            )
            return playlist['id']
        except Exception as e:
            print(f"Error creating playlist: {e}")
            return None
    
    def add_tracks_to_playlist(self, playlist_id: str, track_uris: List[str]) -> bool:
        """Add tracks to a playlist"""
        try:
            # Spotify API limits to 100 tracks per request
            for i in range(0, len(track_uris), 100):
                batch = track_uris[i:i+100]
                self.sp.playlist_add_items(playlist_id, batch)
            return True
        except Exception as e:
            print(f"Error adding tracks to playlist: {e}")
            return False
    
    def get_playlist_url(self, playlist_id: str) -> str:
        """Get playlist URL"""
        return f"https://open.spotify.com/playlist/{playlist_id}"
