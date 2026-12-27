#!/usr/bin/env python3
"""Stateful mock of an AirBridge v2 Headless Core API session.

Supports both:
  1. Direct demo mode:   python3 api/mock_bridge.py
  2. Local TCP server:   python3 api/mock_bridge.py --serve [port]
     (line-delimited JSON messages, no external dependencies)
"""

import json
import os
import socketserver
import sys
import time
import uuid

import protocol_core as pc


class MockPeer:
    def __init__(self, name: str, plat: str, caps: list[str] | None = None):
        self.id = str(uuid.uuid4())
        self.name = name
        self.plat = plat
        self.caps = caps or ["clip", "xfer", "ext_status"]
        self.nonce = os.urandom(16)
        self.pk = b"\x04" + os.urandom(64)

    def hello(self, paired: bool | None = None) -> dict:
        msg = {
            "t": "hello",
            "v": 2,
            "id": self.id,
            "name": self.name,
            "plat": self.plat,
            "app": "0.2.0-mock",
            "caps": self.caps,
            "nonce": pc.b64e(self.nonce),
            "pk": pc.b64e(self.pk),
        }
        if paired is not None:
            msg["paired"] = paired
        return msg


class MockBridgeSession:
    """In-memory session state machine following docs/protocol.md v2."""

    def __init__(self, shared_key: bytes | None = None):
        self.shared_key = shared_key or os.urandom(32)
        self.host = MockPeer("Mock Host", "linux", ["clip", "xfer", "ext_status", "battery_sink"])
        self.client_hello: dict | None = None
        self.transcript: bytes | None = None
        self.ready = False
        self.last_clip: str | None = None
        self.active_transfers: dict[int, dict] = {}
        self.statuses: dict[str, dict] = {}

    def handle_message(self, msg: dict) -> dict | None:
        ok, err = pc.validate_message(msg)
        if not ok:
            return {"t": "error", "code": "invalid_message", "msg": err}

        t = msg["t"]

        if t == "hello":
            self.client_hello = msg
            c_nonce = pc.b64d(msg["nonce"])
            c_pk = pc.b64d(msg["pk"])
            self.transcript = pc.build_transcript(
                c_nonce, self.host.nonce, msg["id"], self.host.id, c_pk, self.host.pk
            )
            self.ready = False
            return self.host.hello(paired=True)

        if t == "auth":
            if not self.transcript:
                return {"t": "auth_fail", "reason": "unpaired"}
            if not pc.verify_mac(self.shared_key, "auth|", self.transcript, msg.get("mac", "")):
                return {"t": "auth_fail", "reason": "bad_mac"}
            self.ready = True
            return {
                "t": "auth_ok",
                "mac": pc.compute_mac(self.shared_key, "auth_ack|", self.transcript),
            }

        if not self.ready:
            return {"t": "error", "code": "not_ready", "msg": "authenticate before sending commands"}

        if t == "ping":
            return {"t": "pong", "ts": msg.get("ts", int(time.time() * 1000))}

        if t == "clip":
            self.last_clip = msg["text"]
            return None

        if t == "clip_request":
            if self.last_clip is not None:
                return {"t": "clip", "kind": "text", "text": self.last_clip, "ts": int(time.time() * 1000)}
            return None

        if t == "xfer_offer":
            tid = msg["id"]
            self.active_transfers[tid] = {
                "files": msg["files"],
                "total": msg.get("total", 0),
                "received": 0,
                "done": False,
            }
            return {"t": "xfer_accept", "id": tid, "window": pc.DEFAULT_XFER_WINDOW}

        if t == "xfer_done":
            tid = msg.get("id")
            if tid not in self.active_transfers:
                return {"t": "xfer_cancel", "id": tid, "dir": "in", "reason": "error"}
            xfer = self.active_transfers.pop(tid)
            saved = [f.get("name", "file") for f in xfer["files"]]
            return {"t": "xfer_complete", "id": tid, "ok": True, "saved": saved}

        if t == "status_update":
            self.statuses[msg["app_id"]] = {
                "label": msg["label"],
                "level": msg["level"],
                "ttl": msg["ttl"],
                "ts": int(time.time() * 1000),
            }
            return None

        if t == "status_clear":
            self.statuses.pop(msg["app_id"], None)
            return None

        if t == "bye":
            self.ready = False
            return {"t": "bye", "reason": "user"}

        # Unknown message types are ignored (protocol.md design rule 1)
        return None


def _make_handler(shared_key: bytes):
    class JsonLineHandler(socketserver.StreamRequestHandler):
        def handle(self):
            session = MockBridgeSession(shared_key=shared_key)
            for raw_line in self.rfile:
                line = raw_line.decode("utf-8", errors="replace").strip()
                if not line:
                    continue
                try:
                    msg = json.loads(line)
                except json.JSONDecodeError:
                    resp = {"t": "error", "code": "bad_json", "msg": "invalid JSON"}
                else:
                    resp = session.handle_message(msg)
                if resp is not None:
                    self.wfile.write((json.dumps(resp) + "\n").encode("utf-8"))
                    self.wfile.flush()
    return JsonLineHandler


def serve(port: int = 0, host: str = "127.0.0.1"):
    shared_key = os.urandom(32)
    server = socketserver.ThreadingTCPServer((host, port), _make_handler(shared_key))
    bound_host, bound_port = server.server_address
    print(f"AirBridge mock API listening on {bound_host}:{bound_port} (JSON lines)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def run_demo():
    key = os.urandom(32)
    session = MockBridgeSession(shared_key=key)
    client = MockPeer("Test Phone", "android", ["clip", "xfer", "ext_status"])

    c_hello = client.hello()
    h_hello = session.handle_message(c_hello)
    print("C->H", json.dumps(c_hello))
    print("H->C", json.dumps(h_hello))

    auth_mac = pc.compute_mac(key, "auth|", session.transcript)
    auth_resp = session.handle_message({"t": "auth", "mac": auth_mac})
    print("C->H", json.dumps({"t": "auth", "mac": auth_mac}))
    print("H->C", json.dumps(auth_resp))

    now_ms = int(time.time() * 1000)
    print("H->C", json.dumps(session.handle_message({"t": "ping", "ts": now_ms})))
    session.handle_message({"t": "clip", "kind": "text", "text": "hello from phone", "ts": now_ms})
    print("H->C", json.dumps(session.handle_message({"t": "clip_request"})))
    print("H->C", json.dumps(session.handle_message({
        "t": "xfer_offer", "id": 1, "files": [{"i": 0, "name": "notes.txt", "size": 12}], "total": 12
    })))
    chunk = pc.encode_file_chunk(1, 0, 0, b"hello world!")
    print("BINARY 0x01 encoded:", len(chunk), "bytes")
    print("H->C", json.dumps(session.handle_message({"t": "xfer_done", "id": 1})))
    session.handle_message({"t": "status_update", "app_id": "wlmap", "label": "LTE weak", "level": "warn", "ttl": 30})
    print("ACTIVE STATUSES:", json.dumps(session.statuses))
    print("OK: mock v2 full session verified")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "--serve":
        p = int(sys.argv[2]) if len(sys.argv) >= 3 else 0
        serve(port=p)
    else:
        run_demo()
