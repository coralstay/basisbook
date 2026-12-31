module CommerceAndVenueModel

/*
 * basisbook Relational Formal Specification (Alloy 6)
 *
 * Models the combinatorial product & linked-venue taxonomy:
 *   - 10 Commerce Merchandise Categories (CM01..CM10, incl. dedicated CM09 Pet & CM10 Wellness)
 *   - 8 Linked Venue Categories (VN01..VN08)
 *   - 4 Orthogonal Attributes: Ownership, Settlement (K-IFRS 1115),
 *     SpatialChannel x WeatherExposure, TargetAudience
 *
 * Every safety assertion below is mirrored 1:1 in src/basisbook/domain/commerce/engine.py
 * and verified across 4,096+ combinations in tests/unit/test_commerce_and_venue_engine.py.
 */

one sig Flag {}

abstract sig Track {}
one sig OpexInternal, RetailMerchandise, PartnerVenueBundle extends Track {}

abstract sig CommerceCategory {}
one sig
  CM01_BeautyBath,
  CM02_ApparelFashion,
  CM03_LinenHomeGoods,
  CM04_BeverageCafe,
  CM05_AlcoholWine,
  CM06_BakeryConfectionery,
  CM07_LifestyleKidsTravel,
  CM08_VoucherSubscription,
  CM09_PetFoodCareGoods,
  CM10_WellnessSupplementRecovery
extends CommerceCategory {}

abstract sig VenueCategory {}
one sig
  VN01_DiningNightlife,
  VN02_OutdoorMarineSports,
  VN03_WellnessSpaBeauty,
  VN04_CultureArtsKids,
  VN05_RetailBoutiquePopup,
  VN06_SpaceWorkationEvent,
  VN07_MobilityToursTransfer,
  VN08_ConvenienceCarePet
extends VenueCategory {}

abstract sig Ownership {}
one sig Owned, Tenant, ExternalPartner, BenchmarkOnly extends Ownership {}

abstract sig SettlementModel {}
one sig PrincipalResale, AgentCommission, PrepaidVoucher, FreeReferral extends SettlementModel {}

abstract sig RevenueBasis {}
one sig GrossPrincipal, NetCommission, DeferredLiability, NonRevenueBenchmark extends RevenueBasis {}

abstract sig SpatialChannel {}
one sig WalkingUnder1km, Vehicle1to15km, RegionalOver15km, OnlineDelivery extends SpatialChannel {}

abstract sig WeatherExposure {}
one sig IndoorAllWeather, OutdoorWeatherDependent extends WeatherExposure {}

abstract sig Audience {}
one sig GeneralConsumer, GuestBundle, CorporateMice, SpecialSegment extends Audience {}

abstract sig ComplianceBlock {}
one sig
  AlcoholOnlineBlocked,
  MedicalBoundaryBlocked,
  OutdoorFallbackRequired,
  BenchmarkNonTransactable,
  PetMedicalDrugBlocked,
  WellnessMedicalClaimBlocked
extends ComplianceBlock {}

sig MerchandiseLine {
  track: one Track,
  category: one CommerceCategory,
  settlement: one SettlementModel,
  revenueBasis: one RevenueBasis,
  channel: one SpatialChannel,
  audience: one Audience,
  isTraditionalLiquor: lone Flag,
  hasPetDrugClaim: lone Flag,
  hasWellnessMedicalClaim: lone Flag,
  blocks: set ComplianceBlock,
  sellable: lone Flag
}

sig VenueLine {
  track: one Track,
  venueCategory: one VenueCategory,
  ownership: one Ownership,
  settlement: one SettlementModel,
  revenueBasis: one RevenueBasis,
  channel: one SpatialChannel,
  weather: one WeatherExposure,
  audience: one Audience,
  hasMedicalClaim: lone Flag,
  indoorFallback: lone VenueLine,
  hasWeatherRefundPolicy: lone Flag,
  blocks: set ComplianceBlock,
  sellable: lone Flag
}

/* ---------- Domain Invariants & Policy Facts ---------- */

fact MerchandisePolicy {
  all m: MerchandiseLine {
    // 1. Merchandise lines belong to either OPEX internal consumption or Retail Merchandise (never both)
    m.track in (OpexInternal + RetailMerchandise)

    // 2. Non-traditional alcohol cannot be sold over online delivery (Liquor Tax Act boundary)
    (m.track = RetailMerchandise and m.category = CM05_AlcoholWine and m.channel = OnlineDelivery and no m.isTraditionalLiquor)
      iff AlcoholOnlineBlocked in m.blocks

    // 3. Pet goods/food claiming veterinary drug or disease treatment are blocked (Veterinary Drugs Regulation)
    (m.track = RetailMerchandise and m.category = CM09_PetFoodCareGoods and some m.hasPetDrugClaim)
      iff PetMedicalDrugBlocked in m.blocks

    // 4. Wellness/supplement products claiming medical disease treatment or unlicensed medical device are blocked
    (m.track = RetailMerchandise and m.category = CM10_WellnessSupplementRecovery and some m.hasWellnessMedicalClaim)
      iff WellnessMedicalClaimBlocked in m.blocks

    // 5. Merchandise does not emit venue-only blocks
    no (m.blocks & (MedicalBoundaryBlocked + OutdoorFallbackRequired + BenchmarkNonTransactable))

    // 6. K-IFRS 1115 Revenue Recognition mapping
    m.track = OpexInternal => m.revenueBasis = NonRevenueBenchmark
    (m.track = RetailMerchandise and m.category = CM08_VoucherSubscription) => m.revenueBasis = DeferredLiability
    (m.track = RetailMerchandise and m.category != CM08_VoucherSubscription and m.settlement = AgentCommission) => m.revenueBasis = NetCommission
    (m.track = RetailMerchandise and m.category != CM08_VoucherSubscription and m.settlement in (PrincipalResale + PrepaidVoucher)) => m.revenueBasis = GrossPrincipal
    (m.track = RetailMerchandise and m.category != CM08_VoucherSubscription and m.settlement = FreeReferral) => m.revenueBasis = NonRevenueBenchmark

    // 7. Sellable flag is Fail-Closed: only RetailMerchandise with zero compliance blocks
    some m.sellable iff (m.track = RetailMerchandise and no m.blocks)
  }
}

fact VenuePolicy {
  all v: VenueLine {
    // 1. Venue lines live exclusively in PartnerVenueBundle track
    v.track = PartnerVenueBundle

    // 2. Fallback reference must point to a distinct indoor venue
    some v.indoorFallback => (v.indoorFallback != v and v.indoorFallback.weather = IndoorAllWeather)

    // 3. Benchmark-only venues can never be transacted as customer sales
    (v.ownership = BenchmarkOnly) iff BenchmarkNonTransactable in v.blocks

    // 4. Wellness/Beauty venues claiming medical procedures are blocked (Medical Service Act boundary)
    (v.venueCategory = VN03_WellnessSpaBeauty and some v.hasMedicalClaim) iff MedicalBoundaryBlocked in v.blocks

    // 5. Outdoor weather-dependent venues require an indoor fallback OR explicit weather refund policy
    (v.weather = OutdoorWeatherDependent and no v.indoorFallback and no v.hasWeatherRefundPolicy)
      iff OutdoorFallbackRequired in v.blocks

    // 6. Venues do not emit merchandise-only blocks directly
    no (v.blocks & (AlcoholOnlineBlocked + PetMedicalDrugBlocked + WellnessMedicalClaimBlocked))

    // 7. K-IFRS 1115 Revenue Recognition mapping
    v.ownership = BenchmarkOnly => v.revenueBasis = NonRevenueBenchmark
    (v.ownership != BenchmarkOnly and v.settlement = AgentCommission) => v.revenueBasis = NetCommission
    (v.ownership != BenchmarkOnly and v.settlement in (PrincipalResale + PrepaidVoucher)) => v.revenueBasis = GrossPrincipal
    (v.ownership != BenchmarkOnly and v.settlement = FreeReferral) => v.revenueBasis = NonRevenueBenchmark

    // 8. Sellable flag is Fail-Closed: zero compliance blocks
    some v.sellable iff no v.blocks
  }
}

/* ---------- Safety Assertions (Counterexample MUST be 0) ---------- */

assert NoOpexSoldAsCustomerMerchandise {
  all m: MerchandiseLine | m.track = OpexInternal => no m.sellable
}

assert NonTraditionalAlcoholCannotShipOnline {
  all m: MerchandiseLine |
    (m.track = RetailMerchandise and m.category = CM05_AlcoholWine and m.channel = OnlineDelivery and no m.isTraditionalLiquor)
      => (AlcoholOnlineBlocked in m.blocks and no m.sellable)
}

assert PetMedicalDrugClaimAlwaysBlocked {
  all m: MerchandiseLine |
    (m.track = RetailMerchandise and m.category = CM09_PetFoodCareGoods and some m.hasPetDrugClaim)
      => (PetMedicalDrugBlocked in m.blocks and no m.sellable)
}

assert WellnessMedicalProductClaimAlwaysBlocked {
  all m: MerchandiseLine |
    (m.track = RetailMerchandise and m.category = CM10_WellnessSupplementRecovery and some m.hasWellnessMedicalClaim)
      => (WellnessMedicalClaimBlocked in m.blocks and no m.sellable)
}

assert WellnessMedicalClaimAlwaysBlocked {
  all v: VenueLine |
    (v.venueCategory = VN03_WellnessSpaBeauty and some v.hasMedicalClaim)
      => (MedicalBoundaryBlocked in v.blocks and no v.sellable)
}

assert OutdoorVenueWithoutMitigationAlwaysBlocked {
  all v: VenueLine |
    (v.weather = OutdoorWeatherDependent and no v.indoorFallback and no v.hasWeatherRefundPolicy)
      => (OutdoorFallbackRequired in v.blocks and no v.sellable)
}

assert AgentCommissionNeverRecognizesGrossRevenue {
  (all m: MerchandiseLine | (some m.sellable and m.settlement = AgentCommission and m.category != CM08_VoucherSubscription) => m.revenueBasis = NetCommission)
  and
  (all v: VenueLine | (some v.sellable and v.settlement = AgentCommission) => v.revenueBasis = NetCommission)
}

assert BenchmarkVenueNeverSellable {
  all v: VenueLine | v.ownership = BenchmarkOnly => (no v.sellable and v.revenueBasis = NonRevenueBenchmark)
}

assert VoucherAlwaysRecognizedAsDeferredLiability {
  all m: MerchandiseLine | (some m.sellable and m.category = CM08_VoucherSubscription) => m.revenueBasis = DeferredLiability
}

check NoOpexSoldAsCustomerMerchandise for 5
check NonTraditionalAlcoholCannotShipOnline for 5
check PetMedicalDrugClaimAlwaysBlocked for 5
check WellnessMedicalProductClaimAlwaysBlocked for 5
check WellnessMedicalClaimAlwaysBlocked for 5
check OutdoorVenueWithoutMitigationAlwaysBlocked for 5
check AgentCommissionNeverRecognizesGrossRevenue for 5
check BenchmarkVenueNeverSellable for 5
check VoucherAlwaysRecognizedAsDeferredLiability for 5

/* ---------- Satisfiability Witness (Proves Rules Are Not Vacuously Unsatisfiable) ---------- */

pred GeneralConsumerCanBuyPetAndWellnessAndVenueBundle {
  some m1: MerchandiseLine |
    some m1.sellable and m1.audience = GeneralConsumer and m1.category = CM09_PetFoodCareGoods and m1.channel = OnlineDelivery
  some m2: MerchandiseLine |
    some m2.sellable and m2.audience = GeneralConsumer and m2.category = CM10_WellnessSupplementRecovery
  some v: VenueLine |
    some v.sellable and v.audience = GeneralConsumer and v.venueCategory = VN08_ConvenienceCarePet and v.weather = IndoorAllWeather
}

run GeneralConsumerCanBuyPetAndWellnessAndVenueBundle for 5
