from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from transformers import AutoTokenizer, AutoModelForCausalLM, TextIteratorStreamer
from threading import Thread
from typing import List, Optional

# load model 
model_name = "Qwen/Qwen3-1.7B"
print(f"Loading model: {model_name} ...")
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name, device_map="auto")
print("Model loaded!")

app = FastAPI(title="Qwen3 Chatbot API")

# allow all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class Message(BaseModel):
    role: str      
    content: str

class GenerateRequest(BaseModel):
    prompt: str
    temperature: float = 0.7
    max_new_tokens: int = 300
    history: Optional[List[Message]] = []

# build messages list: system + history + new user msg
def build_messages(request: GenerateRequest):
    msgs = [{"role": "system", "content": "You are a helpful assistant."}]
    for msg in (request.history or []):
        msgs.append({"role": msg.role, "content": msg.content})
    msgs.append({"role": "user", "content": request.prompt})
    return msgs

# tokenize messages into model input
def tokenize(messages):
    text = tokenizer.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True, enable_thinking=False
    )
    return tokenizer(text, return_tensors="pt").to(model.device)


@app.post("/generate")
def generate(request: GenerateRequest):
    # returns full response at once
    inputs = tokenize(build_messages(request))
    output_ids = model.generate(
        **inputs, do_sample=True,
        temperature=request.temperature,
        max_new_tokens=request.max_new_tokens
    )
    response = tokenizer.decode(
        output_ids[0][inputs["input_ids"].shape[-1]:],
        skip_special_tokens=True
    )
    return {"response": response}


@app.post("/stream")
def stream(request: GenerateRequest):
    # streams tokens one by one
    inputs = tokenize(build_messages(request))
    streamer = TextIteratorStreamer(tokenizer, skip_prompt=True, skip_special_tokens=True)

    # run generation in background thread so we can yield tokens
    thread = Thread(target=model.generate, kwargs={
        **inputs, "streamer": streamer,
        "do_sample": True,
        "temperature": request.temperature,
        "max_new_tokens": request.max_new_tokens
    })
    thread.start()

    return StreamingResponse((token for token in streamer), media_type="text/plain")


@app.get("/")
def root():
    return {"status": "ok", "model": model_name}
