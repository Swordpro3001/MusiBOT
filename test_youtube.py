#!/usr/bin/env python3
"""
Test der YouTube-Integration
"""
import sys
import os

# Füge den aktuellen Pfad zum Python-Pfad hinzu
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_youtube_fetch():
    """Test der YouTube-Suche"""
    try:
        from music.getter import MusicGetter
        
        print("✅ MusicGetter erfolgreich importiert")
        
        getter = MusicGetter()
        print("✅ MusicGetter-Instanz erstellt")
        
        # Test der YouTube-Suche
        try:
            song = getter.fetch_from_yt("test song")
            print(f"✅ YouTube-Suche erfolgreich: {song.name}")
            print(f"   Artist: {song.artist}")
            print(f"   Platform: {song.platform}")
            print(f"   URL: {song.url}")
        except Exception as e:
            print(f"❌ YouTube-Suche fehlgeschlagen: {e}")
            import traceback
            traceback.print_exc()
        
    except Exception as e:
        print(f"❌ Fehler: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🧪 Starte YouTube-Test...")
    test_youtube_fetch()
    print("\n✅ Test abgeschlossen!")
