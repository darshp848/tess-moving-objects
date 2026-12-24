/* The grid search of KBMOD (search/cpu_search_algorithms.cpp: every start pixel, every velocity, sum psi and phi, keep the best
   per pixel) with the loops in another order: for whole-pixel starts floor(x + v t + 0.5) = x + floor(v t + 0.5), so one velocity
   is one set of image shifts. Written new for this test; no code of theirs. Checked against their own loop, see README.md.
   P, F: psi and phi [T][H][W], 0 where masked; M: 1 where valid. Start pixels x0..x0+S, y0..y0+S. Keeps K best with lh >= lmin. */
#include <math.h>
#include <string.h>
#define B 8
void kbcore(const float *P, const float *F, const unsigned char *M, int T, int H, int W, int x0, int y0, int S, const int *sx, const int *sy,
            int nv, int K, float lmin, int minobs, float *blh, int *bv, float *bfl, int *bn)
{
#pragma omp parallel for schedule(dynamic) num_threads(4)
    for (int r0 = 0; r0 < S; r0 += B) {
        float a[B][2048] __attribute__((aligned(64))), b[B][2048] __attribute__((aligned(64))), l[2048] __attribute__((aligned(64)));
        unsigned short c[B][2048] __attribute__((aligned(64)));
        for (int v = 0; v < nv; v++) {
            memset(a, 0, sizeof a); memset(b, 0, sizeof b); memset(c, 0, sizeof c);
            for (int t = 0; t < T; t++) {
                int dx = x0 + sx[v * T + t], dy = y0 + sy[v * T + t], lo = dx < 0 ? -dx : 0, hi = dx + S > W ? W - dx : S;
                for (int r = 0; r < B && r0 + r < S; r++) {
                    int y = r0 + r + dy; if (y < 0 || y >= H) continue;
                    long o = ((long)t * H + y) * W + dx; const float *p = P + o, *f = F + o; const unsigned char *m = M + o;
                    float *A = a[r], *Q = b[r]; unsigned short *C = c[r];
#pragma omp simd
                    for (int x = lo; x < hi; x++) { A[x] += p[x]; Q[x] += f[x]; C[x] += m[x]; }
                }
            }
            for (int r = 0; r < B && r0 + r < S; r++) {
#pragma omp simd
                for (int x = 0; x < S; x++) l[x] = b[r][x] > 0 ? a[r][x] / sqrtf(b[r][x]) : -1.f;
                for (int x = 0; x < S; x++) {
                    long q = ((long)(r0 + r) * S + x) * K;
                    if (l[x] < lmin || l[x] <= blh[q + K - 1]) continue;
                    int k = K - 1; while (k > 0 && blh[q + k - 1] < l[x]) { blh[q + k] = blh[q + k - 1]; bv[q + k] = bv[q + k - 1]; bfl[q + k] = bfl[q + k - 1]; bn[q + k] = bn[q + k - 1]; k--; }
                    blh[q + k] = l[x]; bv[q + k] = v; bfl[q + k] = a[r][x] / b[r][x]; bn[q + k] = c[r][x];
                }
            }
        }
    }
}
