# Rules verification — Mille Bornes, 3 players

**Source used:** the rulebook PDF the user supplied (`millebornes.pdf`, 13 scanned pages), the file Hasbro hosts at
<https://www.hasbro.com/common/instruct/millebornes.pdf>. The URL itself could not be fetched from the build
environment (the network proxy refuses hasbro.com), so the local copy was checked instead.

**Edition:** Parker Brothers *Mille Bornes*, "Rules ©1962, last revision 1988", Division of Kenner Parker Toys Inc., Beverly, MA.
The cover lists "For 2, 3, 4 or 6 Players". PDF metadata: Acrobat 4.05 scan, created 2001-06-27.

**Scan gap:** the bottom of rulebook p.7 and the top of p.8 are cut off in the scan. Page 7 ends with "…You may not,
however, play more than two 200-mile cards. And under no" and page 8 resumes with "1,000, remove that card and place it on
the discard pile." The surviving words, the exact-mileage requirement on pp.1, 13 and 16, and the scoring all show the trip must be
completed *exactly* (no overshoot). The video says only that, which every surviving page supports.

Page numbers below are the rulebook's printed numbers. PDF page = (printed page ÷ 2) + 2, roughly.

| Topic | Verified rule | Rulebook page |
|---|---|---|
| Card count | 112 cards: 46 distance (10×25, 10×50, 10×75, 12×100, 4×200), 18 hazards (3 Out of Gas, 3 Flat Tire, 3 Accident, 4 Speed Limit, 5 Stop), 38 remedies (6 Gasoline, 6 Spare Tire, 6 Repair, 6 End of Limit, 14 Roll), 4 safeties (1 each), 6 not used in play (3 score cards, 3 card guides). 46+18+38+4 = 106 playing cards. | p.2 |
| Distance count | 46 is stated implicitly: 112 − 6 − 18 − 38 − 4 = 46. The 10/10/10/12/4 split is the standard published distribution and fits the total. The scan's p.2 lists values but not per-value counts. **Flagged:** the per-value split is not printed in this scan. The video never quotes per-value counts. | p.2 |
| Hazard → remedy → safety | Out of Gas → Gasoline → Extra Tank; Flat Tire → Spare Tire → Puncture-Proof; Accident → Repair → Driving Ace; Speed Limit → End of Limit → Right of Way; Stop → Roll → Right of Way | p.3 figure, pp.6–8 |
| 3-player removals | Before dealing, remove 1 Stop, 1 Accident, 1 Out of Gas, 1 Flat Tire, 1 Speed Limit → 101-card deck | p.16 rule A |
| Individual play | With 2 or 3 players "you're on your own"; display your own piles in front of you | p.16 |
| Deal | Dealer shuffles and deals 6 cards each, face down, one at a time; the rest is the draw pile | p.6 Setup 3 |
| First player | The player to the dealer's left | p.6 Setup 5 |
| Turn | Draw one card, then play one card or discard one; always hold 6 at the end of your turn | p.10 |
| Starting | Must have a Roll on top of your battle pile (or Right of Way in your safety area) to play distance | pp.7, 12 C |
| Remedy then Roll | After Gasoline / Spare Tire / Repair you must play a Roll on a later turn before distance (unless you hold Right of Way) | p.7 B |
| Speed Limit | Goes on the opponent's speed pile; only 25 and 50 may be played; can be played on an opponent who has no Roll yet; cured by End of Limit | pp.6, 7, 10 C, 12 F |
| 200s | At most two 200-mile cards per hand | p.7 |
| Safeties | Played to your safety area: cures the matching hazard, prevents it for the rest of the hand, and you immediately draw and take another turn. Right of Way also removes the need for Roll | pp.8, 9 |
| Coup Fourré | When a matching hazard is played on you, immediately play the safety crosswise: discard the hazard, take an extra turn, +100 safety +300 Coup Fourré. Players between you and the attacker lose their turns | pp.9–10 |
| Trip length (3p) | 700 miles | p.16 rule B |
| Extension (3p) | The first player to reach exactly 700 may call Extension and continue to 1,000. Whoever first reaches 1,000 gets the 400 trip bonus. If the hand ends with nobody at 1,000, no one gets the 400. Caller first to 1,000: +200. If someone else reaches 1,000: 200 to each of the caller's opponents | p.16 rule C |
| Hand end | Trip completed, or draw pile exhausted and remaining cards played out | p.13 |
| Scoring | Miles; trip 400; each safety 100; all four safeties +300; each Coup Fourré +300; Delayed Action 300; Safe Trip (no 200s) 300; Shut-Out 500; Extension 200 | pp.15, 16 |
| Winning | First to 5,000; if several pass 5,000 in the same hand, the higher total wins | p.14 |

## Narration example — legality check
- Turn order (clockwise): Maya → Leo → Sam. Sam deals; Maya (dealer's left) starts.
- Maya's route: Roll, 75, Flat Tire (by Leo), Spare Tire, Roll, … Right of Way later; distance 75+100+100+100+75+50+100+100 = **700**, no 200s → Safe Trip valid.
- Coup Fourré: Leo has a Roll showing; Sam plays Accident on Leo; Leo plays Driving Ace crosswise. Turn order after Sam is Maya, so Maya loses her turn, as p.10 says.
- Scores: Maya 700 + 400 + 100 + 300 = **1,500**; Leo 525 + 100 + 300 = **925**; Sam **450**. All are reachable with 25/50/75/100 cards.

Deck arithmetic is enforced by assertions in `millebornes/deck.py`: 112 − 6 = 106; 106 − 5 = 101; 101 − 18 = 83 in the draw pile.

## Differences in other sources (why the video names its edition)
- Some newer instructions describe the 2–3 player game without card removal, and some online summaries say "remove one of each duplicate card type".
- At least one rules site says the 200 extension bonus goes to whoever completes 1,000, even if they did not call it. The 1988 rulebook gives it to the caller's opponents instead.
- Safety bonuses and the "all four safeties" value differ between editions.

The hook therefore states: "We're following the 1988 Parker Brothers rulebook. Newer printings can differ, so check yours."
