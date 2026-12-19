"""Offline tests for the editor boundary. No installed account or API is used."""
import http.client
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"studio"))
import codex_bridge as cli
from live_runtime import LocalStudio
from live import bundle
from paper import manuscript, add_layout, alternate

def request():
    return {"job":"a"*32,"prompt":"微调第一行","families":["Times New Roman"],
        "items":[{"key":"s1","kind":"rect","x":11,"y":14,"fill":"#313444"},
                 {"key":"c1","kind":"label","parent":"s1","label":"Mean *z*_{i}","size":9},
                 {"key":"r1","kind":"rect","place":"left","fill":"#33BBCC"}]}

def patch(target="c1",op="sizeDelta",value="1"):
    return {"summary":"放大 1 pt","edits":[dict(target=target,op=op,value=value)]}

class BridgeTests(unittest.TestCase):
    def test_request_only_contains_figure_properties(self):
        raw=request()
        raw.update(manuscript="private",filename="private",script="private")
        raw["items"][0].update(file="private",uri="private",source="private")
        safe=cli.clean_request(raw)
        self.assertEqual(set(safe),{"items","prompt","families"})
        self.assertNotIn("private",cli.make_prompt(safe))

    def test_bad_context(self):
        for items in ([],[{"key":"r1"}],[{"key":"s1"},{"key":"s1"}],[{"key":"s1","x":float("nan")}],
                      [{"key":"s1","label":"a"*500}],[{"key":"s1","x":True}]):
            with self.assertRaises(cli.RequestError):cli.clean_request(dict(request(),items=items))

    def test_validated_typed_operations(self):
        data=cli.clean_request(request())
        for v in [patch(),patch("s1","matchFill","r1"),patch("s1","stroke","none"),patch("all","layout","grid"),
                  patch("labels","font","Times New Roman"),patch("c1","text","*z*_{j}")]:
            self.assertEqual(cli.checked_reply(v,data),v)

    def test_untrusted_reply_never_writes_outside_selection(self):
        data=cli.clean_request(request())
        for v in [patch("r1","fill","#FFFFFF"),patch("s2","bold","false"),patch("c1","size","0"),
                  patch("s1","fill","red"),patch("s1","width","NaN"),patch("s1","run","command"),
                  patch("c1","font","unknown"),patch("s1","route","diagonal"),patch("s1","scale","4")]:
            with self.assertRaises(cli.RequestError):cli.checked_reply(v,data)

    def test_no_api_key_environment_or_key_login(self):
        with mock.patch.dict(os.environ,{"OPENAI_API_KEY":"private","CODEX_API_KEY":"private","OTHER_SECRET":"private"}):
            self.assertNotIn("private",cli.safe_env().values())
        with mock.patch.object(cli,"locate",return_value="/test/codex"),mock.patch.object(cli.subprocess,"run") as run:
            run.return_value=subprocess.CompletedProcess(["codex"],0,b"",b"Logged in using an API key")
            self.assertFalse(cli.CodexBridge().status()["ready"])
            run.return_value=subprocess.CompletedProcess(["codex"],0,b"Logged in using ChatGPT",b"")
            self.assertTrue(cli.CodexBridge().status()["ready"])

    def test_cli_uses_isolated_request_and_complete_turn(self):
        state=cli.CodexBridge()
        state.path="/test/codex"
        msg={"type":"item.completed","item":{"type":"agent_message","text":json.dumps(patch())}}
        with mock.patch.object(state,"status",return_value={"ready":True}),mock.patch.object(cli.subprocess,"Popen") as launch:
            proc=launch.return_value;proc.returncode=0
            proc.communicate.return_value=(json.dumps(msg).encode(),b"")
            with self.assertRaises(cli.RequestError):state.run(request())
            self.assertIsNone(state.job)
            proc.communicate.return_value=((json.dumps(msg)+'\n{"type":"turn.completed"}\n').encode(),b"")
            self.assertEqual(state.run(request()),patch())
            argv=launch.call_args.args[0]
            self.assertEqual(argv[:2],["/test/codex","exec"])
            for flag in ["--ephemeral","--ignore-user-config","read-only","--no-subagents","--output-schema","--json"]:
                self.assertIn(flag,argv)
            self.assertNotIn(request()["prompt"],argv)
            self.assertFalse(Path(launch.call_args.kwargs["cwd"]).exists())
            self.assertIsNone(state.job)

    def test_cancel_by_job_id(self):
        bridge=cli.CodexBridge()
        bridge.job={"id":"a","proc":None,"stop":False}
        self.assertFalse(bridge.cancel("other"))
        self.assertFalse(bridge.job["stop"])
        self.assertTrue(bridge.cancel("a"))
        self.assertTrue(bridge.job["stop"])

class LocalSessionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bridge=mock.Mock()
        cls.bridge.status.return_value={"ready":False,"note":"test"}
        cls.bridge.run.return_value=patch()
        cls.server=LocalStudio([("alpha",b"<html>Ok</html>")],bridge=cls.bridge)
        cls.t=threading.Thread(target=cls.server.serve_forever,kwargs={"poll_interval":.02},daemon=True)
        cls.t.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.t.join(2)

    def fetch(self,method,path,extra=None,data=b"{}",with_secret=True):
        srv=self.server
        headers={"Content-Type":"application/json","Origin":srv.origin,"X-Figure-Session":srv.secret}
        headers.update(extra or {})
        conn=http.client.HTTPConnection(srv.address,timeout=4)
        try:
            conn.request(method,(srv.base if with_secret else "/")+path,data if method=="POST" else None,headers)
            r=conn.getresponse()
            return r.status,r.read(),r.headers
        finally:conn.close()

    def test_only_local_named_document(self):
        self.assertEqual(self.server.server_address[0],"127.0.0.1")
        status,body,h=self.fetch("GET","1")
        self.assertEqual((status,body),(200,b"<html>Ok</html>"))
        self.assertIn("frame-ancestors 'none'",h["Content-Security-Policy"])
        self.assertEqual(h["Cache-Control"],"no-store")
        self.assertEqual(self.fetch("GET","1",with_secret=False)[0],404)
        self.assertEqual(self.fetch("GET","2")[0],404)

    def test_foreign_origins_mismatched_session_and_host(self):
        self.bridge.run.reset_mock()
        for extra in [{"Host":"localhost"},{"Origin":"null"},{"Origin":"https://example.invalid"},
                      {"X-Figure-Session":"unrelated"},{"Sec-Fetch-Site":"cross-site"},{"Content-Type":"text/plain"}]:
            self.assertEqual(self.fetch("POST","edit",extra)[0],403)
        self.bridge.run.assert_not_called()

    def test_status_size_limits_and_bridge_result(self):
        status,data,_=self.fetch("POST","status")
        self.assertEqual((status,json.loads(data)["projects"]),(200,["alpha"]))
        self.assertEqual(self.fetch("POST","edit",data=b"[]")[0],400)
        self.assertEqual(self.fetch("POST","edit",data=b"a"*98500)[0],413)
        self.assertEqual(json.loads(self.fetch("POST","edit",data=json.dumps(request()).encode())[1]),patch())

class ProjectTests(unittest.TestCase):
    def test_signed_geometry_profile_preserves_topology(self):
        doc=json.loads((ROOT/"assets/selection.scene.json").read_text())
        profile={"width":200,"height":130,"overrides":{"input":{"x":28},"to_output":{"a":"pool.s"}}}
        add_layout(doc,profile)
        small=alternate(doc)
        self.assertEqual(small["width"],200)
        self.assertEqual(alternate(small,0),doc)
        for fields in ({"pool":{"fill":"red"}},{"row2":{"a":"pool.e"}},{"foreign":{"x":1}}):
            with self.assertRaises(ValueError):add_layout(doc,dict(profile,overrides=fields))

    def test_excerpt_and_unlocated_anchors(self):
        doc={"nodes":[{"id":"t","kind":"label","text":"LSTM"}]}
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"paper.tex"
            p.write_text("% LSTM excluded\nOnly LSTM here.\n"+"x"*2000,encoding="utf8")
            a=manuscript(doc,p)
            self.assertEqual(a["checks"][0]["location"],"第 2 行")
            self.assertNotIn("x"*100,json.dumps(a))
            rule={"name":"Missing","ids":["t"],"require":["Q"],"evidence":"missing phrase"}
            self.assertEqual(manuscript(doc,p,[rule])["checks"][0]["excerpt"],"")
            with self.assertRaises(ValueError):manuscript(doc,p,[dict(rule,ids=["z"])])

    def test_portable_launcher_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)/"demo.command"
            with mock.patch("builtins.print"):bundle([["demo","{}"]],"__STUDIO_PAYLOAD__",target)
            self.assertTrue(os.access(target,os.X_OK))
            self.assertIn("python3 -I",target.read_text())
            with self.assertRaises(FileExistsError):bundle([],"",target)

if __name__=="__main__":unittest.main()
