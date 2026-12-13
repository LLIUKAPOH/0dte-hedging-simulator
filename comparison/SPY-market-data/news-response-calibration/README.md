# How quickly the price takes into account the news - calibration v5 from minute data SPY

This is a self-driving diagnostic copy of the engine with a candidate to change the public news rule. The original version of v4 is saved. Options are turned off for all estimates and counterfacts of this study.

## Mechanism

Let ε be the change in the logarithm of the fundamental value per minute, let G be the difference in the fundamental log value and the log price before the news, and let u be the total contribution of other applications to the change in the log price. From linear clearing follows r = aG + bε + u. V4 uses the same response rates for old discrepancies and new public information. For the aggregate demand curve a=b=0.7710 (average reaction weighted by tilt of applications). If the market was in equilibrium, there were no options or other flows, a single news event would cause 0.771 now, 0.177 the next minute, then 0.040. Hence the continuation of the movement even with independent news signs. A single random bid by a customer, by contrast, shifts the price relative to the fundamental value and stimulates the reverse movement.

At the same shock, the original ACF 0.1552. No trending orders 0.1284; no customer noise orders 0.2658; with immediate transmission of public news to the price (b=1) −0.0125. The current contribution of the reaction to the old divergence in the normalized lag covariance is +0.1168, trending applications +0.0308, new information +0.0089, current customer flow −0.0012. This is the exact arithmetic decomposition in the sample studied. The contribution of the new independent shock to the lag covariance in the final sample may differ from zero. When the channel is switched off, the future states also change; the causal experiment therefore does not have to coincide with one component. [All configurations and intervals](results/ablation.csv)

## Modification and limitations

The w parameter speeds up the accounting of only new public information: b=a+w(1−a). The value of a for a previously occurring discrepancy is retained. Learning goals are the minute ACF and RMS for July–September 2022 (64 full days SPY), depth 1 and zero option position. W = 0.6479 and the amplitude of public news 0.9875 against the previous 1.0939 are estimated. Received b=0.9194. The rest of the parameters are fixed. This is conditional calibration for specified demand, depth and customer flow. Historical autocorrelation alone cannot restore true investor rules. [Protocol](PROTOCOL.md) · [Parameters](results/frozen.json)

A fresh external sample is 61 full SPY sessions in April–June 2023. ACF market series −0.0097 (95% blockage −0.0235…0.0027); baseline 0.1552 (0.1472…0.1631); candidate 0.0289 (0.0207…0.0370). The results of the models are 64 independent runs for three days after heating up. Neither lags nor daily blocks of returns are connected across session boundaries in the ACF calculation. Independent runs or blocks of five consecutive market sessions (cyclic bootstrap) are re-emplified.

The candidate is significantly closer to near-zero ACF returns, but the gap remains. Other indicators are improving ambiguously. The proportion of minutes with movement of more than three intraday standard deviations is 1.11% in SPY, 1.04% in v4 and 1.14% in candidate. Daily RV is 0.588% in SPY, 0.901% in v4 and 0.934% in candidate. The autocorrelation of the yield modules is 0.187 in data, 0.147 in v4 and 0.107 in the candidate. Therefore, this is a correction of a particular mechanism; the advantage in the overall realism of the market is not established. Dealer hypotheses H1–H3 were not used in the selection and were not tested for the candidate. [Complete external verification](results/validation.csv)

## Reproduction

Python 3.12, from this folder:

~~~sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v
python study.py audit
python study.py train
python study.py validate
~~~

Training units are maintained. To check them from the primary data run `python train_moments.py`. Source [HistoricalData.net](https://historicaldata.net/stocks.html)The hash of the SPY minute series is checked. External validation in the absence of a cache loads the fixed file. [Origin of data and verification of sessions](HOLDOUT.md).
