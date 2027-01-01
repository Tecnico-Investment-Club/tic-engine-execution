from brokers.base import BaseBroker,BrokerError
from config.settings import StrategyConfig
from config.asset_mapper import AssetMapper
from core.models.portfolio import Portfolio
from alpaca.trading.client import TradingClient
from core.models.position import Position
from decimal import Decimal
from alpaca.trading.models import Position as AlpacaPosition
from datetime import datetime,timezone
from alpaca.trading.models import TradeAccount
from alpaca.common.exceptions import APIError
from core.models.order import Order
from alpaca.trading.enums import OrderSide as AlpacaOrderSide
from alpaca.trading.enums import TimeInForce
from alpaca.trading.requests import MarketOrderRequest
from config.enums import OrderSide
from alpaca.data.historical import CryptoHistoricalDataClient
from alpaca.data.requests import CryptoLatestTradeRequest


class AlpacaBroker(BaseBroker):
    def __init__(self,strategy_config:StrategyConfig,asset_mapper:AssetMapper):
        self.strategy_config = strategy_config
        self.asset_mapper = asset_mapper
        self.trading_client = TradingClient(api_key=self.strategy_config.api_key,
                                            secret_key=self.strategy_config.api_secret,
                                            paper=self.strategy_config.is_paper)

        self.historical_client = CryptoHistoricalDataClient(api_key=self.strategy_config.api_key,
                                                            secret_key=self.strategy_config.api_secret,
                                                            )        
    

    def get_portfolio(self)->Portfolio:
        try:
            account = self.trading_client.get_account()
            all_positions = self.trading_client.get_all_positions()

            positions = {}
            for position in all_positions:
                if not isinstance(position,AlpacaPosition): #type checker complains,get_all_positions can give object RawData which fails when accessing attributes
                    continue
                position.symbol = self.convert_from_no_slash(position.symbol)
                asset_id = self.asset_mapper.to_internal_asset(position.symbol,self.strategy_config.broker)
                
                #position can give back market_value = None, which will fail on Decimal
                if position.market_value is not None:
                    positions[asset_id] = Position(
                            uid=str(position.asset_id),
                            symbol=asset_id,
                            quantity=Decimal(position.qty),
                            market_value_usd=Decimal(position.market_value)
                            )
                else:
                    positions[asset_id] = Position(
                            uid=str(position.asset_id),
                            symbol=asset_id,
                            quantity=Decimal(position.qty),
                            market_value_usd=Decimal("0") #assuming that a position having a market value of "None" is equal to 0. 
                            )
            if not isinstance(account,TradeAccount):
                raise BrokerError("wasnt able to fecth account")
            cash = account.cash
            current_time = datetime.now(tz=timezone.utc)

            portfolio = Portfolio(
                    cash=Decimal(str(cash)),
                    positions=positions,
                    timestamp=current_time
                    )

            return portfolio
        
        except (APIError, ValueError,TypeError) as error:
            raise BrokerError("failed to get the alpaca portfolio") from error


    
    def submit_order(self,order:Order)->None:
        symbol = self.asset_mapper.to_broker_symbol(order.asset,"alpaca")

        if order.close_position == True:
            s = symbol[:-4]
            e = symbol[-3:] #taking out the slash
            symbol = s + e
            self.trading_client.close_position(symbol)
            return 

        
        if order.side == OrderSide.BUY:
            alpaca_side = AlpacaOrderSide.BUY
        else:
            alpaca_side = AlpacaOrderSide.SELL


        
        request = MarketOrderRequest(
                symbol=symbol,
                notional=round(order.notional,2),
                side=alpaca_side,
                time_in_force=TimeInForce.GTC
                )

        self.trading_client.submit_order(request)



    def submit_orders(self,orders:list[Order])->list[Order] |None: #the failed ones
        failed_orders = []
        for order in orders:
            try:
                self.submit_order(order)
            except (APIError,ValueError,TypeError,BrokerError):
                failed_orders.append(order)
        return failed_orders


    def cancel_open_orders(self) -> None:
        try:
            cancel_answer = self.trading_client.cancel_orders()
        except (APIError,ValueError,TypeError,BrokerError) as error:
            raise BrokerError(f"failed to cancel orders in alpaca") from error



    def get_current_prices(self, asset_ids: list[str]) -> dict[str, Decimal]:
        try:
            symbols = []
            for asset_id in asset_ids:
                symbols.append(self.asset_mapper.to_broker_symbol(asset_id,"alpaca"))
            request = CryptoLatestTradeRequest(symbol_or_symbols=symbols)
            
            latest_trades = self.historical_client.get_crypto_latest_trade(request)
            
            prices = {}
            for symbol , trade in latest_trades.items():
                symbol = self.asset_mapper.to_internal_asset(symbol,"alpaca")
                prices[symbol] = Decimal(str(trade.price))
            
            return prices
        except (APIError,ValueError,TypeError) as error:
            raise BrokerError("Could not get latest prices from alpaca") from error


    def convert_from_no_slash(self,symbol:str)->str:
        usd = symbol[-3:]
        asset = symbol[:-3]
        final = asset + "/" +usd
        return final








