# Global WASH in health-care facilities — service coverage and monitoring gaps

**ID:** NOEMA-2026-095  
**Status:** Preliminary  
**Review date:** 2026-11-30  
**Direction:** NOEMA DISCOVERY → RESEARCH → INNOVATION

## Research question

Where are the largest service and evidence-coverage gaps in water, sanitation, hygiene, environmental cleaning and health-care waste management in health-care facilities, and how can country-level evidence be made reproducible without conflating different denominators?

## FACT — global 2025 service coverage

The WHO/UNICEF Joint Monitoring Programme (JMP) 2026 release reports 2025 basic-service coverage across health-care facilities:

| Service | Global basic-service coverage |
|---|---:|
| Drinking water | 85% |
| Sanitation | 40% |
| Hygiene | 72% |
| Environmental cleaning | 59% |
| Health-care waste management | 71% |

These are service-coverage estimates. They are not the same as the percentage of the world's population represented by source data.

## FACT — service-specific source coverage

The UNICEF topic page reports **54 countries and two SDG regions with regional estimates** for environmental cleaning. The full JMP 2026 report's Table 1, p.4, states that these 54 country sources represent **40% of the global population**. The two-region figure counts regional estimates meeting the JMP 30% relevant-population threshold; it is not the count of regions with any country-level data. Table 1's regional rows show country-level environmental-cleaning estimates in **seven of eight SDG regions** (only Australia and New Zealand has zero). The 40% is source-data population coverage, not the 40% global basic-sanitation service estimate.

| Service | Countries | SDG regions with regional estimates | Population represented by source data |
|---|---:|---:|---:|
| Drinking water | 84 | 3 | 52% |
| Sanitation | 70 | 3 | 48% |
| Hygiene | 67 | 3 | 46% |
| Environmental cleaning | 54 | 2 | 40% |
| Health-care waste management | 79 | 4 | 52% |

The country workbook remains unretrieved. The figures above are source-reported, not independently recomputed from workbook bytes. For environmental cleaning, Table 1's eight SDG-region rows show country-level estimates in seven regions: Central and Southern Asia 97% (9 countries), Eastern and South-Eastern Asia 20% (6), Europe and Northern America 4% (6), Latin America and the Caribbean 1% (2), Northern Africa and Western Asia 71% (16), Oceania 7% (2), and Sub-Saharan Africa 23% (13); Australia and New Zealand is 0% (0). The two regions with regional estimates are Central and Southern Asia and Northern Africa and Western Asia. The country counts sum to 54. This regional breakdown is a transcription of Table 1, not a new facility-service estimate.

## FACT — Georgia 2025 country rows

The JMP 2026 report's Annex 3 includes Georgia 2025 service ladders. The published PDF rows report basic service coverage of:

| Service | Basic | Limited | No service |
|---|---:|---:|---:|
| Drinking water | 85% | 8% | 7% |
| Sanitation | 23% | 72% | 5% |
| Hygiene | 80% | 12% | 8% |
| Environmental cleaning | 42% | 30% | 29% |
| Health-care waste management | 44% | 53% | 3% |

The table values may not sum to exactly 100% because of rounding. These Georgia figures are transcribed from the published report PDF Annex 3, not independently reproduced from the country XLSX. The dedicated Georgia note is [NOEMA-2026-079](NOEMA-2026-079-georgia-healthcare-facility-wash-2025.md).

## Evidence classification

- **FACT:** JMP reports the five global 2025 basic-service estimates above.
- **FACT:** UNICEF reports 54 countries and two SDG regions with regional estimates for environmental cleaning; JMP Table 1 p.4 reports 54 countries representing 40% of the global population.
- **REPRODUCED RESULT:** Counting Table 1's eight SDG-region rows gives country-level environmental-cleaning data in seven regions and regional estimates in two regions; the country counts sum to 54.
- **FACT:** The PDF Annex 3 publishes Georgia's 2025 rows for all five service ladders.
- **INFERENCE:** The environmental-cleaning and sanitation evidence gaps cannot be treated as equivalent: one is country/source-data representation, the other is facility service coverage.
- **INFERENCE:** Missing country or service data can conceal local service gaps; country counts alone do not reveal representativeness within each country.
- **HYPOTHESIS:** A service-by-service evidence ledger that preserves source years, denominators, country coverage and uncertainty will be more useful for prioritizing investment than a single composite WASH score.
- **UNTESTED IDEA:** Link facility-level service gaps to facility readiness, rurality, patient load and financing only after compatible country-year data and privacy-safe facility identifiers are available.

## Innovation concept — denominator-aware WASH evidence ledger

Store each service as a separate observation with: country/region, service ladder, reference year, basic/limited/no-service estimate, facility denominator, source-data country coverage, population represented, source URL, source checksum, extraction method and uncertainty. Preserve missing values explicitly. Do not combine services into one score until weights, missingness and validation have been independently reviewed.

## Method and reproducibility

- Reviewed the official UNICEF topic page and the full WHO/UNICEF JMP 2026 report PDF.
- Read Table 1, p.4 and the Georgia Annex 3 service tables (pp.65, 75, 83, 89 and 97).
- Identified the official country XLSX URL and its CC BY 3.0 IGO notice on the UNICEF page.
- Attempted to download the XLSX in the current environment; the download failed. No workbook bytes, checksum, sheet inventory or row-level extraction are claimed.
- Georgia estimates are transcribed from the PDF annex and remain to be independently reproduced from the workbook.

## Limitations and risks

- Global and Georgia figures are report-reported estimates; they are not independent calculations.
- The XLSX remains unretrieved, so source-year inventory, unrounded denominators and machine-readable reproduction are outstanding.
- Country/region coverage differs by service; source-data coverage must not be confused with service coverage.
- Health-care facility WASH is not household drinking-water coverage and must not be merged with AquaSignal's groundwater data.
- The 2026 report PDF has a CC BY-NC-SA 3.0 IGO notice; cite and summarize, do not copy tables/figures into the public repository. The country dataset is listed CC BY 3.0 IGO.
- No composite score or causal health-outcome claim is made.

## Next steps

1. Retrieve the official country XLSX, calculate SHA-256, inventory sheets/columns and preserve the source workbook's license/attribution.
2. Reproduce the Georgia 2025 rows from workbook bytes and reconcile any differences with the PDF Annex 3.
3. Compare service-specific country coverage with JMP/GLAAS indicators while preserving reference years and denominators.
4. Identify where data gaps are concentrated and assess the feasibility of facility-level validation; do not create a composite score.

## Sources

- UNICEF Data — WASH in health-care facilities: https://data.unicef.org/topic/water-and-sanitation/wash-in-health-care-facilities/
- WHO/UNICEF JMP 2026 report PDF: https://cdn.who.int/media/docs/default-source/wash-documents/jmp/jmp-2026-wash-hcf-launch-version.pdf?download=true&sfvrsn=ac3fe34d_3
- WHO/UNICEF JMP 2026 country XLSX (not retrieved): https://data.unicef.org/wp-content/uploads/2017/07/JMP-WASH-in-health-care-facilities-2026-data-by-country.xlsx
- Georgia HCF WASH child study: NOEMA-2026-079.
