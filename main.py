"""
Main bot entry point and global commands
"""
import discord
from discord.ext import commands, tasks
from discord.ext.commands import Bot, Context

from cogs.music_cog import MusicCog
from config import (
    OWNER_ID, COMMAND_PREFIX, CHANNEL_ID, GUILD_ID, 
    NOTIFICATION_TIME
)


class MusicBot(Bot):
    """Main bot class with global functionality"""
    
    def __init__(self):
        intents = discord.Intents.all()
        super().__init__(
            command_prefix=COMMAND_PREFIX,
            intents=intents,
            help_command=None,
            owner_id=OWNER_ID,
            activity=discord.Game(name="Loading..."),
            status=discord.Status.dnd
        )

    async def setup_hook(self):
        """Setup hook called when bot starts"""
        # Add the music cog
        await self.add_cog(MusicCog(self))
        print("Setup hook completed")

    async def on_ready(self):
        """Called when bot is ready"""
        print(f"Logged in as {self.user.name} - {self.user.id}")
        print("Bot is ready!")
        
        # Start daily notification task
        if not daily_notification.is_running():
            daily_notification.start()
        
        await self.change_presence(
            activity=discord.Game(name="Ready!"), 
            status=discord.Status.online
        )

        # Sync commands
        try:
            # For testing - sync to specific guild (immediate)
            # guild = discord.Object(id=GUILD_ID)
            # synced = await self.tree.sync(guild=guild)
            # print(f"Synced {len(synced)} commands to guild {guild.id}")
            
            # Sync globally (takes up to 1 hour)
            global_synced = await self.tree.sync()
            print(f"Synced {len(global_synced)} commands globally")
            
        except Exception as e:
            print(f"Failed to sync commands: {e}")


# Create bot instance
bot = MusicBot()


# Daily notification task
@tasks.loop(time=NOTIFICATION_TIME)
async def daily_notification():
    """Send daily notification"""
    channel = bot.get_channel(CHANNEL_ID)
    if channel:
        await channel.send("Wann Bitches? <@394052202353786882>")
    else:
        print("Notification channel not found!")


# Global check to block DMs
@bot.check
async def globally_block_dms(ctx: Context):
    """Block all DM commands"""
    return ctx.guild is not None


# Owner-only commands
@bot.command(name="sync")
@commands.is_owner()
async def sync(ctx: Context):
    """Sync slash commands"""
    try:
        # Global sync (commands appear in all servers, takes up to 1 hour)
        synced_global = await bot.tree.sync()
        await ctx.send(f"Synced {len(synced_global)} commands globally!")
        
        # Guild sync (immediate, for testing)
        # guild = discord.Object(id=GUILD_ID)
        # synced_guild = await bot.tree.sync(guild=guild)
        # await ctx.send(f"Synced {len(synced_guild)} commands to guild!")
        
    except Exception as e:
        print(f"Sync error: {e}")
        await ctx.send(f"Sync failed: {e}")


@bot.command(name="list_commands")
@commands.is_owner()
async def list_commands(ctx: Context):
    """Debug command to see what commands are registered"""
    commands_list = bot.tree.get_commands()
    if commands_list:
        command_list = [f"- {cmd.name}: {cmd.description}" for cmd in commands_list]
        await ctx.send(f"Registered commands ({len(commands_list)}):\n```\n" + "\n".join(command_list) + "\n```")
    else:
        await ctx.send("No commands registered!")


@bot.command(name="clear_commands")
@commands.is_owner()
async def clear_commands(ctx: Context):
    """Clear all slash commands to fix duplicates"""
    try:
        # guild = discord.Object(id=GUILD_ID)
        # bot.tree.clear_commands(guild=guild)
        # await bot.tree.sync(guild=guild)
        
        bot.tree.clear_commands(guild=None)
        await bot.tree.sync()
        
        await ctx.send("Cleared all commands! Use -sync to re-add them.")
    except Exception as e:
        await ctx.send(f"Clear failed: {e}")


@bot.command(name="reload")
@commands.is_owner()
async def reload_cog(ctx: Context):
    """Reload the music cog"""
    try:
        # Remove and re-add the cog
        await bot.remove_cog("MusicCog")
        await bot.add_cog(MusicCog(bot))
        
        # Optionally sync commands to guild for immediate testing
        # guild = discord.Object(id=GUILD_ID)
        # await bot.tree.sync(guild=guild)
        
        # Check how many commands we have
        commands_list = bot.tree.get_commands()
        await ctx.send(f"MUSIIIIII REEEELOADDDDEEEEEEEDDDD! {len(commands_list)} commands registered.")
    except Exception as e:
        await ctx.send(f"Reload failed: {e}")


@bot.command(name="status")
@commands.is_owner()
async def bot_status(ctx: Context):
    """Get bot status information"""
    music_cog = bot.get_cog("MusicCog")
    if music_cog:
        manager = music_cog.get_manager()
        status_info = f"""
**Bot Status:**
Connected to voice: {manager.is_connected()}
Current song: {manager.get_current_song().name if manager.get_current_song() else "None"}
Queue length: {len(manager.get_queue())}
Is playing: {manager.is_playing()}
Is paused: {manager.is_paused}
"""
        await ctx.send(status_info)
    else:
        await ctx.send("Music cog not loaded!")


@bot.command(name="emergency_disconnect")
@commands.is_owner()
async def emergency_disconnect(ctx: Context):
    """Emergency disconnect from voice channel"""
    music_cog = bot.get_cog("MusicCog")
    if music_cog:
        await music_cog.emergency_disconnect()
        await ctx.send("Emergency disconnect completed!")
    else:
        await ctx.send("Music cog not loaded!")


# Error handling
@bot.event
async def on_command_error(ctx: Context, error):
    """Handle command errors"""
    if isinstance(error, commands.CommandNotFound):
        return  # Ignore unknown commands
    elif isinstance(error, commands.NotOwner):
        await ctx.send("❌ You don't have permission to use this command!")
    elif isinstance(error, commands.NoPrivateMessage):
        await ctx.send("❌ This command cannot be used in DMs!")
    else:
        print(f"Command error: {error}")
        await ctx.send(f"❌ An error occurred: {str(error)}")


@bot.event
async def on_application_command_error(interaction: discord.Interaction, error):
    """Handle slash command errors"""
    print(f"Slash command error: {error}")
    
    if interaction.response.is_done():
        await interaction.followup.send(f"❌ An error occurred: {str(error)}", ephemeral=True)
    else:
        await interaction.response.send_message(f"❌ An error occurred: {str(error)}", ephemeral=True)


def main():
    """Main function to run the bot"""
    try:
        with open("token", "r") as f:
            token = f.read().strip()
        
        print("Starting music bot...")
        bot.run(token)
        
    except FileNotFoundError:
        print("❌ Error: 'token' file not found!")
        print("Please create a 'token' file with your Discord bot token.")
    except Exception as e:
        print(f"❌ Error starting bot: {e}")


if __name__ == "__main__":
    main()