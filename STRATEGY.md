# Strategy

Paper trading only. The bot starts from the harness balance of 1 BTC and trades ETH, SOL and RAY quoted in BTC. It never touches real funds.

## Idea

The score is final BTC times one minus the worst drawdown, so a loss is charged twice: once in the final balance and once in the drawdown factor. Small frequent trades also pay the 0.3 percent fee on both sides. The bot therefore trades rarely, only on a slow confirmed uptrend against BTC, sizes each asset at 33 percent of total holdings so a broad move is captured across all three assets, and exits on trend fade, a trailing stop, or a hard stop.

## Rules per asset

- Track an EMA of closes with period 24 and an EMA with period 96, seeded from the first close.
- Wait for 48 candles of warmup before any trend entry.
- Buy 33 percent when the fast EMA is more than 0.2 percent above the slow EMA and the close is above the fast EMA.
- While held, sell the whole position when any of these fires: fast EMA falls below slow EMA, close falls 4 percent below the highest close since entry, or close falls 2.5 percent below the entry reference close.
- After a sell decision, wait 8 steps before buying that asset again.
- No new trend entries after step 264 of 288, so a late entry does not pay two fees for a few candles.
- Orders fill at the next candle open in the harness. The bot tracks a pending order and only treats the position as held or closed when the next candle for that asset arrives one step later, matching the harness fill rule for gaps.
- If no trade has filled by step 256, buy 20 percent of ETH once. The rules rank an entry with no filled trade below every traded entry, so this keeps the entry eligible while risking only the minimum size late in the window.

## Why these numbers

On the kit practice window, short momentum rules with 20 percent sizing churned fees and scored below holding. Slow trend rules with larger per asset sizing captured the broad altcoin strength against BTC with only a handful of trades. Periods 24 and 96, a 0.2 percent threshold, and a 48 candle warmup were picked from a neighborhood of similar settings that behaved alike, not from a single best cell, and the trailing and hard stops exist to cap drawdown rather than to fit the practice window. The practice result is not a promise for the final window, which is recorded after entries close.
