# -*- coding: utf-8 -*-
import http.server, urllib.request, urllib.error, json, time

TARGET = "https://api.wiselink.cc/v1"
API_KEY = "sk-qrcKlJJn2jFAg7g9LjjywDkklF7WnTgZhz9ezF5ErGR0lRBd"
LISTEN_PORT = 18888

class ProxyHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print(f"[{time.strftime('%H:%M:%S')}] {args[0]}", flush=True)

    def do_GET(self):
        url = TARGET + self.path
        req = urllib.request.Request(url)
        req.add_header("Authorization", f"Bearer {API_KEY}")
        for h in ["Accept", "Content-Type"]:
            if h in self.headers:
                req.add_header(h, self.headers[h])
        try:
            resp = urllib.request.urlopen(req, timeout=30)
            body = resp.read()
            self.send_response(resp.status)
            for k, v in resp.getheaders():
                if k.lower() not in ["transfer-encoding", "connection"]:
                    self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)
        except urllib.error.HTTPError as e:
            self.send_response(e.code)
            self.end_headers()
            self.wfile.write(e.read())
        except Exception as e:
            self.send_response(502)
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode())

    def do_POST(self):
        cl = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(cl)
        try:
            req_data = json.loads(body)
        except:
            self.send_error(400, "Invalid JSON")
            return

        is_responses = "/responses" in self.path
        
        if is_responses:
            url = TARGET + "/chat/completions"
            chat = {"model": req_data.get("model", "deepseek-v4-pro"), "messages": []}
            for k in ["max_output_tokens", "max_tokens", "temperature", "top_p", "stream", "stop"]:
                if k in req_data:
                    target_k = "max_tokens" if k == "max_output_tokens" else k
                    chat[target_k] = req_data[k]
            inp = req_data.get("input", "")
            if isinstance(inp, str):
                chat["messages"].append({"role": "user", "content": inp})
            elif isinstance(inp, list):
                for item in inp:
                    if isinstance(item, dict):
                        chat["messages"].append({"role": item.get("role", "user"), "content": item.get("content", "")})
            if req_data.get("instructions"):
                chat["messages"].insert(0, {"role": "system", "content": req_data["instructions"]})
            if req_data.get("tools"):
                chat["tools"] = req_data["tools"]
            stream = req_data.get("stream", False)
            print(f"  -> Chat: {chat['model']} stream={stream}", flush=True)
        else:
            url = TARGET + self.path
            chat = req_data

        req = urllib.request.Request(url, data=json.dumps(chat).encode())
        req.add_header("Content-Type", "application/json")
        req.add_header("Authorization", f"Bearer {API_KEY}")
        
        try:
            resp = urllib.request.urlopen(req, timeout=120)
            resp_body = resp.read()
            if is_responses:
                try:
                    cr = json.loads(resp_body)
                    result = {
                        "id": cr.get("id", ""), "object": "response",
                        "created_at": cr.get("created", 0), "status": "completed",
                        "model": cr.get("model", ""), "output": [],
                        "usage": {
                            "input_tokens": cr.get("usage", {}).get("prompt_tokens", 0),
                            "output_tokens": cr.get("usage", {}).get("completion_tokens", 0),
                            "total_tokens": cr.get("usage", {}).get("total_tokens", 0),
                        }
                    }
                    for choice in cr.get("choices", []):
                        msg = choice.get("message", {})
                        parts = []
                        if msg.get("reasoning_content"):
                            parts.append({"type": "reasoning", "text": msg["reasoning_content"]})
                        parts.append({"type": "output_text", "text": msg.get("content", "")})
                        result["output"].append({"type": "message", "role": "assistant", "content": parts})
                    resp_body = json.dumps(result, ensure_ascii=False).encode()
                except Exception as ex:
                    print(f"  translate err: {ex}", flush=True)
            self.send_response(resp.status)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(resp_body)
            print(f"  <- {resp.status}", flush=True)
        except urllib.error.HTTPError as e:
            err = e.read()
            self.send_response(e.code)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(err)
            print(f"  <- HTTP {e.code}", flush=True)
        except Exception as e:
            self.send_response(502)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode())
            print(f"  <- Error: {e}", flush=True)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.end_headers()

if __name__ == "__main__":
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", LISTEN_PORT), ProxyHandler)
    print(f"Proxy: http://127.0.0.1:{LISTEN_PORT} -> {TARGET}", flush=True)
    srv.serve_forever()
