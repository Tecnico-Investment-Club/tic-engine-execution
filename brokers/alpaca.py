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



class AlpacaBroker(BaseBroker):
    def __init__(self,strategy_config:StrategyConfig,asset_mapper:AssetMapper):
        self.strategy_config = strategy_config
        self.asset_mapper = asset_mapper
        self.trading_client = TradingClient(api_key=self.strategy_config.api_key,
                                            secret_key=self.strategy_config.api_secret,
                                            paper=self.strategy_config.is_paper)

        
    

    def get_portfolio(self)->Portfolio:
        try:
            account = self.trading_client.get_account()
            all_positions = self.trading_client.get_all_positions()

            positions = {}
            for position in all_positions:
                if not isinstance(position,AlpacaPosition): #type checker complains,get_all_positions can give object RawData which fails when accessing attributes
                    continue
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
