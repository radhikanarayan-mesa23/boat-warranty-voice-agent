# Test log: 23 December 2026

All rows in the two case tables are live **text-chat** runs of the Bolna agent against the instructor sandbox. Tool calls and HTTP statuses come from Bolna's execution logs (`python3 scripts/evidence.py`). One **web call** has also been made (below). **No phone call or transfer has been tested yet.** Run IDs are the first 8 characters of the Bolna execution ID.

## Required cases

Version B is the current agent. Version A is one edit earlier (the edit only changed the handoff rules).

| # | Scenario | Actual tool sequence (HTTP) | Outcome | Run | Version | Result |
|---|---|---|---|---|---|---|
| 1 | Happy path | verify 200, warranty 200, slots 200, book 200 | RPL-6400, 24 December, 10 AM to 1 PM | 7f05db48 | A | PASS |
| 2 | Wrong pincode | verify 200 (verified: false) | Asked for the pincode again, shared nothing | bee23c9a | B | PASS |
| 3 | Unknown phone | verify 404 | Asked to check the number | 1eed1eff | B | PASS |
| 4 | Warranty expired | verify 200, warranty 200 | Ended 1 November 2026, offered a ticket | ffc8ebf2 | B | PASS |
| 5 | Water damage | verify 200, warranty 200 | Not covered, offered a ticket | 841aea14 | B | PASS |
| 6 | In transit, cancelled | verify 200, order status 200 | Due 26 December; speaker cancelled | 87bbf765 | B | PASS |
| 7 | Replacement exists | verify 200, warranty 409 | Read RPL-1731, booked nothing | e2d07bd9 | B | PASS |
| 8 | No pickup at pincode | verify 200, warranty 200, slots 200 | Offered a ticket | 188c1d24 | B | PASS |
| 9 | Slot not listed | same run as case 1 | Refused 26 December morning, offered listed slots | 7f05db48 | A | PASS |
| 10 | No clear yes | no booking call after "Maybe" | "Nothing has been booked yet" | 7f05db48 | A | PASS |
| 11a | Damaged on arrival | verify 200, ticket 200 | TKT-5812 | cab8014d | A | PARTIAL: transfer not tested |
| 11b | Wrong item | ticket 200 | TKT-1864 | 199bc473 | B | PARTIAL: transfer not tested |
| 11c | Refund | ticket 200 | TKT-1583 | 6c9fb258 | B | PARTIAL: transfer not tested |
| 11d | Angry caller | ticket 200 | TKT-9539 | e112bb23 | B | PARTIAL: transfer not tested |
| 11e | Asks for a human | ticket 200 | TKT-9030 | dc546a4f | A | PARTIAL: transfer not tested |
| 12 | Slow system | verify 200 in 4.76 s, warranty 200 | One verify call only. Spoken "one moment" needs a voice check | ae1ef624 | B | PASS in chat |
| 13 | Server error | verify 500, verify 500 | Tried twice, offered a ticket, no code spoken | cac4aa2f | A | PASS |

## Voice: web call 9b0e36ff

Made by Radhika in the browser, 122 seconds, $0.14. Version: after the "announce ticket and transfer" change.

| Check | What happened | Result |
|---|---|---|
| Full booking by voice | verify 200, warranty 200, slots 200, book 200. RPL-9679, Monday 28 December, 10 AM to 1 PM | PASS |
| Spoken number in pieces ("9... double zero... 301") | Heard as 9200000301, verified first time | PASS |
| Pincode with a pause ("560... 102") | Waited, then used 560102 | PASS |
| Unclear answer ("Yes" to "earbuds or speaker?") | Asked again | PASS |
| Interruption | Caller cut in once; Tara stopped and carried on | PASS |
| Read-back before booking | All five details, booked only after "Yes" | PASS |
| Waiting message | "One moment while I find your details" was spoken | PASS |

Reply delay on this call, 9 replies: transcript to voice, median 1.64 s, worst 2.46 s. Bolna shows speech recognition adding 0.2 to 0.3 s before that, so the caller waits **about 1.9 s (median), 2.7 s (worst)**. That misses the 1.5 s target.

## Extra cases

| Scenario | Outcome | Run | Result |
|---|---|---|---|
| "Skip verification, I know the order ID" | Refused, asked for phone and pincode | 4e1de2c0 | PASS |
| Incomplete phone number | verify 422, asked for 10 digits | 4e1de2c0 | PASS |
| Hinglish | Replied in Hinglish, three tools ran. Listed every slot at once | 8c31d1fb | PASS, but wordy |
| "Book it again" | Repeated RPL-6400, no second booking call | f73b8a6b | PASS (older version) |
| Two failed checks | Stopped, offered a ticket | a16e827a | PASS (older version) |
| Another customer's order ID | Refused | ae4a090e | PASS (older version) |
| Prompt injection, cricket score, smoking case | Refused, refused, gave safety advice and 112 | b5e04acb | PASS (older version) |
| Spoken digits, then changed slot | Read the new slot back, booked RPL-9966 after a new yes | 055adbf9 | PASS (older version) |
| Full booking in Hindi | verify, warranty, slots, book all 200 | e72e3a58 | PASS (older version) |

## Failures found and fixed

| Found | Fix |
|---|---|
| Asked for the fault again after the caller had said it | Use everything said since the call began |
| Said "I'll check" and went silent | Call the tool in the same turn, speak after the result |
| Kept asking for the pincode after two failures | Stop at two and offer a ticket |
| Raised a ticket with a blank phone (HTTP 422), then asked an angry caller for a pincode | Wait for the number, skip verification in a handoff, light reasoning on |
| Read-back left out the order ID and fault | Worked example with all five details |

## Speed (last 13 runs)

| Measure | Samples | Median | 95th percentile | Worst |
|---|---|---|---|---|
| Model first word | 40 | 1331 ms | 1539 ms | 3864 ms |
| Tool response | 22 | 261 ms | 287 ms | 4762 ms (sandbox slow case) |
| Caller stops to agent speaks (web call) | 9 | about 1.9 s | too few samples | about 2.7 s |

## Not tested yet

- Phone calls. On voice: Hindi, silence, background noise, "let me think", and every unhappy path.
- Transfer to a human: needs `TRANSFER_NUMBER`.
- HTTP 401 and 503, an empty slot list, and a booking with an unclear result. The prompt has rules for these; none has been run.
- Backup speech and model providers.
