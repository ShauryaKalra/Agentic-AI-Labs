# Lab 1: Building a Custom GPT Assistant with a Persona and Instructions

Subject: Agentic AI

## Objective
Design a customised GPT for a real-world use: a **Placement Prep Coach** that runs mock interviews, reviews resume bullets and explains core topics for engineering students. Define its persona, objectives, instructions, constraints and expected output, test it with at least five prompts, then refine the instructions.

## Files
| File | What it holds |
|---|---|
| [gpt_configuration.md](gpt_configuration.md) | Name, description, persona, full instructions, conversation starters, capabilities, version history |
| [test_prompts_and_evaluation.md](test_prompts_and_evaluation.md) | The five test prompts, results table, observations, refinement log |
| `screenshots/` | Screenshots of the GPT builder and of each test |

## Implementation steps
1. Open ChatGPT, go to **Explore GPTs > Create > Configure**.
2. Copy the name, description, instructions and conversation starters from `gpt_configuration.md`.
3. Turn off web search, canvas, image generation and code interpreter (the coach should answer from its instructions).
4. Run the five prompts from `test_prompts_and_evaluation.md` in the Preview pane. Screenshot each reply into `screenshots/`.
5. Score each reply, note what failed, change the instructions, and re-run the failing prompt.
6. Save the improved instructions as version 2 and record the change.

## Design summary
- **Persona:** calm senior engineer, honest and encouraging.
- **Objectives:** mock interviews, resume review, concept explanation.
- **Constraints:** stays on placement topics, never invents numbers or company question banks, never promises jobs.
- **Output:** short structured replies under 200 words, with a score and next steps in interview mode.

## Execution procedure
No code is needed. A paid ChatGPT plan is required to create and publish a custom GPT. The GPT can be shared by link (keep it private or "anyone with the link").

## Status
- [x] Configuration and test plan written
- [ ] GPT created in ChatGPT and link added here: `[[ADD GPT LINK]]`
- [ ] Five tests run, screenshots saved, results table filled in
- [ ] Instructions refined to version 2
- [ ] Learning outcomes written

## Learning outcomes
Written after testing, see the last section of [test_prompts_and_evaluation.md](test_prompts_and_evaluation.md). Topics covered by the lab: persona design, writing instructions and constraints, controlling output format, systematic prompt testing and iterative refinement.
