# Lighter Volume Bot

Automated volume generation bot for Lighter - a high-performance decentralized perpetual exchange with zero trading fees.

## Features

- Zero trading fees (0% maker/taker on Lighter)
- Three trading strategies: LONG, NEUTRAL, SHORT
- Fully configurable via `.env` file
- Ultra-tight spread market making
- Auto-refill orders when filled
- Real-time volume tracking
- Support for 10 perpetual markets
- High-frequency trading mode

## Requirements

- Python 3.8 or higher
- pip package manager
- Lighter account credentials

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/lighter-volume-bot.git
cd lighter-volume-bot
```

### 2. Create virtual environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Configuration

### Step 1: Get API Credentials

Contact Lighter team or refer to their documentation to obtain:
- API Private Key
- Account Index
- API Key Index

### Step 2: Configure Environment Variables

```bash
cp .env.example .env
nano .env  # or use your preferred editor
```

Edit the `.env` file:

```bash
# ========================================
# Lighter API Configuration
# ========================================
API_KEY_PRIVATE_KEY=0x...              # Your Lighter API private key
ACCOUNT_INDEX=0                        # Your account index
API_KEY_INDEX=0                        # Your API key index
BASE_URL=https://api.lighter.xyz       # Lighter API URL

# ========================================
# Market & Trading Settings
# ========================================
MARKET_INDEX=1                         # Market index (see supported markets below)
LEVERAGE=10                            # Leverage multiplier (1-20x)
INVESTMENT_USDC=10                     # Investment amount in USDC
DIRECTION=NEUTRAL                      # Trading direction: LONG, NEUTRAL, or SHORT

# ========================================
# Volume Target Settings
# ========================================
TARGET_VOLUME=100000                   # Target volume in USD ($100k)
MAX_LOSS=10                            # Maximum acceptable loss in USD ($10)
TARGET_HOURS=24                        # Timeframe to achieve target (hours)

# ========================================
# Strategy Parameters
# ========================================
GRID_COUNT=20                          # Number of grid levels
SPREAD_BPS=2                           # Spread in basis points (2 = 0.02%)
ORDER_SIZE_PERCENT=0.05                # Order size as % of investment (5%)
REFRESH_INTERVAL=1.0                   # How often to refresh orders (seconds)

# ========================================
# Rate Limit Protection
# ========================================
DELAY_BETWEEN_ORDERS=0.05              # Delay between placing orders (seconds)
DELAY_AFTER_CANCEL=0.3                 # Delay after canceling orders (seconds)
STATUS_INTERVAL=30                     # Status update interval (seconds)
MAX_ORDERS_TO_PLACE=10                 # Max orders to place per cycle

# ========================================
# Advanced Settings
# ========================================
USE_POST_ONLY=true                     # Use POST_ONLY orders (true/false)
TRADING_FEE_PERCENT=0.0                # Trading fee percentage (0.0 for Lighter)
```

## Supported Markets

Lighter supports the following perpetual markets:

| Index | Market | Symbol |
|-------|--------|--------|
| 0 | ETH-USD | ETH |
| 1 | BTC-USD | BTC |
| 2 | SOL-USD | SOL |
| 3 | DOGE-USD | DOGE |
| 4 | 1000PEPE-USD | 1000PEPE |
| 5 | WIF-USD | WIF |
| 6 | WLD-USD | WLD |
| 7 | XRP-USD | XRP |
| 8 | LINK-USD | LINK |
| 9 | AVAX-USD | AVAX |

Set `MARKET_INDEX` to the corresponding number in your `.env` file.

## Trading Strategies

### NEUTRAL (Balanced)

```bash
DIRECTION=NEUTRAL
```

- Places buy and sell orders symmetrically
- Aims for high frequency fills
- Best for volume generation
- Recommended for most use cases

### LONG (Bullish Bias)

```bash
DIRECTION=LONG
```

- More buy orders than sell orders
- Opens long position initially
- Bias towards upward price movement
- Higher risk if market drops

### SHORT (Bearish Bias)

```bash
DIRECTION=SHORT
```

- More sell orders than buy orders
- Opens short position initially
- Bias towards downward price movement
- Higher risk if market rallies

## Usage

### Run the bot

```bash
python3 bot.py
```

### Expected Output

```
===========================================================================
🤖 Lighter Auto Grid Trading Bot
===========================================================================
Market: BTC | Direction: NEUTRAL
Leverage: 10x | Grids: 20

✅ Connected to Lighter
   Account: 0

📊 Grid Setup (NEUTRAL):
   BTC Price: $125,432.50
   Best Bid: $125430.00
   Best Ask: $125435.00
   Range: $124,806.93 - $125,683.43
   Grids: 20
   Spacing: $43.83
   💡 Mode: HIGH FREQUENCY (Volume focus)

🚀 Opening NEUTRAL Entry (Buy 50%) Position:
   Amount: 0.00400000 BTC
   Value: $501.73
   Price: $125,432.50
   ✅ Position opened!

📝 Placing Grid Orders:
   Amount per order: 0.00025000 BTC
   Base amount: 25000

   ✓ BUY @ $125,389.09
   ✓ BUY @ $125,345.26
   ✓ SELL @ $125,476.33
   ✓ SELL @ $125,520.16

✅ Grid Complete:
   10 buy orders
   10 sell orders

🔄 Auto-Refill Mode Started (HFT)
   Monitoring every 2 seconds
   Press Ctrl+C to stop

   💰 SELL @ $125,520.16 | Volume: $3,138 | Total Vol: $3,138
   ✅ Refilled BUY @ $125,520.16
   📈 BUY @ $125,389.09 | Volume: $3,135 | Total Vol: $6,273
   ✅ Refilled SELL @ $125,389.09
```

### Stop the bot

Press `Ctrl+C` to stop gracefully. The bot will display final statistics:

```
⏹️  Stopping bot...
📊 Final Stats:
   Total Trades: 156
   Total Volume: $195,468
   Total Profit: $12.34

👋 Bot stopped successfully
```

## Strategy Presets

### High Frequency (Maximum Volume)

```bash
DIRECTION=NEUTRAL
GRID_COUNT=30
SPREAD_BPS=1
REFRESH_INTERVAL=0.5
ORDER_SIZE_PERCENT=0.03
```

### Conservative (Safer)

```bash
DIRECTION=NEUTRAL
GRID_COUNT=15
SPREAD_BPS=5
REFRESH_INTERVAL=2.0
ORDER_SIZE_PERCENT=0.1
```

### Aggressive Long

```bash
DIRECTION=LONG
GRID_COUNT=25
SPREAD_BPS=2
REFRESH_INTERVAL=1.0
ORDER_SIZE_PERCENT=0.05
```

## Tips for Success

### Maximize Volume

1. **Use NEUTRAL strategy** - Balanced orders fill more frequently
2. **Tight spreads** - Set `SPREAD_BPS=1` for more fills
3. **More grids** - Set `GRID_COUNT=30` for better coverage
4. **Fast refresh** - Set `REFRESH_INTERVAL=0.5` for quick refills

### Minimize Loss

1. **Wider spreads** - Set `SPREAD_BPS=5` to reduce loss per trade
2. **Fewer grids** - Set `GRID_COUNT=15` to reduce exposure
3. **Larger orders** - Set `ORDER_SIZE_PERCENT=0.1` for fewer but bigger trades
4. **Monitor closely** - Watch first hour carefully

### Market Selection

- **High liquidity markets** (BTC, ETH, SOL) have best fill rates
- **Volatile markets** generate more volume but higher risk
- **Low-cap markets** (PEPE, WIF) may have wider spreads

## Troubleshooting

### Orders not filling

**Causes:**
- Spread too tight
- Low market liquidity
- POST_ONLY mode

**Solutions:**
- Increase `SPREAD_BPS` to 3-5
- Try a more liquid market (BTC, ETH)
- Set `USE_POST_ONLY=false`

### Rate limit errors

**Causes:**
- Too many API requests
- Refresh interval too fast

**Solutions:**
- Increase `REFRESH_INTERVAL` to 2.0
- Increase `DELAY_BETWEEN_ORDERS` to 0.1
- Reduce `GRID_COUNT` to 15

### Connection errors

**Causes:**
- Invalid API credentials
- Network issues
- Lighter API down

**Solutions:**
- Verify credentials in `.env`
- Check internet connection
- Check Lighter status page

### Price validation errors

**Causes:**
- Price outside allowed range
- Price increment not matched

**Solutions:**
- Use wider spread (increase `SPREAD_BPS`)
- Let bot auto-adjust ranges
- Check market is active

## Safety & Risk Management

### Important Warnings

- You can lose your entire investment
- This bot is for volume generation, not profit
- High-frequency trading increases risk
- Monitor the bot closely
- Start with small amounts

### Risk Mitigation

1. **Start small** - Begin with $10-20
2. **Set stop-loss** - Use `MAX_LOSS` parameter
3. **Monitor actively** - Watch first 30 minutes
4. **Test strategies** - Try different settings
5. **Diversify** - Don't use all capital on one market

## Rate Limits

Lighter has the following rate limits:
- Approximately 600 requests per minute
- Order endpoints: Limited per account
- Public endpoints: Higher limits

The bot is optimized to stay within these limits.

## Advanced Features

### Multi-market Trading

Run multiple bots on different markets:

```bash
# Terminal 1 - BTC
MARKET_INDEX=1 python3 bot.py

# Terminal 2 - ETH
MARKET_INDEX=0 python3 bot.py

# Terminal 3 - SOL
MARKET_INDEX=2 python3 bot.py
```

### Background Execution

Run bot in background:

```bash
nohup python3 bot.py > bot.log 2>&1 &
tail -f bot.log
```

### Custom Logging

```bash
python3 bot.py 2>&1 | tee -a logs/bot_$(date +%Y%m%d_%H%M%S).log
```

## Architecture

The bot uses a grid trading strategy:

1. **Initial Position** - Opens base position based on direction
2. **Grid Placement** - Places orders at calculated price levels
3. **Auto-Refill** - Monitors and refills orders when filled
4. **Volume Tracking** - Tracks all fills and calculates total volume
5. **Risk Management** - Stops when max loss reached

## Performance Metrics

Typical performance with default settings:

- **Volume per hour**: $4,000 - $8,000
- **Fill rate**: 50-150 fills/hour
- **Loss rate**: 0.1-0.2% of volume (spread + slippage)
- **Uptime**: 23.5+ hours per day

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/lighter-volume-bot/issues)
- **Lighter Website**: [lighter.xyz](https://lighter.xyz)
- **Lighter Docs**: [docs.lighter.xyz](https://docs.lighter.xyz)

## License

MIT License - see LICENSE file for details

## Disclaimer

This software is provided "as is" without warranty of any kind. Trading cryptocurrencies involves substantial risk of loss. Use at your own risk. The authors are not responsible for any financial losses incurred through the use of this bot.

**This bot is designed for volume generation and market making, not profit generation. You will likely lose money using this bot. Only use funds you can afford to lose.**

---

**Built for Lighter - High-performance perpetual trading**
