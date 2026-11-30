# Vibration Trend Classification and Onset Estimation

[![make.fun](https://make.fun/badge/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08.svg)](https://make.fun/bounty/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08)
[![Rank](https://make.fun/badge/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08/lewissarit31-commits/vibration-trend-classifier/rank.svg)](https://make.fun/bounty/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08)
[![Reward](https://make.fun/badge/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08/lewissarit31-commits/vibration-trend-classifier/reward.svg)](https://make.fun/bounty/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08)

Classify a vibration series and estimate when its baseline changed. `main.py` filters low inactive floor readings in log space with a largest-gap cut, tracks the active level with a rolling p80 window, detects a spike that recovers toward baseline, and locates the onset with a split scan plus a midpoint crossing of the median level, classifying the result as sustained rise, step, spike recovery, no change, or insufficient data.

## Run

```sh
MAKEFUN_INPUT_DIR=<dir with a .in file> MAKEFUN_OUTPUT_DIR=<dir for the .out file> python3 main.py
```

## Entry

- Competition: [Vibration Trend Classification and Onset Estimation](https://make.fun/bounty/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08) on make.fun
- Account: @dier on make.fun
- Referral: https://make.fun/r/wwmpmkj8
