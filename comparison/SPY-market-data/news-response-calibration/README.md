# How quickly do prices absorb news? Calibrating v5 to SPY minute returns

We tested a revised public news rule in a separate copy of the engine, preserving v4. All estimates and counterfactuals in this study use the option-free market.

## Mechanism

Let ε be the one-minute change in log fundamental value, G the gap between log fundamental value and log price before the news, and u the contribution of other orders to the log price change. Linear clearing gives r = aG + bε + u. In v4, a = b = 0.7710, the response weighted by demand slopes. Starting in equilibrium with no other flows or options, a unit news shock moves the price by 0.771 immediately, 0.177 the next minute and 0.040 the minute after. This generates momentum even with independent shocks. A random client order moves the price away from fundamental value and induces a reversal.

With identical shocks, lag-one return autocorrelation was 0.1552 in the original model, 0.1284 without trend orders, 0.2658 without client noise and −0.0125 with immediate news transmission (b = 1). The contributions to normalized lagged covariance were +0.1168 from the existing gap, +0.0308 from trend orders, +0.0089 from news and −0.0012 from client flows. The decomposition is exact within the sample. Independent shocks can contribute nonzero sample covariance. Removing a channel also changes later market states, so the resulting difference can depart from its accounting contribution. [Estimates and intervals](results/ablation.csv)

## Modification and limitations

The parameter w affects only the response to fresh news, b = a + w(1−a). We fixed a and fitted lag-one autocorrelation and root mean square (RMS) minute returns over 64 full SPY sessions in July–September 2022 at depth 1× without options. We obtained w = 0.6479, b = 0.9194 and news amplitude 0.9875 versus 1.0939 previously. Other parameters remained fixed. Estimates depend on the assumed demand, depth and client flows. Autocorrelation alone cannot identify investor rules. [Protocol](PROTOCOL.md) · [Parameters](results/frozen.json)

The validation sample contains 61 full SPY sessions from April–June 2023. Lag-one autocorrelation was −0.0097 for SPY (95% interval −0.0235 to 0.0027), 0.1552 for v4 (0.1472 to 0.1631) and 0.0289 for the candidate (0.0207 to 0.0370). Each model used 64 independent runs of three measured days after warm-up. Correlations use only within-session pairs. We resampled whole model runs and circular blocks of five consecutive SPY sessions.

The revised rule brings return autocorrelation closer to zero, although a gap remains. The share of minutes with moves over three within-day standard deviations was 1.11% for SPY, 1.04% for v4 and 1.14% for the candidate. Mean daily RV was 0.588%, 0.901% and 0.934%, respectively. Absolute-return autocorrelation was 0.187, 0.147 and 0.107. These mixed results limit the improvement to specific features. We excluded H1–H3 from parameter selection and evaluated them separately. [Validation results](results/validation.csv)

## Reproduction

Run the following commands here with Python 3.12.

~~~sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v
python study.py audit
python study.py train
python study.py validate
~~~

We saved the training moments. Run `python train_moments.py` to recalculate them from [HistoricalData.net](https://historicaldata.net/stocks.html). The script verifies the SPY file hash. Validation downloads the specified file if the cache is empty. [Data sources and session checks](HOLDOUT.md).
