
import discord
from discord.ext import commands
from discord import app_commands
import re
from datetime import datetime

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="$", intents=intents, help_command=None)

TICKET_CHANNEL_ID = 1514738398475194469
CHICAGO_IMAGE = "https://cdn.discordapp.com/attachments/1513881323092181003/1529512335830548633/IMG_6133.png"
PANEL_TEXT = """Click here 👇 Help & Support
CS | Support
🇬🇧
Hello, Welcome to CS!
An upcoming game on Roblox.
Tickets are open 24/7 Daily.
If you need anything, make a TICKET.

🇫🇷
CS | Assistance
Bonjour et bienvenue sur CS !
Un jeu à venir sur Roblox.
Les tickets sont ouverts 24h/24 et 7j/7 tous les jours.
Si vous avez besoin de quoi que ce soit, ouvrez un TICKET."""

def get_staff_role(g):
    for n in ["CS | Staff Team", "Staff"]:
        r = discord.utils.get(g.roles, name=n)
        if r: return r
    for r in g.roles:
        if "staff" in r.name.lower(): return r
    return None

def is_ticket(ch):
    return "ticket-" in ch.name.lower()

class TicketView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="Close Ticket", style=discord.ButtonStyle.red, custom_id="close_tk", emoji="🔒")
    async def close_btn(self, interaction, button):
        await interaction.response.send_message("Closing...", ephemeral=True)
        await interaction.channel.delete()
    @discord.ui.button(label="Claim Ticket", style=discord.ButtonStyle.secondary, custom_id="claim_tk", emoji="📜")
    async def claim_btn(self, interaction, button):
        if button.disabled:
            await interaction.response.send_message("Already claimed!", ephemeral=True); return
        staff = get_staff_role(interaction.guild)
        if staff and staff not in interaction.user.roles and not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("Only Staff can claim!", ephemeral=True); return
        await interaction.response.defer()
        try:
            if staff:
                await interaction.channel.set_permissions(staff, view_channel=False, send_messages=False, read_message_history=False)
            await interaction.channel.set_permissions(interaction.user, view_channel=True, send_messages=True, read_message_history=True, attach_files=True, embed_links=True)
        except Exception as e: print(e)
        button.disabled = True
        button.label = f"Claimed by {interaction.user.display_name}"
        try: await interaction.message.edit(view=self)
        except: pass
        emb = discord.Embed(description=f"**Ticket Claimed**\n\nThis ticket has been claimed by {interaction.user.mention}.\nNow only you and user can see it.", color=0xF1C40F)
        emb.set_author(name="Ticket Claimed")
        await interaction.followup.send(embed=emb)

class PanelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        opts = [
            discord.SelectOption(label="Make a Question", value="Questions", description="Click here to make a question", emoji="❓"),
            discord.SelectOption(label="Ban Appeals", value="Ban Appeals", description="Click here to request an unban", emoji="🔨"),
            discord.SelectOption(label="Report Discord Member", value="Discord Member", description="Click here to report a member of the Discord server", emoji="🚨"),
            discord.SelectOption(label="Report Staff", value="Staff Report", description="Click here if u wanna report a staff member", emoji="👮"),
            discord.SelectOption(label="Other", value="Other", description="Other", emoji="📩"),
        ]
        sel = discord.ui.Select(placeholder="Select a ticket category...", options=opts, custom_id="panel_select_v2")
        sel.callback = self.callback
        self.add_item(sel)
    async def callback(self, interaction):
        await create_ticket(interaction, interaction.data["values"][0])

async def create_ticket(interaction, category):
    await interaction.response.defer(ephemeral=True)
    g = interaction.guild; staff = get_staff_role(g)
    max_n=147
    for c in g.channels:
        m=re.search(r"ticket-(\d+)", c.name.lower())
        if m:
            try: max_n=max(max_n,int(m.group(1)))
            except: pass
    nxt=max_n+1
    overwrites={g.default_role: discord.PermissionOverwrite(view_channel=False), interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True, attach_files=True, embed_links=True), g.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True)}
    if staff: overwrites[staff]=discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True)
    ch=await g.create_text_channel(name=f"ticket-{nxt}", overwrites=overwrites, topic=f"Opened {datetime.now().strftime('%d %B %Y at %H:%M')} by {interaction.user.display_name} | {category}")
    tk_embed=discord.Embed(title="Ticket Opened", description=f"{interaction.user.mention} has created a new\n🙂 **{category}** ticket.", color=0xFEE75C)
    tk_embed.set_footer(text="Ticket King | /close or $close")
    await ch.send(content=f"{interaction.user.mention} {staff.mention if staff else ''}", embed=tk_embed, view=TicketView())
    await interaction.followup.send(f"Created: {ch.mention}", ephemeral=True)

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} slash commands")
    except Exception as e: print(e)
    ch=bot.get_channel(TICKET_CHANNEL_ID)
    if not ch: return
    async for m in ch.history(limit=20):
        if m.author==bot.user: return
    emb=discord.Embed(description=PANEL_TEXT, color=0x2B2D31)
    emb.set_image(url=CHICAGO_IMAGE)
    await ch.send(embed=emb, view=PanelView())

# SLASH COMMANDS
@bot.tree.command(name="add", description="Add user or role to ticket")
async def add_slash(interaction: discord.Interaction, user: discord.Member = None, role: discord.Role = None):
    if not is_ticket(interaction.channel):
        await interaction.response.send_message("Only in tickets!", ephemeral=True); return
    if not user and not role:
        await interaction.response.send_message("Mention a user or role! Example: /add user:@Amd or /add role:@Staff", ephemeral=True); return
    if user:
        await interaction.channel.set_permissions(user, view_channel=True, send_messages=True, read_message_history=True, attach_files=True)
        await interaction.response.send_message(f"Added {user.mention} ✅")
    if role:
        await interaction.channel.set_permissions(role, view_channel=True, send_messages=True, read_message_history=True)
        await interaction.response.send_message(f"Added {role.mention} ✅")

@bot.tree.command(name="remove", description="Remove user or role from ticket")
async def remove_slash(interaction: discord.Interaction, user: discord.Member = None, role: discord.Role = None):
    if not is_ticket(interaction.channel):
        await interaction.response.send_message("Only in tickets!", ephemeral=True); return
    if user:
        await interaction.channel.set_permissions(user, overwrite=None)
        await interaction.response.send_message(f"Removed {user.mention}")
    elif role:
        await interaction.channel.set_permissions(role, overwrite=None)
        await interaction.response.send_message(f"Removed {role.mention}")
    else:
        await interaction.response.send_message("Mention user or role!", ephemeral=True)

@bot.tree.command(name="rename", description="Rename ticket")
async def rename_slash(interaction: discord.Interaction, name: str):
    if not is_ticket(interaction.channel):
        await interaction.response.send_message("Only in tickets!", ephemeral=True); return
    await interaction.channel.edit(name=name)
    await interaction.response.send_message(f"Renamed to {name}")

@bot.tree.command(name="close", description="Close ticket")
async def close_slash(interaction: discord.Interaction):
    if not is_ticket(interaction.channel):
        await interaction.response.send_message("Only in tickets!", ephemeral=True); return
    await interaction.response.send_message("Closing...")
    await interaction.channel.delete()

# PREFIX COMMANDS - BACKUP IF SLASH FAILS
@bot.command(name="add")
async def add_prefix(ctx, member: discord.Member = None, role: discord.Role = None):
    if not is_ticket(ctx.channel):
        await ctx.send("Only in tickets!"); return
    # try to get user from mention
    if ctx.message.mentions:
        member = ctx.message.mentions[0]
        await ctx.channel.set_permissions(member, view_channel=True, send_messages=True, read_message_history=True, attach_files=True)
        await ctx.send(f"Added {member.mention} ✅")
    elif ctx.message.role_mentions:
        role = ctx.message.role_mentions[0]
        await ctx.channel.set_permissions(role, view_channel=True, send_messages=True, read_message_history=True)
        await ctx.send(f"Added {role.mention} ✅")
    else:
        await ctx.send("Usage: $add @user or $add @role")

@bot.command(name="remove")
async def remove_prefix(ctx):
    if not is_ticket(ctx.channel):
        await ctx.send("Only in tickets!"); return
    if ctx.message.mentions:
        m = ctx.message.mentions[0]
        await ctx.channel.set_permissions(m, overwrite=None)
        await ctx.send(f"Removed {m.mention}")
    elif ctx.message.role_mentions:
        r = ctx.message.role_mentions[0]
        await ctx.channel.set_permissions(r, overwrite=None)
        await ctx.send(f"Removed {r.mention}")

@bot.command(name="rename")
async def rename_prefix(ctx, *, name: str):
    if not is_ticket(ctx.channel):
        await ctx.send("Only in tickets!"); return
    await ctx.channel.edit(name=name)
    await ctx.send(f"Renamed to {name}")

@bot.command(name="close")
async def close_prefix(ctx):
    if not is_ticket(ctx.channel):
        await ctx.send("Only in tickets!"); return
    await ctx.send("Closing...")
    await ctx.channel.delete()

bot.run("YOUR_TOKEN_HERE")
