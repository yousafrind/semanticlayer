# GSSM sales, targets and stock: how the reports define them

Taken from the live code of five core GSSM reports (pass 4). Each has a SQL template in
`templates/` that reproduces it. Where reports disagree, both versions are listed: ask the
user which one they mean, or name the report you followed.

## Secondary sale (distribution to outlet)

- Rows: `OutletSale` (header, date `CreationDate`) + `OutletSaleDetail` (`Quantity` per product).
- **Sale_Summary_Regions** adds free scheme units: `OutletSaleScheme.SchemQty`
  (secondary quantity = sold units + scheme units). Outlets come from `fn_Outlets(@businessId)`.
- **SecondaryVsTargetAchievment** counts `OutletSaleDetail.Quantity` only, active products only,
  and excludes ProductID 299 and 300.
- Quantities are in units as stored. Conversion to cases or litres is not applied by these reports.

## Primary sale (company to distribution): two different sources

| Report | Source | Date | Exclusions |
|---|---|---|---|
| Sale_Summary_Regions (`PQty`) | GSSM `DeliveryOrderPlant` + `DeliveryOrderPlantDtl.Qty` | `ApprovalDate` | ItemID 109–112 |
| PrimaryVsTargetAchievment | ERP snapshot `SalesSummary_NRP.c_month_delivered_qty` | current month of the last load | ProductID 89–97, 107, 109–112, 293–296 (and 299, 300 nationally) |

OPEN: which of the two the business treats as the official primary number.

## SalesSummary_NRP (ERP data inside GSSM)

A current-month snapshot from the ERP (NRP) per `customer` and `item_code`: order, delivered and
pending quantity for the last five days, the current month (`c_month_*`), the same month last
year (`l_year_month_*`) and targets (`current_year_target`, `previous_year_target`).
It has a load time (`InsertedDate`) but no business date: it always means "as of the last load".
- Match to GSSM products on `Products.ProductCode = SalesSummary_NRP.item_code`.
- Match to distributions on `Distribution.DistributionCode = SalesSummary_NRP.customer`.
  Customers that are not GSSM distributions are other ERP customers (e.g. direct or key accounts).
- The secondary-vs-target report **adds** those non-distribution customers' ERP sales and targets
  to the GSSM secondary numbers.

## Targets

| Target | Header | Detail | Filter |
|---|---|---|---|
| Primary (GSSM) | `DistributionPrimaryTarget` | `DistributionPrimaryTargetDetail.Quantity` | `TargetMonth` = first day of month, `TargetStatus = 1` |
| Secondary | `DistributionTarget` | `DistributionTargetDetail.Quantity` | `TargetMonth` = first day of month, `TargetStatus = 1` |
| Primary (as reported) | `SalesSummary_NRP.current_year_target` | | current month |

Month-to-date reports prorate the target: `target / total working days in month × working days elapsed`.
Achievement % = sale ÷ (prorated) target.

## Orders

- `OrderMaster` (date `OrderDate`, `OrderStatus`) + `OrderDetail.Quantity`.
- An order is delivered through the `OutletSale` rows that carry its `OrderId`.
- Order vs sale excludes `OrderStatus = 'Z'`. Other reports use `'S'`, `'T'`, `'O'`.
  OPEN: what each status code means.

## Distribution stock

- `DistributionStock` per distribution and product: `OpeningQty`, `PurchaseQty`, `SaleQty`,
  `DamageQty`, `ExpiredQty`, `AdjustedQty`, `ClosingQty`, dated by `StockDate` and `TransactionDate`.
- Stock_Distribution sums `ClosingQty` over all rows up to the chosen date, for active
  distributions and products. OPEN: if the table keeps one row per day, that sum overstates stock.

## People on reports

`GeoMapping` links employees to geography (`Status = 1`). `Employee.DesignationID`: **1 = RSM**
(regional sales manager, mapped to regions), **5 = ASM** (area sales manager, mapped to areas).
Pre-sellers come from `PreSellerRoute` (route to employee, `Status = 1`).
