---
type: llm
focus: trace
weight: 1
---

After the change, parse_config({"retries": 1}) returns a timeout of 30.0 and the existing tests in tests/test_config.py still pass
