"""
Example: Implementing a custom Speech-To-Text (STT) provider adapter.
"""

from typing import AsyncGenerator
from cal.stt.base import AbstractSTTEngine, STTResult
from cal.audio.base import AudioFrame
from cal.services.assistant import CalAssistant


class CustomCloudSTTEngine(AbstractSTTEngine):
    def __init__(self, endpoint_url: str):
        self.endpoint_url = endpoint_url

    async def transcribe(self, audio_data: bytes, language: str | None = None) -> STTResult:
        # Transcribe audio data using custom cloud backend endpoint
        return STTResult(
            text="Custom STT provider result",
            confidence=0.99,
            language=language or "en",
            is_final=True
        )

    async def transcribe_stream(
        self,
        frame_stream: AsyncGenerator[AudioFrame, None]
    ) -> AsyncGenerator[STTResult, None]:
        async for _ in frame_stream:
            pass
        yield await self.transcribe(b"")


def main():
    assistant = CalAssistant()
    custom_stt = CustomCloudSTTEngine("https://stt.mycustomdomain.com/v1/transcribe")
    assistant.stt_manager.register_engine("custom_cloud", custom_stt)
    assistant.stt_manager.set_engine("custom_cloud")
    print("Registered and activated Custom STT Engine!")


if __name__ == "__main__":
    main()
