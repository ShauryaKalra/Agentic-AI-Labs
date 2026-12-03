# %% [markdown]
# # Build Your Own Intelligent AI Agent Using a Free API
#
# A **Personal Expense Agent**. You ask in plain English, the language model picks which
# Python function to call, your code runs it, and the model explains the real result.
#
# | Activity | What it covers |
# |---|---|
# | 1 | Free Groq API connection through the OpenAI Python library |
# | 2 | The agent: Personal Expense Agent |
# | 3 | Function calling with native Python functions and JSON schemas |
# | 4 | Semantic Kernel: plugin, `kernel.invoke()`, a semantic function and a final report |
# | 5 | Five test scenarios with the actual outputs |
#
# **Never paste your API key into a cell or commit it to GitHub.**

# %% [markdown]
# ## Activity 1: Free API connection
#
# 1. Create a key at https://console.groq.com/keys
# 2. In Colab, click the key icon in the left sidebar, add a secret named `GROQ_API_KEY`,
#    paste the key and switch on **Notebook access**.
# 3. Run the cells below.

# %%
# Install the libraries (only needed on a fresh Colab runtime).
# In a terminal use: pip install -r requirements.txt
# !pip install -q -U openai semantic-kernel

# %%
import asyncio
import json
import logging
import math
import os
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Annotated

import openai
from openai import AsyncOpenAI, OpenAI
from semantic_kernel import Kernel
from semantic_kernel.connectors.ai.open_ai import (
    OpenAIChatCompletion,
    OpenAIChatPromptExecutionSettings,
)
from semantic_kernel.functions import KernelArguments, kernel_function

# %% [markdown]
# ### Choose a provider
# Groq is the default, as the activity asks. Groq exposes an OpenAI-compatible endpoint,
# so the normal `openai` library works after changing `base_url`. Gemini is kept as a
# backup in case the free Groq limits are reached.

# %%
PROVIDERS = {
    "groq": {
        "key_name": "GROQ_API_KEY",
        "base_url": "https://api.groq.com/openai/v1",
        "model": "openai/gpt-oss-120b",
    },
    "gemini": {
        "key_name": "GEMINI_API_KEY",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "model": "gemini-3.5-flash-lite",
    },
}

# Change with the LLM_PROVIDER, LLM_MODEL and LLM_BASE_URL environment variables.
PROVIDER = os.environ.get("LLM_PROVIDER", "groq")
MODEL = os.environ.get("LLM_MODEL") or PROVIDERS[PROVIDER]["model"]
BASE_URL = os.environ.get("LLM_BASE_URL") or PROVIDERS[PROVIDER]["base_url"]


def request_extras(model: str) -> dict:
    """Extra request settings. The gpt-oss models reason before answering, and a low
    effort keeps replies fast and inside the free per-minute token limit."""
    return {"reasoning_effort": "low"} if model.startswith("openai/gpt-oss") else {}


# %%
def get_api_key(provider: str = PROVIDER) -> str:
    """Return the API key from Colab Secrets or the environment. It is never printed."""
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

    key = os.environ.get(name, "").strip()
    if key:
        return key

    raise RuntimeError(
        f"{name} not found. In Colab add it under Secrets (key icon) and turn on "
        f"Notebook access. Locally run: export {name}='your-key'"
    )


def make_client(provider: str = PROVIDER, api_key: str = None) -> OpenAI:
    """OpenAI client pointed at the chosen provider. The library's own retries are off
    because call_model below handles retries so the logic stays visible."""
    return OpenAI(
        api_key=api_key or get_api_key(provider),
        base_url=BASE_URL,
        timeout=30.0,
        max_retries=0,
    )


# %% [markdown]
# ## Activity 2 and 3: The agent and its native functions
#
# **Agent:** Personal Expense Agent. Four plain Python functions do the arithmetic.
# The language model never calculates anything. It only chooses a function and fills in
# the arguments, and it writes the final answer from the real result.
#
# Every function validates its input and raises `InvalidInput` with a clear message.
# Amounts are plain numbers in one currency, for example rupees.

# %%
class InvalidInput(ValueError):
    """The user's numbers cannot be used. The message is safe to show."""


def _number(value, name, positive=False):
    """Return a finite, non-negative float. Numeric strings like '40,000' are accepted."""
    if isinstance(value, bool) or value is None:
        raise InvalidInput(f"{name} must be a number.")
    if isinstance(value, str):
        try:
            value = float(value.replace(",", "").strip())
        except ValueError:
            raise InvalidInput(f"{name} must be a number, but got '{value}'.")
    if not isinstance(value, (int, float)) or not math.isfinite(value):
        raise InvalidInput(f"{name} must be a finite number.")
    if value < 0:
        raise InvalidInput(f"{name} cannot be negative (got {value:g}).")
    if positive and value == 0:
        raise InvalidInput(f"{name} must be greater than zero.")
    return float(value)


def _expenses(expenses):
    """Check a {category: amount} mapping and return it with float amounts."""
    if not isinstance(expenses, dict) or not expenses:
        raise InvalidInput("expenses must be a non-empty mapping of category to amount.")
    return {str(k).strip() or "other": _number(v, f"The amount for '{k}'")
            for k, v in expenses.items()}


def calculate_total_expenses(expenses: dict) -> dict:
    """Add up all expenses."""
    items = _expenses(expenses)
    return {"total_expenses": round(sum(items.values()), 2), "categories": len(items)}


def identify_top_expense(expenses: dict) -> dict:
    """Find the category with the highest spending."""
    items = _expenses(expenses)
    total = sum(items.values())
    top = max(items.values())
    leaders = [k for k, v in items.items() if v == top]
    return {
        "top_category": leaders[0],
        "amount": round(top, 2),
        "share_percent": round(top / total * 100, 1) if total else 0.0,
        "tied_with": leaders[1:],
    }


def calculate_savings(income: float, total_expenses: float) -> dict:
    """Savings are income minus expenses. A negative value means overspending."""
    income = _number(income, "income", positive=True)
    spent = _number(total_expenses, "total_expenses")
    savings = income - spent
    return {
        "income": round(income, 2),
        "total_expenses": round(spent, 2),
        "savings": round(savings, 2),
        "savings_rate_percent": round(savings / income * 100, 1),
        "status": "saved" if savings >= 0 else "overspent",
    }


def calculate_remaining_budget(budget: float, total_spent: float) -> dict:
    """How much of the budget is left and how much of it is used."""
    budget = _number(budget, "budget", positive=True)
    spent = _number(total_spent, "total_spent")
    remaining = budget - spent
    return {
        "budget": round(budget, 2),
        "total_spent": round(spent, 2),
        "remaining": round(remaining, 2),
        "percent_used": round(spent / budget * 100, 1),
        "status": "within budget" if remaining >= 0 else "over budget",
    }


# The function registry: the name the model uses -> the real Python function.
FUNCTIONS = {f.__name__: f for f in (
    calculate_total_expenses, identify_top_expense, calculate_savings, calculate_remaining_budget,
)}

# %% [markdown]
# ### JSON schemas
# The model cannot see the Python code. It only sees these descriptions, so the
# `description` text is what it uses to decide which function fits the question.

# %%
_EXPENSES_SCHEMA = {
    "type": "object",
    "description": "Amount spent per category, e.g. {\"rent\": 12000, \"food\": 4500}.",
    "additionalProperties": {"type": "number"},
}

TOOLS = [
    {"type": "function", "function": {
        "name": "calculate_total_expenses",
        "description": "Add up the user's expenses. Use when they ask for total spending.",
        "parameters": {
            "type": "object",
            "properties": {"expenses": _EXPENSES_SCHEMA},
            "required": ["expenses"],
        },
    }},
    {"type": "function", "function": {
        "name": "identify_top_expense",
        "description": "Find the category with the highest spending and its share of the total.",
        "parameters": {
            "type": "object",
            "properties": {"expenses": _EXPENSES_SCHEMA},
            "required": ["expenses"],
        },
    }},
    {"type": "function", "function": {
        "name": "calculate_savings",
        "description": "Calculate savings and savings rate from income and total expenses.",
        "parameters": {
            "type": "object",
            "properties": {
                "income": {"type": "number", "description": "Income for the period."},
                "total_expenses": {"type": "number", "description": "Total spent in the same period."},
            },
            "required": ["income", "total_expenses"],
        },
    }},
    {"type": "function", "function": {
        "name": "calculate_remaining_budget",
        "description": "Calculate how much of a budget is left and the percentage used.",
        "parameters": {
            "type": "object",
            "properties": {
                "budget": {"type": "number", "description": "The budget for the period."},
                "total_spent": {"type": "number", "description": "Total spent in the same period."},
            },
            "required": ["budget", "total_spent"],
        },
    }},
]

# %% [markdown]
# ### Running a function the model asked for
# `execute_tool` is the only place where model output meets real code. It never trusts the
# model: an unknown name, broken JSON, missing arguments or bad numbers all become an
# `{"error": ...}` result that goes back to the model, which then explains it to the user.

# %%
def execute_tool(name: str, arguments) -> dict:
    """Run one function call from the model and return a JSON-friendly dict."""
    function = FUNCTIONS.get(name)
    if function is None:
        return {"error": f"Unknown function '{name}'. Available: {', '.join(FUNCTIONS)}."}

    try:
        args = json.loads(arguments) if isinstance(arguments, str) and arguments.strip() else (
            arguments if isinstance(arguments, dict) else {})
    except json.JSONDecodeError:
        return {"error": f"The arguments for {name} were not valid JSON."}
    if not isinstance(args, dict):
        return {"error": f"The arguments for {name} must be a JSON object."}

    try:
        return function(**args)
    except InvalidInput as e:
        return {"error": str(e)}
    except TypeError as e:  # missing or unexpected argument names
        return {"error": f"Wrong arguments for {name}: {e}"}


# %% [markdown]
# ## Calling the API safely
# Same idea as Lab 2. Temporary problems (rate limit, network, server errors) are retried
# with a growing wait. Our own mistakes (bad key, wrong model) stop at once with a plain
# message. Two Groq details are handled too: the free plan allows only a few thousand
# tokens a minute, so a rate limit waits for the time Groq asks for, and a model sometimes
# writes a malformed function call (`tool_use_failed`), which is retried.

# %%
class ChatError(Exception):
    """A friendly error the chat loop can show to the user."""


AUTH_MESSAGE = "Authentication failed. Check that your API key is correct."


def _retry_after(error, default):
    """Seconds the server asked us to wait, limited to 1..60, else the default."""
    try:
        return min(max(float(error.response.headers.get("retry-after")), 1.0), 60.0)
    except (TypeError, ValueError, AttributeError):
        return default


def call_model(client, messages, tools=None, model=MODEL, max_tokens=2000,
               max_retries=5, base_delay=5.0):
    """Call Chat Completions and return the reply message (text and/or tool calls).

    Raises ChatError with a plain message if the call cannot succeed.
    """
    request = {"model": model, "messages": messages, "max_completion_tokens": max_tokens,
               **request_extras(model)}
    if tools:
        request.update(tools=tools, tool_choice="auto")

    delay, last_error = base_delay, "unknown error"
    for attempt in range(1, max_retries + 1):
        wait = delay
        try:
            return client.chat.completions.create(**request).choices[0].message

        except openai.AuthenticationError:
            raise ChatError(AUTH_MESSAGE)
        except openai.BadRequestError as e:
            detail = f"{e} {getattr(e.response, 'text', '')}"
            lowered = detail.lower()
            if "api key" in lowered or "api_key" in lowered:
                raise ChatError(AUTH_MESSAGE)
            if "decommissioned" in lowered or "no longer supported" in lowered:
                raise ChatError(f"Model '{model}' has been retired. Set LLM_MODEL to a current model.")
            if "tool_use_failed" not in lowered:
                raise ChatError(f"The request was rejected (bad request): {detail[:300]}")
            last_error = "the model wrote a malformed function call"
        except openai.NotFoundError:
            raise ChatError(f"Model '{model}' was not found. Check the model name.")
        except openai.RateLimitError as e:
            last_error, wait = "rate limit reached", _retry_after(e, delay)
        except openai.APIConnectionError:
            last_error = "connection problem"  # timeouts are a subclass of this error
        except openai.APIStatusError as e:
            if e.status_code < 500:
                raise ChatError(f"API error {e.status_code}: {e}")
            last_error = f"server error {e.status_code}"

        # Reached only for retryable errors.
        if attempt < max_retries:
            print(f"  [retry {attempt}/{max_retries - 1}] {last_error}, waiting {wait:.0f}s")
            time.sleep(wait)
            delay *= 2

    raise ChatError(f"Gave up after {max_retries} attempts ({last_error}). Try again later.")


# %% [markdown]
# ## The agent loop
# 1. Send the question, the system prompt and the function schemas to the model.
# 2. If the reply asks for function calls, run them with `execute_tool` and send the
#    results back with `role: "tool"`.
# 3. Repeat until the model answers in plain text. `max_steps` stops endless loops.
#
# The agent also keeps recent turns, the same sliding-window memory as Lab 2.

# %%
SYSTEM_PROMPT = (
    "You are a personal expense assistant. For every calculation, call the provided "
    "functions. Never do arithmetic yourself. Use only numbers the user gave you. If a "
    "number you need is missing, ask for it and do not call a function or guess. If a "
    "function returns an error, explain it in plain words and say what to correct. "
    "Decline anything that is not about the user's own spending, saving or budget "
    "(investment advice, general knowledge, writing tasks) in one sentence and say what "
    "you can do instead. Use the same currency the user used. Answer in under 120 words: "
    "the results first, then one practical observation."
)


def _check_input(text: str) -> str:
    """Reject empty or oversized input before spending an API call on it."""
    if not isinstance(text, str) or not text.strip():
        raise ChatError("Please type a question first.")
    if len(text) > 1500:
        raise ChatError("That message is too long. Keep it under 1500 characters.")
    return text.strip()


def _assistant_dict(message) -> dict:
    """The assistant's tool-call message in plain-dict form, to send back unchanged."""
    return {
        "role": "assistant",
        "content": message.content or "",
        "tool_calls": [
            {"id": c.id, "type": "function",
             "function": {"name": c.function.name, "arguments": c.function.arguments}}
            for c in message.tool_calls
        ],
    }


class ExpenseAgent:
    """Natural language in, function calls in the middle, a written answer out."""

    def __init__(self, client, system=SYSTEM_PROMPT, max_steps=5, max_turns=6):
        self.client = client
        self.system = system
        self.max_steps = max_steps
        self.max_turns = max_turns
        self.history = []     # user and final assistant messages only
        self.last_calls = []  # function calls made during the latest run

    def run(self, user_message: str) -> str:
        question = {"role": "user", "content": _check_input(user_message)}
        recent = self.history[-2 * self.max_turns:] if self.max_turns > 0 else []
        messages = [{"role": "system", "content": self.system}] + recent + [question]
        self.last_calls = calls = []

        for _ in range(self.max_steps):
            message = call_model(self.client, messages, tools=TOOLS)
            if not message.tool_calls:
                reply = (message.content or "").strip()
                if not reply:
                    raise ChatError("The model returned no text.")
                self.history += [question, {"role": "assistant", "content": reply}]
                return reply

            messages.append(_assistant_dict(message))
            for call in message.tool_calls:
                result = execute_tool(call.function.name, call.function.arguments)
                calls.append({"name": call.function.name,
                              "arguments": call.function.arguments, "result": result})
                messages.append({"role": "tool", "tool_call_id": call.id,
                                 "content": json.dumps(result)})

        raise ChatError(f"The agent used all {self.max_steps} steps without finishing. "
                        "Try a simpler question.")

    def reset(self):
        self.history.clear()


def chat_loop(client):
    agent = ExpenseAgent(client)
    print("Expense agent ready. Type 'reset' to clear memory, 'quit' to exit.\n")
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
            agent.reset()
            print("Agent: Memory cleared.\n")
            continue
        try:
            reply = agent.run(user)
            for c in agent.last_calls:
                print(f"  [called {c['name']}({c['arguments']}) -> {c['result']}]")
            print(f"Agent: {reply}\n")
        except ChatError as e:
            print(f"[error] {e}\n")


# %% [markdown]
# ## Activity 4: Semantic Kernel
#
# Semantic Kernel is a framework that organises an AI app into **plugins**. A plugin is a
# group of functions the kernel can run. There are two kinds:
#
# - **Native function:** ordinary Python. The same four functions, wrapped in a plugin class.
# - **Semantic function:** a prompt template. The model fills in the text, here the
#   interpretation of the numbers.
#
# The kernel runs both with `kernel.invoke()`, so the report below chains them:
# native functions calculate, then the semantic function explains.

# %%
# Semantic Kernel logs every failed function call. Our code reports errors itself.
logging.getLogger("semantic_kernel").setLevel(logging.CRITICAL)


class ExpensePlugin:
    """The four native functions, registered as one Semantic Kernel plugin."""

    @kernel_function(name="calculate_total_expenses",
                     description="Add up the user's expenses.")
    def calculate_total_expenses(
        self, expenses: Annotated[dict, "Amount spent per category"]
    ) -> Annotated[dict, "total_expenses and number of categories"]:
        return calculate_total_expenses(expenses)

    @kernel_function(name="identify_top_expense",
                     description="Find the category with the highest spending.")
    def identify_top_expense(
        self, expenses: Annotated[dict, "Amount spent per category"]
    ) -> Annotated[dict, "top category, amount and share"]:
        return identify_top_expense(expenses)

    @kernel_function(name="calculate_savings",
                     description="Calculate savings and savings rate.")
    def calculate_savings(
        self, income: Annotated[float, "Income for the period"],
        total_expenses: Annotated[float, "Total spent in the period"],
    ) -> Annotated[dict, "savings and savings rate"]:
        return calculate_savings(income, total_expenses)

    @kernel_function(name="calculate_remaining_budget",
                     description="Calculate the remaining budget and percentage used.")
    def calculate_remaining_budget(
        self, budget: Annotated[float, "The budget for the period"],
        total_spent: Annotated[float, "Total spent in the period"],
    ) -> Annotated[dict, "remaining budget and percentage used"]:
        return calculate_remaining_budget(budget, total_spent)


INTERPRET_PROMPT = """You are a friendly money coach. Interpret the results below for the
user in 3 or 4 plain sentences. Use only the numbers given. Do not calculate new figures,
and do not recommend products or investments. End with one practical suggestion.

Results:
{{$facts}}"""

# %%
def build_kernel(with_llm: bool = True) -> Kernel:
    """Create a Kernel, register the native plugin and, if asked, the semantic function.

    With with_llm=False no API key is needed, because native functions run locally.
    """
    kernel = Kernel()
    kernel.add_plugin(ExpensePlugin(), plugin_name="ExpensePlugin")

    if with_llm:
        # Semantic Kernel talks to the same OpenAI-compatible server, here Groq.
        kernel.add_service(OpenAIChatCompletion(
            service_id="llm",
            ai_model_id=MODEL,
            async_client=AsyncOpenAI(api_key=get_api_key(), base_url=BASE_URL,
                                     timeout=30.0, max_retries=2),
        ))
        settings = OpenAIChatPromptExecutionSettings(
            service_id="llm", max_completion_tokens=1500, temperature=0.3,
            **request_extras(MODEL))
        kernel.add_function(
            plugin_name="ExpenseCoach", function_name="interpret",
            description="Explain expense results in plain language.",
            prompt=INTERPRET_PROMPT, prompt_execution_settings=settings)
    return kernel


def run_async(coroutine):
    """Run a coroutine from a script or from a notebook, which already has a running loop."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coroutine)
    with ThreadPoolExecutor(max_workers=1) as pool:
        return pool.submit(asyncio.run, coroutine).result()


# %% [markdown]
# ### Native functions through the kernel (no API key needed)

# %%
SAMPLE_EXPENSES = {"rent": 12000, "food": 4500, "travel": 1800, "entertainment": 2200}


async def native_demo():
    kernel = build_kernel(with_llm=False)
    for name, args in [
        ("calculate_total_expenses", {"expenses": SAMPLE_EXPENSES}),
        ("identify_top_expense", {"expenses": SAMPLE_EXPENSES}),
        ("calculate_savings", {"income": 40000, "total_expenses": 20500}),
        ("calculate_remaining_budget", {"budget": 25000, "total_spent": 20500}),
    ]:
        result = await kernel.invoke(plugin_name="ExpensePlugin", function_name=name,
                                     arguments=KernelArguments(**args))
        print(f"{name}: {result.value}")


def _reason(error: Exception) -> str:
    """The most useful message in an exception chain. Semantic Kernel wraps errors."""
    chain = []
    while error is not None:
        chain.append(error)
        error = error.__cause__
    for e in chain:
        if isinstance(e, InvalidInput):
            return str(e)
    return str(chain[-1])[:200]


# %% [markdown]
# ### Final report: native functions, then the semantic function

# %%
async def generate_report(income, expenses, budget=None, interpret=True) -> str:
    """Run the native functions with kernel.invoke(), then the semantic function."""
    kernel = build_kernel(with_llm=interpret)

    async def native(name, **arguments):
        result = await kernel.invoke(plugin_name="ExpensePlugin", function_name=name,
                                     arguments=KernelArguments(**arguments))
        return result.value

    try:
        total = await native("calculate_total_expenses", expenses=expenses)
        top = await native("identify_top_expense", expenses=expenses)
        savings = await native("calculate_savings", income=income,
                               total_expenses=total["total_expenses"])
        left = (await native("calculate_remaining_budget", budget=budget,
                             total_spent=total["total_expenses"])) if budget is not None else None
    except Exception as e:
        raise ChatError(f"Could not build the report: {_reason(e)}")

    facts = [
        f"Total spending: {total['total_expenses']:g} across {total['categories']} categories",
        f"Biggest category: {top['top_category']}, {top['amount']:g} "
        f"({top['share_percent']:g}% of spending)",
        f"Income: {savings['income']:g}",
        f"Savings: {savings['savings']:g} ({savings['savings_rate_percent']:g}% of income, "
        f"{savings['status']})",
    ]
    if left:
        facts.append(f"Budget: {left['budget']:g}, used {left['percent_used']:g}%, "
                     f"remaining {left['remaining']:g} ({left['status']})")

    report = ["## Expense report", "", "**Native functions (calculated)**"]
    report += [f"- {line}" for line in facts]

    report += ["", "**Semantic function (interpretation)**"]
    if interpret:
        try:
            result = await kernel.invoke(plugin_name="ExpenseCoach", function_name="interpret",
                                         arguments=KernelArguments(facts="\n".join(facts)))
            report.append(str(result).strip() or "The model returned no text.")
        except Exception as e:
            report.append(f"Interpretation unavailable: {_reason(e)}")
    else:
        report.append("Skipped. This run used native functions only.")
    return "\n".join(report)


# %% [markdown]
# ## Activity 5: Test the agent
#
# Every question and reply is collected, including the function calls and their real
# results, and saved to `outputs/test_results.md`. A short pause between calls keeps the
# free plan's per-minute token limit from being hit.

# %%
RESULTS = []       # lines for the results file
PAUSE_SECONDS = 8  # spacing between calls, to stay under per-minute rate limits


def log(line=""):
    """Print a line and keep it for the results file."""
    print(line)
    RESULTS.append(line)


def ask(question):
    """Run one question through a fresh agent and log the calls, the reply or the error."""
    log(f"**You:** {question}")
    agent = ExpenseAgent(client)
    try:
        reply = agent.run(question)
        for c in agent.last_calls:
            log(f"**Function call:** `{c['name']}({c['arguments']})` returned `{json.dumps(c['result'])}`")
        if not agent.last_calls:
            log("**Function call:** none")
        log(f"**Agent:** {reply}")
    except ChatError as e:
        for c in agent.last_calls:
            log(f"**Function call:** `{c['name']}({c['arguments']})` returned `{json.dumps(c['result'])}`")
        log(f"**Handled error:** {e}")
    log()
    time.sleep(PAUSE_SECONDS)


def save_results(path="outputs/test_results.md"):
    """Write everything logged so far to a Markdown file."""
    from datetime import datetime
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    header = (f"# Test results\n\nProvider: {PROVIDER}  \nModel: {MODEL}  \n"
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
# ### Activity 1 check: a simple response

# %%
if client:
    try:
        hello = call_model(client, [{"role": "user", "content": "Reply with one short sentence "
                                     "confirming the connection works."}])
        print(hello.content)
    except ChatError as e:
        print(e)

# %% [markdown]
# If a test says the model was not found or has been retired, run the next cell with
# `SHOW_MODELS = True`, pick a name from the list, set `os.environ["LLM_MODEL"]` to it and
# run all cells again.

# %%
SHOW_MODELS = False
if client and SHOW_MODELS:
    for m in client.models.list():
        print(m.id)

# %% [markdown]
# ### Activity 3 check: the sample interaction
# The model has to choose the functions itself. The log shows which ones it called.

# %%
if client:
    log("## Sample interaction\n")
    ask("My income is 30000. I spent 9000 on rent, 4000 on food and 2500 on transport. "
        "Calculate my total spending and my savings.")

# %% [markdown]
# ### Activity 4 check: Semantic Kernel
# First the native functions through `kernel.invoke()`. These need no key.

# %%
if RUN_DEMO:
    run_async(native_demo())

# %% [markdown]
# Then the full report: native functions plus the semantic function.

# %%
if client:
    log("## Semantic Kernel report\n")
    report = run_async(generate_report(40000, SAMPLE_EXPENSES, budget=25000))
    log(report)
    log()
    time.sleep(PAUSE_SECONDS)
    log("Report with invalid input (negative income):\n")
    try:
        run_async(generate_report(-40000, SAMPLE_EXPENSES))
    except ChatError as e:
        log(f"**Handled error:** {e}")
    log()

# %% [markdown]
# ### Scenario 1: a query that needs one function

# %%
if client:
    log("## Scenario 1: one function\n")
    ask("I spent 12000 on rent, 4500 on food, 1800 on travel and 2200 on entertainment "
        "this month. What is my total spending?")

# %% [markdown]
# ### Scenario 2: a query that needs several functions

# %%
if client:
    log("## Scenario 2: several functions\n")
    ask("My income is 40000. This month I spent 12000 on rent, 4500 on food, 1800 on travel "
        "and 2200 on entertainment. My budget was 25000. Tell me my total spending, my "
        "biggest expense, my savings and how much budget is left.")

# %% [markdown]
# ### Scenario 3: invalid numerical input

# %%
if client:
    log("## Scenario 3: invalid numbers\n")
    ask("My income is -40000 and I spent 5000 on food. Calculate my savings.")
    ask("I spent abc on food and 500 on travel. What is my total?")

# %% [markdown]
# ### Scenario 4: missing information

# %%
if client:
    log("## Scenario 4: missing information\n")
    ask("Calculate my savings.")

# %% [markdown]
# ### Scenario 5: a question outside the agent's job

# %%
if client:
    log("## Scenario 5: outside the agent's functionality\n")
    ask("Which mutual fund should I invest my savings in?")

# %% [markdown]
# ### Input validation on the Python side
# These need no model. Bad input never reaches the API.

# %%
if client:
    log("## Input validation without the model\n")
    for text in ["", "   ", "x" * 2000]:
        try:
            ExpenseAgent(client).run(text)
        except ChatError as e:
            log(f"**Input** {text[:20]!r}: **Handled error:** {e}")
    log()

# %%
if client:
    save_results()

# %% [markdown]
# ## Chat with it yourself
# In a notebook set `START_CHAT = True` and run the cell. In a terminal the chat starts
# automatically after the tests.

# %%
START_CHAT = False
if client and (START_CHAT or "get_ipython" not in globals()):
    chat_loop(client)
