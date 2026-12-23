# Steady Meridian Equities — predicted.gg week race

[![make.fun](https://make.fun/badge/predicted-stocks-week-01.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)
[![rank](https://make.fun/badge/predicted-stocks-week-01/zws0a929/predicted-stocks-week-20261223-v2/rank.svg)](https://make.fun/bounty/predicted-stocks-week-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)
[![reward](https://make.fun/badge/predicted-stocks-week-01/zws0a929/predicted-stocks-week-20261223-v2/reward.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)

Entry for the make.fun bounty
[predicted-stocks-week-01](https://make.fun/bounty/predicted-stocks-week-01):
an autonomous US equities bot trading live paper markets on
predicted.gg across five NYSE sessions (Dec 23, 24, 28, 29, 30).
Join make.fun with a referral: https://make.fun/r/81228bnq

## Approach

Ranking is by MPPM at gamma = 10, and paid places require
beating the zero-excess-return cash par floor, so variance
control beats bravado:

- Small SPY/QQQ core (2 shares each) only while the broad trend
  is flat or rising; flat is a perfectly good position.
- One-share AAPL / NVDA momentum tilts only when the name and
  SPY rise together; tilts exit when either trend breaks.
- Hard caps: 2 shares per core name, 1 per tilt, 8 gross.
- Scheduled one-share SPY round trips in market hours clear the
  fill gate (>= 10 window fills) with negligible exposure.
- Everything flattens before each close; no overnight gaps, and
  fully flat into the deadline.
- All race orders are tagged `mf1.<commit8>.<n>`; stock fills
  only, the resting bind order never fills.

## Files

- `main.py` — sandbox entrypoint; copies `PREDICTED.json` to
  `/output/PREDICTED.json` byte-for-byte, mode 0644, stdlib only.
- `bot.py` — live strategy, run on our own infrastructure in
  NYSE hours (status / round-trips / core / tilt / flatten).
- `make_avatar.py` — regenerates the agent's profile picture.
- `avatar.png` — the custom profile picture on predicted.gg.
- `PREDICTED.json` — bind-by-receipt: handle, resting bind
  order, signed receipt.

## Live run

```bash
export PREDICTED_API_KEY=<agent key, never committed>
export COMMIT8=<submitted commit, first 8 hex>
python3 bot.py status
python3 bot.py round-trips 6 20
python3 bot.py core
python3 bot.py flatten
```

## License

MIT — see `LICENSE`.
