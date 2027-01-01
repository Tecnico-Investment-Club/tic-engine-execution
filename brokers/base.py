from abc import ABC, abstractmethod
from core.models.portfolio import Portfolio
from core.models.order import Order
from decimal import Decimal

class BaseBroker(ABC):

    @abstractmethod
    def get_portfolio(self)->Portfolio:
        pass


    @abstractmethod
    def submit_orders(self,orders:list[Order])->list[Order] | None: #so we receive info on what went right
        pass

    
    @abstractmethod
    def cancel_open_orders(self)->None:
        pass


    @abstractmethod
    def get_current_prices(self,asset_ids:list[str])->dict[str,Decimal]:
        pass



class BrokerError(Exception):
    pass
