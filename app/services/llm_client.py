import json
import os
from typing import Any

from openai import OpenAI
from openai import OpenAIError
from pydantic import BaseModel, ValidationError
from dotenv import load_dotenv


load_dotenv()


class LLMClient:
    def __init__(self) -> None:
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.client = OpenAI(api_key=self.api_key) if self.api_key else None
        self.last_error: str | None = None

    @property
    def enabled(self) -> bool:
        return self.client is not None

    def structured_completion(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        schema: type[BaseModel],
    ) -> BaseModel | None:
        if self.client is None:
            self.last_error = "OPENAI_API_KEY is not configured."
            return None

        try:
            parsed = self._structured_parse(system_prompt=system_prompt, user_prompt=user_prompt, schema=schema)
            self.last_error = None
            return parsed
        except Exception as exc:
            self.last_error = str(exc)
            try:
                parsed = self._json_mode(system_prompt=system_prompt, user_prompt=user_prompt, schema=schema)
                self.last_error = None
                return parsed
            except Exception as fallback_exc:
                self.last_error = str(fallback_exc)
                return None

    def _structured_parse(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        schema: type[BaseModel],
    ) -> BaseModel:
        if self.client is None:
            raise RuntimeError("OpenAI client is not configured.")

        response = self.client.beta.chat.completions.parse(
            model=self.model,
            temperature=0.1,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            response_format=schema,
        )
        parsed = response.choices[0].message.parsed
        if parsed is None:
            raise RuntimeError("OpenAI returned an empty structured response.")
        return parsed

    def _json_mode(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        schema: type[BaseModel],
    ) -> BaseModel:
        if self.client is None:
            raise RuntimeError("OpenAI client is not configured.")

        response = self.client.chat.completions.create(
            model=self.model,
            temperature=0.1,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"{system_prompt}\nReturn only JSON matching this schema:\n"
                        f"{json.dumps(schema.model_json_schema(), indent=2)}"
                    ),
                },
                {"role": "user", "content": user_prompt},
            ],
        )
        content = response.choices[0].message.content or "{}"
        try:
            data: dict[str, Any] = json.loads(content)
            return schema.model_validate(data)
        except (json.JSONDecodeError, ValidationError) as exc:
            raise RuntimeError("OpenAI response did not match the expected schema.") from exc
        except OpenAIError as exc:
            raise RuntimeError(f"OpenAI request failed: {exc}") from exc
            return None
