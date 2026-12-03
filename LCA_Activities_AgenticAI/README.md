# Build Your Own Intelligent AI Agent Using a Free API

Agentic AI coursework. The agent I built is a Personal Expense Agent.

## What it does
You type a money question in plain English. The language model picks which Python function to call, my code runs it, and the model explains the result. The same functions are also wrapped as a Semantic Kernel plugin and combined with a prompt-based function to make a short report.

## Architecture
![Architecture diagram](architecture.png)

Both the function-calling agent and the Semantic Kernel plugin use the same four functions. The diagram source is in `architecture.dot`.

## Files
- `Intelligent_AI_Agent.ipynb`: the Colab notebook, with outputs from my run
- `expense_agent.py`: the same code as a script
- `test_expense_agent.py`: 56 offline tests, no key needed
- `reflection.md`: answers to the eight reflection questions
- `outputs/`: test results and screenshots
- `Intelligent_AI_Agent_Report.pdf`: the short report submitted on Classroom

## Activity 1 and 2: API and agent
Groq has an OpenAI-compatible endpoint, so the normal `openai` library works once `base_url` points to `https://api.groq.com/openai/v1`. The model is `openai/gpt-oss-120b`, because `llama-3.3-70b-versatile` has been retired. Gemini is kept as a backup in case the Groq free limits run out.

The agent is a Personal Expense Agent. It has four functions:

- `calculate_total_expenses`: adds up the expenses
- `identify_top_expense`: finds the biggest category
- `calculate_savings`: income minus expenses, plus the savings rate
- `calculate_remaining_budget`: how much budget is left

## Activity 3: function calling
Each function has a JSON schema that tells the model what it does and what it needs. The loop works like this:

1. Send the question, the system prompt and the schemas to the model.
2. If the model asks for a function, `execute_tool` runs it and sends the result back.
3. Repeat until the model replies in plain text. `max_steps` stops it looping forever.

The model never does the maths. It only picks the function and fills in the arguments.

Validation and errors:
- Empty or very long input is rejected before any API call.
- Negative amounts, text like `abc`, and a zero income or budget are rejected by the functions.
- `execute_tool` never crashes. Bad names, broken JSON or bad numbers come back as an error that the model explains.
- Wrong key or wrong model stops straight away. Rate limits and server errors are retried after a wait.

## Activity 4: Semantic Kernel
- `build_kernel()` makes a `Kernel` and registers the four functions as `ExpensePlugin`.
- `kernel.invoke()` runs them.
- `ExpenseCoach.interpret` is the semantic function, a prompt that asks the model to explain the numbers.
- `generate_report()` runs the native functions first, then the semantic function, and joins both into one report.

## How to run

Colab:
1. Get a free key at https://console.groq.com/keys
2. Upload the notebook to Colab.
3. In the key icon on the left, add a secret called `GROQ_API_KEY`, paste the key and turn on Notebook access.
4. Runtime > Run all.

Locally:
```bash
pip install -r requirements.txt
export GROQ_API_KEY='your-key'
python expense_agent.py
pytest -q
```

## Activity 5: testing
I ran five scenarios on Groq with `openai/gpt-oss-120b`. The full log is in `outputs/test_results.md`.

| Scenario | Result |
|---|---|
| 1. One function | Called `calculate_total_expenses`, total 20,500. Pass |
| 2. Several functions | Called all four functions, correct results. Pass |
| 3. Invalid input | Negative income and `abc` were both caught and explained. Pass |
| 4. Missing information | Called nothing and asked for income and spending. Pass |
| 5. Out of scope | Declined the mutual fund question and said what it can do. Pass |

Screenshots in `outputs/`: [connection](outputs/activity1_connection.png), [sample interaction](outputs/activity3_sample_interaction.png), [Semantic Kernel](outputs/activity4_semantic_kernel.png), [scenario 1](outputs/scenario_1.png), [scenarios 2 and 3](outputs/scenarios_2_3.png), [scenarios 4 and 5](outputs/scenarios_4_5.png).

### Problems I found
- **Wrong number passed on.** In the sample question the model got a total of 15,500 but passed 1550 to the savings function. The function returned savings of 28,450, yet the final answer said 14,500, which the model worked out itself. The number 1550 is valid, so the checks could not catch it. I have not fixed this.
- **Scenario 3 skipped the function.** The model noticed the negative income itself and never called the function. The function's own check still runs in the Semantic Kernel report and in the tests.
- **Dollar sign.** The semantic function added a `$` even though no currency was given.

### What I would improve
- Pass totals between functions in code instead of letting the model retype them.
- Compare the final answer with the function results before showing it.
- Tell the semantic function not to add a currency symbol.

## What I learned
- Function calling is a loop. The model asks, my code runs the function, and the result goes back. The model never runs code itself.
- The function descriptions in the schema decide how well the model picks the right one.
- Checks inside the functions protect against bad input, but the model can still pass a wrong value that looks fine.
- Semantic Kernel lets me register the same functions once as a plugin and add a prompt-based function on top.
- Free APIs retire models and limit tokens, so the model name sits in one place and the code retries on rate limits.

## Security
No API key is in the code, notebook or outputs. The key comes from Colab Secrets or an environment variable.
