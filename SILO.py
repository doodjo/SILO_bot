import os
import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv
import yt_dlp
import asyncio

from keep_alive import keep_alive # hosting


load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = 1401695033031397557

keep_alive() # hosting


# govori da se ne skida nego da se streamuje i da se cuva u queryju
async def search_ytdlp_async(query, ydl_opts):
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, lambda: _extract(query, ydl_opts))

def _extract(query, ydl_opts):
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        return ydl.extract_info(query, download=False)

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="+", intents=intents, help_command=None)

@bot.event
async def on_ready():
    test_guild = discord.Object(id=GUILD_ID)
    # await bot.tree.sync(guild=test_guild)
    await bot.tree.sync()
    print(f"{bot.user} online.")


@bot.command(name="izadji", help="Diskonektuj SILO iz voice kanala i zaustavi sve.")
async def izadji_cmd(ctx):
    voice_client = ctx.guild.voice_client

    if not voice_client or not voice_client.is_connected():
        await ctx.send("❌ SILO nije povezan ni sa jednim voice kanalom.")
        return

    try:
        await voice_client.disconnect(force=True)
        await ctx.send("👋 SILO je napustio voice kanal i zaustavio sve.")
    except Exception as e:
        await ctx.send(f"⚠️ Greška pri diskonektovanju: {str(e)}")


@bot.command(name="pause", help="Pauziraj trenutnu muziku.")
async def pause_cmd(ctx):
    voice_client = ctx.guild.voice_client

    if not voice_client or not voice_client.is_connected():
        await ctx.send("❌ SILO nije povezan ni sa jednim voice kanalom.")
        return

    if voice_client.is_playing():
        voice_client.pause()
        await ctx.send("⏸️ Muzika pauzirana.")
    else:
        await ctx.send("⚠️ Trenutno ništa ne svira.")


@bot.command(name="resume", help="Nastavi reprodukciju ako je pauzirana.")
async def resume_cmd(ctx):
    voice_client = ctx.guild.voice_client

    if not voice_client or not voice_client.is_connected():
        await ctx.send("❌ SILO nije povezan ni sa jednim voice kanalom.")
        return

    if voice_client.is_paused():
        voice_client.resume()
        await ctx.send("▶️ Reprodukcija nastavljena.")
    else:
        await ctx.send("⚠️ Trenutno ništa nije pauzirano.")


# @bot.tree.command(name="play", description="Daj link brt od pesme...")
# @app_commands.describe(song_query="Trazim...")
# async def play(interaction: discord.Interaction, song_query: str):
#     await interaction.response.defer()
#     voice_channel = interaction.user.voice.channel
#     if voice_channel is None:
#         await interaction.followup.send("Brt mora budes u kanalu ovom jednom jedinom..")
#         return
    
#     voice_client = interaction.guild.voice_client

#     if voice_client is None:
#         voice_client = await voice_channel.connect()
#     elif voice_channel != voice_client.channel:
#         await voice_client.move_to(voice_channel)

#     ydl_options = {
#         "format": "bestaudio[abr<=96]/bestaudio",
#         "noplaylist": True,
#         "youtube_include_dash_manifest": False,
#         "youtube_include_hls_manifest": False,
#     }

#     query = "ytsearch1: " + song_query
#     results = await search_ytdlp_async(query, ydl_options)
#     tracks = results.get("entries", [])

#     if tracks is None:
#         await interaction.followup.send("Nzm sta ti je to..")
#         return  
    
#     first_track = tracks[0]
#     audio_url = first_track["url"]
#     title = first_track.get("title", "Untitled")

#     ffmpeg_options = {
#         "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
#         "options": "-vn -c:a libopus -b:a 96k",
#     }

#     source = discord.FFmpegOpusAudio(audio_url, **ffmpeg_options, executable="bin\\ffmpeg\\ffmpeg.exe")

#     voice_client.play(source)


@bot.tree.command(name="vanilla", description="Playing Vanilla Radio Premium DEEP FLAVORS")
async def vanilla(interaction: discord.Interaction):
    await interaction.response.defer()  # This defers the response, so you don't hit timeout
    
    if interaction.user.voice is None or interaction.user.voice.channel is None:
        await interaction.followup.send("Moras biti u kanalu brt..")
        return
    
    voice_channel = interaction.user.voice.channel
    voice_client = interaction.user.guild.voice_client

    # ako ne postoji voice client sacekaj da neko udje
    if voice_client is None:
        voice_client = await voice_channel.connect()
    # ukoliko ima voice client onda proveri da li je u kanalu koji je u guildu ako nije sacekaj da se prebaci u taj guild
    elif voice_client.channel != voice_channel:
        await voice_client.move_to(voice_channel)

    stream_url = "https://stream.vanillaradio.com:8016/stream/stream"


    ffmpeg_opts = {
            "before_options": (
            "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 10 "
            "-headers \"Referer: https://stream.vanillaradio.com/\\r\\nOrigin: https://stream.vanillaradio.com/\""
            ),
        "options": "-vn"
    }

    source = discord.FFmpegPCMAudio(stream_url, **ffmpeg_opts, executable="bin\\ffmpeg\\ffmpeg.exe")



    if voice_client.is_playing():
        voice_client.stop()
    voice_client.play(source)

    await interaction.followup.send("🎧 Streaming Vanilla Radio Premium DEEP FLAVORS")



@bot.command(name="terminate", help="Gasi sve, motaj kablove.")
async def terminate_com(ctx):
    voice_client = ctx.guild.voice_client

    if not voice_client or not voice_client.is_connected():
        await ctx.send("SILO not in voice.")
        return
    
    try:
        await voice_client.disconnect(force=True)
        await ctx.send("SILO left.")
    except Exception as e:
        await ctx.send(f"Greska kod terminate komande: {str(e)}")



@bot.command(name="help", help="Prikazuje sve dostupne komande.")
async def help_cmd(ctx):
    embed = discord.Embed(
        title="📖 SILO commands",
        description="SILO commands listed",
        color=discord.Color.dark_orange()
    )
    
    commands_info = {
        "+help": "Prikazuje ovu poruku.",
        "+izadji": "Diskonektuj SILO iz voice kanala i zaustavi sve.",
        "+pause": "Pauziraj trenutnu muziku.",
        "+resume": "Nastavi reprodukciju ako je pauzirana.",
        "+terminate": "Prekida bota, koristiti ako negde zabode.",
        "/vanilla": "Pušta Vanilla Radio Premium DEEP FLAVORS.",
    }
        
    for cmd, desc in commands_info.items():
        embed.add_field(name=cmd, value=desc, inline=False)
    await ctx.send(embed=embed)

bot.run(TOKEN)

