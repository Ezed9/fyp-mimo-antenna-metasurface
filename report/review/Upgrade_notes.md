# End-semester upgrade notes

## Report structure

The report follows the submitted mid-semester sequence from **Introduction**, **Literature Review**, and the nine-part **Methodology / Proposed Work** through **Work Done Till Mid-Semester**, **Challenges Encountered and Addressed**, **Work Plan for Next Phase**, and **Expected Outcomes**. The numbered design sections retain the original order, including the two integration headings for matching and directivity. The report reuses the submitted cover logo, workflow, CST layouts, sweeps and result plots. Figure captions reconcile the repeated numbering in the submission. The body uses the submission’s blue headings, italic subheadings and serif text, with the end-semester declaration, certificate, acknowledgement, abstract and contents in the front matter. [Submitted mid-semester report](../endsem_inputs/MidSem_Report_submitted.pdf)

Phase II continues with the parallel two-port antenna and unbacked rectangular patch array, followed by the joint input match, isolation, ECC and radiation results. Publications and the summary table precede separate Conclusion and Future Work sections. The abstract and conclusion lead with simulated achievements. Future Work brings together the remaining design, control and measurement work. [Paper 2](../../paper2/Paper2_Decagonal_MIMO_PatchMetasurface.docx) · [Audit fixes](Audit_fixes.md)

## Objectives table

Table 1 in the Introduction uses the five objectives from page 2 of the submitted report. Four are marked **Partly**. The bare design meets the fractional-bandwidth target but starts at 2.16 GHz against a 2.1 GHz target. The double-ring cells were modelled, with an independent reflection-phase check still due. The simulated 2 mm stack raises peak cut directivity and has breaks in the match. The MIMO study delivers a parallel two-port model and quantifies its isolation and ECC, while the original objective called for four orthogonal ports. Prototype fabrication and measurements are marked **Next step**. [Submitted objectives and results](../endsem_inputs/MidSem_Report_submitted.pdf) · [Paper 2](../../paper2/Paper2_Decagonal_MIMO_PatchMetasurface.docx)

## Presentation headline and callout numbers

The 17-slide deck retains the existing design. Slide 2 opens with five results. The result slides use the original plots and one highlighted number card each. The matching rulers keep the two loaded intervals separate. The limitations and follow-up tests are on the final slide and in its notes. [Speaker notes](../../presentation/endsem/SPEAKER_NOTES.md)

| Slide | Numbers shown | Source and scope |
| --- | --- | --- |
| 2 · At a glance | 151.7% FBW, ≈8.8 dBi, +3 dB, 4% → 57%, 1.74 GHz | M p. 5 §6 and p. 7 Table 2 for bare FBW. M pp. 6–7 §9 and L §4.4 for the split-ring peak in the φ = 0° cut over 2–6 GHz. P §III.B for the 13.3 → 16.3 dB minimum above 4.5 GHz and the ≥20 dB share of jointly matched frequencies. P §III.A for the loaded two-port edge. |
| 3 · Project aim | 3.1–10.6 GHz | UWB design target, M p. 3 Research Gap. |
| 4 · Tuned decagon | 50 × 50 × 1.6 mm FR-4, 15 mm radius, −7 mm ground edge, 0.73 mm patch-to-ground gap, 0.5 mm CPW slot | M pp. 4–5 §§2 and 4–6, Fig. 5(a). The negative value is a coordinate. |
| 5 · Fractional bandwidth | 151.7%, 2.16–15.73 GHz, −32.65 dB at 2.73 GHz | Bare antenna at the −10 dB threshold, M p. 5 §6 and Fig. 5(b), p. 7 Table 2. |
| 6 · Split-ring layout | 6 × 5 cells, 2 mm of air, 0.5 mm trace, 2 mm split | M pp. 5–6 §§7–8, Figs. 6 and 7. The air gap describes the submitted CST assembly. |
| 7 · Split-ring directivity | ≈3.7 → 8.8 dBi, loaded peak near 5.9 GHz | M pp. 6–7 §9 and original CST plots, with L §4.4 for the shared 2–6 GHz comparison. Both figures are peak φ = 0° cut directivities at different frequencies. |
| 8 · Two-port layout | 100 × 50 mm, 11 × 10 patches, 3.4 mm gap, 13 mm radius | P §II.A–B, Figs. 1–2 and Table I. |
| 9 · Two-port match | 1.80 → 1.74 GHz lower edge, 1.74–5.47 and 5.76–15 GHz loaded intervals | P §III.A, Fig. 3. Joint match at −10 dB. 15 GHz is the sweep endpoint. |
| 10 · Isolation | +3 dB above 4.5 GHz, 13.3 → 16.3 dB minimum, 4% → 57% at ≥20 dB | P §III.B, Fig. 4. The percentages use each setup’s jointly matched frequencies. |
| 11 · Correlation | ECC below 0.01 at 98% of matched points, 0.0077 → 0.0065 peak in 3.1–10.6 GHz, 0.037 → 0.040 overall peak | P §III.C, Fig. 5. Both cases use complex S-parameter estimates. |
| 12 · Radiation | 2.77 → 4.19 dBi, 57.0° → 42.5° | P §III.D, Figs. 6(a) and 7(a). Port 1’s largest lobe and half-power beamwidth at 8 GHz in the φ = 90° cut. |
| 13 · Key results | 151.7%, ≈8.8 dBi, 16.3 dB, 0.040, 4.19 dBi | M p. 5 §6 and p. 7 Table 2, M pp. 6–7 §9 with L §4.4, and P §§III.B–D. The last three are patched results with the frequency or cut identified on the slide. |
| 14 · Advantages | 1.74 GHz, 2.77 → 4.19 dBi, 13.3 → 16.3 dB, 0.037 and 0.040, 100 × 50 mm, 1.6 mm FR-4, 3.4 mm gap | P §§II.A–B and III.A–D. The directivity covers port 1 at 8 GHz in the φ = 90° cut. Minimum isolation is above 4.5 GHz. |
| 15 · Applications | Near 6.5 and 8 GHz for UWB, 3.3–3.8 GHz n78 example, 2.4 and 6 GHz Wi-Fi examples, 2.4 GHz IoT and wearable examples, 2–4 GHz imaging example | Band references collected in the audit. Overlap is with the simulated matched intervals from P §III.A. [Application references](Audit_fixes.md) |
| 16 · Publications | Two papers, Paper 1 accepted with 4 × 4 square patches, Paper 2 drafted | P §I and ref. [19] for the accepted octagonal design, and the Paper 2 draft itself for the decagonal design. |
| 17 · Next steps | −6.7 dB peak S₂₁, 4.5 GHz isolation boundary, 5.47–5.76 GHz interruption | P §§III.A–B. Speaker notes retain the bare −7.7 dB reference, the Phase I mismatch intervals (M p. 6 and L §4.3) and radiation changes (P §III.D). |

M is the [submitted mid-semester report](../endsem_inputs/MidSem_Report_submitted.pdf). L is the [long end-semester report](../endsem_inputs/EndSem_Report_long_53p.pdf). P is the [latest Paper 2 draft](../../paper2/Paper2_Decagonal_MIMO_PatchMetasurface.docx). [Verified source facts](source_facts.md)

## Verification

The report PDF has six front-matter pages and twelve body pages. The contents entries were checked against the rendered pages. The presentation PDF and PPTX each have 17 slides. Each PowerPoint slide embeds its corresponding rendered slide image and has the updated speaker notes. The report pages and slide renders were inspected for layout. [Overlap and writing checks](EndSem_checks.md)
