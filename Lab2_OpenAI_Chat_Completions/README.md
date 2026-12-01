# Lab 2: OpenAI API Integration with Python for Chat Completions

Subject: Agentic AI

## Objective
Build an AI study planner in Python using the Chat Completions API, with secure credentials, single-turn and multi-turn conversation, conversational memory and exception handling.

## Provider
The code uses the official `openai` Python library and the Chat Completions request format. It runs by default on **Google Gemini** through Google's [OpenAI compatible endpoint](https://ai.google.dev/gemini-api/docs/openai), using a Gemini API key. Switching to OpenAI needs no code change:

| | Gemini (default) | OpenAI |
|---|---|---|
| `LLM_PROVIDER` | `gemini` | `openai` |
| Secret name | `GEMINI_API_KEY` | `OPENAI_API_KEY` |
| Default model | `gemini-3.5-flash-lite` | `gpt-6-luna` |

Set `LLM_MODEL` to use another model. Do not send confidential information in test prompts.

## Files
| File | What it holds |
|---|---|
| [Lab2_OpenAI_Chat_Completions.ipynb](Lab2_OpenAI_Chat_Completions.ipynb) | Notebook to run in Google Colab, saved with outputs from the 1 December run |
| [chat_assistant.py](chat_assistant.py) | The same code as a script and importable module |
| [test_chat_assistant.py](test_chat_assistant.py) | Offline tests with a fake client, no key or network needed |
| [requirements.txt](requirements.txt) | Dependencies |
| `.env.example` | Names of the environment variables, without any real key |
| `outputs/` | Saved test results and screenshots |

## How it works
1. **Credentials** (`get_api_key`): reads Colab Secrets first, then an environment variable. The key is never printed or saved.
2. **Client** (`make_client`): points the `openai` library at the chosen provider.
3. **Safe API call** (`safe_completion`): the one place that calls `client.chat.completions.create`. Rate limit, connection, timeout and 5xx errors are retried with exponential backoff (5s, 10s, 20s). Bad key, wrong model and bad request errors stop at once with a plain message (`ChatError`). An empty reply is also reported.
4. **Single turn** (`single_turn`): system prompt plus one question.
5. **Multi turn with memory** (`ChatSession`): the API is stateless, so the session stores messages and sends them again. It sends the system prompt, the last `max_turns` exchanges and the new question. A failed call is not stored. `reset()` clears memory.
6. **Chat loop** (`chat_loop`): interactive chat with `reset` and `quit`.

Temperature is left at each model's default.

## Execution procedure

### Google Colab
1. Upload `Lab2_OpenAI_Chat_Completions.ipynb` to Colab.
2. Click the key icon in the left sidebar, add a secret named `GEMINI_API_KEY`, paste your key and switch on **Notebook access**.
3. Choose **Runtime > Run all**.
4. Download `outputs/test_results.md` from the file panel into this folder's `outputs/`.
5. To chat yourself, set `START_CHAT = True` in the last cell and run it.

### Local machine
```bash
cd Lab2_OpenAI_Chat_Completions
pip install -r requirements.txt
export GEMINI_API_KEY='your-key'     # never commit this
python chat_assistant.py             # runs tests A to E, then opens the chat
pytest -q                            # offline tests, no key needed
```

## Tests
| Test | Shows | Expected |
|---|---|---|
| A | Single turn, three queries | A plan, a short explanation, a refusal to write the assignment |
| B | Single turn has no memory | Cannot say which topic was weak |
| C | Multi turn with memory | Follow-ups work and it recalls the weakest subject |
| D | Wrong key, empty input, wrong model | Three friendly messages, no stack trace |
| E | Memory window of one turn | Forgets the name |

## Results
Run on 1 December 2026 in Google Colab against the live Gemini API with `gemini-3.5-flash-lite`. Full replies are in [outputs/test_results.md](outputs/test_results.md).

| Test | Screenshot | Expected behaviour | Observation |
|---|---|---|---|
| A | [testA](outputs/testA.png) | Met | Gave a triage plan, explained spaced repetition in two sentences and refused to write the assignment. |
| B | [testB](outputs/testB.png) | Met | The second call could not name the weak topic, so nothing carried over. |
| C | [testC](outputs/testC.png) | Met for memory | Understood "it", replanned and recalled Statistics, with 10 messages stored. The screenshot ends at the last question; its answer is in the results file. |
| D | [testD](outputs/testD.png) | Met | Wrong key, empty question and wrong model each gave one plain message and no stack trace. |
| E | [testE](outputs/testE.png) | Met | Used the name in the next reply, then could not recall it at the fourth question. |

All 14 model replies stayed under the 180 word limit.

### Problems in the model's answers
The code behaved as designed, but some replies broke the system prompt or got the plan wrong.

| Test | Problem |
|---|---|
| A, C | Filled in unit topics the student never gave, although the prompt says to ask for them. |
| A | Day 5 has a new unit plus a "full 2-hour review" when only 2 hours are free. |
| C | The new plan says to drop distributions, then schedules them on its first day. |
| C | After day 2 was lost, at most 6 hours remain. The new plan schedules 9 and starts again from day 1. |
| C | States what "almost always" appears on exams and what is worth most points, with no source. |

Possible fixes, not yet tested: tell the model to plan only with topics the student names, that days up to the missed one are over, and to make no claims about exam weight.

## Learning outcomes
- The Chat Completions API is stateless. Memory is the message list sent again.
- Roles: `system` sets behaviour, `user` and `assistant` carry the conversation.
- A memory window controls cost and context size, and the price is forgetting.
- Temporary errors deserve a retry. Mistakes in the request do not.
- One OpenAI compatible interface can serve more than one provider.
- Secrets stay out of code and out of Git.
- Exception handling catches failed calls, not wrong answers. The plans still need checking by hand.
