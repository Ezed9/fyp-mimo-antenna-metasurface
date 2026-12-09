# End-sem presentation speaker notes

## 1. Wideband MIMO antenna with metasurface

We started by tuning a printed antenna to work across the UWB range.

We then tried a split-ring surface behind it and checked how the radiation changed.

In the second part, we moved to two ports and tested what a patch board did to their coupling.

## 2. Wide matching, weaker coupling

We wanted to keep a wide input match as we moved from one antenna to two.

On the shared board, power from one feed can reach the other.

We used CST to check how a nearby patterned board changed that behavior across frequency.

## 3. From one feed to two

We first adjusted the ground position and the patch radius.

Once we had a continuous match, we compared the bare antenna with a copper-backed split-ring board.

We then ran a separate two-port comparison using an unbacked rectangular-patch board.

## 4. The tuned decagon

We put the feed and both ground planes on the same copper layer.

Moving the ground edge closer helped us keep the antenna matched across the UWB range.

With the final patch radius, the separate matching dips joined up.

## 5. One continuous matched band

We checked the band edges on the final CST run.

The match stayed below minus ten decibels from 2.16 to 15.73 gigahertz.

That covers the full UWB range we set out to reach.

## 6. Split rings behind the decagon

We repeated the double split-ring cell on a board with continuous copper on the back.

We left two millimeters of air between that board and the antenna.

This gave us a thin stack to compare with the bare antenna.

## 7. Split rings raise peak directivity

We took the strongest direction in the same plane at every frequency.

The bare case peaked near four gigahertz, and the ring case peaked at 5.9.

We also saw three breaks in the match, so the higher peak came with a trade-off.

## 8. Two feeds, one shared ground

We placed two parallel decagons on a common board and fed them from the same edge.

The rectangular patches sit on a second board across a 3.4 millimeter air gap.

For the comparison, we removed that board and kept the rest of the CST setup the same.

## 9. Earlier match, with a gap

We counted a frequency as matched only when both ports passed the minus ten decibel line.

The patch board moved the start down from 1.80 to 1.74 gigahertz and opened a small gap.

Both cases were still matched at 15 gigahertz, where we stopped the sweep.

## 10. Higher-frequency isolation improves

Above 4.5 gigahertz, we saw the weakest isolation rise from 13.3 to 16.3 decibels.

Near the low band edge we saw the opposite: the strongest S21 went from minus 7.7 to minus 6.7.

That low-frequency coupling is where we would focus the next design change.

## 11. Correlation stays low

We estimated the envelope correlation coefficient from the S-parameters where both ports matched.

The two peaks were close, with both occurring near the low end.

FR-4 loss can make the estimate look better, so we still want to check it using the far fields.

## 12. Two papers from the project

Our first paper, on a tri-band octagonal monopole and a square-patch surface, was accepted.

We drafted the second paper around the parallel decagonal pair and its rectangular-patch board.

The second paper reports simulations, and we still have measurements to do.

## 13. What we found and what’s next

We achieved a wide match with the bare decagon, and the split rings raised the peak directivity in our chosen cut.

The patch board helped isolation at higher frequencies, and we would now work on reducing the low-band coupling.

We would test a plain FR-4 board to separate its effect from the copper pattern.

We would then build prototypes and check port responses, radiation, realised gain and far-field ECC.

## 14. Thank you

We thank our guides and the ECE department for supporting the work.

We are happy to walk through the design choices or the simulation results.

We can also discuss what we would measure first on a prototype.
