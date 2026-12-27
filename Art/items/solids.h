// Solids, for the item maker (turn.c) and the scene maker (Art/scenes/stage.c): a few shapes, each saying how far off it is, and a
// note of the nearest one so far and what it is made of.
#ifndef SOLIDS_H
#define SOLIDS_H
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct { float x, y, z; } V;
static inline V v3(float x, float y, float z) { V a = {x, y, z}; return a; }
static inline V add(V a, V b) { return v3(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline V sub(V a, V b) { return v3(a.x - b.x, a.y - b.y, a.z - b.z); }
static inline V mul(V a, float k) { return v3(a.x * k, a.y * k, a.z * k); }
static inline float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline float len(V a) { return sqrtf(dot(a, a)); }
static inline V nrm(V a) { float l = len(a); return l > 0 ? mul(a, 1 / l) : a; }
static inline float cl(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
static inline float mx(float a, float b) { return a > b ? a : b; }
static inline float mn(float a, float b) { return a < b ? a : b; }
static inline float ss(float a, float b, float x) { x = cl((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }
static inline float h2(float a, float b) { return sqrtf(a * a + b * b); }
static float hash(float n) { float s = sinf(n * 127.1f) * 43758.5453f; return s - floorf(s); }
enum { NONE, GOLD, BRONZE, IRON, CLAY, RED, LINEN, BONE, WOOD, CEDAR, LAPIS, GHOST, GLOW, STONE, FIG, STRAW, BLUE, DARK, OLIVE, SILVER, NIGHT, COLD, VERD, BRICKB, SKIN, TOMBST, MUDB, WATER, NMAT };
static const char METAL[NMAT] = {[GOLD] = 1, [BRONZE] = 1, [IRON] = 1, [SILVER] = 2, [VERD] = 0};
static const char LIGHT[NMAT] = {[GLOW] = 1, [COLD] = 1};

static _Thread_local float D, T; static _Thread_local int M; static float t01;      // the nearest thing so far: how far, what it is, how much lighter or darker; and where in the turn we are
static inline void put(float d, int m, float t) { if (d < D) { D = d; M = m; T = t; } }

// ---------------------------------------------------------------- shapes
static float sph(V p, V c, float r) { return len(sub(p, c)) - r; }
static float ell(V p, V c, V r) { V q = sub(p, c); V a = v3(q.x / r.x, q.y / r.y, q.z / r.z), b = v3(a.x / r.x, a.y / r.y, a.z / r.z); float k0 = len(a), k1 = len(b); return k1 < 1e-6f ? -mn(r.x, mn(r.y, r.z)) : k0 * (k0 - 1) / k1; }
static float box(V p, V c, V h, float r) { V q = v3(fabsf(p.x - c.x) - h.x + r, fabsf(p.y - c.y) - h.y + r, fabsf(p.z - c.z) - h.z + r); return len(v3(mx(q.x, 0), mx(q.y, 0), mx(q.z, 0))) + mn(mx(q.x, mx(q.y, q.z)), 0) - r; }
static float cap(V p, V a, V b, float ra, float rb) { V pa = sub(p, a), ba = sub(b, a); float h = cl(dot(pa, ba) / dot(ba, ba), 0, 1); return len(sub(pa, mul(ba, h))) - (ra + (rb - ra) * h); }
static float torz(V p, V c, float R, float r) { return h2(h2(p.x - c.x, p.y - c.y) - R, p.z - c.z) - r; }      // a ring facing us
static float tory(V p, V c, float R, float r) { return h2(h2(p.x - c.x, p.z - c.z) - R, p.y - c.y) - r; }      // a ring lying down
static float smin(float a, float b, float k) { float h = cl(0.5f + 0.5f * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h); }
static float poly(const float (*P)[2], int n, float x, float y) {
  float dx = x - P[0][0], dy = y - P[0][1], d = dx * dx + dy * dy, s = 1;
  for (int i = 0, j = n - 1; i < n; j = i, i++) {
    float ex = P[j][0] - P[i][0], ey = P[j][1] - P[i][1], wx = x - P[i][0], wy = y - P[i][1], k = cl((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1), bx = wx - ex * k, by = wy - ey * k;
    d = mn(d, bx * bx + by * by);
    int a = y >= P[i][1], b = y < P[j][1], c = ex * wy > ey * wx;
    if ((a && b && c) || (!a && !b && !c)) s = -s;
  }
  return s * sqrtf(d);
}
#define N(P) ((int)(sizeof(P) / sizeof(P[0])))
#define LATHE(p, P) poly(P, N(P), h2((p).x, (p).z), (p).y)             // turned round the upright (a point on the axis goes at r = -1)
#define DISH(p, P) poly(P, N(P), h2((p).x, (p).y), (p).z)              // turned round the line of sight
static float slab(float d2, float z, float half, float r) { float a = d2 + r, b = fabsf(z) - half + r; return h2(mx(a, 0), mx(b, 0)) + mn(mx(a, b), 0) - r; }
static float blade(float d2, float z, float half, float slope) { float e = fabsf(z) - mn(half, -d2 * slope); return mx(d2, e) * 0.86f; }       // thins to nothing at its edge
/// a line through points, as wide as it says at each; u = how far along it is, w = how wide there
static float line2(const float (*P)[3], int n, float x, float y, float *u, float *w) {
  float best = 1e9f, U = 0, W = 0, L = 0;
  for (int i = 0; i + 1 < n; i++) {
    float ex = P[i + 1][0] - P[i][0], ey = P[i + 1][1] - P[i][1], wx = x - P[i][0], wy = y - P[i][1], l = h2(ex, ey), k = cl((wx * ex + wy * ey) / (l * l), 0, 1), r = P[i][2] + (P[i + 1][2] - P[i][2]) * k, d = h2(wx - ex * k, wy - ey * k) - r;
    if (d < best) { best = d; U = L + l * k; W = r; }
    L += l;
  }
  if (u) *u = U; if (w) *w = W; return best;
}

/// a flame standing at c, this tall and this wide; it leans and licks, and is where it was when the turn comes round
static float flame(V p, V c, float tall, float wide, float *heat) {
  float y = (p.y - c.y) / tall, a = 6.2831853f * t01;
  float sway = (sinf(a * 2 + y * 4.2f) * 0.10f + sinf(a * 3 - y * 7.0f) * 0.05f) * cl(y, 0, 1) * wide * 2.0f;
  V q = v3(p.x - c.x - sway, y, p.z - c.z - sway * 0.6f);
  float ang = atan2f(q.z, q.x), prof = y < 0 ? 0 : y < 0.26f ? sqrtf(cl(1 - (0.26f - y) * (0.26f - y) / 0.0676f, 0, 1)) : powf(cl(1 - (y - 0.26f) / 0.74f, 0, 1), 0.80f);
  prof *= 1 + 0.16f * sinf(ang * 3 + a * 2 + y * 5) * cl(y * 2, 0, 1);
  float r = h2(q.x, q.z), d = (r - wide * prof) * 0.62f;
  if (y < 0) d = h2(mx(r - wide * 0.1f, 0), -y * tall); if (y > 1) d = h2(r, (y - 1) * tall);
  *heat = cl(1.02f - y * 0.78f - 0.10f * sinf(ang * 2 - a * 3 + y * 9), 0, 1);
  return d;
}
static void fire(V p, V c, float tall, float wide, int m) { float h; float d = flame(p, c, tall, wide, &h); put(d, m, h); }
#endif
