#!/usr/bin/env python3
"""
Test der YouTube-Suche mit einem spezifischen Song-Namen
"""
import sys
import os

# Füge den aktuellen Pfad zum Python-Pfad hinzu
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_specific_song():
    """Test der YouTube-Suche mit einem spezifischen Song-Namen"""
    try:
        from music.getter import MusicGetter
        
        print("✅ MusicGetter erfolgreich importiert")
        
        getter = MusicGetter()
        print("✅ MusicGetter-Instanz erstellt")
        
        # Test der YouTube-Suche mit dem Song-Namen aus den Fehlermeldungen
        test_songs = [
            "durchgehend online",
            "lamourtejour",
            "ichundmeinholz"
        ]
        
        for song_name in test_songs:
            try:
                print(f"\nTesting: {song_name}")
                song = getter.fetch_from_yt(song_name)
                print(f"✅ Erfolgreich: {song.name}")
                print(f"   Artist: {song.artist}")
                print(f"   Platform: {song.platform}")
                print(f"   URL: {song.url}")
                print(f"   Duration: {song.duration}")
                
            except Exception as e:
                print(f"❌ Fehlgeschlagen: {e}")
                import traceback
                traceback.print_exc()
        
    except Exception as e:
        print(f"❌ Fehler: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🧪 Starte spezifischer Song-Test...")
    test_specific_song()
    print("\n✅ Test abgeschlossen!")
