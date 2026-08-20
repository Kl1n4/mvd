import asyncio
import logging
import random
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder



QUESTIONS_UK_EASY = [
    {
        "text": "Если гражданин после двух требований остановиться не делает этого, по какой статье будет наказание?",
        "options": [
            ("5.8", True),
            ("4.2", False),
            ("4.5", False),
            ("19.9", False)
        ],
        "explain": "Статья 5.8. Неоднократное неповиновение законному распоряжению или требованию служащего полиции... Арест сроком на 2 года."
    },

    {
        "text": "Если гражданин незаконно пробрался на парковку МВД, какая это будет статья?",
        "options": [
            ("7.5", False),
            ("6.7", False),
            ("1.3", False),
            ("6.8", True)
        ],
        "explain": "Статья 6.8. Самовольное проникновение на охраняемый в установленном порядке объект. Штраф - 10.000 рублей или арест сроком на 2 года."
    },
    {
        "text": "Если гражданин ударил вас, но сказал что случилась судорога, имеешь ли ты право снять розыск?",
        "options": [
            ("Не могу.", False),
            ("Только если разрешит старший по званию.", False),
            ("Нужно обязательно снять розыск.", False),
            ("Могу по СЖ.", True)
        ],
        "explain": "Статья 5.3. Один удар может быть мисскликом, сотруднику разрешается освободить нарушителя."
    },
    {
        "text": "Если гражданин открывает двери патрульного авто ради забавы, какая это статья?",
        "options": [
            ("5.7", True),
            ("19.1", False),
            ("5.5", False),
            ("5.9", False)
        ],
        "explain": "Статья 5.7. Провокационные действия в отношении сотрудников государственных структур... Штраф - 50.000 рублей или арест сроком до 2 лет."
    },
    {
        "text": "Если гражданин крикнул толпе полицейских: 'Му##ра го###ны', какая это статья?",
        "options": [
            ("Это нарушение ВПС.", False),
            ("5.5", False),
            ("4.3", False),
            ("5.6", True)
        ],
        "explain": "Статья 5.6. Публичное оскорбление или неоднократное проявление неуважения к представителям власти... Штраф - 25.000 рублей или арест сроком на 2 года."
    },
    {
        "text": "Если два гражданина на БУ рынке играют в монетку, какая это статья?",
        "options": [
            ("Не запрещено.", False),
            ("5.6", False),
            ("6.7", False),
            ("7.5", True)
        ],
        "explain": "Статья 7.5. Организация, проведение азартных игр в любой форме в общественных местах. Штраф - 50.000 рублей или арест сроком на 2 года."
    },
    {
        "text": "Если гражданин избил другого гражданина до предсмертного состояния, какая это статья?",
        "options": [
            ("4.1", False),
            ("4.2", True),
            ("5.3", False),
            ("Нет ответа", False)
        ],
        "explain": "Статья 4.2. Умышленное нанесение особо тяжких телесных повреждений... Арест сроком на 2 года."
    },
    {
        "text": "Если гражданин напал на военнослужащего, какая это статья?",
        "options": [
            ("4.4", False),
            ("3.2", False),
            ("Нет ответа", False),
            ("5.3", True)
        ],
        "explain": "Статья 5.3. Посягательство на жизнь и здоровье сотрудника полиции, военнослужащего или работника инкассации. Арест сроком от 3 до 6 лет."
    },
    {
        "text": "Если во время конвоирования нарушитель предлагает вам 100 'Шоколадок', по какой статье будет наказание?",
        "options": [
            ("4.1", False),
            ("3.1", False),
            ("3.2", False),
            ("5.2", True)
        ],
        "explain": "Статья 5.2. Дача взятки должностному лицу лично или через посредника... Арест сроком на 3 года."
    },
    {
        "text": "Если водитель ездит за патрульным авто в течение минуты, можешь ли ты задержать его?",
        "options": [
            ("Могу, если авто в черном цвете и тонировке.", False),
            ("Не могу.", True)
        ],
        "explain": "Статья 5.7.1 Длительным преследование сотрудников правоохранительных органов считается в случае, если таковое преследование длится в ТЕЧЕНИЕ ДВУХ И БОЛЕЕ РЕАЛЬНЫХ МИНУТ."
    },
    {
        "text": "Верна ли формулировка: \"Гражданин нарушил 5.8 УК РП.\"?",
        "options": [
            ("Да, верна", False),
            ("Нет, не верна", True),
        ],
        "explain": "УК можно совершить, так как в УК прописаны лишь действия за которые следует наказания. Прямого запрета на совршение действий нет."
    },
    {
        "text": "Чему равна 1 звезда розыска в рамках РП?",
        "options": [
            ("Одному дню", False),
            ("Одному часу", False),
            ("Одному году", True),
            ("Десяти минутам", False)
        ],
        "explain": "Статья 3.2. 1 год = 1 звезда розыска = 10 реальных минут."
    },
    {
        "text": "Если гражданин пришел самовольно сдаться, можешь ли ты НЕ сокращать ему срок?",
        "options": [
            ("Да, ведь никто его нарушать не заставлял", False),
            ("Да, все так делают", False),
            ("Нет, я обязан снять одну звезду", True)
        ],
        "explain": "Статья 2.1. Если гражданин явился с повинной, то в таком случае накладывается штраф в размере 20.000 рублей и срок ареста сокращается на 1 год (-1 год от имеющегося срока)."
    },
    {
        "text": "Если гражданин забрался на крышу авто МВД и начинает его бить, по какой статье УК последует наказание?",
        "options": [
            ("5.9", True),
            ("5.7", False),
            ("6.1", False),
            ("5.8", False)
        ],
        "explain": "Статья 5.9. Умышленное уничтожение, ПОВРЕЖДЕНИЕ ИМУЩЕСТВА правоохранительных и прочих государственных организаций. Штраф - 50.000 рублей или арест сроком на 2 года."
    }
]

QUESTIONS_UK_MEDIUM = [
    {
        "text": "Если ты при 5-и коллегах назвал сотрудника БОР по нику, какую статью УК ты совершил?",
        "options": [
            ("5.11", True),
            ("5.10", False),
            ("6.7", False),
            ("5.8", False)
        ],
        "explain": "Статья 5.11. Разглашение секретных данных или любых сведений о предстоящих операциях, именах, должностях и занимаемых постах служащих государственных организаций. Арест сроком до 3 лет."
    },
    {
        "text": "Если при уходе от погони, гражданин сбил двух людей, будет ли какое-то наказание за это?",
        "options": [
            ("Да, по 5.8", False),
            ("Не будет", False),
            ("Да, по 5.8.2", True),
            ("Нет, но будет по 4.2", False)
        ],
        "explain": "Статья 5.8.2. Уход от правоохранительных органов, СОПУТСТВУЮЩИЙ ПРИЧИНЕНИЕМ ТЕЛЕСНЫХ ПОВРЕЖДЕНИЙ СРЕДНЕЙ И ВЫШЕ ТЯЖЕСТИ ПО ОТНОШЕНИЮ К ГРАЖДАНСКОМУ ЛИЦУ. Арест сроком на 4 года."
    },
    {
        "text": "Какая(-ие) статьи дадут срок ареста на 2 года?",
        "options": [
            ("5.7", False),
            ("4.1", False),
            ("5.8", True),
            ("5.3", False)
        ],
        "explain": "5.7 - ДО 2-ух лет. 4.1 - на 1 год. 5.8 НА 2 года. 5.3 от 3 до 6 лет."
    },
    {
        "text": "Если гражданин открыто носит патроны от АК-47, попадают ли его действия под какую-то статью?",
        "options": [
            ("Нет.", False),
            ("Да, 6.9", True),
            ("Да, 5.8", False),
            ("Да, 6.10", False)
        ],
        "explain": "Статья 6.9. Приобретение, передача, сбыт, хранение, перевозка, продажа, использование или НОШЕНИЕ огнестрельного оружия, его основных частей, БОЕПРИПАСОВ. Штраф - 20.000 рублей, а также арест сроком на 3 года."
    },
    {
        "text": "Если два гражданина дерутся, но летального исхода не произошло, какая статья описывает эти действия?",
        "options": [
            ("4.2", False),
            ("4.1", True),
            ("5.3", False),
            ("6.8", False)
        ],
        "explain": "Статья 4.1. Умышленное причинение вреда здоровью человека без летального исхода. Арест сроком на 1 год. (Нанесение вреда здоровью человека без летального исхода = избиение без доведения игрового персонажа до предсмертной анимации. )"
    },
    {
        "text": "Если гражданин представляется как сотрудник ДПС, что не является действительностью, по какой статье будет наказание?",
        "options": [
            ("Не является нарушением.", False),
            ("5.12", True),
            ("5.10", False),
            ("5.13", False)
        ],
        "explain": "Статья 5.12. Представление себя в качестве служащего государственной организации, если это не соответствует действительности. Штраф - 30.000 рублей или арест сроком на 1 год. "
    },
    {
        "text": "Если два гражданина на БУ рынке играют в монетку на 1 рубль, считается ли это за 7.5 УК?",
        "options": [
            ("Нет, сумма слишком маленькая", False),
            ("Нет, игра в монетку не нарушение", False),
            ("Да", True),
        ],
        "explain": "Сумма не важна, работает по принципу взятки."
    },
    {
        "text": "В соответствии с какой статьей все нелегальные вещи задержанного подлежат конфискации?",
        "options": [
            ("2.4", False),
            ("2.5", True),
            ("6.12", False),
            ("1.5", False)
        ],
        "explain": "Статья 2.5. Нелегальные предметы, обнаруженные у задержанного, подлежат конфискации."
    },
    {
        "text": "Если при погоне нарушитель врезался в другие автомобили гражданских, какая это статья УК?",
        "options": [
            ("Такой статьи нет", False),
            ("6.4", False),
            ("6.6", False),
            ("5.8.1", True)
        ],
        "explain": "Статья 5.8.1. Уход от правоохранительных органов, СОПУТСТВУЮЩИЙ НАНЕСЕНИЕ УЩЕРБА ИМУЩЕСТВУ ГРАЖДАНСКИМ ЛИЦАМ, частным предприятиям и муниципальным предприятиям. Арест сроком на 3 года."
    },
    {
        "text": "Если сотрудник ДПС отпустил в хлам пьяного водителя, а водитель сбил двух детей, протаранил автобус и улетел с моста, будет ли привлечен к уголовной ответственности сотрудник?",
        "options": [
            ("Нет, человеческий фактор", False),
            ("Нет, наказание будет только по КГС", False),
            ("Да, по 6.1", False),
            ("Да, по 5.13", True)
        ],
        "explain": "Статья 5.13. Халатность, то есть неисполнение или НЕНАДЛЕЖАЩЕЕ ИСПОЛНЕНИЕ ДОЛЖНОСТНЫМ ЛИЦОМ СВОИХ ОБЯЗАННОСТЕЙ вследствие недобросовестного или небрежного отношения к службе либо обязанностей по должности, ЕСЛИ ЭТО ПОВЛЕКЛО ПРИЧИНЕНИЕ КРУПНОГО УЩЕРБА ИЛИ СУЩЕСТВЕННОЕ НАРУШЕНИЕ ПРАВ И ЗАКОННЫХ ИНТЕРЕСОВ ГРАЖДАН или организаций. Арест сроком до 3 лет."
    },
]

QUESTIONS_UK_HARD = [
    {
        "text": "В какой статье УК говорится про хамство по отношению к сотруднику МВД? (Пример: 0.0)",
        "type": "text",
        "answer": "5.5",
        "explain": "Статья 5.5. Хамство, борзость, дерзость по отношению к сотруднику правоохранительных органов."
    },
    {
        "text": "Сколько лет ареста предусмотрено по статье 5.8.2? (Только число):",
        "type": "text",
        "answer": "4",
        "explain": "Статья 5.8.2. Арест сроком на 4 года."
    },
    {
        "text": "Какой размер штрафа предусмотрен по статье 5.6? (Пример: 100.000):",
        "type": "text",
        "answer": "25.000",
        "explain": "Статья 5.6. Штраф - 25.000 рублей или арест сроком на 2 года."
    },
    {
        "text": "",
        "type": "text",
        "answer": "4",
        "explain": "Статья 5.8.2. Арест сроком на 4 года."
    },
]

QUESTIONS_KOAP_EASY = [
    {
        "text": "Если человек проехал на красный свет, по какой статье ему грозит наказание?",
        "options": [
            ("9.1", False),
            ("7.1", True),
            ("17.2", False),
            ("19.9", False)
        ],
        "explain": "Статья 7.1. Проезд на красный сигнал светофора, а равно проезд на запрещающий жест регулировщика, или на жёлтый сигнал светофора при возможности совершить остановку, не повлекшую создание опасности для движения иных участников дорожного движения (см. 6.1 ПДД). Штраф - 20.000 рублей."
    },
    {
        "text": "Если водитель автобуса проедет 500 метров по встречной полосе, то какую статью КоАП'а может приписать сотрудник ГИБДД?",
        "options": [
            ("17.2", False),
            ("8.2", False),
            ("20.1", False),
            ("9.1", True)
        ],
        "explain": "Статья 9.1. Движение по полосе, предназначенной для встречного движения, в нарушение правил дорожного движения (см. 10.1 ПДД). Штраф - 50.000 рублей с лишением права на управление транспортным средством сроком до 2 лет."
    },
    {
        "text": "Увидев мимо проезжающую машину, ты заметил что у неё отсутствует государственный номер, о какой статье ты сразу вспомнишь?",
        "options": [
            ("5.3", True),
            ("6.8", False),
            ("5.4", False),
            ("12.2", False)
        ],
        "explain": "Статья 5.3. Управление транспортным средством, не зарегистрированным в установленном порядке... Штраф - 10.000 рублей."
    },
    {
        "text": "Если человек бегает голый у входа в здание МВД, то за какую статью ты можешь его задержать?",
        "options": [
            ("7.2", False),
            ("19.9", False),
            ("19.1", True),
            ("5.7", False)
        ],
        "explain": "Статья 19.1. Мелкое хулиганство, нарушение общественного порядка, выражающее явное неуважение к обществу... Штраф - до 10.000 рублей или административный арест 10 суток."
    },
    {
        "text": "Если вы засекли за гражданином нарушение, и после вашего однократного приказа прекратить это делать он отказался, то по какой статье он может понести наказание?",
        "options": [
            ("19.9", True),
            ("19.3", False),
            ("8.2", False),
            ("5.1", False)
        ],
        "explain": "Статья 19.9. Неповиновение законному распоряжению сотрудника полиции или военнослужащего. Штраф - 20.000 рублей или лишение права на управление транспортным средством сроком на 1 год, или административный арест до 20 суток."
    },
    {
        "text": "Если при измерении светопропускаемости лобового стекла, тауметр показал результат в 52%, по какой статье вы накажете водителя этого авто?",
        "options": [
            ("5.4", True),
            ("5.3", False),
            ("5.5", False),
            ("15.1", False)
        ],
        "explain": "Статья 5.4. Управление транспортным средством, на котором установлена тонировка, светопропускаемость которой менее 70% на боковых передних и лобовом стеклах... Штраф - 20.000 рублей."
    },
    {
        "text": "Если вы увидели как заряженная цешка даёт боком между рядами, по какой статье вы его накажете?",
        "options": [
            ("17.4", False),
            ("5.2", False),
            ("8.2", False),
            ("17.2", True)
        ],
        "explain": "Статья 17.2. Опасное вождение (см. 2.4 ПДД). Штраф - до 30.000 рублей с лишением права на управление транспортным средством сроком до 2 лет."
    },
    {
        "text": "Если вы увидели как автомобиль выехал на встречную полосу, за какую статью вы дадите наказание?",
        "options": [
            ("9.1", False),
            ("9.2", True),
            ("5.2", False),
            ("17.8", False)
        ],
        "explain": "Статья 9.2. Выезд на полосу, предназначенную для встречного движения, в нарушение правил дорожного движения (см. 10.1 ПДД). Штраф - 50.000 рублей."
    },
    {
        "text": "Если вы видите что автомобиль стоит на тротуаре, то за какую статью вы выпишите штраф?",
        "options": [
            ("4.1", False),
            ("11.1", True),
            ("8.9", False),
            ("11.3", False)
        ],
        "explain": "Статья 11.1. Остановка или стоянка транспортных средств на пешеходном переходе и ближе 5 метров перед ним, остановка или стоянка транспортных средств на тротуаре (см. 13.3 ПДД). Штраф - 10.000 рублей."
    },
    {
        "text": "После погони за нарушителем вы пробиваете его серию ВУ в базе данных и видите что у него не оплаченные штрафы на сумму 34.523 рубля, то по какой статье он понесет наказание?",
        "options": [
            ("17.2", False),
            ("17.4", True),
            ("17.5", False),
            ("17.6", False)
        ],
        "explain": "Статья 17.4. Управление механическим транспортным средством, имея неуплату штрафов на общую сумму от 10.000 до 50.000 рублей. Штраф - 30.000 рублей."
    },
    {
        "text": "За какую из нижеперечисленных статей грозит штраф более 19.000 тысяч рублей?",
        "options": [
            ("17.3", False),
            ("7.1", True),
            ("19.1", False),
            ("8.1", False)
        ],
        "explain": "Статья 17.3 - Предупреждение. Статья 7.1 - 20.000 рублей. Статья 19.1 - до 10.000 рублей. Статья 8.1 - предупреждение или 5.000 рублей."
    },
    {
        "text": "За какую из нижеперечисленных статей грозит лишение ВУ?",
        "options": [
            ("9.1", True),
            ("17.4", False),
            ("10.4", False),
            ("8.1", False)
        ],
        "explain": "Статья 9.1 - Лишение до 2-ух лет. Статья 17.4 - 30.000 рублей. Статья 10.4 - до 20.000 рублей. Статья 8.1 - предупреждение или 5.000 рублей."
    },
    {
        "text": "Какой из статей не существует?",
        "options": [
            ("7.3", True),
            ("5.10", False),
            ("17.6", False),
            ("18.5", False)
        ],
        "explain": ""
    },
    {
        "text": "Что говорится в статье 10.4?",
        "options": [
            ("Езда без ВУ", False),
            ("Выезд на газон", False),
            ("Препятствование обгону", True),
            ("Похищение человека", False)
        ],
        "explain": "Статья 10.4. Препятствование обгону (см. 12.3 ПДД). Штраф - 20.000 рублей."
    },
    {
        "text": "Какая последняя глава в КоАП'е?",
        "options": [
            ("20-ая", False),
            ("18-ая", False),
            ("19-ая", True),
            ("52-ая", False)
        ],
        "explain": "Последняя глава: 19."
    }
]
ALL_QUESTIONS = {
    "uk_easy": QUESTIONS_UK_EASY,
    "uk_medium": QUESTIONS_UK_MEDIUM,
    "uk_hard": QUESTIONS_UK_HARD,
    "koap_easy": QUESTIONS_KOAP_EASY,
#тут бля доделать нада
}

LEVEL_META = {
    "easy": {"count": 10},
    "medium": {"count": 10},
    "hard": {"count": 10},
}

CATEGORIES = {
    "uk": "Уголовный Кодекс",
    "koap": "КоАП",
    "zop": "ФЗоП",
    "kgs": "КГС",
}


DOC_LINKS = {
    "УК": "https://forum.gtaprovince.ru/topic/639258-ugolovnyy-kodeks-respubliki/",
    "КоАП": "https://forum.gtaprovince.ru/topic/639260-kodeks-ob-administrativnyh-pravonarusheniyah-respubliki",
    "ПДД": "https://forum.gtaprovince.ru/topic/639262-pravila-dorozhnogo-dvizheniya-respubliki",
    "ФЗоП": "https://forum.gtaprovince.ru/topic/1019531-federalnyy-zakon-o-policii/",
    "КГС": "https://forum.gtaprovince.ru/topic/1063021-kodeks-gosudarstvennoy-sluzhby/"
}
#ебать работа ебаного бота

TOKEN = "8614150004:AAEmJ4w81ioMWX6eOV0tRqDGN-q9wXjdkTY"

logging.basicConfig(level=logging.INFO)
bot = Bot(token=TOKEN)
dp = Dispatcher()


class QuizState(StatesGroup):
    category = State()
    level = State()
    question_idx = State()
    score = State()
    questions_list = State()
    current_correct = State()
    current_correct_text = State()
    current_explain = State()
    waiting_for_answer = State()



@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    builder = InlineKeyboardBuilder()
    builder.button(text="📝 Проверка знаний", callback_data="menu_quiz")
    builder.button(text="📚 Справочник", callback_data="menu_docs")
    builder.adjust(1)
    await message.answer("<b>Центр подготовки МВД</b>", reply_markup=builder.as_markup(), parse_mode="HTML")


@dp.callback_query(F.data == "menu_docs")
async def show_links(callback: types.CallbackQuery):
    builder = InlineKeyboardBuilder()
    for name, url in DOC_LINKS.items():
        builder.button(text=name, url=url)

    builder.button(text="⬅️ В меню", callback_data="main_menu")
    builder.adjust(1)

    await callback.message.edit_text("📚 <b>Документы:</b>",
                                     reply_markup=builder.as_markup(),
                                     parse_mode="HTML")

@dp.callback_query(F.data == "menu_quiz")
async def select_category(callback: types.CallbackQuery):
    builder = InlineKeyboardBuilder()
    cats = [("УК", "uk"), ("КоАП", "koap"), ("ФЗоП", "zop"), ("КГС", "kgs"),
            ("Ведение погони", "pogonya"), ("Основные моменты", "osn"), ("Разные ситуации", "sit")]
    for text, cd in cats:
        builder.button(text=text, callback_data=f"cat_{cd}")
    builder.button(text="⬅️ Назад", callback_data="main_menu")
    builder.adjust(2)
    await callback.message.edit_text("Выбери категорию:", reply_markup=builder.as_markup())


@dp.callback_query(F.data.startswith("cat_"))
async def select_level(callback: types.CallbackQuery, state: FSMContext):
    await state.update_data(category=callback.data.split("_")[1])
    builder = InlineKeyboardBuilder()
    builder.button(text="Легкий", callback_data="lvl_easy")
    builder.button(text="Средний", callback_data="lvl_medium")
    builder.button(text="Сложный", callback_data="lvl_hard")
    builder.button(text="⬅️ Назад", callback_data="menu_quiz")
    builder.adjust(1)
    await callback.message.edit_text("Уровень:", reply_markup=builder.as_markup())


@dp.callback_query(F.data.startswith("lvl_"))
async def start_test(callback: types.CallbackQuery, state: FSMContext):
    lvl = callback.data.split('_')[1]
    data = await state.get_data()
    limit = LEVEL_META.get(lvl, {"count": 10})["count"]

    all_questions = list(ALL_QUESTIONS.get(f"{data['category']}_{lvl}", []))
    random.shuffle(all_questions)
    questions = all_questions[:limit]

    await state.update_data(level=lvl, question_idx=0, score=0, questions_list=questions)
    await send_question(callback.message, state)



async def send_question(message: types.Message, state: FSMContext):
    data = await state.get_data()
    q_list = data.get('questions_list', [])
    idx = data.get('question_idx', 0)

    if idx >= len(q_list):
        await state.set_state(None)
        await message.edit_text(f"🏆 <b>Тест окончен!</b>\nРезультат: {data['score']} из {len(q_list)}",
                                parse_mode="HTML")
        return

    q = q_list[idx]
    await state.update_data(current_explain=q["explain"])

    if "options" in q:
        await state.set_state(None)
        options = list(q["options"])
        random.shuffle(options)
        correct_idx = next(i for i, opt in enumerate(options) if opt[1])
        await state.update_data(current_correct=correct_idx)

        builder = InlineKeyboardBuilder()
        for i, opt in enumerate(options):
            builder.button(text=opt[0], callback_data=f"ans_{i}")
        builder.adjust(1)

        await message.edit_text(f"<b>Вопрос {idx + 1}/{len(q_list)}:</b>\n\n{q['text']}",
                                reply_markup=builder.as_markup(), parse_mode="HTML")
    else:
        await state.update_data(current_correct_text=q["answer"])
        await state.set_state(QuizState.waiting_for_answer)
        await message.edit_text(f"<b>Вопрос {idx + 1}/{len(q_list)} (впишите ответ):</b>\n\n{q['text']}",
                                parse_mode="HTML")


@dp.callback_query(F.data.startswith("ans_"))
async def handle_ans(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    if int(callback.data.split("_")[1]) == data['current_correct']:
        await state.update_data(score=data['score'] + 1)
        text = "✅ <b>Правильно!</b>"
    else:
        text = f"❌ <b>Ошибка!</b>\n\n{data['current_explain']}"

    await callback.message.edit_text(text + "\n\n(Нажми 'Далее')",
                                     reply_markup=InlineKeyboardBuilder().button(text="Далее ➡️",
                                                                                 callback_data="next_q").as_markup(),
                                     parse_mode="HTML")


@dp.message(QuizState.waiting_for_answer)
async def check_text_answer(message: types.Message, state: FSMContext):
    data = await state.get_data()
    if message.text.strip().lower() == data['current_correct_text'].lower():
        await state.update_data(score=data['score'] + 1)
        ans_text = "✅ <b>Правильно!</b>"
    else:
        ans_text = f"❌ <b>Ошибка!</b> Правильный ответ: {data['current_correct_text']}\n\n{data['current_explain']}"

    builder = InlineKeyboardBuilder()
    builder.button(text="Далее ➡️", callback_data="next_q")
    await message.answer(ans_text, reply_markup=builder.as_markup(), parse_mode="HTML")


@dp.callback_query(F.data == "next_q")
async def next_q(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    await state.update_data(question_idx=data['question_idx'] + 1)
    await send_question(callback.message, state)


@dp.callback_query(F.data == "main_menu")
async def to_main(callback: types.CallbackQuery, state: FSMContext):
    await cmd_start(callback.message, state)


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())