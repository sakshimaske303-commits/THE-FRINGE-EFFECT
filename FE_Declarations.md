# THE FRINGE EFFECT: Declarations

**The Fringe Effect: where Bangalore Urban district lost and gained greenness, 2015–2025**

Sakshi D. Maske · ORCID [0009-0002-5683-5966](https://orcid.org/0009-0002-5683-5966)

Short case study · Code: [github.com/sakshimaske303-commits/THE-FRINGE-EFFECT](https://github.com/sakshimaske303-commits/THE-FRINGE-EFFECT) · [Live dashboard](https://the-fringe-effect-muxy7wgdmqfabg4oytfp4p.streamlit.app/)

## Main points

- Between January–April 2015 and January–April 2025, the greenness loss in Bangalore Urban district is concentrated 10–20 km from the centre. In the 15–20 km ring 11.5% of the land lost greenness (95% interval 9.7–13.5%), against 2.5% expected by chance. The band holds for three centre points and four ring widths, and is strongest to the east and north-east.
- With a noise band set on vegetation instead of built-up land the shares fall by about 60%, and the band stays where it is.
- The inner city hardly changed. Beyond 20 km gains are larger than losses, but those rings are only partly inside the district. Loss and gain nearly cancel overall (net −3.3 km²).
- Loss is highest just outside the BBMP municipal boundary (13.3%), but BBMP's share of the loss equals its share of the land (32.4%).

## The first version was wrong

This is the second version of the study, and I replaced the first one entirely. It compared two separate K-means classifications from two sensors, labelled by eye, and reported a 53% fall in sparse vegetation and a 52% rise in dense vegetation. Those numbers did not hold. Most of the "loss" came from relabelling a single 2015 cluster, clusters from different sensors cannot be compared, one real cluster had been treated as cloud, and the resolution check could not test resolution. The current version uses one sensor, one season and no 2015 classification. The details are in the report.

## Data and what is in the repository

The analysis uses Landsat 8 surface reflectance and Dynamic World land cover, both exported from Google Earth Engine, the FAO GAUL boundary of Bangalore Urban district, and the 198-ward BBMP boundary from datameet's Municipal_Spatial_Data (CC BY-SA 2.5 India). The scripts, the outputs and the dashboard are in the repository. The three exported images are not, because of their size: `scripts/00_gee_export.js` recreates them in Earth Engine, and `python run_all.py` then rebuilds every number and figure. My text, figures and outputs are shared under CC BY 4.0. The satellite and boundary data remain under their providers' own terms.

## Funding, interests and ethics

Nobody paid for this work and I have no competing interests. It only uses satellite images and administrative boundaries, so there were no people involved and no ethics approval to seek.

## About the AI tool

I used Claude (Anthropic) for a few routine jobs here. When I rebuilt the study, I had it compare the ring percentages and areas in the report, the dashboard and the portfolio page with `outputs/summary.json`, so that nothing from the old version was left behind. I also asked it for help when a script threw an error I could not place. I wrote the report. I asked the tool to tell me where a sentence was hard to follow or too technical, where something was missing, and where the punctuation was off, and then I made the changes I agreed with. For the sections added in November 2026 (how sure the ring is, who governs the frontier, and measuring a "no net loss" rule), it also helped me find the ward boundary and the policy sources, ran the first version of the boundary and bootstrap calculations, and drafted text that I checked against the outputs and the sources and edited. It did not choose the method, run the Earth Engine export or decide what the results mean.

## Author

All of the work, from the question to the dashboard, was done by me alone.
