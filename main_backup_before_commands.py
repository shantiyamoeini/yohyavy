
import os
import time
import sqlite3
import requests
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("BALE_TOKEN")
BASE_URL = f"https://tapi.bale.ai/bot{TOKEN}/"
DB_NAME = "bale_stats.db"


def db():
    return sqlite3.connect(DB_NAME, timeout=20)


def send_message(chat_id, text):
    try:
        requests.post(
            BASE_URL + "sendMessage",
            json={
                "chat_id": chat_id,
                "text": text
            },
            timeout=15
        ).raise_for_status()
    except Exception as error:
        print("SEND ERROR:", error)


def init_database():
    con = db()

    con.executescript("""
    CREATE TABLE IF NOT EXISTS groups (
        chat_id INTEGER PRIMARY KEY,
        title TEXT,
        first_seen INTEGER
    );

    CREATE TABLE IF NOT EXISTS group_members (
        chat_id INTEGER,
        user_id INTEGER,
        name TEXT,
        first_seen INTEGER,
        PRIMARY KEY (chat_id, user_id)
    );

    CREATE TABLE IF NOT EXISTS group_activity (
        chat_id INTEGER,
        user_id INTEGER,
        hour INTEGER,
        message_count INTEGER DEFAULT 0,
        PRIMARY KEY (chat_id, user_id, hour)
    );

    CREATE TABLE IF NOT EXISTS processed_updates (
        update_id INTEGER PRIMARY KEY
    );

    CREATE TABLE IF NOT EXISTS member_consents (
        chat_id INTEGER,
        user_id INTEGER,
        consented INTEGER DEFAULT 0,
        updated_at INTEGER,
        PRIMARY KEY (chat_id, user_id)
    );

    CREATE TABLE IF NOT EXISTS messages (
        message_id INTEGER,
        chat_id INTEGER,
        user_id INTEGER,
        message_text TEXT,
        timestamp INTEGER,
        PRIMARY KEY (chat_id, message_id)
    );

    CREATE TABLE IF NOT EXISTS member_analyses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id INTEGER,
        user_id INTEGER,
        analysis_json TEXT NOT NULL,
        message_count INTEGER,
        created_at INTEGER
    );

    CREATE TABLE IF NOT EXISTS group_analyses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id INTEGER,
        analysis_json TEXT NOT NULL,
        message_count INTEGER,
        created_at INTEGER
    );
    """)

    con.commit()
    con.close()


def get_offset():
    con = db()

    result = con.execute(
        "SELECT MAX(update_id) FROM processed_updates"
    ).fetchone()[0]

    con.close()

    return result + 1 if result is not None else None


def has_consent(con, chat_id, user_id):
    result = con.execute("""
        SELECT consented
        FROM member_consents
        WHERE chat_id = ? AND user_id = ?
    """, (chat_id, user_id)).fetchone()

    return result is not None and result[0] == 1


def handle_command(command, chat_id, user_id, name):
    con = db()
    now = int(time.time())

    try:
        if command == "/consent":
            con.execute("""
                INSERT INTO member_consents
                VALUES (?, ?, 1, ?)
                ON CONFLICT(chat_id, user_id)
                DO UPDATE SET
                    consented = 1,
                    updated_at = excluded.updated_at
            """, (chat_id, user_id, now))

            con.commit()

            send_message(
                chat_id,
                f"{name}: رضایت شما ثبت شد. پیام‌های متنی بعدی شما برای تحلیل ذخیره می‌شوند. برای توقف از /stop استفاده کنید."
            )

        elif command == "/stop":
            con.execute("""
                INSERT INTO member_consents
                VALUES (?, ?, 0, ?)
                ON CONFLICT(chat_id, user_id)
                DO UPDATE SET
                    consented = 0,
                    updated_at = excluded.updated_at
            """, (chat_id, user_id, now))

            con.commit()

            send_message(
                chat_id,
                f"{name}: ذخیره پیام‌های بعدی شما متوقف شد. داده‌های قبلی حذف نشده‌اند؛ برای حذف آن‌ها /delete_my_data را بفرستید."
            )

        elif command == "/delete_my_data":
            con.execute("""
                DELETE FROM messages
                WHERE chat_id = ? AND user_id = ?
            """, (chat_id, user_id))

            con.execute("""
                DELETE FROM member_analyses
                WHERE chat_id = ? AND user_id = ?
            """, (chat_id, user_id))

            con.execute("""
                DELETE FROM group_activity
                WHERE chat_id = ? AND user_id = ?
            """, (chat_id, user_id))

            con.execute("""
                DELETE FROM group_members
                WHERE chat_id = ? AND user_id = ?
            """, (chat_id, user_id))

            con.execute("""
                INSERT INTO member_consents
                VALUES (?, ?, 0, ?)
                ON CONFLICT(chat_id, user_id)
                DO UPDATE SET
                    consented = 0,
                    updated_at = excluded.updated_at
            """, (chat_id, user_id, now))

            # گزارش کلی گروه ممکن است اطلاعات این عضو را داشته باشد.
            con.execute("""
                DELETE FROM group_analyses
                WHERE chat_id = ?
            """, (chat_id,))

            con.commit()

            send_message(
                chat_id,
                f"{name}: پیام‌ها و تحلیل‌های ذخیره‌شده شما حذف شدند و رضایت شما لغو شد."
            )

    except Exception:
        con.rollback()
        raise

    finally:
        con.close()


def process_update(update):
    con = db()

    try:
        cursor = con.execute(
            "INSERT OR IGNORE INTO processed_updates VALUES (?)",
            (update["update_id"],)
        )

        if cursor.rowcount == 0:
            con.commit()
            return

        message = update.get("message", {})
        chat = message.get("chat", {})
        sender = message.get("from", {})

        if chat.get("type") not in ("group", "supergroup"):
            con.commit()
            return

        if not sender or sender.get("is_bot"):
            con.commit()
            return

        chat_id = chat.get("id")
        user_id = sender.get("id")

        if not chat_id or not user_id:
            con.commit()
            return

        title = chat.get("title", "گروه بدون نام")
        name = sender.get("first_name", "ناشناس")
        timestamp = message.get("date", int(time.time()))

        con.execute("""
            INSERT INTO groups VALUES (?, ?, ?)
            ON CONFLICT(chat_id)
            DO UPDATE SET title = excluded.title
        """, (chat_id, title, timestamp))

        text = message.get("text", "").strip()

        # پردازش فرمان‌ها
        if text:
            command = text.split()[0].split("@")[0].lower()

            if command in (
                "/consent",
                "/stop",
                "/delete_my_data"
            ):
                con.commit()
                con.close()
                handle_command(command, chat_id, user_id, name)
                return

        # بدون رضایت، اطلاعات شخصی ذخیره نمی‌شود.
        if not has_consent(con, chat_id, user_id):
            con.commit()
            return

        hour = timestamp // 3600

        con.execute("""
            INSERT INTO group_members
            VALUES (?, ?, ?, ?)
            ON CONFLICT(chat_id, user_id)
            DO UPDATE SET name = excluded.name
        """, (chat_id, user_id, name, timestamp))

        con.execute("""
            INSERT INTO group_activity
            VALUES (?, ?, ?, 1)
            ON CONFLICT(chat_id, user_id, hour)
            DO UPDATE SET message_count =
                message_count + 1
        """, (chat_id, user_id, hour))

        message_id = message.get("message_id")

        if text and message_id:
            con.execute("""
                INSERT OR IGNORE INTO messages
                VALUES (?, ?, ?, ?, ?)
            """, (
                message_id,
                chat_id,
                user_id,
                text,
                timestamp
            ))

        con.commit()

        print(f"Saved with consent: {title} | {name}")

    except Exception:
        con.rollback()
        raise

    finally:
        if con:
            con.close()


def main():
    if not TOKEN:
        raise ValueError("BALE_TOKEN is missing from .env")

    init_database()

    print("Bale AI bot started...")

    while True:
        try:
            params = {"timeout": 2}

            offset = get_offset()

            if offset is not None:
                params["offset"] = offset

            response = requests.get(
                BASE_URL + "getUpdates",
                params=params,
                timeout=15
            )

            response.raise_for_status()
            data = response.json()

            if not data.get("ok"):
                print("API ERROR:", data)
                time.sleep(3)
                continue

            for update in data.get("result", []):
                process_update(update)

        except KeyboardInterrupt:
            print("Bot stopped.")
            break

        except Exception as error:
            print("ERROR:", error)
            time.sleep(3)


if __name__ == "__main__":
    main()
