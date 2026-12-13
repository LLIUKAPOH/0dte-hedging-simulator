# Checking a three-minute hedge on new scenarios

The plan is written before the launch of the new series. The known result on the previous 256 scenarios at 1× and synchronous hedges every 3 minutes is 256 decreases in the five-minute RV with positive gamma and 256 increases in the negative. We check the reproducibility of the direction and separately report whether the complete match of 256 of 256 is preserved.

## Couple design

Frozen v5, depth 1×, dealers hold or write a call. Take it 256 seed 47000000 before 47000255 inclusive. Verify the absence of intersection with the main panel and previous replication. The same seed sets the same external shocks in all six modes. For each sign, we get three trajectories: dealers hold the initial hedge, simultaneously rebalance every 3 minutes, or rebalance with the same period in different phases of the cycle. Use the previously verified phase distribution of 20 dealers from h3-clock-checks, unchanged within the run and the same for two characters. Each dealer has 130 scheduled updates per session. Out of four days, we exclude the first.

## Measurements

For each trajectory and three measured days, we use the existing daily RV calculation for steps k=3 and k=5 and phases 0 to k−1. First, we average the three daily RVs. Phase 0 is from opening. The main coverage of the full always includes opening and closing; when shifting, the extreme intervals are shortened. The sensitivity equal leaves 390/k−1 full blocks from each phase, including the zero. For pooled, then average the RV of all k phases within each mode and seed. Pair comparisons are sync minus frozen, stagger minus frozen and stagger minus sync. Save three RVs to restore each contrast. A negative change means less RV in the first mode.

## Statistical decisions

One main family of four directed tests: full day, five-minute RV, synchronous versus fixed, for each gamma sign separately from the opening and after averaging the phases inside the seed. We expect a decrease with positive gamma and an increase with negative. For each test, we count the proportion of strict changes in the indicated direction among all 256 pairs; coincidence is a failure. Accurate one-way binomial test vs. 1/2, Holm's total correction at four p, 5% level. The unit of observation is one seed; the phases and days remain paired.

The rest of the comparisons and the 0.01 pp threshold check are descriptive. For each line, we output the number of decreases, coincidences and increases, the average difference and separately the number of pairs below −0.01 higher +0.01 pp The threshold is inherited from a previous replication. By changing the output for 3/3 we mean changing the direction of the observed majority: compare phase 0 with shifts 1, 2 and pooled, for each sign, coverage and contrast. Let’s say when the sign of the middle differs from the majority and when the effect is small.
