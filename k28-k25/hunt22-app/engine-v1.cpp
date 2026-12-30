// hunt22 engine: simulated annealing for 2-colourings of K_n in which every pair of
// vertices has at most A common red neighbours and at most B common blue neighbours.
//
//   Windows:  g++ -O3 -mavx2 -static -Wa,-muse-unaligned-vector-move -o engine.exe engine.cpp
//   Linux:    g++ -O3 -mavx2 -o engine engine.cpp
//
// Usage: engine n A B seed [--steps N] [--t0 T] [--t1 T]
//                          [--secs S] [--stats] [--nostdin]
// Prints one JSON object per line. Stops when stdin closes or sends a line "stop".
#include <chrono>
#include <climits>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <immintrin.h>
#ifdef _WIN32
#include <windows.h>
#else
#include <poll.h>
#include <unistd.h>
#endif

typedef uint64_t u64;

// ---------- random numbers (xoshiro256++, seeded by splitmix64) ----------
static u64 S[4];
static inline u64 rotl(u64 x, int k) { return (x << k) | (x >> (64 - k)); }
static inline u64 rnd() {
    u64 r = rotl(S[0] + S[3], 23) + S[0], t = S[1] << 17;
    S[2] ^= S[0]; S[3] ^= S[1]; S[1] ^= S[2]; S[0] ^= S[3]; S[2] ^= t; S[3] = rotl(S[3], 45);
    return r;
}
static void seedRng(u64 x) {
    for (int i = 0; i < 4; i++) {
        u64 z = (x += 0x9E3779B97F4A7C15ULL);
        z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
        z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
        S[i] = z ^ (z >> 31);
    }
}

// ---------- state ----------
static int n, lim[2];
alignas(32) static uint8_t M[2][32][32];    // M[k][i][j] = 255 if edge ij has colour k
alignas(32) static uint8_t C[2][32][32];    // C[k][i][j] = number of common k-neighbours
alignas(32) static uint8_t notSelf[32][32]; // 255 except at position i
static int eu[512], ev[512], m;

static int fullScore() {   // recounts everything from the edge colours
    int E = 0;
    memset(C, 0, sizeof C);
    for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) if (i != j)
        for (int k = 0; k < 2; k++) {
            int s = 0;
            for (int w = 0; w < n; w++) s += (M[k][i][w] && M[k][j][w]);
            C[k][i][j] = (uint8_t)s;
            int e = s - lim[k];
            if (i < j && e > 0) E += e * (e + 1) / 2;
        }
    return E;
}
static void setEdge(int i, int j, int k) {
    M[k][i][j] = M[k][j][i] = 255; M[!k][i][j] = M[!k][j][i] = 0;
}
static void randomStart() {
    memset(M, 0, sizeof M);
    for (int e = 0; e < m; e++) setEdge(eu[e], ev[e], rnd() % 1000 < 430);
}
typedef __m256i V;
static inline V ld(const uint8_t *p) { return _mm256_load_si256((const V *)p); }
static inline int hsum(V x) {
    V s = _mm256_sad_epu8(x, _mm256_setzero_si256());
    __m128i a = _mm_add_epi64(_mm256_castsi256_si128(s), _mm256_extracti128_si256(s, 1));
    return _mm_cvtsi128_si32(a) + _mm_extract_epi32(a, 2);
}
// Score change if edge uv flips from colour o to colour q. The penalty e(e+1)/2 has
// slope max(0,e), so each term is a saturating subtraction.
static inline int delta(int u, int v, int o, int q) {
    V lo = _mm256_set1_epi8((char)lim[o]), lq = _mm256_set1_epi8((char)(lim[q] - 1));
    V nu = ld(notSelf[u]), nv = ld(notSelf[v]);
    V up = _mm256_add_epi8(
        _mm256_and_si256(_mm256_and_si256(ld(M[q][v]), nu), _mm256_subs_epu8(ld(C[q][u]), lq)),
        _mm256_and_si256(_mm256_and_si256(ld(M[q][u]), nv), _mm256_subs_epu8(ld(C[q][v]), lq)));
    V dn = _mm256_add_epi8(
        _mm256_and_si256(_mm256_and_si256(ld(M[o][v]), nu), _mm256_subs_epu8(ld(C[o][u]), lo)),
        _mm256_and_si256(_mm256_and_si256(ld(M[o][u]), nv), _mm256_subs_epu8(ld(C[o][v]), lo)));
    return hsum(up) - hsum(dn);
}
static inline void flip(int u, int v, int o, int q) {
    M[o][u][v] = M[o][v][u] = 0;
    for (int side = 0; side < 2; side++) {
        int a = side ? v : u, b = side ? u : v;     // pairs (a,w) seen through b
        V na = ld(notSelf[a]);
        V x = _mm256_add_epi8(ld(C[o][a]), _mm256_and_si256(ld(M[o][b]), na)); // mask is -1
        V y = _mm256_sub_epi8(ld(C[q][a]), _mm256_and_si256(ld(M[q][b]), na));
        _mm256_store_si256((V *)C[o][a], x);
        _mm256_store_si256((V *)C[q][a], y);
        for (int w = 0; w < n; w++) { C[o][w][a] = C[o][a][w]; C[q][w][a] = C[q][a][w]; }
    }
    M[q][u][v] = M[q][v][u] = 255;
}

// ---------- stop control: true when the parent says stop or has gone away ----------
static bool useStdin = true;
static bool shouldStop() {
    if (!useStdin) return false;
    static char line[16]; static int len = 0;
    char ch;
    for (;;) {
#ifdef _WIN32
        HANDLE h = GetStdHandle(STD_INPUT_HANDLE);
        if (GetFileType(h) != FILE_TYPE_PIPE) return false;
        DWORD avail = 0, got = 0;
        if (!PeekNamedPipe(h, NULL, 0, NULL, &avail, NULL)) return true;
        if (!avail) return false;
        if (!ReadFile(h, &ch, 1, &got, NULL) || !got) return true;
#else
        struct pollfd p = {0, POLLIN, 0};
        if (poll(&p, 1, 0) <= 0) return false;
        if (read(0, &ch, 1) <= 0) return true;
#endif
        if (ch == '\n' || ch == '\r') {
            if (len == 4 && !memcmp(line, "stop", 4)) return true;
            len = 0;
        } else if (len < 15) line[len++] = ch;
    }
}

static char bestStr[513];
static void snapshot() { // order (0,1),(0,2),(1,2),(0,3),...: '0' red, '1' blue
    for (int e = 0; e < m; e++) bestStr[e] = M[1][eu[e]][ev[e]] ? '1' : '0';
    bestStr[m] = 0;
}

int main(int ac, char **av) {
    if (ac < 5) { fprintf(stderr, "usage: engine n A B seed [options]\n"); return 2; }
    __builtin_cpu_init();
    if (!__builtin_cpu_supports("avx2")) {
        puts("{\"type\":\"error\",\"msg\":\"This processor has no AVX2 support.\"}"); return 3;
    }
    n = atoi(av[1]); lim[0] = atoi(av[2]); lim[1] = atoi(av[3]);
    u64 seed = strtoull(av[4], 0, 10);
    if (n < 3 || n > 32 || lim[0] < 1 || lim[1] < 1) { fprintf(stderr, "bad arguments\n"); return 2; }
    double T0 = 0.6, T1 = 0.3, secs = 1e18, Nd = 6e6;  // best settings measured at n = 22
    bool stats = false;
    for (int i = 5; i < ac; i++) {
        auto is = [&](const char *s) { return !strcmp(av[i], s); };
        auto val = [&] { return i + 1 < ac ? atof(av[++i]) : 0.0; };
        if (is("--steps")) Nd = val(); else if (is("--t0")) T0 = val(); else if (is("--t1")) T1 = val();
        else if (is("--secs")) secs = val();
        else if (is("--stats")) stats = true; else if (is("--nostdin")) useStdin = false;
        else { fprintf(stderr, "unknown option %s\n", av[i]); return 2; }
    }
    seedRng(seed);
    for (int j = 1; j < n; j++) for (int i = 0; i < j; i++) { eu[m] = i; ev[m] = j; m++; }
    memset(notSelf, 255, sizeof notSelf);
    for (int i = 0; i < n; i++) notSelf[i][i] = 0;

    const int BLOCK = 4096;
    const long long blocks = (long long)(Nd / BLOCK) + 1;
    auto t0 = std::chrono::steady_clock::now();
    auto el = [&] { return std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count(); };
    long long steps = 0, restarts = 0; int bestEver = INT_MAX; double nextReport = 0, nextPoll = 0;
    std::map<int, int> hist; bool quit = false;

    auto report = [&](int cur, int bestRun) {
        printf("{\"type\":\"progress\",\"steps\":%lld,\"restarts\":%lld,\"secs\":%.2f,\"score\":%d,\"run_best\":%d,\"best\":%d}\n",
               steps, restarts, el(), cur, bestRun, bestEver);
        if (fflush(stdout)) quit = true;
    };
    while (!quit) {
        randomStart();
        int E = fullScore(), bestRun = E;
        double T = T0, al = pow(T1 / T0, 1.0 / blocks);
        uint32_t thr[64];
        for (long long b = 0; b < blocks && E; b++, T *= al) {
            for (int d = 0; d < 64; d++) thr[d] = (uint32_t)(exp(-d / T) * 4294967295.0);
            int i = 0;
            for (; i < BLOCK; i++) {
                u64 r = rnd();
                int e = (int)(((r >> 32) * (u64)m) >> 32), u = eu[e], v = ev[e];
                int o = M[1][u][v] & 1, q = o ^ 1, d = delta(u, v, o, q);
                if (d <= 0 || (d < 64 && (uint32_t)r < thr[d])) {
                    flip(u, v, o, q); E += d;
                    if (E < bestRun) {
                        bestRun = E;
                        if (E < bestEver) {
                            bestEver = E; snapshot();
                            printf("{\"type\":\"best\",\"score\":%d,\"edges\":\"%s\"}\n", E, bestStr);
                            fflush(stdout);
                        }
                        if (!E) { i++; break; }
                    }
                }
            }
            steps += i;
            double t = el();
            if (t >= nextPoll) { nextPoll = t + 0.2; if (t > secs || shouldStop()) { quit = true; break; } }
            if (t >= nextReport) { nextReport = t + 1; report(E, bestRun); if (quit) break; }
        }
        if (!quit) { restarts++; hist[bestRun]++; }
        if (!E) {
            if (fullScore() == 0) {       // recount before claiming anything
                snapshot(); report(0, 0);
                printf("{\"type\":\"found\",\"secs\":%.2f,\"edges\":\"%s\"}\n", el(), bestStr); fflush(stdout);
                return 0;
            }
            puts("{\"type\":\"error\",\"msg\":\"internal score mismatch\"}"); fflush(stdout); return 4;
        }
    }
    report(bestEver, bestEver);
    if (stats) { printf("{\"type\":\"stats\",\"hist\":{"); const char *s = "";
        for (auto &h : hist) { printf("%s\"%d\":%d", s, h.first, h.second); s = ","; } puts("}}"); }
    puts("{\"type\":\"stopped\"}"); fflush(stdout);
    return 0;
}
