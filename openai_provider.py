import json
import subprocess
from pathlib import Path


class OpenAIProvider:

    def __init__(self, model="gpt-5.6-luna"):
        self.model = model

        self.node = Path(
            r"C:\Program Files\nodejs\node.exe"
        )

        self.script = (
            Path.home()
            / "Desktop"
            / "RELAY_AUTH_LAB"
            / "probe.mjs"
        )

        if not self.node.exists():
            raise FileNotFoundError("Node.js not found.")

        if not self.script.exists():
            raise FileNotFoundError("probe.mjs not found.")

    def generate(self, prompt):
        result = subprocess.run(
            [
                str(self.node),
                str(self.script),
                "--request",
                self.model
            ],
            input=json.dumps({"prompt": prompt}),
            capture_output=True,
            encoding="utf-8",
            timeout=300
        )

        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip())

        return json.loads(result.stdout)