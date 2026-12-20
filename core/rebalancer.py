from core.models.portfolio import Portfolio
from core.models.weights import Weights
from core.models.order import Order
from core.models.position import Position
from decimal import Decimal
from config.enums import OrderSide

MIN_ORDER_USD = Decimal("0.001") #this will of course come from another place, its done in the previous issue, but then we just figure out a way to put it in here
                                #should be easy, maybe just pass it in as an arg to the Rebalancer

class Rebalancer():
    def __init__(self,min_order_usd):
        self.min_order_usd = min_order_usd
        

    def rebalance(self,portfolio:Portfolio,target_weigts:Weights)->list[Order]:
        total_capital = portfolio.cash
        for position in portfolio.positions.values():
            total_capital += position.market_value_usd

        sell_list_close = []
        #in the case of the ones that we have but target does not, highest priority sell first, sell them all  
        for symbol in portfolio.positions.keys():
            if symbol not in target_weigts.weights.keys() or target_weigts.weights[symbol] == 0: #short circuit, this wont ever crash
                value_to_sell = portfolio.positions[symbol].market_value_usd
                sell_close_order = Order(
                        asset=symbol,
                        notional=Decimal(value_to_sell), #not sure of what to put here,could just put the total value to sell, maybe though it went againts the "sell" everything of close_position. maybe it will be dealt with seperatly...?
                        side=OrderSide.SELL,
                        close_position=True
                        )
                sell_list_close.append(sell_close_order)
                

        #now find the delta
        
        ###i will iterate over both dictionaries multiple times, to separeate things and hoppefully make things more readable
        ###of course it doesnt affet overall complexity but still multiplies the constant by atleast aroun 4x, i can change it in the end, making it all into one loop 
        ###iterating only one time, if it is needede
        deltas_to_sell = []
        deltas_to_buy = []
        for symbol in portfolio.positions.keys():
            try:
                target_percentage_of_this_symbol = target_weigts.weights[symbol]
                if target_percentage_of_this_symbol == 0:
                    continue #so it doesnt catch twice,its already covering this case in the first looph
            except KeyError:
                continue

            value_current_symbol_total_capitalization = portfolio.positions[symbol].market_value_usd

            if total_capital != 0: #just so my type checker shuts up
                percentage_current_symbol = value_current_symbol_total_capitalization / total_capital
            else:
                raise ValueError("total capital cannot be zero")

            
            delta_percentage = target_percentage_of_this_symbol - percentage_current_symbol
            delta_in_value = delta_percentage * total_capital


            if delta_in_value < 0:
                delta_in_value *= -1
                sell_order = Order(
                        asset=symbol,
                        notional=Decimal(delta_in_value),
                        side=OrderSide.SELL
                        )

                #check for the min order
                if sell_order.notional >= self.min_order_usd:
                    deltas_to_sell.append(sell_order)

            elif delta_in_value > 0:
                buy_order = Order(
                        asset=symbol,
                        notional=Decimal(delta_in_value),
                        side=OrderSide.BUY
                        )
                
                if buy_order.notional >= self.min_order_usd:
                    deltas_to_buy.append(buy_order)
                    #still don't know what to do if the order has a delta bellow the threshould, do we just ignore it? and wait for the next "update" that the strategies send, and try to see if there the
                    #difference is big enough to pass the test?


        #now lastly the ones that are in weights but not in current
        for symbol in target_weigts.weights.keys():
            if symbol in portfolio.positions.keys():
                continue
            
            delta_to_buy = target_weigts.weights[symbol] * total_capital
            buy_order = Order(
                    asset=symbol,
                    notional=Decimal(delta_to_buy),
                    side=OrderSide.BUY
                    )
            if buy_order.notional >= self.min_order_usd:
                deltas_to_buy.append(buy_order)


        final_list_orders = sell_list_close + deltas_to_sell + deltas_to_buy
        return final_list_orders



        



        

        

