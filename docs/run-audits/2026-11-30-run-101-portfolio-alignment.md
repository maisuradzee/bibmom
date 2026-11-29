# NOEMA portfolio alignment — Run101 follow-up, 2026-11-30

## Finding

The active portfolio stream NOEMA-2026-009 is titled “Global WASH — safely managed drinking-water inequality and monitoring-to-action gap”. Its prior `next_step` field, however, focused on the Bakuriani–Didi Mitarbi wastewater EIA, which is separately catalogued as NOEMA-2026-065.

This was a portfolio referent mismatch, not a research-data contradiction.

## Correction

- NOEMA-2026-009 now prioritizes global WHO/UNICEF JMP safely managed drinking-water/sanitation estimates, country-year denominators, disaggregation, GLAAS monitoring/governance/financing indicators and monitoring-to-action gaps.
- NOEMA-2026-065 remains the separate local Bakuriani–Didi Mitarbi wastewater EIA case study.
- The portfolio explicitly prohibits combining global WASH denominators with local EIA evidence or treating them as the same population/geography.

## Evidence status

- **FACT:** the catalogue contains NOEMA-2026-065 with a Bakuriani/Didi Mitarbi wastewater EIA title.
- **FACT:** the active NOEMA-2026-009 title identifies global WASH.
- **INFERENCE:** the prior next-step text was misaligned with the stream's research question.
- **REPRODUCED RESULT:** a regression test now verifies the global/local separation and the required NOEMA-2026-065 reference.

No new data or causal claim is added. Both studies remain preliminary.
