import discord
from discord.ext import commands
import requests
import os

# Настройки из переменных окружения
DISCORD_TOKEN = os.environ.get('DISCORD_TOKEN')
RENDER_URL = 'https://ordex-whitelist-api.onrender.com'
SECRET_KEY = os.environ.get('SECRET_KEY')
ADMIN_ID = int(os.environ.get('ADMIN_ID', '0'))

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

def is_admin(ctx):
    return ctx.author.id == ADMIN_ID

@bot.event
async def on_ready():
    print(f'✅ Бот {bot.user} запущен!')
    print(f'📡 API: {RENDER_URL}')
    print(f'👤 Админ: {ADMIN_ID}')

@bot.command(name='add')
async def add_user(ctx, nickname: str):
    if not is_admin(ctx):
        await ctx.send("❌ У тебя нет прав!")
        return
    
    try:
        response = requests.post(
            f'{RENDER_URL}/add',
            json={'key': SECRET_KEY, 'nickname': nickname},
            timeout=10
        )
        data = response.json()
        
        if data.get('success'):
            await ctx.send(f"✅ **Игрок `{nickname}` добавлен!**")
        else:
            await ctx.send(f"⚠️ {data.get('message', 'Ошибка')}")
    except Exception as e:
        await ctx.send(f"❌ Ошибка: {e}")

@bot.command(name='remove')
async def remove_user(ctx, nickname: str):
    if not is_admin(ctx):
        await ctx.send("❌ У тебя нет прав!")
        return
    
    try:
        response = requests.post(
            f'{RENDER_URL}/remove',
            json={'key': SECRET_KEY, 'nickname': nickname},
            timeout=10
        )
        data = response.json()
        
        if data.get('success'):
            await ctx.send(f"✅ **Игрок `{nickname}` удалён!**\nПри следующем запуске доступ будет запрещён.")
        else:
            await ctx.send(f"⚠️ {data.get('message', 'Ошибка')}")
    except Exception as e:
        await ctx.send(f"❌ Ошибка: {e}")

@bot.command(name='list')
async def list_users(ctx):
    if not is_admin(ctx):
        await ctx.send("❌ У тебя нет прав!")
        return
    
    try:
        response = requests.post(
            f'{RENDER_URL}/list',
            json={'key': SECRET_KEY},
            timeout=10
        )
        data = response.json()
        
        users = data.get('users', [])
        count = data.get('count', 0)
        
        if users:
            users_list = '\n'.join([f'• {user}' for user in users])
            embed = discord.Embed(
                title="📋 Вайтлист мода",
                description=f"**Всего: {count}**\n\n{users_list}",
                color=discord.Color.blue()
            )
            await ctx.send(embed=embed)
        else:
            await ctx.send("📋 Вайтлист пуст")
    except Exception as e:
        await ctx.send(f"❌ Ошибка: {e}")

@bot.command(name='check')
async def check_user(ctx, nickname: str):
    try:
        response = requests.get(f'{RENDER_URL}/whitelist', timeout=10)
        data = response.json()
        
        users = [u.lower() for u in data.get('users', [])]
        
        if nickname.lower() in users:
            await ctx.send(f"✅ `{nickname}` **в вайтлисте**")
        else:
            await ctx.send(f"❌ `{nickname}` **НЕ в вайтлисте**")
    except Exception as e:
        await ctx.send(f"❌ Ошибка: {e}")

@bot.command(name='help_mod')
async def help_command(ctx):
    embed = discord.Embed(
        title="🎮 Управление модом",
        color=discord.Color.green()
    )
    embed.add_field(name="!add <ник>", value="Добавить игрока", inline=False)
    embed.add_field(name="!remove <ник>", value="Удалить игрока", inline=False)
    embed.add_field(name="!list", value="Показать всех", inline=False)
    embed.add_field(name="!check <ник>", value="Проверить игрока", inline=False)
    await ctx.send(embed=embed)

if __name__ == '__main__':
    bot.run(DISCORD_TOKEN)
