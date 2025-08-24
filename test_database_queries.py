#!/usr/bin/env python3
"""
Test der Datenbankabfragen
"""
import sys
import os

# Füge den aktuellen Pfad zum Python-Pfad hinzu
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_database_queries():
    """Test der Datenbankabfragen"""
    try:
        from database.database import Database
        from database.models import Song, Artist, Platform
        
        print("✅ Imports erfolgreich")
        
        # Erstelle eine Test-Datenbank
        db = Database()
        
        # Test der Datenbankabfragen
        print("\n--- Test der Datenbankabfragen ---")
        
        # Test der Song-Suche nach Namen
        try:
            songs = db.get_by_name(Song, "durchgehend online")
            if songs:
                print(f"✅ Song gefunden: {songs.name}")
                print(f"   Artist: {songs.artist}")
                print(f"   Platform: {songs.platform}")
                print(f"   URL: {songs.url}")
                print(f"   Duration: {songs.duration}")
            else:
                print("❌ Song nicht gefunden")
        except Exception as e:
            print(f"❌ Fehler bei Song-Suche: {e}")
        
        # Test der Artist-Suche nach Namen
        try:
            artists = db.get_by_name(Artist, "DieLochis")
            if artists:
                print(f"✅ Artist gefunden: {artists.name}")
            else:
                print("❌ Artist nicht gefunden")
        except Exception as e:
            print(f"❌ Fehler bei Artist-Suche: {e}")
        
        # Test der Platform-Suche nach Namen
        try:
            platforms = db.get_by_name(Platform, "Youtube")
            if platforms:
                print(f"✅ Platform gefunden: {platforms.name} (ID: {platforms.id})")
            else:
                print("❌ Platform nicht gefunden")
        except Exception as e:
            print(f"❌ Fehler bei Platform-Suche: {e}")
        
        # Test der URL-Suche
        try:
            songs_by_url = db.get_by_url(Song, "https://www.youtube.com/watch?v=vK2iIjHze2A")
            if songs_by_url:
                print(f"✅ Song nach URL gefunden: {songs_by_url.name}")
            else:
                print("❌ Song nach URL nicht gefunden")
        except Exception as e:
            print(f"❌ Fehler bei URL-Suche: {e}")
        
        db.close()
        
    except Exception as e:
        print(f"❌ Fehler: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🧪 Starte Datenbankabfrage-Test...")
    test_database_queries()
    print("\n✅ Test abgeschlossen!")
