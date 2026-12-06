# Research Design - .IN 2030 (Stage 1 output)

## 1. Problem and rationale
.IN ranks in the top ten ccTLDs by registrations (DNIB Q3 2026) yet shows low density per capita and a flat
count since late 2024, while NIXI and MeitY state an ambition for double-digit growth (S13). Public evidence on
.IN's security, abuse mitigation and Universal Acceptance performance is limited, which hinders evidence-based
planning. This project assembles a transparent public-data evidence base and proposes a measurable roadmap.

## 2. Scope boundaries
In scope: the .IN ccTLD (and .bharat/IDN context) as managed by the NIXI .IN Registry. Out of scope: IXP
operations and IRINN (IPv4/IPv6 number resources), which are separate NIXI functions; they appear only as context
(e.g., NIXI's stated IPv6 figure). No internal registry data is used or claimed.

## 3. Research questions
RQ1. How has .IN grown relative to peer ccTLDs, and how dense is the namespace relative to population?
RQ2. What public indicators exist for IDN adoption and Universal Acceptance, and what do peers' experiences suggest?
RQ3. What public DNS-security (DNSSEC, resilience) evidence exists for .IN versus peers?
RQ4. What abuse-mitigation and transparency practices are documented for .IN and peers?
RQ5. Which realistic, measurable priorities should a 2030 roadmap contain, given RQ1-RQ4 and data gaps?

## 4. Comparator selection (7 registries including .IN)
| ccTLD | Why included |
|---|---|
| .cn | Only comparable-population namespace; scale and IDN reference |
| .jp | Registry with exact, regularly published statistics and IDN data |
| .kr | Public reporting of registrar oversight; Hangul IDN history |
| .au | Large Asia-Pacific ccTLD in same DNIB top-10 |
| .sg | Regional hub; published monthly statistics |
| .nl | Global benchmark for DNSSEC incentives and registrar scorecards |
Context-only (scale chart): .de .uk .ru .br .fr .eu. Selection was driven by relevance and data availability.

## 5. Method
1. Evidence collection from the hierarchy: registry/government primary -> IANA/ICANN/APNIC/CENTR/APTLD -> industry
   statistics (DNIB) -> trade press (flagged secondary).
2. Dataset construction with source_id, basis (reported/derived), as-of date, confidence.
3. Comparability controls: reference date 30 Sep 2026, +/-120-day tolerance flag; consistent definitions noted.
4. Indicators: registrations, CAGR over stated windows, registrations per 1,000 people, IDN share (.jp), DS/secure-delegation
   status, documented governance practices.
5. Roadmap derived by mapping gaps to KPIs with baselines; targets labelled as proposals; scenario model is illustrative.

## 6. Known limitations
- NIXI publishes rounded annual 'over' figures; DNIB (via ZookNIC) is rounded to 0.1M. Trend statements are indicative.
- Observation dates differ across registries; density uses approximate population; ccTLDs include foreign registrants.
- No public .IN data found for second-level DNSSEC rate, IDN counts, UA readiness, renewal or abuse statistics.
- Several figures come from secondary sources (S06, S09, S10, S15) and should be re-verified against primary pages.

## 7. Remaining work plan
Stage 2b: close data gaps (APNIC Labs DNSSEC by economy; registry annual reports for .au/.cn/.nl history; UASG material;
IANA IDN ccTLD list; .IN registrar list). Stage 3: expand comparison. Stage 5: project report. Stage 6: IEEE-format paper
(assess after gap closure). Stage 7: slides. Items needing the student/mentor: permission to share aggregate .IN
statistics; college report format; certificate/declaration wording; real dashboard screenshots after local run.
