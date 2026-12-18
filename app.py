"""
GuestSign AI - the web page (Step 6)

Two pages:
  /        the guest chat page
  /staff   the owner's report

Why a web SERVER and not just a web page?
The AI needs your secret API key. If the key were inside the web page, anyone could open
"view source" and steal it. So the page only talks to this server, and the server (not the
page) talks to the AI. The key never leaves your computer.

Run:  python3 app.py     then open  http://127.0.0.1:5050
"""

import os
import sys

import anthropic
from flask import Flask, jsonify, render_template_string, request

from assistant import Assistant
from report import build_report
from retriever import load_rules

MAX_QUESTION_LENGTH = 300

app = Flask(__name__)
assistant = None  # created in start(), so importing this file does not need a key


GUEST_PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hotel Assistant</title>
<style>
  body { font-family: system-ui, sans-serif; background: #f5f6fa; margin: 0; color: #1f2430; }
  .wrap { max-width: 640px; margin: 0 auto; padding: 24px 16px; }
  h1 { font-size: 22px; margin: 0 0 4px; }
  .sub { color: #667; margin: 0 0 20px; font-size: 14px; }
  #chat { background: #fff; border-radius: 12px; padding: 16px; min-height: 280px;
          box-shadow: 0 1px 4px rgba(0,0,0,.08); }
  .msg { padding: 10px 14px; border-radius: 12px; margin: 8px 0; max-width: 85%; line-height: 1.45; white-space: pre-wrap; }
  .guest { background: #4f46e5; color: #fff; margin-left: auto; }
  .bot { background: #eef0f6; }
  .note { font-size: 12px; color: #889; margin: -4px 0 8px 4px; }
  form { display: flex; gap: 8px; margin-top: 12px; }
  input { flex: 1; padding: 12px; border: 1px solid #ccd; border-radius: 10px; font-size: 16px; }
  button { padding: 12px 18px; border: 0; border-radius: 10px; background: #4f46e5; color: #fff; font-size: 16px; cursor: pointer; }
  button:disabled { opacity: .5; cursor: default; }
</style>
</head>
<body>
<div class="wrap">
  <h1>Hotel Assistant</h1>
  <p class="sub">Ask about check-out, pets, parking, Wi-Fi and more. Answers come from the hotel's own rules.</p>
  <div id="chat">
    <div class="msg bot">Hello! How can I help you with your stay?</div>
  </div>
  <form id="form">
    <input id="q" maxlength="300" placeholder="Type your question" autocomplete="off" autofocus>
    <button id="send">Send</button>
  </form>
</div>
<script>
const chat = document.getElementById("chat");
const form = document.getElementById("form");
const input = document.getElementById("q");
const send = document.getElementById("send");

function add(text, cls) {
  const div = document.createElement("div");
  div.className = "msg " + cls;
  div.textContent = text;          // textContent, never innerHTML: safe against injected HTML
  chat.appendChild(div);
  window.scrollTo(0, document.body.scrollHeight);
  return div;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = input.value.trim();
  if (!question) return;
  add(question, "guest");
  input.value = "";
  send.disabled = true;
  const waiting = add("Thinking...", "bot");
  try {
    const response = await fetch("/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
    const data = await response.json();
    waiting.textContent = data.answer || data.error || "Something went wrong.";
    if (data.answered === false) {
      const note = document.createElement("div");
      note.className = "note";
      note.textContent = "Passed to the front desk team.";
      chat.appendChild(note);
    }
  } catch (error) {
    waiting.textContent = "Sorry, I could not reach the assistant. Please try again.";
  }
  send.disabled = false;
  input.focus();
});
</script>
</body>
</html>"""


STAFF_PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Staff report</title>
<style>
  body { font-family: system-ui, sans-serif; background: #f5f6fa; margin: 0; color: #1f2430; }
  .wrap { max-width: 720px; margin: 0 auto; padding: 24px 16px; }
  .cards { display: flex; gap: 12px; flex-wrap: wrap; }
  .card { background: #fff; border-radius: 12px; padding: 16px 20px; flex: 1; min-width: 150px;
          box-shadow: 0 1px 4px rgba(0,0,0,.08); }
  .big { font-size: 32px; font-weight: 700; }
  .label { color: #667; font-size: 13px; }
  h2 { font-size: 17px; margin: 24px 0 8px; }
  .panel { background: #fff; border-radius: 12px; padding: 8px 20px; box-shadow: 0 1px 4px rgba(0,0,0,.08); }
  .row { display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid #eef; }
  .row:last-child { border-bottom: 0; }
  .empty { color: #889; padding: 12px 0; }
</style>
</head>
<body>
<div class="wrap">
  <h1>Guest questions report</h1>
  {% if report is none %}
    <p class="empty">No questions yet. Ask something on the guest page first.</p>
  {% else %}
  <div class="cards">
    <div class="card"><div class="big">{{ report.total }}</div><div class="label">Questions asked</div></div>
    <div class="card"><div class="big">{{ report.answered }}</div><div class="label">Answered ({{ report.percent_answered }}%)</div></div>
    <div class="card"><div class="big">{{ report.unanswered }}</div><div class="label">Not answered</div></div>
  </div>

  <h2>Questions the rules do not answer (write a rule for these)</h2>
  <div class="panel">
    {% for question, count in report.unanswered_questions %}
      <div class="row"><span>{{ question }}</span><span>{{ count }}x</span></div>
    {% else %}
      <div class="empty">None. Every question was answered.</div>
    {% endfor %}
  </div>

  <h2>Topics guests ask about most</h2>
  <div class="panel">
    {% for title, count in report.top_topics %}
      <div class="row"><span>{{ title }}</span><span>{{ count }}</span></div>
    {% else %}
      <div class="empty">Not enough data yet.</div>
    {% endfor %}
  </div>
  {% endif %}
</div>
</body>
</html>"""


@app.get("/")
def guest_page():
    return render_template_string(GUEST_PAGE)


@app.get("/staff")
def staff_page():
    return render_template_string(STAFF_PAGE, report=build_report())


@app.post("/ask")
def ask():
    data = request.get_json(silent=True) or {}
    question = str(data.get("question", "")).strip()
    if not question:
        return jsonify(error="Please type a question."), 400
    if len(question) > MAX_QUESTION_LENGTH:
        return jsonify(error=f"Please keep your question under {MAX_QUESTION_LENGTH} characters."), 400
    try:
        answer, was_answered = assistant.ask(question)
    except Exception as error:  # show a friendly message, but print the real reason for you
        print(f"ERROR while answering: {error}")
        return jsonify(error="Sorry, something went wrong. Please try again or contact the front desk."), 500
    return jsonify(answer=answer, answered=was_answered)


def start():
    global assistant
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("No API key found. Set ANTHROPIC_API_KEY in your terminal first.")
        sys.exit(1)
    from retriever_embed import EmbeddingRetriever

    print("Loading the search model...")
    assistant = Assistant(anthropic.Anthropic(), EmbeddingRetriever(load_rules("data/rules.txt")))
    print("\nOpen this in your browser:  http://127.0.0.1:5050")
    print("Staff report:               http://127.0.0.1:5050/staff")
    print("Stop the server with Control + C\n")
    # Port 5050, because on a Mac port 5000 is often used by AirPlay.
    # host 127.0.0.1 means ONLY your own computer can open it.
    app.run(host="127.0.0.1", port=5050, debug=False)


if __name__ == "__main__":
    start()
