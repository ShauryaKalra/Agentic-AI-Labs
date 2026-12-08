# Test 4, input 1: Invalid or incomplete user input

Request: `(empty)` (questions=3)

Rejected by input validation before any API call:

> The request is empty. Tell me which topic you want to learn.


---

# Test 4, input 2: Invalid or incomplete user input

Request: `12345 ??` (questions=3)

Rejected by input validation before any API call:

> '12345 ??' does not look like a topic. Please describe what you want to learn.


---

# Test 4, input 3: Invalid or incomplete user input

Request: `Python lists` (questions=50)

Rejected by input validation before any API call:

> Number of quiz questions must be between 1 and 8.


---

# Test 4, input 4: Invalid or incomplete user input

Model: `openai/gpt-oss-120b` via groq
Status: **need_info**
Stop reason: Text 'NEED_INFO:' mentioned
Messages: 2  |  Tokens: 304 in, 122 out
Code check of the quiz: not applicable

## Conversation

### 1. Student

Student request: help me study for tomorrow
Level: beginner
Number of quiz questions: 3

### 2. Tutor

NEED_INFO: Please specify the subject or topic you need a lesson on.

## Final response

Please specify the subject or topic you need a lesson on.
