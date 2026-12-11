# Agentic AI Labs

Lab work for the subject **Agentic AI** by Shaurya Kalra. Labs 1 and 2 build the same real-world assistant, a study planner for college students, first with instructions only and then in code. The LCA activity adds an agent with function calling. Labs 3 and 4 are data science services: a FastAPI API for student performance and a Semantic Kernel function chain for sales data. Lab 6 is a CrewAI placement preparation crew that runs on a local Ollama model. Lab 7 is a behaviour tree for a campus delivery robot, Lab 8 is a campus help-desk assistant whose actions pass through control barriers, Lab 9 answers student questions from official PDFs with retrieval-augmented generation, and Lab 10 improves a quiz-writing prompt in five measured steps.

| Lab | Topic | Folder |
|---|---|---|
| 1 | Building a Custom GPT Assistant with a Persona and Instructions | [Lab1_Custom_GPT_Assistant](Lab1_Custom_GPT_Assistant/) |
| 2 | OpenAI API Integration with Python for Chat Completions | [Lab2_OpenAI_Chat_Completions](Lab2_OpenAI_Chat_Completions/) |
| 3 | Creating a FastAPI Service with Custom Actions and OpenAPI Specification | [Lab3_FastAPI_DataScience](Lab3_FastAPI_DataScience/) |
| 4 | Building a Semantic Kernel Service Wrapper with Function Chains | [Lab4_SemanticKernel_FunctionChains](Lab4_SemanticKernel_FunctionChains/) |
| 5 | Building an AutoGen Multi-Agent System with Group Chat Collaboration | [Lab5_AutoGen_MultiAgent](Lab5_AutoGen_MultiAgent/) |
| 6 | Implementing CrewAI Role-Based Agents with Task Coordination | [Lab6](Lab6/) |
| 7 | Implementing Behavior Trees with Python for Autonomous Agents | [Lab7](Lab7/) |
| 8 | Developing a GPT Assistant with Actions and Control Barriers | [Lab8](Lab8/) |
| 9 | Building a RAG System with LangChain and a Vector Database | [Lab9](Lab9/) |
| 10 | Systematic Prompt Engineering with Evaluation Rubrics | [Lab10](Lab10/) |
| LCA | Build Your Own Intelligent AI Agent Using a Free API (Personal Expense Agent) | [LCA_Activities_AgenticAI](LCA_Activities_AgenticAI/) |

## Objectives
- Define an assistant's persona, objectives, instructions, constraints and output format.
- Test it with a fixed set of prompts and refine it from what the tests show.
- Call a chat model from Python with secure credentials.
- Build single-turn and multi-turn conversations with memory and error handling.
- Let a model choose and call native Python functions, then run the same functions through Semantic Kernel.
- Serve data science actions through a REST API with validation and an OpenAPI specification.
- Register native functions as Semantic Kernel plugins and chain them behind a service wrapper.
- Make several agents with different roles collaborate in an AutoGen group chat with clear stopping rules.
- Coordinate role-based CrewAI agents through sequential and hierarchical processes, and observe them with logs, callbacks and usage metrics.
- Control an autonomous agent with a behaviour tree of selectors, sequences, decorators and a blackboard.
- Check every action a model proposes against control barriers before it runs, and log each decision.
- Answer questions from documents with a LangChain RAG pipeline over a persisted Chroma vector store, with citations.
- Improve a prompt one technique at a time and measure each version with automatic checks, a rubric and an LLM-as-judge.

## Implementation steps
1. **Lab 1:** write the configuration, set it up in a ChatGPT Project, run six test prompts, refine the instructions. A [platform note](Lab1_Custom_GPT_Assistant/README.md#platform-note) explains why a project is used.
2. **Lab 2:** build the assistant with the `openai` library on Gemini's OpenAI compatible endpoint, add memory and exception handling, then test it.
3. **LCA activity:** build a Personal Expense Agent with four native functions, JSON schemas and a function-calling loop on Groq, then wrap the functions as a Semantic Kernel plugin with a prompt-based function.
4. **Lab 3:** build a FastAPI service over a student dataset with GET endpoints, three custom actions (marks analysis, outlier detection, mark prediction), validation, tests and the generated `openapi.json`.
5. **Lab 4:** build seven native functions in three Semantic Kernel plugins, a service wrapper that runs them, and a six step chain that cleans, analyses and reports on messy sales data.
6. **Lab 5:** build a Tutor, Quiz_Generator and Evaluator in an AutoGen group chat with revision loops, termination limits and five tested scenarios.
7. **Lab 6:** build a Job Market Analyst, Skill Gap Advisor and Study Plan Coach in CrewAI, chain their tasks with context, run them sequentially and under a Placement Officer manager, and log every run.
8. **Lab 7:** build a delivery robot behaviour tree in py_trees with a battery priority branch, a retry and a timeout, and run five scenarios.
9. **Lab 8:** build CampusBot with seven function-calling tools on Gemini's OpenAI compatible endpoint, six barrier checks with h(x) values, user confirmation for risky actions and a CSV action log.
10. **Lab 9:** load three public PDFs, split and embed them with MiniLM into Chroma, answer with Gemini and citations, then evaluate 10 questions and compare chunk sizes, k and MMR.
11. **Lab 10:** write five versions of a CampusBot quiz prompt (baseline, role, JSON schema, few-shot, self-check), run each on 5 topics 3 times, check the JSON with Python, score with a rubric by hand and with an LLM judge, and compare.

## Execution procedure
- Lab 1 needs only a ChatGPT account. Follow the [Lab 1 README](Lab1_Custom_GPT_Assistant/README.md).
- Lab 2 needs a Gemini API key. Open the notebook in Google Colab, add the secret `GEMINI_API_KEY` and run all cells. See the [Lab 2 README](Lab2_OpenAI_Chat_Completions/README.md).
- The LCA activity needs a free Groq API key. Add the secret `GROQ_API_KEY` in Colab and run all cells. See the [activity README](LCA_Activities_AgenticAI/README.md).
- Lab 3 and Lab 4 need no API key. `pip install -r requirements.txt`, then `uvicorn main:app --reload` (Lab 3) or `python main.py` (Lab 4). See the [Lab 3 README](Lab3_FastAPI_DataScience/README.md) and [Lab 4 README](Lab4_SemanticKernel_FunctionChains/README.md).
- Lab 5 needs a free Groq API key. See the [Lab 5 README](Lab5_AutoGen_MultiAgent/README.md).
- Lab 6 needs no API key. It runs on `llama3.2` in Ollama. See the [Lab 6 run guide](Lab6/RUN_GUIDE.md).
- Lab 7 needs no API key. `pip install -r requirements.txt`, then `python lab7_behavior_tree.py --scenario normal`. See the [Lab 7 README](Lab7/README.md).
- Lab 8 needs a Gemini API key in `Lab8/.env` (copy `.env.example`). See the [Lab 8 run guide](Lab8/RUN_GUIDE.md).
- Lab 9 needs a Gemini API key in `Lab9/.env`. The embeddings run locally. See the [Lab 9 run guide](Lab9/RUN_GUIDE.md).
- Lab 10 needs a Gemini API key in `Lab10/.env`. See the [Lab 10 run guide](Lab10/RUN_GUIDE.md).

## Learning outcomes
Each lab records its own: [Lab 1](Lab1_Custom_GPT_Assistant/test_prompts_and_evaluation.md#learning-outcomes), [Lab 2](Lab2_OpenAI_Chat_Completions/README.md#learning-outcomes) the [LCA activity](LCA_Activities_AgenticAI/README.md#learning-outcomes), [Lab 3](Lab3_FastAPI_DataScience/README.md#results-and-learning-outcomes) and [Lab 4](Lab4_SemanticKernel_FunctionChains/README.md#learning-outcomes).

## Repository layout
```
README.md
.gitignore
.env.example
Lab1_Custom_GPT_Assistant/       configuration, test plan, screenshots
Lab2_OpenAI_Chat_Completions/    code, notebook, tests, outputs
LCA_Activities_AgenticAI/        agent, notebook, tests, diagram, reflection, outputs
Lab3_FastAPI_DataScience/        FastAPI app, OpenAPI spec, data, tests, reflection
Lab4_SemanticKernel_FunctionChains/  plugins, service wrapper, chains, data, tests, outputs, reflection
Lab5_AutoGen_MultiAgent/         agents, group chat, notebook, logs, tests, diagram, reflection
Lab6/                            CrewAI crew, tests, run guide, outputs, screenshots, report
Lab7/                            behaviour tree, tests, scenario outputs, tree diagram, screenshots
Lab8/                            assistant, barriers, test runner, tests, outputs, screenshots
Lab9/                            RAG pipeline, document download, questions, tests, diagram, outputs
Lab10/                           five prompt versions, rubric, run and check script, judge, results, chart, tests
```

## Security
No API keys or passwords are stored in this repository. Labs 3, 4, 6 and 7 need no keys. Keys are read from Google Colab Secrets or environment variables. `.env` files and the Lab 9 `chroma_db/` are ignored by Git.
