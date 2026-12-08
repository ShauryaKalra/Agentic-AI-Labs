# Lab 5: Building an AutoGen Multi-Agent System with Group Chat Collaboration

Subject: Agentic AI  
Student: Shaurya Kalra  
Registration number: 24215223

## Application: Academic Learning Assistant
A student names a topic. Three agents work in a group chat to produce a short lesson and a quiz that has been reviewed.

| Agent | Persona | Responsibility | Objective |
|---|---|---|---|
| `Tutor` | Patient teacher | Explain the topic with a worked example | The student understands the idea |
| `Quiz_Generator` | Exam setter | Write multiple choice questions from the lesson only | Test that understanding |
| `Evaluator` | Strict, fair reviewer | Check both and give a verdict | Nothing wrong or unclear reaches the student |

Full system instructions: [agent_personas.md](agent_personas.md).

**Run it in Colab:** [Lab5_AutoGen_MultiAgent.ipynb](Lab5_AutoGen_MultiAgent.ipynb)

## Architecture
![Architecture](architecture.png)

- **Group chat:** AutoGen `SelectorGroupChat`. All agents see the same conversation.
- **Who speaks next:** a function in code (`choose_next_speaker`), not a model call: Tutor, then Quiz_Generator, then Evaluator. `REVISE_LESSON` goes back to the Tutor and `REVISE_QUIZ` to the Quiz_Generator. This is predictable and saves free tier calls.
- **Termination:** the first of `VERDICT: APPROVED` from the Evaluator, `NEED_INFO:` from the Tutor, or 10 messages (`MaxMessageTermination`).
- **Consolidated response:** code joins the latest lesson and latest quiz and says whether they were approved. If not, it is marked `NOT APPROVED` with the last review.
- **Error handling:** bad input is rejected before any API call; a missing key gives a clear message; the client retries rate limits; if the service fails midway, the conversation so far is kept and marked `INCOMPLETE`.
- **Extra check:** code checks the quiz format (question count, options A to D, answer key), independently of the Evaluator.

## Technology
AutoGen `autogen-agentchat` and `autogen-ext[openai]` 0.7.5, model `openai/gpt-oss-120b` on the Groq free tier through its OpenAI compatible endpoint. Gemini or a local Ollama model can be selected with `LLM_PROVIDER` (these two were not tested in this lab).

## Installation, configuration and execution

### Google Colab
1. Upload `Lab5_AutoGen_MultiAgent.ipynb` to https://colab.research.google.com/ (**File > Upload notebook**).
2. Click the key icon in the left sidebar, add a secret named `GROQ_API_KEY`, paste your free key from https://console.groq.com/keys and switch on **Notebook access**.
3. **Runtime > Run all**.

### Local machine (Python 3.11 or newer)
```bash
cd Lab5_AutoGen_MultiAgent
pip install -r requirements.txt
cp .env.example .env          # then put your key in .env (Git ignores it)
python main.py "Explain mean, median and mode" --questions 3 --level beginner
python run_scenarios.py       # the five test scenarios, saved in logs/
pytest -q                     # 19 offline tests, no key needed
```

## Files
| File | What it holds |
|---|---|
| `study_team.py` | Agents, group chat, speaker rule, termination, validation, error handling |
| `personas.py`, `agent_personas.md` | Personas and system instructions |
| `llm_config.py` | Model service setup and key loading |
| `main.py` | Run one study session |
| `run_scenarios.py` | Run the five test scenarios |
| `test_study_team.py` | Offline tests using AutoGen's replay (scripted) model |
| `Lab5_AutoGen_MultiAgent.ipynb` | Self contained notebook. Its saved outputs come from running it on a local machine, not in Colab |
| `architecture.png`, `architecture.svg` | Architecture diagram |
| `logs/` | Group chat conversation logs and `summary.json` |
| `screenshots/` | Output images |
| `reflection.md` | Reflective learning answers |

## Testing results
Real runs on `openai/gpt-oss-120b` with the final instructions (`python run_scenarios.py`). Message counts include the student's request.

| Test | Scenario | Result | Messages | Tokens (in + out) | Log |
|---|---|---|---|---|---|
| 1 | Simple task: mean, median, mode | Approved | 4 | 3,001 | [test_1](logs/test_1.md) |
| 2 | Complex task: confusion matrix, precision, recall, F1 | Approved | 4 | 3,807 | [test_2](logs/test_2.md) |
| 3 | Feedback and refinement: p-values | Approved after a revision, **but see the human check** | 6 | 8,207 | [test_3](logs/test_3.md) |
| 4 | Invalid input: empty, `12345 ??`, 50 questions | Rejected before any API call | 0 | 0 | [test_4](logs/test_4.md) |
| 4 | Incomplete input: "help me study for tomorrow" | Tutor asked for the topic, chat ended | 2 | 426 | [test_4](logs/test_4.md) |
| 5 | Termination: limit of 4 messages | Stopped by the limit, response marked NOT APPROVED | 4 | 3,128 | [test_5](logs/test_5.md) |

### Observations on agent communication
- Each agent kept to its role in the final runs: the Tutor never wrote questions and the Evaluator never rewrote content.
- **Feedback worked.** In Test 3 the Evaluator noticed that one question had two valid answers, and the Quiz_Generator fixed it. In the [notebook](Lab5_AutoGen_MultiAgent.ipynb) run of Test 1, it caught an answer key that contradicted itself.
- Tests 1 and 2 needed one pass each, so the "complex" task did not need more turns than the simple one. A harder topic does not by itself cause more interaction.
- Tokens grow quickly with each round because every agent reads the whole conversation (about 3,000 for one pass, 8,200 with one revision, 18,500 with the first instructions).
- The model's output differs from run to run, so a rerun will not give the same text.

### Improving the system from what testing showed
| Version of the instructions | What happened in Test 3 | Change made next |
|---|---|---|
| First ([log](logs/test_3_before_prompt_fix.md)) | Quiz_Generator repeated the lesson instead of a quiz; the Evaluator kept asking for optional extras and the chat hit 10 messages without approval | Quiz_Generator replies with the quiz only; Evaluator asks for changes only to fix errors or missed requirements |
| Second ([log](logs/test_3_errors_missed.md)) | Approved, but with a wrong p-value (0.004, correct 0.0062) and a question with three correct options | Evaluator marks all four options one by one; Tutor uses only hand checkable arithmetic |
| Final ([log](logs/test_3.md)) | The ambiguous option was caught. A wrong p-value calculation still got through | Documented below as a limitation |

### Validation of the AI generated answers
I checked the numbers in the final outputs by hand. Tests 1, 2 and 5 were correct. **Test 3 was not:**
- In the [script run](logs/test_3.md), the lesson gives 0.055 as the two-sided p-value for 8 heads in 10 flips. That is the one-sided value. The two-sided value is 112/1024 = **0.109**.
- In the notebook run, the lesson gives 0.088. This is also wrong for the same example; the answer is again **0.109**.

The Evaluator approved both. All three agents use the same model, so the reviewer can share the writer's blind spot.

## Screenshots
These images show the real text of the logs and test run, rendered as images. They are not captures of a terminal or Colab window.

**Test 1: collaboration**

![Test 1](screenshots/test1_collaboration.png)

**Test 3: the Evaluator's feedback and approval**

![Test 3](screenshots/test3_feedback.png)

**Test 4: invalid and incomplete input**

![Test 4](screenshots/test4_invalid_input.png)

**Test 5: termination**

![Test 5](screenshots/test5_termination.png)

**Offline tests**

![pytest](screenshots/pytest.png)

## Limitations
- The Evaluator is not a fact checker. It missed calculation errors, so a person must verify the output. A calculator or code execution tool for the Evaluator would be the next thing to add.
- Test 3 and 5 use a review rule that makes the Evaluator ask for one improvement first, so that refinement can be observed on demand.
- The topic check in code only catches obviously bad input; vague requests rely on the Tutor.
- Free tier rate limits can slow or stop long sessions.
