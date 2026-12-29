# PRIME TIPS EMPIRE — Real-time Chart Build 2

## What's updated
- PRIME FX PRO now uses a TradingView candlestick chart (chart style set to candles) instead of the previous non-candlestick chart style.
- Market selector supports EUR/USD, GBP/USD, USD/JPY, Gold/USD, AUD/USD and USD/CHF.
- Timeframe selector supports 1m, 5m, 15m, 1h, 4h and 1D.
- The chart is embedded from TradingView and updates when the selected market or timeframe changes.
- Existing local virtual-funds demo terminal remains separate from the chart. It still does not submit broker orders and still requires manually entered entry/exit prices; it does not read TradingView prices automatically.
- Existing backend, separate product membership foundation, Deriv demo folder and MT5 demo prototype are included unchanged from Build 1 / Stage 6.

## Important market-data limitation
The chart is an external TradingView embed. Whether a particular symbol is truly real-time depends on the underlying exchange/broker feed and the user's data entitlements. Some feeds may be delayed. This build does not provide a proprietary tick feed, does not guarantee real-time quotes for every symbol, and does not connect the demo simulator to live prices.

## Deploy
1. Upload the contents of this folder to the same GitHub repository used by the website (keep the existing `index.html` at the published root).
2. Keep the existing Render backend service and environment variables unchanged.
3. Do not replace the backend with a new service just to serve the chart; the chart loads directly from TradingView.
4. Open the site, sign in if needed, then open PRIME FX PRO and test symbol/timeframe switching.

## Safety
This is a chart + browser-local practice simulator, not a live broker terminal. Do not enable real-money execution until broker integration, account authorization, server-side licensing, testing and applicable legal/compliance checks are complete.
