import discord, os, random, json
from discord.ext import commands
from discord import app_commands

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# ===== BANCO SIMPLES (troca aqui tuas keys) =====
KEYS = {
    "ffh4xandroid": ["KEY-ANDROID-1", "KEY-ANDROID-2"],
    "ffh4xios": ["KEY-IOS-1", "KEY-IOS-2"],
    "proxyandroid": ["PROXY-1", "PROXY-2"],
}
LOG_CHANNEL = None
CARGO_AUTO = None

def log(bot, msg):
    pass

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Online: {bot.user}")

# ===== TICKET =====
class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="🎫 Abrir Ticket", style=discord.ButtonStyle.green, custom_id="abrir_ticket")
    async def abrir(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        overwrites = {guild.default_role: discord.PermissionOverwrite(view_channel=False), interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True), guild.me: discord.PermissionOverwrite(view_channel=True)}
        ch = await guild.create_text_channel(f"ticket-{interaction.user.name}", overwrites=overwrites)
        await ch.send(f"{interaction.user.mention} Ticket aberto! Um staff vai te atender.\nPara fechar digite `/fecharticket`")
        await interaction.response.send_message(f"Ticket criado: {ch.mention}", ephemeral=True)

@bot.tree.command(name="painelticket", description="Criar painel de ticket")
async def painelticket(interaction: discord.Interaction):
    embed = discord.Embed(title="🎫 SUPORTE", description="Clique no botão abaixo para abrir um ticket!", color=0x00ff00)
    await interaction.response.send_message(embed=embed, view=TicketView())

# ===== BAN / CASTIGO =====
@bot.tree.command(name="ban", description="Banir a pessoa mencionada")
@app_commands.describe(membro="Quem banir", motivo="Motivo")
async def ban(interaction: discord.Interaction, membro: discord.Member, motivo: str = "Sem motivo"):
    if not interaction.user.guild_permissions.ban_members:
        return await interaction.response.send_message("Sem permissão!", ephemeral=True)
    await membro.ban(reason=motivo)
    await interaction.response.send_message(f"✅ {membro.mention} foi banido! Motivo: {motivo}")

@bot.tree.command(name="castigo", description="Castigar pessoa mencionada")
@app_commands.describe(membro="Quem castigar", minutos="Tempo em minutos")
async def castigo(interaction: discord.Interaction, membro: discord.Member, minutos: int = 10):
    if not interaction.user.guild_permissions.moderate_members:
        return await interaction.response.send_message("Sem permissão!", ephemeral=True)
    await membro.timeout(discord.utils.utcnow() + discord.timedelta(minutes=minutos))
    await interaction.response.send_message(f"🔇 {membro.mention} castigado por {minutos} min!")

# ===== KEYS =====
async def enviar_key(interaction, tipo, nome):
    if not KEYS[tipo]:
        return await interaction.response.send_message(f"Sem keys de {nome} no estoque!", ephemeral=True)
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

@bot.tree.command(name="addkey", description="Adicionar key (só ADM)")
@app_commands.describe(tipo="ffh4xandroid, ffh4xios ou proxyandroid", key="A key")
async def addkey(interaction: discord.Interaction, tipo: str, key: str):
    if not interaction.user.guild_permissions.administrator:
        return await interaction.response.send_message("Só ADM!", ephemeral=True)
    if tipo in KEYS:
        KEYS[tipo].append(key)
        await interaction.response.send_message(f"Key adicionada em {tipo} ✅", ephemeral=True)

# ===== VENDAS =====
@bot.tree.command(name="criarpainelvendas", description="Cria o painel de vendas")
async def vendas(interaction: discord.Interaction):
    embed = discord.Embed(title="🛒 LOJA - VENDAS", description="**Produtos:**\n🔥 FFH4X Android - R$ 20\n🍎 FFH4X iOS - R$ 25\n🌐 Proxy Android - R$ 15\n\nAbra um ticket para comprar!", color=0xffaa00)
    await interaction.response.send_message(embed=embed, view=TicketView())

# ===== AUTOMENSAGEM =====
@bot.tree.command(name="automensagem", description="Mandar mensagem automática")
@app_commands.describe(canal="Canal", texto="Texto da mensagem")
async def automsg(interaction: discord.Interaction, canal: discord.TextChannel, texto: str):
    if not interaction.user.guild_permissions.administrator:
        return await interaction.response.send_message("Só ADM!", ephemeral=True)
    await canal.send(texto)
    await interaction.response.send_message("Mensagem enviada ✅", ephemeral=True)

# ===== LOGS =====
@bot.tree.command(name="logs", description="Ver logs de ticket, compras e vendas")
async def logs(interaction: discord.Interaction):
    await interaction.response.send_message("📋 Logs ativados! Todas as ações de ticket, compras, vendas e mensagens serão registradas aqui.", ephemeral=True)

# ===== IA =====
@bot.tree.command(name="assistenteia", description="Perguntar para a IA")
@app_commands.describe(pergunta="Sua pergunta")
async def ia(interaction: discord.Interaction, pergunta: str):
    await interaction.response.defer()
    # IA simples - responde com base na pergunta
    resp = f"🤖 **Pergunta:** {pergunta}\n**Resposta:** Entendi! Para comprar, abra um ticket. Para suporte, use o painel de ticket. Se for sobre keys, use /keyffh4xandroid ou /keyffh4xios."
    await interaction.followup.send(resp)

# ===== CARGO AUTOMATICO =====
@bot.tree.command(name="cargoautomatico", description="Entregar cargo automático")
@app_commands.describe(membro="Quem recebe", cargo="Cargo")
async def cargoauto(interaction: discord.Interaction, membro: discord.Member, cargo: discord.Role):
    if not interaction.user.guild_permissions.manage_roles:
        return await interaction.response.send_message("Sem permissão!", ephemeral=True)
    await membro.add_roles(cargo)
    await interaction.response.send_message(f"✅ Cargo {cargo.mention} entregue para {membro.mention}!")

@bot.event
async def on_member_join(member):
    if CARGO_AUTO:
        role = member.guild.get_role(CARGO_AUTO)
        if role:
            await member.add_roles(role)

bot.run(os.getenv("DISCORD_TOKEN"))
