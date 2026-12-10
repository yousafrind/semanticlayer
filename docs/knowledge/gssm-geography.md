# GSSM geography (region, zone, area, territory)

Geography is one self-referencing table, `GeographicalArea`: `GeoId`, name `GTitle`,
parent `GeoSuperId`. A distribution sits in a territory through `Distribution.TerritoryID`.
The hierarchy, as the reports walk it (joins used by 39–164 report procedures):

```
Region  (R)
  └ Zone      (Z)   Z.GeoSuperId = R.GeoId
      └ Area      (A)   A.GeoSuperId = Z.GeoId
          └ Territory (T)   T.GeoSuperId = A.GeoId
              └ Distribution  D.TerritoryID = T.GeoId
                  └ Route      RouteMaster.DistributionId = D.DistributionId
                      └ Outlet  RouteMapping (RouteId, OutletId)
```

Standard pattern (used verbatim in ~50 reports):

```sql
FROM Distribution D WITH (NOLOCK)
JOIN GeographicalArea T ON D.TerritoryID = T.GeoId      -- territory
JOIN GeographicalArea A ON T.GeoSuperId = A.GeoId       -- area
JOIN GeographicalArea Z ON A.GeoSuperId = Z.GeoId       -- zone
JOIN GeographicalArea R ON Z.GeoSuperId = R.GeoId       -- region
SELECT R.GTitle AS Region, Z.GTitle AS Zone, A.GTitle AS Area, T.GTitle AS Territory, ...
```

Shortcut: `GeographicalAreaView` already flattens this into `RegionID/Region`, `ZoneId/Zone`,
`AreaId/Area`, `TerritoryId/Territory` (64 reports use it; join on `TerritoryId`).

## Report parameters for geography

- Filters come as `@RegionId`, `@ZoneId`, `@AreaId`, `@DistributionId`, where `0` means "all":
  `(@RegionId = 0 OR RegionID = @RegionId)`.
- `@geoType` chooses the level of a summary: `RE` region, `ZN` zone, `AR` area,
  `DN`/`DI` distribution, `RO` route.
- Names (`GTitle`) are upper-case city or zone names such as `BAHAWALPUR`, `BWP ZONE-II`.
  Match names case-insensitively, and prefer IDs once a name has been resolved.

## Sale dates

`OutletSale.CreationDate` is the sale date. Reports compare its date part:
`CAST(os.CreationDate AS date) BETWEEN @fromDate AND @toDate` (70+ reports).
Orders use `OrderMaster.OrderDate`.
