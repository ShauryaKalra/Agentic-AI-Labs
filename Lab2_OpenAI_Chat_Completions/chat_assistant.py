# %% [markdown]
# # Lab 2: OpenAI API Integration with Python for Chat Completions
#
# This notebook builds a small AI assistant on top of the OpenAI Chat Completions API.
# It covers:
# 1. Secure API key handling (Colab Secrets or environment variable)
# 2. Single-turn conversations
# 3. Multi-turn conversations with conversational memory
# 4. Exception handling with retries
# 5. Testing with different queries
#
# **Never paste your API key into a cell or commit it to GitHub.**

# %% [markdown]
# ## 1. Setup

# %%
# Install the OpenAI client (only needed on a fresh Colab runtime).
# In a terminal use: pip install -r requirements.txt
# !pip install -q openai

# %%
import os
import time

import openai
from openai import OpenAI

# Default model. Override with the OPENAI_MODEL environment variable.
DEFAULT_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

# %% [markdown]
# ## 2. Secure API credentials
#
# The key is read in this order:
# 1. **Google Colab Secrets** (the key icon in the left sidebar, secret name `OPENAI_API_KEY`,
#    with "Notebook access" switched on)
# 2. The **environment variable** `OPENAI_API_KEY` (for a local machine)
#
# The key is never printed and never written to a file.

# %%
def get_api_key() -> str:
    """Return the OpenAI API key from Colab Secrets or the environment."""
    # Try Colab Secrets first. This import only works inside Google Colab.
    try:
        from google.colab import userdata  # type: ignore

        key = userdata.get("OPENAI_API_KEY")
        if key:
            return key
    except Exception:
        # Not in Colab, or the secret is missing or not shared with this notebook.
        pass

    # Fall back to an environment variable.
    key = os.environ.get("OPENAI_API_KEY")
    if key:
        return key

    raise RuntimeError(
        "OPENAI_API_KEY not found. In Colab add it under Secrets (key icon) and turn on "
        "Notebook access. Locally run: export OPENAI_API_KEY='your-key'"
    )


def make_client() -> OpenAI:
    """Create an OpenAI client with a timeout. Built-in retries are turned off
    because this lab handles retries itself so the logic is visible."""
    # OPENAI_BASE_URL is optional. Leave it unset to use OpenAI. Set it to use another
    # OpenAI-compatible provider, for example Google Gemini:
    #   https://generativelanguage.googleapis.com/v1beta/openai/
    return OpenAI(api_key=get_api_key(), base_url=os.environ.get("OPENAI_BASE_URL") or None,
                  timeout=30.0, max_retries=0)

# %% [markdown]
# ## 3. Calling the API safely (exception handling)
#
# `safe_completion` wraps one API call. Errors fall into two groups:
# - **Worth retrying** (temporary): rate limit, network problem, timeout, server error (5xx).
#   It waits 1s, 2s, 4s... between tries (exponential backoff).
# - **Not worth retrying** (our mistake): bad key, bad request. It stops and explains.

# %%
class ChatError(Exception):
    """A friendly error that the chat loop can show to the user."""


def safe_completion(client, messages, model=DEFAULT_MODEL, temperature=0.7,
                    max_tokens=500, max_retries=3):
    """Call the Chat Completions API and return the reply text.

    Raises ChatError with a plain message if the call cannot succeed.
    """
    delay = 1.0
    for attempt in range(1, max_retries + 1):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return response.choices[0].message.content or ""

        except openai.AuthenticationError:
            raise ChatError("Authentication failed. Check that your API key is correct.")
        except openai.BadRequestError as e:
            raise ChatError(f"The request was rejected (bad request): {e}")
        except (openai.RateLimitError, openai.APIConnectionError,
                openai.APITimeoutError) as e:
            last_error = f"{type(e).__name__}"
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
# ## 4. Single-turn conversation
#
# One question, one answer. The model sees only the system message and the current question,
# so it has **no memory** of anything said before.

# %%
SYSTEM_PROMPT = (
    "You are a friendly study assistant for engineering students. "
    "Explain ideas simply, use short examples, and keep answers under 120 words. "
    "If you are not sure about something, say so instead of guessing."
)


def single_turn(client, question, system=SYSTEM_PROMPT, **kwargs):
    """Ask one question with no history."""
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": question},
    ]
    return safe_completion(client, messages, **kwargs)

# %% [markdown]
# ## 5. Multi-turn conversation with memory
#
# The API itself is stateless. To make the assistant "remember", we keep a list of all
# messages and send the whole list on every call.
#
# Long chats get expensive and eventually exceed the model's context window, so the
# memory is a **sliding window**: the system message is always kept, and only the most
# recent `max_messages` user/assistant messages are sent.

# %%
class ChatSession:
    """A conversation that remembers earlier turns."""

    def __init__(self, client, system=SYSTEM_PROMPT, model=DEFAULT_MODEL,
                 max_messages=20, **kwargs):
        self.client = client
        self.system = system
        self.model = model
        self.max_messages = max_messages  # user + assistant messages kept in memory
        self.kwargs = kwargs
        self.history = []  # list of {"role": ..., "content": ...}, without the system message

    def _window(self):
        """The messages to send: system prompt + the most recent history."""
        return [{"role": "system", "content": self.system}] + self.history[-self.max_messages:]

    def send(self, user_message):
        """Send a message, remember both sides, and return the reply."""
        self.history.append({"role": "user", "content": user_message})
        try:
            reply = safe_completion(self.client, self._window(), model=self.model, **self.kwargs)
        except ChatError:
            # Remove the unanswered question so the history stays consistent.
            self.history.pop()
            raise
        self.history.append({"role": "assistant", "content": reply})
        return reply

    def reset(self):
        """Forget the conversation."""
        self.history.clear()

# %% [markdown]
# ## 6. Interactive chat loop (for a terminal or a notebook cell)
#
# Type `reset` to clear memory and `quit` to leave.

# %%
def chat_loop(client):
    session = ChatSession(client)
    print("Study assistant ready. Type 'reset' to clear memory, 'quit' to exit.\n")
    while True:
        try:
            user = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye.")
            break
        if not user:
            continue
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
# ## 7. Testing
#
# The cells below call the real API, so they need a valid key. Run them top to bottom and
# save screenshots of the output in the `outputs/` folder.

# %%
# True when run as a script or inside a notebook, False when imported by the tests.
RUN_DEMO = __name__ == "__main__" or "get_ipython" in globals()

client = None
if RUN_DEMO:
    try:
        client = make_client()
    except RuntimeError as e:
        print(e)

# %% [markdown]
# ### Test A: single-turn, three different queries (no memory between them)

# %%
if client:
    for q in [
        "What is a Python list comprehension?",
        "Explain the difference between a process and a thread.",
        "Give me one tip to prepare for a viva.",
    ]:
        print("Q:", q)
        try:
            print("A:", single_turn(client, q), "\n")
        except ChatError as e:
            print("[error]", e, "\n")

# %% [markdown]
# ### Test B: single-turn has no memory
# The second question refers to "it", which the model cannot resolve without history.

# %%
if client:
    for q in ["What is a binary search tree?", "What is its worst-case time complexity?"]:
        print("Q:", q)
        try:
            print("A:", single_turn(client, q), "\n")
        except ChatError as e:
            print("[error]", e, "\n")

# %% [markdown]
# ### Test C: multi-turn with memory
# Now the same follow-up works, because the earlier turns are sent along.

# %%
if client:
    session = ChatSession(client)
    for q in [
        "What is a binary search tree?",
        "What is its worst-case time complexity?",
        "How would I fix that worst case?",
        "My name is Shaurya. What was the first thing I asked you about?",
    ]:
        print("You:", q)
        try:
            print("Assistant:", session.send(q), "\n")
        except ChatError as e:
            print("[error]", e, "\n")
    print("Messages in memory:", len(session.history))

# %% [markdown]
# ### Test D: exception handling
# A deliberately wrong key must produce a friendly message, not a stack trace.

# %%
if RUN_DEMO:
    bad_client = OpenAI(api_key="sk-this-is-not-a-real-key", timeout=30.0, max_retries=0)
    try:
        single_turn(bad_client, "Hello")
    except ChatError as e:
        print("Handled:", e)

# %% [markdown]
# ### Test E: memory window
# With `max_messages=2` the assistant only sees the latest exchange, so it forgets the name.

# %%
if client:
    short = ChatSession(client, max_messages=2)
    short.send("My name is Shaurya.")
    short.send("I like databases.")
    short.send("Tell me one fun fact about SQL.")
    print(short.send("What is my name?"))

# %%
if __name__ == "__main__" and "get_ipython" not in globals() and client:  # terminal only
    chat_loop(client)
