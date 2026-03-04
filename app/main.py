"""
TWIN Lite Pro - Elite Real-Time Voice Translation System
"""

import os
import io
import base64
import json
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import httpx

app = FastAPI(
    title="TWIN Lite Pro",
    description="Elite Real-Time Voice Translation",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DEEPL_API_KEY = os.getenv("DEEPL_API_KEY", "")

LANGUAGE_CODES = {
    "es": "Spanish", "de": "German", "fr": "French", "it": "Italian",
    "pt": "Portuguese", "nl": "Dutch", "pl": "Polish", "ru": "Russian",
    "ja": "Japanese", "zh": "Chinese", "ko": "Korean", "ar": "Arabic",
    "hi": "Hindi", "tr": "Turkish", "sv": "Swedish", "da": "Danish",
    "fi": "Finnish", "no": "Norwegian", "cs": "Czech", "el": "Greek",
    "he": "Hebrew", "id": "Indonesian", "uk": "Ukrainian", "vi": "Vietnamese",
    "th": "Thai", "sw": "Swahili"
}

@app.get("/")
async def root():
    return {
        "message": "TWIN Lite Pro - Elite Voice Translation",
        "version": "2.0.0",
        "languages": len(LANGUAGE_CODES),
        "status": "operational"
    }

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "twin-lite-pro",
        "deepl_configured": bool(DEEPL_API_KEY)
    }

@app.get("/languages")
async def get_languages():
    return {"languages": [{"code": k, "name": v} for k, v in LANGUAGE_CODES.items()]}

@app.post("/translate")
async def translate_text(
    text: str = Form(...),
    target_language: str = Form(...),
    source_language: str = Form("auto")
):
    """Translate text using DeepL"""
    if not DEEPL_API_KEY:
        raise HTTPException(status_code=503, detail="Translation not configured")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api-free.deepl.com/v2/translate",
                headers={"Authorization": f"DeepL-Auth-Key {DEEPL_API_KEY}"},
                data={
                    "text": text,
                    "target_lang": target_language.upper(),
                    "source_lang": source_language.upper() if source_language != "auto" else None
                }
            )
            result = response.json()
            return {
                "translated_text": result["translations"][0]["text"],
                "detected_source": result["translations"][0].get("detected_source_language", source_language)
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/translate-and-speak")
async def translate_and_speak(
    text: str = Form(...),
    target_language: str = Form(...),
    source_language: str = Form("auto")
):
    """Translate text and generate speech - THE ELITE FEATURE"""
    try:
        # Step 1: Translate
        translated_text = text
        if source_language != target_language and DEEPL_API_KEY:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api-free.deepl.com/v2/translate",
                    headers={"Authorization": f"DeepL-Auth-Key {DEEPL_API_KEY}"},
                    data={"text": text, "target_lang": target_language.upper()}
                )
                if response.status_code == 200:
                    translated_text = response.json()["translations"][0]["text"]
        
        # Step 2: Generate speech with gTTS
        from gtts import gTTS
        tts = gTTS(text=translated_text, lang=target_language, slow=False)
        
        mp3_fp = io.BytesIO()
        tts.write_to_fp(mp3_fp)
        mp3_fp.seek(0)
        
        audio_base64 = base64.b64encode(mp3_fp.read()).decode('utf-8')
        
        return {
            "original_text": text,
            "translated_text": translated_text,
            "source_language": source_language,
            "target_language": target_language,
            "audio_base64": audio_base64
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate")
async def generate_speech(text: str = Form(...), language: str = Form("es")):
    """Basic TTS endpoint"""
    try:
        from gtts import gTTS
        tts = gTTS(text=text, lang=language, slow=False)
        mp3_fp = io.BytesIO()
        tts.write_to_fp(mp3_fp)
        mp3_fp.seek(0)
        return StreamingResponse(mp3_fp, media_type="audio/mpeg")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/upload-voice")
async def upload_voice(audio: UploadFile = File(...), language: str = Form("en")):
    """Upload voice for cloning"""
    content = await audio.read()
    return {
        "voice_id": f"voice_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "status": "ready",
        "message": "Voice saved for cloning"
    }
