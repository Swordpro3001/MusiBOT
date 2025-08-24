#!/usr/bin/env python3
"""
Test der Playlist-Verarbeitung
"""
import sys
import os

# Füge den aktuellen Pfad zum Python-Pfad hinzu
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_playlist_processing():
    """Test der Playlist-Verarbeitung"""
    try:
        from music.getter import MusicGetter
        
        print("✅ MusicGetter erfolgreich importiert")
        
        getter = MusicGetter()
        print("✅ MusicGetter-Instanz erstellt")
        
        # Test der Playlist-Verarbeitung mit einer einfachen URL
        test_url = "https://www.youtube.com/playlist?list=PLrAXtmRdnEQy6nuLMHjM4O3uJc5WJGeqE"
        
        try:
            print(f"Testing playlist: {test_url}")
            
            # Test der synchronen Playlist-Verarbeitung
            songs = getter.fetch_playlist_from_url(test_url, max_songs=5)
            print(f"✅ Playlist erfolgreich verarbeitet: {len(songs)} Songs gefunden")
            
            for i, song in enumerate(songs[:3]):  # Zeige nur die ersten 3 Songs
                print(f"   {i+1}. {song.name} - {song.artist}")
                
        except Exception as e:
            print(f"❌ Playlist-Verarbeitung fehlgeschlagen: {e}")
            import traceback
            traceback.print_exc()
        
    except Exception as e:
        print(f"❌ Fehler: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🧪 Starte Playlist-Test...")
    test_playlist_processing()
    print("\n✅ Test abgeschlossen!")
