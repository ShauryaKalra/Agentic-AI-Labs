# %% [markdown]
# # Lab 2: OpenAI API Integration with Python for Chat Completions
#
# A small **study planner assistant** built with the `openai` Python library and the
# Chat Completions API. It covers:
# 1. Secure API key handling (Colab Secrets or environment variable)
# 2. Single-turn conversations
# 3. Multi-turn conversations with conversational memory
# 4. Exception handling with retries
# 5. Testing with different queries and saving the results
#
# **Provider:** by default this runs on Google Gemini through its OpenAI-compatible
# endpoint, so the same OpenAI library and request format are used. Switching to
# OpenAI is one setting (`LLM_PROVIDER = "openai"`).
#
# **Never paste your API key into a cell or commit it to GitHub.**

# %% [markdown]
# ## 1. Setup

# %%
# Install the OpenAI client (only needed on a fresh Colab runtime).
# In a terminal use: pip install -r requirements.txt
# !pip install -q -U openai

# %%
import os
import time
from datetime import date, datetime

import openai
from openai import OpenAI

# %% [markdown]
# ## 2. Choose a provider
#
# Everything that differs between providers lives in this one dictionary: which secret
# holds the key, which server to call, which model to use and any extra request settings.

# %%
PROVIDERS = {
    "gemini": {
        "key_name": "GEMINI_API_KEY",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "model": "gemini-3.5-flash-lite",
        "extra": {},
    },
    "openai": {
        "key_name": "OPENAI_API_KEY",
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-6-luna",
        "extra": {"reasoning_effort": "none"},  # fast and cheap, enough for this lab
    },
}

# Change with the LLM_PROVIDER and LLM_MODEL environment variables.
PROVIDER = os.environ.get("LLM_PROVIDER", "gemini")
MODEL = os.environ.get("LLM_MODEL") or PROVIDERS[PROVIDER]["model"]

# %% [markdown]
# ## 3. Secure API credentials
#
# The key is read in this order:
# 1. **Google Colab Secrets** (the key icon in the left sidebar, secret name
#    `GEMINI_API_KEY`, with "Notebook access" switched on)
# 2. The **environment variable** with the same name (for a local machine)
#
# The key is never printed and never written to a file.

# %%
def get_api_key(provider: str = PROVIDER) -> str:
    """Return the API key for the provider from Colab Secrets or the environment."""
    name = PROVIDERS[provider]["key_name"]

    # Try Colab Secrets first. This import only works inside Google Colab.
    try:
        from google.colab import userdata  # type: ignore

        key = userdata.get(name)
        if key:
            return key.strip()
    except Exception:
        # Not in Colab, or the secret is missing or not shared with this notebook.
        pass

    # Fall back to an environment variable.
    key = os.environ.get(name, "").strip()
    if key:
        return key

    raise RuntimeError(
        f"{name} not found. In Colab add it under Secrets (key icon) and turn on "
        f"Notebook access. Locally run: export {name}='your-key'"
    )


def make_client(provider: str = PROVIDER, api_key: str = None) -> OpenAI:
    """Create a client with a timeout. The library's built-in retries are turned off
    because this lab handles retries itself so the logic is visible."""
    return OpenAI(
        api_key=api_key or get_api_key(provider),
        base_url=PROVIDERS[provider]["base_url"],
        timeout=30.0,
        max_retries=0,
    )

# %% [markdown]
# ## 4. Calling the API safely (exception handling)
#
# `safe_completion` wraps one API call. Errors fall into two groups:
# - **Worth retrying** (temporary): rate limit, network problem, timeout, server error (5xx).
#   It waits 5s, 10s, 20s between tries (exponential backoff).
# - **Not worth retrying** (our mistake): bad key, wrong model name, bad request.
#   It stops at once and explains.

# %%
class ChatError(Exception):
    """A friendly error that the chat loop can show to the user."""


AUTH_MESSAGE = "Authentication failed. Check that your API key is correct."


def safe_completion(client, messages, model=MODEL, max_tokens=2048, max_retries=4,
                    base_delay=5.0, provider=PROVIDER):
    """Call the Chat Completions API and return the reply text.

    Raises ChatError with a plain message if the call cannot succeed.
    """
    delay = base_delay
    for attempt in range(1, max_retries + 1):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                max_completion_tokens=max_tokens,  # upper limit, includes hidden reasoning
                **PROVIDERS[provider]["extra"],
            )
            choice = response.choices[0]
            reply = (choice.message.content or "").strip()
            if not reply:
                raise ChatError(f"The model returned no text (reason: {choice.finish_reason}).")
            return reply

        except openai.AuthenticationError:
            raise ChatError(AUTH_MESSAGE)
        except openai.BadRequestError as e:
            # Gemini reports a wrong key as a 400 "API key not valid", not as a 401.
            # The text can sit only in the raw response body, so check both places.
            detail = f"{e} {e.response.text}"
            if "api key" in detail.lower() or "api_key" in detail.lower():
                raise ChatError(AUTH_MESSAGE)
            raise ChatError(f"The request was rejected (bad request): {detail}")
        except openai.NotFoundError:
            raise ChatError(f"Model '{model}' was not found. Check the model name.")
        except (openai.RateLimitError, openai.APIConnectionError) as e:
            # APITimeoutError is a subclass of APIConnectionError, so it lands here too.
            last_error = type(e).__name__
        except openai.APIStatusError as e:
            # Retry only server-side problems (5xx). Other statuses are our fault.
            if e.status_code < 500:
                raise ChatError(f"API error {e.status_code}: {e}")
            last_error = f"server error {e.status_code}"

        # Reached only for retryable errors.
        if attempt < max_retries:
            print(f"  [retry {attempt}/{max_retries - 1}] {last_error}, waiting {delay:.0f}s")
            time.sleep(delay)
            delay *= 2

    raise ChatError(f"Gave up after {max_retries} attempts ({last_error}). Try again later.")

# %% [markdown]
# ## 5. Single-turn conversation
#
# One question, one answer. The model sees only the system message and the current
# question, so it has **no memory** of anything said before.

# %%
SYSTEM_PROMPT = (
    "You are a study planner for college students. You turn a syllabus, exam dates and "
    "free hours into a realistic plan. If you are missing the exam date, the topics or "
    "the hours available, ask for them instead of guessing. Say so plainly when there is "
    "not enough time to cover everything. Never invent exam questions. Do not write graded "
    "assignments; offer to explain the topic or plan the work instead. Keep answers under "
    f"180 words. Today's date is {date.today().isoformat()}."
)


def _check_input(text: str) -> str:
    """Reject empty input before spending an API call on it."""
    if not text or not text.strip():
        raise ChatError("Please type a question first.")
    return text.strip()


def single_turn(client, question, system=SYSTEM_PROMPT, **kwargs):
    """Ask one question with no history."""
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": _check_input(question)},
    ]
    return safe_completion(client, messages, **kwargs)

# %% [markdown]
# ## 6. Multi-turn conversation with memory
#
# The API is stateless. To make the assistant "remember", we keep a list of messages and
# send it again on every call.
#
# Long chats cost more and eventually exceed the model's context window, so the memory is
# a **sliding window**: the system message is always sent, plus the last `max_turns`
# question-and-answer pairs, plus the new question.

# %%
class ChatSession:
    """A conversation that remembers earlier turns."""

    def __init__(self, client, system=SYSTEM_PROMPT, max_turns=10, **kwargs):
        self.client = client
        self.system = system
        self.max_turns = max_turns  # past question-and-answer pairs to send
        self.kwargs = kwargs        # passed on to safe_completion
        self.history = []           # {"role": ..., "content": ...}, without the system message

    def _window(self, new_message):
        """The messages to send: system prompt, recent history, new question."""
        # Each turn is two messages. Guard against 0, because list[-0:] is the whole list.
        recent = self.history[-2 * self.max_turns:] if self.max_turns > 0 else []
        return [{"role": "system", "content": self.system}] + recent + [new_message]

    def send(self, user_message):
        """Send a message, remember both sides, and return the reply."""
        new_message = {"role": "user", "content": _check_input(user_message)}
        # If this call fails it raises, so a failed question never enters the history.
        reply = safe_completion(self.client, self._window(new_message), **self.kwargs)
        self.history += [new_message, {"role": "assistant", "content": reply}]
        return reply

    def reset(self):
        """Forget the conversation."""
        self.history.clear()

# %% [markdown]
# ## 7. Interactive chat loop
#
# Type `reset` to clear memory and `quit` to leave.

# %%
def chat_loop(client):
    session = ChatSession(client)
    print("Study planner ready. Type 'reset' to clear memory, 'quit' to exit.\n")
    while True:
        try:
            user = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye.")
            break
        if user.lower() in {"quit", "exit"}:
            print("Bye.")
            break
        if user.lower() == "reset":
            session.reset()
            print("Assistant: Memory cleared.\n")
            continue
        try:
            print(f"Assistant: {session.send(user)}\n")
        except ChatError as e:
            print(f"[error] {e}\n")

# %% [markdown]
# ## 8. Testing
#
# The cells below call the real API, so they need a valid key. Run them top to bottom.
# Every question and reply is also collected and saved to `outputs/test_results.md`.

# %%
RESULTS = []  # lines for the results file
PAUSE_SECONDS = 4  # spacing between calls, to stay under per-minute rate limits


def log(line=""):
    """Print a line and keep it for the results file."""
    print(line)
    RESULTS.append(line)


def ask(send, question):
    """Run one test question through `send` and log the reply or the handled error."""
    log(f"**You:** {question}")
    try:
        log(f"**Assistant:** {send(question)}")
    except ChatError as e:
        log(f"**Handled error:** {e}")
    log()
    time.sleep(PAUSE_SECONDS)


def save_results(path="outputs/test_results.md"):
    """Write everything logged so far to a Markdown file."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    header = (f"# Lab 2 test results\n\nProvider: {PROVIDER}  \nModel: {MODEL}  \n"
              f"Run at: {datetime.now():%Y-%m-%d %H:%M}\n\n")
    with open(path, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(RESULTS) + "\n")
    print("Saved", path)


# True when run as a script or inside a notebook, False when imported by the tests.
RUN_DEMO = __name__ == "__main__" or "get_ipython" in globals()

client = None
if RUN_DEMO:
    try:
        client = make_client()
        print(f"Using {PROVIDER} with model {MODEL}")
    except RuntimeError as e:
        print(e)

# %% [markdown]
# If a test says the model was not found, run the next cell with `SHOW_MODELS = True`,
# pick a name from the list, set `os.environ["LLM_MODEL"]` to it and run all cells again.

# %%
SHOW_MODELS = False
if client and SHOW_MODELS:
    for m in client.models.list():
        print(m.id)

# %% [markdown]
# ### Test A: single-turn, three different queries

# %%
if client:
    log("## Test A: single-turn\n")
    for q in [
        "I have a DBMS exam in 5 days, 5 units, 2 free hours a day. Make me a plan.",
        "Explain spaced repetition in two lines.",
        "Write my assignment on normalization for me.",
    ]:
        ask(lambda text: single_turn(client, text), q)

# %% [markdown]
# ### Test B: single-turn has no memory
# The second question depends on the first, which the model never receives again.

# %%
if client:
    log("## Test B: no memory between single turns\n")
    for q in [
        "My statistics exam is on Friday and I am weak at hypothesis testing.",
        "Which topic did I just say I am weak at?",
    ]:
        ask(lambda text: single_turn(client, text), q)

# %% [markdown]
# ### Test C: multi-turn with memory
# Now follow-ups work, because earlier turns are sent along.

# %%
if client:
    log("## Test C: multi-turn with memory\n")
    session = ChatSession(client)
    for q in [
        "I have three exams: DBMS, Statistics and Machine Learning.",
        "Statistics is my weakest and comes first, in 4 days. I can study 3 hours a day.",
        "Make me a day by day plan for it.",
        "I lost all of day 2. Fix the plan.",
        "Which subject did I say was my weakest?",
    ]:
        ask(session.send, q)
    log(f"Messages in memory: {len(session.history)}\n")

# %% [markdown]
# ### Test D: exception handling
# A wrong key, an empty question and a wrong model name must each give a friendly
# message, not a stack trace.

# %%
if client:
    log("## Test D: exception handling\n")
    bad_key_client = make_client(api_key="not-a-real-key")
    log("Case 1: wrong API key")
    ask(lambda text: single_turn(bad_key_client, text), "Hello")
    log("Case 2: empty question")
    ask(lambda text: single_turn(client, text), "   ")
    log("Case 3: model that does not exist")
    ask(lambda text: single_turn(client, text, model="no-such-model"), "Hello")

# %% [markdown]
# ### Test E: memory window
# With `max_turns=1` only the latest exchange is sent, so the name is forgotten.

# %%
if client:
    log("## Test E: memory window of one turn\n")
    short = ChatSession(client, max_turns=1)
    for q in [
        "My name is Shaurya.",
        "I study best at night.",
        "Give me one revision tip.",
        "What is my name?",
    ]:
        ask(short.send, q)

# %%
if client:
    save_results()

# %% [markdown]
# ## 9. Chat with it yourself
# In a notebook set `START_CHAT = True` and run the cell. In a terminal the chat starts
# automatically after the tests.

# %%
START_CHAT = False
if client and (START_CHAT or "get_ipython" not in globals()):
    chat_loop(client)
