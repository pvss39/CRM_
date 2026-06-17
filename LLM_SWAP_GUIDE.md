# How to Swap LLMs in the Refund Agent

The agent is currently using **Claude 3.5 Sonnet** via the Anthropic API. Here's how to swap to a different LLM.

## Current Setup

**File:** `main.py`, lines ~150

```python
response = client.messages.create(
    model="claude-3-5-sonnet-20241022",  # ← Model ID here
    max_tokens=2000,
    system=system_prompt,
    tools=tools,
    messages=messages
)
```

---

## Option 1: Switch to Different Claude Model (Easiest)

**Change the model ID in `main.py` line 150:**

```python
# Latest Claude (Opus)
model="claude-opus-4-7"

# Faster Claude (Sonnet)
model="claude-sonnet-4-6"

# Budget Claude (Haiku)
model="claude-haiku-4-5-20251001"
```

**That's it!** No other code changes needed. Same API key, same tool interface.

---

## Option 2: Switch to OpenAI (GPT-4)

### Step 1: Update imports
```python
# Replace this:
import anthropic
client = anthropic.Anthropic(api_key=api_key)

# With this:
from openai import OpenAI
client = OpenAI(api_key=api_key)
```

### Step 2: Update API key
```python
# Still use ANTHROPIC_API_KEY from .env (or rename it)
api_key = os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_API_KEY")
```

### Step 3: Update the chat call
```python
response = client.chat.completions.create(
    model="gpt-4o",
    max_tokens=2000,
    system=system_prompt,
    tools=[{"type": "function", "function": t} for t in tools],  # OpenAI format
    messages=messages,
    temperature=0.7
)

# Handle response differently
if response.choices[0].finish_reason == "tool_calls":
    for tool_call in response.choices[0].message.tool_calls:
        # Process tool_call.function.name and tool_call.function.arguments
```

### Step 4: Update tool result handling
OpenAI has slightly different response formats. You'll need to adapt the tool result parsing.

---

## Option 3: Switch to Local LLM (Ollama)

### Step 1: Install Ollama
https://ollama.ai — run locally

### Step 2: Pull a model
```bash
ollama pull mistral  # or llama2, neural-chat, etc.
```

### Step 3: Update `main.py`
```python
import requests
import json

# Remove Anthropic client, use local API instead
def call_ollama(messages, tools):
    response = requests.post(
        "http://localhost:11434/api/chat",
        json={
            "model": "mistral",
            "messages": messages,
            "stream": False
        }
    )
    return response.json()

# In agent loop, replace client.messages.create() with:
response = call_ollama(messages, tools)
```

**Pros:**
- Zero API costs
- Full privacy (runs locally)
- Fast iteration

**Cons:**
- Requires decent hardware (8GB+ RAM)
- Slower than cloud APIs
- Tool handling is less reliable (some models don't support tool calling natively)

---

## Option 4: Switch to Other Cloud APIs

### Cohere
```python
import cohere
client = cohere.Client(api_key=api_key)
response = client.chat(message=user_message, ...)
```

### Hugging Face Inference API
```python
from huggingface_hub import InferenceClient
client = InferenceClient(api_key=api_key)
response = client.text_generation(prompt=...)
```

### AWS Bedrock
```python
import boto3
client = boto3.client('bedrock-runtime', region_name='us-east-1')
response = client.invoke_model(modelId='anthropic.claude-3-sonnet-20240229-v1:0', ...)
```

---

## Tool Calling Compatibility

**Key consideration:** Not all LLMs handle tool calling the same way.

| LLM | Tool Calling | Notes |
|---|---|---|
| Claude (all) | ✅ Excellent | Native, reliable, structured |
| GPT-4 / GPT-4o | ✅ Excellent | Native, very reliable |
| Mistral | ⚠️ Limited | Basic support, less reliable |
| Llama 2 | ❌ Poor | Doesn't handle tools well |
| Cohere | ✅ Good | Native function calling |

**Recommendation:** Stick with Claude or GPT-4 for tool calling. Local models struggle with this.

---

## For Your Case Study

**Current choice:** Claude Sonnet is perfect because:
- ✅ Excellent at following instructions
- ✅ Supports tool calling natively
- ✅ Fast responses (good for demo)
- ✅ Affordable ($0.50-$1 for full demo)
- ✅ Shows you know the Claude ecosystem

**Only swap if:**
- Recruiter asks you to use GPT-4
- You want to show multi-LLM flexibility
- You need a specific feature (e.g., GPT-4's vision)

---

## Quick Test After Swapping

After changing the LLM:
1. Restart the server: `python main.py`
2. Open http://localhost:8000
3. Try Scenario 1 (in-window refund)
4. Check the reasoning log for any errors

If the LLM doesn't understand the tools, you'll see errors in the log. Most common issue: tool response format mismatch.

---

## Adding a New Tool

Currently you have 3 tools: `get_customer()`, `get_order()`, `get_policy()`.

**To add a new tool:**

1. Add to `tools` list in `main.py` (line ~60):
```python
tools = [
    # ... existing tools ...
    {
        "name": "check_inventory",
        "description": "Check if item is in stock",
        "input_schema": {
            "type": "object",
            "properties": {
                "item_id": {"type": "string"}
            },
            "required": ["item_id"]
        }
    }
]
```

2. Handle in `process_tool_call()` function (line ~110):
```python
elif tool_name == "check_inventory":
    item_id = tool_input.get("item_id")
    # Logic to check inventory
    return json.dumps({"in_stock": True, "quantity": 50})
```

3. The LLM will automatically learn about the new tool and use it.

---

## Summary

| Task | Time | Difficulty |
|---|---|---|
| Switch Claude model | 1 min | Easy (change 1 line) |
| Switch to GPT-4 | 10 min | Medium (refactor response handling) |
| Switch to local LLM | 30 min | Hard (tool calling breaks) |
| Add new tool | 5 min | Easy |

For your case study, **stick with Claude** — it's the sweet spot of quality, speed, and reliability.
