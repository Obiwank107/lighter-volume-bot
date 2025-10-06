"""
Lighter Volume Generator Bot - Fully Configurable via .env
Target: Customizable volume in configurable timeframe
Strategy: Ultra-tight spread with all parameters in .env file
"""
import asyncio
import os
import signal
from datetime import datetime, timedelta
from dotenv import load_dotenv
import lighter
import requests
import time

load_dotenv()

class VolumeGeneratorBot:
    MARKETS = {
        0: "ETH", 1: "BTC", 2: "SOL", 3: "DOGE", 4: "1000PEPE",
        5: "WIF", 6: "WLD", 7: "XRP", 8: "LINK", 9: "AVAX"
    }

    def __init__(self):
        # ===== API Configuration =====
        self.api_key_pk = os.getenv('API_KEY_PRIVATE_KEY')
        self.account_index = int(os.getenv('ACCOUNT_INDEX', 0))
        self.api_key_index = int(os.getenv('API_KEY_INDEX', 0))
        self.base_url = os.getenv('BASE_URL', 'https://api.lighter.xyz')
        
        # ===== Market & Trading Settings =====
        self.market_index = int(os.getenv('MARKET_INDEX', 1))
        self.leverage = int(os.getenv('LEVERAGE', 10))
        self.investment = float(os.getenv('INVESTMENT_USDC', 10))
        
        # ===== Volume Target Settings =====
        self.target_volume = float(os.getenv('TARGET_VOLUME', 100000))
        self.max_loss = float(os.getenv('MAX_LOSS', 10))
        self.target_hours = int(os.getenv('TARGET_HOURS', 24))
        
        # ===== Strategy Parameters =====
        self.spread_bps = float(os.getenv('SPREAD_BPS', 2))  # 0.02% default
        self.orders_per_side = int(os.getenv('ORDERS_PER_SIDE', 10))  # 10+10 = 20 total
        self.order_size_percent = float(os.getenv('ORDER_SIZE_PERCENT', 0.1))  # 10% per order
        self.refresh_interval = float(os.getenv('REFRESH_INTERVAL', 2.0))  # 2 seconds
        
        # ===== Rate Limit Protection =====
        self.delay_between_orders = float(os.getenv('DELAY_BETWEEN_ORDERS', 0.05))  # 0.05s
        self.delay_after_cancel = float(os.getenv('DELAY_AFTER_CANCEL', 0.3))  # 0.3s
        self.status_interval = int(os.getenv('STATUS_INTERVAL', 30))  # Print every 30s
        
        # ===== Advanced Settings (Optional) =====
        self.use_post_only = os.getenv('USE_POST_ONLY', 'true').lower() == 'true'
        self.max_orders_to_place = int(os.getenv('MAX_ORDERS_TO_PLACE', 10))  # Max per side
        self.trading_fee_percent = float(os.getenv('TRADING_FEE_PERCENT', 0.0))  # 0% default (Lighter promo)
        
        # Calculate derived metrics
        self.hourly_target = self.target_volume / self.target_hours
        self.trades_needed = int(self.target_volume / 10)  # Estimate ~$10 avg trade
        self.avg_trade_size = self.target_volume / self.trades_needed
        
        # Internal tracking
        self.client = None
        self.order_index = 50000
        self.market_symbol = self.MARKETS.get(self.market_index, f"Market{self.market_index}")
        
        self.running = True
        self.active_orders = {}
        self.total_volume = 0.0
        self.total_trades = 0
        self.total_fees = 0.0
        self.session_start = None
        self.last_fill_time = time.time()
        
        # Hourly tracking
        self.current_hour_volume = 0.0
        self.current_hour_trades = 0
        self.hour_start = None
        self.hourly_stats = []

    async def init(self):
        self.client = lighter.SignerClient(
            url=self.base_url,
            private_key=self.api_key_pk,
            account_index=self.account_index,
            api_key_index=self.api_key_index
        )

        err = self.client.check_client()
        if err:
            raise Exception(f"Client error: {err}")

        self.session_start = datetime.now()
        self.hour_start = datetime.now()
        
        print(f"{'='*75}")
        print(f"🚀 VOLUME GENERATOR BOT - FULLY CONFIGURABLE")
        print(f"{'='*75}")
        print(f"Market: {self.market_symbol} (Index: {self.market_index})")
        print(f"Investment: ${self.investment:.2f} (Leverage: {self.leverage}x)")
        print(f"Effective Capital: ${self.investment * self.leverage:.2f}")
        print(f"\n🎯 TARGETS:")
        print(f"   Volume Goal: ${self.target_volume:,.0f} in {self.target_hours}h")
        print(f"   Hourly Goal: ${self.hourly_target:,.0f}")
        print(f"   Max Loss: ${self.max_loss:.2f}")
        print(f"\n⚙️  STRATEGY CONFIG (.env):")
        print(f"   Spread: {self.spread_bps/100:.3f}% ({self.spread_bps} bps)")
        print(f"   Orders: {self.orders_per_side*2} total ({self.orders_per_side} each side)")
        print(f"   Order Size: {self.order_size_percent*100:.1f}% of capital")
        print(f"   Refresh: Every {self.refresh_interval}s")
        print(f"\n🛡️  RATE LIMIT PROTECTION:")
        print(f"   Delay Between Orders: {self.delay_between_orders}s")
        print(f"   Delay After Cancel: {self.delay_after_cancel}s")
        print(f"   Max Orders/Cycle: {self.max_orders_to_place} per side")
        print(f"   Status Updates: Every {self.status_interval}s")
        print(f"\n💡 PROJECTIONS:")
        print(f"   Est. Trades Needed: ~{self.trades_needed:,}")
        print(f"   Avg Trade Size: ${self.avg_trade_size:.2f}")
        print(f"   Trading Fee: {self.trading_fee_percent}% ({'🎉 FREE TRADING!' if self.trading_fee_percent == 0 else 'Standard'})")
        print(f"   Order Type: {'POST_ONLY' if self.use_post_only else 'LIMIT'}")
        print(f"{'='*75}\n")

    async def get_orderbook(self):
        """Get current orderbook"""
        try:
            url = f"{self.base_url}/api/v1/orderBookOrders?market_id={self.market_index}&limit=10"
            response = requests.get(url, timeout=3)
            data = response.json()
            
            if 'bids' in data and 'asks' in data and data['bids'] and data['asks']:
                best_bid = float(data['bids'][0]['price'])
                best_ask = float(data['asks'][0]['price'])
                mid_price = (best_bid + best_ask) / 2
                spread_pct = ((best_ask - best_bid) / mid_price) * 100
                
                return {
                    'best_bid': best_bid,
                    'best_ask': best_ask,
                    'mid_price': mid_price,
                    'spread_pct': spread_pct
                }
            return None
        except Exception as e:
            return None

    def price_to_int(self, price_float):
        """Convert float price to int format"""
        price_str = f"{price_float:.1f}"
        price_int = int(price_str.replace(".", ""))
        return price_int

    async def calculate_order_levels(self, orderbook):
        """Calculate order levels with configurable spread"""
        mid_price = orderbook['mid_price']
        best_bid = orderbook['best_bid']
        best_ask = orderbook['best_ask']
        
        # Use configured spread
        spread = mid_price * (self.spread_bps / 10000)
        
        buy_levels = []
        sell_levels = []
        
        # Buy orders: close to best_bid
        for i in range(self.orders_per_side):
            price = best_bid - (spread * i * 0.4)
            buy_levels.append(price)
        
        # Sell orders: close to best_ask
        for i in range(self.orders_per_side):
            price = best_ask + (spread * i * 0.4)
            sell_levels.append(price)
        
        return buy_levels, sell_levels

    async def place_order(self, price, is_ask, size):
        """Place single order with configured settings"""
        try:
            price_int = self.price_to_int(price)
            base_amount = int(size * 1e8)
            
            # Use configured order type
            time_in_force = (
                lighter.SignerClient.ORDER_TIME_IN_FORCE_POST_ONLY 
                if self.use_post_only 
                else lighter.SignerClient.ORDER_TIME_IN_FORCE_GOOD_TILL_CANCEL
            )
            
            tx, tx_hash, err = await self.client.create_order(
                market_index=self.market_index,
                client_order_index=self.order_index,
                base_amount=base_amount,
                price=price_int,
                is_ask=is_ask,
                order_type=lighter.SignerClient.ORDER_TYPE_LIMIT,
                time_in_force=time_in_force,
                reduce_only=False,
                trigger_price=0
            )
            
            if not err:
                self.active_orders[self.order_index] = {
                    'price': price,
                    'is_ask': is_ask,
                    'size': size,
                    'timestamp': time.time()
                }
                self.order_index += 1
                return True
            else:
                self.order_index += 1
                return False
                
        except Exception as e:
            self.order_index += 1
            return False

    async def cancel_all_orders(self):
        """Cancel all active orders"""
        try:
            auth_token, err = self.client.create_auth_token_with_expiry()
            if err:
                return
            
            url = f"{self.base_url}/api/v1/accountActiveOrders?account_index={self.account_index}&market_id={self.market_index}"
            headers = {"Authorization": auth_token}
            response = requests.get(url, headers=headers, timeout=5)
            data = response.json()
            
            if 'orders' in data:
                for order in data['orders']:
                    try:
                        client_order_index = int(order.get('clientOrderIndex', 0))
                        if client_order_index > 0:
                            await self.client.cancel_order(
                                market_index=self.market_index,
                                client_order_index=client_order_index
                            )
                            await asyncio.sleep(0.03)
                    except:
                        pass
                        
        except Exception as e:
            pass

    async def refresh_orders(self):
        """Main order refresh loop - Fully configurable"""
        print(f"🔄 Starting order refresh ({self.refresh_interval}s cycles, {self.max_orders_to_place*2} orders/cycle)...\n")
        
        cycle = 0
        last_status_time = time.time()
        
        while self.running:
            try:
                cycle += 1
                cycle_start = time.time()
                
                # Get orderbook
                orderbook = await self.get_orderbook()
                if not orderbook:
                    await asyncio.sleep(self.refresh_interval)
                    continue
                
                # Cancel existing orders
                await self.cancel_all_orders()
                await asyncio.sleep(self.delay_after_cancel)
                
                # Calculate levels
                buy_levels, sell_levels = await self.calculate_order_levels(orderbook)
                
                # Calculate order size
                coin_size = (self.investment * self.leverage * self.order_size_percent) / orderbook['mid_price']
                
                # Place buy orders (limited by max_orders_to_place)
                placed_buy = 0
                for price in buy_levels[:self.max_orders_to_place]:
                    if await self.place_order(price, False, coin_size):
                        placed_buy += 1
                    await asyncio.sleep(self.delay_between_orders)
                
                # Place sell orders (limited by max_orders_to_place)
                placed_sell = 0
                for price in sell_levels[:self.max_orders_to_place]:
                    if await self.place_order(price, True, coin_size):
                        placed_sell += 1
                    await asyncio.sleep(self.delay_between_orders)
                
                # Estimate fills
                estimated_fills = max(0, (self.max_orders_to_place - placed_buy) + (self.max_orders_to_place - placed_sell))
                
                if estimated_fills > 0:
                    fill_volume = estimated_fills * coin_size * orderbook['mid_price']
                    self.total_volume += fill_volume
                    self.current_hour_volume += fill_volume
                    self.total_trades += estimated_fills
                    self.current_hour_trades += estimated_fills
                    
                    # Calculate fees (use configured fee %)
                    trade_fees = fill_volume * (self.trading_fee_percent / 100)
                    self.total_fees += trade_fees
                
                # Print status at configured interval
                if time.time() - last_status_time >= self.status_interval:
                    await self.print_status(orderbook, placed_buy, placed_sell)
                    last_status_time = time.time()
                
                # Hour rollover
                if (datetime.now() - self.hour_start).total_seconds() >= 3600:
                    self.hourly_stats.append({
                        'volume': self.current_hour_volume,
                        'trades': self.current_hour_trades
                    })
                    print(f"\n⏰ HOUR {len(self.hourly_stats)} COMPLETE:")
                    print(f"   Volume: ${self.current_hour_volume:,.0f}")
                    print(f"   Trades: {self.current_hour_trades:,}")
                    print(f"   Target: ${self.hourly_target:,.0f}")
                    print(f"   Status: {'✅ ON TRACK' if self.current_hour_volume >= self.hourly_target * 0.8 else '⚠️  BEHIND'}\n")
                    
                    self.current_hour_volume = 0.0
                    self.current_hour_trades = 0
                    self.hour_start = datetime.now()
                
                # Safety check - only if fees are actually charged
                if self.trading_fee_percent > 0 and self.total_fees >= self.max_loss:
                    print(f"\n🛑 MAX LOSS REACHED: ${self.total_fees:.2f}")
                    self.running = False
                    break
                
                # Sleep to maintain configured interval
                cycle_time = time.time() - cycle_start
                sleep_time = max(0, self.refresh_interval - cycle_time)
                await asyncio.sleep(sleep_time)
                
            except Exception as e:
                print(f"⚠️  Cycle error: {e}")
                await asyncio.sleep(self.refresh_interval)

    async def print_status(self, orderbook, placed_buy, placed_sell):
        """Print status update"""
        runtime = datetime.now() - self.session_start
        hours_run = runtime.total_seconds() / 3600
        
        # Rates
        volume_rate = self.total_volume / max(hours_run, 0.01)
        trade_rate = self.total_trades / max(hours_run, 0.01)
        
        # Projections
        projected = volume_rate * self.target_hours
        progress_pct = (self.total_volume / self.target_volume) * 100
        
        # Time remaining
        time_remaining = timedelta(hours=self.target_hours) - runtime
        hours_left = time_remaining.total_seconds() / 3600
        
        # Required rate
        volume_left = self.target_volume - self.total_volume
        required_rate = volume_left / max(hours_left, 0.01) if hours_left > 0 else 0
        
        print(f"{'='*75}")
        print(f"⏱️  {str(runtime).split('.')[0]} elapsed | {max(0, hours_left):.1f}h remaining | Price: ${orderbook['mid_price']:,.2f}")
        print(f"📊 Orders: {placed_buy} BUY + {placed_sell} SELL | Market Spread: {orderbook['spread_pct']:.3f}%")
        print(f"\n💰 VOLUME PROGRESS:")
        print(f"   Current: ${self.total_volume:,.0f} / ${self.target_volume:,.0f} ({progress_pct:.1f}%)")
        print(f"   This Hour: ${self.current_hour_volume:,.0f} / ${self.hourly_target:,.0f}")
        print(f"   Trades: {self.total_trades:,} ({trade_rate:.0f}/hour)")
        print(f"\n📈 PERFORMANCE:")
        print(f"   Current Rate: ${volume_rate:,.0f}/hour")
        print(f"   {self.target_hours}h Projection: ${projected:,.0f}")
        print(f"   Required Rate: ${required_rate:,.0f}/hour")
        print(f"   Status: {'✅ ON TRACK' if volume_rate >= required_rate * 0.9 else '⚠️  NEED TO SPEED UP'}")
        print(f"\n💸 COSTS:")
        if self.trading_fee_percent == 0:
            print(f"   🎉 FREE TRADING - No fees!")
            print(f"   Actual Loss: ${self.total_fees:.2f} (from slippage/spread)")
            print(f"   Max Budget: ${self.max_loss:.2f}")
        else:
            print(f"   Fees Paid: ${self.total_fees:.2f} / ${self.max_loss:.2f}")
            print(f"   Budget Left: ${self.max_loss - self.total_fees:.2f}")
            print(f"   Fee %: {(self.total_fees/max(self.total_volume, 1))*100:.3f}%")
        print(f"{'='*75}\n")

    def stop_bot(self, signum=None, frame=None):
        """Stop bot gracefully"""
        print(f"\n⏹️  STOPPING BOT...")
        self.running = False

    async def run(self):
        """Main execution"""
        signal.signal(signal.SIGINT, self.stop_bot)
        
        try:
            await self.init()
            await self.refresh_orders()
            
        except KeyboardInterrupt:
            self.stop_bot()
        except Exception as e:
            print(f"❌ Fatal Error: {e}")
            import traceback
            traceback.print_exc()
        finally:
            # Cleanup
            print("\n🧹 Cleaning up...")
            await self.cancel_all_orders()
            
            # Final report
            runtime = datetime.now() - self.session_start
            hours_run = runtime.total_seconds() / 3600
            
            print(f"\n{'='*75}")
            print(f"📊 FINAL REPORT")
            print(f"{'='*75}")
            print(f"Runtime: {str(runtime).split('.')[0]} ({hours_run:.2f} hours)")
            print(f"\n💰 VOLUME:")
            print(f"   Total: ${self.total_volume:,.2f}")
            print(f"   Target: ${self.target_volume:,.0f}")
            print(f"   Achievement: {(self.total_volume/self.target_volume)*100:.1f}%")
            print(f"   Hourly Avg: ${self.total_volume/max(hours_run,0.01):,.0f}/hour")
            print(f"\n📈 TRADES:")
            print(f"   Total: {self.total_trades:,}")
            print(f"   Avg/Hour: {self.total_trades/max(hours_run,0.01):.0f}")
            print(f"   Avg Size: ${self.total_volume/max(self.total_trades,1):.2f}")
            print(f"\n💸 COSTS:")
            if self.trading_fee_percent == 0:
                print(f"   🎉 FREE TRADING - No fees charged!")
                print(f"   Actual Loss: ${self.total_fees:.2f} (spread/slippage only)")
                print(f"   Max Budget: ${self.max_loss:.2f}")
                print(f"   Used: {(self.total_fees/self.max_loss)*100:.1f}%")
            else:
                print(f"   Fees: ${self.total_fees:.2f}")
                print(f"   Budget: ${self.max_loss:.2f}")
                print(f"   Used: {(self.total_fees/self.max_loss)*100:.1f}%")
            print(f"\n✅ EFFICIENCY:")
            if self.total_fees > 0:
                print(f"   Volume/$1 Loss: ${self.total_volume/max(self.total_fees,0.01):,.0f}")
                print(f"   Loss %: {(self.total_fees/max(self.total_volume,1))*100:.3f}%")
            else:
                print(f"   🎉 ZERO FEES - Pure volume generation!")
                print(f"   Loss from spread only: ${self.total_fees:.2f}")
            print(f"{'='*75}\n")
            
            if self.client:
                await self.client.close()
            
            print("👋 Bot stopped\n")

if __name__ == "__main__":
    bot = VolumeGeneratorBot()
    asyncio.run(bot.run())