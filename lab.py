"""Local web laboratory. No external services, uploads, or hardware control."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import argparse
import math
import lab_model as model

def evaluate(values):
    if not isinstance(values, dict) or set(values)-set(model.PARAMS):
        raise ValueError("Unknown input fields")
    result={}
    for name,spec in model.PARAMS.items():
        v=values.get(name,spec["default"])
        if spec.get("choices"):
            if v not in spec["choices"]: raise ValueError(f"{name}: invalid choice")
        else:
            if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not spec["min"]<=v<=spec["max"]:
                raise ValueError(f"{name}: outside allowed range")
            if spec.get("integer"):
                if int(v)!=v:raise ValueError(f"{name}: must be an integer")
                v=int(v)
        result[name]=v
    output=model.run(**result)
    payload={"inputs":result,**output}
    json.dumps(payload,allow_nan=False)
    return payload

class Handler(BaseHTTPRequestHandler):
    def send(self,status,data,mime):
        self.send_response(status);self.send_header("Content-Type",mime);self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(data)
    def get_json(self,obj,status=200):
        self.send(status,json.dumps(obj,allow_nan=False).encode(),"application/json")
    def do_GET(self):
        if self.path=="/":self.send(200,Path(__file__).with_name("lab.html").read_bytes(),"text/html; charset=utf-8")
        elif self.path=="/api/config":self.get_json({"title":model.TITLE,"description":model.DESCRIPTION,"params":model.PARAMS})
        else:self.get_json({"error":"Not found"},404)
    def do_POST(self):
        if self.path!="/api/run":return self.get_json({"error":"Not found"},404)
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=8192:raise ValueError("Expected bounded JSON request")
            self.get_json(evaluate(json.loads(self.rfile.read(n))))
        except (ValueError,TypeError,ArithmeticError,ImportError) as e:
            self.get_json({"error":str(e)},400)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=model.TITLE)
    p.add_argument("--port",type=int,default=8000);args=p.parse_args()
    with ThreadingHTTPServer(("127.0.0.1",args.port),Handler) as server:
        print(f"Open http://127.0.0.1:{server.server_port}",flush=True)
        server.serve_forever()
