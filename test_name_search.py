#!/usr/bin/env python3
"""
Test der Datenbankabfragen nach Namen
"""
import sys
import os

# Füge den aktuellen Pfad zum Python-Pfad hinzu
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_name_search():
    """Test der Datenbankabfragen nach Namen"""
    try:
        from database.database import Database
        from database.models import Song, Artist, Platform
        
        print("✅ Imports erfolgreich")
        
        # Erstelle eine Test-Datenbank
        db = Database()
        
        # Test der Datenbankabfragen nach Namen
        print("\n--- Test der Datenbankabfragen nach Namen ---")
        
        # Test der Song-Suche nach Namen
        try:
            print("Suche nach Song: 'durchgehend online'")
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
            import traceback
            traceback.print_exc()
        
        # Test der Artist-Suche nach Namen
        try:
            print("\nSuche nach Artist: 'DieLochis'")
            artists = db.get_by_name(Artist, "DieLochis")
            if artists:
                print(f"✅ Artist gefunden: {artists.name}")
            else:
                print("❌ Artist nicht gefunden")
        except Exception as e:
            print(f"❌ Fehler bei Artist-Suche: {e}")
            import traceback
            traceback.print_exc()
        
        # Test der Platform-Suche nach Namen
        try:
            print("\nSuche nach Platform: 'Youtube'")
            platforms = db.get_by_name(Platform, "Youtube")
            if platforms:
                print(f"✅ Platform gefunden: {platforms.name} (ID: {platforms.id})")
            else:
                print("❌ Platform nicht gefunden")
        except Exception as e:
            print(f"❌ Fehler bei Platform-Suche: {e}")
            import traceback
            traceback.print_exc()
        
        db.close()
        
    except Exception as e:
        print(f"❌ Fehler: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🧪 Starte Namenssuche-Test...")
    test_name_search()
    print("\n✅ Test abgeschlossen!")
