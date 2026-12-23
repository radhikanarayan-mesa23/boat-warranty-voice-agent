# boAt warranty replacement voice agent

Tara is a Bolna voice agent that verifies a customer, checks the warranty and books a free replacement pickup, in English and Hindi. Built on the instructor's sandbox; no real customer data.

| What | Where |
|---|---|
| Prompts | `agent/prompt.md`, `agent/prompt.hi.md` |
| Tools (six, plus transfer) | `agent/tools/` |
| Agent settings | `agent/config.json` |
| Test cases and results | `tests/eval-set.md`, `tests/test-log.md` |
| Deploy | `python3 scripts/deploy.py` |
| Tool-call evidence | `python3 scripts/evidence.py 15` |

Agent ID: `909d2f77-34b1-40b9-8c07-cf42ee3baf78`

Keys live only in `.env`, which is not in this repo. It needs `BOLNA_API_KEY`, `BOLNA_AGENT_ID`, `CLASS_API_BASE`, `CLASS_API_KEY` and `TRANSFER_NUMBER`.

## 60-second demo script

1. "Hi, my Airdopes have no sound."
2. "Nine two, triple zero, triple zero, three zero one."
3. "Five six zero one zero two."
4. "Yes, please arrange a pickup."
5. "24 December, morning."
6. Wait for the read-back, then: "Yes, book it."

Tara should read out a replacement number and "10 AM to 1 PM".

## Known limits

- Transfer to a human is switched off until `TRANSFER_NUMBER` is set.
- One web call so far: replies took about 1.9 s (median), above the 1.5 s target. See `tests/test-log.md`.
