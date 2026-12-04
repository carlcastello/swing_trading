import asyncio
from datetime import datetime
from decimal import Decimal
from typing import Callable, Optional

from ib_async import IB
from ib_async import Order as IbAsynceOrder
from ib_async import RealTimeBarList, Stock, Ticker, Trade

from ..datatypes.contract import Contract, Currency, Exchange
from ..datatypes.historical_bars import (GetHistoricalBarsRequest,
                                         GetHistoricalBarsResponse)
from ..datatypes.market_data import MarketData
from ..datatypes.order_status import OrderStatus
from ..datatypes.place_order import Order, OrderRole, OrderType
from ..datatypes.real_time_bars import RealTimeBar, RealTimeBars
from ..settings import TWS_HOST, TWS_PORT
from ..transformers import contract__to__stock, historical_bars__to__response
from .base import IBAsyncClient

MarketDataCallback = Callable[[Contract, MarketData], None]


class AsyncTwsClient(IBAsyncClient):
    def __init__(self, client_id: int) -> None:
        self._client_id = client_id
        self._client = IB()
        self._connect_lock = asyncio.Lock()
        self._market_data_subscriptions: dict[
            int,
            tuple[Ticker, Contract, MarketDataCallback],
        ] = {}
        self._client.pendingTickersEvent += self._on_pending_tickers

    def _on_pending_tickers(self, tickers: set[Ticker]) -> None:
        for ticker in tickers:
            subscription = self._market_data_subscriptions.get(id(ticker))
            if subscription is None:
                continue
            if ticker.time is None:
                continue

            _, contract, callback_function = subscription
            callback_function(
                contract,
                MarketData(
                    timestamp=ticker.time,
                    bid=ticker.bid,
                    bid_size=ticker.bidSize,
                    ask=ticker.ask,
                    ask_size=ticker.askSize,
                    last=ticker.last,
                    last_size=ticker.lastSize,
                    volume=ticker.volume,
                    high=ticker.high,
                    low=ticker.low,
                    close=ticker.close,
                ),
            )

    async def connect(self):
        async with self._connect_lock:
            if self._client.isConnected():
                return

            await self._client.connectAsync(
                host=TWS_HOST,
                port=TWS_PORT,
                clientId=self._client_id,
            )

    async def ensure_connected(self):
        if not self._client.isConnected():
            await self.connect()

    async def subscribe_market_data(
        self,
        contract: Contract,
        callback_function: MarketDataCallback,
        on_error_function: Optional[Callable] = None
    ) -> None:
        await self.ensure_connected()

        if on_error_function:
            self._client.errorEvent += on_error_function

        self._client.reqMarketDataType(3)  # delayed

        ticker = self._client.reqMktData(
            contract=contract__to__stock(contract),
            genericTickList="",
            snapshot=False,
            regulatorySnapshot=False,
        )

        self._market_data_subscriptions[id(ticker)] = (
            ticker,
            contract,
            callback_function,
        )

    # async def subscribe_real_time_bars(self, contract: Contract, callback_function: Callable[[RealTimeBars, bool], None]) -> None:
    #     await self.ensure_connected()

    #     def callback_function_wrapper(real_time_bars: RealTimeBarList, has_new_bar: bool) -> None:
    #         callback_function(
    #             RealTimeBars(
    #                 request_id=real_time_bars.reqId,
    #                 contract=Contract(
    #                     symbol=real_time_bars.contract.symbol,
    #                     exchange=Exchange(real_time_bars.contract.exchange),
    #                     currency=Currency(real_time_bars.contract.currency)
    #                 ),
    #                 what_to_show=real_time_bars.whatToShow,
    #                 use_rth=real_time_bars.useRTH,
    #                 bar_size=real_time_bars.barSize,
    #                 bars=[
    #                     RealTimeBar(
    #                         timestamp=bar.time,
    #                         open=bar.open_,
    #                         high=bar.high,
    #                         low=bar.low,
    #                         close=bar.close,
    #                         volume=bar.volume
    #                     )
    #                     for bar in real_time_bars
    #                 ]
    #             ),
    #             has_new_bar
    #         )

    #     bars = self._client.reqRealTimeBars(
    #         contract=contract__to__stock(contract=contract),
    #         barSize=5,
    #         whatToShow="TRADES",
    #         useRTH=False
    #     )

    #     bars.updateEvent += callback_function_wrapper

    async def subscribe_order_status_updates(
        self,
        callback_function: Callable[[OrderStatus], None],
    ) -> None:
        await self.ensure_connected()

        def callback_function_wrapper(trade: Trade) -> None:
            callback_function(
                OrderStatus(
                    order_id=getattr(trade.order, "orderId", 0),
                    order_reference=trade.order.orderRef,
                    status=trade.orderStatus.status,
                    filled=trade.orderStatus.filled,
                    remaining=trade.orderStatus.remaining,
                    avg_fill_price=trade.orderStatus.avgFillPrice,
                    last_fill_price=trade.orderStatus.lastFillPrice,
                    permanent_id=trade.orderStatus.permId,
                    parent_id=trade.orderStatus.parentId,
                    client_id=trade.orderStatus.clientId,
                    why_held=trade.orderStatus.whyHeld,
                    mkt_cap_price=trade.orderStatus.mktCapPrice,
                )
            )

        self._client.orderStatusEvent += callback_function_wrapper

    async def place_orders(self, contract: Contract, orders: list[Order]):
        await self.ensure_connected()

        def sort_orders(orders: list[Order]) -> list[Order]:
            order_sorter = {
                enum: i for i, enum in
                enumerate(
                    [
                        OrderRole.ENTRY,
                        OrderRole.TAKE_PROFIT,
                        OrderRole.STOP,
                        OrderRole.TIMED_EXIT,
                    ]
                )
            }

            orders.sort(key=lambda order: order_sorter[order.role])
            return orders

        orders = sort_orders(orders=orders)

        request_id = self._client.client.getReqId()

        ib_async_orders = []
        stock = contract__to__stock(contract=contract)

        for index, order in enumerate(orders):
            order_id = request_id + index
            parent_id = 0 if index == 0 else request_id

            if order.order_type == OrderType.LIMIT:
                ib_async_orders.append(
                    IbAsynceOrder(
                        orderType=OrderType.LIMIT.value,
                        action=order.action.value,
                        totalQuantity=order.quantity,
                        lmtPrice=order.limit_price,
                        parentId=parent_id,
                        orderId=order_id,
                        orderRef=str(order.order_reference),
                        transmit=order.transmit,
                        tif=order.tif.value,
                        goodTillDate=order.good_till_date.strftime(
                            "%Y%m%d %H:%M:%S US/Eastern"
                        ) if order.good_till_date else ""
                    )
                )
            elif order.order_type == OrderType.STOP:
                ib_async_orders.append(
                    IbAsynceOrder(
                        orderType=OrderType.STOP.value,
                        action=order.action.value,
                        totalQuantity=order.quantity,
                        auxPrice=order.aux_price,
                        parentId=parent_id,
                        orderId=order_id,
                        orderRef=str(order.order_reference),
                        transmit=order.transmit,
                        tif=order.tif.value,
                        goodTillDate=order.good_till_date.strftime(
                            "%Y%m%d %H:%M:%S US/Eastern"
                        ) if order.good_till_date else ""
                    )
                )
            elif order.order_type == OrderType.MARKET:
                ib_async_orders.append(
                    IbAsynceOrder(
                        orderType=OrderType.MARKET.value,
                        action=order.action.value,
                        totalQuantity=order.quantity,
                        parentId=parent_id,
                        orderId=order_id,
                        orderRef=str(order.order_reference),
                        transmit=order.transmit,
                        tif=order.tif.value,
                    )
                )
            else:
                raise NotImplementedError(
                    "Unsupported TWS order type: "
                    f"{order.order_type.value}"
                )

        for ib_order in ib_async_orders:
            self._client.placeOrder(
                contract=stock,
                order=ib_order
            )

    async def get_historical_bars(
        self,
        request: GetHistoricalBarsRequest,
    ) -> GetHistoricalBarsResponse:
        await self.ensure_connected()

        ib_contract = contract__to__stock(request.contract)

        bars = await self._client.reqHistoricalDataAsync(
            contract=ib_contract,
            endDateTime=request.end_datetime.strftime(
                "%Y%m%d %H:%M:%S US/Eastern"
            ),
            durationStr=request.duration,
            barSizeSetting=request.bar_size,
            whatToShow=request.what_to_show,
            useRTH=request.use_rth,
            formatDate=2,
            keepUpToDate=False,
            chartOptions=[],
        )

        return historical_bars__to__response(request, bars)
