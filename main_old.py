
import os
import time
import sqlite3
import requests

from dotenv import load_dotenv
from analysis import (
    analyze_member,
    get_latest_analysis,
    format_analysis
)

load_dotenv()

TOKEN = os.getenv("BALE_TOKEN")
BASE_URL = f"https://tapi.bale.ai/bot{TOKEN}/"
DB_NAME = "bale_stats.db"


def db():
    return sqlite3.connect(DB_NAME, timeout=20)


def send_message(chat_id, text):
    try:
        response = requests.post(
            BASE_URL + "sendMessage",
            json={"chat_id": chat_id, "text": text},
            timeout=15
        )
        response.raise_for_status()
        result = response.json()

        if not result.get("ok"):
            print("BALE SEND ERROR:", result)
            return False

        return True

    except Exception as error:
        print("SEND ERROR:", error)
        return False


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

    CREATE TABLE IF NOT EXISTS private_users (
        user_id INTEGER PRIMARY KEY,
        private_chat_id INTEGER NOT NULL,
        started_at INTEGER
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


def get_private_chat(user_id):
    con = db()

    try:
        row = con.execute("""
            SELECT private_chat_id
            FROM private_users
            WHERE user_id = ?
        """, (user_id,)).fetchone()

        return row[0] if row else None

    finally:
        con.close()


def save_consent(chat_id, user_id, value):
    con = db()

    try:
        con.execute("""
            INSERT INTO member_consents
            VALUES (?, ?, ?, ?)
            ON CONFLICT(chat_id, user_id)
            DO UPDATE SET
                consented = excluded.consented,
                updated_at = excluded.updated_at
        """, (chat_id, user_id, value, int(time.time())))

        con.commit()

    finally:
        con.close()


def delete_member_data(chat_id, user_id):
    con = db()

    try:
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

        save_value = (
            chat_id,
            user_id,
            0,
            int(time.time())
        )

        con.execute("""
            INSERT INTO member_consents
            VALUES (?, ?, ?, ?)
            ON CONFLICT(chat_id, user_id)
            DO UPDATE SET
                consented = 0,
                updated_at = excluded.updated_at
        """, save_value)

        # گزارش کلی گروه نیز ممکن است از پیام‌های این عضو تأثیر گرفته باشد.
        con.execute("""
            DELETE FROM group_analyses
            WHERE chat_id = ?
        """, (chat_id,))

        con.commit()

    except Exception:
        con.rollback()
        raise

    finally:
        con.close()


def get_latest_analysis_for_user(user_id):
    con = db()

    try:
        row = con.execute("""
            SELECT analysis_json, message_count, created_at
            FROM member_analyses
            WHERE user_id = ?
            ORDER BY created_at DESC, id DESC
            LIMIT 1
        """, (user_id,)).fetchone()

        if not row:
            return None

        import json

        return {
            "analysis": json.loads(row[0]),
            "message_count": row[1],
            "created_at": row[2]
        }

    finally:
        con.close()



def handle_private_message(message):
    chat = message.get("chat", {})
    sender = message.get("from", {})

    if not sender or sender.get("is_bot"):
        return

    user_id = sender.get("id")
    private_chat_id = chat.get("id")
    text = message.get("text", "").strip()

    if not user_id or not private_chat_id:
        return

    command = text.split()[0].split("@")[0].lower() if text else ""

    if command == "/start":
        con = db()

        try:
            con.execute("""
                INSERT INTO private_users
                VALUES (?, ?, ?)
                ON CONFLICT(user_id)
                DO UPDATE SET
                    private_chat_id = excluded.private_chat_id,
                    started_at = excluded.started_at
            """, (user_id, private_chat_id, int(time.time())))

            con.commit()
        finally:
            con.close()

        send_message(
            private_chat_id,
            "سلام! به آقای یحیوی خوش آمدید.\n\n"
            "من می‌توانم الگوهای ارتباطی پیام‌های خودتان را در گروه بررسی کنم.\n\n"
            "📌 راهنمای شروع:\n"
            "۱. در گروه دستور /consent را بزنید.\n"
            "۲. شرایط ذخیره و تحلیل پیام‌ها را بخوانید.\n"
            "۳. برای تأیید، /agree را بزنید.\n"
            "۴. پس از ذخیره حداقل ۱۰ پیام، در گروه /analyze_me را اجرا کنید.\n"
            "۵. نتیجه در همین گفتگوی خصوصی برایتان ارسال می‌شود.\n\n"
            "📚 دستورها:\n"
            "/help - راهنمای کامل\n"
            "/my_analysis - مشاهده آخرین تحلیل\n"
            "/stop - توقف ذخیره پیام‌ها\n"
            "/delete_my_data - حذف اطلاعات\n\n"
            "نکته: نتیجه تحلیل فقط برای خودتان ارسال می‌شود."
        )
        return

    if command == "/help":
        send_message(
            private_chat_id,
            "📚 راهنمای استفاده از بات\n\n"
            "برای تحلیل پیام‌ها:\n"
            "۱. در گروه /consent را بزنید.\n"
            "۲. شرایط را بخوانید و /agree را بزنید.\n"
            "۳. حداقل ۱۰ پیام در گروه ارسال کنید.\n"
            "۴. در گروه /analyze_me را اجرا کنید.\n"
            "۵. نتیجه را در همین گفتگوی خصوصی دریافت می‌کنید.\n\n"
            "دستورهای دیگر:\n"
            "/my_analysis - مشاهده تحلیل قبلی\n"
            "/stop - توقف ذخیره‌سازی\n"
            "/delete_my_data - حذف اطلاعات\n"
            "/help - نمایش همین راهنما"
        )
        return

    if command == "/my_analysis":
        result = get_latest_analysis_for_user(user_id)

        if not result:
            send_message(
                private_chat_id,
                "هنوز تحلیلی برای شما ثبت نشده است."
            )
        else:
            send_message(
                private_chat_id,
                format_analysis(result)
            )
        return

    send_message(
        private_chat_id,
        "دستور را نشناختم.\nبرای دیدن راهنمای بات /help را بفرستید."
    )


def handle_group_command(command, chat_id, user_id, name):
    if command == "/consent":
        send_message(
            chat_id,
            f"{name}، پیش از ثبت رضایت این موارد را بخوانید:\n\n"
            "۱. پس از تأیید، متن پیام‌های بعدی شما در این گروه ذخیره می‌شود.\n"
            "۲. با اجرای /analyze_me، پیام‌های ذخیره‌شده خودتان برای تحلیل به سرویس Cloudflare Workers AI ارسال می‌شوند.\n"
            "۳. تحلیل فقط الگوهای قابل مشاهده ارتباطی را بررسی می‌کند؛ نه شخصیت، سلامت روان یا ویژگی‌های حساس شما را.\n"
            "۴. نتیجه فقط در گفتگوی خصوصی خودتان با بات ارسال می‌شود.\n"
            "۵. برای توقف ذخیره‌سازی /stop و برای حذف داده‌ها /delete_my_data را بزنید.\n\n"
            "اگر این شرایط را پذیرفته‌اید، دستور /agree را ارسال کنید."
        )

    elif command == "/agree":
        save_consent(chat_id, user_id, 1)

        send_message(
            chat_id,
            f"{name}: رضایت شما ثبت شد. ذخیره پیام‌های بعدی آغاز می‌شود."
        )

    elif command == "/stop":
        save_consent(chat_id, user_id, 0)

        send_message(
            chat_id,
            f"{name}: ذخیره پیام‌های بعدی متوقف شد. "
            "برای حذف داده‌های قبلی /delete_my_data را بزنید."
        )

    elif command == "/delete_my_data":
        delete_member_data(chat_id, user_id)

        send_message(
            chat_id,
            f"{name}: داده‌های ذخیره‌شده شما در این گروه و تحلیل‌های مرتبط حذف شدند و رضایت لغو شد."
        )

    elif command == "/analyze_me":
        if not has_consent(db(), chat_id, user_id):
            send_message(
                chat_id,
                f"{name}: ابتدا /consent و سپس /agree را اجرا کنید."
            )
            return

        private_chat_id = get_private_chat(user_id)

        if not private_chat_id:
            send_message(
                chat_id,
                f"{name}: ابتدا به گفتگوی خصوصی بات بروید و /start را بزنید. نتیجه فقط خصوصی ارسال می‌شود."
            )
            return

        send_message(
            chat_id,
            f"{name}: درخواست تحلیل ثبت شد. نتیجه در گفتگوی خصوصی ارسال می‌شود."
        )

        result = analyze_member(chat_id, user_id)

        if result.get("success"):
            send_message(
                private_chat_id,
                format_analysis(result)
            )

        elif result.get("error") == "not_enough_messages":
            send_message(
                private_chat_id,
                f"پیام کافی نیست. تعداد پیام‌های ذخیره‌شده: "
                f"{result.get('message_count', 0)} از "
                f"{result.get('required', 10)} پیام."
            )

        elif result.get("error") == "consent_required":
            send_message(
                private_chat_id,
                "برای تحلیل ابتدا باید در گروه رضایت خود را ثبت کنید."
            )

        else:
            send_message(
                private_chat_id,
                "در اجرای تحلیل خطایی رخ داد. بعداً دوباره تلاش کنید."
            )

    elif command == "/my_analysis":
        if not has_consent(db(), chat_id, user_id):
            send_message(
                chat_id,
                f"{name}: برای استفاده از این قابلیت باید رضایت خود را ثبت کرده باشید."
            )
            return

        private_chat_id = get_private_chat(user_id)

        if not private_chat_id:
            send_message(
                chat_id,
                f"{name}: ابتدا به گفتگوی خصوصی بات بروید و /start را بزنید."
            )
            return

        result = get_latest_analysis(chat_id, user_id)

        send_message(
            private_chat_id,
            format_analysis(result)
        )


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

        if not message:
            con.commit()
            return

        chat = message.get("chat", {})
        sender = message.get("from", {})

        if not sender or sender.get("is_bot"):
            con.commit()
            return

        chat_type = chat.get("type")

        if chat_type == "private":
            con.commit()
            con.close()
            handle_private_message(message)
            return

        if chat_type not in ("group", "supergroup"):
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
        text = message.get("text", "").strip()

        con.execute("""
            INSERT INTO groups VALUES (?, ?, ?)
            ON CONFLICT(chat_id)
            DO UPDATE SET title = excluded.title
        """, (chat_id, title, timestamp))

        if text:
            command = text.split()[0].split("@")[0].lower()

            commands = (
                "/consent",
                "/agree",
                "/stop",
                "/delete_my_data",
                "/analyze_me",
                "/my_analysis"
            )

            if command in commands:
                con.commit()
                con.close()
                handle_group_command(
                    command,
                    chat_id,
                    user_id,
                    name
                )
                return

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
