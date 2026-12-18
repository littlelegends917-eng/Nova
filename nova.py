import os, requests
import xml.etree.ElementTree as ET
GEM = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"
GROQ = "https://api.groq.com/openai/v1/chat/completions"
history = []

def news(topic):
    try:
        r = requests.get("https://news.google.com/rss/search",
            params={"q": topic + " when:1d", "hl": "en-IN", "gl": "IN", "ceid": "IN:en"}, timeout=20)
        items = ET.fromstring(r.content).findall(".//item")[:8]
        return "\n".join(i.find("title").text for i in items)
    except Exception as e:
        return "Search failed: " + str(e)

def ask_gemini():
    c = [{"role": "user" if m["role"] == "user" else "model",
          "parts": [{"text": m["content"]}]} for m in history]
    r = requests.post(GEM, params={"key": os.environ["GEMINI_KEY"]},
                      json={"contents": c}, timeout=60).json()
    return r["candidates"][0]["content"]["parts"][0]["text"]

def ask_groq():
    r = requests.post(GROQ, headers={"Authorization": "Bearer " + os.environ["GROQ_KEY"]},
        json={"model": "llama-3.1-8b-instant", "messages": history}, timeout=60).json()
    return r["choices"][0]["message"]["content"]

print("Nova ready. 'search topic' for news. 'exit' to stop.")
while True:
    q = input("You: ")
    if q.lower() == "exit":
        break
    msg = q
    if q.lower().startswith("search "):
        t = q[7:]
        msg = "Latest headlines:\n" + news(t) + "\n\nUsing these, answer briefly: " + t
    history.append({"role": "user", "content": msg})
    try:
        a = ask_gemini()
    except Exception:
        print("(Gemini busy, using backup)")
        try:
            a = ask_groq()
        except Exception as e:
            print("Both failed:", e)
            history.pop()
            continue
    history.append({"role": "assistant", "content": a})
    print("Nova:", a)
