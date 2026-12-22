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
Staff page needs:  export STAFF_PASSWORD="..."   (username: staff)
"""

import hmac
import os
import sys
import threading

import anthropic
from flask import Flask, Response, jsonify, render_template_string, request

from assistant import Assistant
from limits import RateLimiter
from report import build_report
from retriever import load_rules

MAX_QUESTION_LENGTH = 300

# Limits (change them with environment variables, no code edit needed)
ASK_PER_MINUTE = int(os.environ.get("ASK_PER_MINUTE", "8"))   # per person
DAILY_CAP = int(os.environ.get("DAILY_CAP", "200"))            # everyone together

per_person = RateLimiter(ASK_PER_MINUTE, 60)
everyone = RateLimiter(DAILY_CAP, 24 * 60 * 60)

app = Flask(__name__)

# Behind a hosting service (like Render) the real visitor address arrives in a header.
# Only trust that header when we are told we are behind such a proxy.
if os.environ.get("BEHIND_PROXY") == "1":
    from werkzeug.middleware.proxy_fix import ProxyFix

    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1)

assistant = None  # created on first use, so importing this file does not need a key


build_lock = threading.RLock()
client_lock = threading.Lock()
shared_client = None


def get_client():
    """One AI connection for the whole site, made once. Two threads setting it up at the
    same moment crashed Python's import system, so creation is behind a lock."""
    global shared_client
    with client_lock:
        if shared_client is None:
            shared_client = anthropic.Anthropic(timeout=30, max_retries=1)
    return shared_client


def get_assistant():
    """Build the assistant the first time it is needed (also works under a web host)."""
    global assistant
    with build_lock:  # two visitors at once must not build it twice
        if assistant is None:
            import time

            started = time.time()
            rules = load_rules("data/rules.txt")
            if os.environ.get("RETRIEVER") == "word":
                from retriever import Retriever

                print("Using WORD search (light, no model).", flush=True)
                retriever = Retriever(rules)
            else:
                print("Loading MEANING search model (can take a while on a small server)...", flush=True)
                from retriever_embed import EmbeddingRetriever

                retriever = EmbeddingRetriever(rules)
            print(f"Search is ready after {time.time() - started:.1f} seconds.", flush=True)
            assistant = Assistant(get_client(), retriever)
    return assistant


def warm_up():
    """Load the search model in the background so the first guest does not wait."""
    try:
        print("Warm-up started.", flush=True)
        get_assistant()
        print("Assistant is ready.", flush=True)
    except Exception as error:
        print(f"Warm-up failed (it will retry on the first question): {error}", flush=True)


if os.environ.get("ANTHROPIC_API_KEY"):
    get_client()  # made now, in the main thread, before any background work starts

if os.environ.get("WARM_UP") == "1":
    threading.Thread(target=warm_up, daemon=True).start()


def staff_allowed():
    """Staff page password check. Username: staff. Password: the STAFF_PASSWORD setting."""
    expected = os.environ.get("STAFF_PASSWORD", "")
    auth = request.authorization
    if not expected or auth is None or auth.password is None:
        return False
    # compare_digest takes the same time however many letters match (blocks timing guessing)
    return hmac.compare_digest(auth.password.encode(), expected.encode())


@app.after_request
def safety_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Frame-Options"] = "DENY"
    return response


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


@app.get("/health")
def health():
    return "ok"


@app.get("/status")
def status():
    """A safe check-up page: shows settings as yes/no and never shows any secret."""
    import resource
    import sys as _sys

    return jsonify(
        assistant_ready=assistant is not None,
        retriever_setting=os.environ.get("RETRIEVER", "(not set = meaning search)"),
        api_key_is_set=bool(os.environ.get("ANTHROPIC_API_KEY")),
        api_key_length=len(os.environ.get("ANTHROPIC_API_KEY", "")),
        staff_password_is_set=bool(os.environ.get("STAFF_PASSWORD")),
        behind_proxy=os.environ.get("BEHIND_PROXY"),
        memory_used_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024),
        python=_sys.version.split()[0],
    )


@app.get("/selftest")
def selftest():
    """Staff only. Makes one tiny real call to the AI and reports what happened."""
    if not staff_allowed():
        return Response("Login needed.", 401, {"WWW-Authenticate": 'Basic realm="Staff"'})
    import time

    result = {}
    began = time.time()
    try:
        client = get_client()
        reply = client.messages.create(
            model="claude-haiku-5-5",
            max_tokens=200,
            messages=[{"role": "user", "content": "Say the single word: pong"}],
        )
        result["ok"] = True
        result["reply"] = "".join(b.text for b in reply.content if b.type == "text").strip()
    except Exception as error:
        result["ok"] = False
        result["error_type"] = type(error).__name__
        result["error"] = str(error)[:300]
    result["seconds"] = round(time.time() - began, 1)
    result["warm_up_setting"] = os.environ.get("WARM_UP")
    return jsonify(result)


@app.get("/staff")
def staff_page():
    if not os.environ.get("STAFF_PASSWORD"):
        return Response("The staff page is turned off because no STAFF_PASSWORD is set.", 403)
    if not staff_allowed():
        return Response("Staff only.", 401, {"WWW-Authenticate": 'Basic realm="Staff"'})
    return render_template_string(STAFF_PAGE, report=build_report())


@app.post("/ask")
def ask():
    data = request.get_json(silent=True) or {}
    question = str(data.get("question", "")).strip()
    if not question:
        return jsonify(error="Please type a question."), 400
    if len(question) > MAX_QUESTION_LENGTH:
        return jsonify(error=f"Please keep your question under {MAX_QUESTION_LENGTH} characters."), 400

    allowed, wait = per_person.allow(request.remote_addr)
    if not allowed:
        return jsonify(error=f"You are asking very quickly. Please wait {wait} seconds."), 429
    allowed, _ = everyone.allow("all")
    if not allowed:
        return jsonify(error="The assistant is resting for today. Please contact the front desk."), 429

    import time

    began = time.time()
    print("Question received.", flush=True)
    try:
        answer, was_answered = get_assistant().ask(question)
        print(f"Answered in {time.time() - began:.1f} seconds.", flush=True)
    except Exception as error:  # show a friendly message, but print the real reason for you
        import traceback

        print(f"ERROR while answering: {error!r}", flush=True)
        traceback.print_exc()
        return jsonify(error="Sorry, something went wrong. Please try again or contact the front desk."), 500
    return jsonify(answer=answer, answered=was_answered)


def start():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("No API key found. Set ANTHROPIC_API_KEY in your terminal first.")
        sys.exit(1)
    if not os.environ.get("STAFF_PASSWORD"):
        print("Note: STAFF_PASSWORD is not set, so the /staff page is turned off.")
        print('      To turn it on:  export STAFF_PASSWORD="choose-a-password"\n')

    print("Loading the search model...")
    get_assistant()
    host = os.environ.get("HOST", "127.0.0.1")   # 127.0.0.1 = only your own computer
    port = int(os.environ.get("PORT", "5050"))   # 5050, because on a Mac 5000 is often taken
    print(f"\nOpen this in your browser:  http://127.0.0.1:{port}")
    print(f"Staff report (asks for a password, username is 'staff'):  http://127.0.0.1:{port}/staff")
    print("Stop the server with Control + C\n")
    app.run(host=host, port=port, debug=False)


if __name__ == "__main__":
    start()
