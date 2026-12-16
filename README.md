# The Fringe Effect: where Bengaluru lost and gained greenness, 2015–2025

**[Live dashboard](https://the-fringe-effect-muxy7wgdmqfabg4oytfp4p.streamlit.app/)**

A short remote-sensing case study of Bangalore Urban district (2,181.5 km²). I wanted to know where the land lost its green cover between 2015 and 2025, where it gained it, and how that changes with distance from the city centre. Then I asked two policy questions of the same map. Who governs the ground where the loss happens? And what would a "no net loss" rule for urban green space need in order to see it?

![poster](outputs/fringe_effect_poster.png)

## Answer

The loss forms a ring. 80% of all greenness loss lies 10–25 km from the centre. It peaks in the 15–20 km ring, where 11.5% of the land lost greenness beyond the noise level (95% interval 10.5–12.6%), against 2.5% expected by chance. The 10–15 km ring (10.2%, 9.0–11.5%) is not clearly lower, so the peak is a 10–20 km band. Two-thirds of all the ground that lost greenness is built-up in 2025. The loss is highest in the 2 km just outside the municipal (BBMP) boundary, and two-thirds of it lies outside that boundary. The inner city barely changed. Beyond 20 km, gains outweigh losses. Open water in the dry season doubled, from 13.3 to 28.8 km².

| Distance from the centre | 0–5 | 5–10 | 10–15 | 15–20 | 20–25 | 25–30 | 30–35 | 35–40 km |
|---|---|---|---|---|---|---|---|---|
| Greenness loss, % of ring | 2.5 | 5.4 | 10.2 | **11.5** | 7.2 | 5.5 | 4.0 | 6.5 |
| Greenness gain, % of ring | 2.9 | 4.5 | 6.1 | 6.8 | 9.1 | **13.5** | 10.3 | 9.8 |
| Loss that is built-up in 2025, % | 89 | 72 | 80 | 72 | 49 | 45 | 39 | 33 |

## How I measured it

1. **One sensor, one season.** I use Landsat 8 surface reflectance for January–April 2015 and January–April 2025, with the same cloud mask and median composite (`scripts/00_gee_export.js`). The study area is fully covered in both years.
2. **Radiometric matching.** The 2025 composite is slightly darker than the 2015 one, even over unchanged city blocks. I match 2015 to 2025 band by band on pseudo-invariant pixels (Schott et al., 1988). These are 73,964 pixels that are solidly built-up in the inner 5 km. The fit is a reduced major axis, which keeps the spread of each band.
3. **A noise floor from ground that did not change.** The change in NDVI (Tucker, 1979) in those same core pixels shows how much two composites differ when nothing happens. 95% of them lie between −0.16 and +0.15. A pixel elsewhere counts as greenness loss or gain only outside that band. By construction, 2.5% of unchanged land falls on each side by chance.
4. **Rings.** I count loss and gain in 5 km rings around Vidhana Soudha.
5. **What the changed ground is now.** Dynamic World (Brown et al., 2022) gives the 2025 land-cover label of each changed pixel. I use it only to describe the 2025 state, never for 2015.
6. **Open water.** Water is counted where MNDWI > 0 (Xu, 2006) in each year.

I run the whole analysis with one command, `python run_all.py`, on the three exported tifs in `data/`. The two Landsat tifs are about 60 MB each, so `data/` is not in the repository. `scripts/00_gee_export.js` exports them again from Earth Engine.

## How I checked it

- **The core behaves as it should.** In the inner 5 km, loss is 2.5% and gain 2.9%, the chance level. This is partly by construction, because the band is set on that same core.
- **Method choices do not move the ring.** The loss profile barely changes with or without radiometric matching, or with a 7.5 km core instead of 5 km. With a stricter 1–99% band, every value roughly halves (chance is then 1%), but the peak stays at 15–20 km. All four versions are in `outputs/rings_variants.csv`.
- **Loss means building.** 66% of the ground that lost greenness is built-up in 2025, 17% is open vegetation or cropland, and 11% is water. These are lake beds that had vegetation in January–April 2015 and were under water in 2025.

## How sure the ring is

Neighbouring pixels are not independent. A new layout or a quarry covers many of them at once, so if I count 30 m pixels as separate draws, the ring shares look far more precise than they are. I resample square blocks of 1.5 km within each ring, 2,000 times. This is a block bootstrap (Künsch, 1989). The code is in `scripts/04_policy_checks.py` and the intervals in `outputs/ring_ci.csv`.

| Distance from the centre | 0–5 | 5–10 | 10–15 | 15–20 | 20–25 | 25–30 | 30–35 | 35–40 km |
|---|---|---|---|---|---|---|---|---|
| Greenness loss, % of ring | 2.5 | 5.4 | 10.2 | 11.5 | 7.2 | 5.5 | 4.0 | 6.5 |
| 95% interval | 2.1–3.1 | 4.5–6.4 | 9.0–11.5 | 10.5–12.6 | 6.4–8.1 | 4.5–6.6 | 3.3–4.7 | 4.7–8.1 |

- The inner 5 km sits at the chance level, and the rings inside 10 km and beyond 20 km are clearly below the 10–20 km band.
- The 15–20 km ring has the highest share, but its interval overlaps that of the 10–15 km ring. The data support a peak band at 10–20 km, not a peak in one ring.
- With 3 km blocks the intervals widen a little (for 15–20 km, 9.9–13.2%) and the reading does not change.

## Who governs the frontier

Distance from Vidhana Soudha is geography. The boundary of the municipal corporation, the Bruhat Bengaluru Mahanagara Palike (BBMP), is governance. Inside it the corporation runs the city. Outside it the land falls under village panchayats, smaller towns and other planning bodies. I use the 198-ward BBMP map that applied from 2010 to 2023 (711.6 km²) and measure each pixel's distance to its edge (`outputs/bbmp_edge.csv`, `outputs/bbmp_edge.png`).

| Distance from the BBMP boundary (km) | −6 to −4 | −4 to −2 | −2 to 0 | 0 to 2 | 2 to 4 | 4 to 6 | 6 to 8 |
|---|---|---|---|---|---|---|---|
| Greenness loss, % of land | 7.3 | 10.0 | 10.8 | **13.3** | 10.7 | 7.4 | 6.0 |

Negative distances are inside BBMP.

- Loss is highest in the 2 km just outside the boundary: 13.3%, against 10.8% in the 2 km just inside.
- 56% of all greenness loss lies within 4 km of the boundary on either side, a band that covers 40% of the district.
- BBMP covers 32.4% of the district's land and holds the same 32.4% of its greenness loss, so two-thirds of the loss lies outside the corporation.
- At the same distance from the centre there is no consistent jump at the boundary. At 12–14 km, land outside lost more (14.6% against 9.4%). At 16–20 km, the outer wards inside BBMP lost more (18–23% against 10%) (`outputs/bbmp_same_distance.csv`).

So the frontier straddles the municipal boundary rather than stopping at it. This is a comparison, not an estimate of what municipal status does, because the boundary was drawn around places that were already urbanising. What it does show is where the loss falls administratively. Under the Greater Bengaluru Governance Act, 2024, in force from May 2025, the Greater Bengaluru Authority takes over planning for the former BBMP area, divided among several corporations. A plan or a monitoring rule that stops at that line would leave out two-thirds of the greenness loss measured here.

## Measuring a "no net loss" rule

The EU's Nature Restoration Regulation (Regulation (EU) 2024/1991) requires member states to ensure no net loss of urban green space and urban tree canopy cover by 31 December 2030 compared with 2024, followed by an increasing trend, with progress measured every six years. A target like this is only as good as its measurement. This case study shows three things that measurement has to handle.

- **Net figures hide where the change is.** In this district, loss (175.9 km²) and gain (172.6 km²) almost cancel. A district-level "no net loss" check would pass, while the 10–20 km band lost more than a tenth of its green cover.
- **A noise floor.** Two composites of the same unchanged ground differ by up to about ±0.16 NDVI. Without a band set on ground that did not change, that noise is counted as loss or gain.
- **Gains are the least certain part.** Vegetation follows the season's rain, so a greener year can look like new green space. 42% of the gain pixels here are built-up in 2025.

## Limits

- **The noise band comes from built-up pixels.** Vegetation responds more to rainfall from year to year than concrete does. So the gains in the outer rings are the least certain result. Part of them can be a greener season rather than more trees. 42% of the gain pixels are built-up in 2025, which points to gardens and trees maturing inside settlements, or to Dynamic World calling mixed suburbs built-up.
- **Two dates, not a trend.** Water depends on the preceding monsoon, so the doubling of open water is a statement about January–April 2025 against January–April 2015, not about lake area in general.
- **Greenness is not land use.** NDVI loss shows that vegetation signal disappeared. Dynamic World's 2025 label shows what is there now. There is no field validation.
- **30 m pixels.** Small plots and narrow roads are mixed with their surroundings.

## My first version, and why I replaced it

My first version compared two separate K-means classifications, Landsat 8 at 30 m for 2015 and Sentinel-2 at 10 m for 2025, each labelled by eye. It reported sparse vegetation falling 53% and dense vegetation rising 52%. That design could not support those numbers, for four reasons.

- About 503 of the 552 km² "loss" came from relabelling one 2015 cluster.
- Clusters from two sensors do not mean the same thing.
- Cluster ID 0 was treated as cloud NoData although it was one of the eight clusters.
- The "resolution-matched" check resampled the 10 m map, so it could not test resolution.

This version uses one sensor, one season and no classification of 2015 at all.

## Files

- `scripts/00_gee_export.js`: Earth Engine export of the two Landsat 8 composites and the Dynamic World labels
- `scripts/01_prepare.py`: clip to the district, indices, true-colour previews
- `scripts/02_change.py`: radiometric matching, core noise band, rings, variants, water, `outputs/summary.json`
- `scripts/03_figures.py`: maps, ring profile, poster, interactive plots
- `scripts/04_policy_checks.py`: block-bootstrap intervals for the ring shares, and loss by distance to the BBMP boundary
- `dashboard/`: Streamlit app that reads `outputs/`
- `boundary/`: Bangalore Urban district (FAO GAUL level 2), and the 198 BBMP wards in force 2010–2023 (`BBMP_wards_2012.geojson`, from datameet's Municipal_Spatial_Data, CC BY-SA 2.5 India)

## References

- datameet. (n.d.). *Municipal_Spatial_Data: Bangalore BBMP ward boundaries* [Data set]. GitHub. [github.com/datameet/Municipal_Spatial_Data](https://github.com/datameet/Municipal_Spatial_Data)
- Brown, C. F., Brumby, S. P., Guzder-Williams, B., et al. (2022). Dynamic World, near real-time global 10 m land use land cover mapping. *Scientific Data*, 9, 251. [https://doi.org/10.1038/s41597-022-01307-4](https://doi.org/10.1038/s41597-022-01307-4)
- Künsch, H. R. (1989). The jackknife and the bootstrap for general stationary observations. *The Annals of Statistics*, 17(3), 1217–1241. [https://doi.org/10.1214/aos/1176347265](https://doi.org/10.1214/aos/1176347265)
- Regulation (EU) 2024/1991 of the European Parliament and of the Council of 24 June 2024 on nature restoration and amending Regulation (EU) 2022/869. *Official Journal of the European Union*, L 2024/1991, 29 July 2024. [https://eur-lex.europa.eu/eli/reg/2024/1991/oj](https://eur-lex.europa.eu/eli/reg/2024/1991/oj)
- Schott, J. R., Salvaggio, C., & Volchok, W. J. (1988). Radiometric scene normalization using pseudoinvariant features. *Remote Sensing of Environment*, 26(1), 1–16. [https://doi.org/10.1016/0034-4257(88)90116-2](https://doi.org/10.1016/0034-4257%2888%2990116-2)
- Tucker, C. J. (1979). Red and photographic infrared linear combinations for monitoring vegetation. *Remote Sensing of Environment*, 8(2), 127–150. [https://doi.org/10.1016/0034-4257(79)90013-0](https://doi.org/10.1016/0034-4257%2879%2990013-0)
- Xu, H. (2006). Modification of normalised difference water index (NDWI) to enhance open water features in remotely sensed imagery. *International Journal of Remote Sensing*, 27(14), 3025–3033. [https://doi.org/10.1080/01431160600589179](https://doi.org/10.1080/01431160600589179)

## Declarations

A one-page statement is in [`FE_Declarations.pdf`](FE_Declarations.pdf) (text version: [`FE_Declarations.md`](FE_Declarations.md)). The short version:

- I did this study on my own, with no funding and no competing interests.
- It uses only satellite images and administrative boundaries, so no people or personal data are involved.
- The first version of the study was withdrawn and replaced; why is explained above and in the statement.
- I used Claude (Anthropic) to cross-check figures between the report, dashboard and outputs, to help with script errors, and to point out unclear sentences and punctuation in what I wrote. For the November 2026 sections on the intervals, the BBMP boundary and the "no net loss" rule, it also helped find the sources, ran the first version of those calculations and drafted text that I checked and edited. The method and the reading of the results are my own.

## Author

Sakshi D. Maske · CC BY 4.0
