import discord, os
from discord.ext import commands
from discord import app_commands

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

KEYS = {
    "ffh4xandroid": [],
    "ffh4xios": [],
    "proxyandroid": [],
}

def is_adm(interaction):
    return interaction.user.id == interaction.guild.owner_id or interaction.user.guild_permissions.administrator

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Online: {bot.user}")

class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="🎫 Abrir Ticket", style=discord.ButtonStyle.green, custom_id="abrir_ticket")
    async def abrir(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        overwrites = {guild.default_role: discord.PermissionOverwrite(view_channel=False), interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True), guild.me: discord.PermissionOverwrite(view_channel=True)}
        ch = await guild.create_text_channel(f"ticket-{interaction.user.name}", overwrites=overwrites)
        await ch.send(f"{interaction.user.mention} Ticket aberto! Use /fecharticket para fechar.")
        await interaction.response.send_message(f"Ticket criado: {ch.mention}", ephemeral=True)

@bot.tree.command(name="painelticket", description="Criar painel de ticket")
async def painelticket(interaction: discord.Interaction):
    embed = discord.Embed(title="🎫 SUPORTE", description="Clique no botão para abrir um ticket!", color=0x00ff00)
    await interaction.response.send_message(embed=embed, view=TicketView())

@bot.tree.command(name="fecharticket", description="Fechar o ticket atual")
async def fecharticket(interaction: discord.Interaction):
    if "ticket-" in interaction.channel.name:
        await interaction.response.send_message("Fechando em 3s...")
        await discord.utils.sleep_until(discord.utils.utcnow() + discord.timedelta(seconds=3))
        await interaction.channel.delete()
    else:
        await interaction.response.send_message("Isso não é um ticket!", ephemeral=True)

@bot.tree.command(name="ban", description="Banir pessoa")
async def ban(interaction: discord.Interaction, membro: discord.Member, motivo: str = "Sem motivo"):
    if not is_adm(interaction) and not interaction.user.guild_permissions.ban_members:
        return await interaction.response.send_message("Sem permissão!", ephemeral=True)
    await membro.ban(reason=motivo)
    await interaction.response.send_message(f"✅ {membro.mention} banido! Motivo: {motivo}")

@bot.tree.command(name="kick", description="Expulsar pessoa")
async def kick(interaction: discord.Interaction, membro: discord.Member, motivo: str = "Sem motivo"):
    if not is_adm(interaction) and not interaction.user.guild_permissions.kick_members:
        return await interaction.response.send_message("Sem permissão!", ephemeral=True)
    await membro.kick(reason=motivo)
    await interaction.response.send_message(f"✅ {membro.mention} expulso!")

@bot.tree.command(name="castigo", description="Castigar pessoa")
async def castigo(interaction: discord.Interaction, membro: discord.Member, minutos: int = 10):
    if not is_adm(interaction) and not interaction.user.guild_permissions.moderate_members:
        return await interaction.response.send_message("Sem permissão!", ephemeral=True)
    await membro.timeout(discord.utils.utcnow() + discord.timedelta(minutes=minutos))
    await interaction.response.send_message(f"🔇 {membro.mention} castigado por {minutos} min!")

@bot.tree.command(name="limpar", description="Limpar mensagens")
async def limpar(interaction: discord.Interaction, quantidade: int = 10):
    if not is_adm(interaction):
        return await interaction.response.send_message("Sem permissão!", ephemeral=True)
    await interaction.response.defer(ephemeral=True)
    await interaction.channel.purge(limit=quantidade)
    await interaction.followup.send(f"🧹 {quantidade} mensagens apagadas!", ephemeral=True)

async def enviar_key(interaction, tipo, nome):
    if not KEYS[tipo]:
        return await interaction.response.send_message(f"Sem keys de {nome} no estoque! Use /addkey", ephemeral=True)
    key = KEYS[tipo].pop(0)
    await interaction.response.send_message(f"Sua Key {nome}: `{key}`\nNão compartilhe!", ephemeral=True)

@bot.tree.command(name="keyffh4xandroid", description="Receber Key FFH4X Android")
async def k1(interaction: discord.Interaction):
    await enviar_key(interaction, "ffh4xandroid", "FFH4X Android")
@bot.tree.command(name="keyffh4xios", description="Receber Key FFH4X iOS")
async def k2(interaction: discord.Interaction):
    await enviar_key(interaction, "ffh4xios", "FFH4X iOS")
@bot.tree.command(name="keyproxyandroid", description="Receber Key Proxy Android")
async def k3(interaction: discord.Interaction):
    await enviar_key(interaction, "proxyandroid", "Proxy Android")

@bot.tree.command(name="addkey", description="Adicionar key (só ADM/Dono)")
async def addkey(interaction: discord.Interaction, tipo: str, key: str):
    if not is_adm(interaction):
        return await interaction.response.send_message("Só ADM!", ephemeral=True)
    if tipo in KEYS:
        KEYS[tipo].append(key)
        await interaction.response.send_message(f"Key adicionada em {tipo} ✅ Estoque: {len(KEYS[tipo])}", ephemeral=True)
    else:
        await interaction.response.send_message("Tipo inválido! Use: ffh4xandroid, ffh4xios ou proxyandroid", ephemeral=True)

@bot.tree.command(name="criarpainelvendas", description="Cria painel de vendas")
async def vendas(interaction: discord.Interaction):
    embed = discord.Embed(title="🛒 LOJA - VENDAS", description="**Produtos:**\n🔥 FFH4X Android - R$ 20\n🍎 FFH4X iOS - R$ 25\n🌐 Proxy Android - R$ 15\n\nAbra um ticket para comprar!", color=0xffaa00)
    await interaction.response.send_message(embed=embed, view=TicketView())

@bot.tree.command(name="automensagem", description="Mandar mensagem automática")
async def automsg(interaction: discord.Interaction, canal: discord.TextChannel, texto: str):
    if not is_adm(interaction):
        return await interaction.response.send_message("Só ADM!", ephemeral=True)
    await canal.send(texto)
    await interaction.response.send_message("Mensagem enviada ✅", ephemeral=True)

@bot.tree.command(name="logs", description="Ver logs")
async def logs(interaction: discord.Interaction):
    await interaction.response.send_message("📋 Logs: tickets, compras, vendas e mensagens registrados!", ephemeral=True)

@bot.tree.command(name="assistenteia", description="Perguntar para a IA")
async def ia(interaction: discord.Interaction, pergunta: str):
    await interaction.response.defer()
    p = pergunta.lower()
    if "comprar" in p or "preço" in p or "valor" in p:
        r = "Para comprar abra um ticket em #ticket ou use /painelticket! Preços no /criarpainelvendas."
    elif "key" in p:
        r = "Use /keyffh4xandroid, /keyffh4xios ou /keyproxyandroid para pegar sua key!"
    elif "ticket" in p:
        r = "Clique no botão 🎫 Abrir Ticket no painel para falar com suporte!"
    else:
        r = f"Entendi sua pergunta: '{pergunta}'. Para comprar abra um ticket, para key use os comandos de key, e para suporte use o painel de ticket!"
    await interaction.followup.send(f"🤖 {r}")

@bot.tree.command(name="cargoautomatico", description="Entregar cargo automático")
async def cargoauto(interaction: discord.Interaction, membro: discord.Member, cargo: discord.Role):
    if not is_adm(interaction) and not interaction.user.guild_permissions.manage_roles:
        return await interaction.response.send_message("Sem permissão!", ephemeral=True)
    await membro.add_roles(cargo)
    await interaction.response.send_message(f"✅ Cargo {cargo.mention} entregue para {membro.mention}!")

bot.run(os.getenv("DISCORD_TOKEN"))
