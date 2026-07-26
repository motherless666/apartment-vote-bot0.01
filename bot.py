import discord
from discord.ext import commands
import json
import os


TOKEN = "твой токен"


intents = discord.Intents.default()
intents.message_content = True


bot = commands.Bot(
    command_prefix="!",
    intents=intents
)


# ======================
# Работа с JSON
# ======================

def get_file():

    return os.path.join(
        os.path.dirname(__file__),
        "apartments.json"
    )


def load_apartments():

    with open(
        get_file(),
        "r",
        encoding="utf-8"
    ) as f:

        return json.load(f)



def save_apartments(data):

    with open(
        get_file(),
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            indent=4,
            ensure_ascii=False
        )


# ======================
# Показ квартир
# ======================

@bot.command()
async def квартиры(ctx):

    apartments = load_apartments()


    for apt in apartments:

        embed = discord.Embed(
            title=f"🏠 {apt['name']}",
            description=f"""
📍 Адрес:
{apt['address']}

💰 Цена:
{apt['price']} BYN

📐 Площадь:
{apt['size']} м²

👍 Голоса:
{apt['votes']}

🔗 Объявление:
{apt.get('link', 'Нет ссылки')}
""",
            color=0x00ff00
        )


        photo = apt.get("photo", "")


        if photo.startswith("http"):

            embed.set_image(
                url=photo
            )


        view = discord.ui.View()



        # ===== Кнопка голосования =====

        vote_button = discord.ui.Button(
            label="👍 Голосовать",
            style=discord.ButtonStyle.green
        )


        async def vote(
            interaction,
            apartment_id=apt["id"]
        ):

            apartments = load_apartments()

            user_id = interaction.user.id


            for apartment in apartments:


                if apartment["id"] == apartment_id:


                    if "voters" not in apartment:

                        apartment["voters"] = []



                    if user_id in apartment["voters"]:


                        await interaction.response.send_message(
                            "❌ Вы уже голосовали за эту квартиру!",
                            ephemeral=True
                        )

                        return



                    apartment["voters"].append(
                        user_id
                    )


                    apartment["votes"] += 1



                    save_apartments(
                        apartments
                    )


                    await interaction.response.send_message(
                        "✅ Ваш голос учтён!",
                        ephemeral=True
                    )

                    return



        vote_button.callback = vote


        view.add_item(
            vote_button
        )



        # ===== Кнопка объявления =====

        link = apt.get("link")


        if link:


            link_button = discord.ui.Button(
                label="🔗 Открыть объявление",
                style=discord.ButtonStyle.link,
                url=link
            )


            view.add_item(
                link_button
            )



        await ctx.send(
            embed=embed,
            view=view
        )



# ======================
# Добавить квартиру
# ======================

@bot.command()
@commands.has_permissions(administrator=True)
async def добавитьквартиру(ctx):


    def check(m):

        return m.author == ctx.author



    questions = [
        "🏠 Название квартиры:",
        "📍 Адрес:",
        "💰 Цена:",
        "📐 Площадь:",
        "🖼 Ссылка на фото:",
        "🔗 Ссылка на объявление:"
    ]


    answers = []


    for q in questions:

        await ctx.send(q)


        msg = await bot.wait_for(
            "message",
            check=check,
            timeout=120
        )


        answers.append(
            msg.content
        )



    apartments = load_apartments()



    new_id = max(
        [
            a["id"]
            for a in apartments
        ],
        default=0
    ) + 1



    new_apartment = {

        "id": new_id,

        "name": answers[0],

        "address": answers[1],

        "price": answers[2],

        "size": answers[3],

        "photo": answers[4],

        "link": answers[5],

        "votes": 0,

        "voters": []

    }



    apartments.append(
        new_apartment
    )


    save_apartments(
        apartments
    )


    await ctx.send(
        f"✅ Квартира №{new_id} добавлена!"
    )



# ======================
# Удалить квартиру
# ======================

@bot.command()
@commands.has_permissions(administrator=True)
async def удалитьквартиру(
    ctx,
    apartment_id:int
):

    apartments = load_apartments()



    new_list = [

        a for a in apartments

        if a["id"] != apartment_id

    ]



    if len(new_list) == len(apartments):

        await ctx.send(
            "❌ Квартира с таким ID не найдена."
        )

        return



    save_apartments(
        new_list
    )


    await ctx.send(
        f"🗑 Квартира №{apartment_id} удалена."
    )



# ======================
# Итоги
# ======================

@bot.command()
async def итоги(ctx):

    apartments = load_apartments()


    apartments.sort(
        key=lambda x:x["votes"],
        reverse=True
    )


    text = "🏆 **Рейтинг квартир**\n\n"



    for i, apt in enumerate(
        apartments,
        start=1
    ):

        text += (
            f"{i}. 🏠 {apt['name']} "
            f"— 👍 {apt['votes']}\n"
        )



    await ctx.send(
        text
    )



# ======================
# Список ID
# ======================

@bot.command()
async def список(ctx):

    apartments = load_apartments()


    text = "📋 **Квартиры:**\n\n"


    for apt in apartments:

        text += (
            f"ID {apt['id']} — {apt['name']}\n"
        )


    await ctx.send(text)



# ======================
# Запуск
# ======================

@bot.event
async def on_ready():

    print(
        f"Бот запущен: {bot.user}"
    )



bot.run(TOKEN)