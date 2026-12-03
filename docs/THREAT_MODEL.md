# Threat Model

## Purpose and boundary

This document covers a local learning lab that ingests predefined, authorized synthetic security events and demonstrates deterministic rule matching. It is not an endpoint security product and is not designed to monitor a real device.

## Assets

- API token used by simulator clients
- Event payloads and configured rule table
- Local SQLite event records
- Analyst interpretation of displayed detections

## Risks considered

- Unauthenticated or malformed API requests
- Oversized request bodies
- An event falsely claiming to be a simulator event
- Leaked API tokens
- A user mistaking a synthetic rule match for evidence of a real compromise
- Local database changes or loss

## Controls in the current lab

- API-key authentication on event ingestion and recent-event retrieval
- Required-field validation, JSON-object validation, request-size limit, and explicit simulator marker
- Deterministic event-type lookup with unknown types rejected
- Localhost binding by default
- Secret/database files excluded by repository ignore rules
- GitHub Actions lint, compile, and automated synthetic API tests

## Limitations

The simulator marker is not cryptographic provenance and can be copied by a client with access to the API. The API key is not a substitute for TLS; the default local-only binding is intentional. SQLite storage is not tamper-proof. The predefined rules are not validated against real activity and their static severity labels are not a measured risk score.

## Non-goals

Covert surveillance, collecting private user content, credential interception, stealth, evasion, malware behavior, destructive actions, and persistence mechanisms are outside this lab's design. Real endpoint monitoring and production deployment require a separate threat model and security review.
