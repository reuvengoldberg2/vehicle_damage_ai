import sqlite3
from app.schemas import DamageReport
import json
DATABASE_NAME = "vehicle_damage.db"

def get_connection():
    connection =sqlite3.connect(DATABASE_NAME,timeout=30)
    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA busy_timeout=30000")
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def create_table():


    connection = get_connection() 
    connection.execute("PRAGMA jurnal_mode=WAL")
    cursor = connection.cursor()
    cursor.execute("""
         CREATE TABLE IF NOT EXISTS messages
         (message_id TEXT PRIMARY KEY,
         message_text TEXT NOT NULL,
         received_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    cursor.execute("""
             CREATE TABLE IF NOT EXISTS damage_reports
             (message_id TEXT PRIMARY KEY,
             vehicle_number TEXT,
             damage_type TEXt check (damage_type  IS NULL or damage_type in ('BUMPER','TIRE','MIRROR','WINDSHIELD')),
             damage_location TEXT,
             priority TEXT check  (priority is null or priority in ('LOW','MEDIUM','HIGH','CRITICAL')),
             description TEXT,
             is_valid INTEGER DEFAULT 0,
             should_escalate INTEGER DEFAULT 0,
             validation_errors TEXT,
             error TEXT,
             department TEXT,
             escalation_target,
             FOREIGN KEY(message_id) REFERENCES messages(message_id)

        )
        """)
    cursor.execute("""
                 CREATE TABLE IF NOT EXISTS damage_embeddings (
                 message_id TEXT PRIMARY KEY,
                 embedding TEXT NOT NULL,
                 dimenssions INTEGER NOT NULL,
                 FOREIGN KEY (message_id)
                    REFERENCES damage_reports(message_id)
                 )
                 """)
    cursor.execute("""
                CREATE TABLE IF NOT EXISTS email_notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message_id TEXT NOT NULL,
                recipient TEXT NOT NULL,
                escalation_target TEXT,
                priority TEXT,
                subject TEXT,
                status TEXT NOT NULL
                    CHECK (status IN ('SENT', 'FAILED')),
                error_message TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (message_id)
                    REFERENCES messages(message_id)
                 )
                 """)
    
    connection.commit()
    connection.close()

# def save_message(message_id: str, message_text: str):

#     connection = get_connection()

#     try:  # <-- HERE, directly after get_connection()

#         cursor = connection.cursor()

#         cursor.execute("""
#             INSERT INTO messages (message_id, message_text)
#             VALUES (?, ?)
#             ON CONFLICT(message_id) DO NOTHING
#         """, (message_id, message_text))

#         connection.commit()

#         if cursor.rowcount == 0:
#             print(f"Message {message_id} already exists.")
#             return False

#         return True

#     except Exception:
#         connection.rollback()
#         raise

#     finally:
#         connection.close()

def save_message(message_id: str, message_text: str):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO messages (message_id, message_text)
            VALUES (?, ?)
        """, (message_id, message_text))

        connection.commit()
        print(f"Message {message_id} saved successfully.")

        return True

    except sqlite3.IntegrityError:
        connection.rollback()
        raise ValueError(
            f"Duplicate WhatsApp message ID: {message_id}"
        )

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_all_messages():
    connection = get_connection() 
    cursor = connection.cursor()
    cursor.execute("""
        select message_id,message_text,received_at
        from messages
        order by received_at desc
    """)
    rows = cursor.fetchall()
    connection.close()

    return [dict(row) for row in rows]


def save_damage_report(
        message_id: str,
        report: DamageReport,
        is_valid: bool,
        should_escalate: bool,
        validation_errors: list[str],
        error: str | None,
        department: str | None,
        escalation_target: str | None = None
):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO damage_reports (
                message_id,
                vehicle_number,
                damage_type,
                damage_location,
                priority,
                description,
                is_valid,
                should_escalate,
                validation_errors,
                error,
                department,
                escalation_target
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

            ON CONFLICT(message_id) DO UPDATE SET
                vehicle_number = excluded.vehicle_number,
                damage_type = excluded.damage_type,
                damage_location = excluded.damage_location,
                priority = excluded.priority,
                description = excluded.description,
                is_valid = excluded.is_valid,
                should_escalate = excluded.should_escalate,
                validation_errors = excluded.validation_errors,
                error = excluded.error,
                department = excluded.department,
                escalation_target = excluded.escalation_target

        """, (
            message_id,
            report.vehicle_number if report else None,
            report.damage_type if report else None,
            report.damage_location if report else None,
            report.priority if report else None,
            report.description if report else None,
            int(is_valid),
            int(should_escalate),
            ", ".join(validation_errors),
            error,
            department,
            escalation_target
        ))

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

# def save_damage_report(
#         message_id: str,
#         report: DamageReport,
#         is_valid : bool,
#         should_escalate: bool,
#         validation_errors: list[str],
#         error: str|None,
#         department: str|None,
#         escalation_target: str |None=None
# ):
#     connection = get_connection()
#     cursor = connection.cursor()
#     cursor.execute("""
#         INSERT INTO damage_reports (
#             message_id,
#             vehicle_number,
#             damage_type,
#             damage_location,
#             priority,
#             description,
#             is_valid,
#             should_escalate,
#             validation_errors,
#             error,
#             department,
#             escalation_target
#     )
#     VALUES(?,?,?,?,?,?,?,?,?,?,?,?)
#     """,(
#         message_id,
#         report.vehicle_number if report else None,
#         report.damage_type if report else None,
#         report.damage_location if report else None, 
#         report.priority if report else None,
#         report.description if report else None,
#         int(is_valid),
#         int(should_escalate),
#         ", ".join(validation_errors),
#         error,
#         department,
#         escalation_target
#     ))
#     connection.commit()
#     connection.close()

def save_embedding(message_id: str, vector: list[float]):

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO damage_embeddings (
                message_id,
                embedding,
                dimenssions
            )
            VALUES (?, ?, ?)

            ON CONFLICT(message_id) DO UPDATE SET
                embedding = excluded.embedding,
                dimenssions = excluded.dimenssions
        """, (
            message_id,
            json.dumps(vector),
            len(vector)
        ))

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
# def save_embedding(message_id:str,vector: list[float]):
#     connection = get_connection()   
#     cursor = connection.cursor()

#     cursor.execute("""
#         INSERT INTO damage_embeddings (
#             message_id,
#             embedding,
#             dimenssions)
#             VALUES(?,?,?)
#             """,(message_id,json.dumps(vector),
#                 len(vector)
#                     ) )
#     connection.commit()
#     connection.close()

def save_email_notification(
        message_id: str,
        recipient: str,
        escalation_target: str,
        priority: str,
        subject: str,
        status: str,
        error_message: str|None=None
    ):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        insert into email_notifications(
            message_id,
            recipient,
            escalation_target,
            priority,
            subject,
            status,
            error_message
        )
        VALUES(?,?,?,?,?,?,?)
    """, (
       message_id,
        recipient,
     escalation_target,
        priority,
        subject,
        status,
     error_message
    ))

    connection.commit()
    connection.close()