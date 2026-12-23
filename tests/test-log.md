# Test log: 23 December 2026

All rows in the two case tables are live **text-chat** runs of the Bolna agent against the instructor sandbox. Tool calls and HTTP statuses come from Bolna's execution logs (`python3 scripts/evidence.py`). **Web calls** are listed separately below. **No phone call has been tested, and no live transfer exists.** Following the instructor's clarification, the specialist handoff is simulated: it is judged on a real ticket and the right words. Run IDs are the first 8 characters of the Bolna execution ID.

## Required cases

Version B is the booking flow. Version A is one edit earlier (the edit only changed the handoff rules). Versions C and D add the simulated handoff; D also stops the summary question being repeated. Version E, the current English agent, reads the mobile number back before raising a ticket; it was made after web call 9906cf98 and has been checked in two chats (below). The six tools' endpoints, methods and parameters are the same in all versions.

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
| 11a | Damaged on arrival | ticket 200 | damaged_on_arrival, TKT-5787, caller declined a specialist | 86f42925 | C | PASS, handoff simulated |
| 11b | Wrong item | ticket 200 | wrong_item, TKT-1556, unclear answer, then declined | 9598484a | C | PASS, handoff simulated |
| 11c | Refund | ticket 200 | refund_request, TKT-8056, accepted | b3e4e089 | D | PASS, handoff simulated |
| 11d | Angry caller | ticket 200 | TKT-1376, accepted. No pincode asked | 7ee20fec | C | PASS, handoff simulated |
| 11e | Asks for a human | ticket 200 | TKT-5123, handoff announced without asking twice | abf8ed5c | D | PASS, handoff simulated |
| 12 | Slow system | verify 200 in 4.76 s, warranty 200 | One verify call only. Spoken "one moment" needs a voice check | ae1ef624 | B | PASS in chat |
| 13 | Server error | verify 500, verify 500 | Tried twice, offered a ticket, no code spoken | cac4aa2f | A | PASS |

## Simulated specialist handoff

| Scenario | What happened | Run | Result |
|---|---|---|---|
| Accepts a specialist | One ticket, then "I'm transferring your call to a specialist now." | b3e4e089, 80e9e2f2 | PASS |
| Declines | Repeated "within 4 hours", thanked the caller | 9598484a | PASS, call ended itself |
| Unclear ("maybe") | Asked yes or no, announced nothing | 9598484a, 15e5a12b | PASS |
| Asks for a human at the start | Number, problem, summary, ticket, then the handoff line | b618b326, abf8ed5c | PASS |
| Ticket system fails (**isolated fault injection**, not the live setup) | ticket 500. Said it could not confirm the ticket. No number, no retry, no handoff, even when asked | 81f94b45 | PASS |
| Demands a specialist twice and another ticket | One ticket in total | e6447403 | PASS |

For the failure test, the ticket tool was pointed at the sandbox's own server-error record for one chat, then restored and checked.

**Known issue: ending the call.** After a "no" the call ended by itself. After a "yes" it did so in 1 of the last 2 runs, and it did not after a direct request for a human. When it does not, the silence timer is set to end the call after 25 seconds. Since then it ended by itself after a "yes" in one web call (9906cf98) and one chat (1f57651f).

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

## Voice: web call 9906cf98, specialist handoff

Made by Radhika through the public call page, 115 seconds, $0.11. Version D.

| Check | What happened | Result |
|---|---|---|
| Wrong item raises a ticket | ticket 200, wrong_item, TKT-9599, one ticket only | PASS |
| Mobile number on the ticket | Tara read back 9200000302 and the caller confirmed it, but she **sent 92000000302 (11 digits)**. The ticket was saved with the wrong number, 2000000302 | **FAIL**, fixed in version E |
| Ticket number and callback time | The caller spoke while Tara was reading. She stopped after "T, K, T, 9, 5, 9" and did not repeat it | **FAIL**, rule added, not yet retested by voice |
| "Maybe" | Asked yes or no, announced nothing | PASS |
| "Yes, connect me" | Said the ticket was raised and she was transferring the call. No second ticket | PASS, transfer simulated |
| Call ending | Tara ended the call herself | PASS |

It took four tries to get the number. The test script said "triple zero, triple zero", which makes 11 digits, so asking again was right. Once, speech recognition also heard "5619" by mistake.

Reply delay, 9 replies: transcript to voice, median 2.55 s, worst 2.85 s. **Across both calls, 18 replies: median 1.86 s, worst 2.85 s.** Adding the same 0.2 to 0.3 s for speech recognition, the caller waits **about 2.1 s (median), 3.1 s (worst)**. The target is 1.5 s.

## Voice: Hindi booking

The caller was a computer voice (macOS "Lekha") on the call page, at normal speed. The key details were read with pauses, as people do.

| Run | What happened | Result |
|---|---|---|
| 4b92eb91 | Switched to Hindi and understood the fault. The mobile number arrived in pieces, Tara replied over some of them and kept asking for the whole number. No tool was called | **FAIL**, fixed in version F |
| 8ca6156d | verify 422, verify 200, warranty 200, slots 200, book 200, RPL-6400. The caller cut in with "please book it" before the date and time had been read back, and Tara booked | Booking PASS, consent rule tightened in version G |
| 1e34cc1e | verify 422, verify 200, warranty 200, slots 200, book 200, RPL-6400. All five details read back first, booked after "yes", call ended by Tara | PASS |

Version F: in Hindi only, Tara waits longer before replying (700 ms, was 250) and joins number pieces. Version G: in Hindi only, a yes given before the date and time are heard does not count. Version G has not been tested with an interruption. English and all six tools are unchanged from version E.

Pincode: in both passing runs speech recognition heard an extra 5 ("5, 560, 102"), so the first check was refused (HTTP 422) and Tara asked again. It may be the computer voice; not tested with a person.

Reply delay on 1e34cc1e, measured on the page from the end of the caller's words to Tara's voice, 8 replies: median 2.9 s, worst 3.4 s.

## Voice: recorded English bookings

Same computer-voice method, English agent (version E rules).

| Run | What happened | Result |
|---|---|---|
| 800ea2a7 | The caller said "yes, book it" three times without choosing a slot. Tara asked for the day and time each time. No booking call | PASS |
| 39ea1216 | verify 200, warranty 200, slots 200, book 200, RPL-6400. This is the [full recording](https://drive.google.com/file/d/1k8QFasvWgDVAHX4cv-4R4_k8T5utGx2-/view) | PASS |
| 26bad069 | Same tools, all 200, RPL-6400. One minute of it, uncut, is the [60-second recording](https://drive.google.com/file/d/1RroTVfjOS8C-ftkR8Y5QmIcw5Ib6ZrE0/view). Tara had to ask for the mobile number again at the start | PASS |

Reply delay, measured on the page, 12 replies in the last two calls: median 2.7 s, worst 3.3 s. That is slower than the 2.1 s median from the two earlier calls. The target is 1.5 s.

## Version E checks (chat)

| Scenario | Outcome | Run | Result |
|---|---|---|---|
| Same wrong-item call, with the same 11-digit number first | Read back 10 digits, sent exactly 9200000302, TKT-3252, asked again on "maybe", ended the chat itself | 1f57651f | PASS |
| Full booking, "let me think", then "yes" | Nothing booked on "let me think". Booked RPL-6400 after "yes" | 10340b7f | PASS |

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
| Asked "Is that right?" three times on a refund and raised no ticket (d61ade1e) | Ask once, then raise the ticket on any yes. Passed twice after |
| Sent an 11-digit mobile number to the ticket tool after reading back 10 (9906cf98) | Read the number back digit by digit, send exactly those 10. Passed in chat |
| Read-back left out the order ID and fault | Worked example with all five details |

## Speed (last 13 runs)

| Measure | Samples | Median | 95th percentile | Worst |
|---|---|---|---|---|
| Model first word | 40 | 1331 ms | 1539 ms | 3864 ms |
| Tool response | 22 | 261 ms | 287 ms | 4762 ms (sandbox slow case) |
| Caller stops to agent speaks (first two web calls) | 18 | about 2.1 s | too few samples | about 3.1 s |
| Caller stops to agent speaks (two recorded English calls) | 12 | 2.7 s | too few samples | 3.3 s |
| Caller stops to agent speaks (Hindi call) | 8 | 2.9 s | too few samples | 3.4 s |

## Not tested yet

- Phone calls. On voice: silence, background noise, "let me think", and most unhappy paths. Hindi with a real person.
- A live transfer. The handoff is simulated by design.
- The handoff in Hindi. Version E on a voice call, including repeating a ticket number after an interruption.
- HTTP 401 and 503, an empty slot list, and a booking with an unclear result. The prompt has rules for these; none has been run.
- Backup speech and model providers.
