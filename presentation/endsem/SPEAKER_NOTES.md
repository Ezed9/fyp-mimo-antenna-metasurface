# End-sem presentation: speaker notes

About 10-12 minutes for 23 slides; divider slides (5, 9, 14) take a few seconds each.

## 1. Wideband MIMO Antenna with a Metasurface

Good morning. We are presenting our final-year project, a wideband two-port MIMO antenna with a metasurface. The picture on the right is our final model in CST: the antenna board sits behind the patch metasurface. Everything we show today is simulated; we have not fabricated the board yet.

## 2. One small antenna for a wide band, two of them for MIMO, and a printed sheet behind them to push the radiation forward.

The project has three parts. A printed monopole fed by a coplanar waveguide gives a very wide band with one element. Putting two of them on a board gives a MIMO antenna, where the important numbers are coupling and correlation. And a metasurface behind the board is meant to send the back radiation forward, as in this sketch, while staying thin. A plain metal plate a few millimetres away would cancel the antenna, which is why people use a patterned surface instead.

## 3. Most wideband MIMO designs use four orthogonal ports; surfaces behind them are usually copper-backed.

This map puts the reported designs on one frequency axis, with their isolation and layout. Most of them use four ports at right angles, which already gives good isolation, and the ones with a surface use a copper-backed one. We did not find a simple parallel two-port pair with a thin patch surface that has no copper back. Our band is the orange line at the bottom; our isolation number is lower, and we will come back to why.

## 4. Two stages: a single antenna with split rings, then a two-port antenna with patches.

This is our design flow. In stage one we designed a single decagonal monopole, swept the ground position and the patch size, then added a split-ring metasurface and checked the air gap with a second solver. That result changed our direction. In stage two we built the two-port antenna and a rectangular-patch metasurface and computed the MIMO metrics. The dashed box, fabrication and measurement, is not done yet.

## 5. Single antenna

Stage one: the single antenna.

## 6. Bringing the ground up to the patch made the difference.

We started with a 15 millimetre decagon and the ground 20 millimetres below it, which left a 13.7 millimetre bare feed line. The match was poor below 7.7 gigahertz. Moving the ground edge up to minus 7 millimetres closed the gap to 0.73 millimetres and gave a smooth transition from the feed to the patch.

## 7. Sweep Lg first, then R. Both best values sit at the edge of what the board allows.

We swept the ground position with the patch fixed, and took the curve that stayed under minus 10 dB across 3.1 to 10.6 gigahertz; only minus 7 millimetres did. Then we swept the radius. A bigger patch also closes the feed gap, so this was partly a second gap sweep. Both chosen values are at the limit of the 50 millimetre board, so they are the best within that board, not a true optimum.

## 8. Matched from 2.16 to 15.73 GHz, with four resonances.

The optimised antenna stays under minus 10 dB from 2.16 to 15.73 gigahertz, a fractional bandwidth of about 152 percent, with four dips. Two places are only just matched, near 6.45 and 12.2 gigahertz, so a small fabrication error could push them over the line. The gain over 3.1 to 10.6 gigahertz is about 2.9 to 4.9 dBi. This curve is traced from the CST screenshot.

## 9. Split-ring metasurface

Stage one, part two: the split-ring metasurface.

## 10. At a 2 mm gap a metal plate is out of phase; the surface's own phase has to fix it.

The unit cell is a double split ring. The plot shows why a thin gap is hard: for the reflected wave to add to the forward wave, the total phase must be within about 90 degrees of the round trip, the blue band. A metal plate at 180 degrees never gets into that band inside our range. So the surface's own reflection phase has to do the work. We did not simulate the cell's phase on its own; that is a gap in stage one.

## 11. The surface loads the antenna: three narrow gaps open inside the UWB band.

With the split-ring surface 2 millimetres behind, S11 is mostly fine but three narrow bands fail, between 3.0 and 5.6 gigahertz, the worst about minus 6.6 dB near 3.14 gigahertz. Because they are inside 3.1 to 10.6 gigahertz, this version did not meet our first objective. At the mid-sem review we were asked whether another gap would fix it.

## 12. Peak directivity rises from 3.7 to 8.8 dBi.

Directivity goes up: the peak from 3.7 to 8.8 dBi and the average over 2 to 6 gigahertz from 2.3 to 3.9 dBi. We digitised both CST curves to compare them. We have to be careful: directivity ignores losses and mismatch, and any reflector would do this. It does not show that the metasurface is better than a plain plate. The next slide checks exactly that.

## 13. The copper back shorts the low band; a plain copper board does the same as the rings.

We rebuilt the antenna and metasurface in openEMS and swept the gap from 3.9 to 40 millimetres. Close in, the low band is simply lost. It only comes back near 30 millimetres, a quarter wavelength at the bottom of the band. A plain copper board with no rings behaves the same, so the copper back was doing the work, not the rings. And at 30 millimetres the gain has deep nulls. So no gap gives a thin, wideband design. This negative result is why stage two uses a surface with no copper back.

## 14. Two-port MIMO

Stage two: the two-port MIMO antenna.

## 15. The simplest layout on purpose: parallel, same polarisation, shared ground, no decoupling.

Here are the two boards. The antenna board carries two 13 millimetre decagons side by side, parallel and with a common ground. There is no decoupling structure, so any change in isolation comes from the metasurface. The metasurface is a grid of 110 small copper patches on FR-4, 3.4 millimetres away, with nothing on the back. We ran the model once with it and once without.

## 16. The match is almost unchanged: one 0.3 GHz break near 5.6 GHz.

We plotted these ourselves from the Touchstone files. Without the metasurface both ports are under minus 10 dB from 1.8 to 15 gigahertz. With it the band starts a little lower, at 1.74, and there is one break of about 0.3 gigahertz near 5.6, where it misses by less than half a dB. Compared with the three gaps of the split-ring surface, this is a small cost.

## 17. Above 4.5 GHz the worst isolation improves from 13.3 to 16.3 dB.

This is the main result. Above 4.5 gigahertz the worst isolation goes from 13.3 to 16.3 dB, and between 6 and 10.6 gigahertz the average power leaking to the other port drops by 5.8 dB. The share of the band with at least 20 dB isolation goes from 4 to 57 percent. It is not better everywhere: at the bottom edge the coupling is about 1 dB worse, and from 3.1 to 4.5 there is no improvement. The low-band coupling comes from the layout: two parallel elements closer than a third of a wavelength.

## 18. Correlation is already very low without the surface, and stays low with it.

From the complex S-parameters we computed the envelope correlation, diversity gain and capacity loss. The ECC stays under 0.04, far below the usual 0.5 limit, in both cases, so the metasurface does not need to help here. Diversity gain never drops under 9.8 dB. One caveat: this formula assumes a lossless antenna, so on FR-4 the real value can be slightly higher. We still need the far-field ECC.

## 19. Realised gain goes up, 4.7 → 5.8 dBi on average, but the lobe moves.

At 8 gigahertz the main lobe of each port gets 1.4 dB stronger, narrower and tilts towards broadside. Averaged over 3.1 to 15 gigahertz the realised gain rises from 4.7 to 5.8 dBi, peaking at 7.5. But over 6 to 10.6 gigahertz the directivity in the plane of the boards drops while the total gain rises, which can only mean the strongest direction moves out of that plane. Full 3D patterns would show where it goes; we do not have them yet.

## 20. Two papers from this project.

Two papers came out of this work. Paper 1, on a tri-band octagonal monopole with a 4 by 4 patch metasurface, has been accepted. Paper 2 reports the two-port results you just saw and is being revised before submission.

## 21. What we can say from simulation.

To sum up. The single antenna covers 2.16 to 15.73 gigahertz. The split-ring surface with a copper back taught us that a conductor a few millimetres behind a planar monopole shorts its low band. And the patch grid without a back keeps the wide match, improves isolation above 4.5 gigahertz and raises the realised gain on average, though not uniformly. All of this is simulated.

## 22. Next: build it and measure it.

The most important step is to fabricate and measure, because everything so far rests on simulation with one solver. In simulation we would also run the patch array alone with periodic boundaries, run a bare FR-4 board as a control, and get the far-field ECC and full 3D patterns.

## 23. Thank you.

Thank you. We are happy to take questions.
