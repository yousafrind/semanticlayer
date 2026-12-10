# Pass 2 – Tables the agent uses

115 GSSM tables, chosen because 3 or more reports read them. Numbers columns (quantities, amounts, prices) are marked so the agent can add them up; dates are marked as time.

Check: is an important table missing? Is a table here obsolete or only for testing?

| # | Table | Reports reading it | Columns | Number columns | Date columns | Business scope |
|---|---|---|---|---|---|---|
| 1 | Distribution | 287 | 52 | Latitude, Longitude, CreditLimit, SecurityDeposit, AvailableBalance | RegistrationDate, TagDate, JoiningDate, deActivationDate | via distribution_BT |
| 2 | RouteMaster | 219 | 21 |  | CreationDate, DeActiveDate, TransferDate, GeoFenceModifiedDate | via RouteMaster_BT |
| 3 | GeographicalArea | 213 | 14 |  | modifiedDate, creationDate, GeoAreaCreationDate | via GeographicalArea_BT |
| 4 | Employee | 197 | 44 | Salary | TransactionDate, DateOfBirth, DateOfJoining, DateOfSeparation | via employee_BT |
| 5 | OutletSale | 156 | 40 | Latitude, Longitude, distancefromshop, totalAmt, receivedAmt, priceOffDiscount | CreationDate, ModificationDate | own businessId |
| 6 | OutletSaleDetail | 139 | 16 | RetailPrice, Quantity, TradeDiscount, ModifiedQty | creationdate | – |
| 7 | LoginUser | 122 | 18 |  | ModifiedDate, creationdate | via LoginUser_BT |
| 8 | Products | 107 | 34 | RetailPrice, ConsumerPrice, ProductWeight, tradePrice, TradePromo, additionalPromo | CreationDate, ModificationDate | via products_BT |
| 9 | RouteMapping | 100 | 15 | Latitude, Longitude | MappingDate, modifiedDate | – |
| 10 | distribution_BT | 95 | 11 |  | creationDate, creationTime, modifiedDate | own businessId |
| 11 | Outlet | 82 | 93 | Latitude, Longitude, PPrice_2250, PPrice_1500, PPrice_1000, PPrice_500 | TaggedDate, TransDate, ModifiedDate, ValidatedDate | via outlet_BT |
| 12 | RouteMaster_BT | 82 | 10 |  | creationDate, creationTime, modifiedDate | own businessId |
| 13 | GeoMapping | 71 | 9 |  | creationDate, modifiedDate | own businessId |
| 14 | OrderMaster | 64 | 36 | Latitude, Longitude, distancefromshop, ActualAmt, DsicountAmt, priceOffDiscount | OrderDate, cancelDate, updateDate | own businessId |
| 15 | ProductVariant | 62 | 6 |  |  | own businessId |
| 16 | ProductTypes | 54 | 5 |  |  | own businessId |
| 17 | OrderDetail | 52 | 14 | Quantity, RetailPrice, TradeDiscount, SchemeDiscount |  | – |
| 18 | ProductFlavors | 45 | 6 |  |  | own businessId |
| 19 | OutletSaleScheme | 43 | 9 | SchemQty, SchemVal, SchemPercent |  | – |
| 20 | RouteSchedule_Deliverman | 41 | 10 |  | CreationDate, ModifiedDate | own businessId |
| 21 | ChannelTypes | 40 | 6 |  |  | via ChannelTypes_bt |
| 22 | RouteSchedule | 39 | 10 |  | CreationDate, ModifiedDate | own businessId |
| 23 | Designations | 38 | 9 |  | CreationDate, ModifiedDate | – |
| 24 | DeliveryOrderPlant | 31 | 19 | Freight | DODate, ApprovalDate, canceldate | own businessId |
| 25 | DeliveryOrderPlantDtl | 29 | 12 | Qty, Weight, SaleRate, Amount, DisAmount |  | – |
| 26 | CallPlanning | 28 | 15 |  | CreatedDate, ModifiedDate | own businessId |
| 27 | PreSellerRoute | 28 | 10 |  | CreatedDate, ModifiedDate | own businessId |
| 28 | products_BT | 24 | 9 |  | creationDate, creationTime, modifiedDate | own businessId |
| 29 | DistributionPrimaryTarget | 22 | 10 |  | TargetMonth, DefinitionDate, TargetStartDate, TargetEndDate | own businessId |
| 30 | DistributionPrimaryTargetDetail | 22 | 4 | Quantity |  | – |
| 31 | DistributionMapping | 21 | 5 |  |  | own businessId |
| 32 | DistributionTarget | 20 | 10 |  | TargetMonth, DefinitionDate, TargetStartDate, TargetEndDate | own businessId |
| 33 | DistributionTargetDetail | 20 | 5 | Quantity |  | – |
| 34 | EmployeeAreaMapping | 16 | 8 |  | MappingDate, ModifiedDate | – |
| 35 | GeoMappingHO | 15 | 9 |  | creationDate, modifiedDate | own businessId |
| 36 | CensesMasterChannel | 14 | 6 |  | CreatedDate, ModifyDate | – |
| 37 | outlets_request | 14 | 59 | expectedAnnualVolume, expectedDailyAverageInSeason, Latitude, Longitude, old_expectedAnnualVolume, old_expectedDailyAverageInSeason | TaggedDate, TransDate, ValidatedDate, RecommendedDate | own businessId |
| 38 | OutletTagToDistribution | 14 | 6 |  | TagDate | – |
| 39 | DistributionRouteTargetDetail | 13 | 10 | Quantity | TargetMonth, CreationDate, ModifiedDate | – |
| 40 | DistributionStock | 13 | 17 | OpeningQty, PurchaseQty, DepartureQty, ArrivalQty, SaleQty, DamageQty | StockDate, TransactionDate | – |
| 41 | outletsale_ledger_Detail | 13 | 10 | credit, debit, balance | ledgerDate | own businessId |
| 42 | outletsale_ledger_header | 13 | 6 | CurrentBalance |  | own businessId |
| 43 | DistributionVehicle | 10 | 26 | LoadingCapacity, baseCapacity, PurchasePrice | modifiedDate | via DistributionVehicle_BT |
| 44 | GeoLocationType | 10 | 2 |  |  | – |
| 45 | outletStatusCode | 10 | 2 |  |  | – |
| 46 | Asset | 9 | 27 | Cost | PurchaseDate, CreationDate, ModifyDate | own businessId |
| 47 | PriceTemplateMain | 9 | 4 |  |  | own businessId |
| 48 | Departure_Arrival_Buffer | 8 | 43 | rowId, AmountTake, AmountReceived, departPets, departBottels, arrivalPets | SyncDate | own businessId |
| 49 | DepartureVehicle | 8 | 19 | AmountTake, AmountReceived | DepartureTime, CancelDate, ArrivalTime | own businessId |
| 50 | DistributionWarehouse | 8 | 26 | Latitude, Longitude |  | via DistributionWarehouse_BT |
| 51 | OutletAgreementTypes | 8 | 5 |  |  | – |
| 52 | DealsBundle | 7 | 28 |  | FromDate, ToDate, CreatedDate, ModifiedDate | own businessId |
| 53 | DealsBundleDetail | 7 | 16 | DiscountPerc, FQty, TQty, FAmt, TAmt, DiscountAmt |  | – |
| 54 | kpis_summary_salesman | 7 | 25 | callcompletion, StrikeRate, Dropsize, AverageSKU, outroute, callcomleteoverall | startdate | own businessId |
| 55 | LoginLogAndroid | 7 | 5 |  | TransDate | – |
| 56 | NoOrder | 7 | 14 | Latitude, Longitude, distancefromshop | CreationDate | own businessId |
| 57 | outletOutsideBoundary | 7 | 8 | latitude, longitude |  | – |
| 58 | Questionnaire_Result | 7 | 20 | InputValue, Latitude, Longitude | CreatedDate, CreatedTime, SyncDate | – |
| 59 | VehicleTypes | 7 | 4 |  |  | – |
| 60 | dist_Satisfy_detail | 6 | 4 |  |  | – |
| 61 | dist_Satisfy_header | 6 | 14 |  | creationDate, creationTime | – |
| 62 | DistributionRouteTarget | 6 | 12 |  | TargetMonth, DefinitionDate, TargetStartDate, TargetEndDate | own businessId |
| 63 | PriceTemplateDetail | 6 | 21 | Bottle, Consumerprice, Tradeprice, TradeMargin, TradeMarginPer, TradePromo |  | – |
| 64 | Ret_outlets | 6 | 28 | latitude, longidute | enterydate | own businessId |
| 65 | RouteType | 6 | 3 |  |  | – |
| 66 | DepartureVehicleDetail | 5 | 9 | RetailPrice, DepartureQty, ArrivalQty |  | – |
| 67 | Employee_Attendance | 5 | 21 | RowId, Latitude, Longitude | Date, Time, VerificationDate, OutTime | – |
| 68 | employee_BT | 5 | 9 |  | creationDate, creationTime, modifiedDate | own businessId |
| 69 | PrimaryOrderPlanningDetail | 5 | 6 | Quantity, RetailPrice |  | – |
| 70 | PrimaryOrderPlanningGroup | 5 | 6 | AdvancePayment | PlanningMonth, CreationDate | – |
| 71 | PrimaryOrderPlanningMaster | 5 | 8 | PaymentAmount | CreationDate, PaymentDate, DispatchDate | – |
| 72 | QuestionnaireDetail | 5 | 5 |  |  | – |
| 73 | QuestionnaireDetailOptions | 5 | 7 |  |  | – |
| 74 | QuestionnaireSubDetail | 5 | 4 |  |  | – |
| 75 | QuestionnaireSubDetailOptions | 5 | 6 |  |  | – |
| 76 | saleReturn | 5 | 12 |  | creationDate, creationTime | – |
| 77 | UOM | 5 | 5 |  |  | own businessId |
| 78 | AssetPhysicalStatuses | 4 | 3 |  |  | – |
| 79 | AssetType | 4 | 7 |  | CreationDate, ModifyDate | – |
| 80 | CustomerLogAndroids | 4 | 10 | latitude, longitude | TransDate, loginDate, logout | – |
| 81 | DistributionOutlets | 4 | 11 | Latitude, Longitude |  | – |
| 82 | GeographicalArea_BT | 4 | 10 |  | creationDate, creationTime, modifiedDate | own businessId |
| 83 | OrderToPlant | 4 | 30 |  | OrderDate, PostDate, CancelDate, ApprovebyDate | own businessId |
| 84 | OrderToPlantDetail | 4 | 10 | Quantity, TDQty, SchemeQty, PWeight, TDAmt, Rate |  | – |
| 85 | outlet_BT | 4 | 12 | thresholdQTY | taggedDate | own businessId |
| 86 | Outlet_Census_SSO | 4 | 66 | dailyPeakSales, AnnualPotential, latitude, longitude | creationDate, creationTime, validatedDate | – |
| 87 | OutletSaleDealsBundle | 4 | 6 | Qty, DealPrice, DiscountAmt |  | – |
| 88 | primary_receivable_detail | 4 | 10 | receivableQTY | startDate | – |
| 89 | QuestionnaireMaster | 4 | 7 |  | DefinitionDate | – |
| 90 | Reason | 4 | 4 |  |  | – |
| 91 | RouteOutlets | 4 | 13 |  | createdDate, modifiedDate, targetMonth | – |
| 92 | salesTeamKPIs_order | 4 | 42 | orderQTY, saleQTY | OBDateOfJoining, OBCreatedDate, OBModifiedDate, KPIDate | own businessId |
| 93 | UnMappedOutlet | 4 | 12 | Latitude, Longitude |  | – |
| 94 | CensesAnswer | 3 | 7 |  | CreatedDate | – |
| 95 | CensesMasterAnswer | 3 | 28 | Latitude, Longitude | CreatedDate, CreatedTime, ZSMActionDATE, RSMActionDATE | – |
| 96 | CRM_Master | 3 | 12 | Value | TransDate | – |
| 97 | distributionOrderPlanning_Detail | 3 | 9 | plannedQTY |  | – |
| 98 | distributionOrderPlanning_header | 3 | 8 | totalPlannedProducts | planningDate, planningTime | own businessId |
| 99 | GeoDivisionTypes | 3 | 3 |  |  | – |
| 100 | GRN | 3 | 7 |  | ReceivedDate | – |
| 101 | GRNDtl | 3 | 6 | ReceivedQty, DamagedQty, LostQty |  | – |
| 102 | HolidayCalendar | 3 | 3 |  | HolidayDate | – |
| 103 | HVehicleType | 3 | 5 |  |  | own businessId |
| 104 | KeyAccountCustomer | 3 | 15 | CreditLimit, Latitude, Longitude |  | – |
| 105 | KeyAccountOrder | 3 | 29 |  | OrderDate, PostDate, CancelDate, ApprovebyDate | – |
| 106 | marketSurvey_forAllRoles | 3 | 21 | cnAvailableQuantity | creationDate, creationtime | own businessId |
| 107 | MerchandisingServey | 3 | 29 | shelfPrecentage, Latitude, Longitude | starttime, endtime, CreationDate | own businessId |
| 108 | NoOutletSale | 3 | 15 | Latitude, Longitude, distancefromshop | CreationDate | own businessId |
| 109 | OrderBundle | 3 | 10 | total_Bundle_Amt, Qty, totaltaxAmt, netAmt, DiscountAmt |  | – |
| 110 | outlets_request_censes | 3 | 54 | expectedAnnualVolume, expectedDailyAverageInSeason, Latitude, Longitude, old_expectedAnnualVolume, old_expectedDailyAverageInSeason | TaggedDate, TransDate, ValidatedDate, RecommendedDate | – |
| 111 | PaymentModes | 3 | 2 |  |  | – |
| 112 | primary_returnable_header | 3 | 5 | totalReturnAble, ReceivedReturnAble, balancedQTY |  | – |
| 113 | saleReturnDetail | 3 | 5 | qty |  | – |
| 114 | UserGroups | 3 | 3 |  |  | – |
| 115 | VpoSegment | 3 | 3 |  |  | – |