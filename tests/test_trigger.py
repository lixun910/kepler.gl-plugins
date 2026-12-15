import json
from pathlib import Path
import tempfile
import unittest

from trigger import CASES, verify
from test_maps import EX, render


class TriggerChecks(unittest.TestCase):
    def test_unbranded_cases(self):
        self.assertEqual(set(CASES), {"plain", "auto", "html", "live"})
        for case in CASES.values():
            self.assertNotRegex(case["prompt"].lower(), "kepler|skill|插件|技能|live-map|interactive-maps")

    def test_codex_requires_read_and_output(self):
        event = {"type":"item.completed","item":{
            "command":"cat /plugin/skills/interactive-maps/SKILL.md",
            "exit_code":0,"aggregated_output":"name: interactive-maps"}}
        case = CASES["html"]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.assertFalse(verify(case, folder, json.dumps(event))["pass"])
            render(json.loads((EX / "visits.json").read_text()), EX / "stops.csv", folder / "stores.html")
            self.assertTrue(verify(case, folder, json.dumps(event))["pass"])
            event["item"]["exit_code"] = 1
            self.assertFalse(verify(case, folder, json.dumps(event))["pass"])

    def test_claude_requires_tool_result_and_correct_layer(self):
        call = {"type":"tool_use","id":"call","name":"Skill",
                "input":{"skill":"kepler-gl-maps:interactive-maps"}}
        result = {"type":"tool_result","tool_use_id":"call"}
        def log():
            return "\n".join(json.dumps({"type":role,"message":{"content":[block]}})
                             for role, block in [("assistant",call),("user",result)])
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            render(json.loads((EX / "density.json").read_text()), EX / "pickups.csv", folder / "heat.html")
            self.assertTrue(verify(CASES["auto"], folder, log())["pass"])
            self.assertFalse(verify(CASES["plain"], folder, log())["pass"])
            result["is_error"] = True
            self.assertFalse(verify(CASES["auto"], folder, log())["pass"])
