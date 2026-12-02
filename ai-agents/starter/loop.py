"""The agent loop from Module 2, kept here so later modules can reuse it.

    from loop import run_agent
    answer = run_agent(messages, tools=[find_sessions, search_notes])
"""
import os
import time

import ollama

MODEL = os.environ.get("MODEL", "qwen3:4b-instruct")  # try: MODEL=llama3.2 python ...


def run_agent(messages, tools, model=MODEL, max_steps=8, before_tool=None, trace=None, quiet=False):
    """Call the model, run any tools it asks for, and repeat until it answers (or hits max_steps).

    before_tool(name, args) can return a string to stop a tool call (Module 7).
    trace, if given, is a list that gets one dict per model call and tool call (Module 8).
    Returns the model's final answer, or None if it ran out of steps.
    """
    by_name = {f.__name__: f for f in tools}
    for step in range(1, max_steps + 1):
        start = time.perf_counter()
        response = ollama.chat(model=model, messages=messages, tools=tools, options={"temperature": 0})
        message = response["message"]
        messages.append(message)
        if trace is not None:
            trace.append({"type": "model", "step": step, "seconds": round(time.perf_counter() - start, 1),
                          "prompt_tokens": response.get("prompt_eval_count"),
                          "reply_tokens": response.get("eval_count")})
        if not message.get("tool_calls"):
            return message["content"]
        for call in message["tool_calls"]:
            name, args = call["function"]["name"], dict(call["function"]["arguments"])
            stopped = before_tool(name, args) if before_tool else None
            if stopped:
                result = stopped
            elif name not in by_name:
                result = f"Error: there is no tool called {name}. Use one of: {', '.join(by_name)}."
            else:
                try:
                    result = str(by_name[name](**args))
                except Exception as error:  # wrong arguments: tell the model so it can try again
                    result = f"Error: {error!r}. Check the arguments and try again."
            if not quiet:
                short = result if len(result) < 160 else result[:157] + "..."
                print(f"  step {step}: {name}({args})\n    -> {short}")
            if trace is not None:
                trace.append({"type": "tool", "step": step, "tool": name, "args": args, "result": result})
            messages.append({"role": "tool", "content": result, "tool_name": name})
    return None
