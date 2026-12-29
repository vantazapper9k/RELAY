
class RelayController:

    def __init__(self, storage, provider):
        self.storage = storage
        self.provider = provider

        with storage.conn:
            storage.conn.execute("""
                CREATE TABLE IF NOT EXISTS api_requests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project TEXT NOT NULL,
                    reserved_tokens INTEGER NOT NULL,
                    actual_tokens INTEGER,
                    status TEXT NOT NULL
                )
            """)

    def ask(self, project, prompt, reservation=256):

        if type(reservation) is not int or reservation <= 0:
            raise ValueError("Invalid reservation")

        pending = self.storage.conn.execute("""
            SELECT id FROM api_requests
            WHERE status != 'SETTLED'
            LIMIT 1
        """).fetchone()

        if pending:
            raise RuntimeError("Unsettled request exists")

        relay = self.storage.load()

        if relay is None:
            raise ValueError("No saved engine state")

        remaining = relay.get_remaining(project)

        if remaining < reservation:
            raise ValueError("Insufficient budget")

        with self.storage.conn:
            cursor = self.storage.conn.execute("""
                INSERT INTO api_requests
                (project, reserved_tokens, status)
                VALUES (?, ?, 'PENDING')
            """, (project, reservation))

            request_id = cursor.lastrowid

        result = self.provider.generate(prompt)

        actual = result["total_tokens"]

        if type(actual) is not int or actual < 0:
            raise RuntimeError("Invalid usage data")

        with self.storage.conn:
            self.storage.conn.execute("""
                UPDATE api_requests
                SET actual_tokens = ?, status = 'RECEIVED'
                WHERE id = ?
            """, (actual, request_id))

        if actual > relay.get_remaining(project):
            raise RuntimeError("Actual usage exceeds budget")

        events = []

        if actual > 0:
            relay.consume(project, actual)
            events.append(("API_CONSUME", project, actual))

        self.storage.save(
            relay,
            events=events,
            request_id=request_id
        )

        return result
