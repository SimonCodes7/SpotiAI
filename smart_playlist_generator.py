import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from spotify_client import SpotifyClient
from ai_generator import AIPlaylistGenerator
import threading
import json
import re
from typing import Dict, List, Tuple
import time


class IntelligentPlaylistGenerator(AIPlaylistGenerator):
    def __init__(self):
        super().__init__()
        
        # Music knowledge base for cultural references and corrections
        self.artist_aliases = {
            # Common misspellings and aliases
            "mf doom": ["MF DOOM", "DOOM", "Metal Fingers", "Viktor Vaughn", "King Geedorah", "Madvillain"],
            "doom": ["MF DOOM", "DOOM"],
            "taylor swift": ["Taylor Swift"],
            "drake": ["Drake", "Aubrey Graham"],
            "kendrick": ["Kendrick Lamar", "K-Dot"],
            "kanye": ["Kanye West", "Ye"],
            "jay z": ["Jay-Z", "JAY-Z", "Hov"],
            "biggie": ["The Notorious B.I.G.", "Biggie Smalls"],
            "tupac": ["2Pac", "Tupac Shakur"],
            "eminem": ["Eminem", "Slim Shady", "Marshall Mathers"],
            "nas": ["Nas", "Nasir"],
            "j cole": ["J. Cole", "J Cole"],
            "travis scott": ["Travis Scott"],
            "lil wayne": ["Lil Wayne", "Weezy"],
            "post malone": ["Post Malone"],
            "the beatles": ["The Beatles", "Beatles"],
            "led zeppelin": ["Led Zeppelin"],
            "pink floyd": ["Pink Floyd"],
            "queen": ["Queen"],
            "metallica": ["Metallica"],
            "nirvana": ["Nirvana"],
            "radiohead": ["Radiohead"],
            "red hot chili peppers": ["Red Hot Chili Peppers", "RHCP"]
        }
        
        # Genre/style mappings
        self.cultural_references = {
            "new york rap": "East Coast hip-hop from NYC artists like Nas, Jay-Z, Biggie, A$AP Rocky",
            "west coast rap": "West Coast hip-hop from California artists like Kendrick Lamar, Dr. Dre, Snoop Dogg, Tupac",
            "atlanta rap": "Atlanta hip-hop from artists like OutKast, Future, Migos, 21 Savage",
            "chicago rap": "Chicago hip-hop from artists like Kanye West, Chance the Rapper, Chief Keef",
            "boom bap": "Classic hip-hop style from artists like Nas, Gang Starr, A Tribe Called Quest",
            "conscious rap": "Socially aware hip-hop from artists like Kendrick Lamar, J. Cole, Common",
            "trap": "Trap music from artists like Future, Travis Scott, Migos, 21 Savage",
            "old school rap": "Classic rap from artists like Grandmaster Flash, Run-DMC, LL Cool J",
            "underground rap": "Independent hip-hop from artists like MF DOOM, Aesop Rock, Danny Brown",
            "90s hip hop": "90s rap from artists like Nas, Biggie, Tupac, Wu-Tang Clan, A Tribe Called Quest",
            "2000s rap": "2000s hip-hop from artists like 50 Cent, Eminem, Kanye West, Lil Wayne",
            "emo rap": "Emotional rap from artists like Juice WRLD, Lil Peep, XXXTentacion",
            "melodic rap": "Melodic hip-hop from artists like Travis Scott, Lil Baby, Roddy Ricch",
            "drill": "Drill music from artists like Chief Keef, King Von, Pop Smoke"
        }
    
    def stage1_deep_understanding(self, user_request: str) -> Dict:
        """Stage 1: Deeply understand user intent, handle misspellings and cultural references"""
        
        # Use AI for complex understanding
        system_prompt = f"""You are a music expert AI. Analyze this playlist request deeply:

TASK: Understand the user's intent, correct misspellings, interpret cultural references.

KNOWLEDGE BASE:
- Artist aliases: {json.dumps(self.artist_aliases)}
- Cultural references: {json.dumps(self.cultural_references)}

USER REQUEST: "{user_request}"

Analyze and return JSON:
{{
    "interpreted_request": "Clear interpretation of what user wants",
    "song_count": number (10-60, default 25),
    "primary_artists": ["list of main artists mentioned"],
    "genres_styles": ["list of genres/styles identified"],
    "era_decade": "time period if mentioned (e.g., '90s', '2000s')",
    "mood_energy": "mood/energy level (chill, energetic, sad, party, etc.)",
    "cultural_context": "any cultural/regional context identified",
    "corrections_made": ["any spelling corrections or alias resolutions"],
    "specific_songs": ["any specific songs mentioned"],
    "playlist_type": "artist_focused|genre_focused|mood_focused|era_focused|mixed"
}}

EXAMPLES:
"50 mf doom songs" → {{"interpreted_request": "50 songs from MF DOOM and his aliases", "song_count": 50, "primary_artists": ["MF DOOM"], "corrections_made": ["mf doom → MF DOOM"], "playlist_type": "artist_focused"}}

"new york style rap 90s" → {{"interpreted_request": "90s East Coast hip-hop from New York", "genres_styles": ["East Coast hip-hop"], "era_decade": "90s", "cultural_context": "New York hip-hop scene", "playlist_type": "genre_focused"}}
"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_request}
                ],
                temperature=0.1,
                max_tokens=400
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
            
        except Exception as e:
            print(f"AI understanding failed: {e}")
            return self._fallback_understanding(user_request)
    
    def _fallback_understanding(self, user_request: str) -> Dict:
        """Fallback understanding without AI"""
        song_count = 25
        song_match = re.search(r'(\d+)\s*songs?', user_request, re.IGNORECASE)
        if song_match:
            song_count = max(10, min(int(song_match.group(1)), 60))
        
        # Simple artist detection
        artists = []
        for alias, full_names in self.artist_aliases.items():
            if alias.lower() in user_request.lower():
                artists.extend(full_names[:1])  # Take primary name
        
        return {
            "interpreted_request": f"Playlist based on: {user_request}",
            "song_count": song_count,
            "primary_artists": list(set(artists)),
            "genres_styles": [],
            "era_decade": "",
            "mood_energy": "mixed",
            "cultural_context": "",
            "corrections_made": [],
            "specific_songs": [],
            "playlist_type": "artist_focused" if artists else "mixed"
        }
    
    def stage2_generate_song_list(self, understanding: Dict) -> List[Dict]:
        """Stage 2: Generate specific song list before touching Spotify"""
        
        system_prompt = f"""You are a music expert. Based on this understanding, generate a specific list of songs.

UNDERSTANDING: {json.dumps(understanding, indent=2)}

TASK: Create a list of {understanding['song_count']} specific songs that match this request perfectly.

RULES:
1. Include artist name and song title for each
2. Prioritize popular/well-known tracks
3. Ensure diversity (different albums/eras when possible)
4. For artist-focused requests, focus on that artist's best songs
5. For genre/style requests, pick representative artists and their hits
6. Consider the era/decade if specified

Return JSON array of songs:
[
    {{"artist": "Artist Name", "song": "Song Title", "reason": "why this song fits"}},
    ...
]

EXAMPLES:
For "50 MF DOOM songs":
[
    {{"artist": "MF DOOM", "song": "Rhymes Like Dimes", "reason": "Classic DOOM track"}},
    {{"artist": "Madvillain", "song": "All Caps", "reason": "Popular collaboration"}},
    {{"artist": "MF DOOM", "song": "Accordion", "reason": "Fan favorite"}},
    ...
]

For "90s New York rap":
[
    {{"artist": "Nas", "song": "N.Y. State of Mind", "reason": "Iconic 90s NYC track"}},
    {{"artist": "The Notorious B.I.G.", "song": "Juicy", "reason": "Classic Biggie hit"}},
    ...
]
"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "system", "content": system_prompt}],
                temperature=0.3,
                max_tokens=2000
            )
            
            songs = json.loads(response.choices[0].message.content)
            return songs
            
        except Exception as e:
            print(f"Song list generation failed: {e}")
            return self._fallback_song_list(understanding)
    
    def _fallback_song_list(self, understanding: Dict) -> List[Dict]:
        """Generate basic song list without AI"""
        songs = []
        count = understanding['song_count']
        
        if understanding['primary_artists']:
            # Artist-focused fallback
            for artist in understanding['primary_artists']:
                # Add some common hits for major artists
                if 'MF DOOM' in artist or 'DOOM' in artist:
                    popular_songs = ['All Caps', 'Rhymes Like Dimes', 'Accordion', 'Figaro', 'Meat Grinder']
                    for song in popular_songs[:min(5, count)]:
                        songs.append({"artist": "MF DOOM", "song": song, "reason": "Popular track"})
                elif 'Taylor Swift' in artist:
                    popular_songs = ['Shake It Off', 'Blank Space', 'Anti-Hero', 'Love Story', 'You Belong With Me']
                    for song in popular_songs[:min(5, count)]:
                        songs.append({"artist": "Taylor Swift", "song": song, "reason": "Popular track"})
                # Add more artists as needed
                
                if len(songs) >= count:
                    break
        
        # Fill remaining slots with generic entries
        while len(songs) < count:
            songs.append({
                "artist": understanding['primary_artists'][0] if understanding['primary_artists'] else "Various",
                "song": f"Track {len(songs) + 1}",
                "reason": "Filler track"
            })
        
        return songs[:count]


class SmartPlaylistApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🧠 Intelligent Spotify Playlist Generator")
        self.root.geometry("550x650")
        self.root.resizable(False, False)
        
        # Initialize components
        self.spotify_client = None
        self.ai_generator = IntelligentPlaylistGenerator()
        
        self.setup_ui()
        self.authenticate_spotify()
    
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title = ttk.Label(main_frame, text="🧠 Intelligent Spotify Playlist Generator", 
                         font=("Arial", 14, "bold"))
        title.pack(pady=(0, 10))
        
        # Subtitle
        subtitle = ttk.Label(main_frame, text="Deep understanding → Song planning → Spotify search", 
                            font=("Arial", 9), foreground="gray")
        subtitle.pack(pady=(0, 15))
        
        # Input section
        ttk.Label(main_frame, text="Describe your playlist (be creative!):", 
                 font=("Arial", 10, "bold")).pack(anchor='w')
        
        self.request_entry = tk.Text(main_frame, height=3, width=60, 
                                    wrap=tk.WORD, font=("Arial", 10))
        self.request_entry.pack(fill=tk.X, pady=(5, 8))
        
        # Examples
        examples = '''Examples:
• "50 mf doom tracks from his different aliases"
• "90s new york boom bap hip hop classics"  
• "sad taylor swift songs for late night vibes"
• "atlanta trap bangers from the 2010s"'''
        ttk.Label(main_frame, text=examples, font=("Arial", 8), 
                 foreground="blue").pack(anchor='w', pady=(0, 15))
        
        # Generate button and progress
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.generate_btn = ttk.Button(button_frame, text="🧠 Generate Intelligent Playlist", 
                                      command=self.start_generation)
        self.generate_btn.pack(side=tk.LEFT)
        
        self.progress = ttk.Progressbar(button_frame, mode='indeterminate', length=180)
        self.progress.pack(side=tk.RIGHT, padx=(10, 0))
        
        # Status output
        ttk.Label(main_frame, text="Process:", font=("Arial", 10, "bold")).pack(anchor='w')
        
        self.output_text = scrolledtext.ScrolledText(main_frame, height=15, width=65, 
                                                    wrap=tk.WORD, font=("Arial", 9))
        self.output_text.pack(fill=tk.BOTH, expand=True)
    
    def authenticate_spotify(self):
        """Initialize Spotify connection"""
        try:
            self.log("🔐 Connecting to Spotify...")
            self.spotify_client = SpotifyClient()
            self.log("✅ Connected to Spotify!\n")
        except Exception as e:
            self.log(f"❌ Spotify connection failed: {e}")
            self.log("Check your .env file and Spotify app settings.\n")
    
    def start_generation(self):
        """Start the 3-stage generation process"""
        if not self.spotify_client:
            messagebox.showerror("Error", "Spotify connection required!")
            return
        
        request = self.request_entry.get("1.0", tk.END).strip()
        if not request:
            messagebox.showwarning("Warning", "Please describe your playlist!")
            return
        
        self.generate_btn.config(state="disabled")
        self.progress.start()
        
        # Clear previous output
        self.output_text.delete(1.0, tk.END)
        
        # Run in background thread
        thread = threading.Thread(target=self.generate_intelligent_playlist, args=(request,))
        thread.daemon = True
        thread.start()
    
    def generate_intelligent_playlist(self, request):
        """The complete 3-stage intelligent playlist generation"""
        start_time = time.time()
        
        try:
            self.log("=" * 60)
            self.log("🧠 INTELLIGENT PLAYLIST GENERATION")
            self.log("=" * 60)
            self.log(f"📝 Your Request: '{request}'\n")
            
            # STAGE 1: Deep Understanding
            self.log("🔍 STAGE 1: DEEP UNDERSTANDING")
            self.log("Analyzing your request for misspellings, cultural references...")
            
            understanding = self.ai_generator.stage1_deep_understanding(request)
            
            self.log(f"✅ Interpretation: {understanding['interpreted_request']}")
            self.log(f"   📊 Song count: {understanding['song_count']}")
            
            if understanding.get('primary_artists'):
                self.log(f"   🎤 Artists: {', '.join(understanding['primary_artists'])}")
            if understanding.get('genres_styles'):
                self.log(f"   🎵 Genres: {', '.join(understanding['genres_styles'])}")
            if understanding.get('era_decade'):
                self.log(f"   📅 Era: {understanding['era_decade']}")
            if understanding.get('corrections_made'):
                self.log(f"   ✏️  Corrections: {', '.join(understanding['corrections_made'])}")
            
            self.log(f"   🎯 Focus: {understanding['playlist_type']}\n")
            
            # STAGE 2: Generate Song List
            self.log("🎼 STAGE 2: SONG LIST GENERATION")
            self.log("Creating specific song list before searching Spotify...")
            
            target_songs = self.ai_generator.stage2_generate_song_list(understanding)
            
            self.log(f"✅ Generated {len(target_songs)} target songs:")
            # Show first few songs as examples
            for i, song in enumerate(target_songs[:5]):
                self.log(f"   {i+1}. {song['artist']} - {song['song']}")
            if len(target_songs) > 5:
                self.log(f"   ... and {len(target_songs) - 5} more songs\n")
            else:
                self.log("")
            
            # STAGE 3: Spotify Search
            self.log("🔍 STAGE 3: SPOTIFY SEARCH")
            self.log("Searching Spotify for our target songs...")
            
            found_tracks = []
            successful_finds = 0
            
            for i, target_song in enumerate(target_songs):
                # Try multiple search strategies
                track = self.find_song_on_spotify(target_song)
                if track:
                    found_tracks.append(track)
                    successful_finds += 1
                
                # Update progress periodically
                if (i + 1) % 10 == 0:
                    self.log(f"   Searched {i + 1}/{len(target_songs)} songs...")
            
            self.log(f"✅ Found {successful_finds}/{len(target_songs)} songs on Spotify\n")
            
            if not found_tracks:
                self.log("❌ No songs found on Spotify!")
                return
            
            # Create playlist
            self.log("🎼 CREATING SPOTIFY PLAYLIST")
            playlist_name = self.generate_playlist_name(understanding)
            
            playlist_id = self.spotify_client.create_playlist(
                name=playlist_name,
                description=f"Intelligent playlist: {understanding['interpreted_request']}",
                public=True
            )
            
            if playlist_id:
                track_uris = [track['uri'] for track in found_tracks]
                success = self.spotify_client.add_tracks_to_playlist(playlist_id, track_uris)
                
                if success:
                    url = self.spotify_client.get_playlist_url(playlist_id)
                    elapsed = time.time() - start_time
                    
                    self.log("🎉 SUCCESS!")
                    self.log(f"📋 Playlist: '{playlist_name}'")
                    self.log(f"🎵 Songs: {len(found_tracks)}/{understanding['song_count']}")
                    self.log(f"🎯 Match rate: {(successful_finds/len(target_songs)*100):.0f}%")
                    self.log(f"🔗 {url}")
                    self.log(f"⏱️  Generated in {elapsed:.1f}s")
                    self.log("=" * 60)
                else:
                    self.log("❌ Failed to add tracks to playlist")
            else:
                self.log("❌ Failed to create playlist")
                
        except Exception as e:
            self.log(f"❌ Error: {str(e)}")
        finally:
            # Re-enable UI
            self.root.after(0, lambda: [
                self.generate_btn.config(state="normal"),
                self.progress.stop()
            ])
    
    def find_song_on_spotify(self, target_song: Dict) -> Dict:
        """Find a specific song on Spotify using multiple search strategies"""
        artist = target_song['artist']
        song_title = target_song['song']
        
        # Try different search queries in order of specificity
        search_queries = [
            f'artist:"{artist}" track:"{song_title}"',  # Most specific
            f'"{artist}" "{song_title}"',               # Quoted search
            f'{artist} {song_title}',                   # Simple search
            f'{song_title} {artist}',                   # Reversed order
            f'{song_title}'                             # Song title only
        ]
        
        for query in search_queries:
            try:
                tracks = self.spotify_client.search_tracks(query=query, limit=10)
                
                # Look for best match
                for track in tracks:
                    # Check if this is likely our target song
                    if self.is_likely_match(track, artist, song_title):
                        return track
                        
            except Exception:
                continue
        
        return None
    
    def is_likely_match(self, track: Dict, target_artist: str, target_song: str) -> bool:
        """Determine if a Spotify track matches our target song"""
        track_artist = track['artist'].lower()
        track_name = track['name'].lower()
        target_artist_lower = target_artist.lower()
        target_song_lower = target_song.lower()
        
        # Check artist match (handle aliases)
        artist_match = False
        if target_artist_lower in track_artist or track_artist in target_artist_lower:
            artist_match = True
        else:
            # Check for known aliases
            for alias_key, aliases in self.ai_generator.artist_aliases.items():
                if target_artist_lower in [a.lower() for a in aliases]:
                    for alias in aliases:
                        if alias.lower() in track_artist:
                            artist_match = True
                            break
        
        # Check song title match (allow partial matches)
        song_match = (target_song_lower in track_name or 
                     track_name in target_song_lower or
                     self.similar_titles(track_name, target_song_lower))
        
        return artist_match and song_match
    
    def similar_titles(self, title1: str, title2: str) -> bool:
        """Check if two song titles are similar enough"""
        # Remove common words and compare
        common_words = ['the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by']
        
        def clean_title(title):
            words = title.lower().split()
            return ' '.join([w for w in words if w not in common_words])
        
        clean1 = clean_title(title1)
        clean2 = clean_title(title2)
        
        return clean1 in clean2 or clean2 in clean1
    
    def generate_playlist_name(self, understanding: Dict) -> str:
        """Generate a good playlist name based on understanding"""
        if understanding.get('primary_artists') and len(understanding['primary_artists']) == 1:
            artist = understanding['primary_artists'][0]
            if understanding.get('era_decade'):
                return f"{artist} - {understanding['era_decade']} Collection"
            else:
                return f"{artist} Collection"
        elif understanding.get('genres_styles'):
            genre = understanding['genres_styles'][0]
            if understanding.get('era_decade'):
                return f"{understanding['era_decade']} {genre}"
            else:
                return f"{genre} Playlist"
        elif understanding.get('cultural_context'):
            return f"{understanding['cultural_context']} Playlist"
        else:
            return "Custom Intelligent Playlist"
    
    def log(self, message):
        """Add message to output log"""
        self.root.after(0, lambda: [
            self.output_text.insert(tk.END, message + "\n"),
            self.output_text.see(tk.END),
            self.root.update()
        ])


if __name__ == "__main__":
    root = tk.Tk()
    app = SmartPlaylistApp(root)
    root.mainloop()
