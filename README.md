# The Fringe Effect: where Bangalore Urban district lost and gained greenness, 2015–2025

**[Live dashboard](https://the-fringe-effect-muxy7wgdmqfabg4oytfp4p.streamlit.app/)**

A short remote-sensing case study of Bangalore Urban district (2,181.5 km²). I wanted to know where the land lost greenness between January–April 2015 and January–April 2025, where it gained it, and how that changes with distance from the city centre. Then I asked two smaller questions of the same map. Where does the loss fall against the municipal boundary? And what would a "no net loss" rule for urban green space need in order to see it?

Earlier work on Bangalore classified land use in 1 km circles and four directions within the 741 km² of Greater Bangalore, from 1973 to 2010, and found the city growing outward from its core (Ramachandra et al., 2012). This study looks at the decade after, over the whole district, with a change measure that carries its own noise level and uncertainty, and lays the result against the administrative map.

The study was revised in December 2026 after a review. The section "What I changed in December 2026" lists every change.

![poster](outputs/fringe_effect_poster.png)

## Answer

The loss is concentrated in a band 10–20 km from the centre. 80% of all greenness loss lies 10–25 km out. In the 15–20 km ring, 11.5% of the land lost greenness beyond the noise level (95% interval 9.7–13.5%), and in the 10–15 km ring 10.2% (8.4–12.1%), against 2.5% expected by chance. The band sits at the same distance for three different centre points and four ring widths. It is not an even ring. It is strongest to the east and north-east (24.2% of the land to the east at 15–20 km, against 5.9% to the south). The inner city barely changed. Beyond 20 km gains are larger than losses, but those rings are only partly inside the district and that is where a wetter season shows most. Open water in the dry season doubled, from 13.3 to 28.8 km².

How large the loss is depends on the noise level it is judged against. With a noise band set on vegetation instead of the built-up core, the shares fall by about 60%, and the 10–20 km band is still where they are highest.

| Distance from the centre | 0–5 | 5–10 | 10–15 | 15–20 | 20–25 | 25–30 | 30–35 | 35–40 km |
|---|---|---|---|---|---|---|---|---|
| Greenness loss, % of ring | 2.5 | 5.4 | 10.2 | **11.5** | 7.2 | 5.5 | 4.0 | 6.5 |
| 95% interval | 1.9–3.3 | 4.3–6.6 | 8.4–12.1 | 9.7–13.5 | 5.9–8.7 | 4.1–7.1 | 2.9–5.1 | 4.4–8.6 |
| Greenness gain, % of ring | 2.9 | 4.5 | 6.1 | 6.8 | 9.1 | 13.5 | 10.3 | 9.8 |
| Share of the full ring inside the district, % | 100 | 100 | 100 | 99 | 73 | 33 | 10 | 2 |

## How I measured it

1. **One sensor, one season.** Landsat 8 Collection 2 Level-2 surface reflectance for January–April 2015 and January–April 2025, with the same cloud, shadow and saturation mask and a median composite (`scripts/00_gee_export.js`). Every pixel of the district has at least one clear view in both years (median 6 in 2015, 8 in 2025).
2. **Radiometric matching.** The 2025 composite is slightly darker than the 2015 one, even over unchanged city blocks. I match 2015 to 2025 band by band on pseudo-invariant pixels (Schott et al., 1988). These are 73,964 pixels that Dynamic World labels solidly built-up in 2025, in the inner 5 km. The fit is a reduced major axis, which keeps the spread of each band.
3. **A noise band.** The change in NDVI (Tucker, 1979) on those same core pixels shows how much two composites differ when little changes. 95% of them lie between −0.164 and +0.146. A pixel elsewhere counts as greenness loss or gain only outside that band. The reference pixels are chosen from the 2025 label, so they are assumed, not shown, to be unchanged.
4. **Rings.** I count loss and gain in 5 km rings around Vidhana Soudha.
5. **What the changed ground is now.** Dynamic World (Brown et al., 2022) gives the 2025 land-cover label of each changed pixel. There is no label for 2015 in this version, so it describes the 2025 state only.
6. **Open water.** Water is counted where MNDWI > 0 (Xu, 2006) in each year.

I run the whole analysis with one command, `python run_all.py`, on the three exported tifs in `data/`. The two Landsat tifs are about 60 MB each, so `data/` is not in the repository. `scripts/00_gee_export.js` exports them again from Earth Engine.

## How I checked it

- **The peak does not depend on where the centre is or how wide the rings are.** With Vidhana Soudha, Majestic or MG Road as the centre, and rings of 2, 3, 5 or 10 km, the highest loss is always at 14–16, 15–18, 15–20 or 10–20 km (`outputs/peak_by_centre_and_width.csv`).
- **The loss is directional.** At 15–20 km it is 24.2% to the east, 12.3% to the north-east and 12.9% to the south-east, against 5.9% to the south and 7.3% to the west (`outputs/loss_by_sector.csv`).
- **Method choices barely move the profile.** Without radiometric matching, or with a 7.5 km core, the shares change by less than one point. With a stricter 1–99% band every share roughly halves and the peak stays at 15–20 km (`outputs/rings_variants.csv`).
- **The noise band is the weak point.** It is set on built-up pixels. Vegetation varies more between two seasons than concrete does. Among pixels that are uniform cropland or open vegetation in 2025, 7.1% fall below the band and 7.2% above it. Among uniform tree pixels the median NDVI rose by 0.054, and 14.6% count as gain (`outputs/class_noise.csv`). If the band is set on those cropland pixels instead (−0.260 to +0.210), loss in the 10–15 and 15–20 km rings is 4.2% and 4.3%, against 0.8% in the inner 5 km. That band is too wide, because some of those pixels really changed, so the true shares lie between the two versions.
- **The inner 5 km sits at the chance level largely by construction.** The reference pixels make up most of that ring (66.6 of its 78.5 km²), so its 2.5% is not an independent check.
- **The changed ground in 2025.** 66% of the ground that lost greenness is built-up in 2025. That is only a little above the 60% of the whole district that is built-up, and in the 10–15 km ring it is below the ring's own share (80% against 84%). Without a land-cover label for 2015 this cannot show that the loss was building. 17.4 km² of the loss is ground that is open water in 2025, mostly lake beds that had vegetation in the 2015 dry season.

## How sure the band is

Neighbouring pixels are not independent. A new layout or a quarry covers many of them at once, so if I count 30 m pixels as separate draws, the ring shares look far more precise than they are. I resample square blocks of 1.5 km within each ring, 1,000 times, and in each draw I also resample the reference pixels in blocks and set the noise band again. The intervals in the first table come from this joint resampling (a spatial block bootstrap, after Künsch, 1989, and Lahiri, 2003). The code is in `scripts/04_policy_checks.py` and the intervals in `outputs/ring_ci.csv`.

- The rings inside 10 km and from 20 to 35 km are clearly below the 10–20 km band.
- The 15–20 km ring has the highest share, but its interval overlaps that of the 10–15 km ring. The data support a band at 10–20 km, not a peak in one ring.
- These intervals cover sampling and the noise band. They do not cover the choice of what the band is set on, which is the larger uncertainty (previous section).

## Where the loss falls against the municipal boundary

The Bruhat Bengaluru Mahanagara Palike (BBMP) was the municipal corporation, with 198 wards and 711.6 km² in this map. It ran civic services inside its boundary. It was not the planning authority. Under the Karnataka Town and Country Planning Act, the Bangalore Development Authority (BDA) is the Local Planning Authority for Bangalore (CLPR, 2018). Its local planning area of about 1,219.5 km² covers BBMP and 251 villages around it (BDA, Revised Master Plan 2015). So the BBMP line separates municipal administration, not planning. I measure each pixel's signed distance to that line (`outputs/bbmp_edge.csv`, `outputs/bbmp_edge.png`).

| Distance from the BBMP boundary (km) | −6 to −4 | −4 to −2 | −2 to 0 | 0 to 2 | 2 to 4 | 4 to 6 | 6 to 8 |
|---|---|---|---|---|---|---|---|
| Greenness loss, % of land | 7.3 | 10.0 | 10.8 | **13.3** | 10.7 | 7.4 | 6.0 |
| 95% interval | 6.0–8.8 | 8.1–12.5 | 9.4–12.2 | 11.5–15.3 | 9.7–11.8 | 6.5–8.4 | 5.2–6.7 |

Negative distances are inside BBMP.

- The loss is highest in the 2 km just outside the boundary (13.3%), but the interval overlaps that of the 2 km just inside (10.8%). The boundary sits inside the high-loss band rather than marking its edge.
- 56% of all greenness loss lies within 4 km of the boundary on either side, a band that covers 40% of the district.
- BBMP holds 32.4% of the district's land and the same 32.4% of its greenness loss. The loss is spread across the line in proportion to area, so "two-thirds of it lies outside BBMP" describes the district, not the loss.
- At the same distance from the centre there is no consistent jump at the boundary. At 12–14 km, land outside lost more (14.6% [10.4–20.2] against 9.4% [8.0–11.1]). At 16–20 km, the outer wards inside BBMP lost more (18.4% [14.0–23.4] and 22.6% [16.7–29.9] against 10.0%), on small areas (`outputs/bbmp_same_distance.csv`).

This is a comparison, not an estimate of what municipal status does, because the boundary was drawn around places that were already urbanising. Since 15 May 2025 the Greater Bengaluru Governance Act, 2024 has replaced the BBMP Act, and a notification of 2 September 2025 divided the former BBMP area into five corporations under the Greater Bengaluru Authority (Government of Karnataka, 2025). The planning boundary that would matter most here, the BDA's local planning area, is not in this study as a map. Comparing loss inside and outside it is the next step.

## Measuring a "no net loss" rule

The EU's Nature Restoration Regulation (Regulation (EU) 2024/1991, Article 8) requires each Member State to have no net loss in the total national area of urban green space and of urban tree canopy cover in urban ecosystem areas by 31 December 2030 compared with 2024, and an increasing trend after that. Urban green space there includes trees, shrubs, grassland, ponds and watercourses. This case study is not that measure, but it shows three things such a measure has to handle.

- **A net figure hides where the change is.** In this district, loss (175.9 km²) and gain (172.6 km²) leave a net change of −3.3 km², close to zero, while the 10–20 km band lost greenness on 10.9% of its land, which is 15.1% of the land that was vegetated there in 2015 (NDVI above 0.3).
- **The noise level decides the size.** Set on built-up pixels or on cropland, the same data give shares that differ by more than half. A monitoring rule has to say what its noise level is set on.
- **Definitions matter.** NDVI greenness includes cropland, which the Regulation does not count, and the lake beds that flooded count as loss here although open water is urban green space under the Regulation.

## Limits

- **Two dates, not a trend.** Vegetation follows the preceding monsoon. A single pair of dry seasons cannot separate building from a wetter or drier year. Annual composites for 2014–2025, and rainfall for each monsoon, would test whether the loss persists (`scripts/05_gee_extra_exports.js` exports both).
- **No accuracy assessment.** The loss and gain maps have not been checked against high-resolution imagery. A stratified random sample of about 300 points, read on historical imagery, would give area estimates with intervals.
- **The noise band is set on built-up land**, so it is too narrow for vegetation (see "How I checked it").
- **One land-cover date.** Dynamic World for 2025 only. A label for 2016 would show directly how much vegetated ground became built-up.
- **The district cuts the city.** The rings beyond 20 km are only partly inside the district, mostly to the south and west, and growth to the east and north continues into Bengaluru Rural.
- **Scene dates are not recorded** in the export, so the two composites may weight early and late dry season differently.
- **30 m pixels.** Small plots and narrow roads are mixed with their surroundings.

## What I changed in December 2026

- The noise band is now described as an assumption, and its weakness on vegetation is measured (`outputs/class_noise.csv`) with a second, wider band as a check.
- Intervals now resample the noise band as well as the blocks.
- The peak is tested against three centres and four ring widths, and the loss by direction is reported. "The loss forms a ring" is replaced by "a band, strongest to the east and north-east".
- The rings beyond 20 km are marked as partly outside the district.
- "Loss means building" is withdrawn. The 2025 label is now set against the built-up share of the district and of each ring.
- "Lost more than a tenth of its green cover" now says what the tenth is a share of.
- "A district-level no net loss check would pass" is replaced by the net figure (−3.3 km²).
- The boundary section no longer calls BBMP a planning boundary, and names the BDA as the planning authority.
- The NRR is described as the Regulation states it.
- Maps now show the BBMP boundary, a scale bar, a north arrow and data credits. Every interval on every chart means the same thing.

## My first version, and why I replaced it

My first version compared two separate K-means classifications, Landsat 8 at 30 m for 2015 and Sentinel-2 at 10 m for 2025, each labelled by eye. It reported sparse vegetation falling 53% and dense vegetation rising 52%. That design could not support those numbers, for four reasons.

- About 503 of the 552 km² "loss" came from relabelling one 2015 cluster.
- Clusters from two sensors do not mean the same thing.
- Cluster ID 0 was treated as cloud NoData although it was one of the eight clusters.
- The "resolution-matched" check resampled the 10 m map, so it could not test resolution.

This version uses one sensor, one season and no classification of 2015 at all.

## Files

- `scripts/00_gee_export.js`: Earth Engine export of the two Landsat 8 composites and the Dynamic World labels
- `scripts/05_gee_extra_exports.js`: annual NDVI 2014–2025, scene dates, monsoon rainfall and a 2016 Dynamic World label, for the next step
- `scripts/01_prepare.py`: clip to the district, indices, true-colour previews
- `scripts/02_change.py`: radiometric matching, noise band, rings, variants, class noise, water, `outputs/summary.json`
- `scripts/04_policy_checks.py`: joint block-bootstrap intervals, and loss by distance to the BBMP boundary with intervals
- `scripts/05_shape_checks.py`: peak by centre and ring width, loss by direction
- `scripts/03_figures.py`: maps, ring profile, poster, interactive plots
- `dashboard/`: Streamlit app that reads `outputs/`
- `boundary/`: Bangalore Urban district (FAO GAUL level 2), and the 198 BBMP wards in force 2010–2023 (`BBMP_wards_2012.geojson`, from datameet's Municipal_Spatial_Data, CC BY-SA 2.5 India)

## References

- Bangalore Development Authority. (2007). *Revised Master Plan 2015, Bangalore*. Local Planning Area of 1,219.50 km² including BBMP and 251 villages. Summary at [housing.com](https://housing.com/news/bangalore-master-plan-2031-highlights-zones-objections/).
- Brown, C. F., Brumby, S. P., Guzder-Williams, B., et al. (2022). Dynamic World, near real-time global 10 m land use land cover mapping. *Scientific Data*, 9, 251. [https://doi.org/10.1038/s41597-022-01307-4](https://doi.org/10.1038/s41597-022-01307-4)
- Centre for Law and Policy Research. (2018). *Who should plan for the city?* Briefing note on Section 81B of the Karnataka Town and Country Planning Act. [clpr.org.in (PDF)](https://clpr.org.in/wp-content/uploads/2018/02/CLPR-Briefing-Note-Who-Should-Plan-for-the-City.pdf)
- datameet. (n.d.). *Municipal_Spatial_Data: Bangalore BBMP ward boundaries* [Data set]. GitHub. [github.com/datameet/Municipal_Spatial_Data](https://github.com/datameet/Municipal_Spatial_Data)
- FAO. (2015). *Global Administrative Unit Layers (GAUL), level 2*. Accessed through Google Earth Engine.
- Gorelick, N., Hancher, M., Dixon, M., Ilyushchenko, S., Thau, D., & Moore, R. (2017). Google Earth Engine: Planetary-scale geospatial analysis for everyone. *Remote Sensing of Environment*, 202, 18–27. [https://doi.org/10.1016/j.rse.2017.06.031](https://doi.org/10.1016/j.rse.2017.06.031)
- Government of Karnataka. (2025). *Greater Bengaluru Governance Act, 2024*, in force from 15 May 2025; final notification of five city corporations, 2 September 2025. Bill summary at [PRS Legislative Research](https://prsindia.org/bills/states/the-greater-bengaluru-governance-bill-2024).
- Künsch, H. R. (1989). The jackknife and the bootstrap for general stationary observations. *The Annals of Statistics*, 17(3), 1217–1241. [https://doi.org/10.1214/aos/1176347265](https://doi.org/10.1214/aos/1176347265)
- Lahiri, S. N. (2003). *Resampling Methods for Dependent Data*. Springer. [https://doi.org/10.1007/978-1-4757-3803-2](https://doi.org/10.1007/978-1-4757-3803-2)
- Ramachandra, T. V., Aithal, B. H., & Sanna, D. D. (2012). Insights to urban dynamics through landscape spatial pattern analysis. *International Journal of Applied Earth Observation and Geoinformation*, 18, 329–343. [eprints.iisc.ac.in](https://eprints.iisc.ac.in/44913)
- Regulation (EU) 2024/1991 of the European Parliament and of the Council of 24 June 2024 on nature restoration and amending Regulation (EU) 2022/869. *Official Journal of the European Union*, L 2024/1991, 29 July 2024. [https://eur-lex.europa.eu/eli/reg/2024/1991/oj](https://eur-lex.europa.eu/eli/reg/2024/1991/oj)
- Schott, J. R., Salvaggio, C., & Volchok, W. J. (1988). Radiometric scene normalization using pseudoinvariant features. *Remote Sensing of Environment*, 26(1), 1–16. [https://doi.org/10.1016/0034-4257(88)90116-2](https://doi.org/10.1016/0034-4257%2888%2990116-2)
- Tucker, C. J. (1979). Red and photographic infrared linear combinations for monitoring vegetation. *Remote Sensing of Environment*, 8(2), 127–150. [https://doi.org/10.1016/0034-4257(79)90013-0](https://doi.org/10.1016/0034-4257%2879%2990013-0)
- U.S. Geological Survey. *Landsat 8 Collection 2 Level-2 Science Products*. Accessed through Google Earth Engine (`LANDSAT/LC08/C02/T1_L2`).
- Xu, H. (2006). Modification of normalised difference water index (NDWI) to enhance open water features in remotely sensed imagery. *International Journal of Remote Sensing*, 27(14), 3025–3033. [https://doi.org/10.1080/01431160600589179](https://doi.org/10.1080/01431160600589179)

## Declarations

A one-page statement is in [`FE_Declarations.pdf`](FE_Declarations.pdf) (text version: [`FE_Declarations.md`](FE_Declarations.md)). The short version:

- I did this study on my own, with no funding and no competing interests.
- It uses only satellite images and administrative boundaries, so no people or personal data are involved.
- The first version of the study was withdrawn and replaced; why is explained above and in the statement.
- I used Claude (Anthropic) to cross-check figures between the report, dashboard and outputs, to help with script errors, and to point out unclear sentences and punctuation in what I wrote. For the November 2026 sections on the intervals, the BBMP boundary and the "no net loss" rule, it also helped find the sources, ran the first version of those calculations and drafted text that I checked and edited. The method and the reading of the results are my own.

## Author

Sakshi D. Maske · CC BY 4.0
