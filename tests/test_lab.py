import json
import unittest
from threading import Thread
from urllib.request import urlopen,Request
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
from lab import evaluate, Handler
import lab_model

class LabTests(unittest.TestCase):
    def test_numeric_reference(self):
        lab_model.verify()
    def test_default_and_validation(self):
        r=evaluate({})
        json.dumps(r,allow_nan=False)
        self.assertTrue(r["metrics"])
        for s in r["plot"]["series"]:
            self.assertEqual(len(s["x"]),len(s["y"]))
            self.assertTrue(s["x"])
        with self.assertRaises(ValueError):evaluate({"unknown":1})
        for name,spec in lab_model.PARAMS.items():
            if "min" in spec:
                with self.assertRaises(ValueError):evaluate({name:spec["max"]+1})
    def test_http(self):
        server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        t=Thread(target=server.serve_forever,daemon=True);t.start()
        base=f"http://127.0.0.1:{server.server_port}"
        try:
            with urlopen(base+"/",timeout=10) as r:self.assertIn(b"Run model",r.read())
            with urlopen(base+"/api/config",timeout=10) as r:self.assertEqual(json.load(r)["title"],lab_model.TITLE)
            req=Request(base+"/api/run",data=b"{}",headers={"Content-Type":"application/json"})
            with urlopen(req,timeout=180) as r:self.assertIn("metrics",json.load(r))
            with self.assertRaises(HTTPError) as cm:urlopen(Request(base+"/api/run",data=b'{"bad":1}'))
            self.assertEqual(cm.exception.code,400)
        finally:server.shutdown();server.server_close();t.join()

if __name__=="__main__":unittest.main()
