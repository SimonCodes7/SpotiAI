from openai import OpenAI
import os
import json
import re
from typing import Dict, List, Tuple, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class AIPlaylistGenerator:
    def __init__(self):
        """Initialize OpenAI client"""
        self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    def parse_request(self, user_request: str) -> Dict:
        """Parse user request using AI to extract playlist parameters"""
        system_prompt = """You are a playlist generator assistant. Parse the user's request and extract:
1. Playlist name (creative and relevant)
2. Description (brief, engaging description)
3. Number of songs (default to 20 if not specified)
4. Specific artist (if mentioned)
5. Genre/mood/theme
6. Any other specific requirements

Respond with a JSON object containing these fields:
{
    "playlist_name": "string",
    "description": "string", 
    "song_count": number,
    "artist": "string or null",
    "genre_mood": "string",
    "search_terms": ["array of search terms for finding songs"],
    "requirements": "any special requirements"
}

Examples:
- "Create a chill playlist" → {"playlist_name": "Chill Vibes", "description": "Relaxing songs for a peaceful mood", "song_count": 20, "artist": null, "genre_mood": "chill", "search_terms": ["chill", "relaxing", "ambient", "mellow"], "requirements": "relaxing and peaceful songs"}
- "Make a 50 song playlist of Taylor Swift" → {"playlist_name": "Taylor Swift Essentials", "description": "The best of Taylor Swift", "song_count": 50, "artist": "Taylor Swift", "genre_mood": "pop", "search_terms": ["Taylor Swift"], "requirements": "Taylor Swift songs only"}
"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_request}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
        except Exception as e:
            print(f"Error parsing request: {e}")
            # Fallback parsing
            return self._fallback_parse(user_request)
    
    def _fallback_parse(self, user_request: str) -> Dict:
        """Fallback parser if AI fails"""
        # Extract number of songs
        song_count = 20
        song_match = re.search(r'(\d+)\s*songs?', user_request, re.IGNORECASE)
        if song_match:
            song_count = int(song_match.group(1))
        
        # Simple keyword detection
        artist = None
        if ' of ' in user_request.lower():
            parts = user_request.lower().split(' of ')
            if len(parts) > 1:
                artist = parts[1].strip()
        
        return {
            "playlist_name": "Custom Playlist",
            "description": f"Generated from: {user_request}",
            "song_count": song_count,
            "artist": artist,
            "genre_mood": "mixed",
            "search_terms": [user_request],
            "requirements": user_request
        }
    
    def generate_search_queries(self, parsed_request: Dict) -> List[str]:
        """Generate diverse search queries for finding songs"""
        queries = []
        
        # If specific artist is mentioned
        if parsed_request.get('artist'):
            queries.append(f"artist:{parsed_request['artist']}")
            return queries
        
        # Generate diverse queries based on search terms
        base_terms = parsed_request.get('search_terms', [])
        genre_mood = parsed_request.get('genre_mood', '')
        
        # Add genre-specific queries
        if genre_mood:
            queries.append(f"genre:{genre_mood}")
            queries.append(f"{genre_mood} music")
        
        # Add search terms
        for term in base_terms:
            queries.append(term)
            queries.append(f"{term} music")
        
        # Add some variety
        if 'chill' in genre_mood.lower():
            queries.extend(['indie', 'acoustic', 'lo-fi', 'ambient'])
        elif 'workout' in genre_mood.lower():
            queries.extend(['energetic', 'upbeat', 'gym', 'motivation'])
        elif 'party' in genre_mood.lower():
            queries.extend(['dance', 'electronic', 'hip hop', 'pop'])
        
        return queries[:10]  # Limit to 10 queries
    
    def rank_tracks(self, tracks: List[Dict], parsed_request: Dict) -> List[Dict]:
        """Rank and filter tracks based on request requirements"""
        if not tracks:
            return []
        
        # Remove duplicates
        unique_tracks = []
        seen_ids = set()
        
        for track in tracks:
            if track['id'] not in seen_ids:
                unique_tracks.append(track)
                seen_ids.add(track['id'])
        
        # Sort by popularity (higher is better)
        unique_tracks.sort(key=lambda x: x.get('popularity', 0), reverse=True)
        
        # If specific artist requested, filter for that artist
        if parsed_request.get('artist'):
            artist_name = parsed_request['artist'].lower()
            unique_tracks = [
                track for track in unique_tracks 
                if artist_name in track['artist'].lower()
            ]
        
        return unique_tracks
    
    def generate_playlist_summary(self, playlist_name: str, tracks: List[Dict]) -> str:
        """Generate a summary of the created playlist"""
        if not tracks:
            return "No tracks found for this request."
        
        artists = [track['artist'] for track in tracks]
        unique_artists = list(set(artists))
        
        summary = f"🎵 Created playlist: '{playlist_name}'\n"
        summary += f"📊 {len(tracks)} tracks added\n"
        summary += f"👥 {len(unique_artists)} unique artists\n"
        
        if len(unique_artists) <= 5:
            summary += f"🎤 Artists: {', '.join(unique_artists)}\n"
        else:
            summary += f"🎤 Top artists: {', '.join(unique_artists[:5])}...\n"
        
        return summary
