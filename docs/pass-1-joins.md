# Pass 1 – How tables connect

113 connections used by 3 or more production reports. Each row reads: *a row in the first table belongs to a row in the second table*, matched on these columns.

Check: does the connection make business sense? Is a well-known connection missing?

| # | From | To | Matched on | Reports | Example reports |
|---|---|---|---|---|---|
| 1 | Distribution | GeographicalArea | TerritoryID = GeoId | 164 | Attendance_Summary_new, AuditorSurvey_Report, CRM_SPSSOT |
| 2 | OutletSaleDetail | OutletSale | OutletSaleId | 121 | DealsReportByDealsType, DealsReportByDealsTypeDetail, DealsWiseReportPriceOffDetail |
| 3 | RouteMaster | Distribution | DistributionId | 119 | Attendance_Summary_new, Attendance_details, CallPlanning_AllRegion |
| 4 | LoginUser | Employee | EmployeeId | 100 | Attendance_details, AuditorSurvey_Report, CRM_SPSSOT |
| 5 | distribution_BT | Distribution | distributionId | 78 | CallPlanning_Routes, DistributionInfrastructureDetails, Distributions_SKUWise_TargetVsAchievement |
| 6 | RouteMapping | RouteMaster | RouteId | 75 | CallPlanning_AllRegion, CallPlanning_Area, CallPlanning_Distribution |
| 7 | RouteMaster_BT | RouteMaster | routeId | 61 | CallPlanning_AllRegion, CallPlanning_Routes, DistributionInfrastructureDetails |
| 8 | GeoMapping | Employee | EmployeeId | 58 | CRM_SPSSOT, Daily_Attendance_Report, Geographical_Area_Employee_Mapping |
| 9 | Products | ProductTypes | ProductTypeID | 44 | CRM_SPOB, DistributionOrderPlanningForMytesting, Distributions_SKUWise_PrimaryTargetVsAchievementReal |
| 10 | Products | ProductVariant | VariantID | 41 | CRM_SPOB, DistributionOrderPlanningForMytesting, Distributions_SKUWise_PrimaryTargetVsAchievementReal |
| 11 | Products | ProductFlavors | FlavourID | 38 | CRM_SPOB, DistributionOrderPlanningForMytesting, Distributions_SKUWise_PrimaryTargetVsAchievementReal |
| 12 | Employee | Designations | DesignationID | 37 | Attendance_Summary_new, Attendance_details, AuditorSurvey_Report |
| 13 | OrderDetail | OrderMaster | OrderId | 37 | CRM_SPOB, CRM_SPSSOT, List_OrderDetail |
| 14 | OutletSaleScheme | OutletSale | OutletSaleID | 35 | ForeCast_Departure_Sale, OUTLET_Discounts_Regions, Outlet_Discounts_Areas |
| 15 | DeliveryOrderPlantDtl | DeliveryOrderPlant | DOID | 27 | Distributions_SKUWise_PrimaryTargetVsAchievementReal, Sale_Detail_GeoLocation, Sale_Detail_GeoTest |
| 16 | OutletSale | RouteMaster | RouteId | 27 | DemospFakeSaleDetail, List_TABWiseSale, National_wise_Secondary_Sale |
| 17 | products_BT | Products | productId | 23 | Distributions_SKUWise_TargetVsAchievement, List_Order_Receiving, MerchandiserReportforSQA |
| 18 | DistributionPrimaryTargetDetail | DistributionPrimaryTarget | DistributionPrimaryTargetId | 22 | DistributionOrderPlanning, Distribution_Kpis_Region, Distributions_SKUWise_PrimaryTargetVsAchievementReal |
| 19 | OutletSale | OrderMaster | OrderId | 20 | OrderExecution_Company, OrderExecution_Company_AllDistribution, OrderExecution_Company_Routes |
| 20 | RouteMapping | Outlet | OutletId | 19 | CRM_SPSSOT, DealsReportByDealsTypeDetail, DealsWiseReportPriceOffDetail |
| 21 | DistributionTargetDetail | DistributionTarget | DistributionTargetId | 18 | Distributions_SKUWise_TargetVsAchievement, OUTLET_Discounts_Regions, Outlet_Discounts_Areas |
| 22 | OutletSaleDetail | Products | ProductId | 18 | Outlet_Discounts_Regions_Detail, Outlet_Discounts_Routes, Sale_DistributionWiseCommissions1 |
| 23 | OrderMaster | RouteMaster | RouteID | 17 | List_OrderDetail, OrderExecution_Summary, OrderExecution_Summary_Detail |
| 24 | PreSellerRoute | Employee | EmployeeId | 16 | DistributionInfrastructureDetails, Geographical_Area_Employee_Mapping, List_TabsVersion |
| 25 | Outlet | ChannelTypes | ChannelTypeID | 15 | DemospFakeSaleDetail, Get_CensusVerification_Report, Get_Census_Report |
| 26 | OutletSale | Outlet | OutletId | 15 | DealsReportByDealsTypeDetail, DealsWiseReportPriceOffDetail, DemospFakeSaleDetail |
| 27 | OrderMaster | LoginUser | CreatedBy = LoginID | 13 | CRM_SPSSOT, PreSeller_Detail_report, getKreamyOrders |
| 28 | OrderMaster | Distribution | DistributionId | 12 | List_OrderDetail, OrderExecution_Company, OrderExecution_Company_AllDistribution |
| 29 | OutletTagToDistribution | Outlet | OutletId | 12 | Get_CensusVerification_Report, Get_Census_Summary_Area, Get_Census_Summary_Region |
| 30 | OutletTagToDistribution | RouteMapping | OutletId | 12 | Get_CensusVerification_Report, Get_Census_Summary_Area, Get_Census_Summary_Region |
| 31 | OutletSale | Distribution | DistributionId | 11 | DealsReportByDealsType, DealsReportByDealsTypeDetail, DealsWiseReportPriceOffDetail |
| 32 | ChannelTypes | CensesMasterChannel | CensesMasterChannelId = Id | 10 | List_DistributionRouteOutletsDetailsWithAllFilter, List_DistributionRouteOutlets_Detail_modify, MerchandiserCompetitionAnalysisReport |
| 33 | outlets_request | RouteMaster | routeId | 10 | rpt_getEditOutletRequestAreaWise, rpt_getEditOutletRequestRegionWise, rpt_getEditOutletRequestRouteWise |
| 34 | outlets_request | outletStatusCode | ProcessId = Id | 10 | rpt_getEditOutletRequestAreaWise, rpt_getEditOutletRequestRegionWise, rpt_getEditOutletRequestRouteWise |
| 35 | DistributionMapping | Distribution | DistributionId | 9 | Attendance_Summary_new, Daily_Attendance_Report, LiveSale_Booking_AllRegions |
| 36 | GeoMapping | GeographicalArea | GeoId | 9 | Get_Census_Summary_Area, Get_Census_Summary_Region, Get_Census_Summary_Zone |
| 37 | GeoMappingHO | Employee | EmployeeId | 9 | rpt_getEditOutletRequestAreaWise, rpt_getEditOutletRequestRegionWise, rpt_getEditOutletRequestRouteWise |
| 38 | OutletSale | LoginUser | CreatedBy = LoginID | 9 | DemospFakeSaleDetail, List_TABWiseSale, SaleHistoryOnspotDetails |
| 39 | PreSellerRoute | RouteMaster | RouteId | 9 | Attendance_Summary_new, DistributionInfrastructureDetails, Geographical_Area_Employee_Mapping |
| 40 | outlets_request | ChannelTypes | ChannelTypeID | 9 | rpt_getEditOutletRequestAreaWise, rpt_getEditOutletRequestRegionWise, rpt_getEditOutletRequestRouteWise |
| 41 | outlets_request | GeoLocationType | locationTypeId = typeId | 9 | rpt_getEditOutletRequestAreaWise, rpt_getEditOutletRequestRegionWise, rpt_getEditOutletRequestRouteWise |
| 42 | outlets_request | LoginUser | RecommendedBy = LoginID | 9 | rpt_getEditOutletRequestAreaWise, rpt_getEditOutletRequestRegionWise, rpt_getEditOutletRequestRouteWise |
| 43 | outlets_request | LoginUser | TaggedBy = LoginID | 9 | rpt_getEditOutletRequestAreaWise, rpt_getEditOutletRequestRegionWise, rpt_getEditOutletRequestRouteWise |
| 44 | outlets_request | LoginUser | ValidatedBy = LoginID | 9 | rpt_getEditOutletRequestAreaWise, rpt_getEditOutletRequestRegionWise, rpt_getEditOutletRequestRouteWise |
| 45 | DistributionMapping | Employee | EmployeeId | 8 | LiveSale_Booking_AllRegions, LiveSale_Booking_Area, LiveSale_Booking_Distribution |
| 46 | OrderDetail | Products | ProductId | 8 | CRM_SPOB, List_OrderDetail, OrderExecution_Summary |
| 47 | OrderMaster | Outlet | OutletId | 8 | List_OrderDetail, getOrderBundleDetail, getproductiveOutlet |
| 48 | OutletSaleScheme | Products | SchemProductID = ProductID | 8 | OUTLET_Discounts_Regions, Outlet_Discounts_Areas, Outlet_Discounts_Distributions |
| 49 | DistributionStock | Distribution | DistributionId | 7 | Sale_SummaryAll_Areas, Sale_SummaryAll_Regions, Sale_SummaryAll_Territories |
| 50 | DistributionStock | Products | ProductId | 7 | Sale_SummaryAll_Areas, Sale_SummaryAll_Regions, Sale_SummaryAll_Territories |
| 51 | Employee | Distribution | DistributionID | 7 | List_Login_Distribution, LiveSale_Booking_AllRegions, LiveSale_Booking_Area |
| 52 | EmployeeAreaMapping | Employee | EmployeeId | 7 | DistributionInfrastructureDetails, SSOmarketSurveyReport, salesteamkpiReport_Sale |
| 53 | LoginLogAndroid | LoginUser | LoginId | 7 | List_TabsVersion, LiveSale_Booking_AllRegions, LiveSale_Booking_Area |
| 54 | outletsale_ledger_Detail | outletsale_ledger_header | ledger_id | 7 | getCustomerLedgerReport, getKreamyOrders, outletsale_ledger |
| 55 | CallPlanning | RouteMapping | OutletId | 6 | DistributionInfrastructureDetails, salesteamkpiReport, salesteamkpiReport_Sale |
| 56 | DistributionVehicle | VehicleTypes | VehicleTypeId = VechileTypeID | 6 | DistributionInfrastructureDetails, Geographical_Area_Employee_Mapping, Get_Vehicle_Departure |
| 57 | GeoMapping | GeographicalArea | GeoId = GeoSuperId | 6 | Daily_Attendance_Report, ItinerarySummaryReport, List_DistributionRouteOutlets |
| 58 | OutletSale | OutletTagToDistribution | OutletId | 6 | OUTLET_Discounts_Regions, Outlet_Discounts_Areas, Outlet_Discounts_Distributions |
| 59 | Questionnaire_Result | LoginUser | LoginId | 6 | CRM_SPSSOT, SP_REP_AuditReport, SP_REP_AuditReport2 |
| 60 | dist_Satisfy_detail | dist_Satisfy_header | headerId | 6 | DistributionAreaWiseSummary, DistributionQuestionWiseSummary, DistributionRegionWiseSummary |
| 61 | CallPlanning | OutletSale | OutletId | 5 | Secondary_Sale_Areas, Secondary_Sale_Distribution, Secondary_Sale_Regions |
| 62 | DepartureVehicleDetail | DepartureVehicle | DepartureID | 5 | ForeCast_Departure_Sale, Get_Vehicle_Departure, List_VehicleDeparture_Detail |
| 63 | OutletSale | RouteMaster_BT | RouteId | 5 | Secondary_Sale_Areas, Secondary_Sale_Distribution, Secondary_Sale_Regions |
| 64 | OutletSaleDetail | DealsBundleDetail | DealDetailId = DealDeatilID | 5 | DealsReportByDealsType, DealsReportByDealsTypeDetail, DealsWiseReportPriceOffDetail |
| 65 | OutletTagToDistribution | Distribution | DistributionId | 5 | Get_CensusVerification_Report, Get_Census_Summary_Area, Get_Census_Summary_Region |
| 66 | PrimaryOrderPlanningDetail | PrimaryOrderPlanningMaster | OrderPlanningId | 5 | OrderPlanning_Primary, Sale_SummaryAll_Areas, Sale_SummaryAll_Regions |
| 67 | PrimaryOrderPlanningMaster | PrimaryOrderPlanningGroup | OrderPlanningGroupID | 5 | OrderPlanning_Primary, Sale_SummaryAll_Areas, Sale_SummaryAll_Regions |
| 68 | Questionnaire_Result | Distribution | DistributionId | 5 | SP_REP_AuditReport, SP_REP_AuditReport2, SP_REP_AuditReport2_RegionWise_V2 |
| 69 | Questionnaire_Result | Outlet | RetailerId = OutletId | 5 | SP_REP_AuditReport, SP_REP_AuditReport2, SP_REP_AuditReport2_RegionWise_V2 |
| 70 | Questionnaire_Result | QuestionnaireDetail | QuestionID | 5 | SP_REP_AuditReport, SP_REP_AuditReport2, SP_REP_AuditReport2_RegionWise_V2 |
| 71 | Questionnaire_Result | QuestionnaireDetailOptions | OptionID | 5 | SP_REP_AuditReport, SP_REP_AuditReport2, SP_REP_AuditReport2_RegionWise_V2 |
| 72 | Questionnaire_Result | QuestionnaireSubDetail | SubQuestionID | 5 | SP_REP_AuditReport, SP_REP_AuditReport2, SP_REP_AuditReport2_RegionWise_V2 |
| 73 | Questionnaire_Result | QuestionnaireSubDetailOptions | SubOptionID | 5 | SP_REP_AuditReport, SP_REP_AuditReport2, SP_REP_AuditReport2_RegionWise_V2 |
| 74 | Questionnaire_Result | RouteMaster | RouteId | 5 | SP_REP_AuditReport, SP_REP_AuditReport2, SP_REP_AuditReport2_RegionWise_V2 |
| 75 | RouteMaster | RouteType | RouteTypeId | 5 | DistributionInfrastructureDetails, OrderExecution_Summary_Detail, salesteamkpiReport |
| 76 | kpis_summary_salesman | LoginUser | loginid | 5 | summary_kpissalesman_Route, summary_kpissalesman_all, summary_kpissalesman_area |
| 77 | outlets_request | ChannelTypes | old_ChannelTypeID = ChannelTypeID | 5 | rpt_getEditOutletRequestAreaWise, rpt_getEditOutletRequestRegionWise, rpt_getEditOutletRequestRouteWise |
| 78 | outlets_request | GeoLocationType | old_locationTypeId = typeId | 5 | rpt_getEditOutletRequestAreaWise, rpt_getEditOutletRequestRegionWise, rpt_getEditOutletRequestRouteWise |
| 79 | Departure_Arrival_Buffer | Products | ProductId | 4 | Stock_kreamy_Distribution, rpt_getOutloadProducts, sp_CSDOutloadSheet |
| 80 | DistributionRouteTargetDetail | DistributionRouteTarget | DistributionRouteTargetId | 4 | Sale_DistributionWiseIncentives, Sale_DistributionWiseRouteAndSalemanTargets, SalesmanGhalla_Detail_v1 |
| 81 | OrderToPlantDetail | OrderToPlant | OrderToPlantId | 4 | DistributionOrderPlanning, DistributionOrderPlanningDetail, DistributionOrderPlanningForMytesting |
| 82 | Products | UOM | UOMID | 4 | getOrderInvoiceDetail_SalesTaxInvoice, rpt_getOutloadProducts, sp_SecondarySale_report |
| 83 | Questionnaire_Result | QuestionnaireMaster | QuestionnaireMasterID = QuestionnaireID | 4 | SP_REP_AuditReport, SP_REP_AuditReport2, SP_REP_AuditReport2_RegionWise_V2 |
| 84 | saleReturn | OutletSale | outletSaleId | 4 | SalesClosingReportKreamy, getCustomerLedgerReport, sp_getReturnDetail |
| 85 | CRM_Master | Distribution | DistributionId | 3 | CRM_SPOB, CRM_SPPA, CRM_SPSSV |
| 86 | CallPlanning | Outlet | OutletId | 3 | sp_PreSeller_Summary_Report, sp_SecondaryVsTargetAchievment, sp_getPreSellerKPIsForMyTest |
| 87 | CensesMasterAnswer | outlets_request_censes | CensesRequestId = requestId | 3 | spCensesOverviewReport, spGetCensesOutletReport, spGetCensesTestDetailByOutletId |
| 88 | DealsBundle | CensesMasterChannel | MasterChannelId = Id | 3 | DealsReportByDealsType, DealsReportByDealsTypeDetail, DealsWiseReportPriceOffDetail |
| 89 | DealsBundleDetail | DealsBundle | DealID | 3 | getOrderInvoiceDetail_SalesTaxInvoice, sp_GetSaleDealsInformation, sp_GetSaleDealsInformation_Distribution |
| 90 | DealsBundleDetail | Products | ProductID | 3 | DealsReportByDealsType, DealsReportByDealsTypeDetail, DealsWiseReportPriceOffDetail |
| 91 | DepartureVehicle | Employee | DistributionStaffID = EmployeeId | 3 | Get_Vehicle_Departure, List_VehicleDeparture_Detail, Region_and_SKU_Wise_Departure_And_Arrivel |
| 92 | DepartureVehicle | RouteMaster | RouteId | 3 | Get_Vehicle_Departure, List_VehicleDeparture_Detail, Region_and_SKU_Wise_Departure_And_Arrivel |
| 93 | DistributionOutlets | Distribution | DistId = DistributionId | 3 | List_DistributionRouteOutletsDetailsWithAllFilter, List_DistributionRouteOutletsWithAllFilter, List_DistributionRouteOutlets_Detail_modify |
| 94 | DistributionRouteTargetDetail | RouteMaster | routeid | 3 | Sale_DistributionWiseRouteAndSalemanTargets, SalesmanGhalla_Detail_v1, sp_HRKPIsTCMWise |
| 95 | DistributionWarehouse | Distribution | DistributionId | 3 | DnRecieptCounts, DnRecieptDetailModify, Sp_AssetMovementForm |
| 96 | EmployeeAreaMapping | RouteMaster | RouteId | 3 | SSOmarketSurveyReport, sp_HRKPIsTCMWise, sp_SecondaryVsTargetAchievment |
| 97 | GRNDtl | GRN | GRNID | 3 | List_Order_Receiving, List_Order_Receiving_modify, sp_Inventory_kreamy |
| 98 | GeographicalArea_BT | GeographicalArea | geoId | 3 | salesteamkpiReport_Sale, sp_GetDistributionOrderRpt, sp_assetScanningRpt |
| 99 | KeyAccountOrder | KeyAccountCustomer | KeyAccountCustomerId = Id | 3 | List_KeyAccountOrderDetailPrimary, List_KeyDeliveryKeyAccountDetail, spgetreturnSaleDetailById |
| 100 | MerchandisingServey | LoginUser | CreatedBy = LoginID | 3 | MerchandiserCompetitionAnalysisReport, MerchandiserReportforSQA, MerchandiserVisitReport |
| 101 | OrderBundle | OrderMaster | OrderId | 3 | List_OrderDetail, getOrderBundleCount, getOrderBundleDetail |
| 102 | OrderToPlantDetail | Products | ProductId | 3 | DistributionOrderPlanningDetail, DistributionOrderPlanningForMytesting, List_OrderToPlantDetailPrimary |
| 103 | OutletSale | RouteMapping | OutletId | 3 | Sale_Detail_GeoTest, VariantAvailability, year_saleData |
| 104 | OutletSaleDealsBundle | OutletSale | OutletSaleId | 3 | DealsReportByDealsType, DealsReportByDealsTypeDetail, DealsWiseReportPriceOffDetail |
| 105 | OutletSaleDealsBundle | OutletSaleDetail | DealId | 3 | DealsReportByDealsType, DealsReportByDealsTypeDetail, DealsWiseReportPriceOffDetail |
| 106 | OutletSaleDetail | DealsBundle | DealID | 3 | DealsReportByDealsType, DealsReportByDealsTypeDetail, DealsWiseReportPriceOffDetail |
| 107 | PriceTemplateDetail | PriceTemplateMain | PriceTemId | 3 | getKreamyOrders, getOrderInvoiceDetail_new, sp_Inventory_kreamy |
| 108 | distributionOrderPlanning_Detail | distributionOrderPlanning_header | headerid | 3 | DistributionOrderPlanning, DistributionOrderPlanningDetail, DistributionOrderPlanningForMytesting |
| 109 | distribution_BT | PriceTemplateMain | priceTempid = priceTemId | 3 | Geographical_Area_Employee_Mapping, getdistributionDetail, sp_Inventory_kreamy |
| 110 | employee_BT | Employee | employeeId | 3 | DistributionInfrastructureDetails, Geographical_Area_Employee_Mapping, List_DistributionRouteOutletsWithAllFilter |
| 111 | outletOutsideBoundary | GeographicalArea | geoId | 3 | getOutletOutsideBoundariesArea, getOutletOutsideBoundariesRegion, getOutletOutsideBoundariesZone |
| 112 | primary_returnable_header | Distribution | distId = DistributionId | 3 | Stock_Distribution_Details_SKU_Wise_V1, sp_getReturnAbleHeader, sp_primaryReturnAbleDetail |
| 113 | saleReturnDetail | saleReturn | returnId | 3 | SalesClosingReportKreamy, sp_getReturnDetail, sp_getReturnRequestDetailForRecommendation |