# Outputs to score by hand (Task 4a)

Score each one 1 to 5 on the five criteria in rubric.md and write the numbers into human_scores.csv.

## v1 | CrewAI sequential and hierarchical processes | run 1

```
**CrewAI Processes Quiz**  
*Test your knowledge of the sequential and hierarchical workflows that power CrewAI’s autonomous teams. Choose the best answer for each question.*

---

### Question 1  
**Which of the following best describes a *sequential* process in CrewAI?**  

A. Multiple agents work in parallel and combine their outputs at the end.  
B. Agents are arranged in a strict order, where each agent starts only after the previous one finishes.  
C. A single agent performs all tasks without any hand‑offs.  
D. Agents dynamically switch roles based on real‑time feedback.

**Answer:** ______  

---

### Question 2  
**In a hierarchical (tree‑like) CrewAI workflow, the “root” node typically:**  

A. Executes the final output without any supervision.  
B. Delegates sub‑tasks to child agents and aggregates their results.  
C. Operates independently of all other agents.  
D. Waits for all leaf agents to finish before starting any work.

**Answer:** ______  

---

### Question 3  
**Which scenario most naturally calls for a *sequential* workflow?**  

A. Generating a market research report that requires data collection → analysis → writing.  
B. Translating a document into multiple languages simultaneously.  
C. Running a Monte‑Carlo simulation with many independent workers.  
D. Monitoring a live chat and responding with pre‑written templates.

**Answer:** ______  

---

### Question 4  
**In a hierarchical process, what is the primary purpose of “intermediate aggregation nodes”?**  

A. To store raw data for later use.  
B. To combine and synthesize the outputs of their child agents before passing the result upward.  
C. To randomly select one child’s output as the final answer.  
D. To pause the workflow until a human reviewer approves each child’s work.

**Answer:** ______  

---

### Question 5  
**Which of the following statements is *true* about mixing sequential and hierarchical patterns in CrewAI?**  

A. A hierarchical tree can never contain sequential steps within a branch.  
B. Sequential steps can be placed inside any leaf node of a hierarchy to handle sub‑tasks that require ordering.  
C. Mixing the two patterns always leads to dead‑locks and should be avoided.  
D. Hierarchical processes automatically enforce sequential execution at every level.

**Answer:** ______  

---

### How to Use This Quiz  

1. **Answer each blank** with the letter of the correct choice.  
2. **Check your answers** against the answer key below (or discuss with a teammate).  
3. Review any concepts that were unclear—understanding when to use sequential vs. hierarchical flows is key to designing efficient CrewAI crews.

---

#### Answer Key  

1. **B** – Sequential processes run agents one after another in a defined order.  
2. **B** – The root node delegates tasks to children and aggregates their results.  
3. **A** – A pipeline of data collection → analysis → writing naturally fits a sequential flow.  
4. **B** – Intermediate aggregation nodes synthesize child outputs before passing them up the hierarchy.  
5. **B** – Sequential sub‑steps can be embedded within leaf agents to handle ordered tasks while the overall structure remains hierarchical.  
```

## v1 | Behaviour trees: selectors, sequences and decorators | run 1

```
**Behaviour Trees Quiz – Selectors, Sequences & Decorators**  
*(Each question has one correct answer. Choose the best option.)*

---

### Question 1  
**What is the primary purpose of a *Selector* node in a behaviour tree?**  

A. Execute all its children in parallel and succeed only if all succeed.  
B. Try its children one‑by‑one until one child returns **Success** (or **Running**).  
C. Repeat its child until a condition becomes false.  
D. Invert the result of its child node.

**Correct answer:** **B**

---

### Question 2  
**In a *Sequence* node, when does the node return **Failure**?**  

A. When any child returns **Success**.  
B. Only after all children have returned **Success**.  
C. As soon as the first child returns **Failure** (or **Running**).  
D. When the last child returns **Running**.

**Correct answer:** **C**

---

### Question 3  
**Which of the following is a typical use of a *Decorator* node?**  

A. To combine multiple actions into a single atomic operation.  
B. To change the order in which children are evaluated.  
C. To modify the return status of its child (e.g., “Inverter”, “Repeater”).  
D. To execute children simultaneously.

**Correct answer:** **C**

---

### Question 4  
**Consider the following subtree:**

```
Selector
 ├─ Sequence
 │    ├─ Condition A
 │    └─ Action X
 └─ Action Y
```

If **Condition A** evaluates to **Failure**, which node(s) will be executed next?  

A. Only **Action X**.  
B. Only **Action Y**.  
C. Both **Action X** and **Action Y**.  
D. Neither; the selector fails immediately.

**Correct answer:** **B**  
*Explanation:* The Sequence fails because Condition A fails, so the Selector moves to its next child, **Action Y**.

---

### Question 5  
**A *Repeater* decorator is set to repeat its child **3 times** or until the child returns **Failure**. If the child succeeds on the first two executions and then fails on the third, what is the final status returned by the Repeater?**  

A. Success  
B. Failure  
C. Running  
D. Undefined (depends on implementation)

**Correct answer:** **B**  
*Explanation:* The Repeater stops when the child fails, propagating that **Failure** upward.  

--- 

**Scoring:** 1 point per correct answer. 0–5 points → evaluate your understanding of basic behaviour‑tree control flow.
```

## v1 | Retrieval-augmented generation (RAG) with a vector database | run 1

```
**Retrieval‑Augmented Generation (RAG) & Vector Databases – 5‑Question Multiple‑Choice Quiz**

| # | Question | Options |
|---|----------|----------|
| **1** | What is the primary purpose of the *retrieval* component in a RAG pipeline? | A. To fine‑tune the language model on the downstream task  <br> B. To generate synthetic training data  <br> C. To fetch relevant external documents (or passages) that can inform the generation step  <br> D. To compress the model’s parameters |
| **2** | In a vector database, how are text passages typically transformed before they are stored? | A. One‑hot encoding of each character  <br> B. Bag‑of‑words TF‑IDF vectors  <br> C. Dense embeddings (e.g., from a transformer encoder)  <br> D. Huffman‑coded binary strings |
| **3** | Which of the following similarity metrics is most commonly used for nearest‑neighbor search in high‑dimensional embedding spaces? | A. Euclidean distance  <br> B. Cosine similarity  <br> C. Jaccard index  <br> D. Hamming distance |
| **4** | When a RAG system returns **k** retrieved passages to the generator, which strategy is *least* likely to improve answer quality? | A. Concatenating the passages in order of relevance and feeding the whole chunk to the LLM  <br> B. Using a cross‑attention layer that lets the generator attend to each retrieved passage individually  <br> C. Randomly shuffling the retrieved passages before feeding them to the generator  <br> D. Applying a relevance‑weighted pooling of the passage embeddings |
| **5** | Which of the following is a *key* advantage of using a vector database (e.g., Pinecone, Milvus, Weaviate) over a traditional relational database for RAG? | A. Built‑in ACID transaction guarantees  <br> B. Native support for high‑dimensional similarity search with sub‑millisecond latency  <br> C. Automatic generation of SQL queries from natural language  <br> D. Unlimited storage without any cost |

---

### Answer Key

| # | Correct Answer |
|---|----------------|
| 1 | **C** – Retrieval fetches relevant external documents that the generator can condition on. |
| 2 | **C** – Text is encoded into dense vector embeddings (often from a transformer encoder). |
| 3 | **B** – Cosine similarity is the de‑facto standard for measuring angular closeness of embeddings. |
| 4 | **C** – Randomly shuffling passages destroys the relevance ordering and typically harms performance. |
| 5 | **B** – Vector databases are optimized for fast, approximate nearest‑neighbor (ANN) searches in high‑dimensional spaces, something relational DBs are not designed for. |

Feel free to use these questions as a quick knowledge check, in a classroom setting, or as part of a larger workshop on Retrieval‑Augmented Generation!
```

## v1 | Control barrier functions for safe agent actions | run 1

```
**Quiz: Control Barrier Functions (CBFs) for Safe Agent Actions**  

*Each question has four answer choices. Choose the best answer.*

---

### Question 1  
What is the primary purpose of a control barrier function (CBF) in a dynamical system?  

A. To minimize the control effort required to follow a trajectory.  
B. To guarantee that the system’s state remains inside a predefined safe set.  
C. To linearize a nonlinear system around an equilibrium point.  
D. To maximize the speed of convergence to a target state.  

**Correct answer:** **B**

---

### Question 2  
Consider a continuous‑time system \(\dot{x}=f(x)+g(x)u\) and a candidate CBF \(h(x)\). Which of the following conditions is **sufficient** to ensure forward invariance of the safe set \(\mathcal{C}=\{x \mid h(x)\ge 0\}\)?  

A. \(\displaystyle \inf_{u\in\mathcal{U}} \bigl[ L_f h(x) + L_g h(x) u \bigr] \le -\alpha\bigl(h(x)\bigr)\) for some class‑\(\mathcal{K}\) function \(\alpha\).  
B. \(\displaystyle \sup_{u\in\mathcal{U}} \bigl[ L_f h(x) + L_g h(x) u \bigr] \ge -\alpha\bigl(h(x)\bigr)\) for some class‑\(\mathcal{K}\) function \(\alpha\).  
C. \(\displaystyle L_f h(x) + L_g h(x) u \ge -\alpha\bigl(h(x)\bigr)\) for **some** admissible control \(u\).  
D. \(\displaystyle L_f h(x) + L_g h(x) u \le -\alpha\bigl(h(x)\bigr)\) for **all** admissible controls \(u\).  

**Correct answer:** **C**  
*(If there exists at least one control input that satisfies the inequality, the safe set can be rendered forward invariant.)*

---

### Question 3  
In a quadratic‑program (QP) formulation that combines a nominal controller \(u_{\text{nom}}\) with a CBF constraint, which term typically appears in the objective function?  

A. \(\|u - u_{\text{nom}}\|_2^2\)  
B. \(\|L_f h(x) + L_g h(x) u\|_2^2\)  
C. \(\|h(x)\|_2^2\)  
D. \(\|f(x) + g(x)u\|_2^2\)  

**Correct answer:** **A**  
*(The QP minimizes the deviation from the nominal control while respecting the safety constraint.)*

---

### Question 4  
Which of the following statements about the relationship between Control Barrier Functions (CBFs) and Control Lyapunov Functions (CLFs) is **true**?  

A. A CBF can always be used as a CLF, but not vice‑versa.  
B. A CLF guarantees safety, while a CBF guarantees stability.  
C. CBF and CLF constraints can be simultaneously enforced in a single QP to achieve both safety and performance.  
D. CBFs are defined only for discrete‑time systems, whereas CLFs are defined only for continuous‑time systems.  

**Correct answer:** **C**

---

### Question 5  
Suppose the safe set is defined by \(h(x)=d_{\text{min}}-\|p - p_{\text{obs}}\|\), where \(p\) is the robot’s position and \(p_{\text{obs}}\) is a static obstacle location. Which physical interpretation best describes the CBF condition \(L_f h(x) + L_g h(x) u \ge -\alpha(h(x))\)?  

A. The robot must always move directly toward the obstacle.  
B. The rate at which the robot approaches the obstacle must be bounded so that the distance never falls below \(d_{\text{min}}\).  
C. The robot’s velocity must be zero whenever it is inside the safe set.  
D. The robot is allowed to cross the obstacle boundary as long as the crossing speed is small.  

**Correct answer:** **B**  

---

**Scoring**  
- 5 correct: Excellent grasp of CBF concepts.  
- 3–4 correct: Good understanding; review any missed topics.  
- ≤2 correct: Re‑study the definitions, invariance conditions, and QP implementation of CBFs.  
```

## v1 | Multi-agent group chat in AutoGen | run 1

```
**Multi‑Agent Group Chat in AutoGen – 5‑Question Multiple‑Choice Quiz**

---

### Question 1  
What is the primary purpose of the **group chat** feature in AutoGen?  

A. To allow a single agent to run multiple parallel tasks internally.  
B. To enable several autonomous agents to exchange messages and collaborate toward a shared goal.  
C. To provide a graphical user interface for visualizing agent architectures.  
D. To store long‑term memory of a single agent across sessions.  

**Correct answer:** B  

---

### Question 2  
Which of the following statements about **agent roles** in an AutoGen group chat is **true**?  

A. All agents must have identical system prompts; otherwise the chat fails.  
B. Only the first agent can initiate a conversation; the rest must wait for a response.  
C. Each agent can be assigned a distinct system prompt that defines its specialty (e.g., “researcher”, “coder”, “critic”).  
D. Agents cannot be added or removed once the group chat object has been created.  

**Correct answer:** C  

---

### Question 3  
In AutoGen, the **`group_chat`** object typically requires two arguments: `agents` and `messages`. What does the `messages` argument represent?  

A. A list of pre‑written system prompts for each agent.  
B. A log of all exchanged messages (sender, content, timestamp) that the chat will start with.  
C. The maximum number of turns each agent is allowed to speak.  
D. The configuration of the underlying LLM model (temperature, max tokens, etc.).  

**Correct answer:** B  

---

### Question 4  
Which of the following mechanisms can be used to **control the flow** of a multi‑agent conversation in AutoGen?  

A. Setting a global `max_turns` parameter on the `GroupChatManager`.  
B. Using a **selector function** that decides which agent should speak next based on the latest message.  
C. Hard‑coding a round‑robin schedule inside each agent’s `generate_reply` method.  
D. All of the above.  

**Correct answer:** D  

---

### Question 5  
When integrating a **human participant** into an AutoGen group chat, which class is typically used to represent that participant?  

A. `HumanAgent` (inherits from `BaseAgent`).  
B. `UserProxyAgent`.  
C. `ChatGPTAgent`.  
D. `MediatorAgent`.  

**Correct answer:** B  

---

#### How to Use the Quiz
1. Read each question carefully.  
2. Choose the best answer from the four options.  
3. Check your selections against the “Correct answer” key provided.  

Good luck, and happy learning about AutoGen’s multi‑agent group chat!
```

## v2 | CrewAI sequential and hierarchical processes | run 1

```
**Quiz – CrewAI: Sequential & Hierarchical Processes**  
*Course: Agentic AI (6th‑semester BSc Data Science & AI)*  
*Time limit: 15 minutes*  

---  

### Question 1  
Which of the following best describes a **sequential crew** in CrewAI?

A. All agents run in parallel and share a common memory store.  
B. Agents are organized in a pipeline where the output of one agent becomes the input of the next.  
C. Each agent independently decides which other agents to call at runtime.  
D. Agents are arranged in a tree and only leaf nodes produce the final result.  

**Correct answer:** **B**  

---  

### Question 2  
In a **hierarchical crew**, the *manager* (or *orchestrator*) typically performs which role?

A. Generates the final answer by aggregating all sub‑agent outputs without any additional reasoning.  
B. Selects, configures, and dispatches sub‑agents based on the current task context, then integrates their results.  
C. Executes all sub‑agents simultaneously and returns the first completed result.  
D. Acts as a data‑preprocessor that converts raw inputs into embeddings for the sub‑agents.  

**Correct answer:** **B**  

---  

### Question 3  
Consider the following pseudo‑code for a sequential crew:

```python
crew = CrewAI([
    Agent(name="Retriever",  task="search_documents"),
    Agent(name="Summarizer", task="summarize_text"),
    Agent(name="Reviewer",   task="check_facts")
])

result = crew.run(query="What are the health benefits of turmeric?")
```

What will be the **content of the `result` variable** after execution?

A. A list containing three separate strings: the raw documents, the summary, and the fact‑check report.  
B. The raw documents retrieved by the *Retriever* agent.  
C. The fact‑checked summary produced by the *Reviewer* (which internally uses the summary from the *Summarizer*).  
D. A dictionary with keys `"Retriever"`, `"Summarizer"`, and `"Reviewer"` each mapping to their respective outputs.  

**Correct answer:** **C**  

---  

### Question 4  
Which statement about **error handling** in hierarchical crews is **true**?

A. If any leaf agent fails, the whole crew automatically retries the entire pipeline from the root.  
B. The manager can implement *fallback* sub‑agents to replace a failed child without re‑executing earlier steps.  
C. Hierarchical crews cannot recover from errors; they must abort immediately.  
D. Errors are ignored by default; the manager only logs them for later inspection.  

**Correct answer:** **B**  

---  

### Question 5  
You want to design a crew that first **classifies** a user request, then **routes** it to one of several specialized agents (e.g., “Finance”, “Legal”, “Technical”). Which CrewAI pattern is most appropriate?

A. A flat sequential crew with all specialized agents placed after the classifier.  
B. A hierarchical crew where the classifier is the manager and each specialization is a child crew.  
C. A parallel crew where all specialized agents run simultaneously and the classifier picks the best output.  
D. A recursive crew where each specialized agent can spawn another classifier.  

**Correct answer:** **B**  

---  

**Scoring**  
- Each correct answer = 1 point.  
- Total possible = 5 points.  

Good luck!
```

## v2 | Behaviour trees: selectors, sequences and decorators | run 1

```
**Quiz – Behaviour Trees (Selectors, Sequences & Decorators)**  
*Course: Agentic AI – 6th Semester BSc Data Science & AI*  
*Time limit: 15 minutes*  

---  

### Question 1  
In a **Selector** node, which of the following statements is **true**?

A. It returns **Success** only when **all** its children succeed.  
B. It returns **Failure** as soon as any child returns **Failure**.  
C. It evaluates its children **sequentially** until one child returns **Success** (or all fail).  
D. It executes all children **in parallel** and aggregates their results.  

**Correct answer:** C  

---

### Question 2  
Consider the following pseudo‑code for a **Sequence** node:

```python
def tick():
    for child in children:
        status = child.tick()
        if status != SUCCESS:
            return status
    return SUCCESS
```

What will the Sequence node return if the second child returns **Running** while the first child returned **Success**?

A. `SUCCESS`  
B. `FAILURE`  
C. `RUNNING`  
D. It restarts the first child and tries again.  

**Correct answer:** C  

---

### Question 3  
A **Decorator** node can be used to **invert** the result of its child. Which of the following implementations correctly implements an **Inverter** decorator?

```python
def tick():
    status = child.tick()
    if status == SUCCESS:
        return FAILURE
    elif status == FAILURE:
        return SUCCESS
    else:
        return status
```

A. Correct – it inverts Success ↔ Failure and passes through Running.  
B. Incorrect – it should also invert the **Running** state to **Failure**.  
C. Incorrect – it should return **Running** for both Success and Failure.  
D. Incorrect – Decorators cannot change the child’s status.  

**Correct answer:** A  

---

### Question 4  
You have the following behaviour‑tree fragment:

```
Root (Selector)
│
├─ Sequence
│   ├─ IsTargetVisible?   (condition)
│   └─ AttackTarget       (action)
│
└─ Patrol               (action)
```

If the target is **not visible**, what will be the overall outcome of the **Root** node during a tick?

A. The Root returns **Success** because `Patrol` succeeds.  
B. The Root returns **Failure** because the Sequence fails and `Patrol` is never executed.  
C. The Root returns **Running** because the Selector is waiting for the Sequence to succeed.  
D. The Root returns **Success** only after `Patrol` finishes, regardless of the Sequence.  

**Correct answer:** A  

---

### Question 5  
A **Repeater** decorator is configured with `max_iterations = 3` and `repeat_until = SUCCESS`. Its child is an action that returns **Failure** on the first two calls and **Success** on the third call. What is the final status returned by the Repeater after a single tick?

A. `FAILURE` – the child never succeeded within the limit.  
B. `SUCCESS` – the child succeeded on the third iteration, satisfying the condition.  
C. `RUNNING` – the Repeater will keep ticking until the next tick of the tree.  
D. `RUNNING` – because the Repeater always returns Running until the limit is reached.  

**Correct answer:** B  

---  

**Scoring**: 1 point per correct answer. Total = 5 points. Good luck!
```

## v2 | Retrieval-augmented generation (RAG) with a vector database | run 1

```
**Course:** Agentic AI – Retrieval‑Augmented Generation (RAG)  
**Level:** 6th‑semester BSc Data Science & AI  
**Format:** 5 multiple‑choice questions (single‑answer).  
**Instructions for Students:** Choose the best answer for each question. Each correct answer is worth 2 points (total 10 points). No negative marking.

---

### Question 1 – Core Concept
Which of the following best describes the primary purpose of Retrieval‑Augmented Generation (RAG)?

A. To replace the language model’s parameters with a larger neural network.  
B. To fine‑tune a pretrained model on a downstream task using back‑propagation.  
C. **To augment a generative model with external, non‑parametric knowledge retrieved at inference time.**  
D. To compress the model’s weights into a smaller representation for deployment.

---

### Question 2 – Vector Database Fundamentals  
A vector database stores embeddings to enable similarity search. Which distance metric is **most commonly used** for dense, normalized embeddings produced by models such as Sentence‑BERT?

A. Manhattan (L1) distance  
B. **Cosine similarity**  
C. Jaccard similarity  
D. Hamming distance  

---

### Question 3 – Retrieval Pipeline  
Consider the following simplified RAG pipeline:

1. User query → embed → **(A)**  
2. Retrieve top‑k documents from vector DB → **(B)**  
3. Concatenate retrieved texts with the query → **(C)**  
4. Pass to LLM → generate answer  

Which component correctly fills the blanks **(A), (B), (C)**?

A. (A) Tokenizer, (B) SQL query, (C) Prompt template  
B. (A) Embedding model, (B) Nearest‑neighbor search, (C) Prompt template **(Correct)**  
C. (A) Embedding model, (B) SQL query, (C) Fine‑tuning step  
D. (A) Tokenizer, (B) Nearest‑neighbor search, (C) Reranker  

---

### Question 4 – Knowledge Freshness  
A production RAG system must reflect newly added documents within **5 minutes** of ingestion. Which architectural choice best satisfies this requirement?

A. Pre‑compute all embeddings offline once a day and reload the entire index.  
B. Use a static index and rely on the LLM’s internal knowledge.  
C. **Incrementally upsert new embeddings into a dynamic vector index (e.g., HNSW) and refresh the cache every few minutes.**  
D. Store raw documents only; perform full‑text search at query time.

---

### Question 5 – Failure Modes & Mitigation  
When a RAG system returns a **hallucinated** answer that is not supported by any retrieved document, which mitigation strategy is *least* effective?

A. Adding a cross‑encoder reranker to filter out low‑relevance passages.  
B. **Increasing the temperature parameter of the LLM** to encourage more diverse outputs.  
C. Using a “ground‑truth verifier” that checks whether the generated answer can be traced to a retrieved snippet.  
D. Prompting the model with “Answer only using the provided sources; if none apply, say *I don’t know*.”  

---  

**End of Quiz**  

Good luck! 🎓
```

## v2 | Control barrier functions for safe agent actions | run 1

```
**Quiz – Control Barrier Functions (CBFs) for Safe Agent Actions**  
*Course:* Agentic AI (BSc Data Science & AI – 6th Semester)  
*Duration:* 20 minutes  
*Instructions:* Choose the **single best answer** for each question. No partial credit is awarded.

---

### Question 1 – Basic Concept  

A control barrier function \(h(x)\) is used to enforce safety by defining a safe set  

\[
\mathcal{C} = \{x \in \mathbb{R}^n \mid h(x) \ge 0\}.
\]

Which of the following statements **must** hold for all trajectories that start in \(\mathcal{C}\) when a valid CBF‑based controller is applied?

A. \(\dot h(x) = 0\) for all \(x \in \mathcal{C}\)  
B. \(\dot h(x) \ge 0\) for all \(x \in \mathcal{C}\)  
C. \(\dot h(x) \ge -\alpha\bigl(h(x)\bigr)\) for some class‑\(\mathcal{K}\) function \(\alpha\)  
D. \(\dot h(x) \le 0\) for all \(x \in \mathcal{C}\)

**Correct answer:** **C**

---

### Question 2 – Quadratic‑Program (QP) Formulation  

Consider a control‑affine system \(\dot x = f(x) + g(x)u\). To enforce a CBF \(h(x)\) while staying as close as possible to a nominal control \(u_{\text{nom}}\), we solve a QP at each time step. Which of the following is the **standard** QP formulation?

A. \(\displaystyle \min_{u}\; \|u-u_{\text{nom}}\|_2^2 \quad \text{s.t.}\; \dot h(x) + \alpha\bigl(h(x)\bigr) \ge 0\)  

B. \(\displaystyle \min_{u}\; \|u-u_{\text{nom}}\|_2^2 \quad \text{s.t.}\; L_f h(x) + L_g h(x) u + \alpha\bigl(h(x)\bigr) \ge 0\)  

C. \(\displaystyle \min_{u}\; \|u\|_2^2 \quad \text{s.t.}\; L_f h(x) + L_g h(x) u \ge 0\)  

D. \(\displaystyle \min_{u}\; \|u-u_{\text{nom}}\|_1 \quad \text{s.t.}\; L_f h(x) + L_g h(x) u + \alpha\bigl(h(x)\bigr) \le 0\)

**Correct answer:** **B**

*(\(L_f h\) and \(L_g h\) are the Lie derivatives of \(h\) along \(f\) and \(g\).)*

---

### Question 3 – Relative Degree  

A CBF \(h(x)\) for a system \(\dot x = f(x)+g(x)u\) has relative degree \(r\). Which condition is **required** for \(h\) to be a *valid* CBF when \(r>1\)?

A. The control input appears in the first Lie derivative \(L_g h(x)\).  
B. The control input appears in the \(r\)-th Lie derivative \(L_g L_f^{\,r-1} h(x)\) and all lower‑order Lie derivatives are independent of \(u\).  
C. The function \(h(x)\) must be linear in the state.  
D. The system must be fully actuated.

**Correct answer:** **B**

---

### Question 4 – Combining CBFs and CLFs  

In practice we often want an agent to **track a goal** while **remaining safe**. A common approach is to combine a Control Lyapunov Function (CLF) \(V(x)\) with a CBF \(h(x)\) in a single QP. Which of the following correctly captures the typical constraints?

A. \(\displaystyle L_f V + L_g V\,u \le -c_1 V\) (CLF) and \(\displaystyle L_f h + L_g h\,u \ge -c_2 h\) (CBF)  

B. \(\displaystyle L_f V + L_g V\,u \ge -c_1 V\) (CLF) and \(\displaystyle L_f h + L_g h\,u \le -c_2 h\) (CBF)  

C. \(\displaystyle L_f V + L_g V\,u \le -c_1 V\) (CLF) and \(\displaystyle L_f^{\,r} h + L_g L_f^{\,r-1} h\,u \ge -c_2 h\) (CBF)  

D. \(\displaystyle L_f V + L_g V\,u \ge -c_1 V\) (CLF) and \(\displaystyle L_f^{\,r} h + L_g L_f^{\,r-1} h\,u \le -c_2 h\) (CBF)

**Correct answer:** **C**

*(The CLF inequality is “≤” to enforce decrease of \(V\); the CBF inequality uses the appropriate relative‑degree Lie derivatives.)*

---

### Question 5 – Implementation Pitfall  

You have implemented a CBF‑based safety filter for a mobile robot. During simulation you notice that the robot **gets stuck** near the boundary of the safe set, even though the nominal controller would have moved it away. Which of the following is the **most likely** cause?

A. The class‑\(\mathcal{K}\) function \(\alpha(\cdot)\) is chosen too aggressive (large gain).  
B. The QP solver tolerances are set to a very loose value.  
C. The CBF \(h(x)\) is **non‑smooth** (e.g., contains absolute values) causing inaccurate Lie derivatives.  
D. The control input limits are not enforced in the QP.

**Correct answer:** **C**

*Non‑smooth CBFs can produce incorrect Lie derivatives, leading the safety filter to over‑constrain the control and cause the agent to “hover” at the boundary.*
```

## v2 | Multi-agent group chat in AutoGen | run 1

```
**Quiz – Multi‑Agent Group Chat in AutoGen**  
*Course:* Agentic AI (BSc Data Science & AI – 6th semester)  
*Duration:* 20 minutes  
*Instructions:* Choose the **single best answer** for each question. Mark only one option (A–E). No external resources allowed.

---

### Question 1  
Which of the following statements best describes the purpose of the **`GroupChat`** class in AutoGen?

A. It implements a reinforcement‑learning loop that trains a single agent to generate responses.  
B. It provides a shared memory buffer that all agents can read from and write to, enabling turn‑based dialogue.  
C. It automatically selects the best‑performing agent from a pool using a voting mechanism.  
D. It converts natural‑language messages into vector embeddings for similarity search.  
E. It schedules asynchronous execution of agents on a distributed cluster.

**Answer:** **B**

---

### Question 2  
In a typical AutoGen group‑chat setup, the **`assistant`** role is usually assigned to:

A. A deterministic rule‑based chatbot that never learns.  
B. A large language model (LLM) that generates the primary content of the conversation.  
C. A data‑preprocessing pipeline that cleans user inputs.  
D. A reinforcement‑learning agent that updates its policy after each turn.  
E. A monitoring service that logs latency and token usage.

**Answer:** **B**

---

### Question 3  
Consider the following snippet:

```python
from autogen import Agent, GroupChat, GroupChatManager

alice = Agent(name="Alice", llm_config=cfg_alice)
bob   = Agent(name="Bob",   llm_config=cfg_bob)

chat = GroupChat(agents=[alice, bob], messages=[], max_round=5)
manager = GroupChatManager(chat, speaker_selection="round_robin")
```

What does the `speaker_selection="round_robin"` argument do?

A. It lets the manager pick the agent with the highest confidence score at each turn.  
B. It forces the same agent to speak for all rounds until a termination condition is met.  
C. It alternates the speaking turn between the agents in a fixed order.  
D. It randomly samples an agent for each turn based on a softmax over recent performance.  
E. It disables the speaking turn mechanism and lets agents speak simultaneously.

**Answer:** **C**

---

### Question 4  
Which of the following is **NOT** a recommended practice when designing a multi‑agent group chat in AutoGen?

A. Limiting the `max_round` parameter to avoid infinite loops.  
B. Providing each agent with a distinct system prompt that defines its role.  
C. Allowing agents to directly modify each other’s internal state without mediation.  
D. Using a `GroupChatManager` to enforce turn‑taking and termination criteria.  
E. Logging the full message history for later analysis and debugging.

**Answer:** **C**

---

### Question 5  
You want to add a **third agent** that acts as a **fact‑checker** and should only speak when another agent explicitly requests verification. Which mechanism in AutoGen can you use to achieve this behavior most cleanly?

A. Set `max_round=1` for the fact‑checker so it never gets a turn.  
B. Implement a custom `speaker_selection` function that checks the last user message for a “verify” keyword before assigning the turn to the fact‑checker.  
C. Give the fact‑checker a higher temperature value so it will dominate the conversation.  
D. Place the fact‑checker in a separate `GroupChat` instance and merge the chats after each round.  
E. Use the `GroupChatManager`’s `broadcast=True` flag to force the fact‑checker to answer every turn.

**Answer:** **B**
```

## v3 | CrewAI sequential and hierarchical processes | run 1

```
{
  "topic": "CrewAI sequential and hierarchical processes",
  "questions": [
    {
      "id": 1,
      "question": "In a CrewAI sequential workflow, how does the output of one agent become available to the next agent?",
      "options": {
        "A": "It is written to a shared in‑memory buffer that the next agent reads from.",
        "B": "The first agent returns a Python dictionary that the CrewAI runtime automatically passes as the next agent's `input` argument.",
        "C": "Each agent stores its result in a temporary file; the next agent loads the file using a predefined path.",
        "D": "The output is broadcast over a message queue and every subsequent agent subscribes to it."
      },
      "answer": "B",
      "explanation": "CrewAI wraps each step so the previous agent's return value is injected as the next agent's input.",
      "difficulty": "easy"
    },
    {
      "id": 2,
      "question": "When constructing a hierarchical CrewAI crew, which pattern ensures that sub‑crews can be reused in different parent crews without redefining their internal logic?",
      "options": {
        "A": "Embedding the sub‑crew as a lambda function inside the parent crew’s `run` method.",
        "B": "Defining the sub‑crew as a separate `Crew` object and referencing it via the `sub_crew` field in the parent’s configuration.",
        "C": "Copy‑pasting the sub‑crew’s agent list into each parent crew’s `agents` list.",
        "D": "Storing the sub‑crew’s source code in a global variable and importing it at runtime."
      },
      "answer": "B",
      "explanation": "CrewAI supports nesting by allowing a `Crew` instance to be used as a sub‑crew, preserving its internal workflow.",
      "difficulty": "medium"
    },
    {
      "id": 3,
      "question": "A hierarchical crew has a top‑level manager agent that decides which sub‑crew to invoke based on the task type. Which CrewAI feature best implements this decision logic?",
      "options": {
        "A": "Using a `RouterAgent` with a `routing_table` that maps task keywords to sub‑crew objects.",
        "B": "Setting the manager’s `max_retries` parameter to the number of sub‑crews.",
        "C": "Embedding the sub‑crew names in the manager’s prompt and letting the LLM choose.",
        "D": "Configuring the manager’s `parallelism` flag to true."
      },
      "answer": "A",
      "explanation": "The `RouterAgent` can route inputs to different sub‑crews based on pattern matching or LLM‑driven classification.",
      "difficulty": "hard"
    },
    {
      "id": 4,
      "question": "In a sequential crew, Agent B fails and raises an exception. What is the default behavior of CrewAI regarding Agent C?",
      "options": {
        "A": "Agent C is skipped and the crew terminates with an error status.",
        "B": "Agent C receives the partial output from Agent A and proceeds anyway.",
        "C": "CrewAI automatically retries Agent B three times before moving to Agent C.",
        "D": "Agent C runs with a special `fallback` flag that ignores previous failures."
      },
      "answer": "A",
      "explanation": "By default a failure stops the sequential pipeline; you must enable `continue_on_error` to change this.",
      "difficulty": "medium"
    },
    {
      "id": 5,
      "question": "Which of the following statements about parallel execution in hierarchical crews is true?",
      "options": {
        "A": "All sub‑crews under the same parent are always executed in parallel to maximise speed.",
        "B": "Parallelism can be enabled per sub‑crew using the `parallel=True` attribute, but dependencies must still be respected.",
        "C": "CrewAI does not support parallel execution; it must be simulated with async calls outside the framework.",
        "D": "Parallel execution automatically merges the outputs of sub‑crews into a single dictionary without user configuration."
      },
      "answer": "B",
      "explanation": "CrewAI allows you to mark specific sub‑crews as parallel, but you must define any data dependencies manually.",
      "difficulty": "hard"
    }
  ]
}
```

## v3 | Behaviour trees: selectors, sequences and decorators | run 1

```
{
  "topic": "Behaviour Trees: Selectors, Sequences and Decorators",
  "questions": [
    {
      "id": 1,
      "question": "In a behaviour tree, what is the primary difference between a Selector node and a Sequence node?",
      "options": {
        "A": "A Selector succeeds when any child succeeds; a Sequence succeeds only when all children succeed.",
        "B": "A Selector executes its children in parallel, while a Sequence executes them sequentially.",
        "C": "A Selector always returns Running until all children have been tried, whereas a Sequence returns Failure immediately on the first success.",
        "D": "A Selector can only have leaf nodes as children, while a Sequence can contain other composite nodes."
      },
      "answer": "A",
      "explanation": "Selector returns Success on the first successful child; Sequence requires all children to succeed.",
      "difficulty": "easy"
    },
    {
      "id": 2,
      "question": "A decorator node that inverts the result of its child is called an Inverter. What will be the outcome if the child returns Running?",
      "options": {
        "A": "The Inverter will also return Running.",
        "B": "The Inverter will return Success.",
        "C": "The Inverter will return Failure.",
        "D": "The Inverter will restart the child until it returns Success."
      },
      "answer": "A",
      "explanation": "Inverters only flip Success↔Failure; Running is passed through unchanged.",
      "difficulty": "medium"
    },
    {
      "id": 3,
      "question": "Consider a Selector node with three children: C1, C2, C3. C1 returns Failure, C2 returns Running, and C3 returns Success. What is the final status of the Selector after one tick?",
      "options": {
        "A": "Success, because C3 is eventually reached.",
        "B": "Running, because the Selector stops at the first Running child.",
        "C": "Failure, because at least one child failed.",
        "D": "Running, because the Selector restarts from C1 each tick."
      },
      "answer": "B",
      "explanation": "A Selector halts on the first child that returns Running, propagating that status.",
      "difficulty": "medium"
    },
    {
      "id": 4,
      "question": "Which of the following best describes the effect of a \"Repeat Until Success\" decorator applied to a leaf action?",
      "options": {
        "A": "The leaf is executed once; if it fails, the whole tree fails.",
        "B": "The leaf is executed repeatedly until it returns Success, then the decorator returns Success.",
        "C": "The leaf is executed until it returns Running, after which the decorator returns Failure.",
        "D": "The leaf is executed in parallel with its siblings until all succeed."
      },
      "answer": "B",
      "explanation": "The decorator loops the child until it reports Success, then reports Success itself.",
      "difficulty": "hard"
    },
    {
      "id": 5,
      "question": "In a complex behaviour tree, you need a node that executes its child only if a certain condition holds, otherwise it should skip the child and return Success. Which decorator is appropriate?",
      "options": {
        "A": "Inverter",
        "B": "Limiter",
        "C": "Conditional (or Guard) decorator",
        "D": "Repeater"
      },
      "answer": "C",
      "explanation": "A Conditional/Guard decorator checks a predicate and bypasses the child, returning Success when the condition is false.",
      "difficulty": "hard"
    }
  ]
}
```

## v3 | Retrieval-augmented generation (RAG) with a vector database | run 1

```
{
  "topic": "Retrieval-augmented generation (RAG) with a vector database",
  "questions": [
    {
      "id": 1,
      "question": "Which of the following best describes the role of the vector database in a typical RAG pipeline?",
      "options": {
        "A": "It stores the language model's weights for fast inference.",
        "B": "It holds pre‑computed dense embeddings of documents to enable similarity search at query time.",
        "C": "It acts as a cache for the most recent model outputs.",
        "D": "It provides a relational schema for joining structured tables with text."
      },
      "answer": "B",
      "explanation": "The vector DB stores document embeddings so the retriever can find the most similar chunks.",
      "difficulty": "easy"
    },
    {
      "id": 2,
      "question": "In a RAG system, why is it often beneficial to perform a second‑stage re‑ranking of the retrieved chunks before feeding them to the generator?",
      "options": {
        "A": "Re‑ranking reduces the dimensionality of the embeddings, making generation faster.",
        "B": "It allows the system to prioritize chunks that are both semantically relevant and factually reliable.",
        "C": "Re‑ranking converts dense vectors into sparse TF‑IDF vectors for better compatibility with the generator.",
        "D": "It ensures that each chunk is exactly 256 tokens long, matching the model's context window."
      },
      "answer": "B",
      "explanation": "A re‑ranker can combine relevance scores with other signals (e.g., source trustworthiness) to improve answer quality.",
      "difficulty": "medium"
    },
    {
      "id": 3,
      "question": "Which distance metric is most commonly used when performing nearest‑neighbor search over embeddings in a vector database for RAG?",
      "options": {
        "A": "Manhattan (L1) distance",
        "B": "Cosine similarity",
        "C": "Jaccard index",
        "D": "Hamming distance"
      },
      "answer": "B",
      "explanation": "Cosine similarity captures angular similarity of high‑dimensional embeddings and is standard for text retrieval.",
      "difficulty": "easy"
    },
    {
      "id": 4,
      "question": "A RAG implementation returns 10 retrieved passages, but the generated answer contains hallucinated facts not present in any passage. Which architectural change is most likely to reduce this problem?",
      "options": {
        "A": "Increase the temperature of the language model during generation.",
        "B": "Replace the dense retriever with a sparse BM25 retriever.",
        "C": "Add a grounding module that forces the generator to copy spans directly from the retrieved passages.",
        "D": "Reduce the size of the vector embeddings from 768 to 128 dimensions."
      },
      "answer": "C",
      "explanation": "Grounding (e.g., using a copy mechanism or constrained decoding) ties the output to retrieved text, lowering hallucinations.",
      "difficulty": "hard"
    },
    {
      "id": 5,
      "question": "When fine‑tuning a retriever for RAG, which loss function is typically used to teach the model to pull relevant documents closer than irrelevant ones?",
      "options": {
        "A": "Mean Squared Error (MSE)",
        "B": "Cross‑entropy over the entire vocabulary",
        "C": "Contrastive (triplet) loss with positive and negative document embeddings",
        "D": "Kullback‑Leibler divergence between query and document distributions"
      },
      "answer": "C",
      "explanation": "Contrastive or triplet loss directly optimises the distance between query‑positive and query‑negative pairs.",
      "difficulty": "medium"
    }
  ]
}
```

## v3 | Control barrier functions for safe agent actions | run 1

```
{
  "topic": "Control Barrier Functions for Safe Agent Actions",
  "questions": [
    {
      "id": 1,
      "question": "Which of the following best describes the role of a control barrier function (CBF) in a safety‑critical control loop?",
      "options": {
        "A": "It modifies the system dynamics to guarantee asymptotic stability of the desired equilibrium.",
        "B": "It provides a scalar condition that, when satisfied, ensures the state remains in a safe set.",
        "C": "It replaces the reward function in reinforcement learning to penalize unsafe actions.",
        "D": "It computes the optimal control input by solving a global trajectory optimization problem."
      },
      "answer": "B",
      "explanation": "A CBF defines a set‑invariance condition: staying in the safe set is ensured if the CBF inequality holds.",
      "difficulty": "easy"
    },
    {
      "id": 2,
      "question": "Consider a system \\(\\dot x = f(x) + g(x)u\\) with a continuously differentiable CBF \\(h(x)\\). Which inequality must the control input \\(u\\) satisfy to keep the state inside the safe set \\(\\{x : h(x) \\ge 0\\}\\)?",
      "options": {
        "A": "\\(L_f h(x) + L_g h(x) u \\le -\\alpha(h(x))\\)",
        "B": "\\(L_f h(x) + L_g h(x) u \\ge -\\alpha(h(x))\\)",
        "C": "\\(L_f h(x) + L_g h(x) u = 0\\)",
        "D": "\\(L_f h(x) + L_g h(x) u \\ge \\alpha(h(x))\\)"
      },
      "answer": "B",
      "explanation": "The CBF condition requires \\(L_f h + L_g h u + \\alpha(h) \\ge 0\\), i.e., the inequality in option B.",
      "difficulty": "medium"
    },
    {
      "id": 3,
      "question": "When combining a Control Lyapunov Function (CLF) and a Control Barrier Function (CBF) in a quadratic program (QP), which of the following statements is true?",
      "options": {
        "A": "The CLF constraint is always prioritized over the CBF constraint to ensure performance.",
        "B": "Both constraints are linear in the control input, so the QP is always convex regardless of the system.",
        "C": "A slack variable is often added to the CLF constraint to allow temporary safety violations for faster convergence.",
        "D": "The CBF constraint is typically treated as a hard constraint, while the CLF constraint can be softened with a slack variable."
      },
      "answer": "D",
      "explanation": "Safety (CBF) is kept hard, while performance (CLF) may be relaxed using a slack variable.",
      "difficulty": "medium"
    },
    {
      "id": 4,
      "question": "Which of the following scenarios can cause a control barrier function to become infeasible in the QP formulation?",
      "options": {
        "A": "The safe set is non‑convex but the CBF is defined as a convex function.",
        "B": "The control authority is insufficient to satisfy the CBF inequality for the current state.",
        "C": "The system has more control inputs than state dimensions.",
        "D": "The CBF is chosen to be a constant positive value."
      },
      "answer": "B",
      "explanation": "If the actuators cannot produce a control that satisfies the CBF condition, the QP has no feasible solution.",
      "difficulty": "hard"
    },
    {
      "id": 5,
      "question": "A robot uses a CBF to avoid a moving obstacle whose position \\(p_o(t)\\) follows a known dynamics. Which modification to the standard CBF condition is required?",
      "options": {
        "A": "Replace the class‑\\(\\mathcal{K}\\) function \\(\\alpha\\) with a time‑varying gain.",
        "B": "Add the Lie derivative of the obstacle’s dynamics to the CBF inequality.",
        "C": "Include a term \\(\\frac{\\partial h}{\\partial t}\\) to account for the explicit time dependence of \\(h\\).",
        "D": "No modification is needed; the original CBF condition already handles moving obstacles."
      },
      "answer": "C",
      "explanation": "When the safe set depends on time, the CBF condition must include the partial time derivative \\(\\partial h/\\partial t\\).",
      "difficulty": "hard"
    }
  ]
}
```

## v3 | Multi-agent group chat in AutoGen | run 1

```
{
  "topic": "Multi-agent group chat in AutoGen",
  "questions": [
    {
      "id": 1,
      "question": "In AutoGen, which parameter controls the maximum number of turns a group chat can take before it is automatically terminated?",
      "options": {
        "A": "max_round",
        "B": "max_steps",
        "C": "max_turns",
        "D": "termination_threshold"
      },
      "answer": "C",
      "explanation": "The `max_turns` argument limits how many message exchanges the chat will allow.",
      "difficulty": "easy"
    },
    {
      "id": 2,
      "question": "When configuring a group chat with heterogeneous agents (e.g., a coder, a reviewer, and a planner), which AutoGen feature ensures that each agent only receives messages relevant to its role?",
      "options": {
        "A": "role_based_filtering",
        "B": "message_routing_policy",
        "C": "selective_broadcast",
        "D": "agent_specific_context"
      },
      "answer": "B",
      "explanation": "The `message_routing_policy` lets you define custom routing logic so only intended agents get a message.",
      "difficulty": "medium"
    },
    {
      "id": 3,
      "question": "Which of the following statements about the `group_chat` decorator in AutoGen is FALSE?",
      "options": {
        "A": "It can be applied to any function that returns a list of messages.",
        "B": "It automatically injects a system prompt for each participant.",
        "C": "It allows you to specify a custom `termination_condition` function.",
        "D": "It can be used to pause the conversation and resume later from the same state."
      },
      "answer": "A",
      "explanation": "The decorator works only on functions that create an `AutoGenGroupChat` object, not arbitrary message lists.",
      "difficulty": "hard"
    },
    {
      "id": 4,
      "question": "In a typical AutoGen group chat, how does the \"broadcast\" mode differ from the \"sequential\" mode?",
      "options": {
        "A": "Broadcast sends the same message to all agents simultaneously, while sequential sends it to one agent at a time.",
        "B": "Broadcast requires all agents to have identical LLM back‑ends, sequential does not.",
        "C": "Broadcast disables memory sharing between agents, sequential enables it.",
        "D": "Broadcast automatically aggregates responses, sequential only returns the last response."
      },
      "answer": "A",
      "explanation": "Broadcast delivers a message to every participant at once; sequential routes it to a single next agent.",
      "difficulty": "easy"
    },
    {
      "id": 5,
      "question": "You want the group chat to stop when the planner agent outputs a message containing the token `<END>`. Which code snippet correctly implements this termination condition?",
      "options": {
        "A": "def stop(chat): return '<END>' in chat.last_message.content",
        "B": "def stop(state): return state.last_sender == 'planner' and '<END>' in state.last_message",
        "C": "def stop(messages): return any('<END>' in m['content'] for m in messages if m['role']=='planner')",
        "D": "def stop(chat): return chat.get_last_message('planner').find('<END>') != -1"
      },
      "answer": "A",
      "explanation": "The `termination_condition` receives the chat object; checking `chat.last_message.content` for the token is the correct approach.",
      "difficulty": "medium"
    }
  ]
}
```

## v4 | CrewAI sequential and hierarchical processes | run 1

```
{
  "topic": "CrewAI sequential and hierarchical processes",
  "questions": [
    {
      "id": 1,
      "question": "In a CrewAI workflow, which component decides the order in which sub‑agents are invoked?",
      "options": {"A": "The crew's shared memory", "B": "The orchestrator's task graph", "C": "Each agent's internal scheduler", "D": "The final aggregator"},
      "answer": "B",
      "explanation": "The orchestrator builds a directed task graph that defines the sequential order of sub‑agents.",
      "difficulty": "easy"
    },
    {
      "id": 2,
      "question": "When nesting crews, how does a parent crew receive the output of a child crew?",
      "options": {"A": "Through a global variable store", "B": "Via a callback function passed at creation", "C": "By reading the child crew's log file", "D": "Through a shared Redis queue"},
      "answer": "B",
      "explanation": "CrewAI passes a callback that the child crew invokes with its final result, enabling hierarchical composition.",
      "difficulty": "medium"
    },
    {
      "id": 3,
      "question": "Which scenario best illustrates a hierarchical CrewAI design rather than a flat sequential chain?",
      "options": {"A": "A data‑cleaning agent followed by a model‑training agent", "B": "A main crew that delegates separate crews for feature extraction, model selection, and hyper‑parameter tuning", "C": "An agent that loops over a list of URLs and scrapes each page", "D": "A single agent that calls an external API for sentiment analysis"},
      "answer": "B",
      "explanation": "A parent crew delegating distinct sub‑crews for different sub‑tasks creates a hierarchy, unlike a simple linear chain.",
      "difficulty": "easy"
    },
    {
      "id": 4,
      "question": "In CrewAI, what is the primary advantage of using a hierarchical process when dealing with heterogeneous LLM capabilities?",
      "options": {"A": "It reduces the total number of API calls to zero", "B": "It allows each sub‑crew to be matched with the most suitable model for its specific sub‑task", "C": "It guarantees deterministic outputs regardless of temperature settings", "D": "It eliminates the need for prompt engineering entirely"},
      "answer": "B",
      "explanation": "Hierarchies let you assign different LLMs (e.g., cheap model for routing, powerful model for reasoning) to the tasks they handle best.",
      "difficulty": "hard"
    },
    {
      "id": 5,
      "question": "During a sequential CrewAI run, an agent fails and raises an exception. Which built‑in mechanism should you use to keep the pipeline robust?",
      "options": {"A": "Enable the crew's `fallback_agent` to automatically retry the failed step", "B": "Wrap the entire crew in a try‑except block outside CrewAI", "C": "Set `continue_on_error=True` in the crew configuration", "D": "Define a `recovery_subcrew` that receives the error context and produces a remedial output"},
      "answer": "D",
      "explanation": "CrewAI provides a recovery sub‑crew that can process the error context and generate a corrective result, preserving the pipeline flow.",
      "difficulty": "medium"
    }
  ]
}
```

## v4 | Behaviour trees: selectors, sequences and decorators | run 1

```
{
  "topic": "Behaviour Trees: Selectors, Sequences and Decorators",
  "questions": [
    {
      "id": 1,
      "question": "In a behaviour tree, which node type will succeed only if all its children succeed in order?",
      "options": {
        "A": "Selector",
        "B": "Sequence",
        "C": "Parallel",
        "D": "Decorator"
      },
      "answer": "B",
      "explanation": "A Sequence node returns success only when every child returns success, evaluated left‑to‑right.",
      "difficulty": "easy"
    },
    {
      "id": 2,
      "question": "A Selector node is often used to implement which common AI pattern?",
      "options": {
        "A": "Goal‑oriented action planning",
        "B": "Fallback or priority handling",
        "C": "Looping until a condition changes",
        "D": "Parallel execution of independent tasks"
      },
      "answer": "B",
      "explanation": "Selectors try children in priority order and succeed on the first child that succeeds, providing a fallback mechanism.",
      "difficulty": "medium"
    },
    {
      "id": 3,
      "question": "Which decorator would you attach to a leaf node to make it retry up to three times before reporting failure?",
      "options": {
        "A": "Inverter",
        "B": "Repeater",
        "C": "Limiter (max 3)",
        "D": "Succeeder"
      },
      "answer": "C",
      "explanation": "A Limiter (or Retry) decorator can cap the number of attempts, returning failure only after the limit is reached.",
      "difficulty": "hard"
    },
    {
      "id": 4,
      "question": "If a Sequence node contains a child that returns Running, what is the overall state of the Sequence on that tick?",
      "options": {
        "A": "Success, because later children are ignored",
        "B": "Running, and the Sequence will resume from that child next tick",
        "C": "Failure, because Running is treated as failure",
        "D": "Success, but only after all children have been visited once"
      },
      "answer": "B",
      "explanation": "A Sequence propagates the Running state of its currently executing child and will continue from it on the next tick.",
      "difficulty": "medium"
    },
    {
      "id": 5,
      "question": "Which of the following statements about decorators is FALSE?",
      "options": {
        "A": "Decorators have exactly one child node.",
        "B": "An Inverter decorator swaps Success and Failure outcomes.",
        "C": "A decorator can change the execution order of its sibling nodes.",
        "D": "Decorators are useful for adding conditional logic without modifying leaf behavior."
      },
      "answer": "C",
      "explanation": "Decorators only wrap a single child; they cannot reorder sibling nodes in the tree.",
      "difficulty": "hard"
    }
  ]
}
```

## v4 | Retrieval-augmented generation (RAG) with a vector database | run 1

```
{
  "topic": "Retrieval-augmented generation (RAG) with a vector database",
  "questions": [
    {
      "id": 1,
      "question": "In a typical RAG pipeline, which component is responsible for turning a user query into a dense vector that can be matched against the vector store?",
      "options": {
        "A": "Prompt template",
        "B": "Embedding model",
        "C": "LLM decoder",
        "D": "Index sharding algorithm"
      },
      "answer": "B",
      "explanation": "The embedding model maps text to a dense vector for similarity search.",
      "difficulty": "easy"
    },
    {
      "id": 2,
      "question": "When using a vector database for RAG, why is it often beneficial to store both the raw document text and its embedding together?",
      "options": {
        "A": "So the database can recompute embeddings on the fly for faster queries",
        "B": "Because the LLM can only read embeddings, not raw text",
        "C": "To avoid a second lookup after similarity search and retrieve the actual content for generation",
        "D": "It enables the database to perform gradient descent during retrieval"
      },
      "answer": "C",
      "explanation": "Storing the text with the embedding lets you fetch the relevant passages directly after the similarity match.",
      "difficulty": "medium"
    },
    {
      "id": 3,
      "question": "Which of the following retrieval strategies is most likely to reduce hallucinations in the generated answer?",
      "options": {
        "A": "Increasing the temperature of the LLM during generation",
        "B": "Using top‑k similarity with a very large k (e.g., 500)",
        "C": "Applying a relevance filter that only passes passages above a similarity threshold",
        "D": "Appending the entire vector index as a string to the prompt"
      },
      "answer": "C",
      "explanation": "A relevance filter ensures only truly related documents are fed to the generator, limiting hallucination sources.",
      "difficulty": "hard"
    },
    {
      "id": 4,
      "question": "A developer notices that after adding new documents to the vector store, the RAG system still returns older, unrelated passages. Which of the following is the most likely cause?",
      "options": {
        "A": "The embedding model was switched to a smaller architecture",
        "B": "The index was not refreshed/rebuilt after the insertions",
        "C": "The LLM’s token limit was exceeded",
        "D": "The prompt template contains a typo in the placeholder name"
      },
      "answer": "B",
      "explanation": "Many vector databases require an explicit refresh or rebuild to make newly added vectors searchable.",
      "difficulty": "medium"
    },
    {
      "id": 5,
      "question": "In a RAG system that uses multi‑vector retrieval (e.g., both dense and sparse vectors), what is the primary advantage of combining the two scores before selecting documents?",
      "options": {
        "A": "It guarantees the retrieved documents are lexicographically ordered",
        "B": "It balances semantic similarity with exact keyword matching, improving coverage",
        "C": "It reduces the dimensionality of the vectors, speeding up the search",
        "D": "It allows the LLM to skip the retrieval step entirely"
      },
      "answer": "B",
      "explanation": "Combining dense (semantic) and sparse (keyword) scores gives a more robust relevance ranking.",
      "difficulty": "hard"
    }
  ]
}
```

## v4 | Control barrier functions for safe agent actions | run 1

```
{
  "topic": "Control Barrier Functions for Safe Agent Actions",
  "questions": [
    {
      "id": 1,
      "question": "Which of the following best describes the role of a control barrier function (CBF) in a continuous-time agent?",
      "options": {
        "A": "It defines a Lyapunov function that guarantees asymptotic stability of the goal state.",
        "B": "It provides a constraint that ensures the system state never leaves a safe set.",
        "C": "It computes the optimal control input that minimizes a cost over an infinite horizon.",
        "D": "It estimates the unknown dynamics of the environment online."
      },
      "answer": "B",
      "explanation": "A CBF imposes a forward‑invariance condition so the state remains inside the predefined safe set.",
      "difficulty": "easy"
    },
    {
      "id": 2,
      "question": "Consider a scalar system \\(\\dot x = u\\) with safe set \\(\\mathcal{C}=\\{x\\mid h(x)=1-x\\ge 0\\}\\). Which inequality must the control input satisfy to guarantee safety using a CBF with class‑\\(\\mathcal{K}\\) function \\(\\alpha(s)=s\\)?",
      "options": {
        "A": "u \\ge - (1-x)",
        "B": "u \\le - (1-x)",
        "C": "u \\ge -1",
        "D": "u \\le 1"
      },
      "answer": "A",
      "explanation": "Safety requires \\(\\dot h = -u \\ge -\\alpha(h)=-(1-x)\\), i.e., \\(u \\le 1-x\\) which after moving terms gives \\(u \\ge -(1-x)\\).",
      "difficulty": "medium"
    },
    {
      "id": 3,
      "question": "In a quadratic program (QP) that combines a control Lyapunov function (CLF) and a control barrier function (CBF), which term typically appears in the objective to preserve nominal performance?",
      "options": {
        "A": "Minimize the norm of the control input deviation from a reference control \\(u_{ref}\\).",
        "B": "Maximize the barrier function value \\(h(x)\\) at each step.",
        "C": "Minimize the time derivative of the Lyapunov function \\(\\dot V\\).",
        "D": "Maximize the slack variable associated with the CBF constraint."
      },
      "answer": "A",
      "explanation": "The QP usually minimizes \\(\\|u-u_{ref}\\|^2\\) while respecting CLF and CBF constraints to stay close to the nominal controller.",
      "difficulty": "medium"
    },
    {
      "id": 4,
      "question": "Why can a control barrier function become invalid if the system dynamics are only partially known and estimated online?",
      "options": {
        "A": "Because the CBF condition depends on the exact value of the control input, not on the dynamics.",
        "B": "Because the forward‑invariance proof requires the true Lie derivative \\(L_f h\\) and \\(L_g h\\), which are inaccurate with model errors.",
        "C": "Because CBFs are only defined for linear time‑invariant systems.",
        "D": "Because online estimation introduces stochastic noise that violates the deterministic CBF inequality."
      },
      "answer": "B",
      "explanation": "The CBF condition uses the true Lie derivatives; errors in \\(f\\) or \\(g\\) break the guarantee of set invariance.",
      "difficulty": "hard"
    },
    {
      "id": 5,
      "question": "A multi‑agent system uses decentralized CBFs to avoid collisions. Which statement about the resulting safety set is correct?",
      "options": {
        "A": "The overall safe set is the union of individual agents' safe sets.",
        "B": "Each agent can ignore other agents' CBF constraints as long as its own CBF is satisfied.",
        "C": "The global safe set is the intersection of all pairwise collision‑avoidance CBF constraints.",
        "D": "Decentralized CBFs guarantee optimality of the agents' trajectories."
      },
      "answer": "C",
      "explanation": "Safety requires that all pairwise collision‑avoidance constraints hold simultaneously, i.e., the intersection of the sets.",
      "difficulty": "hard"
    }
  ]
}
```

## v4 | Multi-agent group chat in AutoGen | run 1

```
{
  "topic": "Multi-agent group chat in AutoGen",
  "questions": [
    {
      "id": 1,
      "question": "In AutoGen, which method is used to add a new agent to an existing group chat after the chat has started?",
      "options": {
        "A": "chat.add_agent()",
        "B": "chat.append_participant()",
        "C": "chat.add_participant()",
        "D": "chat.register_agent()"
      },
      "answer": "C",
      "explanation": "The API provides chat.add_participant() to dynamically add agents to a running group chat.",
      "difficulty": "easy"
    },
    {
      "id": 2,
      "question": "When configuring a group chat in AutoGen, what does the 'max_rounds' parameter control?",
      "options": {
        "A": "The maximum number of messages each agent may send in total",
        "B": "The total number of turn‑taking cycles before the chat terminates",
        "C": "The maximum length of a single message in tokens",
        "D": "The number of agents that can be added to the chat"
      },
      "answer": "B",
      "explanation": "max_rounds limits how many full cycles of agent turns are allowed, preventing endless conversations.",
      "difficulty": "medium"
    },
    {
      "id": 3,
      "question": "Which of the following best explains why AutoGen’s group chat can exhibit emergent problem‑solving abilities?",
      "options": {
        "A": "Agents share a global hidden state that synchronises their internal weights",
        "B": "The chat mediator aggregates all messages and re‑feeds them to each agent as context",
        "C": "Each agent runs a separate reinforcement‑learning loop during the chat",
        "D": "AutoGen uses a centralized planner that decides the next action for all agents"
      },
      "answer": "B",
      "explanation": "The mediator concatenates the dialogue history and provides it as context, enabling agents to build on each other's ideas.",
      "difficulty": "hard"
    },
    {
      "id": 4,
      "question": "In a typical AutoGen group chat, how can you prevent a specific agent from receiving messages intended for other participants?",
      "options": {
        "A": "Set the agent's 'visibility' flag to false in the chat configuration",
        "B": "Assign the agent a private 'channel_id' that the mediator excludes from broadcasts",
        "C": "Use the 'exclude' argument in chat.send_message() to list agents to omit",
        "D": "Wrap the agent in a 'SilentAgent' wrapper that discards incoming context"
      },
      "answer": "C",
      "explanation": "chat.send_message() accepts an exclude list to omit selected participants from the broadcast.",
      "difficulty": "medium"
    },
    {
      "id": 5,
      "question": "What is the primary advantage of using AutoGen’s 'group_chat' over chaining agents sequentially with simple function calls?",
      "options": {
        "A": "Group chat guarantees deterministic output order regardless of token limits",
        "B": "It enables parallel execution of agents, reducing overall latency",
        "C": "Agents can iteratively refine each other's responses using shared context",
        "D": "The framework automatically fine‑tunes each agent’s model during the chat"
      },
      "answer": "C",
      "explanation": "The shared dialogue context lets agents iteratively improve upon each other's suggestions, which sequential calls cannot replicate.",
      "difficulty": "easy"
    }
  ]
}
```

## v5 | CrewAI sequential and hierarchical processes | run 1

```
{
  "topic": "CrewAI sequential and hierarchical processes",
  "questions": [
    {
      "id": 1,
      "question": "In CrewAI, which component decides the order of tasks when a crew is defined with a sequential workflow?",
      "options": {
        "A": "TaskRouter",
        "B": "TaskPlanner",
        "C": "TaskExecutor",
        "D": "TaskScheduler"
      },
      "answer": "D",
      "explanation": "The TaskScheduler arranges tasks in the exact order they appear for a sequential crew.",
      "difficulty": "easy"
    },
    {
      "id": 2,
      "question": "When using a hierarchical crew, how does CrewAI pass information from a parent agent to its child agents?",
      "options": {
        "A": "Through shared global variables stored in the CrewContext",
        "B": "By embedding the data in the prompt of each child agent at creation time",
        "C": "Via explicit `output_to_child` bindings defined in the crew schema",
        "D": "Using a message queue that each child polls for updates"
      },
      "answer": "C",
      "explanation": "The `output_to_child` bindings map specific outputs of the parent to inputs of child agents.",
      "difficulty": "medium"
    },
    {
      "id": 3,
      "question": "Which of the following statements about CrewAI's `parallel` mode is FALSE?",
      "options": {
        "A": "All agents in a parallel block start execution simultaneously.",
        "B": "The crew waits for the fastest agent to finish before proceeding.",
        "C": "Results from parallel agents can be merged using a `collector` task.",
        "D": "Errors in any parallel agent can be caught by a global exception handler."
      },
      "answer": "B",
      "explanation": "In parallel mode, the crew waits for *all* agents to finish, not just the fastest.",
      "difficulty": "medium"
    },
    {
      "id": 4,
      "question": "Consider a three‑level hierarchy: a manager agent delegates to two specialist agents, each of which spawns a reviewer agent. Which CrewAI feature ensures that reviewers only start after their respective specialist finishes?",
      "options": {
        "A": "Nested `sequential` blocks within each specialist's definition",
        "B": "A `dependency` flag set on the reviewer tasks",
        "C": "The `await_child_completion` parameter on the specialist agents",
        "D": "Automatic inference of dependencies based on task names"
      },
      "answer": "A",
      "explanation": "Placing the reviewer inside a nested sequential block guarantees it runs after the specialist task.",
      "difficulty": "hard"
    },
    {
      "id": 5,
      "question": "In a CrewAI workflow, you need to dynamically choose between two sub‑crews based on the result of a preceding task. Which construct should you use?",
      "options": {
        "A": "A conditional `if` block that selects the sub‑crew at runtime",
        "B": "A `switch` task that maps output values to crew identifiers",
        "C": "A `router` agent that emits the next crew name as its output",
        "D": "A `dynamic` crew definition that re‑evaluates the graph after each task"
      },
      "answer": "A",
      "explanation": "CrewAI provides an `if` block that evaluates a predicate and runs the chosen sub‑crew accordingly.",
      "difficulty": "hard"
    }
  ]
}
```

## v5 | Behaviour trees: selectors, sequences and decorators | run 1

```
{
  "topic": "Behaviour Trees: selectors, sequences and decorators",
  "questions": [
    {
      "id": 1,
      "question": "In a behaviour tree, what is the primary difference between a Selector node and a Sequence node?",
      "options": {
        "A": "A Selector succeeds when any child succeeds; a Sequence succeeds only when all children succeed.",
        "B": "A Selector runs its children in parallel, while a Sequence runs them sequentially.",
        "C": "A Selector always returns Running until all children have been tried, whereas a Sequence returns Failure immediately on the first child.",
        "D": "A Selector can only have two children, while a Sequence can have any number."
      },
      "answer": "A",
      "explanation": "A Selector returns success on the first successful child, while a Sequence needs every child to succeed.",
      "difficulty": "easy"
    },
    {
      "id": 2,
      "question": "A decorator node is attached to a leaf that returns Success. Which decorator will turn the overall result into Failure?",
      "options": {
        "A": "Inverter",
        "B": "Repeater",
        "C": "Limiter (max 1)",
        "D": "Succeeder"
      },
      "answer": "A",
      "explanation": "The Inverter swaps Success and Failure, so a Success becomes Failure.",
      "difficulty": "medium"
    },
    {
      "id": 3,
      "question": "Consider a behaviour tree where a Selector node has three children: C1 (fails), C2 (returns Running), and C3 (succeeds). What is the state returned by the Selector after one tick?",
      "options": {
        "A": "Success, because C3 is eventually reached.",
        "B": "Running, because C2 is still executing.",
        "C": "Failure, because C1 failed and the Selector stops on the first failure.",
        "D": "Running, because the Selector must wait for all children to finish."
      },
      "answer": "B",
      "explanation": "The Selector stops at the first non‑Failure child; C2 returns Running, so the Selector returns Running.",
      "difficulty": "medium"
    },
    {
      "id": 4,
      "question": "A Repeater decorator with a count of 3 is placed above a leaf that always returns Success. After how many ticks will the leaf be executed?",
      "options": {
        "A": "1 tick, because the leaf succeeds immediately and the Repeater stops.",
        "B": "3 ticks, because the Repeater forces exactly three executions.",
        "C": "Indefinitely, because a leaf that returns Success never triggers the Repeater to stop.",
        "D": "0 ticks, the Repeater never runs its child if the child succeeds."
      },
      "answer": "B",
      "explanation": "A count‑limited Repeater runs its child exactly the specified number of times, regardless of the child’s result.",
      "difficulty": "hard"
    },
    {
      "id": 5,
      "question": "Which of the following statements about a Parallel node with a success threshold of 2 (out of 4 children) is correct?",
      "options": {
        "A": "The node returns Success only after all four children have succeeded.",
        "B": "If two children succeed and the other two are still Running, the Parallel node returns Success immediately.",
        "C": "The node returns Failure as soon as any child fails, regardless of the success threshold.",
        "D": "The node cannot have a success threshold; it always waits for every child to finish."
      },
      "answer": "B",
      "explanation": "With a success threshold of 2, the Parallel node succeeds as soon as any two children succeed, even if others are still Running.",
      "difficulty": "hard"
    }
  ]
}
```

## v5 | Retrieval-augmented generation (RAG) with a vector database | run 1

```
{
  "topic": "Retrieval-augmented generation (RAG) with a vector database",
  "questions": [
    {
      "id": 1,
      "question": "In a typical RAG pipeline, which step is responsible for converting a text passage into a high‑dimensional vector for storage in the vector database?",
      "options": {
        "A": "Prompt engineering",
        "B": "Embedding generation",
        "C": "Tokenization",
        "D": "Beam search decoding"
      },
      "answer": "B",
      "explanation": "Embedding generation maps text to vectors that can be indexed and later retrieved.",
      "difficulty": "easy"
    },
    {
      "id": 2,
      "question": "When using a vector database for RAG, why is it important to apply a similarity threshold during retrieval?",
      "options": {
        "A": "To guarantee that exactly ten documents are always returned",
        "B": "To filter out passages that are too dissimilar to the query, reducing hallucination risk",
        "C": "To convert vectors back into raw text before scoring",
        "D": "To ensure the LLM’s temperature parameter is respected"
      },
      "answer": "B",
      "explanation": "A similarity threshold discards low‑relevance chunks, helping the generator stay grounded.",
      "difficulty": "medium"
    },
    {
      "id": 3,
      "question": "Which of the following retrieval strategies can most effectively handle a query that requires information from multiple, semantically distant documents?",
      "options": {
        "A": "Single‑nearest‑neighbor (k=1) search",
        "B": "Hybrid search combining dense vectors and BM25 lexical scores",
        "C": "Random sampling of the index",
        "D": "Exact match keyword lookup"
      },
      "answer": "B",
      "explanation": "Hybrid search leverages both semantic similarity and term matching to surface diverse relevant chunks.",
      "difficulty": "hard"
    },
    {
      "id": 4,
      "question": "During fine‑tuning of a generator for RAG, which loss component directly encourages the model to copy factual content from retrieved documents?",
      "options": {
        "A": "Cross‑entropy loss on the next token",
        "B": "KL‑divergence between prior and posterior distributions",
        "C": "Retrieval‑augmented loss (e.g., RAG‑token loss)",
        "D": "Contrastive loss on query‑document pairs"
      },
      "answer": "C",
      "explanation": "RAG‑specific losses weight the likelihood of tokens that appear in the retrieved passages.",
      "difficulty": "medium"
    },
    {
      "id": 5,
      "question": "A student notices that after adding more vectors to the database, the RAG system sometimes returns outdated information. Which design change most directly solves this problem?",
      "options": {
        "A": "Increase the LLM’s temperature to 1.0",
        "B": "Enable vector index pruning based on timestamps",
        "C": "Switch from cosine similarity to Euclidean distance",
        "D": "Add more layers to the embedding model"
      },
      "answer": "B",
      "explanation": "Pruning or filtering by timestamp removes stale vectors, preventing retrieval of obsolete facts.",
      "difficulty": "hard"
    }
  ]
}
```

## v5 | Control barrier functions for safe agent actions | run 1

```
{
  "topic": "Control Barrier Functions for Safe Agent Actions",
  "questions": [
    {
      "id": 1,
      "question": "Which property must a continuously differentiable control barrier function h(x) satisfy to guarantee forward invariance of the safe set C = {x | h(x) ≥ 0}?",
      "options": {
        "A": "∇h(x)·f(x) + α(h(x)) ≥ 0 for all x in C",
        "B": "∇h(x)·f(x) + α(h(x)) ≤ 0 for all x in C",
        "C": "h(x) must be convex over the state space",
        "D": "∇h(x)·g(x) = 0 for all x in C"
      },
      "answer": "A",
      "explanation": "The CBF condition ∇h·f + α(h) ≥ 0 ensures the set where h≥0 cannot be left.",
      "difficulty": "easy"
    },
    {
      "id": 2,
      "question": "In a quadratic program that combines a control Lyapunov function (CLF) and a control barrier function (CBF), which term typically appears as a slack variable?",
      "options": {
        "A": "The control input u",
        "B": "The barrier function value h(x)",
        "C": "The CLF relaxation ε ≥ 0",
        "D": "The state derivative \u03bfx"
      },
      "answer": "C",
      "explanation": "A non‑negative slack ε relaxes the CLF constraint when the CBF dominates, keeping the QP feasible.",
      "difficulty": "medium"
    },
    {
      "id": 3,
      "question": "Consider a mobile robot with dynamics \u03bfx = f(x) + g(x)u. If the chosen CBF h(x) is non‑negative but its Lie derivative L_g h(x) is zero at some boundary point, what can happen?",
      "options": {
        "A": "The robot can always stay inside the safe set by choosing any u",
        "B": "The safety constraint becomes uncontrollable at that point",
        "C": "The CBF automatically becomes a control Lyapunov function",
        "D": "The QP will have a unique solution for u"
      },
      "answer": "B",
      "explanation": "When L_g h = 0 the control cannot affect ḣ, so the safety constraint may be infeasible at the boundary.",
      "difficulty": "hard"
    },
    {
      "id": 4,
      "question": "Which of the following is a common choice for the class‑𝒦 function α(·) used in CBF constraints?",
      "options": {
        "A": "α(s) = -s^3",
        "B": "α(s) = 0",
        "C": "α(s) = ks with k > 0",
        "D": "α(s) = e^s"
      },
      "answer": "C",
      "explanation": "A linear class‑𝒦 function α(s)=ks (k>0) is simple, strictly increasing, and satisfies α(0)=0.",
      "difficulty": "easy"
    },
    {
      "id": 5,
      "question": "When multiple CBFs are imposed simultaneously, the resulting feasible control set is:",
      "options": {
        "A": "The union of the individual feasible sets",
        "B": "The intersection of the individual feasible sets",
        "C": "Always empty unless the CBFs are identical",
        "D": "Independent of the order in which the QPs are solved"
      },
      "answer": "B",
      "explanation": "All safety constraints must hold together, so the admissible controls are the intersection of each CBF’s feasible set.",
      "difficulty": "medium"
    }
  ]
}
```

## v5 | Multi-agent group chat in AutoGen | run 1

```
{
  "topic": "Multi-agent group chat in AutoGen",
  "questions": [
    {
      "id": 1,
      "question": "Which function is used to create a group chat among multiple AutoGen agents?",
      "options": {
        "A": "AutoGenChat.create_group()",
        "B": "GroupChat.start()",
        "C": "AutoGenGroupChat(agents)",
        "D": "AutoGen.group_chat(agents)"
      },
      "answer": "C",
      "explanation": "The constructor AutoGenGroupChat takes a list of agents and creates the chat.",
      "difficulty": "easy"
    },
    {
      "id": 2,
      "question": "In AutoGen, how can you ensure that only Agent B receives a message while the rest of the group ignores it?",
      "options": {
        "A": "Set the message's 'target' field to the name of Agent B",
        "B": "Wrap the message in a private channel object",
        "C": "Use the 'broadcast=False' flag when calling send_message",
        "D": "Assign Agent B a higher priority level"
      },
      "answer": "A",
      "explanation": "The 'target' attribute directs the message to a specific agent, bypassing the broadcast mechanism.",
      "difficulty": "medium"
    },
    {
      "id": 3,
      "question": "What is the effect of calling `chat.run(max_turns=10)` on a group chat?",
      "options": {
        "A": "The chat will stop after 10 messages have been sent by any agent",
        "B": "Each agent will get exactly 10 turns before the chat ends",
        "C": "The chat will terminate after 10 full cycles of all agents speaking once",
        "D": "The chat will pause for 10 seconds between each turn"
      },
      "answer": "A",
      "explanation": "max_turns limits the total number of message exchanges, regardless of which agents send them.",
      "difficulty": "medium"
    },
    {
      "id": 4,
      "question": "Which of the following is a correct way to implement a custom termination condition based on the content of the last message?",
      "options": {
        "A": "Provide a `stop_condition` lambda that returns True when `'DONE'` appears in the message text",
        "B": "Set `chat.terminate_on='DONE'` in the constructor",
        "C": "Override the `Agent.respond` method to raise a `StopChat` exception",
        "D": "Pass `end_when='DONE'` to the `run` method"
      },
      "answer": "A",
      "explanation": "The `stop_condition` callable is evaluated after each turn and can inspect the last message to decide termination.",
      "difficulty": "hard"
    },
    {
      "id": 5,
      "question": "When adding a new agent to an existing AutoGen group chat, which step is mandatory?",
      "options": {
        "A": "Re‑instantiate the GroupChat object with the updated agent list",
        "B": "Call `chat.add_agent(new_agent)` and then `chat.refresh()`",
        "C": "Only update the internal `agents` attribute; no method call is needed",
        "D": "Send a special ‘join’ message from the new agent to the group"
      },
      "answer": "A",
      "explanation": "The group chat’s agent list is immutable after creation, so a new GroupChat must be created.",
      "difficulty": "easy"
    }
  ]
}
```
