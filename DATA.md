# Inputs

| Path | What | Source | md5 |
|---|---|---|---|
| `raw/ed2/CONUS_iBP.tif` | FSim burn probability, 2nd edition (LANDFIRE 2014 landscape), 270 m | Short et al. 2020, Forest Service Research Data Archive, RDS-2016-0034-2, https://doi.org/10.2737/RDS-2016-0034-2 | 3c9efeb619a8d113763531310c03f828 |
| `raw/ed3/CONUS_BP.tif` | FSim burn probability, 3rd edition (LANDFIRE 2020 landscape), 270 m | Forest Service Research Data Archive, RDS-2016-0034-3, https://doi.org/10.2737/RDS-2016-0034-3 | 99d587eaff4ba48760f98bbc33229428 |
| `raw/wfigs_2020_2025_1000ac.csv` | NIFC WFIGS incident locations, fires of 1,000 acres or more discovered Apr 2020–2025 (included) | WFIGS_Incident_Locations feature service, https://services3.arcgis.com/T4QMspbfLg3qTGWY/arcgis/rest/services/WFIGS_Incident_Locations/FeatureServer/0 | b1f3eb67b992defadcfedbc0293083b0 |
| `raw/perims_ca_2010_2025.geojson` | NIFC interagency fire perimeter history, California, 1,000 acres or more (included) | InterAgencyFirePerimeterHistory_All_Years_View, https://services3.arcgis.com/T4QMspbfLg3qTGWY/arcgis/rest/services/InterAgencyFirePerimeterHistory_All_Years_View/FeatureServer/0 | 9e53670b6b860d1ade75480f557f581b |
| `raw/perims_ca_wfigs_2020_2025.geojson` | WFIGS perimeters, California, 2020–2025 (included) | NIFC WFIGS | a3ef66cedf52bf7b33a7b84239fbc408 |
| `raw/ca_state.geojson` | California outline (included) | A public US states polygon layer (feature property STATE_ABBR = CA) | 3f5bb80d697d9a712599ade3c3f815fd |
| `ics209plus-wildfire.zip` | ICS-209-PLUS wildfire incidents 1999–2020 (member `ics209-plus-wf_incidents_1999to2020.csv`) | St. Denis et al. 2023, "All-hazards dataset mined from the US National Incident Management System 1999–2020", Scientific Data | 564b028f2c724ab7855f95bbaca74683 |
