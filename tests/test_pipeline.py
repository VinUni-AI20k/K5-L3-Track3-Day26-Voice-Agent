"""Smoke test phần Pipecat: dựng service và context mà không cần mạng hay mic.

Fail ở đây thường do (1) đổi provider mà chưa cập nhật services.py, hoặc
(2) nâng version Pipecat làm đổi API.
"""

from __future__ import annotations

import pytest

from voice_agent.config import load_config
from voice_agent.prompts import build_system_prompt
from voice_agent.services import build_llm, build_stt, build_tts, build_vad
from voice_agent.tools import SEARCH_KNOWLEDGE, knowledge_tool_schema, make_knowledge_handler


def test_bot_module_imports():
    import voice_agent.bot as bot

    assert callable(bot.bot)


@pytest.mark.parametrize(
    ("overrides", "stt_cls", "llm_cls", "tts_cls"),
    [
        ({}, "OpenAISTTService", "OpenAILLMService", "OpenAIRealtimeTTSService"),
        (
            {
                "LLM_PROVIDER": "anthropic",
                "ANTHROPIC_API_KEY": "sk-ant-test",
                "STT_PROVIDER": "deepgram",
                "DEEPGRAM_API_KEY": "dg-test",
                "STT_MODEL": "",
                "TTS_PROVIDER": "cartesia",
                "CARTESIA_API_KEY": "ck-test",
                "TTS_MODEL": "",
                "TTS_VOICE": "71a7ad14-091c-4e8e-a314-022ece01c121",
            },
            "DeepgramSTTService",
            "AnthropicLLMService",
            "CartesiaTTSService",
        ),
        (
            {
                "LLM_BASE_URL": "https://gateway.example/v1",
                "LLM_MODEL": "gemini-3.5-flash-lite",
                "STT_PROVIDER": "deepgram",
                "DEEPGRAM_API_KEY": "dg-test",
                "STT_MODEL": "",
                "TTS_PROVIDER": "google",
                "GOOGLE_API_KEY": "AIza-test",
                "TTS_MODEL": "",
                "TTS_VOICE": "Kore",
            },
            "DeepgramSTTService",
            "OpenAILLMService",
            "GeminiTTSService",
        ),
    ],
)
def test_service_factory(base_env, overrides, stt_cls, llm_cls, tts_cls):
    cfg = load_config({**base_env, **overrides})
    cfg.validate()
    assert type(build_stt(cfg)).__name__ == stt_cls
    assert type(build_llm(cfg, build_system_prompt(cfg))).__name__ == llm_cls
    assert type(build_tts(cfg)).__name__ == tts_cls
    assert build_vad(cfg) is not None


def test_google_tts_uses_gemini_api_key(base_env):
    cfg = load_config(
        {**base_env, "TTS_PROVIDER": "google", "GOOGLE_API_KEY": "AIza-test", "TTS_VOICE": "Kore"}
    )
    tts = build_tts(cfg)
    # Có api_key -> backend Gemini API (AI Studio), không phải Google Cloud service account.
    assert tts._use_genai is True
    assert tts._settings.model == "gemini-3.8-flash-lite-tts"


def test_piper_tts_builds_without_network(base_env, monkeypatch, tmp_path):
    import pipecat.services.piper.tts as piper_tts

    downloads = []
    monkeypatch.setattr(piper_tts, "PIPER_CACHE_DIR", tmp_path)
    monkeypatch.setattr(piper_tts, "download_voice", lambda voice, *a, **k: downloads.append(voice))
    monkeypatch.setattr(piper_tts.PiperVoice, "load", staticmethod(lambda *a, **k: object()))

    cfg = load_config(
        {
            **base_env,
            "TTS_PROVIDER": "piper",
            "TTS_VOICE": "vi_VN-vais1000-medium",
            "TTS_SPEED": "1.25",
        }
    )
    tts = build_tts(cfg)
    assert type(tts).__name__ == "PiperTTSService"
    assert downloads == ["vi_VN-vais1000-medium"]  # model chưa có trong cache -> tải
    assert tts._settings.length_scale == 0.8  # nói nhanh hơn khi TTS_SPEED > 1


def test_whisper_stt_builds_without_network(base_env, monkeypatch):
    import pipecat.services.whisper.stt as whisper_stt

    loaded = []

    class FakeModel:
        supported_languages = ["en", "vi"]

        def __init__(self, name, device, compute_type):
            loaded.append((name, device, compute_type))

    monkeypatch.setattr(whisper_stt, "WhisperModel", FakeModel)
    cfg = load_config(
        {**base_env, "STT_PROVIDER": "whisper", "STT_PROMPT": "GPA, tín chỉ, bảo lưu"}
    )
    stt = build_stt(cfg)
    assert type(stt).__name__ == "WhisperSTTService"
    assert loaded == [("small", "cpu", "int8")]  # ép CPU: "auto" chọn GPU thiếu CUDA
    assert stt._settings.language == "vi"
    assert stt._settings.initial_prompt == "GPA, tín chỉ, bảo lưu"  # gợi ý từ vựng domain


def test_openai_compatible_base_url(base_env):
    cfg = load_config({**base_env, "LLM_BASE_URL": "http://localhost:11434/v1"})
    llm = build_llm(cfg, "x")
    assert "localhost:11434" in str(llm._client.base_url)


def test_tool_registers_on_llm(base_env):
    from voice_agent.knowledge import KnowledgeBase

    cfg = load_config(base_env)
    llm = build_llm(cfg, "x")
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    llm.register_function(SEARCH_KNOWLEDGE, make_knowledge_handler(kb, cfg))
    assert llm.has_function(SEARCH_KNOWLEDGE)
    assert knowledge_tool_schema().name == SEARCH_KNOWLEDGE


async def test_tool_handler_returns_result(base_env):
    from voice_agent.knowledge import KnowledgeBase

    cfg = load_config(base_env)
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    captured = {}

    class Params:
        arguments = {"query": "câu hỏi"}

        @staticmethod
        async def result_callback(result):
            captured.update(result)

    await make_knowledge_handler(kb, cfg)(Params())
    assert captured["found"] is True


def test_system_prompt_enforces_voice_and_grounding(base_env):
    prompt = build_system_prompt(load_config({**base_env, "AGENT_NAME": "Mai"}))
    assert "Mai" in prompt
    assert SEARCH_KNOWLEDGE in prompt
    assert "markdown" in prompt
    # Lỗi thấy khi test bằng giọng: bịa con số, hỏi lại thay vì tra cứu câu ngắn.
    assert "con số" in prompt
    assert "không hỏi lại trước" in prompt
