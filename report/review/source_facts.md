# End-sem source facts

The first-semester authority is [the submitted mid-sem report](../endsem_inputs/MidSem_Report_submitted.pdf) (M). Page references are PDF pages. All eight pages were rendered at 300 dpi, OCRed with Tesseract, and inspected visually. The second-semester authority is [the latest Paper 2 draft](../../paper2/Paper2_Decagonal_MIMO_PatchMetasurface.docx) (P). The [long report](../endsem_inputs/EndSem_Report_long_53p.pdf) (L) supplies compatible details or context where M and P are silent. All project results below are simulations.

## First semester — CPW decagon and copper-backed split rings

| Item | Source values and scope | Location |
| --- | --- | --- |
| Simulation | CST Studio Suite 2019 frequency-domain solver, 0–18 GHz, adaptive tetrahedral mesh, waveguide-port excitation. | M p. 4 §2 |
| Board and feed | 50 × 50 mm FR-4, 1.6 mm thick, relative permittivity 4.3, loss tangent 0.025, 35 µm copper. CPW nominally 50 Ω, 3.0 mm strip, two 0.5 mm slots. | M p. 4 §2 |
| Initial geometry and matching | Regular decagon, R = 15 mm, center coordinate xₚ = 8 mm as labeled in the text, ground edge y = −20 mm, ground-to-patch gap 13.73 mm. The initial trace spends most of the band above −10 dB, typically −3 to −8 dB per the text. | M p. 4 §3 and Fig. 2 |
| Ground-edge sweep | y = −20 to −7 mm with R = 15 mm (10 steps as reported). Patch-to-ground spacing 13.73 → 0.73 mm, first resonance 1.6 → 2.73 GHz and below −30 dB near the latter. Selected ground edge y = −7 mm. The negative number describes an edge coordinate. | M p. 4 §4 and Fig. 3 |
| Radius sweep | R = 4–15 mm (13 values as reported), fixed ground edge at −7 mm. For R = 4–8 mm, modes above 6 GHz per the text. Selected R = 15 mm. Lower-edge estimate in the text uses 7.2/(L + r + p). | M pp. 4–5 §5 and Fig. 4 |
| Final standalone matching | −10 dB band 2.16–15.73 GHz, 151.7% fractional bandwidth, 13.57 GHz absolute span from the reported edges. Project target 2.1–15 GHz and ≥109% FBW as stated in Table 2. The reported lower edge is 0.06 GHz above the lower target edge. | M p. 2 abstract, p. 5 §6 and Fig. 5, p. 7 Table 2 |
| Standalone resonances | Text: 2.73, 4.78, 9.23, 14.32 GHz. Plot markers (GHz, dB): (2.7275, −32.65), (4.7824, −21.182), (9.2265, −22.556), (14.32, −27.068). Deepest return loss is 32.65 dB, equivalent to S11 of −32.65 dB. | M p. 5 §6 and Fig. 5(b), p. 7 Table 2 |
| SRR cell and layer | 6 × 5 double split rings on copper-backed 1.6 mm FR-4. Inner-radius range 5–5.5 mm, outer-radius range 7–7.5 mm, ring width 0.5 mm, split 2 mm. M provides ranges for the ring radii and gives no cell pitch or panel dimensions. | M p. 5 §7 and Fig. 6 |
| Integrated stack | Air gap 2 mm in the simulation, against a low-profile goal of <5 mm. The introduction, comparison and workflow prose retain 3.9 mm (0.03λ₀ in Table 1), while the workflow graphic, integrated-model caption and results give 2 mm. The text attributes in-phase reflection to the SRR and describes a conventional plate at sub-4 mm spacing as producing cancellation below 9.6 GHz. No same-spacing benchmark is shown. | M p. 2 objectives, p. 3 Table 1 and Fig. 1, pp. 5–6 §§7–8, p. 7 Table 2 |
| Loaded S11 | Below −10 dB over substantial portions of the sweep, with breaches of that threshold. Marker at 4.0155 GHz / −29.195 dB. The standalone band applies to the unloaded antenna. | M p. 6 §8, second figure captioned Fig. 7 |
| Directional response | CST graphs show the maximum directivity in the φ = 0° cut. Bare trace spans roughly 1–18 GHz, loaded trace 1–6 GHz. Around 4 GHz, bare ≈3.7 dBi and loaded ≈4 dBi. At the plotted 6 GHz endpoint the traces show about 2 and 7.7 dBi. The loaded curve reaches ≈8.8 dBi around 5.9 GHz. These are visual estimates within a specified cut. The bare trace dips near 0 dBi around 5.5 GHz, despite Table 2 summarizing 2–4.2 dBi for 3.1–10.6 GHz. The captions call the graphs gain. | M p. 6 §9 and third figure captioned Fig. 7, p. 7 Fig. 9 and Table 2 |
| Numerical issues | Reported steps near 4.0 and 6.2 GHz on coarse sweeps, followed by mesh refinement. The report mentions retuning the edge for loading at 2 mm and using Floquet ports for unit-cell work. | M p. 7 challenges |
| Objectives and expected results | Approximately 2–4 dBi typical monopole forward gain in the background. Expected standalone 2.9–4.9 dBi, >15 dB isolation target, future four-port orthogonal MIMO and prototype measurements. Same-spacing comparison to a metal plate was an expected outcome. | M pp. 2–3, 7–8 |

Mid-sem literature benchmarks (M p. 3 Table 1): Al-Gburi, one-port CPW ring, 3.08–11.5 GHz, 19 × 19 cross-loop FSS, 10 mm (0.10λ₀), 6.7 → 11.5 dBi. Hussain, one-port UWB disc, 3.4–10.6 GHz, 8 × 8 slotted FSS, 9 mm (0.10λ₀), 2.2 → 8.4 dBi. Hasan, four-port square patches, 3.08–7.75 GHz, 10 × 10 backed SRR AMC, 12 mm (0.12λ₀), 5.4 → 8.3 dBi, >15.5 dB isolation. Wu, two-port CPW monopole, 4.76–6.77 GHz, integrated polarization-conversion surface, 7.95 dBic, >19.8 dB isolation. Background comparison describes reported gaps of 9–20 mm (roughly 0.10–0.20λ₀) and UWB as 3.1–10.6 GHz.

## Second semester — parallel two-port decagons and unbacked patches

| Item | Source values and scope | Location |
| --- | --- | --- |
| Radiators | Two regular decagons, flat edge facing the feed, circumradius R = 13 mm. Parallel, co-polarized, fed on the same edge and sharing a common ground. | P §II.A–B, Figs. 1–2, Table I |
| Board and feed dimensions | Both boards 100 × 50 mm and 1.6 mm thick, FR-4 with εᵣ = 4.3 and tan δ = 0.025. Wf = 3.0 mm, CPW slot g = 0.25 mm, outer ground Lg = 20.5 mm and Wg = 23.2 mm, patch-to-ground gap p = 1.1 mm, feed spacing D ≈ 50 mm (0.29λ₀ at 1.75 GHz). | P §II.A–B, Table I |
| Analytic estimate | Decagon height 2R cos 18° = 24.7 mm, area 5R² sin 36° = 497 mm², equivalent cylinder radius 3.2 mm, FR-4 factor k = 1.15. With p = 1.1 mm the edge estimate is ≈2.16 GHz. Loaded simulated edge ≈19% lower than the single-monopole estimate. | P §II.A Eq. (1), §III.A |
| Patch board | 11 × 10 copper rectangles (110), 11 along the long side, 10 along the short side. Patch 8.1 × 4.1 mm, adjacent gaps 0.7 × 0.8 mm, periods 8.8 × 4.9 mm. Patch face points away from the antenna on the +z side, rear faces of both boards bare. Feed, ground, spacing and patch dimensions noted as approximate to about ±0.3 mm. | P §II.B, Table I, Fig. 2 |
| Air gap | 3.4 mm, corresponding to 0.020λ₀ at 1.75 GHz and 0.12λ₀ at 10.6 GHz. | P §II.B, Table I |
| Simulation and reference | CST Studio Suite 2019 frequency-domain, 1–15 GHz, one port per element, complex 50 Ω S-parameters, same settings for both cases except removal of the surface board. θ measured from +z. Directivity excludes mismatch and material losses. | P §II.C |
| Both-port match at ≤ −10 dB | Without: 1.80–15 GHz continuously. With: 1.74–5.47 and 5.76–15 GHz. Starting edge improves by 0.06 GHz and the loaded trace introduces a 0.29 GHz interruption (described as about 0.3 GHz). 15 GHz is the simulation ceiling. | P abstract, §III.A, Fig. 3, Table II |
| Individual port match and resonances | With: S11 1.74–5.49 and 5.73–15 GHz, S22 1.74–5.47 and 5.76–15 GHz. In the interruption they rise to −9.7 and −9.5 dB. Deepest unloaded port-1 resonance −25.0 dB at 2.36 GHz. With the surface the deepest dips are −29.7 and −30.6 dB at 10.67 GHz, ports 1 and 2 respectively. | P §III.A, Fig. 3 |
| Low-band coupling | Peak S21 without −7.7 dB at 1.80 GHz and with −6.7 dB at 1.76 GHz (1 dB worse). The −10 dB crossover moves from 2.13 to 2.44 GHz. S12 and S21 agree within 1 dB outside deep minima. | P §III.B, Fig. 4 |
| Minimum isolation | 13.3 → 16.3 dB above 4.5 GHz. From 3.1 GHz upward the minimum changes 13.3 → 12.8 dB, so the 3.1–4.5 GHz region does not share the improvement. | P §III.B, Fig. 4 |
| Mean coupled power | 3.1–6 GHz: −15.7 → −15.9 dB. 6–10.6 GHz: −15.9 → −21.8 dB. 10.6–15 GHz: −16.7 → −20.7 dB. The abstract and conclusion quote a 5.8 dB reduction at 6–10.6 GHz. Displayed rounded endpoints differ by 5.9 dB. | P abstract, §III.B, §IV |
| Share of jointly matched frequencies | Isolation ≥15 dB: 73% → 80%. Isolation ≥20 dB: 4% → 57%. The high-frequency decoupling mechanism remains unestablished. | P §III.B |
| ECC | From complex S-parameters, maximum 0.037 → 0.040 at the respective lower match edges. Maximum in the reported 3.1–10.6 GHz region 0.0077 → 0.0065. Both below 0.01 at 98% of matched frequencies, against a typical 0.5 limit. The formula assumes lossless antennas and uniform multipath, and may underestimate correlation on FR-4. Far-field ECC remains open. | P §III.C Eq. (2), Fig. 5 |
| Other diversity metrics | Apparent diversity gain ≥9.8 dB in both. Maximum channel capacity loss 0.93 → 1.11 bit/s/Hz, share below 0.4 bit/s/Hz 98% → 96%. | P §III.C |
| φ = 90° at 8 GHz, port 1 | Largest lobe 2.77 → 4.19 dBi, angle 52° → 39°, half-power width 57.0° → 42.5°. Along θ = 0°: −2.59 → about −5.6 dBi. | P §III.D, Figs. 6–7 |
| φ = 90° at 8 GHz, port 2 | Largest lobe 2.88 → 4.28 dBi, angle 52° → 38°, half-power width 55.3° → 42.6°. Along θ = 0°: −2.42 → about −4.9 dBi. Loaded axis readings are estimated to ±0.5 dB. | P §III.D, Figs. 6–7 |
| Other lobes and changes | Bare opposite-half-space lobe about 2.7 dBi near θ ≈133°. Bare CST side-lobe levels −2.7 and −2.8 dB refer to a weaker lobe near θ = 157° on the φ = 270° side. Loaded side-lobe levels −1.5 and −1.4 dB refer to the other-half-space lobe near θ = 145–148°. Largest lobe gains about 1.4 dB, narrows 13–15°, turns 13–14° toward θ = 0°, and lies on the surface side. Half-spaces differ by about 1.5 dB. | P §III.D, Figs. 6–7 |
| θ = 90° plane, port 1 | Maximum within the board plane, plot-derived to ≈±0.1 dB. Mean changes +0.6 dB over 1.75–3.1 GHz, +0.9 dB over 3.1–6, −2.2 dB over 6–10.6, −0.8 dB over 10.6–15. Largest reduction about 4.5 dB near 8.9 GHz. At 8 GHz 5.3 → 3.2 dBi. Minima near 3.1–3.3 GHz 0.1 → 0.8 dBi. Maxima 7.77 dBi at 13.8 GHz → 7.65 dBi at 14.8 GHz. These values refer to a different plane from the 8 GHz polar comparison. | P §III.D, Fig. 8 |
| Validation and publications | No measured prototype, second-solver confirmation, realized gain, efficiency, array-only transmission/reflection or blank-board control in P. Paper 1 is accepted and its title describes an **octagonal**, tri-band monopole with a **4 × 4 square-patch** surface. Paper 2 is a simulation draft. | P §§I, III.E, IV and ref. [19] |

### Paper 2 literature comparison

Values below describe other authors’ antennas. Peak gain and the current project’s cut directivity are different quantities.

| Reference in P | Ports and footprint | Surface | Band (GHz) | Isolation / ECC / gain |
| --- | --- | --- | --- | --- |
| [5] Yin | 4 orthogonal CPW monopoles, 38 × 38 mm | None | 3–20 | >17 dB, <0.08, 6.2 dBi |
| [6] Wu | 4 orthogonal microstrip-fed monopoles, 45 × 45 mm | None | 3.1–13.1 | >17 dB, <0.02, 7.3 dBi measured |
| [7] Zhang | 4 orthogonal CPW monopoles, 65 × 65 mm | None, decoupling branches | 2.9–10.86 | >22 dB, <0.01, 6.49 dBi measured |
| [8] Ahmad | 4 orthogonal CPW monopoles, 60 × 60 mm | None | 3–11 | >20 dB, <0.02, gain unavailable in Table II |
| [12] Hasan | 4 orthogonal microstrip patches, 80 × 80 mm | Copper-backed 10 × 10 split rings, 12 mm gap | 3.08–7.75 | >15.5 dB, <0.004, 8.5 dBi measured. §I gives simulated realized gain 5.4 → 8.3 dBi. |
| [16] Alekya | 4 hexagonal monopoles, 60 × 60 mm | 80 × 80 mm split-ring AMC | 2–12 | >25 dB, ECC unavailable, 9.6 dBi |
| [18] Kumar | 4 slotted octagonal monopoles, 45 × 45 mm | FSS | 3.6–19.2 | Isolation/ECC unavailable, ≈9 dBi |

P §I also gives ≈5.5 dB gain increase for the Sen split-ring monopole [11], >32 dB isolation over 3.3–3.87 GHz for Sufian [13], operation over 3.8–6 GHz for Din [14], and 2.08–10.4 GHz for Mohanty and Sahu [15]. P Table II gives the present loaded design’s isolation as >6.7 dB (>12.8 dB above 3.1 GHz), and rounds the 8 GHz cut values to 4.2–4.3 dBi. §III gives the full precision and describes these lower isolation bounds without implying extra precision.

## Compatible details from the long report

- L §4.3 reports three loaded S11 excursions, approximately 3.0–3.4 GHz (worst −6.6 dB), 4.5–4.7 GHz (worst −9.7 dB) and 5.1–5.6 GHz (worst −8.8 dB). M p. 6 shows all three above-threshold regions. The endpoints and worst values are estimates.
- L §4.4 reports the 3.7 dBi peak near 4 GHz and 8.8 dBi near 5.9 GHz in the common 2–6 GHz comparison. It also reports a mean of 2.3 → 3.9 dBi and an improvement at about 78% of frequencies in that comparison. These latter values are based on digitizing the plots. The illustrated comparison is in the φ = 0° cut and includes frequencies with poor match. It does not quantify realized gain or establish an advantage over a same-gap metal plate.
- L §4.5 documents an additional openEMS study of the first-semester configuration. For the bare antenna it reports an edge around 2.08–2.09 GHz and a discrepancy around 11–13 GHz. At 3.9 mm the openEMS copper-backed setup is poorly matched from about 2.0–4.3 GHz, while around 30 mm its low-frequency matching improves. This study is separate from the submitted 2 mm CST case and from the Paper 2 two-port CST study.
