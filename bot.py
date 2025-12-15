import discord
from discord.ext import commands
import os
TOKEN = os.getenv("TOKEN")




CANAL_SOLICITAR = 1449218765664419892
CANAL_APROVACAO = 1449218765664419895
CARGO_MEMBRO = 1449218764771168355

CARGOS_APROVADORES = [
    1449218765098057738,
    1449218765098057739,
    1449218765098057740,
    1449218765098057741,
    1449218765098057742,
    1449218765098057743,
    1449218765098057744,
    1449218765098057746
]

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)



class SolicitarView(discord.ui.View):
    @discord.ui.button(label="📥 Solicitar Set", style=discord.ButtonStyle.green)
    async def solicitar(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(SetModal())

class SetModal(discord.ui.Modal, title="Solicitação de Set"):
    nome = discord.ui.TextInput(label="Nome no jogo")
    user_id = discord.ui.TextInput(label="ID")
    recrutador = discord.ui.TextInput(label="Nome do recrutador")

    async def on_submit(self, interaction: discord.Interaction):
        canal = bot.get_channel(CANAL_APROVACAO)

        embed = discord.Embed(title="📋 Nova solicitação de set", color=0x2ecc71)
        embed.add_field(name="Usuário", value=interaction.user.mention, inline=False)
        embed.add_field(name="Nome no jogo", value=self.nome.value, inline=True)
        embed.add_field(name="ID", value=self.user_id.value, inline=True)
        embed.add_field(name="Recrutador", value=self.recrutador.value, inline=False)

        view = AprovarView(interaction.user, self.nome.value, self.user_id.value)

        await canal.send(embed=embed, view=view)
        await interaction.response.send_message(
            "✅ Solicitação enviada para aprovação.",
            ephemeral=True
        )

class AprovarView(discord.ui.View):
    def __init__(self, membro, nome, user_id):
        super().__init__(timeout=None)
        self.membro = membro
        self.nome = nome
        self.user_id = user_id

    async def permitido(self, interaction):
        return any(r.id in CARGOS_APROVADORES for r in interaction.user.roles)

    @discord.ui.button(label="✅ Aprovar", style=discord.ButtonStyle.green)
    async def aprovar(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not await self.permitido(interaction):
            await interaction.response.send_message("❌ Sem permissão", ephemeral=True)
            return

        await self.membro.edit(nick=f"{self.nome} | {self.user_id}")
        await self.membro.add_roles(interaction.guild.get_role(CARGO_MEMBRO))

        await interaction.response.send_message("✅ Set aprovado")
        await self.membro.send("🎉 Seu set foi aprovado!")

    @discord.ui.button(label="❌ Rejeitar", style=discord.ButtonStyle.red)
    async def rejeitar(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not await self.permitido(interaction):
            await interaction.response.send_message("❌ Sem permissão", ephemeral=True)
            return

        await interaction.response.send_message("❌ Set rejeitado")
        await self.membro.send("❌ Seu set foi rejeitado.")
@bot.command()
async def painel(ctx):
    if ctx.channel.id != CANAL_SOLICITAR:
        await ctx.send("❌ Use este comando no canal correto.")
        return

    await ctx.send(
        "**Clique no botão abaixo para solicitar seu set**",
        view=SolicitarView()
    )


bot.run(TOKEN)

