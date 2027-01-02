#!/usr/bin/env python3
"""Fake OpenRouter for tests, or with --plain a local server like Ollama. It also has the APIs of Anthropic
and of OpenAI. Standard library only,
listens on 127.0.0.1.

    server.py [--plain | --openai] [--port N] [--scenario NAME] [--script replies.json] [--log bodies.jsonl]

The port is printed on the first line (0, the default, picks a free one).
Without --scenario or --script, the scenario is the last user message.
"""
import argparse
import http.server
import itertools
import json
import select
import sys
import threading
import time

ARGS = None
SCRIPT = None
SERVED = itertools.count()
SEEN = {}
LOCK = threading.Lock()


def delta(d, finish=None):
    return {"choices": [{"index": 0, "delta": d, "finish_reason": finish}], "error": None}


USAGE = {"choices": [], "usage": {"prompt_tokens": 11, "completion_tokens": 7, "total_tokens": 18, "cost": 0.000123}}


def call(index, id=None, name=None, args=""):
    item = {"index": index, "function": {"arguments": args}}
    if id:
        item.update(id=id, type="function")
        item["function"]["name"] = name
    return delta({"content": None, "tool_calls": [item]})


def first_time(name):
    with LOCK:
        SEEN[name] = SEEN.get(name, 0) + 1
        return SEEN[name] == 1


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *_):
        pass

    def note(self, text):
        print(text, file=sys.stderr, flush=True)

    def send_json(self, status, body, headers=()):
        data = json.dumps(body).encode()
        self.send_response(status)
        for k, v in headers:
            self.send_header(k, v)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def error(self, status, message, headers=()):
        self.send_json(status, {"error": {"code": status, "message": message}}, headers)

    def stream(self):
        self.send_response(200)
        self.send_header("content-type", "text/event-stream")
        self.send_header("transfer-encoding", "chunked")
        self.end_headers()

    def raw(self, text):
        b = text.encode()
        self.wfile.write(b"%x\r\n" % len(b) + b + b"\r\n")
        self.wfile.flush()

    def event(self, obj, pause=0.0):
        time.sleep(pause)
        self.raw("data: " + json.dumps(obj, ensure_ascii=False) + "\n\n")

    def end(self):
        usage = json.loads(json.dumps(USAGE))
        if ARGS.plain:
            del usage["usage"]["cost"]
        self.event(usage)
        self.raw("data: [DONE]\n\n")
        self.wfile.write(b"0\r\n\r\n")

    def wait_for_close(self, what):
        """Hold the request until the client gives up, and say when it does."""
        start = time.time()
        while time.time() - start < 300:
            if select.select([self.connection], [], [], 0.05)[0] and not self.connection.recv(4096):
                break
        self.note("closed %s at %.3f" % (what, time.time()))
        self.close_connection = True

    def do_GET(self):
        if self.path.startswith("/v1/models?limit="):
            self.note("get %s x-api-key: %s, authorization: %s" % (self.path, self.headers.get("x-api-key", "none"), self.headers.get("authorization", "none")))
            levels = {"supported": True, **{e: {"supported": True} for e in ("low", "medium", "high", "max")}}
            return self.send_json(200, {"data": [{"id": "claude-opus-5-6", "type": "model", "max_input_tokens": 1000000, "capabilities": {"effort": levels}},
                                                 {"id": "claude-haiku-5-5", "type": "model", "max_input_tokens": 1000000, "capabilities": {"effort": levels}},
                                                 # A model that came out later. Whatever it says of its price is not one that is known here.
                                                 {"id": "claude-next-1", "type": "model", "max_input_tokens": 1000000, "pricing": {"prompt": "0", "completion": "0"}},
                                                 {"id": "claude-haiku-4-5", "type": "model", "max_input_tokens": 200000, "capabilities": {"effort": {"supported": False}}}]})
        if ARGS.openai:
            self.note("get %s authorization: %s" % (self.path, self.headers.get("authorization", "none")))
            return self.send_json(200, {"data": [{"id": m, "created": n} for n, m in enumerate(("whisper-1", "gpt-4o", "gpt-5.4", "gpt-image-2"))]})
        if ARGS.plain:
            self.note("get %s authorization: %s" % (self.path, self.headers.get("authorization", "none")))
            if self.path == "/v1/models":
                return self.send_json(200, {"object": "list", "data": [{"id": m, "object": "model"} for m in ("qwen3:latest", "gemma:latest", "nomic-embed-text:latest")]})
            if self.path == "/api/ps":
                return self.send_json(200, {"models": [{"name": "qwen3:latest", "model": "qwen3:latest", "context_length": 4096}]})
            return self.error(404, "no such path")
        self.note("get %s" % self.path)
        if not self.path.endswith("/models"):
            return self.error(404, "no such path")

        def model(id, tools=True, prompt="0.0000001", completion="0.0000004", **more):
            return {**more, "id": id, "name": id.title(), "context_length": 128000,
                    "supported_parameters": ["tools"] if tools else ["temperature"],
                    "pricing": {"prompt": prompt, "completion": completion}}

        self.send_json(200, {"data": [
            # What a server says is not trusted: only levels with a known name may get through.
            model("deepseek/deepseek-v4.1-flash-1214", reasoning={"supported_efforts": ["max", "low", "none", "\x1b]0;owned\x07", "\"},\"tools\":[]"], "default_effort": "\x1b[2J"}),
            model("fake/no-tools", tools=False),
            model("fake/router", prompt="-1", completion="-1"),
            model("fake/free", prompt="0", completion="0"),
        ]})

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("content-length", 0)))
        if ARGS.log:
            with LOCK, open(ARGS.log, "ab") as f:
                f.write(body.replace(b"\n", b" ") + b"\n")
        self.note("request %s headers: %s" % (self.path, ",".join(sorted(k.lower() for k in self.headers))))
        known = self.path.endswith(("/v1/messages", "/v1/responses"))
        if not known and not self.path.endswith("/chat/completions"):
            return self.error(404, "no such path")
        try:
            (self.native if known else self.answer)(json.loads(body))
        except (BrokenPipeError, ConnectionResetError):
            self.note("closed while writing at %.3f" % time.time())
            self.close_connection = True

    def native(self, request):
        """The APIs of Anthropic and OpenAI, always from the script, with thinking that has to come back."""
        n = next(SERVED)
        if n >= len(SCRIPT or []):
            return self.error(400, "script exhausted")
        reply, calls = SCRIPT[n], SCRIPT[n].get("calls") or []
        self.stream()
        if self.path.endswith("/messages"):
            usage = reply.get("usage", {"input_tokens": 1, "cache_read_input_tokens": 10})
            def block(index, start, *deltas):
                self.event({"type": "content_block_start", "index": index, "content_block": start})
                for d in deltas:
                    self.event({"type": "content_block_delta", "index": index, "delta": d})
                self.event({"type": "content_block_stop", "index": index})
            self.event({"type": "message_start", "message": {"usage": usage}})
            block(0, {"type": "thinking", "thinking": "", "signature": ""}, {"type": "signature_delta", "signature": "signed-%d" % n})
            block(1, {"type": "text", "text": ""}, {"type": "text_delta", "text": reply.get("text", "Working.")})
            if reply.get("stall"):
                return self.wait_for_close("stall")
            for i, c in enumerate(calls):
                args = json.dumps(c["args"])
                block(2 + i, {"type": "tool_use", "id": "toolu_%d_%d" % (n, i), "name": c["name"], "input": {}}, *({"type": "input_json_delta", "partial_json": p} for p in (args[:5], args[5:])))
            self.event({"type": "message_delta", "delta": {"stop_reason": "tool_use" if calls else "end_turn"}, "usage": {"output_tokens": reply.get("output", 7)}})
            self.event({"type": "message_stop"})
        else:
            def item(whole):
                self.event({"type": "response.output_item.added", "item": {"type": whole["type"]}})
                self.event({"type": "response.output_item.done", "item": whole})
            item({"id": "rs_%d" % n, "type": "reasoning", "summary": [], "encrypted_content": "signed-%d" % n})
            self.event({"type": "response.output_text.delta", "delta": reply.get("text", "Working.")})
            for i, c in enumerate(calls):
                item({"id": "fc_%d" % i, "type": "function_call", "call_id": "call_%d_%d" % (n, i), "name": c["name"], "arguments": json.dumps(c["args"])})
            self.event({"type": "response.completed", "response": {"usage": {"input_tokens": 11, "output_tokens": 7, "total_tokens": 18}}})
        self.wfile.write(b"0\r\n\r\n")

    def scripted(self):
        n = next(SERVED)
        if n >= len(SCRIPT):
            return self.error(400, "script exhausted")
        reply = SCRIPT[n]
        time.sleep(reply.get("pause", 0))
        self.stream()
        if reply.get("thinks"):
            self.event(delta({"content": "", "reasoning_content": reply["thinks"]}))
        if reply.get("text"):
            self.event(delta({"content": reply["text"]}))
        calls = reply.get("calls") or []
        for i, c in enumerate(calls):
            args = c.get("args", {})
            args = args if isinstance(args, str) else json.dumps(args, ensure_ascii=False)
            self.event(call(i, "call_%d_%d" % (n, i), c["name"], args))
        self.event(delta({}, "tool_calls" if calls else "stop"))
        self.end()

    def answer(self, request):
        if SCRIPT is not None:
            return self.scripted()
        users = [m for m in request.get("messages", []) if m.get("role") == "user"]
        name = ARGS.scenario or (str(users[-1].get("content", "")).strip() if users else "text")
        if name == "400":
            return self.error(400, "bad tool schema " + "x" * 500)
        if name == "context":
            return self.error(400, "This endpoint's maximum context length is 1000 tokens.")
        if name == "401":
            return self.error(401, "No auth: you sent " + self.headers.get("authorization", ""))
        if name == "400echo":
            return self.error(400, "bad header " + self.headers.get("authorization", ""))
        if name == "402":
            return self.error(402, "Insufficient credits")
        if name == "404":
            return self.error(404, "No endpoints found matching your data policy")
        if name == "429" and first_time(name):
            return self.error(429, "Rate limited", [("retry-after", "2")])
        if name == "429always":
            return self.error(429, "Rate limited", [("retry-after", "20")])
        if name == "500ok" and first_time(name):
            return self.error(500, "boom")
        if name == "503always":
            return self.error(503, "down")
        if name == "hang":
            return self.wait_for_close("hang")

        self.stream()
        self.raw(": OPENROUTER PROCESSING\n\n")
        if name == "slow":
            for piece in ["The ", "blood ", "runs ", "slowly \U0001fa78 ", "end"]:
                self.event(delta({"content": piece}), 0.3)
            self.event(delta({}, "stop"))
        elif name == "stall":
            self.event(delta({"content": "first words"}))
            return self.wait_for_close("stall")
        elif name == "reasoning":
            def think(**extra):
                return {"type": "reasoning.text", "index": 0, "format": "anthropic-claude-v1", **extra}
            self.event(delta({"content": "", "reasoning": "Let me ", "reasoning_details": [think(text="Let me ")]}))
            self.event(delta({"content": "", "reasoning": "think.", "reasoning_details": [think(text="think.")]}))
            self.event(delta({"content": "", "reasoning": None, "reasoning_details": [think(signature="sig123")]}))
            self.event(delta({"content": "Done."}))
            self.event(delta({}, "stop"))
        elif name == "tool":
            self.event(delta({"content": "Reading."}))
            self.event(call(1, "call_a", "read", ""))
            for piece in ['{"pa', 'th": "main', '.blood"}']:
                self.event(call(1, args=piece), 0.05)
            self.event(delta({}, "tool_calls"))
        elif name == "two":
            self.event(call(0, "call_a", "read", '{"path":"a"}'))
            self.event(call(1, "call_b", "list", "{}"))
            self.event(delta({}, "tool_calls"))
        elif name == "cut":
            self.event(delta({"content": "Half an ans"}))
            self.event(call(0, "call_a", "read", '{"pa'))
            self.close_connection = True
            return
        elif name == "cutempty":
            if first_time(name):
                self.close_connection = True
                return
            self.event(delta({"content": "Second try."}, "stop"))
        elif name == "miderror":
            self.event(delta({"content": "Start"}))
            self.event({"error": {"code": 502, "message": "Provider disconnected"}, "choices": []})
        elif name == "huge":
            for _ in range(1000):
                self.event(delta({"content": "x" * 10000}))
            self.event(delta({}, "stop"))
        else:
            self.event(delta({"content": "Hello from the fake model."}))
            self.event(delta({}, "stop"))
        self.end()


class Server(http.server.ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):
        # A client that hangs up (Esc) is normal here.
        if not isinstance(sys.exc_info()[1], ConnectionError):
            super().handle_error(request, client_address)


def main():
    global ARGS, SCRIPT
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--plain", action="store_true")
    parser.add_argument("--openai", action="store_true")
    parser.add_argument("--scenario")
    parser.add_argument("--script")
    parser.add_argument("--log")
    ARGS = parser.parse_args()
    if ARGS.script:
        with open(ARGS.script, encoding="utf-8") as f:
            SCRIPT = json.load(f)
    server = Server(("127.0.0.1", ARGS.port), Handler)
    print(server.server_address[1], flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
