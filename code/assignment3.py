# ECO346 Assignment 3 - FA24-BED-008

# %% 0. Setup
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import PowerNorm, TwoSlopeNorm
from matplotlib.patches import Patch

base = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
wb = base + "external/wb_remittances_raw/"
os.makedirs("figures", exist_ok=True)

source = "Source: World Bank WDI (BX.TRF.PWKR.DT.GD.ZS)"

# %% Focus country: N = 8, k = ((8 - 1) mod 217) + 1 = 8
N = 8
k = ((N - 1) % 217) + 1
countries = pd.read_csv(base + "countries.csv")
focus = countries.iloc[k - 1]          # k-th row (row 1 is index 0)
focus_code = focus["iso3"]
print("k =", k, "| focus country:", focus["country"], focus_code)

# %% Q1.1 Read the raw file, reshape, remove aggregates
raw = pd.read_csv(wb + "API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv", skiprows=4)
meta = pd.read_csv(wb + "Metadata_Country_API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv")

# keep the code and the year columns only, then one row per country-year
year_cols = [c for c in raw.columns if c.isdigit()]
long = raw.melt(id_vars=["Country Name", "Country Code"], value_vars=year_cols,
                var_name="year", value_name="remit")
long["year"] = long["year"].astype(int)

# join to metadata and check that it matched
long = long.merge(meta[["Country Code", "Region"]], on="Country Code", how="left")
print("rows with a Region (matched):", long["Region"].notna().sum(), "of", len(long))

# aggregates have no Region -> drop them
data = long[long["Region"].notna()]
print("Q1.1 economies remaining:", data["Country Code"].nunique())
d2023 = data[(data["year"] == 2023) & (data["remit"].notna())]
print("Q1.1 economies with a 2023 value:", len(d2023))

# %% Q1.2 Join 2023 values to the map on the three keys
world = gpd.read_file(base + "geo/world_ne110.gpkg")
print("map units:", len(world))
d2023 = d2023[["Country Code", "remit"]]

for key in ["ISO_A3", "ISO_A3_EH", "ADM0_A3"]:
    joined = world.merge(d2023, left_on=key, right_on="Country Code", how="left")
    print("Q1.2", key, "->", joined["remit"].notna().sum(), "map units with a value")

# %% Q1.3 Anti-joins with the best key (ISO_A3_EH)
joined = world.merge(d2023, left_on="ISO_A3_EH", right_on="Country Code", how="left")

print("Map units with NO value:")
print(joined[joined["remit"].isna()][["ADMIN", "ISO_A3", "ISO_A3_EH", "ADM0_A3"]].to_string())

print("Data economies (2023 value) with NO map unit:")
no_map = d2023[~d2023["Country Code"].isin(world["ISO_A3_EH"])]
print(no_map.to_string())
print("number:", len(no_map))

# Kosovo is -99 on the map but XKX in the World Bank data
world.loc[world["ADMIN"] == "Kosovo", "ISO_A3_EH"] = "XKX"
joined = world.merge(d2023, left_on="ISO_A3_EH", right_on="Country Code", how="left")
print("Q1.3 final map units with a value:", joined["remit"].notna().sum())

print("ISO_A3 is -99 for:", world[world["ISO_A3"] == "-99"]["ADMIN"].tolist())

# %% Q1.4 Focus country
row = d2023[d2023["Country Code"] == focus_code]
if len(row) > 0:
    print("Q1.4", focus_code, "2023 value:", row["remit"].values[0])
else:
    print("Q1.4", focus_code, "no value")
print("Q1.4 has a map unit after the join:", focus_code in joined["ISO_A3_EH"].values)

# %% Q1.5 Map in Equal Earth, without Antarctica
m = joined[joined["ADMIN"] != "Antarctica"]
m_ee = m.to_crs("EPSG:8857")
norm = PowerNorm(gamma=0.5, vmin=0, vmax=m["remit"].max())   # square-root colour scale

fig, ax = plt.subplots(figsize=(11, 6))
m_ee[m_ee["remit"].isna()].plot(ax=ax, color="lightgray", edgecolor="white", linewidth=0.2)
m_ee[m_ee["remit"].notna()].plot(ax=ax, column="remit", cmap="YlGnBu", norm=norm,
                                 edgecolor="white", linewidth=0.2)
cb = plt.colorbar(plt.cm.ScalarMappable(norm=norm, cmap="YlGnBu"), ax=ax,
                  orientation="horizontal", fraction=0.04, pad=0.03)
cb.set_label("Personal remittances received (% of GDP)")
ax.legend(handles=[Patch(facecolor="lightgray", label="No data")], loc="lower left", frameon=False)
ax.set_title("Personal remittances received (% of GDP), 2023\n" + source +
             " | Projection: Equal Earth (EPSG:8857)")
ax.set_axis_off()
plt.savefig("figures/q1_remittances_2023_equal_earth.svg", bbox_inches="tight")
plt.show()

# %% Q2.1 Continent shares of area (Antarctica excluded)
m_wm_area = m.to_crs("EPSG:3857").geometry.area
m_ee_area = m.to_crs("EPSG:8857").geometry.area
share_wm = (m_wm_area.groupby(m["CONTINENT"]).sum() / m_wm_area.sum() * 100).round(1)
share_ee = (m_ee_area.groupby(m["CONTINENT"]).sum() / m_ee_area.sum() * 100).round(1)
table = pd.DataFrame({"Web Mercator (%)": share_wm, "Equal Earth (%)": share_ee})
print("Q2.1")
print(table)

# %% Q2.2 Web Mercator beside Equal Earth
m_wm = m.to_crs("EPSG:3857")
fig, axes = plt.subplots(1, 2, figsize=(18, 6))
for ax, g, name in [(axes[0], m_wm, "Web Mercator (EPSG:3857)"),
                    (axes[1], m_ee, "Equal Earth (EPSG:8857)")]:
    g[g["remit"].isna()].plot(ax=ax, color="lightgray", edgecolor="white", linewidth=0.2)
    g[g["remit"].notna()].plot(ax=ax, column="remit", cmap="YlGnBu", norm=norm,
                               edgecolor="white", linewidth=0.2)
    cb = plt.colorbar(plt.cm.ScalarMappable(norm=norm, cmap="YlGnBu"), ax=ax,
                      orientation="horizontal", fraction=0.04, pad=0.03)
    cb.set_label("Personal remittances received (% of GDP)")
    ax.legend(handles=[Patch(facecolor="lightgray", label="No data")], loc="lower left", frameon=False)
    ax.set_title("Personal remittances received (% of GDP), 2023\n" + source + " | Projection: " + name)
    ax.set_axis_off()
plt.savefig("figures/q2_mercator_vs_equal_earth.svg", bbox_inches="tight")
plt.show()

# %% Q3.1 Change 2013 -> 2023
r13 = data[(data["year"] == 2013) & (data["remit"].notna())][["Country Code", "remit"]]
r13 = r13.rename(columns={"remit": "r2013"})
r23 = data[(data["year"] == 2023) & (data["remit"].notna())][["Country Code", "remit"]]
r23 = r23.rename(columns={"remit": "r2023"})
change = r13.merge(r23, on="Country Code")          # only countries with both years
change["change"] = change["r2023"] - change["r2013"]
change = change[["Country Code", "change"]]

# join to the map (with the Kosovo fix already in ISO_A3_EH)
cmap_data = world.merge(change, left_on="ISO_A3_EH", right_on="Country Code", how="left")
c = cmap_data[cmap_data["change"].notna()]
print("Q3.1 map units with a change:", len(c))
print("Q3.1 map units with a fall:", (c["change"] < 0).sum())
big = c.loc[c["change"].idxmax()]
small = c.loc[c["change"].idxmin()]
print("Q3.1 largest rise:", big["ADMIN"], round(big["change"], 3))
print("Q3.1 largest fall:", small["ADMIN"], round(small["change"], 3))
fc = change[change["Country Code"] == focus_code]
if len(fc) > 0:
    print("Q3.1", focus_code, "change:", round(fc["change"].values[0], 3))
else:
    print("Q3.1 no change can be computed")

# %% Q3.2 Diverging map, midpoint zero, same length on both sides
cm = cmap_data[cmap_data["ADMIN"] != "Antarctica"].to_crs("EPSG:8857")
limit = c["change"].abs().max()
norm2 = TwoSlopeNorm(vmin=-limit, vcenter=0, vmax=limit)

fig, ax = plt.subplots(figsize=(11, 6))
cm[cm["change"].isna()].plot(ax=ax, color="lightgray", edgecolor="white", linewidth=0.2)
cm[cm["change"].notna()].plot(ax=ax, column="change", cmap="RdBu", norm=norm2,
                              edgecolor="white", linewidth=0.2)
cb = plt.colorbar(plt.cm.ScalarMappable(norm=norm2, cmap="RdBu"), ax=ax,
                  orientation="horizontal", fraction=0.04, pad=0.03)
cb.set_label("Change in remittances received (percentage points of GDP)")
ax.legend(handles=[Patch(facecolor="lightgray", label="No data")], loc="lower left", frameon=False)
ax.set_title("Change in personal remittances received (pp of GDP), 2023 minus 2013\n" + source +
             " | Projection: Equal Earth (EPSG:8857)")
ax.set_axis_off()
plt.savefig("figures/q3_change_2013_2023_equal_earth.svg", bbox_inches="tight")
plt.show()

# %% Bonus: Dorling cartogram (circle size = population 2023, colour = remittances 2023)
pop = pd.read_csv(base + "wdi_multi.csv")
pop = pop[pop["year"] == 2023][["iso3", "pop"]]
b = m_ee.merge(pop, left_on="ISO_A3_EH", right_on="iso3", how="inner")
b = b.dropna(subset=["pop"]).reset_index(drop=True)

x = b.geometry.representative_point().x.values.copy()
y = b.geometry.representative_point().y.values.copy()
radius = np.sqrt(b["pop"].values) / np.sqrt(b["pop"].max()) * 1300000   # area ~ population
x0, y0 = x.copy(), y.copy()

# push overlapping circles apart (simple loop)
for step in range(300):
    for i in range(len(b)):
        for j in range(i + 1, len(b)):
            dx, dy = x[j] - x[i], y[j] - y[i]
            dist = np.sqrt(dx ** 2 + dy ** 2)
            need = radius[i] + radius[j]
            if dist < need and dist > 0:
                push = (need - dist) / 2 / dist
                x[i] -= dx * push; y[i] -= dy * push
                x[j] += dx * push; y[j] += dy * push
    x += (x0 - x) * 0.02      # pull back a little to the true position
    y += (y0 - y) * 0.02

fig, ax = plt.subplots(figsize=(12, 6.5))
for i in range(len(b)):
    v = b["remit"][i]
    colour = "lightgray" if np.isnan(v) else plt.cm.YlGnBu(norm(v))
    ax.add_patch(plt.Circle((x[i], y[i]), radius[i], color=colour, ec="white", lw=0.3))
ax.set_xlim(x.min() - 1.5e6, x.max() + 1.5e6)
ax.set_ylim(y.min() - 1.5e6, y.max() + 1.5e6)
ax.set_aspect("equal")
ax.set_axis_off()
cb = plt.colorbar(plt.cm.ScalarMappable(norm=norm, cmap="YlGnBu"), ax=ax,
                  orientation="horizontal", fraction=0.04, pad=0.03)
cb.set_label("Personal remittances received (% of GDP)")
ax.legend(handles=[Patch(facecolor="lightgray", label="No data")], loc="lower left", frameon=False)
ax.set_title("Dorling cartogram: remittances received (% of GDP), 2023; circle size = population 2023\n"
             "Source: World Bank WDI | Projection: Equal Earth (EPSG:8857)")
plt.savefig("figures/bonus_dorling_2023.svg", bbox_inches="tight")
plt.show()
