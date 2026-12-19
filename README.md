# ECO346-A3-FA24-BED-008
**Focus country:** Armenia (ARM), k = 8.

**Code:** `code/assignment3.py`  
**Figures:** SVG files saved in `figures/`.

## Results

| Item | Value |
|---|---:|
| Economies after removing aggregates | 217 |
| Economies with a 2023 value | 174 |
| Map units with a value using ISO_A3 | 141 |
| Map units with a value using ISO_A3_EH | 143 |
| Map units with a value using ADM0_A3 | 142 |
| Best matching key | ISO_A3_EH |
| Recoded map unit | Kosovo (-99 to XKX) |
| Final map units with a value after recoding | 144 |
| Armenia 2023 value (% of GDP) | 6.3962 |
| Armenia has a map unit | Yes |
| Map units with a 2013–2023 change | 141 |
| Map units with a decrease | 57 |
| Largest increase | Nicaragua (+16.339 percentage points) |
| Largest decrease | Armenia (-13.315 percentage points) |
| Armenia's change | -13.315 percentage points |

## Written answers

**Q1.3:**

ISO_A3_EH was the best matching key because it matched the highest number of map units with the World Bank data. Some map units had no value because data was missing or country codes did not match. Kosovo was one mismatch: its map code was -99, while the World Bank used XKX. After changing Kosovo's map code to XKX, the number of map units with values increased to 144.

**Q1.4:**

Armenia has a 2023 remittance value of 6.3962% of GDP and is successfully matched to a map unit.


### Q2.1: Continent Area Share Comparison

The following table compares each continent's share of total world area under Web Mercator and Equal Earth projections.

| Continent | Web Mercator (%) | Equal Earth (%) |
|---|---:|---:|
| Africa | 10.2 | 22.2 |
| Asia | 14.4 | 23.1 |
| Europe | 31.1 | 17.1 |
| North America | 34.6 | 18.1 |
| Oceania | 3.3 | 6.3 |
| Seven seas (open ocean) | 0.0 | 0.0 |
| South America | 6.4 | 13.2 |

**Q2.3:**

**Q2.3:**

Web Mercator exaggerates the area of regions farther from the equator. Africa appears to occupy 10.2% of the total area under Web Mercator compared with 22.2% under Equal Earth. Similarly, Europe's share decreases from 31.1% to 17.1%. This shows how Web Mercator distorts the relative sizes of continents. Equal Earth is more suitable for a choropleth because it represents relative areas more accurately.

**Q3.3:**

The map shows the change in remittances received as a percentage of GDP between 2013 and 2023. A positive value means the share increased, while a negative value means it decreased. Of the 141 map units with a calculated change, 57 experienced a decrease. Nicaragua had the largest increase at 16.339 percentage points, while Armenia had the largest decrease at 13.315 percentage points.

**Bonus:**

The Dorling cartogram represents countries as circles. The size of each circle represents the country's 2023 population, while its colour represents remittances received as a percentage of GDP. Larger circles therefore represent more populated countries, and the colour scale makes it possible to compare remittance levels. This gives another way to view the data by showing population and remittances together.


## Figures

### Figure 1: Remittances as a Percentage of GDP (2023)
![Figure 1](figures/q1_remittances_2023_equal_earth.svg)

### Figure 2: Mercator vs Equal Earth Projection
![Figure 2](figures/q2_mercator_vs_equal_earth.svg)

### Figure 3: Change in Remittances (2013–2023)
![Figure 3](figures/q3_change_2013_2023_equal_earth.svg)

### Bonus: Dorling Cartogram (2023)
![Bonus Figure](figures/bonus_dorling_2023.svg)
