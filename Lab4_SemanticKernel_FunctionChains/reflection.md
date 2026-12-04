# Lab 4 Reflection

*Draft written from what was actually built. Read it, change anything that is not how you would say it, and be ready to explain it in the demonstration.*

## Why did you select this particular application?
Sales data is one of the most common things a data scientist receives, and it arrives messy: duplicates, missing numbers, bad dates, strange orders. The cleaning and reporting steps are the same every time, so it is a natural fit for automation as a chain of small functions.

## What is the role of Semantic Kernel in your application?
Semantic Kernel is the orchestration layer. My functions are ordinary Python methods, and Semantic Kernel turns them into named, described plugin functions that are registered on a `Kernel` and called by name with `kernel.invoke`. That gives one uniform way to call any step, to list what is available, and to attach a description to each function. I did not use a language model, so the kernel is used for what it does without one: plugin registration and function invocation.

## What functions did you develop, and how are they connected?
Seven functions in three plugins: `load_data`, `validate_data`, `clean_data` (DataPrep), `calculate_revenue`, `detect_outliers` (Analysis), and `generate_summary`, `revenue_by_group` (Report). The main chain runs load, validate, clean, revenue, outliers and summary in that order. They are connected by a data packet, a JSON string holding the records, what each step learned, and a log, so each function can read what the one before it produced.

## How does the service wrapper manage function execution?
`SemanticKernelService` creates the kernel and registers the plugins. It checks that every requested function exists before starting, runs each step through `kernel.invoke`, passes each output to the next step, times every step, and saves each intermediate result. If a step fails it stops, records which step failed and why, and returns that as a result rather than crashing. It also unwraps Semantic Kernel's long error text so the message is the one I wrote.

## How does function chaining improve data processing and automation?
The order is fixed, so steps cannot be skipped or run out of order by mistake. One call replaces six hand wired calls. Failures are located to a single step, and every intermediate result is saved, so I can open step 3's output and see exactly what cleaning did. Changing behaviour, such as `impute=drop` or flagging outliers instead of removing them, is one argument rather than editing code. Running by hand and through the chain gave the identical report, so the automation costs nothing in correctness.

## What challenges did you encounter, and how did you resolve them?
- **Outliers removed real sales.** My first rule used one revenue fence for all orders and removed 23 orders, mostly legitimate laptop sales. I changed it to judge outliers within each product, which found exactly the 4 extreme orders I had planted.
- **Passing data between steps.** A DataFrame cannot travel through Semantic Kernel arguments, so I defined a JSON data packet that also carries counts and a log.
- **Unreadable errors.** Semantic Kernel wrapped my short messages in several lines of its own text, and my first unwrapping went too deep and showed a pandas message instead of mine. I changed it to return my `DataError` message when there is one.
- **A wrong expected number in a test.** My test expected 274 rows and the code gave 278. I worked it out by hand (292 minus 14 missing is 278; 274 was the count after outlier removal), so the test was wrong and the code was right.

## How would you extend your application to solve a more complex data science problem?
- Add a modelling step (feature extraction, a forecast of monthly revenue) as another plugin at the end of the chain.
- Use a local model through Ollama so the summary is written in natural language, or so the kernel chooses which chain to run from a plain request.
- Expose the wrapper through the FastAPI service from Lab 3, so a user can upload a file and get the report back.
- Pass large tables by file path or in a database instead of JSON strings, and add retries and logging for long runs.
- Let the chain branch, for example to a different cleaning path when validation finds too many problems.
