# End-sem presentation speaker notes

## 1. Wideband MIMO antenna with metasurface

We reached 151.7 percent fractional bandwidth with one decagon. We then used split rings to raise peak directivity and a separate patch board to improve isolation between two feeds. All the antenna results are from CST.

## 2. At a glance: what we achieved

The tuned single decagon gave us 151.7 percent fractional bandwidth. With split rings, the peak in our chosen cut reached about 8.8 dBi.

With two ports, the patch board pushed the lower match edge to 1.74 gigahertz and raised minimum isolation above 4.5 gigahertz by 3 decibels. The share of jointly matched frequencies with at least 20 decibels of isolation rose to 57 percent.

## 3. Wide matching, weaker coupling

We tuned the ground edge and patch radius first. Then we compared the bare monopole with a copper-backed split-ring board.

On the shared board, power from one feed can reach the other.

For two ports, we switched to an unbacked rectangular-patch board and checked its effect in CST.

## 4. The tuned decagon

We put the feed and both ground planes on the same copper layer.

Moving the ground edge closer helped us keep the antenna matched across the UWB range.

With the final patch radius, the separate matching dips joined up.

## 5. 151.7% fractional bandwidth

The tuned decagon stayed matched from 2.16 to 15.73 gigahertz. That gives 151.7 percent fractional bandwidth. The deepest dip reached minus 32.65 decibels.

## 6. Split rings behind the decagon

We used two concentric split rings in each cell on copper-backed FR-4.

We left a two-millimeter air gap between the array and the monopole.

## 7. Peak directivity: ≈3.7 → 8.8 dBi

The rings raised the peak in this cut from about 3.7 to 8.8 dBi. We compare only the shared 2 to 6 gigahertz window. The bare curve peaks near 4 gigahertz and the ring curve peaks near 5.9.

## 8. Two feeds, one shared ground

We placed two parallel decagons on a common board and fed them from the same edge.

The rectangular patches sit on a second board across a 3.4 millimeter air gap.

For the comparison, we removed that board and kept the rest of the CST setup the same.

## 9. Both ports start matching at 1.74 GHz

We moved the lower edge down by 0.06 gigahertz. Both ports meet the minus ten decibel line from 1.74 to 5.47 and again from 5.76 to the sweep endpoint at 15.

## 10. Minimum isolation up 3 dB above 4.5 GHz

The share of jointly matched frequencies with at least 20 decibels of isolation went from 4 to 57 percent. Above 4.5 gigahertz, the weakest isolation improved by 3 decibels.

## 11. ECC below 0.01 at 98% of matched points

The ECC estimate stayed below 0.01 at 98 percent of each design’s matched frequencies. Within 3.1 to 10.6 gigahertz, the peak estimate dropped from 0.0077 to 0.0065. We computed it from S-parameters.

## 12. Port 1 directivity: 2.77 → 4.19 dBi

At 8 gigahertz the port 1 peak in this cut reached 4.19 dBi. Its beam narrowed from 57 to 42.5 degrees, and the lobe moved from 52 to 39 degrees. Port 2 showed a similar change.

## 13. Key results

The bare monopole had the widest continuous band of our single-port cases.

The split rings increased the peak in the shared frequency window. The patch array helped high-band isolation and strengthened an off-axis lobe.

The ECC number is a simulation estimate.

## 14. Advantages

The rectangular patch board lowered the match edge and improved higher-frequency isolation. It also strengthened the off-axis lobe we compared. Both versions kept the estimated ECC low. We used standard FR-4 for both boards.

## 15. Applications

The simulated matched intervals overlap these example bands. For UWB links and ranging, channels 5 and 9 fit. The imaging and wearable examples show frequency overlap.

Band examples: 3GPP TS 38.104, FCC 23-86, Qorvo DWM3000, the Bluetooth Core Physical Layer Specification, and published 2–4 GHz imaging and 2.4 GHz wearable experiments.

## 16. Two papers from the project

Our first paper, on a tri-band octagonal monopole and a square-patch surface, was accepted.

We drafted the second paper around the parallel decagonal pair and its rectangular-patch board.

## 17. Next steps

We reached 151.7 percent fractional bandwidth and raised the minimum isolation above 4.5 gigahertz by 3 decibels.

Next we would bring the low-band peak S₂₁ back down from minus 6.7 decibels. The bare peak was minus 7.7. We would close the three ring-stack mismatch intervals between about 3.0 and 5.6 gigahertz and the patch-board gap.

At 8 gigahertz both board-normal and in-plane directivity fell. We would measure the full patterns, realised gain and efficiency and check the ECC in the far field, since loss can bias the port-based estimate.

A blank FR-4 board and a same-gap metal plate would help us understand the two surfaces separately. We would then check radio, imaging and wearable performance on hardware.
