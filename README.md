# The Fringe Effect: where Bengaluru lost and gained greenness, 2015–2025

**[Live dashboard](https://the-fringe-effect-muxy7wgdmqfabg4oytfp4p.streamlit.app/)**

A short remote-sensing case study of Bangalore Urban district (2,181.5 km²). The question is simple: between 2015 and 2025, where did the land lose its green cover, where did it gain it, and how does that change with distance from the city centre?

![poster](outputs/fringe_effect_poster.png)

## Answer

The loss forms a ring. 80% of all greenness loss lies 10–25 km from the centre. It peaks in the 15–20 km ring, where 11.5% of the land lost greenness beyond the noise level, against 2.5% expected by chance. Two-thirds of that ground is built-up in 2025. The inner city barely changed. Beyond 20 km, gains outweigh losses. Open water in the dry season doubled, from 13.3 to 28.8 km².

| Distance from the centre | 0–5 | 5–10 | 10–15 | 15–20 | 20–25 | 25–30 | 30–35 | 35–40 km |
|---|---|---|---|---|---|---|---|---|
| Greenness loss, % of ring | 2.5 | 5.4 | 10.2 | **11.5** | 7.2 | 5.5 | 4.0 | 6.5 |
| Greenness gain, % of ring | 2.9 | 4.5 | 6.1 | 6.8 | 9.1 | **13.5** | 10.3 | 9.8 |
| Loss that is built-up in 2025, % | 89 | 72 | 80 | 72 | 49 | 45 | 39 | 33 |

## How I measured it

1. **One sensor, one season.** I use Landsat 8 surface reflectance for January–April 2015 and January–April 2025, with the same cloud mask and median composite (`scripts/00_gee_export.js`). The study area is fully covered in both years.
2. **Radiometric matching.** The 2025 composite is slightly darker than the 2015 one, even over unchanged city blocks. I match 2015 to 2025 band by band on pseudo-invariant pixels (Schott et al., 1988). These are 73,964 pixels that are solidly built-up in the inner 5 km. The fit is a reduced major axis, which keeps the spread of each band.
3. **A noise floor from ground that did not change.** NDVI change in those same core pixels shows how much two composites differ when nothing happens: 95% of them lie between −0.16 and +0.15. A pixel elsewhere counts as greenness loss or gain only outside that band. By construction, 2.5% of unchanged land falls on each side by chance.
4. **Rings.** I count loss and gain in 5 km rings around Vidhana Soudha.
5. **What the changed ground is now.** Dynamic World (Brown et al., 2022) gives the 2025 land-cover label of each changed pixel. I use it only to describe the 2025 state, never for 2015.
6. **Open water.** Water is counted where MNDWI > 0 (Xu, 2006) in each year.

I run the whole analysis with one command, `python run_all.py`, on the three exported tifs in `data/`.

## How I checked it

- **The core behaves as it should.** In the inner 5 km, loss is 2.5% and gain 2.9%, the chance level. This is partly by construction: the band is set on that same core.
- **Method choices do not move the ring.** The loss profile barely changes with or without radiometric matching, or with a 7.5 km core instead of 5 km. With a stricter 1–99% band, every value roughly halves (chance is then 1%), but the peak stays at 15–20 km. All four versions are in `outputs/rings_variants.csv`.
- **Loss means building.** 66% of the ground that lost greenness is built-up in 2025, 17% is open vegetation or cropland, and 11% is water: lake beds that carried vegetation in January–April 2015 and were under water in 2025.

## Limits

- **The noise band comes from built-up pixels.** Vegetation responds more to rainfall from year to year than concrete does. So the gains in the outer rings are the least certain result: part of them can be a greener season rather than more trees. 42% of the gain pixels are built-up in 2025, which points to gardens and trees maturing inside settlements, or to Dynamic World calling mixed suburbs built-up.
- **Two dates, not a trend.** Water depends on the preceding monsoon, so the doubling of open water is a statement about January–April 2025 against January–April 2015, not about lake area in general.
- **Greenness is not land use.** NDVI loss shows that vegetation signal disappeared. Dynamic World's 2025 label shows what is there now. There is no field validation.
- **30 m pixels.** Small plots and narrow roads are mixed with their surroundings.

## My first version, and why I replaced it

My first version compared two separate K-means classifications: Landsat 8 at 30 m for 2015 and Sentinel-2 at 10 m for 2025, each labelled by eye. It reported sparse vegetation falling 53% and dense vegetation rising 52%. That design could not support those numbers, for four reasons:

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
- `dashboard/`: Streamlit app that reads `outputs/`
- `boundary/`: Bangalore Urban district (FAO GAUL level 2)

## References

- Brown, C. F., Brumby, S. P., Guzder-Williams, B., et al. (2022). Dynamic World, near real-time global 10 m land use land cover mapping. *Scientific Data*, 9, 251.
- Schott, J. R., Salvaggio, C., & Volchok, W. J. (1988). Radiometric scene normalization using pseudoinvariant features. *Remote Sensing of Environment*, 26(1), 1–16.
- Tucker, C. J. (1979). Red and photographic infrared linear combinations for monitoring vegetation. *Remote Sensing of Environment*, 8(2), 127–150.
- Xu, H. (2006). Modification of normalised difference water index (NDWI) to enhance open water features in remotely sensed imagery. *International Journal of Remote Sensing*, 27(14), 3025–3033.

## Author

Sakshi D. Maske · CC BY 4.0
