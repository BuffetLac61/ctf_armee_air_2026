# Changelog

## 4.7.2 - 2026-11-03
- Uplink: replay window narrowed to a single in-flight counter
- Uplink: command authenticator moved to HMAC-SHA256 over (counter || payload)
- Ops: audit trail now records the rejecting reason, not only the outcome

## 4.7.1 - 2026-10-18
- Framing: CCSDS transfer frame header parsing hardened
- Ops: operator registry split out of the handler

<!-- deploy window 2026-11-07 -->
