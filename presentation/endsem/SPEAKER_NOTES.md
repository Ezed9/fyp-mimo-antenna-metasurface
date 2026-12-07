# End-sem presentation: speaker notes

About 40 seconds a slide, 23 slides, 10–12 minutes. Plain wording on purpose: say it in your own words.

## 1. Title

Good morning. We are presenting our final-year project, a wideband MIMO antenna with a metasurface. In the next ten minutes we cover the single antenna we designed in phase one, what went wrong with the first metasurface, and the two-port MIMO antenna of paper two. All results are simulations in CST Studio Suite.

## 2. A printed monopole radiates both ways. A surface behind it can change that.

Three words explain the project. Wideband means one antenna covers the whole UWB range. MIMO means two or more antennas on one board, which gives more data without more power, as long as they stay matched and do not couple. The problem is that a printed monopole radiates to the front and the back, so its gain is low. A metal plate behind it fixes that only when it is about a quarter wavelength away, which makes the antenna thick. A metasurface is supposed to do the same job from much closer.

## 3. Most reported surfaces sit 9–20 mm behind the antenna. We wanted a few millimetres.

This is where our idea came from. Each bar is the band one paper covers, and the number on the right is how far the reflector sits behind the antenna. Most groups use 9 to 20 millimetres. For Hammache we only know it is a UWB antenna, so that bar shows the UWB band. We wanted to put the surface only a few millimetres away and still cover a wider band. The blue rows are our two designs: 2 millimetres in phase one and 3.4 millimetres in paper two.

## 4. One parameter at a time, then a different surface when the first one failed

This is the order we worked in. We changed one parameter at a time because each CST run took long on our PC. First the ground position, then the patch size. Then we added the split-ring metasurface at 2 millimetres. The air-gap study showed that this surface breaks the low band, so we moved to a two-port MIMO antenna with a different surface made of rectangular patches. That became paper two. Fabrication is next.

## 5. The single antenna

Part one is the single antenna from phase one.

## 6. A ten-sided patch fed by a coplanar waveguide

The antenna is a regular ten-sided patch on a 50 by 50 millimetre FR-4 board, 1.6 millimetres thick. It is fed by a coplanar waveguide, so the feed line and the ground are on the same side and we need no vias. A flat polygon has several resonances close together, and when they merge we get one wide band. R is the patch size and Lg is where the ground edge sits.

## 7. Move the ground first, then grow the patch

We swept the ground position first, from minus 20 to minus 7 millimetres in ten runs. Only minus 7 kept S11 below minus 10 dB over the band, because a closer ground couples better with the patch at low frequency. Then with that ground we swept the patch size from 4 to 15 millimetres in thirteen runs. Small patches left most of the band poorly matched. Only 15 millimetres joined the resonances into one band.

## 8. The optimised antenna is matched over 13.6 GHz

With R equal to 15 and Lg equal to minus 7, S11 stays below minus 10 dB from 2.16 to 15.73 gigahertz, about 13.6 gigahertz of bandwidth. The deepest dip is minus 32.65 dB at 2.73 gigahertz. Two points are only just matched, 6.45 and 12.2 gigahertz, so a small fabrication error could push them over the line.

## 9. Metasurface and air gap

Part two is the metasurface, and the problem we found with it.

## 10. A metal plate wants λ/4. The split rings were meant to beat that.

Each cell has two concentric split rings, and the board has full copper on the back. The graph shows why we need a special surface. At a 2 millimetre gap, the reflected wave must come back almost in phase to add to the forward wave. A plain metal plate reflects with 180 degrees, which is outside that window at every frequency from 2 to 16 gigahertz. The split rings were meant to shift the phase into the window.

## 11. At mid-sem: peak directivity rose from 3.7 to 8.8 dBi

This is the result we showed at mid-sem. With the surface 2 millimetres behind, the peak directivity went from 3.7 to 8.8 dBi and the average over 2 to 6 gigahertz rose by 1.6 dB. But two things were already wrong. The run covered only 1 to 6 gigahertz, and S11 lost the match in three narrow bands between 3 and 5.6 gigahertz.

## 12. Then the gap study: the copper back shorts the low band

After mid-sem we checked the air gap properly with openEMS. At the 3.9 millimetre gap of our CST model, the copper back sits so close that it shorts the low band, and the antenna is unmatched from 2 to 4.3 gigahertz. About 30 millimetres of air is needed to get the low band back. At that distance the split rings behave like a plain copper plate, so they are not doing metasurface work. That is why we changed the surface for the MIMO design.

## 13. Two-port MIMO

Part three is the two-port MIMO antenna from paper two.

## 14. Two decagons side by side, 11 × 10 patches in front

The MIMO antenna has two decagons of 13 millimetre radius on one 100 by 50 millimetre board, fed from the same edge, 50 millimetres apart. They are parallel and share one ground, with no decoupling structure. The metasurface is a second FR-4 board with 11 by 10 rectangular copper patches and no copper on the back, placed 3.4 millimetres away.

## 15. Matched from 1.74 to 15 GHz, with one 0.3 GHz slip

Without the metasurface both ports are matched from 1.80 to 15 gigahertz. With it, the band starts slightly lower at 1.74, but a 0.3 gigahertz region around 5.5 gigahertz misses minus 10 dB by less than half a dB. 15 gigahertz is where our simulation stopped, not where the band ends.

## 16. Isolation improves above 4.5 GHz, not below

This is the coupling between the two ports. Above 4.5 gigahertz the metasurface helps: the minimum isolation goes from 13.3 to 16.3 dB, and the part of the band with 20 dB isolation goes from 4 to 57 percent. At the low end it is worse, minus 6.7 dB against minus 7.7, and between 3.1 and 4.5 gigahertz there is no improvement. That is expected, since the elements are parallel, close and share a ground.

## 17. Diversity was already good, and stays good

We computed the envelope correlation coefficient from the S-parameter files ourselves. It is at most 0.040 with the metasurface and 0.037 without, far below the usual limit of 0.5. Diversity gain stays above 9.8 dB. So the metasurface does not improve these numbers, but they were already good. This formula assumes a lossless antenna, so the far-field ECC still has to be checked.

## 18. At 8 GHz the main lobe gets stronger and narrower

At 8 gigahertz the main lobe gets stronger, from 2.77 to 4.19 dBi for port 1, and narrower, from 57 to 43 degrees. But straight ahead, along theta equals zero, the directivity falls by 2.5 to 3 dB, and the stronger lobe is on the metasurface side. So in this plane the surface does not act as a reflector. This is one plane at one frequency only.

## 19. Realised gain is higher at 88% of frequencies above 3.1 GHz

Realised gain includes losses and mismatch, so it is the fairest number. Taking the largest value over all directions, it rises from 4.7 to 5.8 dBi on average over 3.1 to 15 gigahertz, and the peak goes from 5.7 to 7.5 dBi. The curve with the metasurface is higher at 88 percent of the frequencies. The direction of the maximum is not straight ahead, as the last slide showed.

## 20. Two papers from the project

The project has produced two papers. Paper one, on a compact tri-band octagonal monopole with a 4 by 4 square-patch metasurface, is accepted for publication. Paper two is the MIMO study you just saw, written up as a simulation study.

## 21. What we can say now

To sum up. The single antenna covers 2.16 to 15.73 gigahertz. The split-ring surface with a copper back does not work at a small gap, which we found and fixed by changing the surface. The two-port antenna with the patch surface is matched from 1.74 to 15 gigahertz apart from a small slip near 5.5, and the surface helps isolation and gain at higher frequencies but not at the low end. The main limitation is that all of this is simulation.

## 22. Next

Next, we want to fabricate both boards and measure them with a VNA and in an anechoic chamber. In simulation, we want to close the small mismatch near 5.5 gigahertz and improve the isolation at the low end, for example with orthogonal elements or a decoupling slot. We also need the far-field ECC and the radiation efficiency.

## 23. Thank you

Thank you. We are happy to take questions.

## Likely questions

**Why did the mid-sem gain result change?** The mid-sem run used a 2 mm gap and covered only 1–6 GHz. The later air-gap study showed that the copper back of the split-ring board shorts the low band at small gaps (unmatched 2.0–4.3 GHz at 3.9 mm). About 30 mm is needed, and there the rings act like a plain copper plate. So we changed to a patch metasurface with no copper back for the MIMO design.

**Why is there a notch at 5.5 GHz?** With the metasurface the input match rises to about −9.5 to −9.7 dB between 5.47 and 5.76 GHz. The patch board loads the antenna there. It misses −10 dB by less than 0.5 dB and we plan to tune the patch size, gaps and air gap to remove it.

**Is this measured or simulated?** Simulated only, in CST Studio Suite 2019 (and openEMS for the gap check). Fabrication and VNA and chamber measurements are the next step.

**Why is low-frequency isolation poor?** The two elements are parallel, co-polarised, less than a third of a wavelength apart at the low end and share one ground, with no decoupling structure. Orthogonal elements or a decoupling slot are the usual fixes.

**How did you compute ECC?** From the complex S-parameters in the .s2p files, with the standard formula. It assumes a lossless antenna, so on FR-4 it can underestimate the correlation. The far-field ECC is still to do.

**Why FR-4 and not Rogers?** It is cheap and available for fabrication at the institute. The cost is more loss (tan δ = 0.025), which is why realised gain is the number we quote.

**Why does the metasurface lower directivity along θ = 0?** At 8 GHz in the φ = 90° plane the strongest lobe moves to θ ≈ 39° on the metasurface side, so the surface is not acting as a reflector in that plane. We have only one plane at one frequency, so we do not claim more than that.
