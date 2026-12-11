-- GSSM discovery: answers the open questions in AGENTS.md straight from the replica.
-- Read-only (SELECTs only). Run on the GSSM replica in SSMS or sqlcmd, save each result grid,
-- and paste the answers into the matching "Open question" items in Semantic Studio.
-- Takes a few seconds to a minute; Q4 and Q6 scan the largest tables.
SET NOCOUNT ON;

-- Q1a. Which businesses exist (1 = GSSM, 2 = Kreamy seen so far)?
SELECT 'Q1a businesses' AS question, businessId, businessName, parentId, status, creationDate FROM businessTypes ORDER BY businessId;

-- Q1b. How much activity each business has (November 2026 sales, distribution mappings)
SELECT 'Q1b sales by business, Nov 2026' AS question, os.businessId, COUNT(*) AS sale_rows, COUNT(DISTINCT os.OutletId) AS outlets
FROM OutletSale os WITH (NOLOCK)
WHERE os.CreationDate >= '2026-11-01' AND os.CreationDate < '2026-12-01'
GROUP BY os.businessId ORDER BY os.businessId;
SELECT 'Q1b distributions by business' AS question, dbt.businessId, dbt.status, COUNT(*) AS distributions
FROM distribution_BT dbt GROUP BY dbt.businessId, dbt.status ORDER BY dbt.businessId, dbt.status;

-- Q2. Definitions of the views and functions the reports use (NULL = not visible on the replica)
SELECT 'Q2 view and function definitions' AS question, o.name, o.type_desc, OBJECT_DEFINITION(o.object_id) AS definition
FROM sys.objects o
WHERE o.name IN ('fn_Outlets', 'GeographicalAreaView', 'OutletMapView', 'outletSaleInfo', 'vwProduct', 'ProductRates')
ORDER BY o.name;

-- Q3. What the OrderStatus codes are and how often each occurs (Z is excluded by the order-vs-sale report)
SELECT 'Q3 order status codes' AS question, om.businessId, om.OrderStatus, COUNT(*) AS orders, MIN(om.OrderDate) AS first_order, MAX(om.OrderDate) AS last_order
FROM OrderMaster om WITH (NOLOCK)
GROUP BY om.businessId, om.OrderStatus ORDER BY om.businessId, orders DESC;
SELECT 'Q3 tables that may describe statuses' AS question, t.name FROM sys.tables t WHERE t.name LIKE '%status%' ORDER BY t.name;

-- Q4. Does DistributionStock keep one row per distribution and product, or one per day?
SELECT 'Q4 stock rows vs distribution-product pairs' AS question, COUNT(*) AS rows_total,
       COUNT(DISTINCT CAST(ds.DistributionId AS varchar(20)) + '-' + CAST(ds.ProductId AS varchar(20))) AS pairs,
       MIN(ds.TransactionDate) AS first_date, MAX(ds.TransactionDate) AS last_date
FROM DistributionStock ds WITH (NOLOCK);
SELECT TOP 10 'Q4 pairs with most rows' AS question, ds.DistributionId, ds.ProductId, COUNT(*) AS rows_for_pair,
       MIN(ds.TransactionDate) AS first_date, MAX(ds.TransactionDate) AS last_date
FROM DistributionStock ds WITH (NOLOCK)
GROUP BY ds.DistributionId, ds.ProductId ORDER BY rows_for_pair DESC;

-- Q5. How fresh is SalesSummary_NRP (the ERP snapshot the primary-vs-target report uses)?
SELECT 'Q5 NRP snapshot' AS question, COUNT(*) AS rows_total, MIN(np.InsertedDate) AS first_loaded, MAX(np.InsertedDate) AS last_loaded,
       COUNT(DISTINCT np.customer) AS customers,
       COUNT(DISTINCT CASE WHEN d.DistributionCode IS NOT NULL THEN np.customer END) AS customers_that_are_distributions,
       SUM(np.c_month_delivered_qty) AS c_month_delivered_qty
FROM SalesSummary_NRP np
LEFT JOIN Distribution d ON d.DistributionCode = np.customer;

-- Q6. The two "primary sale" sources side by side for the current month
SELECT 'Q6a primary from ERP snapshot (distribution customers)' AS question, SUM(np.c_month_delivered_qty) AS qty
FROM SalesSummary_NRP np
WHERE np.customer IN (SELECT d.DistributionCode FROM Distribution d);
SELECT 'Q6b primary from GSSM delivery orders, month to date' AS question, P.businessId,
       SUM(Pd.Qty) AS qty_all_items,
       SUM(CASE WHEN Pd.ItemID NOT IN (109, 110, 111, 112) THEN Pd.Qty ELSE 0 END) AS qty_excl_109_112
FROM DeliveryOrderPlant P WITH (NOLOCK)
JOIN DeliveryOrderPlantDtl Pd WITH (NOLOCK) ON P.DOID = Pd.DOID
WHERE P.ApprovalDate >= DATEFROMPARTS(YEAR(GETDATE()), MONTH(GETDATE()), 1)
GROUP BY P.businessId ORDER BY P.businessId;

-- Q7. What the products excluded by the reports are
SELECT 'Q7 products excluded by reports' AS question, p.ProductID, p.ProductCode, p.ProductName, p.ActiveStatus
FROM Products p
WHERE p.ProductID IN (89, 90, 91, 92, 93, 94, 95, 96, 97, 107, 109, 110, 111, 112, 293, 294, 295, 296, 299, 300)
ORDER BY p.ProductID;

-- Q8. Region names and IDs (to write questions by name, and to pick test regions)
SELECT 'Q8 regions' AS question, r.GeoId AS RegionID, r.GTitle AS Region, COUNT(z.GeoId) AS zones
FROM GeographicalArea r
LEFT JOIN GeographicalArea z ON z.GeoSuperId = r.GeoId
WHERE r.GeoSuperId = 0
GROUP BY r.GeoId, r.GTitle ORDER BY r.GeoId;
