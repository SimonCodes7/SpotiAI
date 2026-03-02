import os
import sys
from dotenv import load_dotenv
from colorama import init, Fore, Style
from ai_generator import AIPlaylistGenerator
from spotify_client import SpotifyClient

# Initialize colorama for colored output
init(autoreset=True)

class SpotifyPlaylistChatbot:
    def __init__(self):
        """Initialize the chatbot with AI and Spotify clients"""
        load_dotenv()
        
        # Check if required environment variables are set
        if not self._check_env_vars():
            sys.exit(1)
        
        try:
            self.ai_generator = AIPlaylistGenerator()
            self.spotify_client = SpotifyClient()
            self.session_playlists = []
        except Exception as e:
            print(f"{Fore.RED}Error initializing clients: {e}")
            print(f"{Fore.YELLOW}Please check your API credentials and try again.")
            sys.exit(1)
    
    def _check_env_vars(self) -> bool:
        """Check if all required environment variables are set"""
        required_vars = [
            'SPOTIFY_CLIENT_ID',
            'SPOTIFY_CLIENT_SECRET', 
            'SPOTIFY_REDIRECT_URI',
            'OPENAI_API_KEY'
        ]
        
        missing_vars = []
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            print(f"{Fore.RED}Missing required environment variables:")
            for var in missing_vars:
                print(f"{Fore.RED}  - {var}")
            print(f"{Fore.YELLOW}Please create a .env file with these variables.")
            print(f"{Fore.YELLOW}See .env.example for reference.")
            return False
        
        return True
    
    def display_welcome(self):
        """Display welcome message"""
        print(f"{Fore.CYAN}{'='*60}")
        print(f"{Fore.CYAN}🎵 Welcome to the Spotify Playlist Generator Chatbot! 🎵")
        print(f"{Fore.CYAN}{'='*60}")
        print(f"{Fore.WHITE}I can help you create custom playlists based on your requests!")
        print(f"{Fore.WHITE}Examples:")
        print(f"{Fore.GREEN}  • 'Create a chill playlist with 25 songs'")
        print(f"{Fore.GREEN}  • 'Make a 50 song playlist of Taylor Swift'")
        print(f"{Fore.GREEN}  • 'Generate a workout playlist with high energy songs'")
        print(f"{Fore.GREEN}  • 'Create a jazz playlist for studying'")
        print(f"{Fore.WHITE}Type 'quit' or 'exit' to end the session.")
        print(f"{Fore.CYAN}{'='*60}")
    
    def display_thinking(self):
        """Display thinking animation"""
        print(f"{Fore.YELLOW}🤔 Thinking...")
    
    def display_searching(self):
        """Display searching animation"""
        print(f"{Fore.BLUE}🔍 Searching Spotify for tracks...")
    
    def display_creating(self):
        """Display creating animation"""
        print(f"{Fore.GREEN}📝 Creating your playlist...")
    
    def process_request(self, user_request: str) -> bool:
        """Process a user request and create a playlist"""
        try:
            # Parse the request
            self.display_thinking()
            parsed_request = self.ai_generator.parse_request(user_request)
            
            print(f"{Fore.MAGENTA}✨ Parsed your request:")
            print(f"{Fore.WHITE}  📋 Playlist: {parsed_request['playlist_name']}")
            print(f"{Fore.WHITE}  📝 Description: {parsed_request['description']}")
            print(f"{Fore.WHITE}  🎵 Songs: {parsed_request['song_count']}")
            if parsed_request.get('artist'):
                print(f"{Fore.WHITE}  🎤 Artist: {parsed_request['artist']}")
            print(f"{Fore.WHITE}  🎨 Mood/Genre: {parsed_request['genre_mood']}")
            print()
            
            # Generate search queries
            search_queries = self.ai_generator.generate_search_queries(parsed_request)
            
            # Search for tracks
            self.display_searching()
            all_tracks = []
            
            # Handle artist-specific requests
            if parsed_request.get('artist'):
                artist_tracks = self.spotify_client.search_artist_tracks(
                    parsed_request['artist'], 
                    limit=parsed_request['song_count'] * 2
                )
                all_tracks.extend(artist_tracks)
            
            # Search with generated queries
            for query in search_queries:
                tracks = self.spotify_client.search_tracks(query=query, limit=30)
                all_tracks.extend(tracks)
            
            # Also include some user's saved tracks for variety
            if not parsed_request.get('artist'):
                saved_tracks = self.spotify_client.get_user_saved_tracks(limit=20)
                all_tracks.extend(saved_tracks)
            
            # Rank and select tracks
            ranked_tracks = self.ai_generator.rank_tracks(all_tracks, parsed_request)
            selected_tracks = ranked_tracks[:parsed_request['song_count']]
            
            if not selected_tracks:
                print(f"{Fore.RED}❌ No tracks found matching your request. Try a different query.")
                return False
            
            # Create playlist
            self.display_creating()
            playlist_id = self.spotify_client.create_playlist(
                name=parsed_request['playlist_name'],
                description=parsed_request['description'],
                public=True
            )
            
            if not playlist_id:
                print(f"{Fore.RED}❌ Failed to create playlist. Please check your Spotify credentials.")
                return False
            
            # Add tracks to playlist
            track_uris = [track['uri'] for track in selected_tracks]
            success = self.spotify_client.add_tracks_to_playlist(playlist_id, track_uris)
            
            if success:
                # Generate and display summary
                summary = self.ai_generator.generate_playlist_summary(
                    parsed_request['playlist_name'], 
                    selected_tracks
                )
                playlist_url = self.spotify_client.get_playlist_url(playlist_id)
                
                print(f"{Fore.GREEN}✅ Success!")
                print(f"{Fore.WHITE}{summary}")
                print(f"{Fore.CYAN}🔗 Playlist URL: {playlist_url}")
                
                # Store in session for reference
                self.session_playlists.append({
                    'name': parsed_request['playlist_name'],
                    'url': playlist_url,
                    'tracks': len(selected_tracks)
                })
                
                return True
            else:
                print(f"{Fore.RED}❌ Failed to add tracks to playlist.")
                return False
                
        except Exception as e:
            print(f"{Fore.RED}❌ Error processing request: {e}")
            return False
    
    def display_session_summary(self):
        """Display summary of playlists created in this session"""
        if self.session_playlists:
            print(f"{Fore.CYAN}📊 Session Summary:")
            print(f"{Fore.WHITE}Created {len(self.session_playlists)} playlist(s):")
            for i, playlist in enumerate(self.session_playlists, 1):
                print(f"{Fore.GREEN}  {i}. {playlist['name']} ({playlist['tracks']} tracks)")
                print(f"{Fore.BLUE}     {playlist['url']}")
        else:
            print(f"{Fore.YELLOW}No playlists created in this session.")
    
    def run(self):
        """Main chatbot loop"""
        self.display_welcome()
        
        while True:
            try:
                print(f"{Fore.CYAN}💬 ", end="")
                user_input = input().strip()
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print(f"{Fore.YELLOW}👋 Thanks for using the Spotify Playlist Generator!")
                    self.display_session_summary()
                    break
                
                if not user_input:
                    print(f"{Fore.YELLOW}Please enter a playlist request or 'quit' to exit.")
                    continue
                
                print()  # Add some spacing
                success = self.process_request(user_input)
                
                if success:
                    print(f"{Fore.GREEN}✨ Ready for your next request!")
                else:
                    print(f"{Fore.YELLOW}💡 Try rephrasing your request or being more specific.")
                
                print()  # Add spacing between requests
                
            except KeyboardInterrupt:
                print(f"\\n{Fore.YELLOW}👋 Goodbye!")
                self.display_session_summary()
                break
            except Exception as e:
                print(f"{Fore.RED}❌ Unexpected error: {e}")
                print(f"{Fore.YELLOW}Please try again or restart the chatbot.")


def main():
    """Main function"""
    chatbot = SpotifyPlaylistChatbot()
    chatbot.run()


if __name__ == "__main__":
    main()
