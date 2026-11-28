"""Ōquv ōyinlari katalogi. Mantiq: static/js/games.js va static/js/games-extra.js"""

GAMES = [
    {
        "slug": "robot", "icon": "🤖", "color": "purple", "levels": 8, "chapter": "01-algoritmlar",
        "title": {"uz": "Robot yōli", "ru": "Путь робота", "en": "Robot path"},
        "topic": {"uz": "Algoritm va sikllar", "ru": "Алгоритмы и циклы", "en": "Algorithms and loops"},
        "description": {
            "uz": "Buyruqlardan dastur tuzing va robotni yulduzga olib boring.",
            "ru": "Составьте программу из команд и доведите робота до звезды.",
            "en": "Build a program from commands and guide the robot to the star.",
        },
    },
    {
        "slug": "parsons", "icon": "🧱", "color": "teal", "levels": 6, "chapter": "01-algoritmlar",
        "title": {"uz": "Kodni yiḡ", "ru": "Собери код", "en": "Build the code"},
        "topic": {"uz": "Algoritm tartibi", "ru": "Порядок алгоритма", "en": "Algorithm order"},
        "description": {
            "uz": "Aralaşib ketgan kod qatorlarini tōḡri tartibga keltiring va çekinişni tōḡrilang.",
            "ru": "Расставьте перепутанные строки кода по порядку и настройте отступы.",
            "en": "Put the shuffled lines of code in the right order and fix the indentation.",
        },
    },
    {
        "slug": "types", "icon": "🧺", "color": "green", "levels": 3, "chapter": "02-ozgaruvchilar",
        "title": {"uz": "Turlarni tut", "ru": "Поймай тип", "en": "Catch the type"},
        "topic": {"uz": "Ma’lumot turlari", "ru": "Типы данных", "en": "Data types"},
        "description": {
            "uz": "Tuşayotgan qiymatlarni tōḡri savatga soling: int, float, str yoki bool.",
            "ru": "Отправляйте падающие значения в нужную корзину: int, float, str или bool.",
            "en": "Send falling values to the right basket: int, float, str, or bool.",
        },
    },
    {
        "slug": "memory", "icon": "🃏", "color": "blue", "levels": 4, "chapter": "02-ozgaruvchilar",
        "title": {"uz": "Xotira kartalari", "ru": "Карточки памяти", "en": "Memory cards"},
        "topic": {"uz": "Ōzgaruvçilar va atamalar", "ru": "Переменные и термины", "en": "Variables and terms"},
        "description": {
            "uz": "Kartalarni oçib, juftini toping: tuşunça va uning misoli.",
            "ru": "Открывайте карточки и находите пары: понятие и его пример.",
            "en": "Flip the cards and find pairs: a concept and its example.",
        },
    },
    {
        "slug": "trace", "icon": "🔍", "color": "indigo", "levels": 12, "chapter": "02-ozgaruvchilar",
        "title": {"uz": "Kod natijasini top", "ru": "Угадай вывод", "en": "Predict the output"},
        "topic": {"uz": "Kodni ōqiş", "ru": "Чтение кода", "en": "Reading code"},
        "description": {
            "uz": "Kod nima çiqarişini taxmin qiling va xotira qutilarida bajarilişini kuzating.",
            "ru": "Угадайте, что выведет код, и посмотрите выполнение в ячейках памяти.",
            "en": "Guess what the code prints and watch it run in memory boxes.",
        },
    },
    {
        "slug": "gates", "icon": "🚦", "color": "amber", "levels": 5, "chapter": "03-shartlar",
        "title": {"uz": "Şart darvozasi", "ru": "Врата условий", "en": "Condition gates"},
        "topic": {"uz": "Şartlar va mantiq", "ru": "Условия и логика", "en": "Conditions and logic"},
        "description": {
            "uz": "Har bir qiymat uçun şart True yoki False ekanini tezda aniqlang.",
            "ru": "Быстро определите, истинно ли условие для каждого значения.",
            "en": "Quickly decide whether the condition is True or False for each value.",
        },
    },
    {
        "slug": "range", "icon": "🔁", "color": "purple", "levels": 6, "chapter": "04-sikllar",
        "title": {"uz": "Sikl ustasi", "ru": "Мастер циклов", "en": "Loop master"},
        "topic": {"uz": "for va range()", "ru": "for и range()", "en": "for and range()"},
        "description": {
            "uz": "range() parametrlarini tanlab, kerakli sonlar ketma-ketligini hosil qiling.",
            "ru": "Подберите параметры range(), чтобы получить нужную последовательность.",
            "en": "Choose range() parameters to produce the target sequence of numbers.",
        },
    },
    {
        "slug": "index", "icon": "🎯", "color": "rose", "levels": 6, "chapter": "05-royxatlar",
        "title": {"uz": "Indeks ovçisi", "ru": "Охотник за индексами", "en": "Index hunter"},
        "topic": {"uz": "Rōyxatlar", "ru": "Списки", "en": "Lists"},
        "description": {
            "uz": "Kodda qaysi element olinişini toping va tōḡri katakni bosing.",
            "ru": "Определите, какой элемент берёт код, и нажмите на нужную ячейку.",
            "en": "Work out which element the code picks and click the right cell.",
        },
    },
    {
        "slug": "funcs", "icon": "⚙️", "color": "teal", "levels": 6, "chapter": "06-funksiyalar",
        "title": {"uz": "Funksiyani top", "ru": "Найди функцию", "en": "Find the function"},
        "topic": {"uz": "Funksiyalar", "ru": "Функции", "en": "Functions"},
        "description": {
            "uz": "Kiriş va çiqiş misollariga qarab, maşina içidagi funksiyani aniqlang.",
            "ru": "По примерам входа и выхода определите функцию внутри машины.",
            "en": "Look at input/output examples and figure out the function inside the machine.",
        },
    },
    {
        "slug": "turtle", "icon": "🐢", "color": "green", "levels": 6, "chapter": "07-grafika",
        "title": {"uz": "Toşbaqa rassom", "ru": "Черепаха-художник", "en": "Turtle artist"},
        "topic": {"uz": "Grafika", "ru": "Графика", "en": "Graphics"},
        "description": {
            "uz": "forward(), left() va for siklidan foydalanib namunadagi şaklni çizing.",
            "ru": "Нарисуйте фигуру по образцу с помощью forward(), left() и for.",
            "en": "Draw the target shape with forward(), left(), and a for loop.",
        },
    },
    {
        "slug": "bug", "icon": "🐞", "color": "rose", "levels": 8, "chapter": "08-loyihalar",
        "title": {"uz": "Xato ovçisi", "ru": "Охотник за багами", "en": "Bug hunter"},
        "topic": {"uz": "Xatolarni topiş", "ru": "Поиск ошибок", "en": "Debugging"},
        "description": {
            "uz": "Har bir dasturda bitta xato yaşiringan. Xatoli qatorni bosing.",
            "ru": "В каждой программе спрятана одна ошибка. Нажмите на неё.",
            "en": "Every program hides one bug. Click the broken line.",
        },
    },
    {
        "slug": "dict", "icon": "🔑", "color": "amber", "levels": 5, "chapter": "10-lugatlar",
        "title": {"uz": "Luḡat kaliti", "ru": "Ключ словаря", "en": "Dictionary key"},
        "topic": {"uz": "Luḡatlar va tōplamlar", "ru": "Словари и множества", "en": "Dictionaries and sets"},
        "description": {
            "uz": "Luḡat va tōplam bilan işlaydigan kod nima çiqarişini toping: kalitlar, get(), in, &, |.",
            "ru": "Определите, что выведет код со словарями и множествами: ключи, get(), in, &, |.",
            "en": "Work out what code with dicts and sets prints: keys, get(), in, &, |.",
        },
    },
    {
        "slug": "crossword", "icon": "✏️", "color": "indigo", "levels": 5, "chapter": "09-malumotnoma", "fun": True,
        "title": {"uz": "Krossvord", "ru": "Кроссворд", "en": "Crossword"},
        "topic": {"uz": "Dasturlaş atamalari", "ru": "Термины программирования", "en": "Programming terms"},
        "description": {
            "uz": "Savollarga javob berib, dasturlaş atamalari krossvordini yeçing.",
            "ru": "Отвечайте на вопросы и разгадайте кроссворд из терминов программирования.",
            "en": "Answer the clues and solve a crossword of programming terms.",
        },
    },
    {
        "slug": "wordsearch", "icon": "🔤", "color": "amber", "levels": 4, "chapter": "09-malumotnoma", "fun": True,
        "title": {"uz": "Sōz qidiriş", "ru": "Поиск слов", "en": "Word search"},
        "topic": {"uz": "Kalit sōzlar", "ru": "Ключевые слова", "en": "Keywords"},
        "description": {
            "uz": "Harflar orasiga yaşiringan Python kalit sōzlarini toping.",
            "ru": "Найдите ключевые слова Python, спрятанные среди букв.",
            "en": "Find the Python keywords hidden among the letters.",
        },
    },
]

GAMES_BY_SLUG = {game["slug"]: game for game in GAMES}
