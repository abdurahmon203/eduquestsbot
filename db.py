import aiosqlite

DB_PATH = "eduquests.db"


async def create_tables():
    async with aiosqlite.connect(DB_PATH) as conn:

        await conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_id INTEGER UNIQUE,
            first_name TEXT,
            language TEXT DEFAULT 'en',
            score INTEGER DEFAULT 0
        )
        """)

        await conn.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE
        )
        """)

        await conn.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER,
            question TEXT UNIQUE,
            option1 TEXT,
            option2 TEXT,
            option3 TEXT,
            correct TEXT
        )
        """)

        await conn.commit()


async def register_user(tg_id, name):
    async with aiosqlite.connect(DB_PATH) as conn:
        await conn.execute(
            """
            INSERT OR IGNORE INTO users (telegram_id, first_name)
            VALUES (?, ?)
        """,
            (tg_id, name),
        )
        await conn.commit()


async def set_lang(tg_id, lang):
    async with aiosqlite.connect(DB_PATH) as conn:
        await conn.execute(
            """
            UPDATE users SET language=?
            WHERE telegram_id=?
        """,
            (lang, tg_id),
        )
        await conn.commit()


async def get_lang(tg_id):
    async with aiosqlite.connect(DB_PATH) as conn:
        async with conn.execute(
            """
            SELECT language FROM users WHERE telegram_id=?
        """,
            (tg_id,),
        ) as cur:
            row = await cur.fetchone()
            return row[0] if row else "en"


async def add_score(tg_id, score):
    async with aiosqlite.connect(DB_PATH) as conn:
        await conn.execute(
            """
            UPDATE users SET score = score + ?
            WHERE telegram_id=?
        """,
            (score, tg_id),
        )
        await conn.commit()


async def get_top():
    async with aiosqlite.connect(DB_PATH) as conn:
        async with conn.execute("""
            SELECT first_name, score
            FROM users
            ORDER BY score DESC
            LIMIT 10
        """) as cur:
            return await cur.fetchall()


async def get_categories():
    async with aiosqlite.connect(DB_PATH) as conn:
        async with conn.execute("SELECT * FROM categories") as cur:
            return await cur.fetchall()


async def get_questions(cat_id):
    async with aiosqlite.connect(DB_PATH) as conn:
        async with conn.execute(
            """
            SELECT * FROM questions
            WHERE category_id=?
            LIMIT 10
        """,
            (cat_id,),
        ) as cur:
            return await cur.fetchall()


async def seed_data():
    async with aiosqlite.connect(DB_PATH) as conn:

        categories = [
            "Math",
            "Geography",
            "History",
            "Science",
            "Programming",
            "General",
        ]

        for c in categories:
            await conn.execute(
                """
                INSERT OR IGNORE INTO categories(name)
                VALUES (?)
            """,
                (c,),
            )

        await conn.commit()

        cur = await conn.execute("SELECT id,name FROM categories")
        rows = await cur.fetchall()
        cat = {r[1]: r[0] for r in rows}

        questions = [
            (cat["Math"], "2+2=?", "3", "4", "5", "4"),
            (cat["Math"], "5×6=?", "30", "25", "35", "30"),
            (cat["Math"], "12÷3=?", "3", "4", "5", "4"),
            (cat["Math"], "9−4=?", "3", "5", "6", "5"),
            (cat["Math"], "7+8=?", "14", "15", "16", "15"),
            (cat["Math"], "6×7=?", "42", "36", "48", "42"),
            (cat["Math"], "15÷5=?", "2", "3", "4", "3"),
            (cat["Math"], "10−3=?", "6", "7", "8", "7"),
            (cat["Math"], "8+9=?", "16", "17", "18", "17"),
            (cat["Math"], "3×4=?", "10", "11", "12", "12"),
            (
                cat["Geography"],
                "Capital of Germany?",
                "Berlin",
                "Paris",
                "Rome",
                "Berlin",
            ),
            (
                cat["Geography"],
                "Capital of China?",
                "Beijing",
                "Tokyo",
                "Seoul",
                "Beijing",
            ),
            (
                cat["Geography"],
                "Largest continent?",
                "Asia",
                "Africa",
                "Europe",
                "Asia",
            ),
            (
                cat["Geography"],
                "Capital of Canada?",
                "Ottawa",
                "Toronto",
                "Vancouver",
                "Ottawa",
            ),
            (
                cat["Geography"],
                "Ocean between Africa and Australia?",
                "Indian",
                "Atlantic",
                "Pacific",
                "Indian",
            ),
            (
                cat["Geography"],
                "Capital of Turkey?",
                "Ankara",
                "Istanbul",
                "Baku",
                "Ankara",
            ),
            (cat["Geography"], "Capital of Italy?", "Rome", "Milan", "Venice", "Rome"),
            (
                cat["Geography"],
                "Capital of Spain?",
                "Madrid",
                "Barcelona",
                "Seville",
                "Madrid",
            ),
            (
                cat["Geography"],
                "Capital of Egypt?",
                "Cairo",
                "Alexandria",
                "Giza",
                "Cairo",
            ),
            (
                cat["Geography"],
                "Capital of Brazil?",
                "Brasilia",
                "Rio",
                "Sao Paulo",
                "Brasilia",
            ),
            (cat["History"], "WW2 ended?", "1945", "1940", "1950", "1945"),
            (cat["History"], "WW1 started?", "1914", "1910", "1920", "1914"),
            (cat["History"], "Napoleon from?", "France", "Italy", "Spain", "France"),
            (
                cat["History"],
                "Hitler country?",
                "Germany",
                "Austria",
                "Poland",
                "Germany",
            ),
            (cat["History"], "USSR collapse?", "1991", "1989", "2000", "1991"),
            (
                cat["History"],
                "First US president?",
                "Washington",
                "Lincoln",
                "Obama",
                "Washington",
            ),
            (cat["History"], "Roman empire fall?", "476", "500", "300", "476"),
            (
                cat["History"],
                "Cold war sides?",
                "USA-USSR",
                "USA-China",
                "UK-France",
                "USA-USSR",
            ),
            (cat["History"], "Columbus year?", "1492", "1500", "1400", "1492"),
            (cat["History"], "WW1 end?", "1918", "1920", "1915", "1918"),
            (cat["Programming"], "Python is?", "Language", "Game", "Car", "Language"),
            (
                cat["Programming"],
                "HTML for?",
                "Structure",
                "Style",
                "Logic",
                "Structure",
            ),
            (cat["Programming"], "CSS for?", "Style", "Logic", "Data", "Style"),
            (cat["Programming"], "JS runs in?", "Browser", "TV", "Car", "Browser"),
            (
                cat["Programming"],
                "SQL used for?",
                "Database",
                "Game",
                "Music",
                "Database",
            ),
            (cat["Programming"], "Loop means?", "Repeat", "Stop", "Sleep", "Repeat"),
            (cat["Programming"], "Bug means?", "Error", "Feature", "Tool", "Error"),
            (cat["Programming"], "API means?", "Interface", "App", "Code", "Interface"),
            (cat["Programming"], "int is?", "Integer", "String", "Float", "Integer"),
            (cat["Programming"], "def means?", "Function", "Loop", "Print", "Function"),
            (cat["General"], "Sun rises from?", "East", "West", "North", "East"),
            (cat["General"], "Water formula?", "H2O", "CO2", "O2", "H2O"),
            (cat["General"], "Earth is?", "Planet", "Star", "Moon", "Planet"),
            (cat["General"], "Human legs?", "2", "4", "1", "2"),
            (cat["General"], "Sky color?", "Blue", "Green", "Red", "Blue"),
            (cat["General"], "Fish lives in?", "Water", "Air", "Land", "Water"),
            (cat["General"], "Fire is?", "Hot", "Cold", "Wet", "Hot"),
            (cat["General"], "Ice is?", "Cold", "Hot", "Dry", "Cold"),
            (cat["General"], "Bird can?", "Fly", "Swim", "Dig", "Fly"),
            (cat["General"], "Grass color?", "Green", "Blue", "Yellow", "Green"),
        ]

        for q in questions:
            await conn.execute(
                """
                INSERT OR IGNORE INTO questions
                (category_id,question,option1,option2,option3,correct)
                VALUES (?,?,?,?,?,?)
            """,
                q,
            )

        await conn.commit()
