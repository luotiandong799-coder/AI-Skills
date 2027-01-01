#!/usr/bin/env python3
"""Offline regression tests for evaluation.agent_loop parallel tool_use handling.

The real script imports `anthropic` and sibling `connections`; this test stubs
both so it runs on a plain Python 3 without network or MCP packages.
"""

import asyncio
import importlib.util
import sys
import types
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent


def _load_evaluation():
    if "anthropic" not in sys.modules:
        anthropic = types.ModuleType("anthropic")

        class Anthropic:  # pragma: no cover - only used as a type in evaluation.py
            pass

        anthropic.Anthropic = Anthropic
        sys.modules["anthropic"] = anthropic
    if "connections" not in sys.modules:
        connections = types.ModuleType("connections")

        def create_connection(*args, **kwargs):  # pragma: no cover
            raise RuntimeError("create_connection is not used by these tests")

        connections.create_connection = create_connection
        sys.modules["connections"] = connections

    spec = importlib.util.spec_from_file_location(
        "evaluation_under_test", SCRIPTS / "evaluation.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


evaluation = _load_evaluation()


class ToolUse:
    type = "tool_use"

    def __init__(self, block_id, name, tool_input):
        self.id = block_id
        self.name = name
        self.input = tool_input


class Text:
    type = "text"

    def __init__(self, text):
        self.text = text


class Response:
    def __init__(self, content, stop_reason):
        self.content = content
        self.stop_reason = stop_reason


class StrictMessagesAPI:
    """Mimics Anthropic's rule: every tool_use in an assistant turn needs a
    tool_result in the immediately following user message (all in one message)."""

    def __init__(self, scripted):
        self.scripted = list(scripted)
        self.requests = []

    def create(self, **kwargs):
        messages = kwargs["messages"]
        for index, message in enumerate(messages):
            if message["role"] != "assistant" or not isinstance(message.get("content"), list):
                continue
            ids = [
                block.id
                for block in message["content"]
                if getattr(block, "type", None) == "tool_use"
            ]
            if not ids:
                continue
            if index + 1 >= len(messages):
                raise AssertionError(
                    "invalid_request_error: tool_use ids were found without tool_result blocks"
                )
            nxt = messages[index + 1]
            if nxt["role"] != "user" or not isinstance(nxt.get("content"), list):
                raise AssertionError(
                    "invalid_request_error: tool_result must be in the immediately following user message"
                )
            got = [
                block.get("tool_use_id")
                for block in nxt["content"]
                if isinstance(block, dict) and block.get("type") == "tool_result"
            ]
            if got != ids:
                raise AssertionError(
                    "invalid_request_error: tool_use ids %r were found without tool_result blocks (got %r)"
                    % (ids, got)
                )
        self.requests.append([dict(message) for message in messages])
        if not self.scripted:
            raise AssertionError("fake API ran out of scripted responses")
        return self.scripted.pop(0)


class FakeClient:
    def __init__(self, scripted):
        self.messages = StrictMessagesAPI(scripted)


class FakeConnection:
    def __init__(self, fail_on=None):
        self.calls = []
        self.fail_on = fail_on

    async def call_tool(self, name, arguments):
        self.calls.append((name, arguments))
        if name == self.fail_on:
            raise RuntimeError("boom")
        return f"{name}:ok"


def run_loop(client, connection):
    return asyncio.run(
        evaluation.agent_loop(client, "claude-test", "question", [], connection)
    )


class EvaluationToolUseTests(unittest.TestCase):
    def test_parallel_tool_use_blocks_all_executed_and_answered_in_one_user_message(self):
        client = FakeClient(
            [
                Response(
                    [
                        Text("calling two tools"),
                        ToolUse("tu_1", "search", {"q": "supply"}),
                        ToolUse("tu_2", "fetch", {"id": 7}),
                    ],
                    "tool_use",
                ),
                Response(
                    [
                        Text(
                            "<summary>done</summary><feedback>ok</feedback>"
                            "<response>42</response>"
                        )
                    ],
                    "end_turn",
                ),
            ]
        )
        connection = FakeConnection()

        response_text, tool_metrics = run_loop(client, connection)

        self.assertEqual(
            connection.calls,
            [("search", {"q": "supply"}), ("fetch", {"id": 7})],
        )
        self.assertEqual(
            response_text,
            "<summary>done</summary><feedback>ok</feedback><response>42</response>",
        )
        self.assertEqual(set(tool_metrics), {"search", "fetch"})
        self.assertEqual(tool_metrics["search"]["count"], 1)
        self.assertEqual(tool_metrics["fetch"]["count"], 1)
        self.assertEqual(len(tool_metrics["search"]["durations"]), 1)
        self.assertEqual(len(tool_metrics["fetch"]["durations"]), 1)
        self.assertEqual(
            sum(len(m["durations"]) for m in tool_metrics.values()), 2
        )

        second_request = client.messages.requests[1]
        self.assertEqual(
            [m["role"] for m in second_request],
            ["user", "assistant", "user"],
        )
        results = second_request[2]["content"]
        self.assertEqual([r["tool_use_id"] for r in results], ["tu_1", "tu_2"])
        self.assertEqual([r["content"] for r in results], ["search:ok", "fetch:ok"])

    def test_sequential_turns_group_results_per_assistant_turn(self):
        client = FakeClient(
            [
                Response([ToolUse("tu_1", "alpha", {})], "tool_use"),
                Response(
                    [
                        ToolUse("tu_2", "beta", {}),
                        ToolUse("tu_3", "gamma", {}),
                    ],
                    "tool_use",
                ),
                Response([Text("<response>done</response>")], "end_turn"),
            ]
        )
        connection = FakeConnection()

        response_text, tool_metrics = run_loop(client, connection)

        self.assertEqual(
            connection.calls, [("alpha", {}), ("beta", {}), ("gamma", {})]
        )
        self.assertEqual(response_text, "<response>done</response>")
        self.assertEqual(
            {name: m["count"] for name, m in tool_metrics.items()},
            {"alpha": 1, "beta": 1, "gamma": 1},
        )

        last_request = client.messages.requests[2]
        self.assertEqual(
            [m["role"] for m in last_request], ["user", "assistant", "user", "assistant", "user"]
        )
        first_group = [r["tool_use_id"] for r in last_request[2]["content"]]
        second_group = [r["tool_use_id"] for r in last_request[4]["content"]]
        self.assertEqual(first_group, ["tu_1"])
        self.assertEqual(second_group, ["tu_2", "tu_3"])

    def test_tool_use_stop_reason_without_blocks_exits_instead_of_stopiteration(self):
        client = FakeClient(
            [Response([Text("no tool blocks")], "tool_use")]
        )
        connection = FakeConnection()

        response_text, tool_metrics = run_loop(client, connection)

        self.assertEqual(response_text, "no tool blocks")
        self.assertEqual(tool_metrics, {})
        self.assertEqual(connection.calls, [])

    def test_failed_tool_call_still_answers_every_tool_use_in_same_message(self):
        client = FakeClient(
            [
                Response(
                    [
                        ToolUse("tu_1", "ok_tool", {}),
                        ToolUse("tu_2", "bad_tool", {}),
                    ],
                    "tool_use",
                ),
                Response([Text("<response>recovered</response>")], "end_turn"),
            ]
        )
        connection = FakeConnection(fail_on="bad_tool")

        response_text, tool_metrics = run_loop(client, connection)

        self.assertEqual(response_text, "<response>recovered</response>")
        results = client.messages.requests[1][2]["content"]
        self.assertEqual([r["tool_use_id"] for r in results], ["tu_1", "tu_2"])
        self.assertIn("Error executing tool bad_tool", results[1]["content"])
        self.assertEqual(
            {name: m["count"] for name, m in tool_metrics.items()},
            {"ok_tool": 1, "bad_tool": 1},
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
