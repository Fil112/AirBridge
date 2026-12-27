# api (Draft v0.2)

Complete draft of a headless Core API boundary for AirBridge, aligned with `docs/protocol.md` v2.
Zero external dependencies (Python standard library only).

## Contents

- `API_SPEC.md` — full contract: local transport, binary frame formats (`0x01`, `0x02`, `0x03`), `protocol.md` v2 control messages, `ext_status` extension, and licensing note.
- `protocol_core.py` — reusable v2 protocol primitives (transcript builder, HMAC-SHA256, QR pair key & 6-digit confirm code, binary frame encoders/decoders, message validator).
- `mock_bridge.py` — stateful mock session (`MockBridgeSession`) with both demo mode and a local JSON-lines TCP server (`--serve`).
- `test_mock_bridge.py` — automated `unittest` suite covering binary frames, crypto helpers, validation, auth failures, and full session lifecycle.

## Run

```bash
python3 api/mock_bridge.py
python3 api/mock_bridge.py --serve 47690
python3 -m unittest discover -s api -p "test_*.py" -v
```
