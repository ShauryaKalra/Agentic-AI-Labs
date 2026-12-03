# Critical Thinking and Reflection

## 1. How does the agent differ from a conventional chatbot?
A chatbot only writes text from what the model already knows. This agent can decide to act: it picks one of my Python functions, gets a real result back and answers from that result. In Lab 2 the model got date and hour arithmetic wrong. Here the numbers come from code, so the model only has to choose a function and explain the answer.

## 2. How does the LLM identify the appropriate function?
Each request carries a list of JSON schemas with the function name, a description and the parameters. The model never sees the Python code. It matches the question to the descriptions and replies with the function name and arguments as JSON. Clear descriptions are what make it pick the right one.

## 3. Does the LLM execute Python functions directly?
No. It only returns a request to call a function. My `execute_tool` checks the name and arguments and runs the real function. The result goes back to the model as a `tool` message, and the model writes the final answer.

## 4. What happens when an incorrect function is selected?
Two cases. If the name does not exist, `execute_tool` returns an error listing the valid names and the model can try again. If it picks a real but wrong function, the function still runs and gives a correct answer to the wrong question. Clear descriptions, a system prompt that says what each function is for, tests with several scenarios and `max_steps` reduce the risk.

## 5. How does Semantic Kernel improve code reusability?
The functions are written once and registered as a plugin. After that anything in the kernel can call them by plugin and function name through `kernel.invoke()`, from a script, a prompt or an agent. The model service can be swapped without touching the functions, and a new function is added to the plugin class without changing the rest.

## 6. What is the difference between native and semantic functions?
A native function is ordinary Python. It is deterministic, needs no key and gives the same output every time. A semantic function is a prompt template that the language model completes. It is good at language, such as explaining numbers, but its output can vary and be wrong. In the report, native functions calculate and the semantic function only explains.

## 7. How can the agent be made more reliable?
- Do all calculations in code and keep the model out of arithmetic.
- Validate every argument and return clear errors, which this code does.
- Test the five scenarios and more, including bad input.
- Cap the loop with `max_steps` and log every function call.
- Keep a fallback provider for when the free limits are hit.
- Ask the user to confirm before any action that cannot be undone, which this agent does not need because it only calculates.

## 8. What limitations did you see when using a free API?
- **Retired models.** The first model I planned to use, `llama-3.3-70b-versatile`, had been retired, so I moved to `openai/gpt-oss-120b`. The model name sits in one place so it is easy to change.
- **Token and request limits.** The free plan allows only a small number of tokens per minute, so the test cells pause between questions and the code waits and retries when the API returns a rate limit error.
- **Occasional bad tool calls.** The API can reject a function call the model formatted badly, so the code retries once or twice before giving up.
- **Unreliable arguments.** In my sample run the model dropped a zero while passing a total from one function to the next, and its final answer then did not match the function result. A free model needs its numbers checked in code.
- **No promises on speed or uptime.** Calls took from about a second to ten seconds, and a free key can be slow or unavailable, which is why I kept Gemini as a backup provider.
