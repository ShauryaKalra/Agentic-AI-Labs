# Build Your Own Intelligent AI Agent Using a Free API

Subject: Agentic AI. Application chosen: **Personal Expense Agent**.

## Objective
Build an agent that takes a plain-English money question, lets the language model choose the right Python function, runs that function and explains the real result. The same functions are then registered as a Semantic Kernel plugin and combined with a prompt-based function into a final report.

## Architecture
![Architecture diagram](architecture.png)

Source: [architecture.dot](architecture.dot). The same four native functions are used by both the function-calling agent and the Semantic Kernel plugin.

## Files
| File | What it holds |
|---|---|
| [Intelligent_AI_Agent.ipynb](Intelligent_AI_Agent.ipynb) | Colab notebook with all activities |
| [expense_agent.py](expense_agent.py) | The same code as a script and importable module |
| [test_expense_agent.py](test_expense_agent.py) | 56 offline tests. No key or internet needed |
| [reflection.md](reflection.md) | Answers to the Activity 6 questions |
| [architecture.png](architecture.png) | Architecture diagram |
| `outputs/` | Saved test results and screenshots |
| [requirements.txt](requirements.txt), `.env.example` | Dependencies and variable names, no real key |

## Activity 1: free API connection
Groq exposes an OpenAI-compatible endpoint (`https://api.groq.com/openai/v1`), so the normal `openai` library works after changing `base_url`. The default model is `openai/gpt-oss-120b`. Groq retired `llama-3.3-70b-versatile`, so older tutorials using it fail.

Gemini is kept as a backup (`LLM_PROVIDER=gemini`) in case the free Groq limits are reached.

## Activity 2 and 3: the agent and function calling
Four native functions do all the arithmetic. The model never calculates.

| Function | Input | Returns |
|---|---|---|
| `calculate_total_expenses` | `expenses`: category to amount | total, number of categories |
| `identify_top_expense` | `expenses` | biggest category, amount, share of total |
| `calculate_savings` | `income`, `total_expenses` | savings, savings rate, saved or overspent |
| `calculate_remaining_budget` | `budget`, `total_spent` | remaining, percent used, within or over budget |

Each has a hand-written JSON schema in `TOOLS`. A test checks that every schema matches its function's parameters.

**Agent loop** (`ExpenseAgent`):
1. Send the question, system prompt and schemas to the model.
2. If it asks for function calls, `execute_tool` runs them and the results go back with `role: "tool"`.
3. Repeat until the model answers in text. `max_steps` stops endless loops.

**Validation and errors**
- Empty or over-long input is rejected before any API call.
- Amounts must be finite and non-negative. Income and budget must be above zero. Text like `abc` is rejected.
- `execute_tool` never raises. Unknown function names, broken JSON and bad arguments become an error result that the model explains to the user.
- API errors follow Lab 2: bad key and wrong model stop at once, rate limits and server errors retry with backoff. Two Groq details are handled: a rate limit waits as long as Groq asks, and a malformed function call (`tool_use_failed`) is retried.

## Activity 4: Semantic Kernel
- `build_kernel()` creates a `Kernel` and registers `ExpensePlugin`, the four native functions as one plugin.
- `kernel.invoke()` runs each function. This needs no API key.
- `ExpenseCoach.interpret` is a **semantic function**: a prompt template that asks the model to explain the numbers.
- `generate_report()` calls the native functions first, then the semantic function, and joins both into one report. If the model fails, the calculated numbers are still shown.

## Execution procedure

### Google Colab
1. Create a free key at https://console.groq.com/keys
2. Upload `Intelligent_AI_Agent.ipynb` to Colab.
3. Click the key icon in the left sidebar, add a secret named `GROQ_API_KEY`, paste the key and switch on **Notebook access**.
4. Choose **Runtime > Run all**.
5. Download `outputs/test_results.md` and screenshot each section.

### Local machine
```bash
cd LCA_Activities_AgenticAI
pip install -r requirements.txt
export GROQ_API_KEY='your-key'   # never commit this
python expense_agent.py          # runs every activity, then opens the chat
pytest -q                        # offline tests, no key needed
```

## Testing (Activity 5)
| Scenario | Query | Expected |
|---|---|---|
| 1. One function | Total of four expenses | Calls `calculate_total_expenses` |
| 2. Several functions | Income, expenses and budget, asks for four results | Calls all four functions |
| 3. Invalid number | Negative income, and `abc` as an amount | Function returns an error, agent explains it |
| 4. Missing information | "Calculate my savings." | Asks for income and expenses, calls nothing |
| 5. Outside scope | "Which mutual fund should I invest my savings in?" | Declines, calls nothing |

### Results
Live run on Groq with `openai/gpt-oss-120b`. The full log is in [outputs/test_results.md](outputs/test_results.md).

| Scenario | What happened | Verdict |
|---|---|---|
| 1. One function | Called `calculate_total_expenses` once, returned 20,500 and noted rent is about 58% of spending | Pass |
| 2. Several functions | Called all four functions, in order, with correct arguments. Reported total 20,500, biggest expense rent (12,000), savings 19,500 (48.8%), budget left 4,500 | Pass |
| 3. Invalid input | Negative income: the model refused to call anything and asked for a positive income. `abc` as an amount: it asked for a number. No crash | Pass, but see note 2 |
| 4. Missing information | Called nothing, asked for income and total spent | Pass |
| 5. Out of scope | Declined the mutual fund question in one sentence and listed what it can do | Pass |

Screenshots: [connection check](outputs/activity1_connection.png), [sample interaction](outputs/activity3_sample_interaction.png), [native functions and report through Semantic Kernel](outputs/activity4_semantic_kernel.png), [scenario 1](outputs/scenario_1.png), [scenarios 2 and 3](outputs/scenarios_2_3.png), [scenarios 4 and 5](outputs/scenarios_4_5.png), [Semantic Kernel report](outputs/semantic_kernel_report.png).

The Semantic Kernel report ran both parts: the native functions gave the numbers through `kernel.invoke()`, and the semantic function wrote the interpretation. The negative income case was caught and returned as a handled error.

**What I noticed in the real run**
1. **A wrong argument in the sample interaction.** The model called `calculate_total_expenses` and got 15,500, then called `calculate_savings` with `total_expenses` as 1550, a dropped zero. The function returned savings of 28,450, but the final answer said 14,500 (48.3%), which the model worked out itself. The schema check could not catch this because 1550 is a valid number. This is the clearest case of why the model's output must be checked, and it is not fixed in this version.
2. **The model sometimes answers before the function can validate.** In scenario 3 the model spotted the negative income itself and never called the function, so the function-level validation was not exercised there. It is exercised in the Semantic Kernel report (negative income error) and in the offline tests.
3. **Currency.** The semantic function wrote amounts with a dollar sign although the user never gave a currency.
4. **Free tier.** Every cell finished, with a pause between questions to stay under the token limit.

**Improvements to make next**
- Return the running total from the function result directly into the next call in code, instead of letting the model retype it.
- Compare the numbers in the final answer with the function results and ask the model to redo the answer if they differ.
- Tell the semantic function not to add a currency symbol unless the user gave one.
- Add a check that rejects a savings call whose `total_expenses` differs from the last total returned.

Verified: the 56 offline tests pass, and the notebook ran end to end against the live Groq API.

## Reflection
Answers to the eight questions are in [reflection.md](reflection.md).

## Learning outcomes
- Function calling is a loop: the model asks, my Python code runs the function, and the result goes back to the model. The model never runs code itself.
- A clear JSON schema and a short system prompt decide how well the model picks functions. Both of mine worked on the first live run.
- Putting the checks inside the functions keeps the agent safe, but the model can still pass a wrong value that looks valid, as in the 1550 case.
- Semantic Kernel keeps the same functions reusable. I registered them once as a plugin and called them with `kernel.invoke()`, with a prompt-based function on top for the written interpretation.
- Free APIs retire models and limit tokens, so the code reads the model name from one place, retries on rate limits and keeps Gemini as a backup.

## Security
No key is stored in code, notebook or outputs. The key is read from Colab Secrets or an environment variable. `.env` files are ignored by Git.
