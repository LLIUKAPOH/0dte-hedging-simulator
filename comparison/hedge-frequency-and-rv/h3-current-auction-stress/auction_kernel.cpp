// Implementation prepared with OpenAI Codex (https://openai.com/codex/).
// Aggregate the orders in market_population.py, without changing the minute clock.
// Synchronous dealers hedge one call series. Their individual inventories sum to
// -units * previous_delta. Balances do not enter any participant's decision.
#include <algorithm>
#include <cmath>
#include <vector>
#ifdef __APPLE__
#include <Accelerate/Accelerate.h>
#endif

namespace {
constexpr int minutes = 390, sessions = 4;
constexpr double inv_sqrt_two = .7071067811865475244;
constexpr double inv_sqrt_two_pi = .3989422804014326779;

double call_delta(double z) {
    return .5 * std::erfc(-z * inv_sqrt_two);
}

// Solve x + impact * delta(x) = upper, holding the pre-trade variance fixed.
// Because 0 <= delta <= 1 and gamma >= 0, the root is unique and bracketed.
// Use safeguarded Newton and test the equation residual in log-price units.
bool current_move(double upper, double impact, double log_moneyness, double w,
                  double& x, double& delta) {
    double lo = upper - impact, hi = upper;
    x = .5 * (lo + hi);
    for (int iter = 0; iter < 80; ++iter) {
        const double z = (log_moneyness + x) / w + .5 * w;
        delta = call_delta(z);
        const double residual = (x - upper) + impact * delta;
        if (std::abs(residual) < 1e-17) return true;
        if (residual > 0.) hi = x;
        else lo = x;
        const double derivative = 1. + (impact / w) * inv_sqrt_two_pi * std::exp(-.5*z*z);
        const double next = x - residual / derivative;
        // A Newton step too close to a boundary can repeatedly move that
        // boundary by one ulp. A bisection forces progress in this case.
        const double width = hi - lo;
        const bool interior = next > lo && next < hi;
        const bool moved = std::abs(next-x) > 1e-15 * width;
        x = (interior && moved && iter < 12) ? next : lo + .5*width;
    }
    // Machine precision can exceed the chosen tolerance at very large moves.
    delta = call_delta((log_moneyness + x) / w + .5*w);
    return std::abs((x - upper) + impact*delta) <= 1e-14;
}

double trend_signal(const std::vector<double>& normalized, std::vector<double>& work) {
    const int n = static_cast<int>(normalized.size());
#ifdef __APPLE__
    vvtanh(work.data(), normalized.data(), &n);
#else
    for (int j = 0; j < n; ++j) work[j] = std::tanh(normalized[j]);
#endif
    double sum = 0.;
    for (double value : work) sum += value;
    return sum;
}
}

extern "C" int simulate(int count, int hedge, int mode, int ntrends, double sigma,
                        double inverse_slope, double old_gap_weight, double news_pass,
                        double trend_weight, double units, double news_factor,
                        double client_factor, const double* alpha, const double* news,
                        const double* clients, double* out) {
    const double impact = units * inverse_slope;
    const double variance_floor = (.05*sigma)*(.05*sigma);
    for (int s = 0; s < count; ++s) {
        double log_spot = std::log(100.), fundamental = log_spot;
        double variance = sigma*sigma;
        std::vector<double> trends(ntrends), work(ntrends);
        for (int day = 0; day < sessions; ++day) {
            const double log_strike = log_spot;
            double previous_delta = call_delta(.5*std::sqrt(variance*minutes));
            for (int m = 0; m < minutes; ++m) {
                const int t = (s*sessions + day)*minutes + m;
                const double old_gap = fundamental - log_spot;
                const double innovation = news[t] * news_factor;
                fundamental += innovation;
                const double mood = trend_weight * trend_signal(trends, work);
                const double flow = (mood + clients[t]*client_factor) * inverse_slope;
                double move = old_gap_weight*old_gap + news_pass*innovation + flow;
                if (mode && m % hedge == 0 && impact > 0.) {
                    const double w = std::sqrt(variance * (minutes-m));
                    double delta;
                    if (mode == 1) {
                        delta = call_delta((log_spot-log_strike)/w + .5*w);
                        move += impact*(previous_delta-delta);
                    } else {
                        const double upper = move + impact*previous_delta;
                        if (!current_move(upper, impact, log_spot-log_strike, w, move, delta))
                            return 1;
                    }
                    previous_delta = delta;
                }
                if (!std::isfinite(move)) return 2;
                log_spot += move;
                const double scaled_move = move / sigma;
                for (int j=0; j<ntrends; ++j) trends[j] += alpha[j]*(scaled_move-trends[j]);
                variance = std::max(.97*variance + .03*move*move, variance_floor);
                if (day) out[(s*(sessions-1)+day-1)*minutes + m] = move;
            }
        }
    }
    return 0;
}
