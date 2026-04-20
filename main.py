from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from groq import Groq
from elevenlabs.client import ElevenLabs
from fastapi.responses import StreamingResponse
import traceback
import io

from personality import get_system_prompt, detect_mode
from memory import load_memory, save_memory, format_history

# API Keys
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
eleven_client = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
async def chat(req: ChatRequest):
    try:
        mode = detect_mode(req.message)
        system_prompt = get_system_prompt(mode)
        memory = load_memory(10)
        history = format_history(memory)

        messages = [{"role": "system", "content": system_prompt}]

        for m in memory:
            messages.append({
                "role": m["role"],
                "content": m["content"]
            })

        messages.append({"role": "user", "content": req.message})

        response = groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=messages,
            max_tokens=150,
            temperature=0.8
        )

        reply = response.choices[0].message.content.strip()
        save_memory(req.message, reply)
        return {"reply": reply, "mode": mode}

    except Exception as e:
        traceback.print_exc()
        return {"reply": f"Error: {str(e)}", "mode": "error"}

@app.post("/speak")
async def speak(req: ChatRequest):
    try:
        audio = eleven_client.text_to_speech.convert(
            voice_id="qhoqugWXAwCrhRqfoWKN",
            text=req.message,
            model_id="eleven_turbo_v2_5",
            output_format="mp3_44100_128"
        )
        audio_bytes = b"".join(audio)
        return StreamingResponse(
            io.BytesIO(audio_bytes),
            media_type="audio/mpeg",
            headers={"Accept-Ranges": "bytes"}
        )
    except Exception as e:
        traceback.print_exc()
        return StreamingResponse(
            io.BytesIO(b""),
            media_type="audio/mpeg"
        )

@app.get("/")
async def root():
    return {"status": "Zara is online"}