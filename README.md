# Agentic AI Labs

Lab work for the subject **Agentic AI** by Shaurya Kalra. Both labs build the same real-world assistant, a study planner for college students, first with instructions only and then in code.

| Lab | Topic | Folder |
|---|---|---|
| 1 | Building a Custom GPT Assistant with a Persona and Instructions | [Lab1_Custom_GPT_Assistant](Lab1_Custom_GPT_Assistant/) |
| 2 | OpenAI API Integration with Python for Chat Completions | [Lab2_OpenAI_Chat_Completions](Lab2_OpenAI_Chat_Completions/) |

## Objectives
- Define an assistant's persona, objectives, instructions, constraints and output format.
- Test it with a fixed set of prompts and refine it from what the tests show.
- Call a chat model from Python with secure credentials.
- Build single-turn and multi-turn conversations with memory and error handling.

## Implementation steps
1. **Lab 1:** write the configuration, set it up in a ChatGPT Project, run six test prompts, refine the instructions. A [platform note](Lab1_Custom_GPT_Assistant/README.md#platform-note) explains why a project is used.
2. **Lab 2:** build the assistant with the `openai` library on Gemini's OpenAI compatible endpoint, add memory and exception handling, then test it.

## Execution procedure
- Lab 1 needs only a ChatGPT account. Follow the [Lab 1 README](Lab1_Custom_GPT_Assistant/README.md).
- Lab 2 needs a Gemini API key. Open the notebook in Google Colab, add the secret `GEMINI_API_KEY` and run all cells. See the [Lab 2 README](Lab2_OpenAI_Chat_Completions/README.md).

## Learning outcomes
Each lab records its own: [Lab 1](Lab1_Custom_GPT_Assistant/test_prompts_and_evaluation.md#learning-outcomes) and [Lab 2](Lab2_OpenAI_Chat_Completions/README.md#learning-outcomes).

## Repository layout
```
README.md
.gitignore
.env.example
Lab1_Custom_GPT_Assistant/       configuration, test plan, screenshots
Lab2_OpenAI_Chat_Completions/    code, notebook, tests, outputs
```

## Security
No API keys or passwords are stored in this repository. Keys are read from Google Colab Secrets or environment variables. `.env` files are ignored by Git.
