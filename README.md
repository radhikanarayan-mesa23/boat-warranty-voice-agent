# boAt warranty replacement voice agent

Tara is a Bolna voice agent that verifies a customer, checks the warranty and books a free replacement pickup, in English and Hindi. Built on the instructor's sandbox; no real customer data.

| What | Where |
|---|---|
| Prompts | `agent/prompt.md`, `agent/prompt.hi.md` |
| Tools (six) | `agent/tools/` |
| Agent settings | `agent/config.json` |
| Test cases and results | `tests/eval-set.md`, `tests/test-log.md` |
| Deploy | `python3 scripts/deploy.py` |
| Tool-call evidence | `python3 scripts/evidence.py 15` |

Agent ID: `909d2f77-34b1-40b9-8c07-cf42ee3baf78`

Keys live only in `.env`, which is not in this repo. It needs `BOLNA_API_KEY`, `BOLNA_AGENT_ID`, `CLASS_API_BASE` and `CLASS_API_KEY`.

## 60-second demo script

1. "Hi, my Airdopes have no sound."
2. "Nine two, triple zero, double zero, three zero one."
3. "Five six zero one zero two."
4. "Yes, please arrange a pickup."
5. "24 December, morning."
6. Wait for the read-back, then: "Yes, book it."

Tara should read out a replacement number and "10 AM to 1 PM".

Recordings: [60-second demo](https://drive.google.com/file/d/13Ak0v2J7gYGhu15BSsT76z_gnQX1TcGi/view) and [full call, uncut](https://drive.google.com/file/d/1TZfOKCpGjz-jJ5sXBUeaSlxIyqUp9_hS/view). Real calls on the call page; the caller is a computer voice. The 60-second version is one unbroken stretch at normal speed.

## Call Tara

https://radhikanarayan-mesa23.github.io/boat-warranty-call/

No sign-in needed. Bolna has no built-in share link, so `call-page/index.html` uses Bolna's own web call library with a public web key. That key can only start calls, only from that site, up to 20 a day and 4 minutes each.

## Specialist handoff

1. Confirm a one-sentence summary once.
2. Call `raise_ticket` and read the ticket number and callback time it returns.
3. Ask whether the caller wants a specialist. A caller who already asked for a person is not asked again.
4. Yes: announce the handoff. No: repeat the callback time. Unclear: ask again. Never a second ticket.

## Known limits

- The specialist handoff is simulated. Tara raises a real ticket, then announces the transfer, but no phone call is routed.
- After the handoff line the call did not always end by itself in chat. It did on the one voice call. See `tests/test-log.md`.
- Two web calls so far: replies took about 2.1 s (median), above the 1.5 s target. See `tests/test-log.md`.
