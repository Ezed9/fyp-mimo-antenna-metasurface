# End-sem presentation speaker notes

## 1. Wideband MIMO antenna with metasurface

We started by tuning a printed antenna to work across the UWB range.

We then tried a split-ring surface behind it and checked how the radiation changed.

In the second part, we moved to two ports and tested what a patch board did to their coupling.

## 2. Wide matching, weaker coupling

We tuned the ground edge and patch radius first. Then we compared the bare monopole with a copper-backed split-ring board.

On the shared board, power from one feed can reach the other.

For two ports, we switched to an unbacked rectangular-patch board and checked its effect in CST.

## 3. The tuned decagon

We put the feed and both ground planes on the same copper layer.

Moving the ground edge closer helped us keep the antenna matched across the UWB range.

With the final patch radius, the separate matching dips joined up.

## 4. One continuous matched band

The tuning joined several separate dips into one matched band.

The bare monopole covers the full UWB target. The plot is from our submitted mid-semester report.

## 5. Split rings behind the decagon

We used two concentric split rings in each cell on copper-backed FR-4.

We left a two-millimeter air gap between the array and the monopole.

## 6. Split rings raise peak directivity

We compare the highest directivity in the same cut over the shared 2–6 GHz window.

The bare case peaks near 4 GHz in that window, and the ring case peaks near 5.9 GHz.

The loaded match has three breaks.

## 7. Two feeds, one shared ground

We placed two parallel decagons on a common board and fed them from the same edge.

The rectangular patches sit on a second board across a 3.4 millimeter air gap.

For the comparison, we removed that board and kept the rest of the CST setup the same.

## 8. Earlier match, with a gap

Both ports have to meet the minus ten decibel line.

The patch board lowers the start of the match by 0.06 gigahertz, while opening a narrow gap.

Both cases are still matched at the end of the sweep.

## 9. Isolation improves above 4.5 GHz

The patch board helps at higher frequencies. The share of matched frequencies with at least 20 decibels of isolation rises from 4 to 57 percent.

It makes the lower end worse. The strongest coupling rises by one decibel, and the minimum isolation over 3.1–4.5 GHz does not improve.

## 10. Correlation stays low

We estimated the envelope correlation coefficient from the S-parameters where both ports matched.

The peak estimate rises slightly with the patch board. Substrate loss can make these estimates too low, so the far-field check matters.

## 11. Patches strengthen one lobe

At 8 gigahertz in this cut, the strongest lobe for port one gets narrower and moves from 52 to 39 degrees.

Port two shows a similar change. Directivity straight out of the board drops, so the effect depends on the direction.

## 12. Key results

The bare monopole had the widest continuous band of our single-port cases.

The split rings increased the peak in the shared frequency window. The patch array helped high-band isolation and strengthened an off-axis lobe.

The ECC number is a simulation estimate.

## 13. Advantages

The rectangular patch board helps with higher-frequency isolation and changes the pattern in some directions.

Both versions keep the estimated ECC low. We used standard FR-4 and left the rear of the patch board bare.

The match gap and stronger low-band coupling are the main trade-offs.

## 14. Applications

These examples sit inside the simulated two-port match. A band that crosses 5.47–5.76 gigahertz cannot use the entire range.

We did not test throughput, localization accuracy or product performance. The 2.4 GHz example is in the region where isolation needs the most work.

For UWB links and indoor ranging, channels 5 and 9 fit. The imaging and wearable examples only show frequency overlap. We still need to check wall penetration and how the antenna behaves next to the body.

Band examples: 3GPP TS 38.104, FCC 23-86, Qorvo DWM3000, the Bluetooth Core Physical Layer Specification, and published 2–4 GHz imaging and 2.4 GHz wearable experiments.

## 15. Two papers from the project

Our first paper, on a tri-band octagonal monopole and a square-patch surface, was accepted.

We drafted the second paper around the parallel decagonal pair and its rectangular-patch board.

The second paper reports simulations, and we still have measurements to do.

## 16. What we found and what’s next

We achieved a wide match with the bare decagon, and the split rings raised the peak directivity in our chosen cut.

The patch board helped isolation at higher frequencies, and we would now work on reducing the low-band coupling.

We would test a plain FR-4 board to separate its effect from the copper pattern.

We would then build prototypes and measure the port responses and far fields. We still need realised gain, efficiency and far-field ECC.

Thank you to our guides and the ECE department.
