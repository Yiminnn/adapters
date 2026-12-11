"""Self-check: an assistant turn the sidecar rejects as invalid ends the run normally
(termination_reason invalid_agent_message, scored 0), not as a runner exception.

Run (needs upstream vita, so inside the runtime image), from src/vita-bench:
  podman run --rm -v "$PWD:/a:ro" -e PYTHONPATH=/a:/a/src/vita_bench/task-template/environment/runtime-server \
    --entrypoint python3 <vita-runtime image> /a/scripts/test_runner_invalid_message.py
"""

import argparse
import asyncio
import json
import tempfile
from pathlib import Path

import os

os.environ.setdefault("OPENAI_API_KEY", "unused")
os.environ.setdefault("VITA_MODEL_CONFIG_PATH", tempfile.mkdtemp() + "/vita_models.yaml")
import run_vita_llm_agent as runner  # noqa: E402

runner.write_models_config({"x": None})  # upstream vita reads it at import
import vita.agent.llm_agent as llm_agent  # noqa: E402
from vita.data_model.message import AssistantMessage  # noqa: E402


class FakeRuntime:
    def __init__(self, *_):
        self.terminated = None

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_):
        pass

    async def call(self, name, arguments=None):
        if name == "get_assistant_tool_schemas":
            return "[]"
        if name == "start_conversation":
            return "hi"
        if name == "get_runtime_status":
            return json.dumps({"termination_reason": self.terminated})
        if name == "submit_assistant_message":
            self.terminated = "invalid_agent_message"  # sidecar records, then errors
            raise RuntimeError("MCP tool submit_assistant_message failed: validation")
        raise AssertionError(name)


class FakeAgent:
    system_prompt = "p"

    def __init__(self, **_):
        pass

    def get_init_state(self):
        return None

    def generate_next_message(self, message, state):
        return AssistantMessage(role="assistant", content="hello"), state


runner.McpRuntime, llm_agent.LLMAgent = FakeRuntime, FakeAgent
with tempfile.TemporaryDirectory() as d:
    instr = Path(d) / "i.md"
    instr.write_text("Current time: 2025-07-21 10:00:00")
    args = argparse.Namespace(
        model="x", llm_args_json=None, instruction_file=str(instr), language="english",
        mcp_url="", tool_timeout_sec=1, seed=None, max_steps=0, max_errors=0,
        enable_think=False, max_agent_turns=0,
    )
    out = asyncio.run(runner.run_agent(args))
assert out["summary"]["termination_reason"] == "invalid_agent_message", out["summary"]
assert out["summary"]["error"] is None
print("ok")
