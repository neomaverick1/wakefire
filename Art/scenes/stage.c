// Draws a scene.  stage <shot> <layer> <width> <height> <when 0..1> [rays a side to a pixel]
// Writes width x height x 8 bytes: red, green, blue, how much of it is there, how far off, how much light it gives, what it is, 0.
#include "stage.h"
#include "ramps.h"            // (written by paint.py out of the ramps the rest of the game is painted with)
#include "scenes.c"

_Thread_local int LAYER; _Thread_local float TT_; float WHEN; static int WANT;
static const Scene *S; static Shot C;
static inline float map(V p) { D = 1e9f; M = 0; T = 0; LAYER = WANT; S->set(p); return D; }
/// everything there is, whatever layer it is in: a man on one layer throws his shadow on the floor of another
static inline float all(V p) { D = 1e9f; M = 0; T = 0; for (LAYER = 0; LAYER < S->layers; LAYER++) S->set(p); LAYER = WANT; return D; }

/// everything but the layer that is wanted
static inline float rest(V p) { D = 1e9f; M = 0; T = 0; for (LAYER = 0; LAYER < S->layers; LAYER++) if (LAYER != WANT) S->set(p); LAYER = WANT; return D; }

/// the night over Ashkel: stars of three sizes, a band of them, thin cloud with the moon in it
static V sky(V d) {
  float up = cl(d.y, -.2f, 1), az = atan2f(d.x, -d.z);
  if (C.sky == 2) { float sh = ss(.50f, .86f, vn(az * 9 + up * 2.6f + 3 + .22f * sw(1, 0), 1.5f)) * .6f + ss(.55f, .9f, vn(az * 23 + up * 5.0f + .40f * sw(1, 2), 4.5f)) * .4f; return add(mul(C.haze, .42f + 1.0f * ss(-.05f, .75f, up)), mul(v3(.16f, .42f, .50f), sh * ss(-.02f, .55f, up) * .55f)); }      // under the sea: light coming down through it
  V c = lerpv(C.haze, C.dim_up, ss(-.02f, .62f, up)); c = mul(c, .60f + .25f * up);
  for (int k = 0; k < 3; k++) { float s = 46 + 38 * k, x = az * s, y = asinf(cl(d.y, -1, 1)) * s, X = floorf(x), Y = floorf(y), h = h1(X + k * 31, Y); if (h > .955f - .02f * k) { float sx = X + .2f + .6f * h1(X, Y + 7), sy = Y + .2f + .6f * h1(X + 3, Y), q = h2(x - sx, y - sy), b = (h - .955f + .02f * k) * 22; if (q < .30f) { float g = b * (1 - q / .30f) * ss(.0f, .25f, up); c = add(c, mul(v3(.80f, .88f, 1.0f), g)); } } }
  float band = fbm(az * 3 + up * 5, up * 6 - az * 2); c = add(c, mul(v3(.10f, .12f, .24f), ss(.46f, .80f, band) * ss(.1f, .5f, up)));
  for (int i = 0; i < C.lamps; i++) if (C.lamp[i].far == 1) {
    float m = dot(d, nrm(C.lamp[i].at)); V k = C.lamp[i].col; if (m > .99925f) { V t = nrm(sub(d, mul(nrm(C.lamp[i].at), m))); float r = sqrtf((1 - m) / .00075f), sea = fbm(t.x * r * 2.2f + 9, t.y * r * 2.2f + 4); return mul(v3(1.0f, .97f, .86f), 1.05f - .30f * ss(.45f, .62f, sea) - .10f * r * r); }
    c = add(c, mul(k, .20f * powf(cl(m, 0, 1), 260) + .10f * powf(cl(m, 0, 1), 28)));
  }
  float cd = fbm(az * 2.4f + 3, up * 9.0f + .3f * az), cv = ss(.50f, .78f, cd) * ss(.85f, .15f, up); c = lerpv(c, add(mul(C.haze, .85f), mul(C.lamps ? C.lamp[0].col : v3(0, 0, 0), .10f)), cv * .55f);
  return c;
}
static V paint_of(int m, float tone) { const Ramp *r = &RAMP[m]; float x = cl(tone, 0, .999f) * (r->n - 1); int i = (int)x; float f = x - i; const float *a = r->c[i], *b = r->c[i + 1 < r->n ? i + 1 : i]; return v3(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f); }
static float envm(V r, V *tint) {      // what metal sees round it: the dark, the ground, and every lamp there is
  float e = .20f + .20f * r.y + .07f * sinf(r.y * 8 + r.x * 3); *tint = v3(1, 1, 1); V acc = v3(0, 0, 0); float s = 0;
  for (int i = 0; i < C.lamps; i++) { V l = nrm(C.lamp[i].far ? C.lamp[i].at : sub(C.lamp[i].at, C.look)); float k = C.lamp[i].k * (.62f * ss(.70f, .97f, dot(r, l)) + .20f * ss(.1f, .9f, dot(r, l))); e += k; acc = add(acc, mul(C.lamp[i].col, k)); s += k; }
  if (s > .001f) *tint = lerpv(v3(1, 1, 1), mul(acc, 1 / s), .75f * cl(s * 1.6f, 0, 1));
  return cl(e - .16f * ss(.20f, 0, fabsf(r.y + .06f)), 0, 1.3f);
}

int main(int c, char **v) {
  if (c < 6) { for (int i = 0; i < NSCENES; i++) printf("%s %d\n", SCENES[i].name, SCENES[i].layers); return 0; }
  S = 0; for (int i = 0; i < NSCENES; i++) if (!strcmp(SCENES[i].name, v[1])) S = &SCENES[i];
  if (!S) { fprintf(stderr, "no such scene: %s\n", v[1]); return 1; }
  WANT = WANTED = atoi(v[2]); int W = atoi(v[3]), H = atoi(v[4]); WHEN = TT = atof(v[5]); int ss_ = c > 6 ? atoi(v[6]) : 2; WAG = c > 8 ? atof(v[8]) : -1; MODE = c > 9 ? atoi(v[9]) : 0; t01 = WAG < 0 ? WHEN : WAG;
  memset(&C, 0, sizeof C); C.far = 60; C.soft = 1; S->shot(&C); { float ex = c > 7 ? atof(v[7]) : 1; for (int i = 0; i < C.lamps; i++) C.lamp[i].k *= ex; C.dim_up = mul(C.dim_up, sqrtf(ex)); C.dim_dn = mul(C.dim_dn, sqrtf(ex)); } if (WANT > 0) C.sky = 0;      // (only what is farthest has the night behind it)
  V f = nrm(sub(C.look, C.eye)), r = nrm(v3(-f.z, 0, f.x)), u = v3(r.y * f.z - r.z * f.y, r.z * f.x - r.x * f.z, r.x * f.y - r.y * f.x);
  if (C.tilt) { V r2 = add(mul(r, cosf(C.tilt)), mul(u, sinf(C.tilt))), u2 = add(mul(u, cosf(C.tilt)), mul(r, -sinf(C.tilt))); r = r2; u = u2; }
  uint8_t *out = calloc(W * H, 8);
#pragma omp parallel for schedule(dynamic, 4)
  for (int py = 0; py < H; py++) { TT_ = WHEN; for (int px = 0; px < W; px++) {
    V acc = v3(0, 0, 0); float cover = 0, depth = 0, lit = 0; int what = 0;
    for (int k = 0; k < ss_ * ss_; k++) {
      float x = ((px + (k % ss_ + .5f) / ss_) - W * .5f) / H * C.lens, y = -((py + (k / ss_ + .5f) / ss_) - H * .5f) / H * C.lens;
      V d = nrm(add(f, add(mul(r, x), mul(u, y)))), o = C.eye; if (C.ortho > 0) { d = f; o = add(o, add(mul(r, x / C.lens * C.ortho), mul(u, y / C.lens * C.ortho))); } float t = .02f, near_ = 9, nearT = 0; int m = 0, i; float tt = 0;
      for (i = 0; i < 190 && t < C.far; i++) { float q = map(add(o, mul(d, t))); if (LIGHT[M]) { float g = q / (.02f + t * .015f); if (g < near_) { near_ = g; nearT = t; } } if ((q < .0009f * t + .0008f || (i == 189 && q < .02f * t + .02f)) && M) { m = M; tt = T; break; } t += mx(q, .0010f * t) * .82f; }
      V col; float cov = 1;
      if ((MODE & 2) && m) { if (tt < 50) m = 0; else tt -= 100; }
      if ((MODE & 4) && m) { float s = .02f; for (int j = 0; j < 190 && s < t - .06f; j++) { float q = rest(add(o, mul(d, s))); if (q < .0009f * s + .0008f && M) { m = 0; break; } s += mx(q, .0010f * s) * .82f; } }
      if (!m) { if (C.sky && !(MODE & 6)) col = sky(d); else { col = v3(0, 0, 0); cov = 0; } t = C.far; }
      else {
        V p = add(o, mul(d, t)); const float e = .0012f + .0009f * t;
        V n = nrm(v3(map(add(p, v3(e, 0, 0))) - map(sub(p, v3(e, 0, 0))), map(add(p, v3(0, e, 0))) - map(sub(p, v3(0, e, 0))), map(add(p, v3(0, 0, e))) - map(sub(p, v3(0, 0, e)))));
        if (LIGHT[m]) { float h = cl(.12f + tt * 1.0f - .16f * (1 - fabsf(dot(n, d))), 0, 1); col = mul(paint_of(m, h), 1.15f); lit += 1; }
        else {
          float ao = 0; for (int j = 1; j <= 4; j++) { float h = (.035f + .012f * t) * j, q = all(add(p, mul(n, h))); if (!LIGHT[M]) ao += cl(h - q, 0, h) / (1 << j); } ao = cl(1 - ao * (2.1f / (.035f + .012f * t)) * .30f, .18f, 1);
          V L = mul(lerpv(C.dim_dn, C.dim_up, .5f + .5f * n.y), ao); V hi = v3(0, 0, 0);
          for (int j = 0; j < C.lamps; j++) {
            const Lamp *a = &C.lamp[j]; V l = a->far ? a->at : sub(a->at, p); float dist = len(l); l = nrm(l); float nl = dot(n, l), k = a->k; if (!a->far) k *= 1 / (1 + 5.5f * (dist / a->reach) * (dist / a->reach)) * ss(1.9f * a->reach, .7f * a->reach, dist);
            if (nl <= 0 || k < .004f) continue;
            float sh = 1; if (C.soft && a->far != 3) { float lim = a->far ? mn(C.far * .4f, 14) : dist - .06f; for (float s = .02f + .012f * t; s < lim;) { float q = all(add(p, mul(l, s))); if (LIGHT[M]) { s += .10f + s * .05f; continue; } if (!M) { s += mx(q, .03f); continue; } sh = mn(sh, 11 * q / s); if (q < .002f) { sh = 0; break; } s += cl(q, .012f + s * .02f, .7f); } sh = cl(sh, 0, 1); sh = sh * sh * (3 - 2 * sh); }
            L = add(L, mul(a->col, k * nl * sh)); V h = nrm(sub(l, d)); float sp = powf(cl(dot(n, h), 0, 1), METAL[m] ? 34 : 18) * (METAL[m] ? .60f : m == LAPIS || m == BLUE || m == FIG ? .35f : .07f); hi = add(hi, mul(a->col, k * sp * sh));
          }
          float lum = L.x * .35f + L.y * .45f + L.z * .20f + 1e-4f; V tint = mul(L, 1 / lum);
          if (METAL[m]) { V tn; float ev = envm(sub(d, mul(n, 2 * dot(d, n))), &tn); float g = (.30f * lum + .78f * ev * (.25f + .75f * cl(lum * 1.6f, 0, 1))) * (.35f + .65f * ao); col = paint_of(m, g + tt); V tc = lerpv(tint, tn, .5f); col = v3(col.x * (.45f + .55f * tc.x), col.y * (.45f + .55f * tc.y), col.z * (.45f + .55f * tc.z)); }
          else { col = paint_of(m, lum * .92f + tt * cl(.25f + lum * 1.3f, 0, 1)); col = v3(col.x * (.38f + .62f * tint.x), col.y * (.38f + .62f * tint.y), col.z * (.38f + .62f * tint.z)); }
          col = mul(col, .35f + .65f * cl(lum * 2.4f, 0, 1)); col = add(col, mul(hi, .9f));
          if (m == GHOST) { float fz = powf(1 - fabsf(dot(n, d)), 2.0f); col = add(mul(col, .55f), mul(v3(.26f, .66f, .72f), .06f + .62f * fz)); }
        }
        if (C.haze_k > 0) { float far_ = 1 - expf(-C.haze_k * mx(t - C.haze_from, 0)), low = C.haze_low > 0 ? expf(-mx(p.y, 0) * 2.2f) * C.haze_low * ss(0, 6, t) : 0; float hz = cl(far_ + low, 0, .96f); if (LIGHT[m]) hz *= .4f; col = lerpv(col, C.haze, hz); }
      }
      // light in the air round whatever gives light
      if (near_ < 9 && nearT < t + .5f) { float g = expf(-near_ * .55f) * .0f; col = add(col, mul(v3(1, .62f, .28f), g)); }
      acc = add(acc, mul(col, cov)); cover += cov; depth += cl(t / C.far, 0, 1); if (m) what = m;
    }
    uint8_t *q = out + (py * W + px) * 8; float n = ss_ * ss_; if (cover > 0) acc = mul(acc, 1 / cover);
    q[0] = (uint8_t)(255 * cl(acc.x, 0, 1)); q[1] = (uint8_t)(255 * cl(acc.y, 0, 1)); q[2] = (uint8_t)(255 * cl(acc.z, 0, 1)); q[3] = (uint8_t)(255 * cover / n); q[4] = (uint8_t)(255 * depth / n); q[5] = (uint8_t)(255 * lit / n); q[6] = what;
  } }
  fwrite(out, 8, W * H, stdout);
  return 0;
}
