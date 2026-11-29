from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os

load_dotenv()


class LLMCall:

    def __init__(self):
        self.openai_api_key = os.getenv("OPENAI_API_KEY", "")
        self.model = os.getenv("OPENAI_MODEL", "gpt-5-mini")
        self.temperature = os.getenv("TEMPERATURE")
        self.reasoning_effort = os.getenv("REASONING_EFFORT", "low")
        self.llm = self.get_llm()

    def _is_reasoning_model(self) -> bool:
        # gpt-5 family / o-series only accept the default temperature (1)
        return self.model.startswith(("gpt-5", "o1", "o3", "o4"))

    def get_llm(self):
        kwargs = {"model": self.model, "api_key": self.openai_api_key}
        if self._is_reasoning_model():
            kwargs["reasoning_effort"] = self.reasoning_effort
        elif self.temperature is not None:
            kwargs["temperature"] = float(self.temperature)
        return ChatOpenAI(**kwargs)

    def query_llm(self, system_msg: str, human_msg: str):
        messages = [
            {"role": "system", "content": system_msg},
            {"role": "user", "content": human_msg},
        ]
        response = self.llm.invoke(messages)
        return response.content


if __name__ == "__main__":
    llm = LLMCall()
    resp = llm.query_llm("You are helpful assistant", "What the weather today?")
    print(resp)
