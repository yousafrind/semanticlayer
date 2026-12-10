# GSSM views and functions used by reports

These objects are used by the report procedures but are not tables, so they are not in the
schema index. Columns below are inferred from how the reports use them; the definitions
are OPEN until exported from the server (SSMS: right-click, Script As, Create).

| Object | Kind | Reports | Columns the reports read | Use it for |
|---|---|---|---|---|
| `dbo.fn_Outlets(@businessId)` | table-valued function | 101 | OutletId, OutletTitle, issuprressed, Status, OwnerName, OwnerPhoneNo, OwnerCNIC, Address, ChannelTypeId, Latitude, Longitude, TaggedDate, OutletCode | the business's current outlet list; join on `OutletId` |
| `GeographicalAreaView` | view | 64 | RegionID, Region, ZoneId, Zone, AreaId, Area, TerritoryId, Territory (some reports also DistributionId/Name/Code) | flattened geography; join `Distribution.TerritoryId = G.TerritoryId` |
| `OutletMapView` | view | 49 | OutletId, RouteId, RouteName, DistributionId, DistributionName, DistributionCode, RegionID, ZoneId, AreaId, Region, Zone, Area, CreationDate | outlet → route → distribution → geography in one place |
| `outletSaleInfo` | view or table | 5 | OutletSaleId, OutletId, RouteId, DistributionId, RegionID, ZoneId, AreaId, businessId, CreationDate | sale header with geography |
| `vwProduct` | view | 2 | ProductId, ProductName, VariantDesc, FlvDesc | product with variant and flavour names |
| `ProductRates` | view or table | 2 | DistributionId, ProductId, RetailerPrice | retailer price by distribution |
| `SplitStringToTable`, `SplitStringAsTable`, `STRING_SPLIT` | functions | 15 | – | turn a comma list parameter into rows |
| `ReportTrackingWithMenuId` | table on the report server | 147 | – | usage log written at the start of reports; never needed to answer a question |

## Rules

- Prefer these over rebuilding the joins by hand when they fit: they are how the business
  already defines "current outlets" and "geography".
- `fn_Outlets` takes the business ID: `FROM dbo.fn_Outlets(@businessId) o`.
- OPEN: until the definitions are exported, treat `fn_Outlets` as "outlets mapped to this
  business"; whether it already excludes suppressed or inactive outlets is not known, which
  is why reports often also filter `o.issuprressed` and `o.Status`.
