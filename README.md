# Agentic AI Labs

Lab work for the subject **Agentic AI** by Shaurya Kalra. Labs 1 and 2 build the same real-world assistant, a study planner for college students, first with instructions only and then in code. The LCA activity adds an agent with function calling.

| Lab | Topic | Folder |
|---|---|---|
| 1 | Building a Custom GPT Assistant with a Persona and Instructions | [Lab1_Custom_GPT_Assistant](Lab1_Custom_GPT_Assistant/) |
| 2 | OpenAI API Integration with Python for Chat Completions | [Lab2_OpenAI_Chat_Completions](Lab2_OpenAI_Chat_Completions/) |
| LCA | Build Your Own Intelligent AI Agent Using a Free API (Personal Expense Agent) | [LCA_Activities_AgenticAI](LCA_Activities_AgenticAI/) |

## Objectives
- Define an assistant's persona, objectives, instructions, constraints and output format.
- Test it with a fixed set of prompts and refine it from what the tests show.
- Call a chat model from Python with secure credentials.
- Build single-turn and multi-turn conversations with memory and error handling.
- Let a model choose and call native Python functions, then run the same functions through Semantic Kernel.

## Implementation steps
1. **Lab 1:** write the configuration, set it up in a ChatGPT Project, run six test prompts, refine the instructions. A [platform note](Lab1_Custom_GPT_Assistant/README.md#platform-note) explains why a project is used.
2. **Lab 2:** build the assistant with the `openai` library on Gemini's OpenAI compatible endpoint, add memory and exception handling, then test it.
3. **LCA activity:** build a Personal Expense Agent with four native functions, JSON schemas and a function-calling loop on Groq, then wrap the functions as a Semantic Kernel plugin with a prompt-based function.

## Execution procedure
- Lab 1 needs only a ChatGPT account. Follow the [Lab 1 README](Lab1_Custom_GPT_Assistant/README.md).
- Lab 2 needs a Gemini API key. Open the notebook in Google Colab, add the secret `GEMINI_API_KEY` and run all cells. See the [Lab 2 README](Lab2_OpenAI_Chat_Completions/README.md).
- The LCA activity needs a free Groq API key. Add the secret `GROQ_API_KEY` in Colab and run all cells. See the [activity README](LCA_Activities_AgenticAI/README.md).

## Learning outcomes
Each lab records its own: [Lab 1](Lab1_Custom_GPT_Assistant/test_prompts_and_evaluation.md#learning-outcomes), [Lab 2](Lab2_OpenAI_Chat_Completions/README.md#learning-outcomes) and the [LCA activity](LCA_Activities_AgenticAI/README.md#learning-outcomes).

## Repository layout
```
README.md
.gitignore
.env.example
Lab1_Custom_GPT_Assistant/       configuration, test plan, screenshots
Lab2_OpenAI_Chat_Completions/    code, notebook, tests, outputs
LCA_Activities_AgenticAI/        agent, notebook, tests, diagram, reflection, outputs
```

## Security
No API keys or passwords are stored in this repository. Keys are read from Google Colab Secrets or environment variables. `.env` files are ignored by Git.
