// The Fringe Effect: Landsat 8 composites for Jan-Apr 2015 and Jan-Apr 2025, and Dynamic World labels for Jan-Apr 2025
var box = ee.Geometry.Rectangle([77.30, 12.63, 77.85, 13.24]);
Map.centerObject(box, 10);

function maskL8(img) {
  var qa = img.select('QA_PIXEL');
  var clear = qa.bitwiseAnd(parseInt('11110', 2)).eq(0);  // dilated cloud, cirrus, cloud, shadow
  var sr = img.select(['SR_B2', 'SR_B3', 'SR_B4', 'SR_B5', 'SR_B6', 'SR_B7'])
              .multiply(0.0000275).add(-0.2);
  return sr.updateMask(clear).updateMask(img.select('QA_RADSAT').eq(0));
}

function composite(year) {
  var col = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2')
    .filterBounds(box)
    .filterDate(year + '-01-01', year + '-05-01')
    .map(maskL8);
  print(year + ' Landsat 8 scenes:', col.size());
  var med = col.median().multiply(10000).round().toInt16();
  var n = col.select('SR_B4').count().rename('n_clear').toInt16();
  return med.addBands(n).unmask(-32768).clip(box);
}

var c2015 = composite(2015);
var c2025 = composite(2025);
Map.addLayer(c2015, {bands: ['SR_B4', 'SR_B3', 'SR_B2'], min: 0, max: 2500}, '2015 true colour');
Map.addLayer(c2025, {bands: ['SR_B4', 'SR_B3', 'SR_B2'], min: 0, max: 2500}, '2025 true colour');

var dw = ee.ImageCollection('GOOGLE/DYNAMICWORLD/V1')
  .filterBounds(box)
  .filterDate('2025-01-01', '2025-05-01')
  .select('label');
print('2025 Dynamic World images:', dw.size());
var dwMode = dw.mode()
  .setDefaultProjection({crs: 'EPSG:32643', scale: 10})
  .reduceResolution({reducer: ee.Reducer.mode(), maxPixels: 64})
  .reproject({crs: 'EPSG:32643', scale: 30})
  .unmask(255).toUint8().clip(box);
Map.addLayer(dwMode.updateMask(dwMode.neq(255)), {min: 0, max: 8, palette: ['419bdf', '397d49', '88b053', '7a87c6', 'e49635', 'dfc35a', 'c4281b', 'a59b8f', 'b39fe1']}, 'Dynamic World 2025');

function exportImage(img, name) {
  Export.image.toDrive({image: img, description: name, fileNamePrefix: name, folder: 'FRINGE_EFFECT',
                        region: box, scale: 30, crs: 'EPSG:32643', maxPixels: 1e10});
}
exportImage(c2015, 'FE_L8_2015');
exportImage(c2025, 'FE_L8_2025');
exportImage(dwMode, 'FE_DW_2025');
