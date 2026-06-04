# Token Tracker

Minimal LLM token tracking + logging system for OpenAI API with future support for LangChain and LangGraph.

---

# ✨ Features

* token counting per request
* operation-level tracking (critical for agents)
* file logging (JSONL)
* multi-model support
* provider-agnostic design (future-proof)

---

# 📦 Installation

No dependencies required.

Copy:

```text
token_tracker.py
```

---

# 🚀 Basic Usage

```python
from openai import OpenAI
from token_tracker import TokenTracker, track

client = OpenAI()
tracker = TokenTracker()  # logs to usage.jsonl by default

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Explain Python decorators"}],
)

track(response, tracker, "query_understanding")

print(tracker.total_tokens)
```

---

# 🔁 Multiple Operations Example

```python
for prompt in prompts:
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
    )
    track(response, tracker, "planner_step")
```

---

# 🧠 What is "operation"?

`operation` describes **what the model is doing in the system**, not the model itself.

### Good examples:

* planner_step
* tool_selection
* final_answer
* summarization
* code_generation

### Bad examples:

* gpt_call_1
* test
* prompt_a
* request123

---

# 📊 Accessing Metrics

```python
print(tracker.total_input)
print(tracker.total_output)
print(tracker.total_tokens)
```

---

# 📁 Log File Format (JSONL)

Default log file: `usage.jsonl`. Pass `log_file=` to override or `log_file=None` to disable — `None` is falsy, so the internal `if self.log_file` check skips writing.

```python
tracker = TokenTracker(log_file="my_log.jsonl")  # custom path
tracker = TokenTracker(log_file=None)             # no logging
```

Each line:

```json
{"ts": "14:35 04 June", "operation": "planner_step", "model": "gpt-4o-mini", "provider": "openai", "input_tokens": 120, "output_tokens": 300, "total_tokens": 420}
```

---

# 🔍 Reading logs (example)

You can analyze logs with:

```python
import json

with open("usage.jsonl") as f:
    for line in f:
        print(json.loads(line))
```

---

# 🔮 Future Integration

## LangChain

```python
usage = response.response_metadata["token_usage"]

tracker.track(
    UsageRecord(
        provider="openai",
        model=model_name,
        operation="summarization",
        input_tokens=usage["prompt_tokens"],
        output_tokens=usage["completion_tokens"],
    )
)
```

---

## LangGraph

Each node emits its own operation:

```python
tracker.track(...operation="planner_step")
tracker.track(...operation="tool_selection")
tracker.track(...operation="final_answer")
```

---
