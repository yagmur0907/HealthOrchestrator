
import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model


# .env dosyasındaki değişkenleri yükle
load_dotenv()


def get_llm():

    api_key = os.getenv("OPENAI_API_KEY")
    model_provider = os.getenv("MODEL_PROVIDER", "openai")
    model_name = os.getenv("MODEL_NAME", "gpt-4.1-mini")
    temperature = float(os.getenv("MODEL_TEMPERATURE", "0"))

    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY bulunamadı. "
            ".env dosyasını kontrol edin."
        )

    if model_provider != "openai":
        raise ValueError(
            f"Desteklenmeyen model sağlayıcısı: {model_provider}"
        )

    llm = init_chat_model(
        model=model_name,
        model_provider=model_provider,
        temperature=temperature,
        api_key=api_key
    )

    return llm
