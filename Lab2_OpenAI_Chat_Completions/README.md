# Lab 2: OpenAI API Integration with Python for Chat Completions

Subject: Agentic AI

## Objective
Build an AI study assistant in Python on top of the OpenAI Chat Completions API, with secure credentials, single-turn and multi-turn conversation, conversational memory and exception handling.

## Files
| File | What it holds |
|---|---|
| [Lab2_OpenAI_Chat_Completions.ipynb](Lab2_OpenAI_Chat_Completions.ipynb) | The notebook to run in Google Colab (explanations plus code plus tests) |
| [chat_assistant.py](chat_assistant.py) | The same code as a script and importable module (the notebook is generated from it) |
| [test_chat_assistant.py](test_chat_assistant.py) | 12 offline tests using a fake client, no key or network needed |
| [requirements.txt](requirements.txt) | Dependencies |
| `.env.example` | Names of the environment variables, without any real key |
| `outputs/` | Screenshots of the notebook output |

## How it works
1. **Credentials** (`get_api_key`): tries Colab Secrets first, then the `OPENAI_API_KEY` environment variable. The key is never printed or saved.
2. **Safe API call** (`safe_completion`): one place that calls `client.chat.completions.create`. Rate limit, connection, timeout and 5xx errors are retried with exponential backoff (1s, 2s, 4s). Bad key and bad request errors stop at once with a plain message (`ChatError`).
3. **Single turn** (`single_turn`): system prompt plus one question. No memory.
4. **Multi turn with memory** (`ChatSession`): the API is stateless, so the session keeps the list of messages and sends it every time. Memory is a sliding window (`max_messages`), so the system prompt is always kept and old messages drop off to control cost and context size. `reset()` clears memory.
5. **Chat loop** (`chat_loop`): interactive terminal chat with `reset` and `quit`.

## Using Gemini (or another OpenAI-compatible provider)
The code uses the `openai` library, so it also works with providers that expose an OpenAI-compatible endpoint. For Google Gemini, create a key in Google AI Studio and set:
```bash
export OPENAI_API_KEY='your-gemini-key'
export OPENAI_BASE_URL='https://generativelanguage.googleapis.com/v1beta/openai/'
export OPENAI_MODEL='gemini-2.0-flash'   # use a model name your key can access
```
In Colab, keep the secret name `OPENAI_API_KEY` and set the other two with `os.environ[...] = ...` in a cell before running the rest.
Provider used for the results below: `[[FILL IN: OpenAI or Gemini and model name]]`

## Execution procedure

### Google Colab
1. Upload `Lab2_OpenAI_Chat_Completions.ipynb` to Colab.
2. Click the key icon in the left sidebar, add a secret named `OPENAI_API_KEY`, paste your key and switch on **Notebook access**.
3. Run all cells top to bottom (the first code cell installs `openai`).

### Local machine
```bash
cd Lab2_OpenAI_Chat_Completions
pip install -r requirements.txt
export OPENAI_API_KEY='your-key'      # never commit this
python chat_assistant.py              # runs the tests A to E, then opens the chat loop
pytest -q                             # offline unit tests, no key needed
```

## Tests in the notebook
| Test | Shows |
|---|---|
| A | Single turn with three different questions |
| B | Single turn has no memory (the follow-up with "its" fails) |
| C | Multi turn with memory (the same follow-up works) |
| D | A wrong key gives a friendly error, not a stack trace |
| E | A small memory window makes the assistant forget the name |

## Results
Paste screenshots into `outputs/` after running on your own key, then fill in:

| Test | Screenshot | Observation |
|---|---|---|
| A | `outputs/testA.png` | FILL IN |
| B | `outputs/testB.png` | FILL IN |
| C | `outputs/testC.png` | FILL IN |
| D | `outputs/testD.png` | FILL IN |
| E | `outputs/testE.png` | FILL IN |

Verified so far: the 12 offline unit tests pass, and test D returned "Authentication failed. Check that your API key is correct." against the live API. Tests A, B, C and E need a real key and have not been run yet.

## Learning outcomes
- The Chat Completions API is stateless, memory is just the message list you resend.
- Roles: `system` sets behaviour, `user` and `assistant` carry the conversation.
- Why a sliding window matters (cost and context limit) and what it costs (forgetting).
- Which API errors deserve a retry and which do not.
- Keeping secrets out of code and out of Git.
