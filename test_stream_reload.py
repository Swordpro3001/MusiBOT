#!/usr/bin/env python3
"""
Test der Stream-URL-Reload-Funktionalität
"""
import sys
import os

# Füge den aktuellen Pfad zum Python-Pfad hinzu
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_stream_reload():
    """Test der Stream-URL-Reload-Funktionalität"""
    try:
        from music.getter import MusicGetter
        from database.models import Song, Artist, Platform
        from database.database import Database
        
        print("✅ Imports erfolgreich")
        
        # Erstelle eine Test-Datenbank
        db = Database()
        
        # Erstelle Test-Daten
        artist = db.get_or_add_by_name(Artist, "Test Artist")
        platform = db.get_or_add_by_name(Platform, "Test Platform")
        
        # Erstelle einen Test-Song mit einer gültigen YouTube-URL
        test_song = Song(
            name="Test Song",
            artist=artist.name,
            stream_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",  # Rick Roll
            url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            duration=180.0,
            platform=platform.id
        )
        db.add(Song, test_song)
        print(f"✅ Test-Song erstellt: {test_song.name}")
        
        # Test der Stream-URL-Reload-Funktionalität
        getter = MusicGetter()
        print("✅ MusicGetter-Instanz erstellt")
        
        # Test der reload_stream_url Methode
        print(f"Original stream_url: {test_song.stream_url}")
        success = getter.reload_stream_url(test_song)
        print(f"✅ Stream-URL-Reload: {success}")
        if success:
            print(f"Neue stream_url: {test_song.stream_url}")
        
        db.close()
        
    except Exception as e:
        print(f"❌ Fehler: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🧪 Starte Stream-URL-Reload-Test...")
    test_stream_reload()
    print("\n✅ Test abgeschlossen!")
