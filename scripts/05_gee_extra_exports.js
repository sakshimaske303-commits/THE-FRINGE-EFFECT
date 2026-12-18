// The Fringe Effect: extra exports for the December 2026 revision.
// Run in the Earth Engine Code Editor, then press RUN on each task in the Tasks tab.
// Everything goes to the Google Drive folder FRINGE_EFFECT. Copy the files into data/.
//
// 1. FE_L8_annual_ndvi.tif   Jan-Apr median NDVI for every year 2014-2025 (one band per year),
//                           Landsat 8 only, the same cloud mask as 00_gee_export.js.
// 2. FE_L8_annual_nclear.tif number of clear Landsat 8 views per pixel for every year.
// 3. FE_scene_dates.csv      every Landsat 8 scene used in 2015 and 2025, with its date and cloud cover.
// 4. FE_rainfall.csv         CHIRPS rainfall over the district for each monsoon (Jun-Dec) 2013-2024.
// 5. FE_DW_2016.tif          Dynamic World label for Jan-Apr 2016 (the earliest full season), 30 m.

var box = ee.Geometry.Rectangle([77.30, 12.63, 77.85, 13.24]);
var district = ee.FeatureCollection('FAO/GAUL/2015/level2')
  .filter(ee.Filter.eq('ADM2_NAME', 'Bangalore Urban'));
Map.centerObject(box, 10);
Map.addLayer(district, {color: 'black'}, 'district (GAUL)');

function maskL8(img) {
  var qa = img.select('QA_PIXEL');
  var clear = qa.bitwiseAnd(parseInt('11110', 2)).eq(0);  // dilated cloud, cirrus, cloud, shadow
  var sr = img.select(['SR_B4', 'SR_B5']).multiply(0.0000275).add(-0.2);
  return sr.updateMask(clear).updateMask(img.select('QA_RADSAT').eq(0))
           .copyProperties(img, ['system:time_start']);
}

function l8(year) {
  return ee.ImageCollection('LANDSAT/LC08/C02/T1_L2')
    .filterBounds(box)
    .filterDate(year + '-01-01', year + '-05-01')
    .map(maskL8);
}

// 1 and 2. annual NDVI and clear-view counts
var years = ee.List.sequence(2014, 2025);
var ndviImgs = years.map(function (y) {
  var col = l8(ee.Number(y).format('%d'));
  var med = col.median();
  return med.normalizedDifference(['SR_B5', 'SR_B4'])
            .multiply(10000).round().toInt16()
            .rename(ee.String('ndvi_').cat(ee.Number(y).format('%d')));
});
var countImgs = years.map(function (y) {
  var col = l8(ee.Number(y).format('%d'));
  return col.select('SR_B4').count().toInt16()
            .rename(ee.String('n_').cat(ee.Number(y).format('%d')));
});
var annual = ee.ImageCollection.fromImages(ndviImgs).toBands()
  .unmask(-32768).clip(box);
var nclear = ee.ImageCollection.fromImages(countImgs).toBands()
  .unmask(0).clip(box);
// toBands prefixes names with an index; strip it
annual = annual.rename(years.map(function (y) { return ee.String('ndvi_').cat(ee.Number(y).format('%d')); }));
nclear = nclear.rename(years.map(function (y) { return ee.String('n_').cat(ee.Number(y).format('%d')); }));
Map.addLayer(annual.select('ndvi_2025').updateMask(annual.select('ndvi_2025').gt(-32768)),
             {min: 0, max: 6000, palette: ['white', 'green']}, 'NDVI 2025');

// 3. scene list with dates
function sceneTable(year) {
  return ee.ImageCollection('LANDSAT/LC08/C02/T1_L2')
    .filterBounds(box)
    .filterDate(year + '-01-01', year + '-05-01')
    .map(function (img) {
      return ee.Feature(null, {
        scene: img.get('LANDSAT_PRODUCT_ID'),
        date: img.date().format('YYYY-MM-dd'),
        path: img.get('WRS_PATH'), row: img.get('WRS_ROW'),
        cloud_cover: img.get('CLOUD_COVER'), composite_year: year
      });
    });
}
var scenes = sceneTable('2015').merge(sceneTable('2025'));
print('Scenes used (2015 and 2025):', scenes);

// 4. CHIRPS monsoon rainfall over the district
var rain = ee.FeatureCollection(ee.List.sequence(2013, 2024).map(function (y) {
  y = ee.Number(y);
  var start = ee.Date.fromYMD(y, 6, 1), end = ee.Date.fromYMD(y, 12, 31);
  var total = ee.ImageCollection('UCSB-CHG/CHIRPS/DAILY').filterDate(start, end).sum();
  var mean = total.reduceRegion({reducer: ee.Reducer.mean(), geometry: district.geometry(),
                                 scale: 5566, maxPixels: 1e9});
  return ee.Feature(null, {monsoon_year: y, rain_mm_jun_dec: mean.get('precipitation')});
}));
print('Monsoon rainfall (CHIRPS, mm):', rain);

// 5. Dynamic World 2016
var dw16 = ee.ImageCollection('GOOGLE/DYNAMICWORLD/V1')
  .filterBounds(box)
  .filterDate('2016-01-01', '2016-05-01')
  .select('label');
print('2016 Dynamic World images:', dw16.size());
var dw16Mode = dw16.mode()
  .setDefaultProjection({crs: 'EPSG:32643', scale: 10})
  .reduceResolution({reducer: ee.Reducer.mode(), maxPixels: 64})
  .reproject({crs: 'EPSG:32643', scale: 30})
  .unmask(255).toUint8().clip(box);

// exports: same grid as 00_gee_export.js (EPSG:32643, 30 m, same box)
function exportImage(img, name) {
  Export.image.toDrive({image: img, description: name, fileNamePrefix: name, folder: 'FRINGE_EFFECT',
                        region: box, scale: 30, crs: 'EPSG:32643', maxPixels: 1e10});
}
exportImage(annual, 'FE_L8_annual_ndvi');
exportImage(nclear, 'FE_L8_annual_nclear');
exportImage(dw16Mode, 'FE_DW_2016');
Export.table.toDrive({collection: scenes, description: 'FE_scene_dates', fileNamePrefix: 'FE_scene_dates',
                      folder: 'FRINGE_EFFECT', fileFormat: 'CSV'});
Export.table.toDrive({collection: rain, description: 'FE_rainfall', fileNamePrefix: 'FE_rainfall',
                      folder: 'FRINGE_EFFECT', fileFormat: 'CSV'});
