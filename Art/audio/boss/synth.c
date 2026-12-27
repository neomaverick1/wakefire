// Plays a list of notes on instruments worked out from what they are made of: strings, brass, men's voices, plucked gut, reeds, bronze,
// skins, wood and clay. No recordings of anything.   synth <notes.bin> <out.f32>     (score.py writes the notes and reads the sound)
// notes.bin: int notes, int buses, float seconds, float hall (how long it rings), float wet; then 14 floats to a bus; then the notes.
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define SR 44100.0f
#define PI2 6.28318530718f
typedef struct { float t, d, f, v, pan, a, b, c; int inst, bus; } Ev;
typedef struct { float gain, hp, lsf, lsg, p1f, p1g, p1q, p2f, p2g, p2q, hsf, hsg, send, width; } Bus;
static inline int mxi(int a, int b) { return a > b ? a : b; }
static inline float cl(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
static inline float ss(float a, float b, float x) { x = cl((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }
typedef struct { uint32_t s; } Rnd;
static inline float rn(Rnd *r) { r->s ^= r->s << 13; r->s ^= r->s >> 17; r->s ^= r->s << 5; return (int32_t)r->s * 4.6566129e-10f; }
static inline float ga(Rnd *r) { return (rn(r) + rn(r) + rn(r)) * .58f; }
static inline float saw(float p, float d) { float x = 2 * p - 1; if (p < d) { float t = p / d; x -= t + t - t * t - 1; } else if (p > 1 - d) { float t = (p - 1) / d; x -= t * t + t + t + 1; } return x; }
typedef struct { float a, b; } Svf;
static inline float lp2(Svf *s, float x, float g, float k) { float a1 = 1 / (1 + g * (g + k)), v3 = x - s->b, v1 = a1 * s->a + g * a1 * v3, v2 = s->b + g * a1 * s->a + g * g * a1 * v3; s->a = 2 * v1 - s->a; s->b = 2 * v2 - s->b; return v2; }
static inline float bp2(Svf *s, float x, float g, float k) { float a1 = 1 / (1 + g * (g + k)), v3 = x - s->b, v1 = a1 * s->a + g * a1 * v3, v2 = s->b + g * a1 * s->a + g * g * a1 * v3; s->a = 2 * v1 - s->a; s->b = 2 * v2 - s->b; return v1 * k; }
static inline float hp2(Svf *s, float x, float g, float k) { float a1 = 1 / (1 + g * (g + k)), v3 = x - s->b, v1 = a1 * s->a + g * a1 * v3, v2 = s->b + g * a1 * s->a + g * g * a1 * v3; s->a = 2 * v1 - s->a; s->b = 2 * v2 - s->b; return x - k * v1 - v2; }
static inline float G(float f) { return tanf(3.14159265f * cl(f, 10, 19500) / SR); }
static inline void pans(float p, float *l, float *r) { float a = (cl(p, -1, 1) + 1) * .7853982f; *l = cosf(a); *r = sinf(a); }
typedef struct { float *L, *R; int N; float g; } Out;
static inline void add(Out *o, int i, float l, float r) { if (i >= 0 && i < o->N) { o->L[i] += l * o->g; o->R[i] += r * o->g; } }

// ------------------------------------------------------------------ many of them playing one line: strings, brass, horns, organs
typedef struct { int n; float det, at, dc, su, rl, cut, cenv, trk, q, vr, vd, vdl, scoop, sct, noise, nf, drive, spread, jit, pulse; } Sect;
static const Sect SECT[] = {
  /*0 bowed, held   */ {7, 8, .075f, .6f, .82f, .16f, 900, 2600, 1.6f, .9f, 5.6f, 13, .16f, 0, .03f, .030f, 2600, 0, .85f, .014f, 0},
  /*1 bowed, bounced*/ {6, 8, .008f, .085f, .10f, .07f, 700, 4600, 1.8f, .9f, 5.6f, 0, 1, 0, .03f, .10f, 3000, 0, .80f, .007f, 0},
  /*2 trombones     */ {4, 6, .030f, .22f, .78f, .10f, 180, 3400, 1.6f, 1.0f, 5.0f, 8, .30f, 45, .028f, .02f, 1500, 1.6f, .60f, .009f, 0},
  /*3 horns         */ {4, 6, .045f, .30f, .85f, .16f, 160, 1500, 1.7f, 1.0f, 5.0f, 7, .30f, 35, .035f, .02f, 900, .9f, .75f, .011f, 0},
  /*4 trumpets      */ {3, 5, .022f, .20f, .80f, .08f, 500, 5200, 1.8f, 1.1f, 5.4f, 12, .22f, 40, .022f, .02f, 2800, 1.3f, .40f, .007f, 0},
  /*5 reed organ    */ {4, 7, .030f, .1f, .95f, .07f, 700, 900, 2.6f, .8f, 6.2f, 5, .0f, 0, .03f, .012f, 1800, 0, .35f, .002f, .32f},
  /*6 low drone     */ {6, 9, .60f, 1, 1, .9f, 160, 260, 2.2f, 1.1f, .21f, 5, 0, 0, .03f, .010f, 400, 1.2f, .65f, 0, 0},
  /*7 basses, bowed */ {5, 7, .030f, .5f, .85f, .10f, 260, 1500, 2.2f, 1.0f, 5.0f, 6, .3f, 0, .03f, .045f, 1100, .8f, .30f, .010f, 0},
  /*8 driven bass   */ {2, 4, .004f, .26f, .45f, .05f, 90, 2300, 1.2f, 1.7f, 5, 0, 1, 0, .03f, .0f, 1000, 3.2f, .12f, 0, 0},
  /*9 bowed, driven hard (a bite on every note) */ {6, 9, .010f, .24f, .60f, .07f, 900, 5400, 1.6f, 1.2f, 6.0f, 9, .10f, 0, .03f, .09f, 2800, 1.5f, .80f, .006f, 0},
};
static void sect(const Ev *e, Out *o, const Sect *S, Rnd *r) {
  int n0 = (int)(e->t * SR), len = (int)((e->d + S->rl * 1.8f + S->jit) * SR); if (len < 8) return; float *l = calloc(len, 4), *w = calloc(len, 4); float nrm = .62f / sqrtf(S->n);
  for (int k = 0; k < S->n; k++) {
    float df = ga(r) * S->det, ph = .5f + .5f * rn(r), p2 = ph, vr = S->vr * (1 + .09f * rn(r)), vp = rn(r) * 3.14f, off = S->jit * fabsf(rn(r)), dr1 = .31f + .23f * fabsf(rn(r)), dp = rn(r) * 3.14f, gl, gr, inc = 0; pans(S->n > 1 ? S->spread * (2.0f * k / (S->n - 1) - 1) + .08f * rn(r) : 0, &gl, &gr); int io = (int)(off * SR);
    for (int i = io; i < len; i++) {
      if (((i - io) & 15) == 0) { float t = (i - io) / SR; float c = df + S->vd * ss(S->vdl, S->vdl + .30f, t) * sinf(PI2 * vr * t + vp) + 3.0f * sinf(PI2 * dr1 * t + dp) - S->scoop * expf(-t / S->sct) + (e->a ? e->a * 100 * expf(-t / (e->b > 0 ? e->b : .05f)) : 0); inc = e->f * exp2f(c / 1200) / SR; }
      ph += inc; if (ph >= 1) ph -= 1; float x = saw(ph, inc); if (S->pulse > 0) { p2 = ph + S->pulse; if (p2 >= 1) p2 -= 1; x = .8f * (x - saw(p2, inc)); } l[i] += x * gl * nrm; w[i] += x * gr * nrm;
    }
  }
  Svf fl = {0}, fr = {0}, gl = {0}, gr = {0}, nb = {0}; float g = 0, env = 0, gn = G(S->nf), pl, pr; pans(e->pan, &pl, &pr); pl *= 1.41f; pr *= 1.41f; float v = e->v, q = 1 / S->q; float lp = 0, lr = 0;
  for (int i = 0; i < len; i++) {
    float t = i / SR; if (t < S->at) env = .5f - .5f * cosf(3.14159f * t / S->at); else env = S->su + (1 - S->su) * expf(-(t - S->at) / S->dc * 2.2f); if (t > e->d) env *= expf(-(t - e->d) / S->rl * 4.0f);
    if ((i & 15) == 0) g = G(S->cut + S->trk * e->f + S->cenv * env * v * v * (.45f + .55f * expf(-t * 3)) * (e->c > 0 ? e->c : 1));
    float nz = rn(r) * S->noise * (S->at < .02f ? expf(-t * 38) * 3 : .5f + 1.5f * expf(-t * 20)); nz = bp2(&nb, nz, gn, .8f); float a = l[i] + nz, b = w[i] + nz * .9f;
    a = lp2(&fl, a, g, q); b = lp2(&fr, b, g, q); lp += (a - lp) * .62f; lr += (b - lr) * .62f; a = lp; b = lr; float k = env * v * (.35f + .65f * v);
    if (S->drive > 0) { a = tanhf(a * S->drive * (1 + v)) / (S->drive * .8f + .4f); b = tanhf(b * S->drive * (1 + v)) / (S->drive * .8f + .4f); }
    add(o, n0 + i, a * k * pl, b * k * pr);
  }
  (void)gl; (void)gr; free(l); free(w);
}

// ------------------------------------------------------------------ voices. b: the vowel (0 oo, 1 oh, 2 ah, 3 eh); c: 1 = shouted
static const float VOW[4][5][3] = { {{320, .9f, 9}, {700, .35f, 9}, {2500, .06f, 14}, {2850, .05f, 16}, {3400, .02f, 16}}, {{420, 1, 7}, {780, .62f, 8}, {2450, .13f, 13}, {2800, .13f, 15}, {3300, .05f, 16}},
  {{660, 1, 6}, {1080, .66f, 8}, {2550, .22f, 12}, {2900, .22f, 14}, {3500, .08f, 14}}, {{520, 1, 7}, {1700, .42f, 9}, {2480, .24f, 12}, {3000, .18f, 14}, {3700, .07f, 14}} };
static void choir(const Ev *e, Out *o, Rnd *r, int n) {
  int shout = e->c > .5f; float at = shout ? .014f : .10f, rl = shout ? .10f : .30f; int n0 = (int)(e->t * SR), len = (int)((e->d + rl * 1.8f + .03f) * SR); float *l = calloc(len, 4), *w = calloc(len, 4), nrm = .95f / sqrtf(n);
  for (int k = 0; k < n; k++) {
    float df = ga(r) * 11, ph = .5f + .5f * rn(r), vr = 5.3f * (1 + .10f * rn(r)), vp = rn(r) * 3.14f, vd = shout ? 6 : 24 + 8 * rn(r), dp = rn(r) * 3.14f, gl, gr, inc = 0, lo = 0; pans(.8f * (2.0f * k / mxi(1, n - 1) - 1), &gl, &gr); int io = (int)((shout ? .010f : .030f) * fabsf(rn(r)) * SR); float cut = 1 - expf(-PI2 * (900 + 1200 * e->v) / SR);
    for (int i = io; i < len; i++) { if (((i - io) & 15) == 0) { float t = (i - io) / SR; float c = df + vd * ss(.12f, .55f, t) * sinf(PI2 * vr * t + vp) + 5 * sinf(PI2 * .43f * t + dp) - (shout ? 60 : 30) * expf(-t / .05f) - (shout ? 260 * ss(e->d * .7f, e->d + .10f, t) : 0) + (e->a ? e->a * 100 * expf(-t / .07f) : 0); inc = e->f * exp2f(c / 1200) / SR; }
      ph += inc; if (ph >= 1) ph -= 1; lo += (saw(ph, inc) - lo) * cut; l[i] += lo * gl * nrm; w[i] += lo * gr * nrm; }
  }
  int vo = (int)cl(e->b, 0, 3); Svf A[5] = {{0}}, B[5] = {{0}}; float g[5], q[5]; for (int j = 0; j < 5; j++) { g[j] = G(VOW[vo][j][0] * (e->f > 260 ? 1.10f : 1)); q[j] = 1 / (VOW[vo][j][2] * .62f); } float pl, pr; pans(e->pan, &pl, &pr);
  for (int i = 0; i < len; i++) { float t = i / SR, env = t < at ? ss(0, at, t) : 1; if (shout) env *= .35f + .65f * expf(-t * 5); if (t > e->d) env *= expf(-(t - e->d) / rl * 4);
    float br = rn(r) * (shout ? .55f * expf(-t * 30) + .03f : .030f), a = 0, b = 0, x = l[i] + br, y = w[i] + br; for (int j = 0; j < 5; j++) { float k = VOW[vo][j][1] * (j > 1 ? .6f + .9f * e->v : 1); a += bp2(&A[j], x, g[j], q[j]) * k; b += bp2(&B[j], y, g[j], q[j]) * k; }
    a += .10f * l[i]; b += .10f * w[i]; float k = env * e->v * 1.9f * 1.41f; add(o, n0 + i, a * k * pl, b * k * pr); }
  free(l); free(w);
}

// ------------------------------------------------------------------ gut and wire, plucked or struck. b: how long it rings (s); c: where it is plucked (0 to .5)
typedef struct { int courses; float det, damp, ring, pos, hard, buzz, spread; } Pluck;
static const Pluck PLUCK[] = { /*0 oud*/ {2, 5, .42f, 1.5f, .16f, .55f, 0, .10f}, /*1 lyre*/ {1, 0, .20f, 3.2f, .24f, .75f, 0, 0}, /*2 santur*/ {3, 4, .10f, 3.4f, .11f, 1.0f, 0, .18f}, /*3 tanbur*/ {2, 6, .16f, 2.2f, .10f, .95f, .55f, .10f}, /*4 low gut*/ {2, 4, .55f, 1.8f, .20f, .45f, 0, .08f}, /*5 short, stopped*/ {2, 6, .50f, .16f, .18f, .60f, 0, .15f} };
static void pluck(const Ev *e, Out *o, const Pluck *P, Rnd *r) {
  float ring = e->b > 0 ? e->b : P->ring; float d = e->d > 0 ? e->d : ring; int n0 = (int)(e->t * SR), len = (int)((fminf(ring * 1.1f, d + .18f) + .05f) * SR); float pl, pr;
  for (int k = 0; k < P->courses; k++) {
    float f = e->f * exp2f((P->courses > 1 ? P->det * (2.0f * k / (P->courses - 1) - 1) + rn(r) : 0) / 1200), damp = P->damp * (1.25f - .5f * e->v), T = SR / f - damp; int M = (int)T + 8; float *q = calloc(M, 4), gg = powf(.001f, 1 / (f * ring)); int nx = (int)(SR / f) + 1; float lo = 0, last = 0, cmb = (e->c > 0 ? e->c : P->pos) * SR / f; float *x = calloc(nx + (int)cmb + 4, 4); float hd = 1 - expf(-PI2 * (900 + 9000 * P->hard * e->v) / SR);
    for (int i = 0; i < nx; i++) { lo += (rn(r) - lo) * hd; x[i] += lo; x[i + (int)cmb] -= lo * .85f; } int nn = nx + (int)cmb; int wr = 0; float dc = 0, y1 = 0; pans(e->pan + P->spread * (P->courses > 1 ? 2.0f * k / (P->courses - 1) - 1 : 0), &pl, &pr); int lag = (int)(k * .0035f * SR); float amp = e->v * 1.5f / sqrtf(P->courses), hp = 0, hx = 0;
    for (int i = 0; i < len; i++) {
      float rd = wr - T; while (rd < 0) rd += M; int i0 = (int)rd; float fr = rd - i0; float a = q[(i0 + M - 1) % M], b = q[i0 % M], c = q[(i0 + 1) % M], dd = q[(i0 + 2) % M]; float s = b + .5f * fr * (c - a + fr * (2 * a - 5 * b + 4 * c - dd + fr * (3 * (b - c) + dd - a)));
      float y = (s * (1 - damp) + last * damp) * gg; last = s; if (i < nn) y += x[i]; q[wr] = y; if (++wr >= M) wr = 0;
      float t = i / SR, u = y; dc += (u - dc) * .002f; u -= dc; if (P->buzz > 0) { float h = tanhf(u * 7); hp = .82f * (hp + h - hx); hx = h; u += hp * P->buzz * .35f * fminf(1, fabsf(u) * 9); } y1 += (u - y1) * .75f; float env = t > d ? expf(-(t - d) * 26) : 1; add(o, n0 + lag + i, y1 * amp * env * pl, y1 * amp * env * pr);
    }
    free(q); free(x);
  }
}

// ------------------------------------------------------------------ breath. 0 zurna (loud, two reeds), 1 duduk (dark), 2 ney (a reed cut slantwise), 3 the ram's horn
static void reed(const Ev *e, Out *o, int kind, Rnd *r) {
  static const float AT[4] = {.022f, .070f, .055f, .060f}, RL[4] = {.05f, .12f, .12f, .16f}, VD[4] = {26, 22, 16, 10}, VR[4] = {5.9f, 5.1f, 5.4f, 4.4f}; int n0 = (int)(e->t * SR), len = (int)((e->d + RL[kind] * 1.8f) * SR); float ph = .5f, inc = 0, vp = rn(r) * 3.14f, pl, pr; pans(e->pan, &pl, &pr); Svf a = {0}, b = {0}, c = {0}, d = {0}, n = {0}; float lo = 0;
  static const float F[4][3] = {{980, 1850, 3100}, {470, 1080, 2100}, {900, 1800, 3000}, {420, 980, 1700}}; float ga_ = G(F[kind][0]), gb = G(F[kind][1]), gc = G(F[kind][2]), gn = G(fminf(e->f * 2.02f, 9000)); float dp = rn(r) * 3;
  for (int i = 0; i < len; i++) {
    float t = i / SR; if ((i & 15) == 0) { float ct = VD[kind] * ss(.14f, .5f, t) * (e->c > 0 ? e->c : 1) * sinf(PI2 * VR[kind] * t + vp) + 4 * sinf(PI2 * .7f * t + dp) + (e->a ? e->a * 100 * expf(-t / (e->b > 0 ? e->b : .06f)) : 0) - (kind == 3 ? 130 * expf(-t / .06f) : 25 * expf(-t / .02f)); inc = e->f * exp2f(ct / 1200) / SR; }
    ph += inc; if (ph >= 1) ph -= 1; float env = ss(0, AT[kind], t) * (.86f + .14f * expf(-t * 4)); if (t > e->d) env *= expf(-(t - e->d) / RL[kind] * 4); float x;
    if (kind == 2) { float s = sinf(PI2 * ph), s2 = sinf(PI2 * 2 * ph), s3 = sinf(PI2 * 3 * ph), nz = rn(r) * (.55f + 1.6f * expf(-t * 22)); x = s + (.30f + .25f * e->v) * s2 + .13f * s3 + bp2(&n, nz, gn, .16f) * 1.2f; x *= .42f; }
    else { float p2 = ph + (kind == 0 ? .16f : kind == 1 ? .42f : .30f); if (p2 >= 1) p2 -= 1; x = saw(ph, inc) - saw(p2, inc); x = x * .5f + rn(r) * (kind == 1 ? .03f : .015f); float y = bp2(&a, x, ga_, .30f) * 1.0f + bp2(&b, x, gb, .22f) * (kind == 0 ? 1.1f : .45f) + bp2(&c, x, gc, .20f) * (kind == 0 ? 1.0f : .12f); lo += (x - lo) * (kind == 0 ? .30f : .10f); x = y + lo * .35f; if (kind == 0) x = tanhf(x * 1.8f) * .55f; else if (kind == 3) x = tanhf(x * (1.2f + 1.8f * e->v)) * .7f; }
    float k = env * e->v * (.4f + .6f * e->v) * 1.41f; add(o, n0 + i, x * k * pl, x * k * pr);
  }
  (void)d;
}

// ------------------------------------------------------------------ what rings when it is struck: a list of ways of ringing (how high, how loud, how long)
static void modes(const Ev *e, Out *o, const float (*m)[3], int n, float f, float amp, float wide, float bend, float bt, Rnd *r) {
  float pl, pr; int n0 = (int)(e->t * SR); for (int k = 0; k < n; k++) { float fq = f * m[k][0]; if (fq > 18500) continue; float dec = m[k][2], g = amp * m[k][1] * (1 + .12f * rn(r)); int len = (int)(fminf(dec * 5.5f, 9.0f) * SR); pans(e->pan + wide * rn(r), &pl, &pr); pl *= 1.41f; pr *= 1.41f; float ph = 0, ed = expf(-1 / (dec * SR)), en = g;
    if (bend == 0) { float w = PI2 * fq / SR, c = 2 * cosf(w), s1 = -sinf(w), s2 = -sinf(2 * w); for (int i = 0; i < len; i++) { float s = c * s1 - s2; s2 = s1; s1 = s; float at = i < 40 ? i / 40.0f : 1; add(o, n0 + i, s * en * at * pl, s * en * at * pr); en *= ed; } }
    else for (int i = 0; i < len; i++) { float t = i / SR; ph += fq * (1 + bend * expf(-t / bt)) / SR; ph -= floorf(ph); float s = sinf(PI2 * ph), at = i < 24 ? i / 24.0f : 1; add(o, n0 + i, s * en * at * pl, s * en * at * pr); en *= ed; } }
}
static void burst(const Ev *e, Out *o, float amp, float f, float q, float dec, float at, int kind, float wide, Rnd *r) {      // a breath of noise. kind 0 band, 1 above, 2 below
  Svf a = {0}, b = {0}; float g = G(f), k = 1 / q, pl, pr; pans(e->pan, &pl, &pr); pl *= 1.41f; pr *= 1.41f; int n0 = (int)(e->t * SR), len = (int)((at + dec * 6) * SR);
  for (int i = 0; i < len; i++) { float t = i / SR, en = t < at ? t / at : expf(-(t - at) / dec), x = rn(r), y = wide > 0 ? x * (1 - wide) + rn(r) * wide : x; x = kind == 0 ? bp2(&a, x, g, k) : kind == 1 ? hp2(&a, x, g, k) : lp2(&a, x, g, k); y = kind == 0 ? bp2(&b, y, g, k) : kind == 1 ? hp2(&b, y, g, k) : lp2(&b, y, g, k); add(o, n0 + i, x * en * amp * pl, y * en * amp * pr); }
}
static const float SKIN_[7][3] = {{1, 1, .50f}, {1.594f, .55f, .22f}, {2.136f, .34f, .15f}, {2.296f, .26f, .13f}, {2.653f, .18f, .10f}, {2.918f, .14f, .08f}, {3.60f, .10f, .06f}};
static const float TIMP[6][3] = {{1, 1, .95f}, {1.504f, .62f, .75f}, {1.995f, .38f, .55f}, {2.494f, .22f, .40f}, {2.98f, .12f, .30f}, {.60f, .20f, .12f}};
static const float BAR[5][3] = {{1, 1, .55f}, {2.756f, .75f, .36f}, {5.404f, .62f, .22f}, {8.933f, .42f, .13f}, {13.34f, .25f, .08f}};
static const float TINE[4][3] = {{1, 1, .85f}, {2.002f, .10f, .5f}, {6.27f, .20f, .10f}, {17.5f, .08f, .03f}};
static const float BELL[11][3] = {{.5f, .55f, 3.4f}, {1, .60f, 2.6f}, {1.194f, .62f, 2.2f}, {1.506f, .30f, 1.5f}, {2.0f, .75f, 1.7f}, {2.514f, .32f, 1.0f}, {2.662f, .28f, .9f}, {3.011f, .30f, .8f}, {4.166f, .26f, .55f}, {5.43f, .18f, .38f}, {6.79f, .12f, .28f}};
static const float WOOD_[4][3] = {{1, 1, .030f}, {2.42f, .60f, .020f}, {4.05f, .35f, .012f}, {6.6f, .18f, .007f}};
static const float CLAY_[4][3] = {{1, 1, .024f}, {1.63f, .80f, .020f}, {2.60f, .55f, .014f}, {4.3f, .30f, .009f}};
static const float COW[6][3] = {{1, 1, .16f}, {1.504f, .80f, .13f}, {2.31f, .40f, .10f}, {3.02f, .34f, .08f}, {4.11f, .22f, .06f}, {5.43f, .16f, .05f}};

static void gong(const Ev *e, Out *o, Rnd *r) {      // sheet bronze: it speaks low and then opens upwards
  int n0 = (int)(e->t * SR); float big = e->b > 0 ? e->b : 1; for (int k = 0; k < 64; k++) { float u = (k + .5f + .4f * rn(r)) / 64, f = e->f * powf(46, u * u * .35f + u * .65f) * (1 + .01f * rn(r)), rise = .004f + .42f * u * u, dec = (3.4f * big) * powf(1 - u * .82f, 1.6f) + .12f, g = e->v * .24f * powf(1 - u * .72f, 1.1f) * (.6f + .4f * fabsf(rn(r))); if (f > 13000) continue; int len = (int)(fminf((dec + rise) * 5, 12) * SR); float pl, pr, w = PI2 * f / SR, c = 2 * cosf(w), s1 = -sinf(w), s2 = -sinf(2 * w), en = 1, ed = expf(-1 / (dec * SR)); pans(e->pan + .7f * rn(r), &pl, &pr); float up = 0, uk = 1 - expf(-1 / (rise * SR));
    for (int i = 0; i < len; i++) { float s = c * s1 - s2; s2 = s1; s1 = s; up += (1 - up) * uk; float x = s * g * en * up; en *= ed; add(o, n0 + i, x * pl, x * pr); } } }
static void crash(const Ev *e, Out *o, float dec, float lo, Rnd *r) { Ev q = *e; for (int k = 0; k < 40; k++) { float m[1][3] = {{1, .05f + .05f * fabsf(rn(r)), dec * (.35f + .65f * fabsf(rn(r)))}}; modes(&q, o, m, 1, lo * powf(4.2f, .5f + .5f * rn(r)), e->v * .55f, .8f, 0, 1, r); } burst(e, o, e->v * .26f, lo * 1.4f, .7f, dec * .55f, .001f, 1, 1, r); burst(e, o, e->v * .5f, 5200, .7f, .03f, .0005f, 1, .5f, r); }

static void play(const Ev *e0, Out *o, Rnd *r) {
  Ev e = *e0; int n0 = (int)(e.t * SR);
  if (e.inst < 10) { sect(&e, o, &SECT[e.inst], r); return; }
  switch (e.inst) {
    case 10: choir(&e, o, r, 9); break;                 // men
    case 11: choir(&e, o, r, 12); break;                // all of them
    case 12: case 13: case 14: case 15: case 16: case 17: pluck(&e, o, &PLUCK[e.inst - 12], r); break;
    case 18: case 19: case 20: case 21: reed(&e, o, e.inst - 18, r); break;
    case 22: modes(&e, o, TINE, 4, e.f, e.v * .55f, .10f, 0, 1, r); e.t += .0008f; modes(&e, o, TINE, 1, e.f * 1.003f, e.v * .20f, .3f, 0, 1, r); burst(&e, o, e.v * .10f, 5200, 1, .004f, .0004f, 0, 0, r); break;          // musical box
    case 23: modes(&e, o, BELL, 11, e.f, e.v * .40f, .15f, 0, 1, r); modes(&e, o, BELL, 5, e.f * 1.0035f, e.v * .16f, .5f, 0, 1, r); burst(&e, o, e.v * .22f, 3200, .8f, .012f, .0005f, 0, .3f, r); break;             // bell
    case 24: gong(&e, o, r); burst(&e, o, e.v * .5f, 160, .7f, .05f, .002f, 2, .2f, r); break;
    case 25: modes(&e, o, BAR, 5, e.f, e.v * .34f, .12f, 0, 1, r); modes(&e, o, BAR, 5, e.f * 1.017f, e.v * .24f, .3f, 0, 1, r); burst(&e, o, e.v * .55f, 4200, .7f, .010f, .0004f, 1, .4f, r); break;                 // hammer on an anvil
    case 26: crash(&e, o, e.b > 0 ? e.b : 1.1f, 2600, r); break;
    case 27: { int n = 3 + (int)(2 * fabsf(rn(r))); for (int k = 0; k < n; k++) { Ev q = e; q.t += .024f * fabsf(rn(r)) * (k > 0); float m[2][3] = {{1, .6f, .045f}, {1.47f, .4f, .035f}}; modes(&q, o, m, 2, 4300 + 3200 * fabsf(rn(r)), e.v * .22f, .5f, 0, 1, r); } burst(&e, o, e.v * .14f, 7000, .7f, .022f, .001f, 1, .6f, r); break; }     // coin
    case 28: { float f = e.f > 0 ? e.f : 62; modes(&e, o, SKIN_, 7, f, e.v * .95f, .10f, .28f, .035f, r); burst(&e, o, e.v * .75f, 420, .9f, .028f, .001f, 0, .2f, r); burst(&e, o, e.v * .32f, 2600, .7f, .006f, .0004f, 1, .2f, r); break; }      // the big drum
    case 29: { float f = e.f > 0 ? e.f : 88; modes(&e, o, SKIN_, 4, f, e.v * .80f, .06f, .18f, .025f, r); burst(&e, o, e.v * .40f, 620, 1, .018f, .001f, 0, .2f, r); break; }                                                              // frame drum, the middle
    case 30: { float m[3][3] = {{1, .5f, .030f}, {1.52f, .4f, .022f}, {2.4f, .3f, .016f}}; modes(&e, o, m, 3, e.f > 0 ? e.f : 780, e.v * .42f, .10f, 0, 1, r); burst(&e, o, e.v * .62f, 2700, 1.1f, .020f, .0005f, 0, .25f, r); break; }                // frame drum, the rim
    case 31: { float m[2][3] = {{1, .8f, .055f}, {1.75f, .5f, .040f}}; modes(&e, o, m, 2, e.f > 0 ? e.f : 196, e.v * .50f, .05f, .10f, .02f, r); burst(&e, o, e.v * .62f, 2400, .6f, .055f, .0008f, 1, .5f, r); break; }                         // side drum
    case 32: { Ev q = e; modes(&q, o, TIMP, 6, e.f, e.v * .72f, .08f, .015f, .05f, r); burst(&e, o, e.v * .40f, 240, .8f, .030f, .001f, 2, .1f, r); break; }                                                                              // kettledrum
    case 33: for (int k = 0; k < 5; k++) { Ev q = e; q.t += .026f * fabsf(rn(r)); q.pan = cl(e.pan + .6f * rn(r), -1, 1); float m[1][3] = {{1, 1, .070f}}; modes(&q, o, m, 1, 54 + 10 * rn(r), e.v * .42f, .1f, .5f, .02f, r); burst(&q, o, e.v * .34f, 260, .7f, .030f, .001f, 2, .3f, r); burst(&q, o, e.v * .07f, 1900, .7f, .020f, .001f, 0, .3f, r); } break;            // feet
    case 34: for (int k = 0; k < 6; k++) { Ev q = e; q.t += .020f * fabsf(rn(r)); q.pan = cl(e.pan + .7f * rn(r), -1, 1); burst(&q, o, e.v * .20f, 1100 + 500 * rn(r), 1.4f, .016f, .0005f, 0, .4f, r); } break;                                                // hands
    case 35: modes(&e, o, WOOD_, 4, (e.f > 0 ? e.f : 430) * (1 + .05f * rn(r)), e.v * .75f, .10f, 0, 1, r); burst(&e, o, e.v * .18f, 1600, 1, .006f, .0004f, 0, 0, r); break;                                                                 // a knuckle on wood
    case 36: modes(&e, o, CLAY_, 4, (e.f > 0 ? e.f : 1450) * (1 + .03f * rn(r)), e.v * .55f, .10f, 0, 1, r); burst(&e, o, e.v * .22f, 3000, 1, .005f, .0003f, 0, 0, r); break;                                                             // clay put down on a board
    case 37: { float m[2][3] = {{1, 1, .20f}, {2.7f, .22f, .06f}}; modes(&e, o, m, 2, e.f > 0 ? e.f : 104, e.v * .85f, .05f, e.a ? e.a : .55f, .045f, r); burst(&e, o, e.v * .25f, 900, 2, .012f, .001f, 0, .1f, r); break; }                                 // a clay pot, slapped
    case 38: modes(&e, o, COW, 6, e.f > 0 ? e.f : 540, e.v * .34f, .06f, 0, 1, r); burst(&e, o, e.v * .16f, 3500, .8f, .006f, .0004f, 0, 0, r); break;                                                                                 // the bell on a cow
    case 39: burst(&e, o, e.v * .30f, 6200, .8f, .028f, .018f, 1, .4f, r); break;                                                                                                                                              // seeds in a gourd
    case 40: { float m[1][3] = {{1, 1, .75f}}; modes(&e, o, m, 1, e.f > 0 ? e.f : 34, e.v * 1.1f, .02f, .9f, .09f, r); burst(&e, o, e.v * .8f, 300, .7f, .11f, .001f, 2, .4f, r); burst(&e, o, e.v * .22f, 1800, .7f, .09f, .001f, 0, .8f, r); break; }         // the ground, struck
    case 41: { Svf a = {0}, b = {0}, c = {0}; float pl, pr; pans(e.pan, &pl, &pr); int len = (int)(e.d * 1.15f * SR); for (int i = 0; i < len; i++) { float t = i / SR, u = t / e.d, en = ss(0, .35f, u) * ss(1.12f, .55f, u); float f = (e.f > 0 ? e.f : 210) * (1 + 1.5f * ss(0, .5f, u) * ss(1.1f, .5f, u)); float g1 = G(f), g2 = G(f * 2.7f), g3 = G(90); float n = rn(r), x = bp2(&a, n, g1, .45f) * 1.3f + bp2(&b, n, g2, .5f) * .55f + lp2(&c, n, g3, .9f) * 1.0f; x = tanhf(x * 2.0f) * en * e.v * .8f; add(o, n0 + i, x * pl * 1.41f, x * pr * 1.41f); } break; }                // a bellows, or something breathing
    case 42: { Svf a = {0}, b = {0}; int len = (int)(e.d * SR); for (int i = 0; i < len; i++) { float t = i / SR, u = t / e.d, en = powf(sinf(3.14159f * u), 2.2f); float g1 = G(180 + 820 * en), pl, pr, n = rn(r); if (1) { pans((e.a ? e.a : 1) * (2 * u - 1) * .9f, &pl, &pr); } float x = (bp2(&a, n, g1, .7f) + .4f * bp2(&b, n, G(2600), 1.2f) * en) * en * e.v * .75f; add(o, n0 + i, x * pl * 1.41f, x * pr * 1.41f); } break; }                                   // something heavy going by
    case 43: { float ph = 0, pl, pr; Svf a = {0}, b = {0}, c = {0}; pans(e.pan, &pl, &pr); int len = (int)(e.d * SR); float g1 = G(e.f > 0 ? e.f : 640), g2 = G((e.f > 0 ? e.f : 640) * 1.9f), g3 = G((e.f > 0 ? e.f : 640) * 3.7f), rate = 0; for (int i = 0; i < len + 4000; i++) { float t = i / SR, u = cl(t / e.d, 0, 1), imp = 0; rate = 26 + 60 * sinf(3.14159f * u) + 14 * sinf(t * 21); if (i < len) { ph += rate / SR * (1 + .25f * rn(r)); if (ph >= 1) { ph -= 1; imp = (6 + 5 * rn(r)) * sinf(3.14159f * u); } } float x = bp2(&a, imp, g1, .06f) + .7f * bp2(&b, imp, g2, .05f) + .35f * bp2(&c, imp, g3, .05f); add(o, n0 + i, x * e.v * 1.3f * pl, x * e.v * 1.3f * pr); } break; }                                                      // wood or rope that has weight on it
    case 44: { float m[3][3] = {{1, 1, .010f}, {1.62f, .8f, .007f}, {3.1f, .4f, .004f}}; modes(&e, o, m, 3, e.f > 0 ? e.f : 2100, e.v * .60f, .05f, 0, 1, r); float k[1][3] = {{1, .5f, .028f}}; modes(&e, o, k, 1, 310, e.v * .4f, .05f, 0, 1, r); break; }          // a clock
    case 45: { Svf a = {0}, b = {0}; int len = (int)(e.d * SR); float ph = 0; for (int i = 0; i < len; i++) { float u = i / (float)len, en = u * u * u, g1 = G(300 + 7000 * u * u), n = rn(r); ph += (e.f > 0 ? e.f : 55) * exp2f(u * 2) / SR; ph -= floorf(ph); float x = bp2(&a, n, g1, .8f) * .7f + (2 * ph - 1) * .12f, y = bp2(&b, rn(r), g1, .8f) * .7f + (2 * ph - 1) * .12f; add(o, n0 + i, x * en * e.v * .8f, y * en * e.v * .8f); } break; }                                 // something coming
    case 46: { Ev q = e; float m[1][3] = {{1, 1, .16f}}; modes(&q, o, m, 1, 48, e.v * 1.1f, 0, 1.7f, .020f, r); burst(&e, o, e.v * .25f, 3000, .7f, .004f, .0003f, 0, 0, r); break; }                                                                                          // a kick
  }
}

// ------------------------------------------------------------------ the desk: each group of players through its own channel, into one hall
static void channel(float *L, float *R, int N, const Bus *b) {
  // peaks and shelves, as biquads
  float co[5][5]; int nc = 0;
#define PEAK(f0, gdb, q0) if (f0 > 0 && gdb != 0) { float A = powf(10, gdb / 40), w = PI2 * f0 / SR, al = sinf(w) / (2 * q0), a0 = 1 + al / A; co[nc][0] = (1 + al * A) / a0; co[nc][1] = -2 * cosf(w) / a0; co[nc][2] = (1 - al * A) / a0; co[nc][3] = -2 * cosf(w) / a0; co[nc][4] = (1 - al / A) / a0; nc++; }
#define SHELF(f0, gdb, hi) if (f0 > 0 && gdb != 0) { float A = powf(10, gdb / 40), w = PI2 * f0 / SR, cs = cosf(w) * (hi ? -1 : 1), al = sinf(w) * .7071f, sq = 2 * sqrtf(A) * al, a0 = (A + 1) + (A - 1) * cs + sq; co[nc][0] = A * ((A + 1) - (A - 1) * cs + sq) / a0; co[nc][1] = (hi ? -1 : 1) * 2 * A * ((A - 1) - (A + 1) * cs) / a0; co[nc][2] = A * ((A + 1) - (A - 1) * cs - sq) / a0; co[nc][3] = (hi ? -1 : 1) * -2 * ((A - 1) + (A + 1) * cs) / a0; co[nc][4] = ((A + 1) + (A - 1) * cs - sq) / a0; nc++; }
  SHELF(b->lsf, b->lsg, 0) PEAK(b->p1f, b->p1g, b->p1q) PEAK(b->p2f, b->p2g, b->p2q) SHELF(b->hsf, b->hsg, 1)
  Svf hl = {0}, hr = {0}; float gh = G(b->hp > 0 ? b->hp : 20); double z[5][4]; memset(z, 0, sizeof z);
  for (int i = 0; i < N; i++) { float l = hp2(&hl, L[i], gh, 1.2f), r = hp2(&hr, R[i], gh, 1.2f); for (int k = 0; k < nc; k++) { double yl = co[k][0] * l + z[k][0]; z[k][0] = co[k][1] * l - co[k][3] * yl + z[k][1]; z[k][1] = co[k][2] * l - co[k][4] * yl; l = yl; double yr = co[k][0] * r + z[k][2]; z[k][2] = co[k][1] * r - co[k][3] * yr + z[k][3]; z[k][3] = co[k][2] * r - co[k][4] * yr; r = yr; }
    float m = .5f * (l + r), s = .5f * (l - r) * b->width; L[i] = (m + s) * b->gain; R[i] = (m - s) * b->gain; }
}
static void hall(const float *in, const float *in2, float *L, float *R, int N, float ring) {
  enum { K = 16 }; static const int D[K] = {1187, 1361, 1523, 1693, 1879, 2069, 2251, 2467, 2689, 2903, 3137, 3361, 3607, 3851, 4099, 4373}; float *d[K]; int p[K]; float g[K], lo[K]; for (int k = 0; k < K; k++) { d[k] = calloc(D[k] + 64, 4); p[k] = 0; g[k] = powf(.001f, D[k] / SR / ring); lo[k] = 0; }
  enum { AP = 4 }; static const int A[AP] = {229, 557, 383, 811}; float *a1[AP], *a2[AP]; int ap[AP] = {0}; for (int k = 0; k < AP; k++) { a1[k] = calloc(A[k], 4); a2[k] = calloc(A[k], 4); } int pre = (int)(.019f * SR);
  static const int ER[8] = {331, 677, 1013, 1427, 1789, 2203, 2741, 3319}; static const float EG[8] = {.42f, .36f, .33f, .27f, .24f, .20f, .16f, .12f};
  for (int i = 0; i < N; i++) {
    float x = i >= pre ? in[i - pre] : 0, y = i >= pre ? in2[i - pre] : 0; for (int k = 0; k < AP; k++) { float *q = a1[k], v = q[ap[k]]; float u = x + .62f * v; q[ap[k]] = u; x = v - .62f * u; q = a2[k]; v = q[ap[k]]; u = y + .62f * v; q[ap[k]] = u; y = v - .62f * u; if (++ap[k] >= A[k]) ap[k] = 0; }
    float o[K], sum = 0; for (int k = 0; k < K; k++) { o[k] = d[k][p[k]]; lo[k] += (o[k] - lo[k]) * .46f; o[k] = lo[k] * g[k]; sum += o[k]; } sum *= 2.0f / K; float l = 0, r = 0; for (int k = 0; k < K; k++) { d[k][p[k]] = o[k] - sum + (k & 1 ? y : x) * .30f; if (++p[k] >= D[k]) p[k] = 0; if (k & 1) r += (k & 2 ? -1 : 1) * o[k]; else l += (k & 2 ? -1 : 1) * o[k]; }
    float el = 0, er = 0; for (int k = 0; k < 8; k++) { int j = i - ER[k]; if (j >= 0) { el += EG[k] * (k & 1 ? in2[j] : in[j]); er += EG[k] * (k & 1 ? in[j] : in2[j]); } } L[i] = l * .62f + el * .34f; R[i] = r * .62f + er * .34f;
  }
  for (int k = 0; k < K; k++) free(d[k]);
}

int main(int c, char **v) {
  FILE *f = fopen(v[1], "rb"); int nE, nB; float hd[3]; if (!f || fread(&nE, 4, 1, f) != 1 || fread(&nB, 4, 1, f) != 1 || fread(hd, 4, 3, f) != 3) return 2; int N = (int)(hd[0] * SR); Bus *B = malloc(nB * sizeof(Bus)); Ev *E = malloc(nE * sizeof(Ev)); int nI; float gI[96]; if (fread(B, sizeof(Bus), nB, f) != (size_t)nB || fread(&nI, 4, 1, f) != 1 || nI > 96 || fread(gI, 4, nI, f) != (size_t)nI || fread(E, sizeof(Ev), nE, f) != (size_t)nE) return 3; fclose(f);
  float *S = calloc((size_t)N * 2 * nB, 4), *ml = calloc(N, 4), *mr = calloc(N, 4), *sl = calloc(N, 4), *sr = calloc(N, 4), *rl = calloc(N, 4), *rr = calloc(N, 4); float rms[64], pk[64];
#pragma omp parallel for schedule(dynamic, 1)
  for (int b = 0; b < nB; b++) { Out o = {S + (size_t)N * 2 * b, S + (size_t)N * (2 * b + 1), N, 1}; for (int i = 0; i < nE; i++) if (E[i].bus == b) { o.g = gI[E[i].inst]; Rnd r = {(uint32_t)(i * 2654435761u + 12345) | 1}; for (int k = 0; k < 4; k++) rn(&r); play(&E[i], &o, &r); } channel(o.L, o.R, N, &B[b]); double a = 0; float p = 0; for (int i = 0; i < N; i++) { a += o.L[i] * o.L[i] + o.R[i] * o.R[i]; p = fmaxf(p, fmaxf(fabsf(o.L[i]), fabsf(o.R[i]))); } rms[b] = sqrtf(a / (2 * N)); pk[b] = p; }
  for (int b = 0; b < nB; b++) { float *l = S + (size_t)N * 2 * b, *r = S + (size_t)N * (2 * b + 1), s = B[b].send; for (int i = 0; i < N; i++) { ml[i] += l[i]; mr[i] += r[i]; sl[i] += l[i] * s; sr[i] += r[i] * s; } fprintf(stderr, "%d %.4f %.3f\n", b, rms[b], pk[b]); }
  hall(sl, sr, rl, rr, N, hd[1]); f = fopen(v[2], "wb"); float *w = malloc(N * 8); for (int i = 0; i < N; i++) { w[2 * i] = ml[i] + rl[i] * hd[2]; w[2 * i + 1] = mr[i] + rr[i] * hd[2]; } fwrite(w, 8, N, f); fclose(f);
  if (c > 3) { f = fopen(v[3], "wb"); fwrite(S, 4, (size_t)N * 2 * nB, f); fclose(f); }
  return 0;
}
