"""
Discord slash commands for music functionality
"""
import asyncio
from datetime import timedelta

import discord
from discord import app_commands, Embed
import validators

from utils.exceptions import (
    UserNotInVoiceException, 
    DifferentVoiceChannelException, 
    BotNotInVoiceException
)
from utils.formatters import create_queue_embed, create_now_playing_embed
from config import MAX_PLAYLIST_SONGS_PLAY, MAX_PLAYLIST_SONGS_COMMAND


class MusicCommands:
    """Music-related slash commands"""
    
    def __init__(self, manager):
        self.manager = manager

    def register_commands(self, tree: app_commands.CommandTree):
        """Register all music commands with the command tree"""
        
        @app_commands.command(name="play", description="Play a song")
        @app_commands.describe(song="Name or URL of the song")
        async def play(interaction: discord.Interaction, *, song: str):
            await self.play_command(interaction, song)
        
        @app_commands.command(name="playlist", description="Add a playlist to the queue")
        @app_commands.describe(
            url="Playlist URL (YouTube or SoundCloud)",
            max_songs="Maximum number of songs to add (default: 50, max: 200)"
        )
        async def playlist(interaction: discord.Interaction, url: str, max_songs: int = 50):
            await self.playlist_command(interaction, url, max_songs)
        
        @app_commands.command(name="pause", description="Pause or resume the current song")
        async def pause(interaction: discord.Interaction):
            await self.pause_command(interaction)
        
        @app_commands.command(name="skip", description="Skip the current song")
        async def skip(interaction: discord.Interaction):
            await self.skip_command(interaction)
        
        @app_commands.command(name="back", description="Play the previous song again")
        async def back(interaction: discord.Interaction):
            await self.back_command(interaction)
        
        @app_commands.command(name="voteskip", description="Start a vote to skip the current song")
        async def voteskip(interaction: discord.Interaction):
            await self.voteskip_command(interaction)
        
        @app_commands.command(name="stop", description="Stop the current song")
        async def stop(interaction: discord.Interaction):
            await self.stop_command(interaction)
        
        @app_commands.command(name="queue", description="Show the current queue")
        @app_commands.describe(page="Page number of the queue")
        async def queue(interaction: discord.Interaction, page: int = 1):
            await self.queue_command(interaction, page)
        
        @app_commands.command(name="disconnect", description="Leave the voice channel")
        async def disconnect(interaction: discord.Interaction):
            await self.disconnect_command(interaction)
        
        @app_commands.command(name="clear", description="Clear the queue")
        async def clear(interaction: discord.Interaction):
            await self.clear_command(interaction)
        
        @app_commands.command(name="now", description="Show the current song")
        async def now(interaction: discord.Interaction):
            await self.now_command(interaction)
        
        @app_commands.command(name="shuffle", description="Shuffle the queue")
        async def shuffle(interaction: discord.Interaction):
            await self.shuffle_command(interaction)
        
        @app_commands.command(name="next", description="Move a song from the queue to play next")
        @app_commands.describe(position="Position of the song in the queue (1-based)")
        async def next(interaction: discord.Interaction, position: int):
            await self.next_command(interaction, position)

        # Add commands to tree
        tree.add_command(play)
        tree.add_command(playlist)
        tree.add_command(pause)
        tree.add_command(skip)
        tree.add_command(back)
        tree.add_command(voteskip)
        tree.add_command(stop)
        tree.add_command(queue)
        tree.add_command(disconnect)
        tree.add_command(clear)
        tree.add_command(now)
        tree.add_command(shuffle)
        tree.add_command(next)

    async def play_command(self, interaction: discord.Interaction, song: str):
        """Handle play command"""
        await interaction.response.defer()
        
        try:
            self._validate_user_voice(interaction)
            await self._ensure_voice_connection(interaction)

            if validators.url(song) and self.manager.getter.validator.is_playlist_url(song):
                await self._handle_playlist_play(interaction, song)
            else:
                await self._handle_single_song_play(interaction, song)

        except Exception as e:
            await interaction.followup.send(f"Fehler: {str(e)}")

    async def playlist_command(self, interaction: discord.Interaction, url: str, max_songs: int = 50):
        """Handle playlist command"""
        await interaction.response.defer()
        
        try:
            self._validate_user_voice(interaction)
            await self._ensure_voice_connection(interaction)

            if not validators.url(url):
                await interaction.followup.send("❌ Bitte gib eine gültige URL ein")
                return

            if not self.manager.getter.validator.is_playlist_url(url):
                await interaction.followup.send("❌ Die URL ist keine gültige Playlist")
                return

            max_songs = max(1, min(max_songs, MAX_PLAYLIST_SONGS_COMMAND))
            await self._process_playlist(interaction, url, max_songs)

        except Exception as e:
            await interaction.followup.send(f"❌ Fehler: {str(e)}")

    async def pause_command(self, interaction: discord.Interaction):
        """Handle pause/resume command"""
        try:
            self._validate_voice_state(interaction)
            
            success, message = self.manager.pause_resume()
            await interaction.response.send_message(message)
            
        except Exception as e:
            await interaction.response.send_message(f"Fehler: {str(e)}")

    async def skip_command(self, interaction: discord.Interaction):
        """Handle skip command"""
        try:
            self._validate_voice_state(interaction)
            
            if self.manager.skip():
                await interaction.response.send_message("Song geskippt")
            else:
                await interaction.response.send_message("Ich spiele nichts")
                
        except Exception as e:
            await interaction.response.send_message(f"Fehler: {str(e)}")

    async def back_command(self, interaction: discord.Interaction):
        """Handle back command"""
        try:
            self._validate_voice_state(interaction)
            
            previous_song = await self.manager.play_previous()
            if previous_song:
                await interaction.response.send_message(
                    f"⏮️ Spiele vorherigen Song: **{previous_song.name}**"
                )
            else:
                await interaction.response.send_message("Kein vorheriger Song verfügbar")

        except Exception as e:
            await interaction.response.send_message(f"Fehler: {str(e)}")

    async def voteskip_command(self, interaction: discord.Interaction):
        """Handle vote skip command"""
        try:
            self._validate_voice_state(interaction)

            if not self.manager.is_playing():
                await interaction.response.send_message("Ich spiele gerade nichts")
                return

            # Count non-bot members in voice channel
            channel_members = len([m for m in self.manager.voice_client.channel.members if not m.bot])
            
            # If only one person, skip immediately
            if channel_members <= 1:
                self.manager.skip()
                await interaction.response.send_message("🎵 Song geskippt")
                return

            # Check if there's already an active poll
            if self.manager.active_poll_message:
                await interaction.response.send_message("Es läuft bereits eine Abstimmung zum Skippen!")
                return

            # Create Discord poll
            poll = discord.Poll(
                question=f"Skip '{self.manager.current_song.name}'?",
                duration=timedelta(hours=1)  # Discord minimum
            )
            poll.add_answer(text="✅ Ja", emoji="✅")
            poll.add_answer(text="❌ Nein", emoji="❌")

            await interaction.response.send_message(
                f"🗳️ **Vote Skip gestartet!**\n"
                f"Aktueller Song: **{self.manager.current_song.name}**\n"
                f"Mehr als 50% der {channel_members} Mitglieder müssen für 'Ja' stimmen.\n"
                f"⏰ Abstimmung läuft für 30 Sekunden.",
                poll=poll
            )
            
            # Store the poll message
            self.manager.active_poll_message = await interaction.original_response()
            
            # Start background task to check poll results
            asyncio.create_task(self._monitor_poll(self.manager.active_poll_message, channel_members))

        except Exception as e:
            await interaction.response.send_message(f"Fehler: {str(e)}")

    async def stop_command(self, interaction: discord.Interaction):
        """Handle stop command"""
        try:
            self._validate_voice_state(interaction)
            
            if self.manager.is_playing():
                self.manager.stop_playback()
                await self.manager.set_status()
                await interaction.response.send_message("Halt Stopp")
            else:
                await interaction.response.send_message("Ich spiele nichts")
                
        except Exception as e:
            await interaction.response.send_message(f"Fehler: {str(e)}")

    async def queue_command(self, interaction: discord.Interaction, page: int = 1):
        """Handle queue command"""
        try:
            self._validate_voice_state(interaction)
            
            current_queue = self.manager.get_queue()
            if not current_queue:
                await interaction.response.send_message("Die Warteschlange ist leer")
                return
            
            embed = create_queue_embed(current_queue, page, self.manager.get_queue_duration())
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message(f"Fehler: {str(e)}")

    async def disconnect_command(self, interaction: discord.Interaction):
        """Handle disconnect command"""
        try:
            self._validate_voice_state(interaction)
            
            await self.manager.disconnect()
            await interaction.response.send_message("Voice Channel verlassen")
            
        except Exception as e:
            await interaction.response.send_message(f"Fehler: {str(e)}")

    async def clear_command(self, interaction: discord.Interaction):
        """Handle clear command"""
        try:
            self._validate_voice_state(interaction)
            
            self.manager.clear_queue()
            await interaction.response.send_message("Warteschlange gelöscht")
            
        except Exception as e:
            await interaction.response.send_message(f"Fehler: {str(e)}")

    async def now_command(self, interaction: discord.Interaction):
        """Handle now playing command"""
        try:
            self._validate_voice_state(interaction)
            
            if self.manager.is_playing() and self.manager.current_song:
                embed = create_now_playing_embed(
                    self.manager.current_song, 
                    self.manager.get_elapsed_time()
                )
                await interaction.response.send_message(embed=embed)
            else:
                await interaction.response.send_message("Ich spiele nichts")
                
        except Exception as e:
            await interaction.response.send_message(f"Fehler: {str(e)}")

    async def shuffle_command(self, interaction: discord.Interaction):
        """Handle shuffle command"""
        try:
            self._validate_voice_state(interaction)
            
            if not self.manager.queue:
                await interaction.response.send_message("Die Warteschlange ist leer")
                return
                
            self.manager.shuffle_queue()
            await interaction.response.send_message("Warteschlange gemischt")
            
        except Exception as e:
            await interaction.response.send_message(f"Fehler: {str(e)}")

    async def next_command(self, interaction: discord.Interaction, position: int):
        """Handle move to next command"""
        try:
            self._validate_voice_state(interaction)

            if not self.manager.queue:
                await interaction.response.send_message("Die Warteschlange ist leer")
                return

            # Convert to 0-based index
            song_index = position - 1
            
            if song_index < 0 or song_index >= len(self.manager.queue):
                await interaction.response.send_message(
                    f"Ungültige Position. Warteschlange hat {len(self.manager.queue)} Songs"
                )
                return

            # Get the song before moving it
            song_to_move = self.manager.queue[song_index]
            
            # Move the song to next position
            if self.manager.move_to_next(song_index):
                embed = Embed(
                    title="⏭️ Song verschoben",
                    description=f"**{song_to_move.name}** wird als nächstes gespielt",
                    colour=0x00FF00
                )
                embed.add_field(name="Vorherige Position", value=f"#{position}", inline=True)
                embed.add_field(name="Neue Position", value="#1 (Nächster Song)", inline=True)
                await interaction.response.send_message(embed=embed)
            else:
                await interaction.response.send_message("Fehler beim Verschieben des Songs")

        except Exception as e:
            await interaction.response.send_message(f"Fehler: {str(e)}")

    # Helper methods
    def _validate_user_voice(self, interaction: discord.Interaction):
        """Validate that user is in a voice channel"""
        if not interaction.user.voice:
            raise UserNotInVoiceException()

    def _validate_voice_state(self, interaction: discord.Interaction):
        """Validate voice state for commands that require bot to be in voice"""
        if not self.manager.voice_client:
            raise BotNotInVoiceException()
        if not interaction.user.voice or interaction.user.voice.channel != self.manager.voice_client.channel:
            raise DifferentVoiceChannelException()

    async def _ensure_voice_connection(self, interaction: discord.Interaction):
        """Ensure bot is connected to user's voice channel"""
        if not self.manager.voice_client:
            await self.manager.connect_to_channel(interaction.user.voice.channel)
        elif self.manager.voice_client.channel != interaction.user.voice.channel:
            raise DifferentVoiceChannelException()

    async def _handle_single_song_play(self, interaction: discord.Interaction, song: str):
        """Handle playing a single song"""
        if validators.url(song):
            song_obj = self.manager.getter.get_song_by_url(song)
        else:
            song_obj = self.manager.getter.get_song_by_name(song)

        self.manager.add_to_queue(song_obj)

        if not self.manager.is_playing():
            await self.manager.play_next()

        await interaction.followup.send(f"**{song_obj.name}** zur Warteschlange hinzugefügt")

    async def _handle_playlist_play(self, interaction: discord.Interaction, url: str):
        """Handle playing a playlist via play command"""
        await interaction.followup.send("🎵 Playlist erkannt! Lade ersten Song...")

        try:
            playlist_stream = self.manager.getter.fetch_and_stream_playlist(url, MAX_PLAYLIST_SONGS_PLAY)

            first_song = None
            all_songs = []

            async for result in playlist_stream:
                if result is None:
                    break

                current_song, songs_so_far, expected_total = result

                if current_song and not first_song:
                    first_song = current_song
                    self.manager.add_to_queue(first_song)

                    if not self.manager.is_playing():
                        await self.manager.play_next()

                    await interaction.followup.send(
                        f"▶️ **Spielt jetzt:** {first_song.name}\n"
                        f"🎵 Lade weitere Songs aus Playlist... (0/{expected_total} geladen)"
                    )

                all_songs = songs_so_far

            await self._send_playlist_summary(interaction, all_songs, first_song)

        except Exception as e:
            await interaction.followup.send(f"❌ Fehler beim Laden der Playlist: {str(e)}")

    async def _process_playlist(self, interaction: discord.Interaction, url: str, max_songs: int):
        """Process a playlist for the playlist command"""
        await interaction.followup.send(f"🎵 Playlist erkannt – lade Songs (max. {max_songs})...")

        playlist_stream = self.manager.getter.fetch_and_stream_playlist(url, max_songs)

        first_song = None
        all_songs = []

        async for result in playlist_stream:
            if result is None:
                break

            current_song, songs_so_far, expected_total = result

            if current_song and not first_song:
                first_song = current_song
                self.manager.add_to_queue(first_song)

                if not self.manager.is_playing():
                    await self.manager.play_next()

                await interaction.followup.send(
                    f"▶️ **Spielt jetzt:** {first_song.name}\n"
                    f"🎵 Lade weitere {expected_total - 1} Songs..."
                )

            all_songs = songs_so_far

        await self._send_detailed_playlist_summary(interaction, all_songs, first_song)

    async def _send_playlist_summary(self, interaction: discord.Interaction, all_songs: list, first_song):
        """Send a simple playlist summary"""
        if len(all_songs) > 1:
            remaining_songs = all_songs[1:]
            added_count = self.manager.add_songs_to_queue(remaining_songs)
            await interaction.followup.send(
                f"✅ **{len(all_songs)}** Songs aus der Playlist geladen!\n"
                f"Bereits gespielt: {first_song.name}\n"
                f"In Warteschlange: {added_count} Songs"
            )
        elif len(all_songs) == 1:
            await interaction.followup.send(f"✅ Playlist mit 1 Song geladen: {first_song.name}")
        else:
            await interaction.followup.send("❌ Keine Songs in der Playlist gefunden")

    async def _send_detailed_playlist_summary(self, interaction: discord.Interaction, all_songs: list, first_song):
        """Send a detailed playlist summary with embed"""
        if len(all_songs) > 1:
            remaining_songs = all_songs[1:]
            added_count = self.manager.add_songs_to_queue(remaining_songs)

            embed = Embed(
                title="🎶 Playlist hinzugefügt",
                description=f"**{len(all_songs)}** Songs wurden der Warteschlange hinzugefügt",
                color=0x00FF00
            )

            embed.add_field(
                name="Spielt jetzt",
                value=first_song.name[:50] + ('...' if len(first_song.name) > 50 else ''),
                inline=False
            )

            next_songs = []
            for i, song in enumerate(remaining_songs[:4]):
                duration_str = str(timedelta(seconds=int(song.duration))) if song.duration else "?"
                next_songs.append(f"`{i+2}.` {song.name[:35]}{'...' if len(song.name) > 35 else ''} ({duration_str})")

            if next_songs:
                embed.add_field(
                    name="Nächste Songs",
                    value="\n".join(next_songs) + (f"\n... und {len(remaining_songs) - 4} weitere" if len(remaining_songs) > 4 else ""),
                    inline=False
                )

            total_duration = sum(song.duration for song in all_songs if song.duration)
            if total_duration:
                embed.add_field(
                    name="Gesamtdauer",
                    value=str(timedelta(seconds=int(total_duration))),
                    inline=True
                )

            await interaction.followup.send(embed=embed)

        elif len(all_songs) == 1:
            await interaction.followup.send(f"✅ Playlist mit 1 Song geladen: {first_song.name}")
        else:
            await interaction.followup.send("❌ Keine Songs in der Playlist gefunden")

    async def _monitor_poll(self, poll_message: discord.Message, total_members: int):
        """Monitor the poll and skip song if majority votes yes"""
        try:
            # Wait for 30 seconds (our custom timeout)
            await asyncio.sleep(120)
            
            # Fetch updated message to get poll results
            try:
                updated_message = await poll_message.fetch()
            except discord.NotFound:
                self.manager.active_poll_message = None
                return
            
            if not updated_message.poll:
                self.manager.active_poll_message = None
                return
                
            poll = updated_message.poll
            
            # Find yes and no answers
            yes_votes = 0
            no_votes = 0
            
            for answer in poll.answers:
                if "✅" in answer.text or "Ja" in answer.text:
                    yes_votes = answer.vote_count
                elif "❌" in answer.text or "Nein" in answer.text:
                    no_votes = answer.vote_count
            
            total_votes = yes_votes + no_votes
            
            # Check if more than 50% voted yes
            if total_votes > 0 and yes_votes > (total_members / 2):
                # Skip the song
                if self.manager.voice_client and self.manager.is_playing():
                    self.manager.skip()
                    await poll_message.reply("🎵 **Vote Skip erfolgreich!** Song wird geskippt.")
                else:
                    await poll_message.reply("🎵 Vote Skip erfolgreich, aber es spielt bereits kein Song mehr.")
            else:
                await poll_message.reply(f"🎵 **Vote Skip fehlgeschlagen.** ({yes_votes}/{total_members} für Ja)")
            
            # Clear the active poll
            self.manager.active_poll_message = None
            
        except Exception as e:
            print(f"Error monitoring poll: {e}")
            self.manager.active_poll_message = None