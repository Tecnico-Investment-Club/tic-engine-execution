from core.models.portfolio import Portfolio
from core.models.weights import Weights
from core.models.order import Order
from core.models.position import Position
from decimal import Decimal
from config.enums import OrderSide

class Rebalancer():
    def __init__(self):
        pass

    @staticmethod
    def rebalance(portfolio:Portfolio,target_weigts:Weights)->list[Order]:
        total_capital = portfolio.cash
        for position in portfolio.positions.values():
            total_capital += position.market_value_usd

        sell_list_close = []
        #in the case of the ones that we have but target does not, highest priority sell first, sell them all  
        for symbol in portfolio.positions.keys():
            if symbol not in target_weigts.weights.keys():
                sell_close_order = Order(
                        asset=symbol,
                        notional=Decimal(0),
                        side=OrderSide.SELL,
                        close_position=True
                        )
                sell_list_close.append(sell_close_order)


        #now find the delta
        
        ###i will iterate over both dictionaries multiple times, to separeate things and hoppefully make things more readable
        ###of course it doesnt affet overall complexity but still multiplies the constant by atleast aroun 4x, i can change it in the end, making it all into one loop 
        ###iterating only one time, if it is needede


        



        

        

