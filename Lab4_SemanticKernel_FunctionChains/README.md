# Lab 4: Building a Semantic Kernel Service Wrapper with Function Chains

Subject: Agentic AI  
Student: Shaurya Kalra  
Registration number: 24215223

## Problem statement
A data scientist who receives a raw sales file repeats the same chores every time: load it, check it, fix it, calculate revenue, look for strange orders, write a summary. Doing this by hand is slow and easy to get wrong. This lab automates it as a **function chain** built from reusable Python functions registered as **Microsoft Semantic Kernel** plugins and run through a **service wrapper**.

## Objectives
- Initialise a Semantic Kernel instance in Python.
- Write reusable native functions and register them as plugins with `@kernel_function`.
- Build a service wrapper that runs functions and chains safely.
- Chain functions so the output of one is the input of the next.
- Validate input, handle errors, show intermediate and final results.
- Test with different inputs and compare manual execution with the chain.

No API key, paid service or language model is needed. Everything runs locally.

## Dataset
`data/sales.csv`: 307 rows of **synthetic** sales orders (made with a fixed seed by `data/generate_sales.py`, not real sales). Columns: `order_id, date, region, product, quantity, unit_price`.

Problems were planted on purpose so each step has real work to do:

| Problem | Count |
|---|---|
| Duplicate rows | 7 |
| Missing quantity | 8 |
| Missing unit price | 6 |
| Impossible quantity (negative) | 5 |
| Invalid dates (`not a date`, `2024-13-45`, empty) | 3 |
| Messy region text (`north `, `SOUTH`, ` East`) | 3 |
| Extreme quantities (350 to 500 against a normal 1 to 8) | 4 |

Other files in `data/`: `tiny_sales.csv` (6 clean rows), `bad_columns.csv` (missing a column) and `empty.csv`, used to test error handling.

## Installation and execution
Needs Python 3.11 or newer (tested on 3.13 with semantic-kernel 1.47).
```bash
cd Lab4_SemanticKernel_FunctionChains
pip install -r requirements.txt
python main.py                                  # full demo: 7 sections, writes to outputs/
python main.py --file data/tiny_sales.csv       # run the 6 step chain on any CSV
python main.py --file data/tiny_sales.csv --quick   # run the shorter 4 step chain
pytest -q                                       # 30 automated tests
```

## Repository files
| File | What it holds |
|---|---|
| `main.py` | Demo and workflow execution |
| `service_wrapper.py` | `SemanticKernelService`: the kernel, plugin registration, safe execution, chains, saving |
| `chains.py` | The chain definitions (lists of steps) |
| `plugins/` | `data_prep_plugin.py`, `analysis_plugin.py`, `report_plugin.py` and shared helpers in `common.py` |
| `test_chains.py` | 30 automated tests |
| `data/` | Sample inputs and the generator script |
| `outputs/` | Intermediate output of every step, final reports, run logs and `console_output.txt` from a real run |
| `screenshots/` | Your own screenshots (see the end of this file) |
| `reflection.md` | Learning reflection |

## Functions (7 native functions in 3 plugins)
| Plugin | Function | What it does | Rejects |
|---|---|---|---|
| `DataPrep` | `load_data(path)` | Reads a CSV into a data packet | Missing file, non CSV, empty file, header only |
| `DataPrep` | `validate_data(data)` | Checks required columns and counts problems, changes nothing | Missing columns |
| `DataPrep` | `clean_data(data, impute)` | Removes duplicates and bad dates, drops impossible values, fixes text, fills missing numbers with the product median (`impute=median`) or drops those rows (`impute=drop`) | Bad `impute`, no rows left |
| `Analysis` | `calculate_revenue(data)` | Adds `revenue = quantity x unit_price` | Missing columns, values not yet cleaned |
| `Analysis` | `detect_outliers(data, factor, action)` | IQR rule **within each product**, then `remove` or `flag` | Non numeric or out of range `factor`, bad `action`, fewer than 4 rows |
| `Report` | `generate_summary(data)` | Text report: totals, regions, top products, best and weakest month, outlier note, processing log | No revenue column, empty data |
| `Report` | `revenue_by_group(data, group_by)` | Revenue and order count by `region`, `product` or `month` | Bad `group_by` |

**How data moves.** Every function takes and returns a JSON string called a *data packet*: `{"records": [...], "meta": {...}, "notes": [...]}`. `records` is the table, `meta` collects what each step learned (validation counts, cleaning counts, outliers found), and `notes` is a running log that ends up in the report. JSON strings are used because Semantic Kernel passes plain values between functions, so a DataFrame cannot travel directly.

**Why outliers are judged per product.** The first version used one fence for all revenue and removed 23 orders, because a laptop sale (about 55,000 each) is normal for laptops but looks extreme next to keyboards (about 1,500). Judging within each product removes exactly the 4 planted extreme orders.

## Function chain architecture
```
data/sales.csv
     |
     v
[1 load_data] --> [2 validate_data] --> [3 clean_data] --> [4 calculate_revenue] --> [5 detect_outliers] --> [6 generate_summary]
   packet            packet + counts      packet (clean)      packet + revenue          packet (no outliers)      text report
```
Each arrow is the previous step's output passed as the next step's `data` argument. There is also a shorter chain, `load_data -> clean_data -> calculate_revenue -> generate_summary` (`quick_chain`). A chain is only a list of `ChainStep(plugin, function, args)` objects (see `chains.py`), so a new workflow is a few lines.

## Service wrapper (`service_wrapper.py`)
`SemanticKernelService` is the one place that touches the kernel.
- **Setup:** creates the `Kernel` and registers the three plugins (`kernel.add_plugin`).
- **`list_functions()`:** lists everything registered, with descriptions.
- **`run_function(plugin, function, **args)`:** calls one function through `kernel.invoke`. It never raises: success or failure comes back as a `StepResult` with the output or the error message and the time taken.
- **`run_chain(name, steps)`:** checks every step exists before running anything, then runs the steps in order and feeds each output into the next. It **stops at the first failure** and reports which step failed and why (`ChainResult.failed_step`).
- **Saving:** writes each step's output to `outputs/<chain>/step_NN_<function>.json` (or `_ERROR.txt` for a failed step), plus `final_report.txt` and `run_log.json`.
- **Errors:** Semantic Kernel wraps every exception in its own long message. The wrapper digs out the original message so the user sees `File not found: data/nope.csv`, not a stack of wrapper text.
- Both async (`run_function`, `run_chain`) and sync (`run_function_sync`, `run_chain_sync`) versions exist.

## Sample inputs and outputs
Real output from `python main.py` (full text in `outputs/console_output.txt`).

**Validation of the raw file**
```
{'rows': 307, 'duplicate_order_ids': 7, 'missing_quantity': 8, 'missing_unit_price': 6,
 'non_positive_quantity': 5, 'non_positive_price': 0, 'invalid_dates': 3}
```
**Cleaning (median fill)**
```
{'exact_duplicates_removed': 7, 'invalid_dates_removed': 3, 'non_positive_rows_removed': 5,
 'quantity_filled': 8, 'price_filled': 6}      307 rows -> 292 rows
```
**Final report of the 6 step chain** (`outputs/sales_full_chain/final_report.txt`)
```
SALES REPORT
Orders analysed  : 288
Total revenue    : 20,397,334.16
Revenue by region: West 28%, South 27%, East 25%, North 20%
Top products     : Laptop 8,569,298.55, Phone 6,094,363.92, Monitor 2,622,956.85
Outliers removed : 4 order(s) worth 40,518,263.00  (O0023, O0112, O0206, O0282)
```
**Same chain, different settings**

| Setting | Orders analysed | Total revenue | Outliers |
|---|---|---|---|
| `impute=median`, remove (default) | 288 | 20,397,334.16 | 4 removed |
| `impute=drop` | 274 | 19,124,363.25 | 4 removed |
| `action=flag` | 292 | 60,915,597.16 | 4 flagged, kept |
| `factor=0.5` (strict) | 268 | 18,066,940.02 | 24 removed |

The flagged run shows why outliers matter: the 4 extreme orders alone are worth about 40.5 million, two thirds of the 60.9 million total.

## Testing results
**30 automated tests pass** (`pytest -q`). They cover each function alone, bad arguments, the kernel registration, the wrapper's error handling, data flow between steps, the saved files, and manual versus chain results.

| Test | Result |
|---|---|
| Run each function separately | Works, outputs shown in demo section 2 |
| Run the whole chain | 6 steps, about 15 ms in total |
| Check data flow | Replaying step 3 by hand on step 2's saved output gives step 3's exact output (`test_each_step_receives_the_previous_steps_output`) |
| Different dataset (`tiny_sales.csv`, short chain) | Works, 6 orders, 159,500.00 revenue |
| File does not exist | Stops at `load_data`: `File not found: data/nope.csv` |
| Empty file | Stops at `load_data`: `File is empty: empty.csv` |
| Missing a required column | Stops at `validate_data`: `Missing required columns: ['unit_price']` |
| Wrong file type | Stops at `load_data`: `Only .csv files are supported, got '.py'` |
| Bad option (`impute=average`, `factor=abc`) | Stops at the function that owns the option, with a clear message |
| Unknown plugin or function | Rejected before any step runs |
| Garbage passed as data | `Input is not valid JSON` |

**Manual versus chain:** calling the same six functions by hand and through the kernel gave an identical report. Timing was about 14.5 ms by hand and 15 ms through the kernel on one run, and 9.6 ms and 9.2 ms on another (timings change with the machine and the run), so Semantic Kernel adds almost no cost. What the chain adds is not speed: the order is fixed, errors are caught and located, intermediate results are saved, and a run needs one call instead of six hand wired ones.

## Limitations
- The whole table travels as JSON between steps. That is fine for thousands of rows but would be slow for millions.
- Cleaning rules (median fill, dropping bad dates) are choices, not facts. A different business might keep or repair those rows.
- No language model is used. Semantic Kernel is used here as a plugin and orchestration layer, which is the part that works without a key. Adding a local model through Ollama, so a model writes the summary or chooses the chain, is a natural next step.
- The optional FastAPI integration with Lab 3 was not done.

## Learning outcomes
- A Semantic Kernel plugin is a class with methods marked `@kernel_function`. Registering it makes the functions discoverable by name and invocable through `kernel.invoke`.
- Chaining is simple to do and hard to get robust: the work is in the contract between steps (here, the data packet) and in what happens when a step fails.
- Validation belongs in every function, because any function may be called alone or in a different order.
- Global rules can quietly damage real data (the 23 versus 4 outliers example). Checking the result against what I expected caught it.

## Screenshots
These images were produced by running `python main.py` and `python -m pytest -q` and rendering their real output text as images, so they are not captures of a terminal window. The same text is in `outputs/console_output.txt`.

**Section 3: the full six step chain** (`screenshots/full_chain.png`)

![full chain](screenshots/full_chain.png)

**Section 6: error handling** (`screenshots/error_handling.png`)

![error handling](screenshots/error_handling.png)

**`pytest -q`: 30 passed** (`screenshots/pytest.png`)

![pytest](screenshots/pytest.png)
