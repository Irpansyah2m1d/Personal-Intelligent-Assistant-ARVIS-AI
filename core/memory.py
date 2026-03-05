import sqlite3
import datetime
import os

class ReminderManager:
    def __init__(self, db_path="reminders.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task TEXT NOT NULL,
                remind_time DATETIME NOT NULL,
                category TEXT DEFAULT 'GENERAL',
                is_notified INTEGER DEFAULT 0,
                is_pre_notified INTEGER DEFAULT 0
            )
        ''')
        conn.commit()
        conn.close()

    def add_reminder(self, task, remind_time, category="GENERAL"):
        """
        Add a new reminder.
        remind_time: datetime object
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('INSERT INTO reminders (task, remind_time, category) VALUES (?, ?, ?)', 
                       (task, remind_time.strftime("%Y-%m-%d %H:%M:%S"), category))
        conn.commit()
        conn.close()
        return f"Pengingat '{task}' telah disetel untuk {remind_time.strftime('%H:%M')}."

    def get_pending_reminders(self):
        """Get reminders that are due now or soon"""
        now = datetime.datetime.now()
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 1. Check for immediate reminders (Due now)
        cursor.execute('SELECT id, task, category FROM reminders WHERE remind_time <= ? AND is_notified = 0', 
                       (now.strftime("%Y-%m-%d %H:%M:%S"),))
        due_now = cursor.fetchall()

        # 2. Check for pre-notifications (15 mins before) for specific categories
        # Filter for prayer/religious tasks as requested by user
        pre_time = (now + datetime.timedelta(minutes=15)).strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute('''
            SELECT id, task, category FROM reminders 
            WHERE remind_time <= ? AND remind_time > ? 
            AND category IN ('SHOLAT', 'IBADAH', 'REMINDER') 
            AND is_pre_notified = 0
        ''', (pre_time, now.strftime("%Y-%m-%d %H:%M:%S")))
        pre_due = cursor.fetchall()
        
        conn.close()
        return due_now, pre_due

    def mark_as_notified(self, reminder_id, pre=False):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        if pre:
            cursor.execute('UPDATE reminders SET is_pre_notified = 1 WHERE id = ?', (reminder_id,))
        else:
            cursor.execute('UPDATE reminders SET is_notified = 1 WHERE id = ?', (reminder_id,))
        conn.commit()
        conn.close()

    def list_reminders(self):
        now = datetime.datetime.now()
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT task, remind_time FROM reminders WHERE remind_time > ? AND is_notified = 0 ORDER BY remind_time ASC', 
                       (now.strftime("%Y-%m-%d %H:%M:%S"),))
        items = cursor.fetchall()
        conn.close()
        return items

    def clear_past_reminders(self):
        now = datetime.datetime.now()
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM reminders WHERE remind_time < ?', (now.strftime("%Y-%m-%d %H:%M:%S"),))
        conn.commit()
        conn.close()
