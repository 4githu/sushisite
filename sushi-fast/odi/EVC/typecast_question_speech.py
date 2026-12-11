import os

import httpx
from fastapi import HTTPException


TYPECAST_URL = "https://api.typecast.ai/v1/text-to-speech"
# Same character voices as the in-presentation audience replies.
VOICES = {
    "M01": "tc_66627b3a554eb156f28b97a4", "M02": "tc_61f0859907085fc68561c9a1",
    "M03": "tc_68662745779b66ba84fc4d84", "M04": "tc_682e8798603b4e9ed84074f5",
    "M05": "tc_63aaec04428dd87af3757d72", "W01": "tc_69f2e455ea79fd197aa0476f",
    "W02": "tc_68413e12459cfdf27b481183", "W03": "tc_68785db8ba9cd7503f27d921",
    "W04": "tc_68537c9420b646f2176890ba", "W05": "tc_66d91cac31a58a718f750a49",
}
# Published clients sent these names before they could pass character codes.
LEGACY_VOICES = {
    "ko-KR-InJoonNeural": "M01", "ko-KR-BongJinNeural": "M02", "ko-KR-GookMinNeural": "M03",
    "ko-KR-SunHiNeural": "W01", "ko-KR-JiMinNeural": "W02", "ko-KR-SeoHyeonNeural": "W03",
    "ko-KR-SoonBokNeural": "W04", "ko-KR-YuJinNeural": "W05",
}


def resolve_question_voice(speaker: str) -> str | None:
    return VOICES.get(LEGACY_VOICES.get(speaker, speaker))


async def synthesize_question(text: str, voice_id: str) -> bytes:
    key = os.environ.get("TYPECAST_API_KEY", "").strip()
    if not key:
        raise HTTPException(503, "Typecast question speech is not configured")
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                TYPECAST_URL,
                headers={"X-API-KEY": key},
                json={"text": text, "voice_id": voice_id, "model": "ssfm-v30",
                      "output": {"audio_format": "wav", "target_lufs": -20}},
            )
            response.raise_for_status()
    except httpx.HTTPError:
        raise HTTPException(502, "Typecast question audio is unavailable") from None
    audio = response.content
    if len(audio) <= 44 or audio[:4] != b"RIFF" or audio[8:12] != b"WAVE":
        raise HTTPException(502, "Typecast returned invalid question audio")
    return audio
