"""
Discord.py Cog wrapper for music functionality
"""
import discord
from discord import app_commands
from discord.ext.commands import Cog, Bot

from music.manager import MusicManager
from music.commands import MusicCommands


class MusicCog(Cog):
    """Discord.py Cog that handles all music-related functionality"""
    
    def __init__(self, bot: Bot):
        self.bot = bot
        self.manager = MusicManager(bot)
        self.commands = MusicCommands(self.manager)
        
        # Register commands with the bot's command tree
        self.commands.register_commands(self.bot.tree)

    async def cog_load(self):
        """Called when the cog is loaded"""
        await self.manager.initialize_on_reload()
        print("Music cog loaded successfully")

    async def cog_unload(self):
        """Called when the cog is unloaded"""
        if self.manager.voice_client and self.manager.voice_client.is_connected():
            await self.manager.voice_client.disconnect()
        print("Music cog unloaded")

    @Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        """Handle voice state updates"""
        # Bot was disconnected from voice channel
        if member == self.bot.user:
            if before.channel and not after.channel:
                print("Bot was disconnected from voice channel")
                self.manager.voice_client = None
                self.manager.current_song = None
                self.manager.previous_song = None
                self.manager.queue.clear()
                self.manager.is_paused = False
                self.manager.active_poll_message = None
                await self.manager.set_status()

    @Cog.listener()
    async def on_ready(self):
        """Called when the bot is ready"""
        print(f"Music cog ready - Bot: {self.bot.user.name}")

    # Add any additional cog-specific methods here
    def get_manager(self) -> MusicManager:
        """Get the music manager instance"""
        return self.manager

    def is_connected(self) -> bool:
        """Check if the bot is connected to a voice channel"""
        return self.manager.is_connected()

    def get_current_song(self):
        """Get the currently playing song"""
        return self.manager.get_current_song()

    def get_queue_length(self) -> int:
        """Get the length of the current queue"""
        return len(self.manager.get_queue())

    async def emergency_disconnect(self):
        """Emergency disconnect from voice channel"""
        try:
            if self.manager.voice_client:
                await self.manager.disconnect()
            print("Emergency disconnect completed")
        except Exception as e:
            print(f"Error during emergency disconnect: {e}")


# Function to setup the cog (used by main.py)
async def setup(bot: Bot):
    """Setup function for the music cog"""
    await bot.add_cog(MusicCog(bot))