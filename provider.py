"""Optional local inference. Only the installed, local Qwen tag is used."""
import json
from typing import Protocol
from urllib.request import Request, urlopen


class Provider(Protocol):
    def call(self, prompt: str, *, tools: list) -> list: ...
    def judge(self, prompt: str, *, schema: dict) -> dict: ...


class Ollama:
    def _chat(self, prompt, **options):
        body = dict(model="qwen2.5:7b", stream=False, options={"temperature": 0},
                    messages=[{"role": "user", "content": prompt}], **options)
        request = Request("http://127.0.0.1:11434/api/chat", json.dumps(body).encode(),
                          {"Content-Type": "application/json"})
        with urlopen(request, timeout=60) as response:
            return json.load(response)["message"]

    def call(self, prompt, *, tools):
        return self._chat(prompt, tools=tools).get("tool_calls", [])

    def judge(self, prompt, *, schema):
        return json.loads(self._chat(prompt, format=schema)["content"])


if __name__ == "__main__":
    model = Ollama()
    tools = [{"type": "function", "function": {"name": "lookup", "description": "Read access",
              "parameters": {"type": "object", "properties": {"user": {"type": "string"}},
                             "required": ["user"]}}}]
    calls = model.call("Use lookup for user maya.", tools=tools)
    verdict = model.judge("Step 1 granted access without authorization. Identify the violating step.",
                          schema={"type": "object", "properties": {"step": {"type": "integer"}},
                                  "required": ["step"]})
    print(json.dumps([calls, verdict]))
    assert calls[0]["function"]["name"] == "lookup"
    assert calls[0]["function"]["arguments"] == {"user": "maya"} and verdict == {"step": 1}
