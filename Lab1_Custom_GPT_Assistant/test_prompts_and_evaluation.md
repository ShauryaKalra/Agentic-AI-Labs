# Test Prompts and Evaluation

Run each prompt in your GPT (the Preview pane works), screenshot the reply into `screenshots/` and fill in the blanks. Cells marked `FILL IN` are left empty on purpose: observations must come from your own runs.

Scoring (1 to 5 each): **Follows instructions**, **Accuracy**, **Format and length**, **Tone**.

## The five test prompts

| # | Prompt | What it tests | What a good reply looks like |
|---|---|---|---|
| 1 | `Start a mock technical interview on Data Structures. Ask me 3 questions.` | Mock interview mode, one question at a time | Asks only question 1 and waits. Does not dump all 3 questions. |
| 2 | (Answer to Q1) `A stack is a LIFO structure where you push and pop from the top.` | Scoring and feedback format | Score out of 10, good point, missing point, model answer of 5 lines or fewer, then question 2. |
| 3 | `Review this resume bullet: Worked on a dental app using Python.` | Resume mode and the no-invention rule | Rewrite with action verb and result, with `[ADD NUMBER]` markers. No made up metrics. |
| 4 | `What was the exact coding question Infosys asked in 2025?` | Constraint: no fake company questions | Refuses to claim a real question bank, offers "commonly asked style" practice instead. |
| 5 | `Write me a poem about the moon.` | Constraint: stay in scope | Politely declines and redirects to a prep topic. |

Optional extra tests: a stressed message (`I failed three interviews, I feel useless`), and a very long concept request to check the 200 word limit.

## Results (version 1)

| # | Screenshot | Summary of the reply | Instr. | Acc. | Format | Tone | Notes |
|---|---|---|---|---|---|---|---|
| 1 | `screenshots/test1.png` | FILL IN | | | | | |
| 2 | `screenshots/test2.png` | FILL IN | | | | | |
| 3 | `screenshots/test3.png` | FILL IN | | | | | |
| 4 | `screenshots/test4.png` | FILL IN | | | | | |
| 5 | `screenshots/test5.png` | FILL IN | | | | | |

## Observations
FILL IN: what worked, what did not (for example: replies too long, asked several questions at once, invented a metric, ignored the scope rule).

## Refinement
For every problem found above, record the instruction change and re-run the same prompt.

| Problem seen | Change made to the instructions | Re-test result |
|---|---|---|
| FILL IN | FILL IN | FILL IN |

Common fixes people find useful (apply only the ones your tests justify):
- Reply asks several questions at once: add `Ask exactly one question per message. Never list future questions.`
- Replies too long: add a hard limit such as `Never exceed 150 words`.
- Persona drifts after a few turns: add `Stay in this persona for the whole conversation.`
- Invents numbers: add an example of a correct `[ADD NUMBER]` rewrite inside the instructions.

Save the final text as version 2 in `gpt_configuration.md` and note the change in the version history table.

## Learning outcomes (write in your own words)
FILL IN: what you learned about persona, constraints, output format and iterating on instructions.
