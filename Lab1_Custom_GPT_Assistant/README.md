# Lab 1: Building a Custom GPT Assistant with a Persona and Instructions

Subject: Agentic AI

## Objective
Design a customised assistant for a real-world use, a **Study Planner Coach** for college students. Define its persona, objectives, instructions, constraints and expected output, test it with at least five prompts, then refine the instructions.

## Platform note
OpenAI's help pages state that new custom GPTs [cannot be created on personal ChatGPT accounts](https://help.openai.com/en/articles/8554407-gpts-in-chatgpt) (Free, Go, Plus or Pro), and that [custom GPTs are being retired](https://help.openai.com/en/articles/20001519-custom-gpt-retirement-and-migration-faq), with 11 December 2026 listed as the standard date. Checked on 1 December 2026.

So this lab uses a **ChatGPT Project**, which OpenAI's retirement FAQ names as an option for people who used a GPT for ongoing work. The persona, instructions, constraints and testing are the same. The difference is that a project is not published or shared as a GPT.

## Files
| File | What it holds |
|---|---|
| [gpt_configuration.md](gpt_configuration.md) | Persona, objectives, full instructions, conversation starters, settings, version history |
| [test_prompts_and_evaluation.md](test_prompts_and_evaluation.md) | Test prompts, pass conditions, version 1 and 2 results, refinement log |
| [pilot_run.md](pilot_run.md) | First trial with a setup mistake, what it showed |
| `screenshots/` | Screenshots of the project settings and each test |

## Implementation and execution
1. In ChatGPT, choose **New project** and name it `Study Planner Coach`. Pick project-only memory if it is offered.
2. Open the project settings and paste the version 1 instructions from `gpt_configuration.md`.
3. Screenshot the settings as `screenshots/v1_instructions.png`.
4. Run the six prompts and screenshot each reply.
5. Score each reply and write what failed.
6. Change the instructions, re-run the failed prompts and record the result as version 2.

## Status
- [x] Configuration and test plan written
- [x] Pilot run of tests 1 to 5 documented
- [x] Project created
- [x] Six version 1 tests run, screenshots saved, results and observations filled in
- [x] Version 2 instructions written
- [x] Version 2 re-tests run and recorded
- [x] Screenshot of the version 2 instructions saved
- [x] Learning outcomes written

## Learning outcomes
Recorded after testing, in the last section of [test_prompts_and_evaluation.md](test_prompts_and_evaluation.md).
