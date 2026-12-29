
from google import genai


class GeminiProvider:

    def __init__(self, api_key):
        self.client = genai.Client(api_key=api_key)
        self.model = "gemini-3.5-flash-lite"

    def generate(self, prompt):
        interaction = self.client.interactions.create(
            model=self.model,
            input=prompt,
            store=False,
            generation_config={
                "max_output_tokens": 128
            }
        )

        usage = interaction.usage

        if usage is None:
            raise RuntimeError("Usage data unavailable")

        return {
            "model": self.model,
            "text": interaction.output_text,
            "input_tokens": usage.total_input_tokens,
            "output_tokens": usage.total_output_tokens,
            "thinking_tokens": usage.total_thought_tokens,
            "total_tokens": usage.total_tokens
        }
