# GSSM business scope (businessId and the _BT tables)

GSSM holds more than one business. Every GSSM answer must be scoped to one business,
the same way the production reports do it. Evidence: the 363 report-server procedures
(176 of them use `businessId`; 122 default it to `1`).

## Rule 1: master tables are scoped through their _BT bridge table

Master tables (Distribution, RouteMaster, Products, Outlet, Employee, GeographicalArea …)
have **no businessId column**. Each has a bridge table ending in `_BT` that says which
business the row belongs to. Join it and filter it:

```sql
FROM Distribution d WITH (NOLOCK)
JOIN distribution_BT dbt ON dbt.distributionId = d.DistributionId
                        AND dbt.businessId = @businessId
                        AND dbt.status = 1          -- most reports also require an active mapping
```

| Bridge table | Joins to | Business column | Reports using the join |
|---|---|---|---|
| `distribution_BT` | `Distribution.DistributionId` on `distributionId` | `businessId` | 78 |
| `RouteMaster_BT` | `RouteMaster.RouteId` on `routeId` | `businessId` | 61 |
| `products_BT` | `Products.ProductID` on `productId` | `businessId` | 23 |
| `GeographicalArea_BT` | `GeographicalArea.GeoId` on `geoId` | `businessId` | 3 |
| `employee_BT` | `Employee.EmployeeId` on `employeeId` | `businessId` | 3 |
| `outlet_BT` | any `OutletId` (OutletSale, RouteMapping, CallPlanning …) on `outletId` | `businessId` | 1 (most outlet reports use `fn_Outlets` instead) |
| `LoginUser_BT` | `LoginUser.LoginID` on `LoginId` | `businessId` | – |
| `RouteSchedule_BT` | route + employee (`routeId`, `employeeId`) | `businessId` | – |
| `DistributionVehicle_BT` | `distributionId`, `vehicleId` | `businessId` | – |
| `DistributionWarehouse_BT` | `distributionId`, `warehouseId` | `businessId` | – |
| `CashCollectionCenter_BT` | `CashCollectionId` | `BusinessId` | – |
| `ChannelTypes_bt` | `ChannelTypeId` | **`busniessId`** (misspelled in the database) | – |
| `CensesSubChannel_bt` | `ChannelTypeId` | **`busniessId`** (misspelled in the database) | – |

`outlet_BT` also holds per-business outlet attributes: `creditlimit`, `creditfdays`,
`issuprressed` (suppressed outlet), `segmentId`, `isGST`, `thresholdQTY`.

## Rule 2: transaction tables carry their own businessId

Transactions are stamped with the business directly. Filter the column itself:

```sql
FROM OutletSale os WITH (NOLOCK)
WHERE os.businessId = @businessId
```

Tables with their own `businessId` (among those the reports use): OutletSale, OrderMaster,
DeliveryOrderPlant, OrderToPlant, DistributionPrimaryTarget, DistributionTarget,
DistributionRouteTarget, RouteSchedule, RouteSchedule_Deliverman, PreSellerRoute,
CallPlanning, NoOrder, NoOutletSale, DealsBundle, PriceTemplateMain, outletsale_ledger_header,
outletsale_ledger_Detail, DepartureVehicle, Departure_Arrival_Buffer, outlets_request,
kpis_summary_salesman, salesTeamKPIs_order, distributionOrderPlanning_header, GeoMapping,
GeoMappingHO, DistributionMapping, ProductVariant, ProductTypes, ProductFlavors, UOM, Asset.

Detail tables (OutletSaleDetail, OrderDetail, DistributionPrimaryTargetDetail …) have no
businessId: they inherit it from their header.

## Rule 3: outlets for a business come from fn_Outlets

Most outlet reports read outlets through `dbo.fn_Outlets(@businessId)` rather than the
`Outlet` table (see gssm-views-and-functions.md). It returns the business's current
outlet mapping.

## Which business is which

Business names are in the table `businessTypes` (`businessId`, `businessName`, `parentId`, `status`).
Rows seen in the schema dump:

| businessId | businessName | parentId | Meaning |
|---|---|---|---|
| 1 | GSSM | 0 | the main GSSM business (default in 122 procedures) |
| 2 | Kreamy | 1 | Kreamy, set up under GSSM (the Kreamy reports in the catalogue) |

The dump held sample rows only: `scripts/gssm_discovery.sql` lists the full table to confirm there are no others.
GSSM businesses are not the ERP's A1 Beverages / A2 Bakery split; do not map one onto the other without confirmation.
If the user does not say which business, use 1 (GSSM) and say so, or ask when Kreamy could be meant.
