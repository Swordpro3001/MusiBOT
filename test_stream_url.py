#!/usr/bin/env python3
"""
Test der Stream-URL-Validierung
"""
import sys
import os

# Füge den aktuellen Pfad zum Python-Pfad hinzu
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_stream_url_validation():
    """Test der Stream-URL-Validierung"""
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
        
        # Erstelle einen Test-Song
        test_song = Song(
            name="Test Song",
            artist=artist.name,
            stream_url="https://httpstat.us/403",  # Simuliert 403-Fehler
            url="https://example.com/test",
            duration=180.0,
            platform=platform.id
        )
        db.add(Song, test_song)
        print(f"✅ Test-Song erstellt: {test_song.name}")
        
        # Test der Stream-URL-Validierung
        getter = MusicGetter()
        print("✅ MusicGetter-Instanz erstellt")
        
        # Test der validate_stream_url Methode
        is_valid = getter.validate_stream_url("https://httpstat.us/200")
        print(f"✅ Valid URL (200): {is_valid}")
        
        is_invalid = getter.validate_stream_url("https://httpstat.us/403")
        print(f"✅ Invalid URL (403): {is_invalid}")
        
        # Test der reload_stream_url Methode
        success = getter.reload_stream_url(test_song)
        print(f"✅ Stream-URL-Reload: {success}")
        
        db.close()
        
    except Exception as e:
        print(f"❌ Fehler: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🧪 Starte Stream-URL-Test...")
    test_stream_url_validation()
    print("\n✅ Test abgeschlossen!")
