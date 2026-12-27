#!/usr/bin/env python3
"""Automated unit tests for api/protocol_core.py and api/mock_bridge.py."""

import os
import unittest

import mock_bridge as mb
import protocol_core as pc


class TestProtocolCore(unittest.TestCase):
    def test_file_chunk_roundtrip(self):
        payload = b"airbridge-chunk-data"
        frame = pc.encode_file_chunk(xfer_id=7, file_index=2, offset=1024, payload=payload)
        self.assertEqual(frame[0], pc.KIND_FILE_CHUNK)
        tid, idx, off, data = pc.decode_file_chunk(frame)
        self.assertEqual((tid, idx, off, data), (7, 2, 1024, payload))

    def test_file_chunk_rejects_short_or_wrong_kind(self):
        with self.assertRaises(ValueError):
            pc.decode_file_chunk(b"\x01short")
        with self.assertRaises(ValueError):
            pc.decode_file_chunk(b"\x03" + b"\x00" * 20)

    def test_video_frame_roundtrip(self):
        nal = b"\x00\x00\x00\x01\x67"
        frame = pc.encode_video_frame(pts_us=123456, flags=0x03, annex_b=nal)
        self.assertEqual(frame[0], pc.KIND_VIDEO_FRAME)
        pts, flags, data = pc.decode_video_frame(frame)
        self.assertEqual((pts, flags, data), (123456, 0x03, nal))

    def test_qr_pair_key_and_confirm_code(self):
        secret = b"\x11" * 32
        k1 = pc.derive_qr_pair_key(secret, "client-1", "host-1")
        k2 = pc.derive_qr_pair_key(secret, "client-1", "host-1")
        k3 = pc.derive_qr_pair_key(secret, "client-2", "host-1")
        self.assertEqual(k1, k2)
        self.assertNotEqual(k1, k3)
        self.assertEqual(len(k1), 32)

        code = pc.confirm_code(b"\x22" * 32, b"transcript-bytes")
        self.assertEqual(len(code), 6)
        self.assertTrue(code.isdigit())

    def test_validation_rules(self):
        ok, _ = pc.validate_message({"t": "clip", "kind": "text", "text": "hi"})
        self.assertTrue(ok)
        ok, _ = pc.validate_message({"t": "clip", "kind": "text", "text": "a" * (pc.MAX_CLIP_BYTES + 1)})
        self.assertFalse(ok)
        ok, _ = pc.validate_message({"t": "status_update", "app_id": "wlmap", "label": "ok", "level": "ok", "ttl": 10})
        self.assertTrue(ok)
        ok, _ = pc.validate_message({"t": "status_update", "app_id": "wlmap", "label": "bad", "level": "critical", "ttl": 10})
        self.assertFalse(ok)
        ok, _ = pc.validate_message({"t": "unknown_future_msg", "x": 1})
        self.assertTrue(ok)


class TestMockBridgeSession(unittest.TestCase):
    def setUp(self):
        self.key = os.urandom(32)
        self.session = mb.MockBridgeSession(shared_key=self.key)
        self.client = mb.MockPeer("Test Phone", "android", ["clip", "xfer", "ext_status"])

    def _authenticate(self):
        h_hello = self.session.handle_message(self.client.hello())
        self.assertEqual(h_hello["t"], "hello")
        self.assertTrue(h_hello["paired"])
        auth_mac = pc.compute_mac(self.key, "auth|", self.session.transcript)
        ack = self.session.handle_message({"t": "auth", "mac": auth_mac})
        self.assertEqual(ack["t"], "auth_ok")
        self.assertTrue(pc.verify_mac(self.key, "auth_ack|", self.session.transcript, ack["mac"]))

    def test_rejects_commands_before_auth(self):
        resp = self.session.handle_message({"t": "ping", "ts": 100})
        self.assertEqual(resp["t"], "error")
        self.assertEqual(resp["code"], "not_ready")

    def test_wrong_mac_returns_auth_fail(self):
        self.session.handle_message(self.client.hello())
        bad_mac = pc.compute_mac(os.urandom(32), "auth|", self.session.transcript)
        resp = self.session.handle_message({"t": "auth", "mac": bad_mac})
        self.assertEqual(resp, {"t": "auth_fail", "reason": "bad_mac"})
        self.assertFalse(self.session.ready)

    def test_full_authenticated_flow(self):
        self._authenticate()

        # ping/pong
        pong = self.session.handle_message({"t": "ping", "ts": 1762070400000})
        self.assertEqual(pong, {"t": "pong", "ts": 1762070400000})

        # clipboard
        self.assertIsNone(self.session.handle_message({"t": "clip", "kind": "text", "text": "hello"}))
        clip = self.session.handle_message({"t": "clip_request"})
        self.assertEqual(clip["text"], "hello")

        # file transfer lifecycle
        acc = self.session.handle_message({
            "t": "xfer_offer", "id": 1, "files": [{"i": 0, "name": "notes.txt", "size": 5}], "total": 5
        })
        self.assertEqual(acc["t"], "xfer_accept")
        done = self.session.handle_message({"t": "xfer_done", "id": 1})
        self.assertEqual(done, {"t": "xfer_complete", "id": 1, "ok": True, "saved": ["notes.txt"]})

        # ext_status
        self.assertIsNone(self.session.handle_message({
            "t": "status_update", "app_id": "wlmap", "label": "LTE weak", "level": "warn", "ttl": 30
        }))
        self.assertIn("wlmap", self.session.statuses)
        self.assertIsNone(self.session.handle_message({"t": "status_clear", "app_id": "wlmap"}))
        self.assertNotIn("wlmap", self.session.statuses)

        # unknown message ignored
        self.assertIsNone(self.session.handle_message({"t": "some_future_event"}))

        # bye
        bye = self.session.handle_message({"t": "bye", "reason": "user"})
        self.assertEqual(bye["t"], "bye")
        self.assertFalse(self.session.ready)


if __name__ == "__main__":
    unittest.main()
