import sqlite3
from engine import RelayEngine


class RelayStorage:
    #데이터베이스 연결
    def __init__(self, db_path="relay.db"):
        self.conn = sqlite3.connect(db_path)
        self.create_tables()
    #저장 공간 생성
    def create_tables(self):
        with self.conn:
            self.conn.executescript("""
                CREATE TABLE IF NOT EXISTS budget (
                    id INTEGER PRIMARY KEY,
                    total_budget INTEGER NOT NULL
                );

                CREATE TABLE IF NOT EXISTS projects (
                    name TEXT PRIMARY KEY,
                    allocated INTEGER NOT NULL,
                    used INTEGER NOT NULL
                );

                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    action TEXT NOT NULL,
                    project TEXT NOT NULL,
                    amount INTEGER NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                );
            """)
    #엔진 상태와 이벤트 저장
    def save(self, engine, event=None, *, events=None, request_id=None):
        if not engine.validate():
            raise ValueError("Invalid engine state")

        if event is not None and events is not None:
            raise ValueError("Provide event or events")

        records = [event] if event is not None else list(events or [])

        with self.conn:
            self.conn.execute("""
                INSERT OR REPLACE INTO budget
                (id, total_budget)
                VALUES (1, ?)
            """, (engine.total_budget,))

            self.conn.execute("DELETE FROM projects")

            for name, project in engine.projects.items():
                self.conn.execute("""
                    INSERT INTO projects
                    (name, allocated, used)
                    VALUES (?, ?, ?)
                """, (
                    name,
                    project["allocated"],
                    project["used"]
                ))

            if records:
                self.conn.executemany("""
                    INSERT INTO events
                    (action, project, amount)
                    VALUES (?, ?, ?)
                """, records)

            if request_id is not None:
                cursor = self.conn.execute("""
                    UPDATE api_requests
                    SET status = 'SETTLED'
                    WHERE id = ? AND status = 'RECEIVED'
                """, (request_id,))

                if cursor.rowcount != 1:
                    raise ValueError("Invalid settlement")

    #저장된 상태로 엔진 복원
    def load(self):
        row = self.conn.execute("""
            SELECT total_budget
            FROM budget WHERE id = 1
        """).fetchone()

        if row is None:
            return None

        engine = RelayEngine(row[0])

        rows = self.conn.execute("""
            SELECT name, allocated, used
            FROM projects
        """).fetchall()

        for name, allocated, used in rows:
            engine.projects[name] = {
                "allocated": allocated,
                "used": used
            }

        if not engine.validate():
            raise ValueError("Invalid stored state")

        return engine

    def get_events(self):
        return self.conn.execute("""
            SELECT id, action, project,
                   amount, created_at
            FROM events
            ORDER BY id
        """).fetchall()
    #데이터베이스 연결 종료
    def close(self):
        self.conn.close()
