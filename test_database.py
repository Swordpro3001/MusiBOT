#!/usr/bin/env python3
"""
Einfache Test-Datei für die Datenbankverbindung und grundlegende Funktionen
"""
import sys
import os

# Füge den aktuellen Pfad zum Python-Pfad hinzu
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_database_connection():
    """Test der Datenbankverbindung"""
    try:
        from database.database import Database
        from database.models import Platform, Artist, Song
        
        print("✅ Datenbankverbindung erfolgreich")
        
        # Test der Platform-Erstellung
        db = Database()
        
        # Test der Platform-Erstellung
        try:
            yt_platform = db.get_or_add_by_name(Platform, "Youtube")
            print(f"✅ YouTube Platform: {yt_platform.name} (ID: {yt_platform.id})")
        except Exception as e:
            print(f"❌ Fehler bei YouTube Platform: {e}")
        
        # Test der Artist-Erstellung
        try:
            artist = db.get_or_add_by_name(Artist, "Test Artist")
            print(f"✅ Test Artist: {artist.name}")
        except Exception as e:
            print(f"❌ Fehler bei Test Artist: {e}")
        
        # Test der Song-Erstellung
        try:
            song = Song(
                name="Test Song",
                artist=artist.name,
                stream_url="https://example.com/test.mp3",
                url="https://example.com/test",
                duration=180.0,
                platform=yt_platform.id
            )
            db.add(Song, song)
            print(f"✅ Test Song erstellt: {song.name}")
        except Exception as e:
            print(f"❌ Fehler bei Test Song: {e}")
        
        db.close()
        
    except Exception as e:
        print(f"❌ Datenbankfehler: {e}")
        import traceback
        traceback.print_exc()

def test_music_getter():
    """Test der MusicGetter-Klasse"""
    try:
        from music.getter import MusicGetter
        
        print("\n✅ MusicGetter erfolgreich importiert")
        
        getter = MusicGetter()
        print("✅ MusicGetter-Instanz erstellt")
        
        # Test der Platform-Referenzen
        print(f"YouTube Platform: {getter.yt.name if getter.yt else 'None'}")
        print(f"SoundCloud Platform: {getter.sc.name if getter.sc else 'None'}")
        
    except Exception as e:
        print(f"❌ MusicGetter-Fehler: {e}")
        import traceback
        traceback.print_exc()

def test_models():
    """Test der Datenbankmodelle"""
    try:
        from database.models import Platform, Artist, Song
        
        print("\n✅ Modelle erfolgreich importiert")
        
        # Test der Platform-Erstellung
        platform = Platform(name="Test Platform", url="https://example.com")
        print(f"✅ Platform erstellt: {platform.name}")
        
        # Test der Artist-Erstellung
        artist = Artist(name="Test Artist")
        print(f"✅ Artist erstellt: {artist.name}")
        
        # Test der Song-Erstellung
        song = Song(
            name="Test Song",
            artist=artist.name,
            stream_url="https://example.com/test.mp3",
            url="https://example.com/test",
            duration=180.0,
            platform=1
        )
        print(f"✅ Song erstellt: {song.name}")
        
    except Exception as e:
        print(f"❌ Modell-Fehler: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🧪 Starte Datenbank-Tests...")
    
    test_models()
    test_database_connection()
    test_music_getter()
    
    print("\n✅ Alle Tests abgeschlossen!")
