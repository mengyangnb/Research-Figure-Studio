"""Small, offline integration checks. Never use a real model account."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/"studio"),str(Path(__file__).resolve().parents[1])]
import codex_bridge as cli
import install
import live

class Platforms(unittest.TestCase):
    def test_windows_launcher(self):
        with TemporaryDirectory() as tmp:
            dst=Path(tmp)/"研究 & figures"/"Start.cmd"
            live.bundle([["demo","{}"]],"__STUDIO_PAYLOAD__",dst)
            self.assertIn(b'"%~dpn0.py"\r\n',dst.read_bytes())
            self.assertIn("ClaudeBridge",dst.with_suffix(".py").read_text(encoding="utf-8"))

    def test_install(self):
        with TemporaryDirectory() as tmp:
            with patch.object(Path,"home",return_value=Path(tmp)):
                for agent in ["claude-code","workbuddy"]:
                    target=install.destination(agent)
                    install.install(target)
                    self.assertTrue((target/"SKILL.md").exists())

    def test_claude(self):
        req={"job":"b"*32,"prompt":"填蓝色","items":[{"key":"s1","kind":"rect"}]}
        result={"summary":"蓝","edits":[{"target":"s1","op":"fill","value":"#3377AA"}]}
        with patch.object(cli,"locate",return_value="claude"),patch.object(cli.subprocess,"run") as auth,patch.object(cli.subprocess,"Popen") as launch:
            agent=cli.ClaudeBridge()
            auth.return_value.returncode=0
            auth.return_value.stdout=b'{"authMethod":"api_key"}'
            self.assertFalse(agent.status()["ready"])
            auth.return_value.stdout=b'{"authMethod":"claude.ai","loggedIn":true}'
            def send():
                launch.return_value.communicate.return_value=(json.dumps({"subtype":"success","structured_output":result}).encode(),b"")
                launch.return_value.returncode=0
                return agent.run(req)
            self.assertEqual(send(),result)
            args=launch.call_args.args[0]
            self.assertEqual(args[args.index("--tools")+1],"")
            self.assertNotIn(req["prompt"],args)
            result["edits"][0]["target"]="r1"
            with self.assertRaises(cli.RequestError):send()
