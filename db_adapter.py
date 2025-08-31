import aiosqlite

async def top_up_limits_db(db_path: str, public_id: str, amount: int):
    public_id = public_id.strip()
    async with aiosqlite.connect(db_path) as conn:
        cur = await conn.cursor()
        # Ищем пользователя по public_id (без учета регистра)
        await cur.execute(
            "SELECT user_id FROM subscribers WHERE LOWER(public_id) = LOWER(?)",
            (public_id,)
        )
        row = await cur.fetchone()
        if not row:
            return False, None

        user_id = row[0]
        # Пополняем лимиты
        await cur.execute(
            "UPDATE subscribers SET limits = limits + ? WHERE user_id = ?",
            (int(amount), user_id)
        )
        await conn.commit()
        return True, user_id
