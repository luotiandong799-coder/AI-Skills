#!/usr/bin/env python3
"""Regression tests for session-context-audit zstd multi-frame decoding.

Fixture: a valid zstd frame whose compressed bytes happen to contain the
4-byte zstd magic (28 b5 2f fd) at offset 76, while the decompressed payload is
a normal session.v4 JSONL event (1853 bytes, of which 1736 are tool-result text
bytes). A byte-scanning frame splitter cuts this frame in half, silently
dropping the event's 1736 result bytes.
"""
import base64
import glob
import json
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
AUDIT = HERE / "audit.mjs"
ZSTD_MAGIC = bytes.fromhex("28b52ffd")
# Pinned compressed frame used by the regression; base64 decoded below.
SPECIAL_FRAME_B64 = (
    "KLUv/WA9Bi0tAGpyUBYe4CaYNxxXJzXXnG0clJp01hkCksso8BGDGeYjhPACYQFaAVkBEblUZLq1H/TxFzqC8yayPS+ZDF+crBcXUyi1L/2KGoHfDpxwMN1m7OBamdnlK7a5VXSNulNC1h7Xkas6Lw2lwT5DaYgOh1k+IpcW2YPIxspb0PzO+NBZ5o4pt5FTjuOw8AO2Yf5K9utndvn+Ctn7dL6A/VOrKemWoAH9/mysJs5d8XYPK8XT0SPMLc+Vz3FGI8XADWjKk8cDQ+AIkJRFo2jaO0LXzqBJ6BC/CFi1uImWzUhEIODKyKl64Y4aRk+YQlRBmHPjvVCePdPVhT6NlP2zlgUpezt0hEIai5JoqKfiPsixuqyjVTEH1ta3r8Nk21u97n76XBFu//MvK9JD7HN+y9AqBfXweNlJSAWE8oJ10FWpRCPCcVuBgL8SECDA6RWn63Rtz/teZ4EBAYITP1VBAMGRCgQIVEyWz1QQ4GgWxzkMw2iY5hAgWOcXFwQQ4HJ+r4dCrmtcIECw2jwuMBCfdGVik83zxy+t48QI4RbxsKxMDDFHykjPpKZngySSAouS1OACflg1lz5xL4Ryt1g4A38w/0RIkkyppMMm90rj0UcHBLIMZ1cVBshGejuNJtsIuwv5fWEhLrqz3aBVg+2i2KGYTs7X49LzaUwPd8KgmHsWqX7xnoqpyEmSaLxHrVCOH8T62lQ4MB7auQmWnDbwRYAhgaQQmMipW/tG/EIRnfCEYqDtzEngWOIMWti326rs05pZrXCuSTwzdWqhh3pYMQ2MD2kvLzIJHgdURGItcwc05LGm1XTTURpJxY2WQcfiw5txZPZQigLzCSZ4E7XWAjGsKjwfNH7U81i6+o4/5jBIdcUJr4/wmLQSQavdXFGMAiWYKo+g4TPe+8uPaDrJQA0ObrIN2sd5fVQmCtHDkDHallFPCYW4DoYx2ezUEp68Wwzr0YMcfTbLmtYTXCh4YzzSixk2RMcBjMtb3gOaLixV8mw7xif5OibD5HZ6z8LKOyGsEpndZGa+ak6VGJclvrH6EIdAw/aImOLxmhme+fT1F//XnIqewSJyLroKIQ4IsWDNLG9RpaS/WyrkhhgXEam72iQeLsYJTAGDWYGc6TJBXCa2p2dRiFrMDnn7BuHU6a7Z5LSsCtvPFSXR34OVrAHHa9VaIZYCF67+m86mrmnXsEE1gdZsFlIcwVz//kGtWZ00dNV9Rl+gSIUK7ZWGJc1A6yYGsnGJYJSc8EDkE9XBs+eAPYzCmC8x19ONXXKhLxudhrx4OHVVf1f0qJUnU5k1aRGbs73i3UYt3FuuwtQPGbkpV0RN7l/fQ6Vv72yrzi3madFd8vvplR87aHDDLq97V7OD9+7p6GEQTaiT3cYCg8nguQkZinSNHfEfpWcfuPVOhbDmx3lyozQul959X0ml54h7GuyGrahXmj7cgsSRAA4cOFDggGDAgG+sPjTwkr+pqel6ipOvrXqbpod2S4fjhsqf7GikdJMyVxXz+UX14PwpDyQ8tqY4kIj82lzi8EEmg5O3kFzDIWHZFFjAQBmTym7M73pzYk0JMXexGFQEqQRS1sK1tMvJI8qKM+lGZt2BtrPs6wthONUcAp+6guJGOMaOVVAzMCw90ilezwCT6nw+M197DGkj5hyn3X7jxGWrzC/4fCC6GEFHrgyg/U1vQebaqopziMRHHHUt/BZcz9hv7OtlK0c3RoWzfNcwU1zbbmty81DoCDJjZDM2eeid74GqNYks6kTAJVxO+dYp2e05OLly7G8nli/79SSjesDsca70mxcv+YfqhcwX0yBt61zl4o5XVu5EvEfL+zLzxMbGCdBpMMMvF4YWLnCadSGCfWMBHudCEpX+UCe8ubNzQI79EwqxoWXw3Vks3Lw4ukRN3YfoDV3z2AcEAKoAU1yshcXEVjED"
)


def find_node():
    candidates = [os.environ.get("NODE_BIN"), shutil.which("node")]
    candidates += sorted(glob.glob("/opt/nodejs/*/bin/node"), reverse=True)
    for cand in candidates:
        if cand and pathlib.Path(cand).exists():
            return cand
    raise RuntimeError("node executable not found")


def run_node(node, args, **kwargs):
    return subprocess.run([node, *args], capture_output=True, text=True, **kwargs)


def make_frames(node, raw_chunks):
    js = (
        "const fs=require('node:fs'),z=require('node:zlib');"
        "const lines=JSON.parse(fs.readFileSync(0,'utf8'));"
        "process.stdout.write(JSON.stringify(lines.map(s=>z.zstdCompressSync(Buffer.from(s)).toString('base64'))));"
    )
    res = run_node(node, ["-e", js], input=json.dumps(raw_chunks))
    if res.returncode != 0:
        raise RuntimeError(res.stderr)
    return [base64.b64decode(x) for x in json.loads(res.stdout)]


def audit_json(node, dsh_home):
    env = dict(os.environ, DSH_HOME=str(dsh_home))
    res = run_node(node, [str(AUDIT), "--json"], env=env)
    return res, json.loads(res.stdout) if res.returncode == 0 and res.stdout.strip() else None


class AuditFrameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.node = find_node()
        cls.special = base64.b64decode(SPECIAL_FRAME_B64)
        cls.header = json.dumps({
            "type": "session", "id": "s-fixture", "agentPreset": "test",
            "cwd": "/tmp", "createdAt": 1767000000000,
        }) + "\n"

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = pathlib.Path(self.tmp.name)
        self.sess = self.home / "sessions" / "s-fixture" / "session.v4.jsonl.zstd"
        self.sess.parent.mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def test_fixture_frame_really_contains_inner_magic(self):
        self.assertEqual(self.special.find(ZSTD_MAGIC, 4), 76)
        self.assertEqual(self.special[:4], ZSTD_MAGIC)

    def test_embedded_magic_frame_result_bytes_are_kept(self):
        call = json.dumps({
            "type": "tool/call", "time": 1767000000100,
            "data": {"name": "read_file", "callId": "c1", "arguments": "{}"},
        }) + "\n"
        frames = make_frames(self.node, [self.header, call])
        frames.append(self.special)
        self.sess.write_bytes(b"".join(frames))

        res, data = audit_json(self.node, self.home)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(data["sessionId"], "s-fixture")
        self.assertEqual(data["toolCalls"], 1)
        total_results = sum(t.get("results", 0) for t in data["tools"])
        self.assertEqual(total_results, 1736)

    def test_frame_boundary_inside_json_line_is_rejoined(self):
        msg = json.dumps({
            "type": "assistant/message", "time": 1767000000200,
            "data": {"message": {"content": [
                {"type": "reasoning", "text": "think"},
                {"type": "text", "text": "answer"},
            ]}},
        }) + "\n"
        chunks = [self.header + msg[:24], msg[24:]]
        self.sess.write_bytes(b"".join(make_frames(self.node, chunks)))

        res, data = audit_json(self.node, self.home)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(data["msgs"]["assistant"], 1)
        self.assertEqual(data["chars"]["reasoning"], 5)
        self.assertEqual(data["chars"]["answer"], 6)

    def test_truncated_tail_keeps_complete_frames(self):
        call = json.dumps({
            "type": "tool/call", "time": 1767000000300,
            "data": {"name": "grep", "callId": "c9", "arguments": "{}"},
        }) + "\n"
        frames = make_frames(self.node, [self.header, call])
        blob = b"".join(frames) + self.special[:60]
        self.sess.write_bytes(blob)

        res, data = audit_json(self.node, self.home)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(data["sessionId"], "s-fixture")
        self.assertEqual(data["toolCalls"], 1)
        self.assertIn("grep", [t.get("name") for t in data["tools"]])


if __name__ == "__main__":
    unittest.main(verbosity=2)
