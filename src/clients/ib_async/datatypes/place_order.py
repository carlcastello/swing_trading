from dataclasses import dataclass

from decimal import Decimal
from typing import Optional
from datetime import datetime

from enum import Enum, unique

from uuid import UUID


@unique
class OrderRole(Enum):
    ENTRY = "ENTRY"
    TAKE_PROFIT = "TAKE_PROFIT"
    STOP = "STOP"
    TIMED_EXIT = "TIMED_EXIT"


@unique
class OrderAction(Enum):
    BUY = "BUY"
    SELL = "SELL"


@unique
class OrderType(Enum):
    LIMIT = 'LMT'
    MARKET = 'MKT'
    STOP = 'STP'
    STOP_LIMIT = 'STOP_LIMIT'
    MID_PRICE = 'MIDPRICE'
    TRAILING_ORDER = 'TRAIL'
    TRAILING_LIMIT = 'TRAILLMT'


@unique
class OrderTIF(Enum):
    DAY = 'DAY'
    GTC = 'GTC'
    GTD = 'GTD'
    OPG = 'OPG'
    IOC = 'IOC'
    FOK = 'FOK'
    GTX = 'GTX'
    GTT = 'GTT'


@dataclass
class Order:
    # orderId: int = 0
    # clientId: int = 0
    # permId: int = 0
    role: OrderRole
    action: OrderAction
    quantity: float
    order_type: OrderType
    limit_price: Optional[Decimal]
    aux_price: Optional[Decimal]
    tif: OrderTIF
    # activeStartTime: str = ""
    # activeStopTime: str = ""
    # ocaGroup: str = ""
    # ocaType: int = 0
    order_reference: UUID
    transmit: bool
    # parentId: int = 0
    # blockOrder: bool = False
    # sweepToFill: bool = False
    # displaySize: int = 0
    # triggerMethod: int = 0
    # outsideRth: bool = False
    # hidden: bool = False
    # goodAfterTime: str = ""
    good_till_date: Optional[datetime]
    # rule80A: str = ""
    # allOrNone: bool = False
    # minQty: int = UNSET_INTEGER
    # percentOffset: float | Decimal = UNSET_DOUBLE
    # overridePercentageConstraints: bool = False
    # trailStopPrice: float | Decimal = UNSET_DOUBLE
    # trailingPercent: float | Decimal = UNSET_DOUBLE
    # faGroup: str = ""
    # faProfile: str = ""  # obsolete
    # faMethod: str = ""
    # faPercentage: str = ""
    # designatedLocation: str = ""
    # openClose: str = "O"
    # origin: int = 0
    # shortSaleSlot: int = 0
    # exemptCode: int = -1
    # discretionaryAmt: float = 0.0
    # eTradeOnly: bool = False
    # firmQuoteOnly: bool = False
    # nbboPriceCap: float | Decimal = UNSET_DOUBLE
    # optOutSmartRouting: bool = False
    # auctionStrategy: int = 0
    # startingPrice: float | Decimal = UNSET_DOUBLE
    # stockRefPrice: float | Decimal = UNSET_DOUBLE
    # delta: float | Decimal = UNSET_DOUBLE
    # stockRangeLower: float | Decimal = UNSET_DOUBLE
    # stockRangeUpper: float | Decimal = UNSET_DOUBLE
    # randomizePrice: bool = False
    # randomizeSize: bool = False
    # volatility: float | Decimal = UNSET_DOUBLE
    # volatilityType: int = UNSET_INTEGER
    # deltaNeutralOrderType: str = ""
    # deltaNeutralAuxPrice: float | Decimal = UNSET_DOUBLE
    # deltaNeutralConId: int = 0
    # deltaNeutralSettlingFirm: str = ""
    # deltaNeutralClearingAccount: str = ""
    # deltaNeutralClearingIntent: str = ""
    # deltaNeutralOpenClose: str = ""
    # deltaNeutralShortSale: bool = False
    # deltaNeutralShortSaleSlot: int = 0
    # deltaNeutralDesignatedLocation: str = ""
    # continuousUpdate: bool = False
    # referencePriceType: int = UNSET_INTEGER
    # basisPoints: float | Decimal = UNSET_DOUBLE
    # basisPointsType: int = UNSET_INTEGER
    # scaleInitLevelSize: int = UNSET_INTEGER
    # scaleSubsLevelSize: int = UNSET_INTEGER
    # scalePriceIncrement: float | Decimal = UNSET_DOUBLE
    # scalePriceAdjustValue: float | Decimal = UNSET_DOUBLE
    # scalePriceAdjustInterval: int = UNSET_INTEGER
    # scaleProfitOffset: float | Decimal = UNSET_DOUBLE
    # scaleAutoReset: bool = False
    # scaleInitPosition: int = UNSET_INTEGER
    # scaleInitFillQty: int = UNSET_INTEGER
    # scaleRandomPercent: bool = False
    # scaleTable: str = ""
    # hedgeType: str = ""
    # hedgeParam: str = ""
    # account: str = ""
    # settlingFirm: str = ""
    # clearingAccount: str = ""
    # clearingIntent: str = ""
    # algoStrategy: str = ""
    # algoParams: list[TagValue] = field(default_factory=list)
    # smartComboRoutingParams: list[TagValue] = field(default_factory=list)
    # algoId: str = ""
    # whatIf: bool = False
    # notHeld: bool = False
    # solicited: bool = False
    # modelCode: str = ""
    # orderComboLegs: list[OrderComboLeg] = field(default_factory=list)
    # orderMiscOptions: list[TagValue] = field(default_factory=list)
    # referenceContractId: int = 0
    # peggedChangeAmount: float = 0.0
    # isPeggedChangeAmountDecrease: bool = False
    # referenceChangeAmount: float = 0.0
    # referenceExchangeId: str = ""
    # adjustedOrderType: str = ""
    # triggerPrice: Optional[Union[float, Decimal]] = UNSET_DOUBLE
    # adjustedStopPrice: float | Decimal = UNSET_DOUBLE
    # adjustedStopLimitPrice: float | Decimal = UNSET_DOUBLE
    # adjustedTrailingAmount: float | Decimal = UNSET_DOUBLE
    # adjustableTrailingUnit: int = 0
    # lmtPriceOffset: float | Decimal = UNSET_DOUBLE
    # conditions: list[OrderCondition] = field(default_factory=list)
    # conditionsCancelOrder: bool = False
    # conditionsIgnoreRth: bool = False
    # extOperator: str = ""
    # softDollarTier: SoftDollarTier = field(default_factory=SoftDollarTier)
    # cashQty: float | Decimal = UNSET_DOUBLE
    # mifid2DecisionMaker: str = ""
    # mifid2DecisionAlgo: str = ""
    # mifid2ExecutionTrader: str = ""
    # mifid2ExecutionAlgo: str = ""
    # dontUseAutoPriceForHedge: bool = False
    # isOmsContainer: bool = False
    # discretionaryUpToLimitPrice: bool = False
    # autoCancelDate: str = ""
    # filledQuantity: float | Decimal = UNSET_DOUBLE
    # refFuturesConId: int = 0
    # autoCancelParent: bool = False
    # shareholder: str = ""
    # imbalanceOnly: bool = False
    # routeMarketableToBbo: bool = False
    # parentPermId: int = 0
    # usePriceMgmtAlgo: bool = False
    # duration: int = UNSET_INTEGER
    # postToAts: int = UNSET_INTEGER
    # advancedErrorOverride: str = ""
    # manualOrderTime: str = ""
    # minTradeQty: int = UNSET_INTEGER
    # minCompeteSize: int = UNSET_INTEGER
    # competeAgainstBestOffset: float | Decimal = UNSET_DOUBLE
    # midOffsetAtWhole: float | Decimal = UNSET_DOUBLE
    # midOffsetAtHalf: float | Decimal = UNSET_DOUBLE


# @dataclass
# class LimitOrder(Order):
#     order_type: OrderType = OrderType.LIMIT


# @dataclass
# class StopOrder(Order):
#     order_type: OrderType = OrderType.STOP
