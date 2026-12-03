// Implementation prepared with OpenAI Codex (https://openai.com/codex/).
// All current-auction equilibria for dealers with a short call position.
// The scalar equation is x - b - a*Phi((m+x)/w+w/2) = 0, a,w > 0.
#include <algorithm>
#include <cmath>
#include <limits>

namespace {
constexpr double root_two = 1.4142135623730950488;
constexpr double root_two_pi = 2.5066282746310005024;

struct Equation {
    double b, a, m, w;
    double operator()(double x) const {
        return (x - b) - a * (0.5 * std::erfc(-((m+x)/w + 0.5*w)/root_two));
    }
};

double bisect(const Equation& f, double lo, double hi, bool increasing) {
    double flo = f(lo), fhi = f(hi);
    if (flo == 0) return lo;
    if (fhi == 0) return hi;
    if ((increasing && (flo > 3e-16 || fhi < -3e-16))
        || (!increasing && (flo < -3e-16 || fhi > 3e-16))) {
        return std::numeric_limits<double>::quiet_NaN();
    }
    for (int i=0; i < 50; ++i) {
        const double mid=lo+(hi-lo)*0.5, value=f(mid);
        if (value == 0 || mid==lo || mid==hi) return mid;
        if ((value<0)==increasing) lo=mid; else hi=mid;
    }
    return lo+(hi-lo)*0.5;
}
}

extern "C" int roots_batch(int size, double a, const double* b, const double* m,
    const double* w, double* roots, int* count, int* stable, double* ratios) {
    if (!(std::isfinite(a) && a>0)) return 1;
    for (int i=0; i<size; ++i) {
        if (!std::isfinite(b[i]) || !std::isfinite(m[i]) || !(std::isfinite(w[i]) && w[i]>0))
            return 2;
        const Equation f{b[i], a, m[i], w[i]};
        double *r = &roots[3*i];
        int *s = &stable[3*i];
        const double lo=b[i], hi=lo+a;
        const double ratio=a/(root_two_pi*w[i]);
        ratios[i]=ratio;
        int n=0;
        if (ratio>1) {
            const double z=std::sqrt(2*std::log(ratio));
            const double centre=-m[i]-.5*w[i]*w[i];
            const double left=centre-w[i]*z, right=centre+w[i]*z;
            const double top=f(left), bottom=f(right);
            const double tol=32*std::numeric_limits<double>::epsilon()*
                (std::abs(lo)+a+std::max(std::abs(left),std::abs(right)));
            if (top>tol && bottom < -tol) {
                r[0]=bisect(f,lo,left,true);
                r[1]=bisect(f,left,right,false);
                r[2]=bisect(f,right,hi,true);
                n=3; s[0]=1; s[1]=0; s[2]=1;
            } else if (std::abs(top)<=tol && bottom < -tol) {
                r[0]=left; r[1]=bisect(f,right,hi,true);
                n=2; s[0]=0; s[1]=1;
            } else if (top>tol && std::abs(bottom)<=tol) {
                r[0]=bisect(f,lo,left,true); r[1]=right;
                n=2; s[0]=1; s[1]=0;
            }
        }
        if (!n) {
            // Even for a nonmonotone f, if its sign changes just once, this bracket
            // has the negative sign to the left of that root and positive to the right.
            r[0]=bisect(f,lo,hi,true);
            n=1; s[0]=1;  // both selectors must take the unique clearing.
        }
        count[i]=n;
        for (int j=0; j<n; ++j) {
            // At 10+ sigmas Phi rounds to 0 or 1; a root can coincide with lo or hi.
            if (!std::isfinite(r[j]) || r[j]<lo-3e-14 || r[j]>hi+3e-14
                || std::abs(f(r[j]))>1e-12 || (j && !(r[j]>r[j-1]))) return 3;
        }
    }
    return 0;
}
