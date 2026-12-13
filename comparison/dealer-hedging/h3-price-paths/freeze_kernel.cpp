// OpenAI Codex (https://openai.com/codex/).
// Frozen-branch differences against the unchanged v5 path. Generated with OpenAI Codex.
#include <algorithm>
#include <array>
#include <cmath>
#ifdef __APPLE__
#include <Accelerate/Accelerate.h>
#endif

namespace {
constexpr int M = 390, D = 4, H = 16, T = 20, GROUP = 32;
void tanh_many(const double* in, double* out, int count) {
#ifdef __APPLE__
    vvtanh(out, in, &count);
#else
    for (int i = 0; i < count; ++i) out[i] = std::tanh(in[i]);
#endif
}
}

// All trajectories are row-major in seed,day,minute order. Flows exclude warm-up.
// first_day and last_day include measured days numbered 1–3; start limits are inclusive.
extern "C" void freeze_measure(int n, int hedge, double sigma, double inverse_slope,
            double reaction, const double* moves, const double* flow, const double* alpha,
            int first_day, int last_day, int first_start, int last_start, double* output) {
    for (int seed = 0; seed < n; ++seed) {
        // The trend states are in units of minute sigma, which is constant.
        std::array<double,T> trend{};
        std::array<double,H+1> abs_range{}, signed_range{};
        for (int day = 0; day <= last_day; ++day) {
            const double* active = moves + (seed * D + day) * M;
            std::array<double,M*T> active_trend{}, active_tanh{};
            std::array<double,M> active_sum{};
            for (int m = 0; m < M; ++m) {
                std::copy(trend.begin(), trend.end(), active_trend.data() + m*T);
                for (int a = 0; a < T; ++a) trend[a] += alpha[a] * (active[m]/sigma - trend[a]);
            }
            if (day < first_day) continue;
            tanh_many(active_trend.data(), active_tanh.data(), M*T);
            for (int m = 0; m < M; ++m)
                for (int a = 0; a < T; ++a) active_sum[m] += active_tanh[m*T + a];

            const double* hedge_flow = flow + (seed * (D-1) + day-1)*M;
            const int first_auction = ((first_start + hedge-1) / hedge)*hedge;
            // The last start may precede its first skipped hedge auction.
            const int last_auction = std::min(M-1, ((last_start + hedge-1)/hedge)*hedge);
            for (int first = first_auction; first <= last_auction; first += GROUP*hedge) {
                const int length = std::min(GROUP, (last_auction-first)/hedge + 1);
                std::array<double,GROUP*T> branch{}, values{};
                std::array<double,GROUP> gap{};
                for (int i = 0; i < length; ++i)
                    std::copy_n(active_trend.data() + (first+i*hedge)*T, T, branch.data()+i*T);

                for (int j = 0; j < H; ++j) {
                    tanh_many(branch.data(), values.data(), length*T);
                    for (int i = 0; i < length; ++i) {
                        const int auction = first+i*hedge;
                        const int m = auction+j;
                        if (m >= M) continue;
                        const int t0 = std::max(first_start, auction-hedge+1);
                        const int t1 = std::min(last_start, auction);
                        const int h0 = m+1-t1, h1 = std::min(H, m+1-t0);
                        if (h0 > h1) continue;
                        double trend_sum = 0.;
                        for (int a = 0; a < T; ++a) trend_sum += values[i*T+a];
                        // BASE_FLOW*.20/20 is 1.0 share per unit tanh, per v5.
                        const double change = -reaction*gap[i] +
                            inverse_slope*(trend_sum-active_sum[m]-hedge_flow[m]);
                        gap[i] += change;  // log price frozen minus log price active
                        const double move = (active[m] + change)/sigma;
                        for (int a = 0; a < T; ++a)
                            branch[i*T+a] += alpha[a]*(move-branch[i*T+a]);
                        const double value = 100.*std::expm1(-gap[i]);
                        signed_range[h0-1] += value;
                        signed_range[h1] -= value;
                        abs_range[h0-1] += std::abs(value);
                        abs_range[h1] -= std::abs(value);
                    }
                }
            }
        }
        const double count = (last_day-first_day+1.)*(last_start-first_start+1.);
        double abs_sum = 0., signed_sum = 0.;
        for (int h = 0; h < H; ++h) {
            abs_sum += abs_range[h]; signed_sum += signed_range[h];
            output[(seed*H+h)*2] = abs_sum/count;
            output[(seed*H+h)*2+1] = signed_sum/count;
        }
    }
}
