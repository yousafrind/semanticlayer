# GSSM report catalogue

All 363 reports on the GSSM report server, with the stored procedure behind each. When a question matches a report, the procedure is the trusted way that number is produced today: reuse its tables, joins and filters instead of inventing new ones.

- Parameters are the procedure inputs. Most take `@businessId` (default 1) and a date range; `@geoType` picks the level: RE region, ZN zone, AR area, DN/DI distribution, RO route.
- Do not EXEC these procedures to answer a question: most first insert a usage row into `ReportTrackingWithMenuId`, which fails on the read-only replica. Use the SELECT logic.
- "test/old version?" means the name suggests a demo, test or superseded copy; prefer the plain version.
- "uses fn_Outlets / GeographicalAreaView / ..." means the report depends on a view or function described in gssm-views-and-functions.md.

## Kreamy (11)

| Report | Procedure | Parameters | Main tables | Notes |
|---|---|---|---|---|
| Kreamy_Inventory_Distribution | `sp_Inventory_kreamy` | businessId, FromDate, ToDate | distribution_BT, DistributionStock, OutletSale, OutletSaleDetail, GRN |  |
| Kreamy_Stock_Distribution | `Stock_kreamy_Distribution` | DistID, ToDate | Distribution, Products, distribution_BT, Departure_Arrival_Buffer, products_BT |  |
| KreamyBookingExecution_rpt | `sp_BookingExecutionKreamy_report` | RegionId, ZoneId, AreaId, DistributionId, RouteId, FrmDate, ToDate, BusinessId | GeographicalArea, Orders_Buffer, OrderMaster, Outlet, Products |  |
| KreamyDispatchReport | `rpt_getOutloadProducts` | businessId, date, distId, routeId | Departure_Arrival_Buffer, Products, UOM |  |
| KreamyKPIs | `sp_kreamy_SalesVolume` | fromdate, todate | Outlet, OutletSale, OutletSaleDetail, OutletTarget, RouteMaster |  |
| KreamyLoadSheet | `sp_kreamyOutloadSheet` | startDate, routeId | Employee, Departure_Arrival_Buffer, Products, ProductVariant, RouteMaster |  |
| KreamyOrderSheet | `getKreamyOrders` | InputString | Employee, outletsale_ledger_header, outletsale_ledger_Detail, OrderMaster, Distribution | uses fn_Outlets |
| KreamyOrderSheet_warehouse | `getKreamyOrders` | InputString | Employee, outletsale_ledger_header, outletsale_ledger_Detail, OrderMaster, Distribution | uses fn_Outlets |
| KreamySecondarySale_rpt | `sp_SecondarySale_report` | RegionId, ZoneId, AreaId, DistributionId, RouteId, Outletid, FrmDate, ToDate | GeographicalArea, Outlet, ChannelTypes, CensesMasterChannel, OutletSale |  |
| Route_Target_vs_Route_Sale_Kreamy | `Sale_DistributionWiseRouteAndSalemanTargets` | FromDate, ToDate, RegionID, ZoneID, AreaID, DistID, variantID, flavorID, SalesmanLoginID, businessId, EmpId | GeographicalArea, LoginUser, Employee, RouteMaster, Distribution | dynamic SQL; uses fn_Outlets |
| SalesClosingReportKreamy | `SalesClosingReportKreamy` | FromDate, Loginid, BusinessId | DepartureVehicle, Departure_Arrival_Buffer, Employee, OutletSale, Products |  |

## Targets vs achievement (30)

| Report | Procedure | Parameters | Main tables | Notes |
|---|---|---|---|---|
| DistributionPrimaryTargetVsAchievementSKUWise | `Distributions_SKUWise_PrimaryTargetVsAchievementReal` | FromDate, ToDate, RegionID, ZoneID, AreaID, DistID | GeographicalArea, Distribution, ProductTypes, Products, ProductVariant |  |
| DistributionPrimaryTargetVsAchievementSKUWiseArea | `Target_Summary_Area_Primary_Demo` | FromDate, ToDate, GeoSuperID, businessId, EmpId | GeographicalArea, Products, products_BT, ProductVariant, ProductFlavors | test/old version? |
| DistributionPrimaryTargetVsAchievementSKUWiseDistributions | `Target_Summary_Distributions_Primary_demo` | FromDate, ToDate, GeoSuperID, businessId, EmpId | GeographicalArea, Products, products_BT, ProductVariant, ProductFlavors | test/old version? |
| DistributionPrimaryTargetVsAchievementSKUWiseDistributor | `Target_Summary_Distributors_Primary_Demo` | FromDate, ToDate, GeoSuperID, businessId, EmpId | GeographicalArea, Products, products_BT, ProductVariant, ProductFlavors | test/old version? |
| DistributionPrimaryTargetVsAchievementSKUWiseRegions | `Target_Summary_Regions_Primary_Demo` | FromDate, ToDate, GeoSuperID, businessId, EmpId | GeographicalArea, Products, products_BT, ProductVariant, ProductFlavors | test/old version? |
| DistributionPrimaryTargetVsAchievementSKUWiseZones | `Target_Summary_Zones_Primary_Demo` | FromDate, ToDate, GeoSuperID, businessId, EmpId | GeographicalArea, Products, products_BT, ProductVariant, ProductFlavors | test/old version? |
| Distributions_SkuWise_TargetVsAchievement | `Distributions_SKUWise_TargetVsAchievement` | FromDate, ToDate, RegionID, ZoneID, AreaID, DistID, businessId, EmpId | GeographicalArea, Distribution, distribution_BT, Products, products_BT | uses fn_Outlets |
| List_Distribution_Target_Percentage | `List_Scheme_V2` | TargetType | TargetPercentageSplitMaster, TargetPercentageSplitDetail, Distribution, ProductVariant, ProductTypes |  |
| NumericTarVsAvail | `spTargetsvcAvailReport` | FromDate, ToDate, RegionId, ZoneId, AreaId, DistributionId, businessId | Distribution, distribution_BT, RouteMaster, RouteMaster_BT, RouteMapping | uses fn_Outlets, GeographicalAreaView |
| Primary_Target_Summary_All_Distributions | `Target_Summary_Regions_Primary_AllDistributions` | FromDate, ToDate, GeoID, businessId | GeographicalArea, Employee, Distribution, distribution_BT, GeoMapping |  |
| primarytracking | `spTrackPrimaryTarget` | date, RegionId, Zoneid, Areaid, Distid, businessId | GeographicalArea, Distribution, distribution_BT, DeliveryOrderPlant, DeliveryOrderPlantDtl |  |
| PrimaryVsTargetAchievment | `sp_PrimaryVsTargetAchievment_Sale2023` | UnitId, regionid, zoneId, areaId, distributionId, routeId | GeographicalArea, HolidayCalendar, SalesSummary_NRP, Products, ProductFlavors |  |
| Route_Target_vs_Route_Sale | `Sale_DistributionWiseRouteAndSalemanTargets` | FromDate, ToDate, RegionID, ZoneID, AreaID, DistID, variantID, flavorID, SalesmanLoginID, businessId, EmpId | GeographicalArea, LoginUser, Employee, RouteMaster, Distribution | dynamic SQL; uses fn_Outlets |
| rptTargetPercentageList | `List_TargetPercentage` |  | TargetPercentage, Products, ProductVariant, ProductFlavors, Distribution |  |
| Sale_RouteWise_SkuWise | `Sale_DistributionWiseRouteAndSalemanTargets` | FromDate, ToDate, RegionID, ZoneID, AreaID, DistID, variantID, flavorID, SalesmanLoginID, businessId, EmpId | GeographicalArea, LoginUser, Employee, RouteMaster, Distribution | dynamic SQL; uses fn_Outlets |
| Secondary_Credit_Target_vs_Achievment | `spCreditTarVsAch` | RegionId, ZoneId, AreaId, DistributionId, FromDate, ToDate, businessId | outletsale_ledger_Detail, Distribution, outletsale_ledger_header, DistributionTarget, DistributionTargetDetail | uses fn_Outlets, GeographicalAreaView, ProductRates |
| Secondary_Credit_Target_vs_Achievment_Detail | `spCreditTarVsAch` | RegionId, ZoneId, AreaId, DistributionId, FromDate, ToDate, businessId | outletsale_ledger_Detail, Distribution, outletsale_ledger_header, DistributionTarget, DistributionTargetDetail | uses fn_Outlets, GeographicalAreaView, ProductRates |
| SecondaryVsTargetAchievment | `sp_SecondaryVsTargetAchievment` | UnitId, regionid, zoneId, areaId, distributionId, routeId, tse, psr | GeographicalArea, Distribution, Products, ProductFlavors, ProductVariant | uses fn_Outlets, OutletMapView |
| Target_Detail_Primary_Employee | `Target_Detail_Primary_Employee` | FromDate, ToDate, EmployeeID, GeoType | GeographicalArea, Distribution, GeoMapping, Employee, DeliveryOrderPlant |  |
| Target_Detail_Secondary_Distributor_Staff | `Target_Detail_Secondary_Distributor_Staff` | FromDate, ToDate, DistributionID | OutletSale, RouteMaster, DistributionTarget, Distribution, DistributionMapping |  |
| Target_Detail_Secondary_Employee | `Target_Detail_Secondary_Employee` | FromDate, ToDate, EmployeeID, GeoType, businessId | GeographicalArea, OutletSale, Distribution, distribution_BT, GeoMapping |  |
| Target_Summary_All_Distributions | `Target_Summary_AllDistributors_Secondary` | FromDate, ToDate, GeoSuperID, businessId | GeographicalArea, DistributionTarget, DistributionTargetDetail, Products, OutletSale |  |
| Target_Summary_Areas_Primary | `Target_Summary_Areas_Primary` | FromDate, ToDate, GeoSuperID, businessId | GeographicalArea, DeliveryOrderPlant, DeliveryOrderPlantDtl, Distribution, distribution_BT |  |
| Target_Summary_Areas_Secondary | `Target_Summary_Areas_Secondary` | FromDate, ToDate, GeoSuperID, businessId | GeographicalArea, OutletSale, RouteMaster, Distribution, distribution_BT |  |
| Target_Summary_Distributors_Primary | `Target_Summary_Distributors_Primary` | FromDate, ToDate, GeoSuperID, businessId | DeliveryOrderPlant, DeliveryOrderPlantDtl, Distribution, distribution_BT, GeographicalArea |  |
| Target_Summary_Distributors_Secondary | `Target_Summary_Distributors_Secondary` | FromDate, ToDate, GeoSuperID, businessId | OutletSale, RouteMaster, Distribution, distribution_BT, GeographicalArea |  |
| Target_Summary_Regions_Primary | `Target_Summary_Regions_Primary` | FromDate, ToDate, GeoSuperID, businessId | GeographicalArea, DeliveryOrderPlant, DeliveryOrderPlantDtl, Employee, Distribution |  |
| Target_Summary_Regions_Secondary | `Target_Summary_Regions_Secondary` | FromDate, ToDate, GeoSuperID, businessId | GeographicalArea, DistributionTarget, DistributionTargetDetail, Products, OutletSale |  |
| Target_Summary_Zones_Primary | `Target_Summary_Zones_Primary` | FromDate, ToDate, GeoSuperID, businessId | GeographicalArea, DeliveryOrderPlant, DeliveryOrderPlantDtl, Employee, Distribution |  |
| Target_Summary_Zones_Secondary | `Target_Summary_Zones_Secondary` | FromDate, ToDate, GeoSuperID, businessId | GeographicalArea, Employee, OutletSale, RouteMaster, Distribution |  |

## Primary sales and plant orders (15)

| Report | Procedure | Parameters | Main tables | Notes |
|---|---|---|---|---|
| DistributionOrderPlanning | `DistributionOrderPlanning` | RegionID, ZoneID, AreaID, DistID, Date | GeographicalArea, OrderToPlant, distributionOrderPlanning_header, distributionOrderPlanning_Detail, OrderToPlantDetail |  |
| DistributionOrderPlanningDetail | `DistributionOrderPlanningDetail` | headerId, distributionId, plannedDate | distributionOrderPlanning_header, distributionOrderPlanning_Detail, OrderToPlant, OrderToPlantDetail, Products |  |
| DistributionOrderPlanningSkuWise | `DistributionOrderPlanningForMytesting` | RegionID, ZoneID, AreaID, DistID, Date | GeographicalArea, OrderToPlant, OrderToPlantDetail, Distribution, distributionOrderPlanning_header | test/old version? |
| KeyAccountOrderInvoice | `List_KeyAccountOrderDetailPrimary` | OrderId | LoginUser, Employee, KeyAccountOrder, KeyAccountCustomer, KeyAccountOrderDetail |  |
| keyAccountsOutletWiseSaleReport | `sp_keyAccountsOutletWiseSaleReport` | startDate, endDate | GeographicalArea, Employee, OrderMaster, OrderDetail, RouteMaster | uses vwProduct |
| keyAccountsRouteWiseSaleReport | `sp_keyAccountsRouteWiseSaleReport` | startDate, endDate | GeographicalArea, Employee, OrderMaster, OrderDetail, RouteMaster | uses vwProduct |
| List_KeyDeliveryKeyAccountDetail | `List_KeyDeliveryKeyAccountDetail` | OrderId | LoginUser, Employee, KeyAccountOrder, DeliveryKeyAccountOrder, KeyAccountCustomer |  |
| OrderPlanning_Primary | `OrderPlanning_Primary` | PlanningMonth, PlanningYear, RegionId, AreaId | GeographicalArea, PrimaryOrderPlanningDetail, PrimaryOrderPlanningMaster, PrimaryOrderPlanningGroup, Products |  |
| PrimarReturnableReport | `List_PrimaryReturnableReport` | OrderId | primary_receivable_header, primary_receivable_detail, Distribution |  |
| Primary_secondary_sale_comparison | `sp_getCEOSaleReportByRegion` | dateSearch, businessId | GeographicalArea, Distribution, distribution_BT, DistributionPrimaryTarget, DistributionPrimaryTargetDetail |  |
| PrimaryOrderInvoice | `List_OrderToPlantDetailPrimary` | OrderId | LoginUser, Employee, OrderToPlant, Distribution, GeographicalArea |  |
| PrimaryReturnAble | `sp_primaryReturnAbleDetail` |  | primary_returnable_header, Distribution |  |
| PrimaryReturnAbleDetail | `sp_getReturnAbleDetail` | headerId, startDate, endDate | primary_receivable_detail |  |
| PrimaryReturnAbleHeader | `sp_getReturnAbleHeader` | regionId, zoneId, areaId, distId, startDate, endDate | primary_receivable_detail, primary_returnable_header, Distribution | uses GeographicalAreaView |
| Sale_Primary_Secondary_Analysis | `Sale_Primary_Secondary_Analysis` | FromDate, ToDate, GeoSuperID, businessId | GeographicalArea, OutletSale, RouteMaster, Distribution, distribution_BT |  |

## Credit, collections and ledgers (25)

| Report | Procedure | Parameters | Main tables | Notes |
|---|---|---|---|---|
| Credit_report_by_sale_in_rupees_area_wise | `spCreditReportBySalesInRupees` | FromDate, ToDate, RegionId, ZoneId, AreaId, DistributionId, RouteId, businessId | RouteMaster, RouteMaster_BT, Distribution, distribution_BT, RouteMapping | uses fn_Outlets, GeographicalAreaView |
| Credit_report_by_sale_in_rupees_Disribution_wise | `spCreditReportBySalesInRupees` | FromDate, ToDate, RegionId, ZoneId, AreaId, DistributionId, RouteId, businessId | RouteMaster, RouteMaster_BT, Distribution, distribution_BT, RouteMapping | uses fn_Outlets, GeographicalAreaView |
| Credit_report_by_sale_in_rupees_Outlet_wise | `spCreditReportBySalesInRupees` | FromDate, ToDate, RegionId, ZoneId, AreaId, DistributionId, RouteId, businessId | RouteMaster, RouteMaster_BT, Distribution, distribution_BT, RouteMapping | uses fn_Outlets, GeographicalAreaView |
| Credit_report_by_sale_in_rupees_Route_wise | `spCreditReportBySalesInRupees` | FromDate, ToDate, RegionId, ZoneId, AreaId, DistributionId, RouteId, businessId | RouteMaster, RouteMaster_BT, Distribution, distribution_BT, RouteMapping | uses fn_Outlets, GeographicalAreaView |
| Credit_report_by_sale_in_rupees_zone_wise | `spCreditReportBySalesInRupees` | FromDate, ToDate, RegionId, ZoneId, AreaId, DistributionId, RouteId, businessId | RouteMaster, RouteMaster_BT, Distribution, distribution_BT, RouteMapping | uses fn_Outlets, GeographicalAreaView |
| CreditNote_Detail | `CreditNote_Secondary_Distributions_SKU_Wise` | creditNoteId | creditNote, saleReturn, CreditNoteDetail, Products |  |
| CreditNote_Secondary_Distributions_Sku_Wise | `CreditNote_Secondary_Distributions_SKU_Wise_v1` | FromDate, ToDate, RegionID, ZoneID, AreaID, DistID, RouteID, OutletID, businessId | GeographicalArea, Distribution, creditNote, CreditNoteDetail, RouteMapping | uses fn_Outlets |
| DistributorDayCloseDetailReport | `CashCollectedDetailDirectReceiptsReport` | RowId | LoginUser, Employee, DirectSaleReceipt, DirectSaleReceiptDetail, endofDayDetail |  |
| DnReceiptDetail | `DnRecieptDetailModify` | RegionID, fromDate, toDate, Status | GeographicalArea, Employee, LoginUser, DnReceipt, Distribution | test/old version? |
| DnReceiptsReport | `DnRecieptCounts` | RegionID, fromDate, toDate | GeographicalArea, DnReceipt, Distribution, DistributionWarehouse |  |
| DriverPaymentTracking | `DriverPaymentTracking_Report` | Date, DriverId, businesstypeId | Departure_Arrival_Buffer, OrderMaster, OutletSale, PaymentModes, Employee |  |
| getCustomerLedgerReport | `getCustomerLedgerReport` | FromDate, ToDate, OutletID, businessId | OutletSale, outletsale_ledger_Detail, outletsale_ledger_header, PaymentModes, Departure_Arrival_Buffer | uses fn_Outlets |
| outletsale_ledger | `outletsale_ledger` | FromDate, ToDate, RegionID, ZoneID, AreaID, DistributionId, RouteId, OutletId, BusinessId | outletsale_ledger_Detail, outletsale_ledger_header, RouteMapping, RouteMaster, RouteMaster_BT | uses fn_Outlets, GeographicalAreaView |
| Outletsale_ledger_Regionwise | `outletsale_ledger_Region` | FromDate, ToDate, businessId | outletsale_ledger_Detail, outletsale_ledger_header, RouteMapping, RouteMaster, Distribution | uses fn_Outlets, GeographicalAreaView |
| outletsale_ledger_salesman | `Salesman_ledger` | FromDate, ToDate, RegionID, ZoneID, AreaID, DistributionId, RouteId | salesman_ledger_Detail, salesman_ledger_header, RouteMaster, Distribution, Employee | uses GeographicalAreaView |
| outletsale_ledger_Salesmandetail | `Salesman_ledgerDetail` | FromDate, ToDate, RouteId, Openingbalance, businessId | salesman_ledger_header, salesman_ledger_Detail, RouteMaster, Employee, LoginUser |  |
| outletsale_ledgerdetails | `outletsale_ledgerDetail` | FromDate, ToDate, OutletId, Openingbalance, businessId | outletsale_ledger_header, outletsale_ledger_Detail | uses fn_Outlets |
| Sale_Summary_Credit_Area | `Sale_Summary_Credit_Area` | FromDate, ToDate, GeoSuperID | GeographicalArea, Employee, OutletSale, Distribution, GeoMapping |  |
| Sale_Summary_Credit_Distribution | `Sale_Summary_Credit_Distribution` | FromDate, ToDate, GeoSuperID | OutletSale, Distribution, GeographicalArea, DistributionMapping, Employee |  |
| Sale_Summary_Credit_Region | `Sale_Summary_Credit_Region` | FromDate, ToDate, GeoSuperID | GeographicalArea, OutletSale, Distribution, GeoMapping, Employee |  |
| Sale_Summary_Credit_Region_Distribution | `Sale_Summary_Credit_Region_Distribution` | FromDate, ToDate | GeographicalArea, OutletSale, Distribution, DistributionMapping, Employee |  |
| Sale_Summary_Credit_Retailer | `Sale_Summary_Credit_Retailer` | FromDate, ToDate, DistributionID | OutletSale, OutletSaleDetail, OutletSaleScheme, Distribution, OutletPayments |  |
| Sale_Summary_Credit_Zone | `Sale_Summary_Credit_Zone` | FromDate, ToDate, GeoSuperID | GeographicalArea, Employee, OutletSale, Distribution, GeoMapping |  |
| SalesmanGhalla_Detail | `SalesmanGhalla_Detail_v1` | FromDate, RegionId, ZoneId, AreaId, DistributionId | GeographicalArea, RouteMaster, LoginUser, Employee, RouteSchedule |  |
| SalesmanGhalla_summary | `SalesmanGhalla_summary` | FromDate, ToDate | GeographicalArea, salesmanWalletDetail, LoginUser, Employee, RouteSchedule |  |

## Stock, dispatch and vehicles (15)

| Report | Procedure | Parameters | Main tables | Notes |
|---|---|---|---|---|
| AssetMovementForm | `Sp_AssetMovementForm` | AssetId, businessId | Asset, AssetType, Distribution, DistributionWarehouse, GeographicalArea |  |
| AssetMovementReport19Ltr | `Sp_AssetMovementForm` | AssetId, businessId | Asset, AssetType, Distribution, DistributionWarehouse, GeographicalArea |  |
| CSDLoadSheet | `sp_CSDOutloadSheet` | startDate, employeeId | Employee, RouteSchedule, RouteSchedule_Deliverman, RouteMaster, Departure_Arrival_Buffer |  |
| DistributionInventoryReport | `sp_inventory` | distributionId, startDate, endDate, businessId | DistributionStock, Products, products_BT, OutletSale, OutletSaleDetail |  |
| ForeCast_Details | `ForeCast_Departure_Sale` | FromDate, ToDate, GeoID, SaleType | RouteMaster, Products, ProductVariant, ProductFlavors, ProductTypes |  |
| Invoive_Vehicle_Departure | `Get_Vehicle_Departure` | DepartureId | DepartureVehicle, DepartureVehicleDetail, Distribution, RouteMaster, Employee |  |
| List_Vehicle_Departure_Detail | `List_VehicleDeparture_Detail` | DepartureId | DepartureVehicle, Distribution, DepartureVehicleDetail, Products, ProductVariant |  |
| Region_Wise_SKU_Wise_Departure_Arrival_Report | `Region_and_SKU_Wise_Departure_And_Arrivel` | RegionID, FromDate, ToDate, businessId | DepartureVehicle, DepartureVehicleDetail, Products, products_BT, ProductVariant | uses GeographicalAreaView |
| rptVehicleDepartureList | `List_VehicleDeparture_V2_Modify` | RegionID, ZoneID, AreaID, DistID, DepartureDate, businessId | GeographicalArea, Employee, DepartureVehicle, Distribution, distribution_BT | test/old version? |
| Stock_Distribution | `Stock_Distribution` | Region, ZoneID, AreaID, DistID, ToDate, businessId, EmpId | GeographicalArea, GeoMapping, Employee, Distribution, distribution_BT |  |
| Stock_Distribution_Detail | `Stock_Distribution_Detail` | DistributionID, ProductTypeID, ToDate, businessId | products_BT, Distribution, DistributionStock, ProductFlavors, Products |  |
| Stock_Distributions_Details_Sku_Wise | `Stock_Distribution_Details_SKU_Wise_V1` | ToDate, RegionID, businessId, EmpId | GeographicalArea, Distribution, Products, primary_returnable_header, distribution_BT | uses GeographicalAreaView |
| StockForeCast_Vs_Execution | `StockForeCast_Vs_Execution` | startdate, enddate, RegionID, ZoneID, AreaID, DistID, RouteID | GeographicalArea, StockForecastMaster, StockForecastDetail, LoginUser, RouteSchedule |  |
| stockmovementreport | `sp_stockMovementRPt` | startDate, endDate, regionId, zoneId, areaId, distributionId, businessId, EmpId | GeographicalArea, DistributionStock, Products, Distribution, distribution_BT |  |
| SupplyChainReport | `sp_SupplyChainReport` | startDate, endDate, distributionId, routeId, businessId | Products, products_BT, Orders_Buffer, OrderDetail, OrderMaster | uses fn_Outlets |

## Deals, discounts and schemes (21)

| Report | Procedure | Parameters | Main tables | Notes |
|---|---|---|---|---|
| DealsWisePriceOffDetailReport | `DealsWiseReportPriceOffDetail` | FromDate, ToDate, DealType | GeographicalArea, OutletSaleDetail, DealsBundleDetail, DealsBundle, OutletSale |  |
| DealsWisePriceOffReport | `DealsReportByDealsType` | FromDate, ToDate, DealType | GeographicalArea, OutletSaleDetail, DealsBundleDetail, DealsBundle, OutletSale |  |
| DealsWiseReport | `DealsReportByDealsType` | FromDate, ToDate, DealType | GeographicalArea, OutletSaleDetail, DealsBundleDetail, DealsBundle, OutletSale |  |
| DealsWiseReportDetail | `DealsReportByDealsTypeDetail` | FromDate, ToDate, DealType | GeographicalArea, OutletSaleDetail, DealsBundleDetail, DealsBundle, OutletSale |  |
| GetSaleDealsInformation | `sp_GetSaleDealsInformation` | fromDate, ToDate, RegionId, zoneId, areaId, distributionId, routeId, businessId, EmpId | GeographicalArea, DealsBundleDetail, OutletSale, OrderMaster, RouteMaster | uses fn_Outlets |
| GetSaleDealsInformation_Distribution | `sp_GetSaleDealsInformation_Distribution` | fromDate, ToDate, RegionId, zoneId, areaId, distributionId, routeId, businessId, EmpId | GeographicalArea, DealsBundleDetail, OutletSale, RouteMaster, Distribution | uses fn_Outlets |
| List_Scheme | `List_Scheme` |  | ProductVariant, ProductTypes, GeographicalArea, GeoDivisionTypes, SchemeDetail |  |
| orderBundleDetail | `getOrderBundleDetail` | startDate, endDate | GeographicalArea, OrderBundle, PromotionBundle, OrderMaster, Outlet |  |
| orderBundleSummary | `getOrderBundleCount` | startDate, endDate | GeographicalArea, OrderBundle, OrderMaster, Distribution, OutletSale | uses GeographicalAreaView |
| Outlet_Discounts_Areas | `Outlet_Discounts_Areas` | ZoneId, FromDate, ToDate | GeographicalArea, OutletSale, Products, OutletTagToDistribution, Outlet |  |
| Outlet_Discounts_Distributions | `Outlet_Discounts_Distributions` | AreaId, FromDate, ToDate | GeographicalArea, OutletSale, Products, OutletTagToDistribution, Outlet |  |
| Outlet_Discounts_Region_Detail | `Outlet_Discounts_Regions_Detail` | RegionId, FromDate, ToDate | Outlet, OutletSale, Products, OutletTagToDistribution, RouteMapping |  |
| Outlet_Discounts_Regions | `OUTLET_Discounts_Regions` | TargetMonth | GeographicalArea, OutletSale, Products, OutletTagToDistribution, Outlet |  |
| Outlet_Discounts_Regions_Test | `OUTLET_Discounts_Regions` | TargetMonth | GeographicalArea, OutletSale, Products, OutletTagToDistribution, Outlet | test/old version? |
| Outlet_Discounts_Routes | `Outlet_Discounts_Routes` | DistributionId, FromDate, ToDate | OutletSale, Products, OutletTagToDistribution, Outlet, RouteMapping |  |
| Outlet_Discounts_Zones | `Outlet_Discounts_Zones` | RegionId, FromDate, ToDate | GeographicalArea, OutletSale, Products, OutletTagToDistribution, Outlet |  |
| rptIncentiveList | `List_Incentives` | IncentiveTypeId | ProductTypes, Designations, Incentives, IncentivesPeriod, IncentivesTypes |  |
| rptSchemeList | `List_Scheme` |  | ProductVariant, ProductTypes, GeographicalArea, GeoDivisionTypes, SchemeDetail |  |
| Sale_DistributionWiseCommissions1 | `Sale_DistributionWiseCommissions1` | FromDate, ToDate, RoleID, DistID, SalesmanLoginID | GeographicalArea, LoginUser, Employee, INC_VariantBasedComission, INC_FlavorBasedComission |  |
| Sale_DistributionWiseCommissions2 | `Sale_DistributionWiseCommissions2` | FromDate, ToDate, RoleID, RegionID, ZoneID, AreaID, DistID, SalesmanLoginID | GeographicalArea, LoginUser, Employee, Distribution, INC_VariantBasedComission | dynamic SQL |
| Sale_DistributionWiseIncentives | `Sale_DistributionWiseIncentives` | FromDate, ToDate, RoleID, RegionID, ZoneID, AreaID, DistID, SalesmanLoginID | GeographicalArea, INC_PercentageBasedIncentive, INC_ProductBasedIncentive, LoginUser, Employee | dynamic SQL |

## Orders and execution (42)

| Report | Procedure | Parameters | Main tables | Notes |
|---|---|---|---|---|
| DeliveryExecutionSummary | `OrderExecution_Summary` | FromDate, ToDate, RegionID, ZoneID, AreaID, DistID, RouteID, businessId | GeographicalArea, OrderMaster, RouteMaster, Distribution, OrderDetail | uses fn_Outlets |
| DeliveryExecutionSummaryDetail | `OrderExecution_Summary_Detail` | FromDate, ToDate, RegionID, ZoneID, AreaID, DistID, RouteID, businessId | GeographicalArea, OrderMaster, OrderMapping, RouteMaster, RouteType | uses fn_Outlets |
| DistributionVSPresellerOrderRpt | `sp_GetDistributionOrderRpt` | startDate, endDate, regionId, zoneId, areaId, distributionId, businessId | GeographicalArea, OrderMaster, OrderDetail, RouteMapping, RouteMaster | uses fn_Outlets |
| getOrderInvoiceDetail_SalesTaxInvoice | `getOrderInvoiceDetail_SalesTaxInvoice` | InputString | DistributionWarehouse, OutletSale, OrderMaster, OrderDetail, Products | uses fn_Outlets |
| List_Order_Receiving | `List_Order_Receiving` | FromDate, ToDate, UnitID, businessId | GRN, GRNDtl, DeliveryOrderPlant, Distribution, Products |  |
| List_Order_Receiving_New | `List_Order_Receiving_modify` | FromDate, ToDate, RegionID, ZoneID, AreaID, DistributionID, UnitID | GeographicalArea, GRN, GRNDtl, DeliveryOrderPlant, Distribution | test/old version? |
| Live_Sale_Bookin_Distributon_Form | `LiveSale_Booking_DistributionForm` | FromDate, ToDate, GeoSuperID | LoginUser, Employee, Distribution, LoginLogAndroid, OutletSale | uses GeographicalAreaView |
| Live_Sales_Bookin_AllRegion | `LiveSale_Booking_AllRegions` | FromDate, ToDate | LoginUser, GeographicalArea, Employee, Distribution, LoginLogAndroid | uses GeographicalAreaView |
| Live_Sales_Bookin_Areas | `LiveSale_Booking_Area` | FromDate, ToDate, GeoSuperID | LoginUser, Employee, Distribution, LoginLogAndroid, OutletSale | uses GeographicalAreaView |
| Live_Sales_Bookin_Distributons | `LiveSale_Booking_Distribution` | FromDate, ToDate, GeoSuperID | LoginUser, Employee, Distribution, LoginLogAndroid, OutletSale | uses GeographicalAreaView |
| Live_Sales_Bookin_Region | `LiveSale_Booking_Region` | FromDate, ToDate, GeoSuperID | LoginUser, GeographicalArea, Employee, Distribution, LoginLogAndroid | uses GeographicalAreaView |
| Live_Sales_Bookin_Zone | `LiveSale_Booking_Zone` | FromDate, ToDate, GeoSuperID | LoginUser, Employee, Distribution, LoginLogAndroid, OutletSale | uses GeographicalAreaView |
| OrderBookerTracking | `sp_GetCallPlanningSaleDate` | FromDate, ToDate, regionId, zoneId, areaId, distributionId, routeId, businessId | GeographicalArea, outlet_BT, OrderMaster, Products, OutletSale | uses fn_Outlets |
| OrderExecution_Company | `OrderExecution_Company` | FromDate, ToDate, RegionID, AreaID, ZoneID, DistID, businessId | GeographicalArea, OrderMaster, Employee, GeoMapping, OutletSale |  |
| OrderExecution_Company_AllDistribution | `OrderExecution_Company_AllDistribution` | FromDate, ToDate, RegionID, AreaID, ZoneID, DistID, CreatedBy | GeographicalArea, OrderMaster, Distribution, OutletSale, OrderDetail |  |
| OrderExecution_Company_Routes | `OrderExecution_Company_Routes` | FromDate, ToDate, DistributionId, CreatedBy | OrderMaster, OutletSale, OrderDetail, OutletSaleDetail, OutletSaleScheme |  |
| OrderExecution_Distribution_Routes | `OrderExecution_Distribution_Routes` | FromDate, ToDate, DistributionId, businessId | OutletSale, OrderDetail, OrderMaster, OutletSaleDetail, OutletSaleScheme | uses fn_Outlets |
| OrderExecution_Distributor | `OrderExecution_Distributor` | FromDate, ToDate, RegionID, AreaID, ZoneID, DistID, businessId | GeographicalArea, Employee, GeoMapping, OutletSale, OrderDetail |  |
| OrderInvoice | `List_OrderDetail` | OrderId | OrderMaster, Distribution, RouteMaster, Outlet, OrderDetail |  |
| PerformingRatingScale | `salesteamkpiReport_order` | FromDate, toDate, RegionId, ZoneId, AreaId, DistributionId, businessId, EmpId, routeId | GeographicalArea, RouteMaster, Distribution, RouteMaster_BT, OrderMaster | dynamic SQL; uses fn_Outlets |
| PreSeller_Detail_Distribution_Report | `PreSeller_Detail_report` | DistributionId, AreaID, ZoneID, RegionID, FromDate, ToDate, businessId | RouteMapping, RouteMaster, RouteMaster_BT, Distribution, distribution_BT | uses fn_Outlets, GeographicalAreaView |
| Preseller_Detail_GeoLocations | `Order_Detail_GeoLocation` | FromDate, ToDate, GeoID, GeoType | GeographicalArea, OrderMaster, OrderDetail, Products, ProductVariant |  |
| PreSeller_Detail_Report | `PreSeller_Detail_report` | DistributionId, AreaID, ZoneID, RegionID, FromDate, ToDate, businessId | RouteMapping, RouteMaster, RouteMaster_BT, Distribution, distribution_BT | uses fn_Outlets, GeographicalAreaView |
| Preseller_SaleDetail_GeoLocation | `Preseller_SaleDetail_GeoLocation` | FromDate, ToDate, GeoID, GeoType | RouteMaster, OrderMaster, OutletSale, OutletSaleDetail, Products |  |
| PreSeller_Summary_allRegion | `sp_PreSeller_Summary_allRegion` | StartDate, endDate, geoid | GeographicalArea, Employee, LoginUser, OutletSale, OrderMaster |  |
| PreSeller_Summary_Area | `sp_PreSeller_Summary_Area` | StartDate, endDate, geoid | GeographicalArea, Employee, LoginUser, OutletSale, OrderMaster |  |
| PreSeller_Summary_Distribution | `sp_PreSeller_Summary_Distribution` | StartDate, endDate, geoid | GeographicalArea, Employee, LoginUser, OutletSale, OrderMaster |  |
| PreSeller_Summary_Region | `sp_PreSeller_Summary_Region` | StartDate, endDate, geoid | GeographicalArea, Employee, LoginUser, OutletSale, OrderMaster |  |
| PreSeller_Summary_Report | `sp_PreSeller_Summary_Report` | StartDate, endDate, RegionId, ZoneId, AreaId, DistId | GeographicalArea, OrderMaster, CallPlanning, Outlet, Employee |  |
| PreSeller_Summary_Zone | `sp_PreSeller_Summary_Zone` | StartDate, endDate, geoid | GeographicalArea, Employee, LoginUser, OutletSale, OrderMaster |  |
| PreSellerKPIs_report | `sp_getPreSellerKPIsForMyTest` | date, regionId, zoneId, areaId, distributionId | OrderMaster, RouteMapping, GeographicalArea, Outlet, RouteMaster | test/old version?; uses GeographicalAreaView |
| RetailerDeviceTrackingReportOrdersDetail | `RetailerDeviceTrackingReportOrdersDetail` | deviceId, FromDate, ToDate | OrderDetail, OrderMaster | uses OutletMapView |
| RetailerOrderVsExecution | `spOrderVsExecutionReport` | fromDate, toDate, RegionID, AreaID, DistributionID, RouteID, OutletID, Status | OutletSale, LoginUser, Employee, GeographicalArea, OrderMaster |  |
| saleAgainstOrders | `spGetorderVsExecution` | regionId, zoneId, areaId, distributionId, routeId, startDate, endDate, businessId | LoginUser, Employee, OrderMaster, OrderDetail, RouteMapping | uses fn_Outlets, GeographicalAreaView |
| SaleInvoices_OrdersToPrint | `getOrderInvoiceDetail_new` | InputString | Employee, OrderMaster, Distribution, distribution_BT, LoginUser | uses fn_Outlets |
| SaleInvoices_OrdersToPrint_new | `getOrderInvoiceDetail_new` | InputString | Employee, OrderMaster, Distribution, distribution_BT, LoginUser | uses fn_Outlets |
| SaleInvoices_OrdersToPrint_old | `getOrderInvoiceDetail_new` | InputString | Employee, OrderMaster, Distribution, distribution_BT, LoginUser | test/old version?; uses fn_Outlets |
| salesteamkpiReport_order | `salesteamkpiReport_order` | FromDate, toDate, RegionId, ZoneId, AreaId, DistributionId, businessId, EmpId, routeId | GeographicalArea, RouteMaster, Distribution, RouteMaster_BT, OrderMaster | dynamic SQL; uses fn_Outlets |
| salesteamkpiReport_OrderN_1 | `salesteamkpiReport_order_NminusOne` | FromDate, toDate, RegionId, ZoneId, AreaId, DistributionId, businessId, EmpId, routeId, ismobileCall, geotype, UnitId | GeographicalArea, RouteMaster, OutletSale, OutletSaleDetail, Distribution | dynamic SQL |
| secondaryOrderRetailerReport | `secondaryOrderRetailerReport` | RegionID, ZoneID, AreaID, DistributionId, RouteId, OutletId, FromDate, ToDate | OrderMaster, OrderDetail, Products, ProductVariant, ProductFlavors | uses GeographicalAreaView |
| sp_orderVsSaleReport | `sp_orderVsSaleReport` | fromDate, toDate, regionId, zoneId, areaId, distributionId, routeId, businessId | Products, Distribution, distribution_BT, RouteMaster, PreSellerRoute | uses GeographicalAreaView |
| sporderVsSaleReport | `sp_orderVsSaleReport` | fromDate, toDate, regionId, zoneId, areaId, distributionId, routeId, businessId | Products, Distribution, distribution_BT, RouteMaster, PreSellerRoute | uses GeographicalAreaView |

## Secondary sales (68)

| Report | Procedure | Parameters | Main tables | Notes |
|---|---|---|---|---|
| aiprediction | `sp_GetSalesHistory_for_AiReport` | month, year | GeographicalArea, AIpredictionHeader, AIpredictionDetail, Distribution, RouteMaster |  |
| FakeSalesDetail | `DemospFakeSaleDetail` | fromDate, ToDate, RegionId, ZoneId, AreaId, DistributionId | Employee, LoginUser, OutletSale, OutletSaleDetail, Outlet | test/old version?; uses GeographicalAreaView |
| List_TABWiseSale | `List_TABWiseSale` | RegionID, fromDate, toDate | GeographicalArea, Employee, RouteMaster, OutletSale, Distribution |  |
| National_Wise_Secondary_Sale | `National_wise_Secondary_Sale` | FromDate, ToDate, Region, ZoneId, AreaId, DistId | GeographicalArea, RouteMaster, OutletSale, OutletSaleDetail, Outlet |  |
| NoOutletSale | `No_outletsale_report` | FromDate, ToDate, RegionId, ZoneID, AreaId, DistributionID, RouteId, businessId | GeographicalArea, NoOutletSale, Reason, RouteMapping, RouteMaster | uses fn_Outlets |
| outletSaleDetail_report | `sp_getOutletSaleHistory` | outletId | Outlet, OutletSale, OutletSaleDetail |  |
| OutletSaleHistory | `SaleHistoryOnspotDetails` | Date, RegionID, ZoneID, AreaID, DistID, RouteID | OutletSale, OutletSaleDetail, Distribution, LoginUser, UserGroups | uses GeographicalAreaView |
| Region_Wise_Buyers_NonBuyers_Distribution_Routes | `Region_Wise_Buyers_NonBuyers_Distribution_Routes` | FromDate, ToDate, RouteId, DistributionID, AreaId, ZoneId, RegionId | Outlet, OutletSale, OutletSaleDetail | uses OutletMapView |
| Region_Wise_Secondary_Sale_Detail | `Region_Wise_Secondary_Sale_Detail` | FromDate, ToDate, RegionId, ZoneId, AreaId, DistId, RouteID | GeographicalArea, Outlet, RouteMapping, RouteMaster, Distribution |  |
| ReturnDetailById_Report | `spgetreturnSaleDetailById` | ReturnSaleId | ReturnSale, ReturnSaleDetail, ReturnSaleType, Products, KeyAccountOrder |  |
| Route_wise_SKU_Sales | `Sale_Outlet_SKU_Wise` | DistributionId, RouteId, AreaID, ZoneID, RegionID, ProductTypeID, FromDate, ToDate, businessId, EmpId | Employee, OutletSale, OutletSaleDetail, Products, ProductVariant | uses fn_Outlets, GeographicalAreaView |
| Sale_Buyers_NonBuyers_Area | `Sale_Buyers_NonBuyers_Area` | FromDate, ToDate, GeoSuperID | GeographicalArea, OutletSale, GeoMapping, Employee | uses OutletMapView |
| Sale_Buyers_NonBuyers_Distribution | `Sale_Buyers_NonBuyers_Distribution` | FromDate, ToDate, GeoSuperID | GeographicalArea, OutletSale, GeoMapping, Employee | uses OutletMapView |
| Sale_Buyers_NonBuyers_Region | `Sale_Buyers_NonBuyers_Region` | FromDate, ToDate, GeoSuperID | GeographicalArea, OutletSale, GeoMapping, Employee | uses OutletMapView |
| Sale_Buyers_NonBuyers_Region_National_Routes | `Sale_Buyers_NonBuyers_Region_National_Routes` | FromDate, ToDate | OutletSale, OutletSaleDetail | uses OutletMapView |
| Sale_Buyers_NonBuyers_Region_Routes | `Sale_Buyers_NonBuyers_Region_Routes` | FromDate, ToDate, RegionID | OutletSale, OutletSaleDetail | uses OutletMapView |
| Sale_Buyers_NonBuyers_Routes | `Sale_Buyers_NonBuyers_Distribution_Routes` | FromDate, ToDate, DistributionID | OutletSale | uses OutletMapView |
| Sale_Buyers_NonBuyers_Routes_Detail | `Sale_Buyers_NonBuyers_Distribution_Routes_Detail` | FromDate, ToDate, RouteID, Type | Outlet, ChannelTypes, OutletSale | uses OutletMapView |
| Sale_Buyers_NonBuyers_Zone | `Sale_Buyers_NonBuyers_Zone` | FromDate, ToDate, GeoSuperID | GeographicalArea, OutletSale, GeoMapping, Employee | uses OutletMapView |
| Sale_Detail_Geo | `Sale_Detail_GeoTest` | FromDate, ToDate, GeoID, GeoType, SaleType, Noofoutlet | GeographicalArea, RouteMaster, OutletSale, RouteMapping, Products | test/old version? |
| Sale_Detail_GeoLocations | `Sale_Detail_GeoLocation` | FromDate, ToDate, GeoID, GeoType, SaleType, businessId | GeographicalArea, OutletSale, Products, products_BT, ProductVariant |  |
| Sale_Details_Outlet | `Sale_Detail_Outlet` | FromDate, ToDate, outletID | OutletSale, Outlet, OutletSaleDetail, OutletSaleScheme, Products |  |
| Sale_new_Buyers_NonBuyers_Area | `Sale_new_Buyers_NonBuyers_Area` | FromDate, ToDate, ZoneId, businessid | RouteMaster_BT, GeographicalArea, GeoMapping, Employee, Distribution | uses fn_Outlets, OutletMapView, outletSaleInfo |
| Sale_new_Buyers_NonBuyers_Distribution | `Sale_new_Buyers_NonBuyers_Distribution` | FromDate, ToDate, AreaId, businessid | RouteMaster_BT, GeographicalArea, DistributionMapping, Employee, Distribution | uses fn_Outlets, OutletMapView, outletSaleInfo |
| Sale_new_Buyers_NonBuyers_Region | `Sale_new_Buyers_NonBuyers_Region` | FromDate, ToDate, businessid | RouteMaster_BT, GeographicalArea, GeoMapping, Employee, Distribution | uses fn_Outlets, OutletMapView, outletSaleInfo |
| Sale_new_Buyers_NonBuyers_Region_Routes | `Sale_new_Buyers_NonBuyers_Region_Routes` | FromDate, ToDate, RegionId, businessid | RouteMaster_BT, OutletSale, OutletSaleDetail | uses OutletMapView |
| Sale_new_Buyers_NonBuyers_Region_Routes_Outlets | `Sale_new_Buyers_NonBuyers_Region_Routes_Outlets` | FromDate, ToDate, RegionId | OutletSale, OutletSaleDetail | uses OutletMapView |
| Sale_new_Buyers_NonBuyers_Region_Routes_Outlets_modify | `Sale_new_Buyers_NonBuyers_Region_Routes_Outlets_modify_test` | FromDate, ToDate, RegionId, businessId | RouteMaster_BT, OutletSale, OutletSaleDetail | test/old version?; uses OutletMapView |
| Sale_new_Buyers_NonBuyers_Region_Routes_To_Outlets | `Sale_new_Buyers_NonBuyers_Route_To_Outlets` | FromDate, ToDate, RouteId, businessid | RouteMaster_BT, OutletSale | uses fn_Outlets, OutletMapView |
| Sale_new_Buyers_NonBuyers_Routes | `Sale_new_Buyers_NonBuyers_Routes` | FromDate, ToDate, DistId, businessid | RouteMaster_BT, GeographicalArea, GeoMapping, Employee, Distribution | uses fn_Outlets, OutletMapView, outletSaleInfo |
| Sale_new_Buyers_NonBuyers_Zone | `Sale_new_Buyers_NonBuyers_Zone` | FromDate, ToDate, RegionId, businessid | GeographicalArea, RouteMaster_BT, GeoMapping, Employee, Distribution | uses fn_Outlets, OutletMapView, outletSaleInfo |
| Sale_Outlet_Variant_Wise | `Sale_Outlet_Variant_Wise` | DistributionId, RouteId, AreaID, ZoneID, RegionID, ProductTypeID, FromDate, ToDate, businessId, EmpId | OutletSale, OutletSaleDetail, Products, products_BT, ProductVariant | uses fn_Outlets, GeographicalAreaView |
| Sale_Secondary_Distributions_MTD | `Sale_Secondary_Distributions_MTD` | TargetMonth, RegionID, UnitId, ZoneID, AreaID, DistributionId, ProductCatID, businessId, EmpId | GeographicalArea, Employee, GeoMapping, OutletSale, Products |  |
| Sale_Secondary_Distributions_Sku_Wise | `Sale_Secondary_Distributions_SKU_Wise_v1` | FromDate, ToDate, RegionID, ZoneID, AreaID, DistID, businessId, EmpId | GeographicalArea, OutletSale, RouteMaster, Distribution, distribution_BT | uses fn_Outlets |
| Sale_Secondary_RouteWise_MTD | `Sale_Secondary_RouteWise_MTD` | TargetMonth, RegionID, UnitId, ZoneID, AreaID, DistributionId, RouteId, ProductCatID, businessId, EmpId | GeographicalArea, Employee, GeoMapping, OutletSale, RouteMaster |  |
| Sale_Summary_Areas | `Sale_Summary_Areas` | FromDate, ToDate, GeoSuperID, businessId | GeographicalArea, OutletSale, RouteMaster, Distribution, distribution_BT | uses fn_Outlets |
| Sale_Summary_Distributon | `Sale_Summary_Distribution` | businessId, FromDate, ToDate, GeoSuperID | GeographicalArea, OutletSale, RouteMaster, Distribution, DistributionMapping |  |
| Sale_Summary_Distributon_before | `Sale_Summary_Distribution` | businessId, FromDate, ToDate, GeoSuperID | GeographicalArea, OutletSale, RouteMaster, Distribution, DistributionMapping | test/old version? |
| Sale_Summary_Distributons | `Sale_Summary_Territories` | FromDate, ToDate, GeoSuperID, businessId | GeographicalArea, Distribution, distribution_BT, DistributionMapping, Employee |  |
| Sale_Summary_Outlets | `Sale_Summary_Outlets` | FromDate, ToDate, DistributionID, RouteId | Distribution, RouteMaster, Outlet, OutletSale, RouteMapping |  |
| Sale_Summary_Regions | `Sale_Summary_Regions` | FromDate, ToDate, GeoSuperID, businessId | GeographicalArea, Distribution, distribution_BT, OutletSale, RouteMaster | uses fn_Outlets |
| Sale_Summary_Routes | `Sale_Summary_Routes` | FromDate, ToDate, DistributionID, businessId | RouteMaster, OutletSale, OutletSaleDetail, RouteMapping, Distribution | uses fn_Outlets, GeographicalAreaView |
| Sale_Summary_Territories | `Sale_Summary_Territories` | FromDate, ToDate, GeoSuperID, businessId | GeographicalArea, Distribution, distribution_BT, DistributionMapping, Employee |  |
| Sale_Summary_Zones | `Sale_Summary_Zones` | FromDate, ToDate, GeoSuperID, businessId | GeographicalArea, Employee, OutletSale, RouteMaster, Distribution | uses fn_Outlets |
| Sale_SummaryAll | `Sale_SummaryAll_Regions` | Month, GeoSuperID | GeographicalArea, Distribution, OutletSale, OutletSaleDetail, OutletSaleScheme |  |
| Sale_SummaryAll_Areas | `Sale_SummaryAll_Areas` | Month, GeoSuperID | GeographicalArea, Distribution, OutletSale, OutletSaleDetail, OutletSaleScheme |  |
| Sale_SummaryAll_Territories | `Sale_SummaryAll_Territories` | Month, GeoSuperID | GeographicalArea, Distribution, OutletSale, OutletSaleDetail, OutletSaleScheme |  |
| Sale_SummaryAll_Zones | `Sale_SummaryAll_Zones` | Month, GeoSuperID | GeographicalArea, Distribution, OutletSale, OutletSaleDetail, OutletSaleScheme |  |
| SaleHistoryOnspotDetails | `SaleHistoryOnspotDetails` | Date, RegionID, ZoneID, AreaID, DistID, RouteID | OutletSale, OutletSaleDetail, Distribution, LoginUser, UserGroups | uses GeographicalAreaView |
| saleHistoryReport | `getHistorySaleReport` | startDate, endDate, businessId | ProductTypes, ProductFlavors, RouteMapping, OutletSale, OutletSaleDetail | uses GeographicalAreaView |
| SalemanwiseSale | `salesmanWiseSaleReport` | FromDate, ToDate, RegionId, ZoneId, AreaId, DistId, EmployeeId | GeographicalArea, RouteMaster, Distribution, RouteSchedule, RouteSchedule_Deliverman |  |
| SalesSummarybyOutlet | `sp_SalesSummarybyOutlet` | regionId, zoneId, areaId, distributionId, routeId, startDate, endDate, businessId | outlet_BT, RouteMaster_BT, ChannelTypes, CensesMasterChannel, Asset | uses fn_Outlets, OutletMapView |
| salesteamkpiReport | `salesteamkpiReport` | FromDate, toDate, RegionId, ZoneId, AreaId, DistributionId, businessId, EmpId | GeographicalArea, RouteMapping, RouteMaster, RouteMaster_BT, Distribution | dynamic SQL; uses fn_Outlets |
| salesteamkpiReport_sale | `salesteamkpiReport_Sale` | FromDate, toDate, RegionId, ZoneId, AreaId, DistributionId, businessId, EmpId, routeId | GeographicalArea, RouteMapping, RouteMaster, RouteMaster_BT, Distribution | dynamic SQL; uses fn_Outlets |
| Secondary_Sale_Areas | `Secondary_Sale_Areas` | FromDate, ToDate, GeoSuperID, businessId, EmpId | GeographicalArea, Employee, OutletSale, OutletSaleDetail, CallPlanning | dynamic SQL; uses fn_Outlets, OutletMapView |
| Secondary_Sale_Detail | `spGetDynamicsaleReport_summary` | FromDate, ToDate, RegionID, ZoneID, AreaID, DistID, Routeid, OutletId, businessid, EmpId, PageNumber, PageSize | SaleSummaryRpt |  |
| Secondary_Sale_Detail_paging | `spGetDynamicsaleReport_summary` | FromDate, ToDate, RegionID, ZoneID, AreaID, DistID, Routeid, OutletId, businessid, EmpId, PageNumber, PageSize | SaleSummaryRpt |  |
| Secondary_Sale_Distribution_form | `Secondary_Sale_Distribution` | FromDate, ToDate, GeoSuperID, businessId, EmpId | GeographicalArea, Employee, OutletSale, OutletSaleDetail, CallPlanning | dynamic SQL; uses fn_Outlets, OutletMapView |
| Secondary_Sale_Distributons | `Secondary_Sale_Territories` | FromDate, ToDate, GeoSuperID, businessId, EmpId | GeographicalArea, Employee, OutletSale, OutletSaleDetail, CallPlanning | dynamic SQL; uses fn_Outlets, OutletMapView |
| Secondary_Sale_Outlets | `Secondary_Sale_Outlets` | FromDate, ToDate, DistributionID, RouteId, businessId, EmpId | Distribution, RouteMaster, distribution_BT, RouteMaster_BT, RouteMapping | uses fn_Outlets |
| Secondary_Sale_Regions | `Secondary_Sale_Regions` | FromDate, ToDate, GeoSuperID, businessId, EmpId | GeographicalArea, Employee, OutletSale, OutletSaleDetail, CallPlanning | dynamic SQL; uses fn_Outlets, OutletMapView |
| Secondary_Sale_Routes | `Secondary_Sale_Routes` | FromDate, ToDate, DistributionID, businessId, EmpId | OutletSale, OutletSaleDetail, RouteMaster, RouteMaster_BT, Distribution | uses GeographicalAreaView |
| Secondary_Sale_Zones | `Secondary_Sale_Zones` | FromDate, ToDate, GeoSuperID, businessId, EmpId | GeographicalArea, Employee, OutletSale, OutletSaleDetail, CallPlanning | dynamic SQL; uses fn_Outlets, OutletMapView |
| sp_NationalComplaint | `spNationalComplaint_V1` | FromDate, ToDate, CategoryID, SubCategoryId, CPhoneNo, Region, Zone, Area, Territory, DistributionId, RouteId, OutletId, Status, ComplaintType | GeographicalArea, LoginUser, Employee, CRM_ComplaintResponse, CRM_Ticket |  |
| sp_NationalComplaint_old | `spNationalComplaint_V1` | FromDate, ToDate, CategoryID, SubCategoryId, CPhoneNo, Region, Zone, Area, Territory, DistributionId, RouteId, OutletId, Status, ComplaintType | GeographicalArea, LoginUser, Employee, CRM_ComplaintResponse, CRM_Ticket | test/old version? |
| Wholesale_Retailsale | `WholeSale_Retailsale` | FromDate, ToDate, RegionID, ZoneID, AreaID, DistID, businessId | RouteMaster_BT, GeographicalArea, RouteMaster, Distribution, distribution_BT | uses fn_Outlets, OutletMapView |
| WholeSaleOutletSaleDetail | `sp_getWholeSale_saleDetail` | startDate, endDate | Distribution, OutletSale, OutletSaleDetail |  |
| YearSale_Detail_Report | `year_saleData` | DistributionId, AreaID, ZoneID, RegionID, FromDate, ToDate | OutletSale, OutletSaleDetail, RouteMapping, RouteMaster, Distribution | uses GeographicalAreaView |

## Outlets, census and geography (71)

| Report | Procedure | Parameters | Main tables | Notes |
|---|---|---|---|---|
| AreaWiseOverlapGeoDetail | `OverlapGeoDetail` | geoType, geoOverlapList | GeographicalArea, Distribution, RouteMaster |  |
| CallPlanning_AllOutletWise | `CallPlanning_OutletWise_detail` | EmpId, regionid, businessId | CallPlanning, RouteMapping, RouteMaster, Distribution, VpoSegment | uses fn_Outlets, GeographicalAreaView |
| CallPlanning_Outlets | `CallPlanning_Outlets` | EmpId, RouteId, businessId | CallPlanning, RouteMapping, RouteMaster, Distribution | uses fn_Outlets, GeographicalAreaView |
| CallPlanning_Routes_Outlet_Details | `CallPlanning_Routes_outlet_detail` | EmpId, regionid, businessId | CallPlanning, RouteMapping, RouteMaster, Distribution | uses fn_Outlets, GeographicalAreaView |
| Census_Summary_Area | `Get_Census_Summary_Area` | GeoId | GeographicalArea, Employee, Outlet, OutletTagToDistribution, Distribution |  |
| Census_Summary_Region | `Get_Census_Summary_Region` | RID | GeographicalArea, Employee, Outlet, OutletTagToDistribution, Distribution |  |
| Census_Summary_Zone | `Get_Census_Summary_Zone` | GeoId | GeographicalArea, Employee, Outlet, OutletTagToDistribution, Distribution |  |
| Census_Validation_Detail | `Census_Validation_Rpt` | FromDate, ToDate, RegionID, ZoneID, AreaID | LoginUser, Employee, Outlet_Census_SSO, GeoLocationType, RouteMaster |  |
| CensusSummary_Areas | `CensusSummary_Areas` | FromDate, ToDate, ZoneID, AreaID | Outlet_Census_SSO |  |
| CensusSummary_Regions | `CensusSummary_AllRegions` | FromDate, ToDate | Outlet_Census_SSO |  |
| CensusSummary_Zones | `CensusSummary_Zones` | FromDate, ToDate, RegionID | Outlet_Census_SSO |  |
| DistributionWiseOverlapGeoDetail | `OverlapGeoDetail` | geoType, geoOverlapList | GeographicalArea, Distribution, RouteMaster |  |
| Gdukan | `sp_Gdukan` | FromDate, ToDate, RegionId | GeographicalArea, Distribution, OrderMaster, CustomerLogAndroids, RouteMapping |  |
| Geographical_Area_Employee_Mapping | `Geographical_Area_Employee_Mapping` | RegionID, UnitId, ZoneID, AreaID, DistID, businessId, EmpId | Employee, GeographicalArea, employee_BT, DistributionWarehouse, DistributionVehicle | uses fn_Outlets, OutletMapView |
| Geographical_Areas | `Geographical_Areas` |  | GeographicalArea |  |
| GetCensesAnswers | `spGetCensesAnswers` | FromDate, ToDate, RegionId, ZoneId, AreaId, DistributionId | GeographicalArea, Distribution, RouteMaster, RouteMapping, Outlet |  |
| GetCensesOutletWise | `spGetCensesOutletReport` | FromDate, ToDate, RegionId, ZoneId, AreaId, DistributionId, TotalSurveys, RejectedSurveys, VerifiedSurveys | GeographicalArea, LoginUser, Employee, Distribution, RouteMaster |  |
| GetCensusQuestions | `GetCensusQuestions` | fromDate, toDate, regionId, zoneId, areaId, distributionId | GeographicalArea, CensesAnswerOption, census_question_options, Distribution, RouteMaster |  |
| getOutletRequestStatus | `sp_getOutletRequestStatus` | phoneNo, OutletId | Employee, outlets_request, outletStatusCode, RouteMaster, Distribution | uses GeographicalAreaView |
| List_Census | `Get_Census_Report` | FromDate, ToDate, RID, ZID, AID, DID, RTID, OTStatus | Outlet_Buffer, GeographicalArea, LoginUser, Employee, Outlet | dynamic SQL |
| List_Census1 | `Get_Census_Report` | FromDate, ToDate, RID, ZID, AID, DID, RTID, OTStatus | Outlet_Buffer, GeographicalArea, LoginUser, Employee, Outlet | dynamic SQL |
| List_Census_Verification | `Get_CensusVerification_Report` | FromDate, ToDate, RID, ZID, AID, DID, RTID, OTStatus | GeographicalArea, LoginUser, Employee, Outlet, OutletTagToDistribution | dynamic SQL |
| List_DistributionRouteOutlets | `List_DistributionRouteOutlets` | RegionId | GeographicalArea, Distribution, Employee, RouteMaster, RouteMapping |  |
| List_DistributionRouteOutlets_A | `List_DistributionRouteOutlets_A` | AreaId | GeographicalArea, Distribution, Employee, Outlet, GeoMapping | uses OutletMapView |
| List_DistributionRouteOutlets_Detail | `List_DistributionRouteOutlets_Detail_modify` | DistributionID, OutletMapping | GeographicalArea, Outlet, RouteMapping, Distribution, outlet_BT | test/old version? |
| List_DistributionRouteOutlets_Summary | `List_DistributionRouteOutlets_Summary` | DistributionID, businessId | GeographicalArea, RouteMaster, RouteMaster_BT, RouteMapping, Distribution | uses fn_Outlets |
| List_DistributionRouteOutlets_Z | `List_DistributionRouteOutlets_Z` | ZoneId | GeographicalArea, Distribution, Employee, Outlet, GeoMapping | uses OutletMapView |
| List_DistributionRouteOutletsdetailsWithAllFilters | `List_DistributionRouteOutletsDetailsWithAllFilter` | RegionId, ZoneId, AreaId, DistId, businessId | GeographicalArea, Distribution, distribution_BT, ChannelTypes, CensesMasterChannel | uses fn_Outlets |
| List_DistributionRouteOutletsWithAllFilters | `List_DistributionRouteOutletsWithAllFilter` | RegionId, ZoneId, AreaId, DistId, businessId | GeographicalArea, Distribution, distribution_BT, RouteMapping, RouteMaster | uses fn_Outlets |
| List_DistributionRouteOutletsWithAllFilters (3) | `List_DistributionRouteOutletsWithAllFilter` | RegionId, ZoneId, AreaId, DistId, businessId | GeographicalArea, Distribution, distribution_BT, RouteMapping, RouteMaster | test/old version?; uses fn_Outlets |
| List_Geographical_Area_Employee_Mapping | `Geographical_Area_Employee_Mapping` | RegionID, UnitId, ZoneID, AreaID, DistID, businessId, EmpId | Employee, GeographicalArea, employee_BT, DistributionWarehouse, DistributionVehicle | uses fn_Outlets, OutletMapView |
| List_RetailerAgreement | `List_RetailerAgreement` | FromDate, ToDate, RegionID, ZoneID, AreaID, DistributionID, RouteID | Outlet, OutletAgreements, OutletAgreementTypes, ChannelTypes | uses OutletMapView |
| List_RouteMappedOutlets | `List_RouteMappedOutlets` | RouteID, businessId | RouteMaster, RouteMaster_BT, RouteMapping, Distribution, distribution_BT | uses fn_Outlets |
| LPOC | `GetLPOCReport` | RegionID, ZoneID, AreaID, DistID | Outlet, Asset, AssetPhysicalStatuses, AssetType, Asset_history | uses OutletMapView |
| MarketSurveyOutlets | `MarketSurveyOutlets_new` | FromDate, ToDate, RegionId, ZoneId, AreaId, DistributionId, RouteId, businessId, EmpId | Survey_Outlets, LoginUser, Employee, Designations, RouteMaster | uses GeographicalAreaView |
| OutletOudsideBoundary | `get_outletOutsideBoundary` |  | outletOutsideBoundary | uses OutletMapView |
| outletOutsideBoundariesArea | `getOutletOutsideBoundariesArea` | GeoId | GeographicalArea, outletOutsideBoundary |  |
| outletOutsideBoundariesDetail | `getOutletOutsideBoundariesDetail` | GeoId, Type | GeographicalArea, outletOutsideBoundary, Outlet, RouteMapping, RouteMaster |  |
| outletOutsideBoundariesDistribution | `getOutletOutsideBoundariesDistribution` | GeoId | outletOutsideBoundary, RouteMaster, Distribution, GeographicalArea |  |
| outletOutsideBoundariesRegion | `getOutletOutsideBoundariesRegion` | GeoId | outletOutsideBoundary, GeographicalArea |  |
| outletOutsideBoundariesRoute | `getOutletOutsideBoundariesRoute` | GeoId | outletOutsideBoundary, RouteMaster, Distribution, GeographicalArea |  |
| outletOutsideBoundariesZone | `getOutletOutsideBoundariesZone` | GeoId | GeographicalArea, outletOutsideBoundary |  |
| OutletRequests_allarea | `rpt_getOutletRequestArea` | startDate, endDate, GeoSuperID, businessId | GeographicalArea, outlets_request, Distribution, distribution_BT, Ret_outlets |  |
| OutletRequests_allDistribution | `rpt_getOutletRequestdistribution` | startDate, endDate, GeoSuperID, businessId | GeographicalArea, outlets_request, Distribution, distribution_BT, Ret_outlets |  |
| OutletRequests_allRegion | `rpt_getOutletRequestRegion` | startDate, endDate, GeoSuperID, businessId | GeographicalArea, outlets_request, Distribution, distribution_BT, Ret_outlets |  |
| OutletRequests_allZone | `rpt_getOutletRequestZone` | startDate, endDate, GeoSuperID, businessId | GeographicalArea, outlets_request, Distribution, distribution_BT, Ret_outlets |  |
| OutletRequests_EditRequests | `rpt_getEditOutletRequestRouteWise` | startDate, endDate, GeoSuperID, status, businessId | GeographicalArea, Employee, LoginUser, Designations, ChannelTypes | uses fn_Outlets |
| OutletRequests_EditRequestsArea | `rpt_getEditOutletRequestAreaWise` | startDate, endDate, GeoSuperID, status, businessId | GeographicalArea, Employee, LoginUser, Designations, ChannelTypes | uses fn_Outlets |
| OutletRequests_EditRequestsRegion | `rpt_getEditOutletRequestRegionWise` | startDate, endDate, GeoSuperID, businessId | GeographicalArea, Employee, LoginUser, Designations, ChannelTypes | uses fn_Outlets |
| OutletRequests_EditRequestsZone | `rpt_getEditOutletRequestZoneWise` | startDate, endDate, GeoSuperID, status, businessId | GeographicalArea, Employee, LoginUser, Designations, ChannelTypes | uses fn_Outlets |
| OutletRequests_NewRequests | `rpt_getNewOutletRequestRouteWise` | startDate, endDate, GeoSuperID, businessId | GeographicalArea, Employee, LoginUser, Designations, Distribution | uses fn_Outlets |
| OutletRequests_NewRequestsArea | `rpt_getNewOutletRequestAreaWise` | startDate, endDate, GeoSuperID, businessId | GeographicalArea, Employee, LoginUser, Designations, Distribution | uses fn_Outlets |
| OutletRequests_NewRequestsRegion | `rpt_getNewOutletRequestRegionWise` | startDate, endDate, GeoSuperID, status, businessId | GeographicalArea, Employee, LoginUser, Designations, Distribution | uses fn_Outlets |
| OutletRequests_NewRequestsZone | `rpt_getNewOutletRequestZoneWise` | startDate, endDate, GeoSuperID, businessId | GeographicalArea, Employee, LoginUser, Designations, Distribution | uses fn_Outlets |
| OutletRequests_RejectRequestsRegion | `rpt_getRejectOutletRequestRegionWise` | startDate, endDate, GeoSuperID, type, businessId | GeographicalArea, LoginUser, Employee, Designations, ChannelTypes | uses fn_Outlets |
| OutletSurvey | `OutletSurveyReport` | Fromdate, ToDate, RegionID, ZoneID, AreaID | GeographicalArea, outletSurvery, Distribution, Outlet, LoginUser |  |
| outletTransferHistory | `spChangeDistribution` | FromDate, ToDate, RegionId, ZoneId, AreaId, DistributionId | OrderDetail, Distribution, RouteMaster, orderMapShifting_History, OrderMaster | uses GeographicalAreaView |
| Prd_outlets | `getproductiveOutlet` | routeid, startdate | OrderMaster, Outlet, RouteMaster, Distribution |  |
| RegionWiseOverlapGeoDetail | `OverlapGeoDetail` | geoType, geoOverlapList | GeographicalArea, Distribution, RouteMaster |  |
| Retailer_Feedback | `Retailer_feedback` |  | ret_feedback, Outlet, RouteMapping, RouteMaster, Distribution | uses GeographicalAreaView |
| Retailer_OutletRejectRequest_Detail | `rpt_getRetailerRejectOutletStatus` | startDate, endDate, GeoSuperID, type | GeographicalArea, Outlet, RouteMapping, RouteMaster, Distribution |  |
| Retailer_OutletRequest_Detail | `rpt_getRetailerOutletStatus_modify` | startDate, endDate, GeoSuperID, status | GeographicalArea, Employee, GeoMappingHO, Ret_outlets, Outlet | test/old version? |
| RetailerDeviceTrackingReport | `RetailerDeviceTrackingReport` | FromDate, ToDate | GeographicalArea, CustomerLogAndroids, RouteMapping, RouteMaster, Distribution |  |
| RetailerDeviceTrackingReportOutletDetail | `RetailerDeviceTrackingReportOutletDetail` | deviceId, FromDate, ToDate | CustomerLogAndroids | uses OutletMapView |
| RetailerDeviceUiqueLoginReport | `RetailerDeviceUiqueLoginReport` | FromDate, ToDate | GeographicalArea, CustomerLogAndroids, RouteMapping, RouteMaster, Distribution |  |
| RouteWiseOverlapGeoDetail | `OverlapGeoDetail` | geoType, geoOverlapList | GeographicalArea, Distribution, RouteMaster |  |
| ShowOutletCensesAnswerDetails | `spGetCensesTestDetailByOutletId` | MID | CensesMasterAnswer, CensesAnswerOption, census_question_options, CensesAnswer, Outlet | test/old version? |
| spCensesOverviewReport | `spCensesOverviewReport` |  | GeographicalArea, Distribution, RouteMaster, CensesMasterAnswer, geoMappingSSO |  |
| SuppressedOutletReport | `getSuppressedOutlets` | RegionId, ZoneId, AreaId, DistId, RouteId | Distribution, RouteMaster, RouteMapping, Outlet | uses GeographicalAreaView |
| zeeshan | `GetLPOCReport` | RegionID, ZoneID, AreaID, DistID | Outlet, Asset, AssetPhysicalStatuses, AssetType, Asset_history | uses OutletMapView |
| ZoneWiseOverlapGeoDetail | `OverlapGeoDetail` | geoType, geoOverlapList | GeographicalArea, Distribution, RouteMaster |  |

## Field force and attendance (32)

| Report | Procedure | Parameters | Main tables | Notes |
|---|---|---|---|---|
| Application_usability_Report | `sp_matomoSummary` | startdate, RegionID, ZoneID, AreaID, DistributionId, DesignationID | matomo_Userdetail, matomo_actions |  |
| Application_usability_UserAction_Report | `sp_sp_matomoActionDetail` | loginId, startDate, configdevicemodel | matomo_actions, matomo_Userdetail |  |
| Attendance_details | `Attendance_details` | RegionId, ZoneId, AreaId, FromDate, ToDate | GeographicalArea, Employee_Attendance, Employee, Designations, RouteMaster | uses GeographicalAreaView |
| Attendance_Summary | `Attendance_Summary_new` | RegionId, FromDate, ToDate | GeographicalArea, Employee, Designations, Employee_Attendance, Distribution |  |
| CallPlanning_AllRegions | `CallPlanning_AllRegion` | EmpId, businessId | CallPlanning, RouteMapping, RouteMaster, Distribution, RouteMaster_BT | uses fn_Outlets, GeographicalAreaView |
| CallPlanning_Area | `CallPlanning_Area` | EmpId, AreaId, businessId | CallPlanning, RouteMapping, RouteMaster, Distribution | uses fn_Outlets, GeographicalAreaView |
| CallPlanning_Distribution | `CallPlanning_Distribution` | EmpId, DistributionId, businessId | CallPlanning, RouteMapping, RouteMaster, Distribution | uses fn_Outlets, GeographicalAreaView |
| CallPlanning_Routes | `CallPlanning_Routes` | EmpId, DistId, businessId | CallPlanning, RouteMapping, RouteMaster, RouteMaster_BT, Distribution | uses fn_Outlets, GeographicalAreaView |
| CallPlanning_Routes_Details | `CallPlanning_Routes_detail_Demo` | EmpId, regionid, businessId | CallPlanning, RouteMapping, RouteMaster, Distribution | test/old version?; uses fn_Outlets, GeographicalAreaView |
| CallPlanning_Zone | `CallPlanning_Zone` | EmpId, ZoneId, businessId | CallPlanning, RouteMapping, RouteMaster, Distribution | uses fn_Outlets, GeographicalAreaView |
| Daily_Attendance | `Daily_Attendance_Report` | GeoId, AttendanceDate, UnitId | GeographicalArea, Employee, Distribution, Designations, Employee_Attendance |  |
| Distribution_Kpis | `Distribution_Kpis_Region` | FromDate, ToDate, RegionID, ZoneID, AreaID, DistID | GeographicalArea, OutletSale, OutletSaleDetail, Outlet, Distribution |  |
| driverDeliveryCountDetailReport | `driverDeliveryCountDetailReport` | FromDate, DriverId, businesstypeId | OutletSaleDetail, OutletSale, LoginUser, Employee, Outlet |  |
| driverDeliveryCountReport | `driverDeliveryCountReport` | FromDate, ToDate, businesstypeId | OutletSale, LoginUser, Employee |  |
| HRKPIsGSSM | `sp_HRKPIsTCMWise` | fromDate, todate, businessId, UnitId, regionid, zoneId, areaId, distributionId, routeId, tse, psr | GeographicalArea, Distribution, RouteMaster, IncentiveCriteria, EmployeeAreaMapping | dynamic SQL |
| InductionDetailReport | `sp_InductionDetailReport` | regionId, zoneId, areaId, distributionId, routeId, businessId, startDate | OutletSale, OutletSaleDetail, Products, outlet_BT, RouteMaster_BT | uses fn_Outlets, OutletMapView |
| ItineraryDetailReport | `ItineraryDetailReport` | FromDate, ToDate, DesignationID, businessId, empid | Employee, LoginUser, GeoMapping, ItineraryHeader, Designations |  |
| ItinerarySummaryReport | `ItinerarySummaryReport` | FromDate, ToDate, DesignationID, businessId, empid | GeographicalArea, Employee, LoginUser, marketSurvey_forAllRoles, GeoMapping |  |
| kpissalesman_summary | `summary_kpissalesman_Route` | Fromdate, ToDate, RegionID, ZoneID, AreaID, DistID, businessId | kpis_summary_salesman, LoginUser, Employee, RouteSchedule, RouteSchedule_Deliverman |  |
| kpissalesman_summary_all | `summary_kpissalesman_all` | businessId | kpis_summary_salesman, LoginUser, Employee, RouteSchedule, RouteSchedule_Deliverman |  |
| kpissalesman_summary_Area | `summary_kpissalesman_distribution` | businessId | kpis_summary_salesman, LoginUser, Employee, RouteSchedule, RouteSchedule_Deliverman |  |
| kpissalesman_summary_Region | `summary_kpissalesman_region` | businessId | kpis_summary_salesman, LoginUser, Employee, RouteSchedule, RouteSchedule_Deliverman |  |
| kpissalesman_summary_Zone | `summary_kpissalesman_area` | businessId | kpis_summary_salesman, LoginUser, Employee, RouteSchedule, RouteSchedule_Deliverman |  |
| List_Distribution_Logins | `List_Login_Distribution` |  | LoginUser, Employee, Distribution, Designations, UserGroups |  |
| List_TabsVersion | `List_TabsVersion` | RegionId | LoginLogAndroid, System_Parameters, LoginUser, Employee, Designations | uses GeographicalAreaView |
| MerchandiserCompetitionAnalysisReport | `MerchandiserCompetitionAnalysisReport` | FromDate, ToDate, RegionId, ZoneId, AreaId, DistributionId, RouteId, OutletId, businessId, EmpId | GeographicalArea, Distribution, RouteMaster, RouteMaster_BT, RouteMapping | uses fn_Outlets |
| MerchandiserReportforSQA | `MerchandiserReportforSQA` | FromDate, ToDate, RegionId, ZoneId, AreaId, DistributionId, RouteId, OutletId, businessId, EmpId | GeographicalArea, Distribution, RouteMaster, RouteMaster_BT, RouteMapping | uses fn_Outlets |
| MerchandiserVisitReport | `MerchandiserVisitReport` | FromDate, ToDate, RegionId, ZoneId, AreaId, DistributionId, RouteId, OutletId, businessId, EmpId | GeographicalArea, Distribution, RouteMaster, RouteMaster_BT, RouteMapping | uses fn_Outlets |
| Montly_Attendance | `Monthly_Attendance_Report` | GeoId, Date, UnitId | GeographicalArea, Employee, Designations, Distribution, RouteMaster |  |
| reportTrackRecord | `reporttrackCheck` | fromDate, toDate, UsedReportStatus | MainMenu |  |
| SalesmanComissionReport | `get_SalesmanComission` | EmpId, Fromdate, Todate | Distribution, RouteMaster, RouteSchedule, RouteSchedule_Deliverman, LoginUser |  |
| spGetLowConfidenceAttendance | `spGetLowConfidenceAttendance` | StartDate, endDate | Employee_Attendance_Buffer, LoginUser, Employee |  |

## Surveys, audits and complaints (17)

| Report | Procedure | Parameters | Main tables | Notes |
|---|---|---|---|---|
| assetScanning | `sp_assetScanningRpt` | startDate, endDate, regionId, zoneId, areaId, distributionId, routeId | GeographicalArea, Asset, Outlet, assetScaning, RouteMapping |  |
| AuditorSurveyReport | `AuditorSurvey_Report` | fromDate, toDate, areas, zones, regions, distId, routeId | GeographicalArea, Distribution, Outlet, outletSurvery, Designations |  |
| AuditRep2 | `SP_REP_AuditReport2` | EmployeeId, FromDate, TODate | GeographicalArea, Questionnaire_Result, Employee, QuestionnaireDetail, QuestionnaireDetailOptions |  |
| AuditRep2RegionWise | `SP_REP_AuditReport2_RegionWise_V2` | RegionId, ZoneId, AreaId, FromDate, TODate, DesignationId | Employee, Questionnaire_Result, LoginUser, Distribution, GeoMapping | uses GeographicalAreaView |
| AuditRepnew | `SP_REP_AuditReport` | EmployeeId, FromDate, TODate | GeographicalArea, Questionnaire_Result, Employee, QuestionnaireDetail, QuestionnaireDetailOptions |  |
| AuditReport_Distribution | `SP_REP_AuditReport_DistributorWise` | RegionId, ZoneId, AreaId, DistId, FromDate, TODate | Questionnaire_Result, QuestionnaireDetail, QuestionnaireDetailOptions, QuestionnaireSubDetail, QuestionnaireSubDetailOptions | uses GeographicalAreaView |
| AuditRepRegionWise | `SP_REP_AuditReport_RegionWise_V2` | RegionId, ZoneId, AreaId, FromDate, TODate, DesignationId | Employee, Questionnaire_Result, LoginUser, Distribution, GeoMapping | uses GeographicalAreaView |
| Distribution_Question_wise_Summary | `DistributionQuestionWiseSummary` | regionId, zoneId, areaId, startDate, endDate, distId | dist_Satisfy_header, dist_Satisfy_detail |  |
| Distribution_wise_Summary | `distributionSurveyReport` | startDate, endDate, geoId | dist_Satisfy_header, dist_Satisfy_detail |  |
| DistributionInfrastructureDetails | `DistributionInfrastructureDetails` | RegionId, ZoneId, AreaId, DistributionId, CreationDate, businessId, EmpId, UnitId | Employee, GeographicalArea, RouteMaster_BT, distribution_BT, EmployeeAreaMapping | uses fn_Outlets |
| InfrastructureSurveyReport | `Infrastructure_survey` | FromDate, ToDate, RegionId, ZoneId, AreaId, DistId | GeographicalArea, InfrastructureSurvey, InfrastructureSurveyDetail, LoginUser, Employee |  |
| MarketSurveyDetails | `MarketSurveydetail` | FromDate, ToDate, RegionId, ZoneId, AreaId, DistributionId, RouteId | marketSurveryRSM, LoginUser, Employee, Designations, Outlet |  |
| MarketSurveyDetails_new | `MarketSurveydetail_new` | FromDate, ToDate, RegionId, ZoneId, AreaId, DistributionId, RouteId, businessId, EmpId | marketSurvey_forAllRoles, marketSurveydetail_forAllRoles, LoginUser, Employee, Designations | uses fn_Outlets, GeographicalAreaView |
| MarketSurveySSO | `SSOmarketSurveyReport` | Fromdate, ToDate, RegionID, ZoneID, AreaID | GeographicalArea, marketSurverySSO, Distribution, Outlet, LoginUser |  |
| MarketSurveySSODetails_new | `MarketSurveySSOdetail_new` | FromDate, ToDate, RegionId, ZoneId, AreaId, DistributionId, RouteId, businessId, EmpId | PackWiseAvailability, RepresentativeVisit, LoginUser, Employee, Designations | uses fn_Outlets, GeographicalAreaView |
| MarketSurveysummaryRpt | `MarketSurveysummaryRpt` | FromDate, ToDate, RegionId, ZoneId, AreaId, DistributionId, RouteId, businessId, EmpId | RouteMapping, marketSurvey_forAllRoles, LoginUser, Employee, Designations |  |
| sp_DistAssessment | `sp_DistAssessment` | FromDate, ToDate | DistributionAssessment |  |

## Other (16)

| Report | Procedure | Parameters | Main tables | Notes |
|---|---|---|---|---|
| availabilityvariants | `sp_variantWiseAvailability` | startDate, endDate, businessId | GeographicalArea_BT, OutletSale, OutletSaleDetail, Products, ProductVariant | uses fn_Outlets, OutletMapView |
| CRM_SPOB | `CRM_SPOB` | userid, startdate, enddate | CRM_Master, CRM_OB, Products, Distribution, ProductVariant | uses GeographicalAreaView |
| CRM_SPPA | `CRM_SPPA` | userid, startdate, enddate | CRM_Master, CRM_PA, Outlet, Distribution, ProductVariant | uses GeographicalAreaView |
| CRM_SPSSOT | `CRM_SPSSOT` | ZoneId, startdate, enddate | Distribution, LoginUser, RouteMaster, Employee, GeoMapping | uses GeographicalAreaView |
| CRM_SPSSV | `CRM_SPSSV` | userid, startdate, enddate | CRM_Master, CRM_SSV, Distribution, Products, Outlet | uses GeographicalAreaView |
| DamgeReturnDetailReport | `sp_getReturnDetail` | regionId, zoneId, areaId, distributionId, routeId, status, startDate, endDate, businessId | Employee, LoginUser, return_reasons, saleReturn, OutletSale | uses fn_Outlets, GeographicalAreaView |
| Distribution_Area_wise_Summary | `DistributionAreaWiseSummary` | geoId, startDate, endDate | GeographicalArea, dist_Satisfy_header, dist_Satisfy_detail |  |
| Distribution_Region_wise_Summary | `DistributionRegionWiseSummary` | geoId, startDate, endDate | GeographicalArea, dist_Satisfy_header, dist_Satisfy_detail |  |
| Distribution_Territory_wise_Summary | `DistributionTerritoryWiseSummary` | geoId, startDate, endDate | Distribution, GeographicalArea, dist_Satisfy_header, dist_Satisfy_detail |  |
| Distribution_Zone_wise_Summary | `DistributionZoneWiseSummary` | geoId, startDate, endDate | GeographicalArea, dist_Satisfy_header, dist_Satisfy_detail |  |
| DistributionDetailRpt | `getdistributionDetail` | RegionId, UnitId, status | Distribution, GeographicalArea, distribution_BT, PriceTemplateMain |  |
| ProdAvailVariantAndFlavorWise | `sp_variantWiseFlavorWiseAvailability` | startDate, endDate, productVarientIds, productFlavorIds, businessId | OutletSale, OutletSaleDetail, Products, ProductVariant, ProductTypes | uses fn_Outlets, OutletMapView |
| returnProductsDetail | `sp_getReturnRequestDetailForRecommendation` | returnId | return_reasons, Employee, saleReturn, OutletSale, Outlet |  |
| sendWhatsApp | `sp_whatsApp` | FromDate, ToDate, RegionId, ZoneId, AreaId, DistributionId | sendWtzApp, LoginUser, Employee | uses OutletMapView |
| VacantPositionsReport | `currentVacantPositionsReport` | RegionId, ZoneId, AreaId, DistributionId, businessId | GeographicalArea, Employee, GeoMapping, Distribution, distribution_BT |  |
| VariantAvailability | `VariantAvailability` | FromDate, ToDate, RegionId, ZoneId, AreaId, DistributionId, RouteId, ProductCategory, ProductVariant | GeographicalArea, RouteMapping, Distribution, RouteMaster, OutletSale |  |
