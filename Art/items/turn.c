// The things he carries, made as solids and turned round in front of a fire, a frame at a time.
//   turn <thing> <pixels> <frames> <first yaw, degrees> <last yaw>   writes, for every frame, pixels x pixels x 6 bytes:
//   material, tone (0 to 255), how much of the pixel is covered, how near it is, light from behind on its edge, how far it glows
// What colours those are is not decided here (items.py): a tone is a step up a ramp of the game's own colours, so what comes out is
// drawn with the same paints as everything else in the game.
#include "solids.h"

// ---------------------------------------------------------------- the things
static void wakefire(V p) {
  static const float cup[][2] = {{-1, -.94f}, {.25f, -.94f}, {.29f, -.88f}, {.26f, -.83f}, {.12f, -.76f}, {.085f, -.64f}, {.12f, -.55f}, {.17f, -.52f}, {.12f, -.48f}, {.22f, -.41f}, {.40f, -.27f}, {.52f, -.08f}, {.545f, .03f}, {.49f, .06f}, {.43f, -.04f}, {.26f, -.22f}, {-1, -.27f}};
  float r = h2(p.x, p.z), a = atan2f(p.z, p.x), d = LATHE(p, cup) - 0.012f;
  int band = p.y > -.255f && p.y < -.135f && r > .33f;
  float fl = band ? 0 : p.y > -.42f && p.y < .0f ? 0.055f * cosf(a * 16) : 0;                                     // fluted
  put(d + (band ? 0 : fl * 0.10f), band ? LAPIS : BRONZE, fl + (r < .42f && p.y > -.28f && p.y < .0f && d > -0.02f && h2(p.x, p.z) < .43f + (p.y + .04f) ? -0.10f : 0));
  float k = 6.2831853f / 12, q = a - k * floorf(a / k + 0.5f);                                                      // gold flowers in the blue
  put(h2(h2(r * q, p.y + .195f) - 0.0f, r - .435f - (p.y + .195f) * .7f) - 0.040f, GOLD, 0.05f);
  put(tory(p, v3(0, .035f, 0), .515f, .040f), GOLD, 0); put(tory(p, v3(0, -.52f, 0), .150f, .036f), GOLD, 0);
  for (int s = -1; s <= 1; s += 2) { V c = v3(s * .655f, -.10f, 0); put(torz(p, c, .125f, .036f), GOLD, 0); put(sph(p, v3(s * .55f, -.02f, 0), .062f), BRONZE, 0.05f); }
  fire(p, v3(0, -.17f, 0), 1.12f, .355f, GLOW);
}
static void forkOf(V p, int enamel) {
  static const float U[][3] = {{-.27f, .92f, .072f}, {-.275f, .30f, .078f}, {-.26f, .02f, .082f}, {-.17f, -.14f, .086f}, {0, -.20f, .092f}, {.17f, -.14f, .086f}, {.26f, .02f, .082f}, {.275f, .30f, .078f}, {.27f, .92f, .072f}};
  float u, w, ring = 0.012f * sinf(t01 * 6.2831853f * 12) * ss(-.1f, .9f, p.y);                                     // (it is never quite still)
  V q = p; q.x += ring * (p.x > 0 ? 1 : -1);
  float d2 = line2(U, N(U), q.x, q.y, &u, &w), d = slab(d2, p.z, .088f, .035f);
  int tip = p.y > .78f, col = fabsf(fabsf(p.x) - .27f) < .12f && p.y > .10f && p.y < .19f;
  put(d - (tip || col ? .012f : 0), tip || col ? GOLD : enamel, (fabsf(p.z) > .07f && fabsf(d2 + w) < .018f) ? -0.22f : 0);
  static const float st[][2] = {{-1, -.96f}, {.09f, -.96f}, {.13f, -.90f}, {.13f, -.84f}, {.08f, -.79f}, {.075f, -.60f}, {.10f, -.56f}, {.075f, -.52f}, {.07f, -.36f}, {.12f, -.30f}, {.15f, -.24f}, {.12f, -.19f}, {-1, -.19f}};
  put(LATHE(p, st) - .006f, GOLD, p.y < -.58f && p.y > -.78f ? 0.10f * sinf(p.y * 120) : 0);
  put(sph(p, v3(0, -.245f, .125f), .052f), enamel, .1f); put(sph(p, v3(0, -.245f, -.125f), .052f), enamel, .1f);
}
static float pouchBody(V p, float *seam) {
  V q = v3(p.x, p.y + .12f, p.z);
  float bulge = 1 + .30f * ss(.35f, -.55f, q.y), d = ell(q, v3(0, -.16f, 0), v3(.62f * bulge * .93f, .56f, .34f * bulge));
  d = smin(d, box(q, v3(0, .20f, 0), v3(.47f, .24f, .20f), .12f), .16f);
  *seam = fabsf(q.z);
  return d;
}
static void pouch(V p, float s, float dy) {
  V q = mul(v3(p.x, p.y - dy, p.z), 1 / s); float seam, d = pouchBody(q, &seam);
  float D0 = D; D = 1e9f;
  put(d, CEDAR, 0.05f * sinf(q.x * 9 + q.y * 4) * sinf(q.y * 7 - q.x * 3) - (seam < .028f ? .22f : 0));
  // the flap, thrown over the front and stitched all the way round
  static const float F[][2] = {{-.56f, .36f}, {.56f, .36f}, {.60f, .10f}, {.47f, -.20f}, {.20f, -.42f}, {0, -.47f}, {-.20f, -.42f}, {-.47f, -.20f}, {-.60f, .10f}};
  float f2 = poly(F, N(F), q.x, q.y), shell = mx(fabsf(d - .035f) - .032f, mx(f2, -q.z - .05f));
  float st = fabsf(f2 + .065f) < .017f && sinf((atan2f(q.y + .05f, q.x)) * 44) > -.1f ? 1 : 0;
  put(shell, st ? STRAW : WOOD, st ? .1f : .06f - .10f * ss(-.10f, -.02f, f2));
  put(sph(q, v3(0, -.29f, .50f), .085f), GOLD, 0); put(torz(q, v3(0, -.29f, .475f), .10f, .022f), BRONZE, 0);
  for (int k = -1; k <= 1; k += 2) { put(box(q, v3(k * .27f, .47f, -.02f), v3(.065f, .24f, .155f), .05f), WOOD, -.05f); put(box(q, v3(k * .27f, .60f, 0), v3(.072f, .035f, .165f), .02f), BRONZE, 0); }
  D *= s; if (D0 < D) D = D0;                       // (only right while the pouch is the first thing put)
}
static void pocket(V p) { pouch(p, 1.0f, .06f); }
static float keyShape(V p, float R, int teeth) {      // a ring, a shaft and its bits, facing us
  float d = torz(p, v3(0, .52f, 0), R, .075f);
  d = mn(d, cap(p, v3(0, .52f - R - .02f, 0), v3(0, -.80f, 0), .066f, .060f));
  for (int k = 0; k < teeth; k++) d = mn(d, box(p, v3(.16f, -.76f + k * .22f, 0), v3(k == 1 ? .13f : .17f, .062f, .050f), .02f));
  return d;
}
static void withPouch(V p, int what) {
  float a = 6.2831853f * t01, bob = .025f * sinf(a * 2);
  D = 1e9f; pouch(p, .56f, -.56f);
  V q = mul(v3(p.x, p.y - .36f - bob, p.z), 1 / .60f); float keep = D; int km = M; float kt = T; D = 1e9f;
  float glint = .72f;
  if (what == 0) put(keyShape(v3(q.x, q.y * 1.0f + .05f, q.z), .24f, 2), COLD, glint + .2f * q.y);
  else if (what == 1) put(box(v3(q.x * .82f + q.y * .57f, q.y * .82f - q.x * .57f, q.z), v3(0, 0, 0), v3(.95f, .17f, .07f), .03f), COLD, .62f + .10f * sinf(q.x * 26 + 3 * sinf(q.y * 9)));
  else if (what == 2) { fire(v3(q.x, q.y, q.z), v3(0, -.75f, 0), 1.65f, .50f, COLD); }
  else if (what == 3) {                              // a snore: three of the letter, each smaller than the last
    static const float Z[][2] = {{-.5f, .5f}, {.5f, .5f}, {.5f, .28f}, {-.12f, -.28f}, {.5f, -.28f}, {.5f, -.5f}, {-.5f, -.5f}, {-.5f, -.28f}, {.12f, .28f}, {-.5f, .28f}};
    const float at[3][3] = {{-.42f, -.40f, .74f}, {.24f, .18f, .56f}, {.66f, .66f, .40f}};
    for (int k = 0; k < 3; k++) { float s = at[k][2], x = (q.x - at[k][0]) / s, y = (q.y - at[k][1] - .05f * sinf(a * 2 + k * 2)) / s; put(slab(poly(Z, N(Z), x, y) * s, q.z, .10f, .03f), COLD, .92f - .16f * k); }
  } else if (what == 4) {                            // a whole gold goat
    static const float G[][2] = {{-.80f, .10f}, {-.86f, .34f}, {-.72f, .22f}, {-.20f, .26f}, {.26f, .24f}, {.44f, .46f}, {.40f, .72f}, {.56f, .80f}, {.92f, .60f}, {.88f, .48f}, {.66f, .46f}, {.60f, .10f}, {.46f, -.14f}, {.46f, -.82f}, {.32f, -.82f}, {.28f, -.26f}, {-.36f, -.22f}, {-.44f, -.82f}, {-.58f, -.82f}, {-.62f, -.20f}};
    put(slab(poly(G, N(G), q.x, q.y), q.z, .15f, .10f), GOLD, 0);
    for (int s = -1; s <= 1; s += 2) { put(cap(q, v3(.46f, .76f, s * .07f), v3(.28f, 1.02f, s * .16f), .05f, .04f), GOLD, .1f); put(cap(q, v3(.28f, 1.02f, s * .16f), v3(.08f, .98f, s * .20f), .04f, .018f), GOLD, .1f); }
    put(sph(q, v3(.66f, .63f, .13f), .04f), DARK, 0); put(sph(q, v3(.66f, .63f, -.13f), .04f), DARK, 0);
  } else if (what == 5) {                            // a standing order: a tablet, written on
    float d = box(q, v3(0, 0, 0), v3(.62f, .80f, .12f), .08f), ln = fmodf(q.y + 3.0f, .24f), w = ln < .085f && fabsf(q.x) < .44f - .16f * hash(floorf((q.y + 3) / .24f)) && fabsf(q.y) < .62f ? 1 : 0;
    put(d + w * .02f, COLD, w ? .18f : .74f + .16f * q.y);
  } else if (what == 6) {                            // a brow, up
    static const float B[][3] = {{-.86f, -.28f, .10f}, {-.50f, .20f, .20f}, {0, .40f, .22f}, {.46f, .30f, .16f}, {.90f, -.04f, .05f}};
    float u, w, d2 = line2(B, N(B), q.x, q.y, &u, &w); put(slab(d2, q.z, .15f, .10f), COLD, .74f + .20f * sinf(u * 22 + q.y * 9));
  } else {                                           // the last word: what somebody says, with nothing in it yet
    static const float S[][2] = {{-.86f, .62f}, {.86f, .62f}, {.86f, -.34f}, {.06f, -.34f}, {-.34f, -.80f}, {-.30f, -.34f}, {-.86f, -.34f}};
    float d2 = poly(S, N(S), q.x, q.y) - .06f, w = (fabsf(q.y - .30f) < .055f && fabsf(q.x) < .56f) || (fabsf(q.y - .02f) < .055f && q.x > -.56f && q.x < .22f); put(slab(d2, q.z, .13f, .06f) + w * .02f, COLD, w ? .15f : .80f + .12f * q.y);
  }
  D *= .60f; if (keep < D) { D = keep; M = km; T = kt; }
}
static void sun_wheel(V p) {
  float r = h2(p.x, p.y), a = atan2f(p.y, p.x), k16 = 6.2831853f / 24, s = fabsf(a - k16 * floorf(a / k16 + .5f)) / (k16 * .5f);
  float edge = .845f + .085f * (1 - s), z = fabsf(p.z);
  float thick = r > .72f ? mx(.012f, .075f * (edge - r) / (edge - .72f)) : .075f;
  float d = mx(r - edge, z - thick) * .72f;
  put(d, r > .74f ? GOLD : BRONZE, r > .74f ? 0 : -.10f);
  put(torz(v3(p.x, p.y, z), v3(0, 0, .072f), .735f, .034f), GOLD, 0);
  // the sun on both faces: four long points, and what comes off it between them
  float k4 = 6.2831853f / 4, q = a - k4 * floorf(a / k4 + .5f), o = a + k4 * .5f; o -= k4 * floorf(o / k4 + .5f);
  float pt = r * cosf(q), ps = fabsf(r * sinf(q)), star = mx(ps - (.235f - pt * .36f), pt - .66f);
  put(mx(star, z - (.098f + .055f * cl(1 - ps / .2f, 0, 1) * cl(1 - pt / .66f, 0, 1))) * .8f, GOLD, ps < .022f && pt > .16f ? -.12f : 0);
  float wp = r * cosf(o), wv = r * sinf(o) + .030f * sinf(wp * 26);
  for (int j = -1; j <= 1; j++) put(mx(mx(fabsf(wv - j * .088f) - .026f, wp - .64f), z - .100f) * .75f, j ? RED : GOLD, j ? .05f : .05f);
  put(ell(v3(p.x, p.y, z), v3(0, 0, .08f), v3(.17f, .17f, .10f)), LAPIS, 0); put(torz(v3(p.x, p.y, z), v3(0, 0, .10f), .175f, .030f), GOLD, .05f);
}
static void dawn_horn(V p) {
  static const float C[][3] = {{-.90f, .02f, .050f}, {-.80f, -.16f, .062f}, {-.62f, -.36f, .082f}, {-.36f, -.50f, .108f}, {-.06f, -.52f, .138f}, {.22f, -.40f, .172f}, {.42f, -.16f, .205f}, {.52f, .12f, .235f}, {.56f, .40f, .270f}, {.60f, .58f, .330f}};
  float best = 1e9f, u = 0, L = 0, w = 0;
  for (int i = 0; i + 1 < N(C); i++) {
    V a = v3(C[i][0], C[i][1], 0), b = v3(C[i + 1][0], C[i + 1][1], 0), ba = sub(b, a), pa = sub(p, a); float l = len(ba), h = cl(dot(pa, ba) / (l * l), 0, 1), r = C[i][2] + (C[i + 1][2] - C[i][2]) * h, d = len(sub(pa, mul(ba, h))) - r;
    if (d < best) { best = d; u = L + l * h; w = r; }
    L += l;
  }
  // (cut off straight at the mouth, and hollow)
  V mo = v3(.60f, .60f, 0), ax = nrm(v3(.06f, 1, 0)); float over = dot(sub(p, mo), ax), rr = len(sub(sub(p, mo), mul(ax, over)));
  float d = mx(best, over), hollow = mx(rr - .285f, -over - .30f); d = mx(d, -hollow);
  put(d * .85f, hollow < .012f && rr < .30f ? DARK : BONE, .10f * sinf(u * 34 + 2.5f * sinf(p.z * 9 + u * 5)) * ss(.1f, .9f, u) - .16f * ss(1.0f, .1f, u));
  put(h2(rr - .315f, over + .02f) - .052f, GOLD, 0);
  const float bands[4][3] = {{.62f, .030f, GOLD}, {1.12f, .055f, GOLD}, {1.24f, .040f, LAPIS}, {1.36f, .055f, GOLD}};
  for (int k = 0; k < 4; k++) put(mx(best - .026f, fabsf(u - bands[k][0]) - bands[k][1]) * .8f, (int)bands[k][2], .03f);
  put(cap(p, v3(-.90f, .02f, 0), v3(-.95f, .16f, 0), .050f, .072f), GOLD, 0);
}
static void anchorOf(V p, int bare) {
  static const float S[][2] = {{-.20f, .80f}, {.20f, .80f}, {.31f, .66f}, {.50f, -.34f}, {-.50f, -.34f}, {-.31f, .66f}};
  static const float F[][2] = {{-.93f, .02f}, {-.70f, -.16f}, {-.50f, -.26f}, {.50f, -.26f}, {.70f, -.16f}, {.93f, .02f}, {.80f, -.40f}, {.46f, -.70f}, {0, -.86f}, {-.46f, -.70f}, {-.80f, -.40f}};
  float hole = h2(p.x, p.y - .52f) - .115f;
  if (!bare) {
    float d = mx(slab(poly(S, N(S), p.x, p.y), p.z, .185f, .055f), -hole);
    // an eye, shut, cut in it, and its lashes
    float ey = p.y + .03f - .55f * p.x * p.x, cut = fabsf(ey) < .028f && fabsf(p.x) < .30f;
    float la = p.x * 9.5f, lf = fabsf(la - floorf(la + .5f)); if (ey < -.02f && ey > -.13f && fabsf(p.x) < .27f && lf < .17f) cut = 1;
    put(d + (cut ? .018f : 0), STONE, cut ? -.42f : .07f * (hash(floorf(p.x * 14) + 31 * floorf(p.y * 14) + 77 * floorf(p.z * 14)) - .5f));
    float f = slab(poly(F, N(F), p.x, p.y), p.z, .225f - .10f * ss(.45f, .95f, fabsf(p.x)), .045f);
    put(f, BRONZE, p.y > -.33f && fabsf(p.x) < .55f ? .12f : 0);
    for (int k = -2; k <= 2; k++) put(sph(v3(p.x, p.y, fabsf(p.z)), v3(k * .19f, -.42f - .02f * (2 - abs(k)), .225f), .036f), GOLD, 0);
  }
  // the rope: through the eye of it, and coiled round its shoulders
  float tw = .10f * sinf((atan2f(p.z, p.x) * 9 + p.y * 40));
  put(h2(h2(p.y - .66f, p.z) - .185f, p.x + .02f) - .052f, STRAW, .10f * sinf(atan2f(p.z, p.y - .66f) * 14));
  for (int k = 0; k < 3; k++) { float R = .375f + .030f * k, y = .42f - k * .098f; V q = v3(p.x, 0, p.z * 1.32f); put((h2(h2(q.x, q.z) - R, p.y - y - .012f * p.x) - .052f) * .75f, STRAW, tw); }
  put(cap(p, v3(.40f, .22f, .26f), v3(.60f, -.08f, .34f), .048f, .044f), STRAW, .10f * sinf(p.y * 60)); put(cap(p, v3(.60f, -.08f, .34f), v3(.56f, -.46f, .36f), .044f, .040f), STRAW, .10f * sinf(p.y * 60));
}
static void khopesh(V p) {
  static const float B[][3] = {{.0f, -.36f, .085f}, {.0f, -.14f, .092f}, {-.07f, .04f, .108f}, {-.20f, .20f, .132f}, {-.26f, .42f, .158f}, {-.18f, .66f, .168f}, {.04f, .84f, .150f}, {.30f, .91f, .108f}, {.56f, .84f, .020f}};
  float u, w, d2 = line2(B, N(B), p.x, p.y, &u, &w), in = -d2 / w;
  put(blade(d2, p.z, .058f, .62f), GOLD, in > .70f && in < .84f && u > .16f && u < 1.50f ? -.26f : in < .34f ? .14f : -.06f);
  put(box(p, v3(0, -.36f, 0), v3(.185f, .050f, .095f), .03f), BRONZE, .05f); put(box(p, v3(0, -.285f, 0), v3(.085f, .05f, .062f), .02f), GOLD, 0);
  float tw = sinf(p.y * 46 + atan2f(p.z, p.x)); 
  put(cap(p, v3(0, -.40f, 0), v3(0, -.80f, 0), .092f, .088f) + (tw > .2f ? 0 : .012f), RED, tw > .2f ? .10f : -.22f);
  put(ell(p, v3(0, -.875f, 0), v3(.150f, .100f, .130f)), GOLD, 0); put(sph(v3(p.x, p.y, fabsf(p.z)), v3(0, -.875f, .105f), .058f), LAPIS, .1f);
}
static void mirror_shield(V p) {
  float r = h2(p.x, p.y), a = atan2f(p.y, p.x);
  static const float S[][2] = {{-1, .27f}, {.22f, .255f}, {.46f, .20f}, {.63f, .125f}, {.67f, .125f}, {.69f, .17f}, {.80f, .15f}, {.90f, .085f}, {.935f, .02f}, {.90f, -.045f}, {.76f, .015f}, {.52f, .085f}, {.26f, .145f}, {-1, .165f}};
  float d = DISH(p, S), back = p.z < .18f - .22f * r * r ? 1 : 0;
  int m = back ? WOOD : r < .635f ? SILVER : r < .70f ? DARK : BRONZE;
  if (r > .855f) m = GOLD;
  put(d * .9f - .004f, m, back ? .05f * sinf(p.x * 30) : 0);
  float k = 6.2831853f / 20, q = a - k * floorf(a / k + .5f); put(len(v3(.775f * q, r - .775f, p.z - .152f)) - .038f, GOLD, .05f);
  put(h2(r - .665f, p.z - .135f) - .024f, GOLD, 0);
  put(cap(p, v3(-.05f, .30f, -.02f), v3(-.05f, -.30f, -.02f), .046f, .046f), CEDAR, 0); put(h2(h2(p.y, p.z + .02f) - .26f, p.x - .32f) - .05f + (p.z > .10f ? 1 : 0), RED, 0);
}
static void night_oil(V p) {
  static const float G[][2] = {{-1, -.90f}, {.30f, -.90f}, {.42f, -.85f}, {.55f, -.66f}, {.575f, -.44f}, {.50f, -.20f}, {.33f, .00f}, {.17f, .12f}, {.135f, .20f}, {.135f, .46f}, {.20f, .51f}, {.20f, .57f}, {-1, .57f}};
  float a = atan2f(p.z, p.x), q6 = 6.2831853f / 8, e = a - q6 * floorf(a / q6 + .5f), fac = .025f * cosf(e * 8);
  float st = hash(floorf((a + 4) * 7) * 3 + floorf(p.y * 13) * 57), up = ss(-.95f, -.1f, p.y);
  put(LATHE(p, G) - fac * ss(.05f, -.2f, p.y), BLUE, (st > .95f && p.y < -.1f ? .55f : 0) + .30f * ss(-.25f, -.88f, p.y) - .12f * (1 - up) * 0);
  put(cap(p, v3(0, .55f, 0), v3(0, .80f, 0), .120f, .150f), CEDAR, .04f * sinf(p.y * 60)); put(tory(p, v3(0, .50f, 0), .165f, .046f), STRAW, .12f * sinf(a * 12)); put(tory(p, v3(0, .43f, 0), .150f, .042f), STRAW, .12f * sinf(a * 12 + 2));
  put(cap(p, v3(.13f, .44f, .10f), v3(.24f, .10f, .24f), .030f, .024f), STRAW, 0);
  put(slab(h2(p.x * 0 + (p.x - .27f), p.y - .00f) - .115f, p.z - .29f - (p.x - .27f) * -.3f, .030f, .02f), RED, h2(p.x - .27f, p.y) < .05f ? -.22f : .05f);      // the seal, with a thumb in it
}
static void bronze_lamp(V p) {
  V q = v3(p.x, p.y + .20f, p.z);
  float b = ell(q, v3(-.10f, -.06f, 0), v3(.62f, .32f, .44f)), sp = cap(q, v3(.30f, -.04f, 0), v3(.78f, .15f, 0), .20f, .125f), d = smin(b, sp, .16f);
  d = mx(d, q.y - .17f + .10f * ss(.3f, .8f, q.x) * -1.0f);
  float in = ell(q, v3(-.10f, .20f, 0), v3(.50f, .20f, .33f)); d = mx(d, -in);
  put(d * .85f, in < .02f ? DARK : BRONZE, in < .02f ? .15f : fabsf(q.y + .05f) < .022f ? -.20f : 0);
  put((h2(h2((q.x + .10f) / .60f, q.z / .43f) - 1, (q.y - .17f) * 2.0f) * .43f - .040f) * .7f, GOLD, 0);
  put(torz(q, v3(-.80f, .12f, 0), .165f, .048f), BRONZE, .05f); put(sph(q, v3(-.70f, .30f, 0), .075f), GOLD, 0);
  static const float F[][2] = {{-1, -.66f}, {.32f, -.66f}, {.34f, -.60f}, {.18f, -.52f}, {.13f, -.42f}, {.22f, -.30f}, {-1, -.30f}}; put(LATHE(v3(q.x + .10f, q.y + .02f, q.z), F), BRONZE, 0);
  put(sph(q, v3(.78f, .18f, 0), .075f), DARK, 0);
  V f = v3(p.x, p.y, p.z); fire(f, v3(.79f, -.02f, 0), .78f, .19f, GLOW);
}
static void flame_vessel(V p) {
  static const float C[][2] = {{-1, -.94f}, {.28f, -.94f}, {.30f, -.86f}, {.46f, -.70f}, {.60f, -.42f}, {.59f, -.16f}, {.46f, .02f}, {.42f, .08f}, {.50f, .15f}, {.49f, .21f}, {.38f, .17f}, {.34f, .06f}, {.46f, -.20f}, {.30f, -.42f}, {-1, -.44f}};
  float a = atan2f(p.z, p.x), r = h2(p.x, p.z), zig = fabsf(p.y + .30f + .07f * (fabsf(fmodf(a * 6 / 3.14159f + 40, 2) - 1) * 2 - 1)) < .030f && r > .5f ? 1 : 0;
  put(LATHE(p, C) - .008f, zig ? DARK : CLAY, zig ? .2f : .05f * sinf(p.y * 48));
  put(tory(p, v3(0, .19f, 0), .445f, .040f), GOLD, 0); put(mx(fabsf(LATHE(p, C) - .010f) - .016f, fabsf(p.y + .54f) - .045f), BRONZE, 0);
  for (int s = -1; s <= 1; s += 2) put(torz(p, v3(s * .60f, -.04f, 0), .115f, .042f), CLAY, 0);
  fire(p, v3(0, -.06f, 0), 1.02f, .30f, GLOW);
}
static void big_key(V p) {
  V q = v3(fabsf(p.x), p.y, p.z);
  static const float H[][2] = {{0, .86f}, {.17f, .84f}, {.27f, .72f}, {.26f, .56f}, {.185f, .36f}, {.17f, .20f}, {.10f, .12f}, {-.10f, .12f}, {-.17f, .20f}, {-.185f, .36f}, {-.26f, .56f}, {-.27f, .72f}, {-.17f, .84f}};
  float hd = poly(H, N(H), p.x, p.y); put(slab(hd, p.z, .150f + .05f * ss(.8f, .3f, p.y), .085f), GOLD, 0);
  put(cap(q, v3(.20f, .80f, 0), v3(.52f, .82f, .02f), .085f, .072f), BONE, 0); put(cap(q, v3(.52f, .82f, .02f), v3(.70f, .96f, .05f), .072f, .046f), BONE, .05f); put(cap(q, v3(.70f, .96f, .05f), v3(.66f, 1.10f, .08f), .046f, .014f), BONE, .1f);
  put(cap(q, v3(.22f, .64f, 0), v3(.42f, .58f, -.03f), .060f, .030f), GOLD, -.05f);
  V z = v3(q.x, p.y, fabsf(p.z)); put(ell(z, v3(.135f, .585f, .150f), v3(.052f, .038f, .040f)), RED, .25f); put(sph(z, v3(.062f, .20f, .195f), .030f), DARK, 0); put(torz(v3(p.x, p.y, p.z), v3(0, .10f, .20f), .070f, .020f), BRONZE, 0);
  put(ell(z, v3(0, .74f, .135f), v3(.075f, .055f, .05f)), LAPIS, .1f);
  put(cap(p, v3(0, .14f, 0), v3(0, -.90f, 0), .082f, .072f), GOLD, .10f * sinf(p.y * 34) * (p.y < -.05f && p.y > -.35f)); put(tory(p, v3(0, .06f, 0), .100f, .040f), GOLD, 0); put(tory(p, v3(0, -.40f, 0), .088f, .034f), GOLD, 0);
  put(box(p, v3(.205f, -.80f, 0), v3(.165f, .070f, .060f), .02f), GOLD, 0); put(box(p, v3(.175f, -.58f, 0), v3(.130f, .060f, .060f), .02f), GOLD, 0); put(box(p, v3(.32f, -.69f, 0), v3(.050f, .17f, .060f), .02f), GOLD, 0);
}
static void ghost_key(V p) {
  float w = .010f * sinf(p.y * 14 + t01 * 12.566f); V q = v3(p.x + w, p.y, p.z);
  put(keyShape(v3(q.x, q.y + .02f, q.z), .285f, 3), GHOST, 0);
  put(torz(q, v3(0, .50f, 0), .135f, .040f), GHOST, .1f); for (int k = 0; k < 4; k++) { float a = k * 1.5708f; put(cap(q, v3(.13f * cosf(a), .50f + .13f * sinf(a), 0), v3(.27f * cosf(a), .50f + .27f * sinf(a), 0), .034f, .034f), GHOST, 0); }
  put(sph(q, v3(0, .89f, 0), .095f), GHOST, .1f); put(tory(q, v3(0, .13f, 0), .092f, .040f), GHOST, .05f); put(tory(q, v3(0, -.10f, 0), .080f, .030f), GHOST, .05f);
}
static void hill_key(V p) {
  put(cap(p, v3(0, .62f, 0), v3(0, -.72f, 0), .085f, .078f), BRONZE, .05f * sinf(p.y * 40) * (p.y > .1f));
  static const float R[][3] = {{-.42f, .66f, .085f}, {-.38f, .86f, .080f}, {0, .94f, .084f}, {.38f, .86f, .080f}, {.42f, .66f, .085f}, {.24f, .56f, .080f}, {0, .60f, .084f}, {-.24f, .56f, .080f}, {-.42f, .66f, .085f}};
  float d2 = line2(R, N(R), p.x, p.y, 0, 0); put(slab(d2, p.z, .080f, .04f), BRONZE, 0);
  put(box(p, v3(.22f, -.74f, 0), v3(.30f, .075f, .075f), .03f), BRONZE, 0); for (int k = 0; k < 3; k++) put(cap(p, v3(.12f + k * .165f, -.72f, 0), v3(.12f + k * .165f, -.48f + (k == 1) * .07f, 0), .050f, .044f), GOLD, 0);
  put(tory(p, v3(0, .06f, 0), .112f, .044f), GOLD, 0); put(tory(p, v3(0, -.04f, 0), .100f, .036f), VERD, 0); put(torz(p, v3(0, .76f, 0), .10f, .03f), VERD, .1f);
}
static void figs(V p) {
  static const float B[][2] = {{-1, -.86f}, {.32f, -.86f}, {.34f, -.80f}, {.24f, -.74f}, {.44f, -.56f}, {.66f, -.26f}, {.74f, -.06f}, {.68f, -.03f}, {.58f, -.20f}, {.36f, -.44f}, {-1, -.50f}};
  float a = atan2f(p.z, p.x), r = h2(p.x, p.z), bd = fabsf(p.y + .30f) < .035f && r > .55f ? 1 : 0;
  put(LATHE(p, B) - .010f, bd ? LAPIS : LINEN, bd ? 0 : -.04f + .04f * sinf(p.y * 40));
  const float F[7][4] = {{-.30f, -.06f, .22f, .27f}, {.30f, -.08f, .24f, .26f}, {.02f, -.08f, -.32f, .27f}, {-.34f, -.04f, -.22f, .25f}, {.36f, -.03f, -.20f, .25f}, {.00f, -.02f, .38f, .25f}, {.00f, .30f, .02f, .29f}};
  for (int k = 0; k < 7; k++) {
    V c = v3(F[k][0], F[k][1], F[k][2]); float R = F[k][3]; V q = sub(p, c); float d = smin(sph(p, c, R), cap(p, add(c, v3(.02f, R * .8f, 0)), add(c, v3(.05f, R * 1.42f, 0)), R * .34f, R * .12f), .12f);
    float an = atan2f(q.z, q.x); put(d * .9f, FIG, .07f * sinf(an * 9 + k) + .16f * ss(.0f, R, q.y)); put(cap(p, add(c, v3(.05f, R * 1.38f, 0)), add(c, v3(.08f, R * 1.62f, 0)), .03f, .024f), OLIVE, 0);
  }
  static const float L[][2] = {{0, 0}, {.16f, .16f}, {.40f, .20f}, {.66f, .06f}, {.42f, -.12f}, {.16f, -.10f}}; V q = v3(p.x - .10f, p.z - .06f, p.y - .60f - .20f * p.x * p.x);
  float l2 = poly(L, N(L), q.x, q.y); put(slab(l2, q.z, .026f, .01f), OLIVE, fabsf(q.y - .05f) < .02f ? .3f : .05f);
}
static void drumstick(V p) {
  float c = .9063f, s = .4226f; V q = v3(p.x * c + p.y * s, p.y * c - p.x * s, p.z);
  put(cap(q, v3(0, -.90f, 0), v3(0, .42f, 0), .078f, .105f) + .012f * sinf(q.y * 30) * (q.y < -.72f), WOOD, .09f * sinf(q.y * 8 + 4 * sinf(q.x * 14 + q.z * 9)) - (q.y < -.74f && hash(floorf(q.y * 26) + floorf(atan2f(q.z, q.x) * 3) * 9) > .55f ? .3f : 0));
  float n = sinf(q.x * 21 + 1.3f * sinf(q.y * 17)) * sinf(q.y * 19 + q.z * 5) * sinf(q.z * 20 + 2); put((ell(q, v3(0, .64f, 0), v3(.285f, .31f, .285f)) - .022f * n) * .8f, LINEN, .10f * n);
  for (int k = 0; k < 3; k++) put(tory(q, v3(0, .34f - k * .066f, 0), .112f - k * .003f, .038f), RED, .12f * sinf(atan2f(q.z, q.x) * 10 + k));
}
static void scroll(V p) {
  float c = .9397f, s = .3420f; V q = v3(p.x * c + p.y * s, p.y * c - p.x * s, p.z);
  float r = h2(q.y, q.z), a = atan2f(q.y, q.z), sp = .245f + .020f * (a + 3.14159f) / 6.28318f;
  float d = mx(r - sp, fabsf(q.x) - .66f); d = mx(d, -(mx(r - .10f, .60f - fabsf(q.x))));
  float ends = fabsf(q.x) > .652f; put(d * .9f, LINEN, ends ? (sinf(r * 110 + a) > .2f ? -.30f : -.05f) : .03f * sinf(q.x * 40 + a * 3));
  V z = v3(fabsf(q.x), q.y, q.z); put(cap(z, v3(.60f, 0, 0), v3(.84f, 0, 0), .070f, .062f), WOOD, 0); put(sph(z, v3(.90f, 0, 0), .105f), GOLD, 0); put(h2(h2(q.y, q.z) - .075f, z.x - .79f) - .030f, GOLD, 0);
  put(mx(fabsf(r - .272f) - .014f, fabsf(q.x) - .085f), RED, 0);
  put(cap(q, v3(.02f, -.10f, .27f), v3(.10f, -.46f, .30f), .042f, .036f), RED, -.05f); put(cap(q, v3(-.03f, -.10f, .27f), v3(-.12f, -.40f, .30f), .040f, .034f), RED, -.1f);
  put(slab(h2(q.x, q.y) - .150f - .012f * sinf(atan2f(q.y, q.x) * 7), q.z - .285f, .045f, .03f), RED, h2(q.x, q.y) < .085f ? -.20f : .12f);
}
static void crown(V p) {
  static const float C[][2] = {{-1, -.60f}, {.50f, -.60f}, {.50f, -.36f}, {.455f, -.10f}, {.36f, .26f}, {.22f, .58f}, {.09f, .78f}, {-1, .82f}};
  float a = atan2f(p.z, p.x), k = 6.2831853f / 14, q = a - k * floorf(a / k + .5f), r = h2(p.x, p.z);
  put(LATHE(p, C) - .010f + .012f * cosf(a * 14) * (p.y > -.32f), GOLD, (fabsf(q) > k * .42f && p.y > -.30f) ? -.22f : 0);
  put(tory(p, v3(0, -.56f, 0), .505f, .055f), GOLD, 0); put(tory(p, v3(0, -.32f, 0), .505f, .046f), GOLD, 0); put(mx(fabsf(r - .505f) - .020f, fabsf(p.y + .44f) - .07f), LAPIS, 0);
  float k8 = 6.2831853f / 10, q8 = a - k8 * floorf(a / k8 + .5f); put(len(v3(r * q8, p.y + .44f, r - .525f)) - .050f, RED, .15f);
  put(sph(p, v3(0, .88f, 0), .10f), GOLD, .05f); for (int s = -1; s <= 1; s += 2) { for (int j = 0; j < 7; j++) { float a0 = -1.05f + j * .30f, a1 = a0 + .30f, R = .50f; put(cap(p, v3(s * (.40f + R * cosf(a0)), .06f + R * sinf(a0), 0), v3(s * (.40f + R * cosf(a1)), .06f + R * sinf(a1), 0), .105f - .013f * j, .105f - .013f * (j + 1)), GOLD, j % 2 ? .03f : -.02f); } }
}
static void gate_key(V p) { put(keyShape(p, .27f, 3), BRONZE, 0); put(tory(p, v3(0, .16f, 0), .095f, .042f), GOLD, 0); put(tory(p, v3(0, .06f, 0), .085f, .034f), GOLD, 0); put(sph(p, v3(0, .89f, 0), .080f), GOLD, 0); put(torz(p, v3(0, .52f, 0), .27f, .038f) - .0f + (fabsf(p.z) < .055f ? 1 : 0), GOLD, 0); }
static void small_key(V p) { V q = mul(p, 1 / 1.05f); put(keyShape(q, .23f, 2) * 1.05f, BRONZE, 0); put(tory(q, v3(0, .20f, 0), .086f, .038f), GOLD, 0); }

static void gold_bar(V p) {      // what somebody had saved: three bars, and the silver that was with them
  const float B[3][5] = {{-.27f, -.60f, .10f, .20f, 0}, {.32f, -.58f, -.06f, -.25f, 0}, {.02f, -.27f, .04f, .45f, 0}};
  for (int k = 0; k < 3; k++) {
    float a = B[k][3], ca = cosf(a), sa = sinf(a), X = p.x - B[k][0], Z = p.z - B[k][2]; V q = v3(X * ca - Z * sa, p.y - B[k][1], X * sa + Z * ca);
    float in = 1 - .22f * (q.y + .15f) / .3f; put(box(v3(q.x / in, q.y, q.z / in), v3(0, 0, 0), v3(.44f, .155f, .205f), .03f) * .8f, GOLD, fabsf(q.x) < .14f && fabsf(q.z) < .07f && q.y > .12f ? -.20f : 0);
  }
  const float C[7][4] = {{.62f, -.74f, .48f, .1f}, {.44f, -.70f, .58f, .3f}, {-.62f, -.74f, .50f, -.1f}, {-.44f, -.74f, .62f, .2f}, {.02f, -.72f, .56f, -.25f}, {.16f, -.64f, .52f, .5f}, {-.78f, -.74f, .06f, .0f}};
  for (int k = 0; k < 7; k++) { V q = v3(p.x - C[k][0], p.y - C[k][1], p.z - C[k][2]); q.y += q.x * C[k][3]; float R = h2(q.x, q.z), h = fabsf(q.y) - .030f; put(h2(mx(R - .155f, 0), mx(h, 0)) - .012f + mn(mx(R - .155f, h), 0), SILVER, R < .10f && R > .06f ? -.2f : 0); }
}

static void shekel(V p) {      // a round of silver with a bull stamped in it, clipped a little by everybody who has had it
  float r = h2(p.x, p.y), a = atan2f(p.y, p.x), R = .92f - .05f * (sinf(a * 3 + 1) > .75f), d = slab(r - R, p.z, .15f, .07f);
  int rim = r > .70f, bull = fabsf(p.x) < .16f + .10f * (p.y > .05f) && p.y < .30f && p.y > -.38f, horn = fabsf(h2(p.x, p.y - .42f) - .34f) < .075f && p.y < .46f;
  put(d + (rim ? -.02f : bull || horn ? 0 : .025f), SILVER, .26f + (rim ? .06f : bull || horn ? .06f : -.20f));
}
static void life(V p) { fire(p, v3(0, -.92f, 0), 1.85f, .62f, GLOW); }

// ---------------------------------------------------------------- what the Vell trade in: a wick, a pinch of sand, a promise, and the key one of them cut
static void vell_wick(V p) {      // a length of woven lamp wick, never lit: coiled, tied with a thread the colour of their lamps, its loose end standing up and fraying
  V c = v3(0, -.24f, 0), c2 = v3(.03f, -.22f, .14f);
  float a = atan2f(p.y - c.y, p.x - c.x), r = h2(p.x - c.x, p.y - c.y), a2 = atan2f(p.y - c2.y, p.x - c2.x), r2 = h2(p.x - c2.x, p.y - c2.y);
  put(torz(p, c, .45f, .105f), LINEN, .14f * sinf(a * 22 + atan2f(p.z, r - .45f) * 2));
  put(torz(p, c2, .37f, .095f), LINEN, .14f * sinf(a2 * 19 + atan2f(p.z - c2.z, r2 - .37f) * 2) - .05f);
  static const float E[][3] = {{-.08f, .16f, .095f}, {-.14f, .40f, .090f}, {-.08f, .62f, .085f}, {.05f, .78f, .078f}};
  float u, w, d2 = line2(E, N(E), p.x, p.y, &u, &w);
  put(h2(d2, p.z - .06f) - w, LINEN, .14f * sinf(u * 46 + atan2f(p.z - .06f, d2) * 2));
  put(cap(p, v3(.05f, .78f, .06f), v3(-.02f, .97f, .04f), .040f, .012f), BONE, .10f); put(cap(p, v3(.05f, .78f, .06f), v3(.11f, .99f, .08f), .040f, .012f), BONE, .05f);
  put(cap(p, v3(.05f, .78f, .06f), v3(.20f, .92f, .03f), .036f, .012f), BONE, 0);
  for (int k = -1; k <= 1; k += 2) put(h2(h2(p.y - .215f, p.z - .065f) - .190f, p.x - k * .055f) - .030f, FIG, .10f);
}
static void vell_sand(V p) {      // a pinch of hourglass sand, on the square of cloth it was weighed out on; it will not keep still
  float a = atan2f(p.z, p.x), r = h2(p.x, p.z), wave = .055f * sinf(a * 5 + 1) * ss(.45f, .90f, r);
  static const float C[][2] = {{-1, -.76f}, {.74f, -.76f}, {.88f, -.68f}, {.92f, -.61f}, {.87f, -.59f}, {.72f, -.69f}, {-1, -.70f}};
  V q = v3(p.x, p.y - wave, p.z); int hem = r > .70f && r < .78f;
  put(LATHE(q, C) * .9f, hem ? STRAW : FIG, hem ? .05f : .05f * sinf(p.x * 58) * sinf(p.z * 58) - .04f);
  static const float S[][2] = {{-1, -.72f}, {.56f, -.72f}, {.50f, -.63f}, {.38f, -.45f}, {.24f, -.24f}, {.12f, -.08f}, {.05f, -.01f}, {-1, .01f}};
  float turn8 = floorf(t01 * 8), g = hash(floorf((a + 4) * 9) * 3 + floorf(p.y * 24) * 57 + turn8 * 11);
  put(LATHE(p, S) - .010f * sinf(a * 9 + p.y * 21), STRAW, (g > .88f ? .50f : g < .16f ? -.16f : 0) + .05f * sinf(p.y * 30 + a * 3));
  for (int k = 0; k < 6; k++) {
    float ak = k * 1.0472f + .9f, rk = .10f + .06f * (k % 3), yk = .06f + .30f * fabsf(sinf(6.2831853f * (t01 + k / 6.0f)));
    put(sph(p, v3(rk * cosf(ak), yk - .55f * rk, rk * sinf(ak)), .036f), GOLD, .30f);
  }
}
static void vell_promise(V p) {   // a quiet-hour promise: a slip in a small neat hand, sealed in the colour of their lamps
  float c = .9781f, s = -.2079f; V q = v3(p.x * c + p.y * s, p.y * c - p.x * s, p.z);
  float z = q.z - .09f * sinf(q.y * 2.3f + .4f), d = box(v3(q.x, q.y, z), v3(0, 0, 0), v3(.50f, .74f, .030f), .02f);
  float row = (q.y + .07f) / .15f, n = floorf(row), fr = row - n;
  int ink = fabsf(fr - .5f) < .17f && n >= -2 && n <= 3 && q.x > -.38f && q.x < .14f + .24f * hash(n * 7 + 3) && sinf(q.x * 70 + n * 5) > -.55f;
  put(d * .9f, ink ? DARK : LINEN, ink ? .05f : .04f * sinf(q.y * 44) + .03f * sinf(q.x * 9));
  float sd = h2(q.x - .22f, q.y + .50f);
  put(slab(sd - .155f - .012f * sinf(atan2f(q.y + .50f, q.x - .22f) * 7), fabsf(z) - .045f, .032f, .02f), FIG, sd < .075f ? -.22f : .10f);
}
static float vellBits(V p) {      // its shaft, with bits on both sides of it: a key for every door in the wall
  float d = cap(p, v3(0, .24f, 0), v3(0, -.84f, 0), .068f, .060f);
  for (int k = 0; k < 3; k++) {
    d = mn(d, box(p, v3(.16f, -.78f + k * .20f, 0), v3(k == 1 ? .10f : .16f, .055f, .050f), .02f));
    d = mn(d, box(p, v3(-.14f, -.78f + k * .20f, 0), v3(k == 1 ? .14f : .09f, .055f, .050f), .02f));
  }
  return d;
}
static void vellKey(V p, int bent) {      // its bow is one of them: a hood, and two round lights in the dark of it (out, while the key is bent)
  static const float H[][2] = {{0, .20f}, {.17f, .23f}, {.29f, .36f}, {.31f, .54f}, {.25f, .72f}, {.13f, .87f}, {.05f, .97f}, {-.03f, .90f}, {-.16f, .80f}, {-.27f, .66f}, {-.31f, .50f}, {-.28f, .35f}, {-.17f, .23f}};
  float hd = poly(H, N(H), p.x, p.y), dull = bent ? -.15f : 0;
  int in = h2(p.x / .185f, (p.y - .50f) / .215f) < 1 && fabsf(p.z) > .03f;
  put(slab(hd, p.z, .085f, .05f) + (in ? .018f : 0), in ? NIGHT : GOLD, in ? 0 : dull + (fabsf(hd + .055f) < .016f ? -.16f : 0));
  V z = v3(fabsf(p.x), p.y, fabsf(p.z));
  put(sph(z, v3(.078f, .52f, .080f), .046f), bent ? DARK : COLD, bent ? 0 : .78f);
  float d = vellBits(p);
  if (bent) {
    const float y0 = -.16f, c = .8660f, s = .5f; V q = v3(p.x * c - (p.y - y0) * s, p.x * s + (p.y - y0) * c + y0, p.z);
    d = mn(mx(d, y0 - p.y), mx(vellBits(q), q.y - y0)); d = mn(d, sph(p, v3(0, y0, 0), .066f)) * .85f;
  }
  put(d, GOLD, dull);
  put(tory(p, v3(0, .17f, 0), .100f, .042f), GOLD, dull + .05f); put(tory(p, v3(0, .07f, 0), .088f, .034f), bent ? VERD : FIG, 0);
}
static void vell_bentkey(V p) { vellKey(p, 1); } static void vell_masterkey(V p) { vellKey(p, 0); }

// ---------------------------------------------------------------- what the Tock give him to carry: a can of the good oil, and a drawing
static void tock_oil(V p) {       // a can with a long spout and a ring to hold it by; a slip tied round it; and one drop on its way
  static const float B[][2] = {{-1, -.88f}, {.44f, -.88f}, {.49f, -.82f}, {.49f, -.34f}, {.43f, -.20f}, {.24f, -.02f}, {.13f, .06f}, {.11f, .16f}, {-1, .17f}};
  float a = atan2f(p.z, p.x), bandz = p.y > -.68f && p.y < -.42f;
  int ink = bandz && fabsf(fmodf(a * 5.5f + 20, 1) - .5f) < .30f && fabsf(p.y + .55f) < .05f;
  put(LATHE(p, B), bandz ? LINEN : CLAY, ink ? -.45f : bandz ? .12f : .10f + .05f * sinf(a * 3));
  put(tory(p, v3(0, -.82f, 0), .485f, .035f), BRONZE, .15f); put(tory(p, v3(0, -.33f, 0), .485f, .030f), BRONZE, .18f);
  put(cap(p, v3(.03f, .12f, 0), v3(.52f, .80f, 0), .072f, .030f), BRONZE, .12f);
  put(tory(p, v3(0, .16f, 0), .115f, .040f), BRONZE, .2f);
  put(torz(p, v3(-.56f, -.46f, 0), .22f, .048f), IRON, .18f);
  float fall = t01 - floorf(t01), dy = fall < .55f ? 0 : (fall - .55f) * .9f;
  put(mn(sph(p, v3(.56f, .72f - dy, 0), .055f), cap(p, v3(.56f, .72f - dy, 0), v3(.56f, .80f - dy, 0), .035f, .008f)), GOLD, .45f);
}
static void tock_plan(V p) {      // an old drawing on blue: a shield from the side, and a great coil of a spring behind it
  float c = .9877f, s = .1564f; V q = v3(p.x * c + p.y * s, p.y * c - p.x * s, p.z);
  float z = q.z - .10f * sinf(q.y * 2.0f + .3f), d = box(v3(q.x, q.y, z), v3(0, 0, 0), v3(.56f, .70f, .026f), .02f);
  float x = q.x - .10f, y = q.y - .04f, r = h2(x, y), a = atan2f(y, x) / 6.2831853f, w = r * 5.2f - a; w = w - floorf(w);
  int coil = r > .07f && r < .40f && fabsf(w - .5f) < .17f, rim = fabsf(h2(q.x - .42f, q.y - .04f) - .84f) < .035f && fabsf(q.y - .04f) < .46f && q.x < 0;
  int foot = q.y < -.50f && q.y > -.60f && q.x > -.10f && q.x < .44f && sinf(q.x * 60) > -.3f;
  put(d * .9f, coil || rim || foot ? LINEN : LAPIS, coil || rim ? .22f : foot ? .05f : .05f + .04f * sinf(q.y * 9));
  for (int k = -1; k <= 1; k += 2) { put(cap(q, v3(-.60f, k * .73f, k * .05f), v3(.60f, k * .73f, k * .05f), .085f, .085f), STRAW, .05f); put(cap(q, v3(-.68f, k * .73f, k * .05f), v3(.68f, k * .73f, k * .05f), .045f, .045f), WOOD, .05f); }
}

// ---------------------------------------------------------------- what is carried about for the Rook: a rod for lightning, a small bell, and a feather that weighs as much as a doorstep
static void rook_rod(V p) {       // bronze gone green at the joints, a bar for toes across it, and a tip bent by what has come down it
  V a = v3(-.50f, -.88f, 0), b = v3(.26f, .40f, 0);
  put(cap(p, a, b, .070f, .060f), BRONZE, .14f + .05f * sinf(p.y * 7));
  put(cap(p, b, v3(.50f, .52f, 0), .062f, .056f), BRONZE, .2f); put(cap(p, v3(.50f, .52f, 0), v3(.30f, .66f, 0), .056f, .050f), BRONZE, .12f); put(cap(p, v3(.30f, .66f, 0), v3(.56f, .95f, 0), .050f, .012f), GOLD, .22f);
  for (int k = 0; k < 3; k++) { float t = .10f + .33f * k; V c = add(a, mul(sub(b, a), t)), d = nrm(sub(b, a)); put(cap(p, add(c, mul(d, -.055f)), add(c, mul(d, .055f)), .108f, .108f), VERD, .18f); }
  V c = add(a, mul(sub(b, a), .60f)); put(cap(p, add(c, v3(-.30f, .18f, 0)), add(c, v3(.30f, -.18f, 0)), .046f, .046f), BRONZE, .05f);
}
static void rook_clapper(V p) {   // one of nine: as big as a fig, with a ring to hang it by and its tongue showing
  static const float B[][2] = {{-1, .46f}, {.17f, .46f}, {.27f, .36f}, {.33f, .08f}, {.38f, -.22f}, {.52f, -.46f}, {.56f, -.58f}, {.50f, -.62f}, {-1, -.60f}};
  float sway = .09f * sinf(t01 * 6.2831853f * 2), c = cosf(sway), s = sinf(sway); V q = v3(p.x * c + (p.y - .7f) * s, (p.y - .7f) * c - p.x * s + .7f, p.z);
  int low = q.y < -.34f, band = fabsf(q.y - .02f) < .035f;
  put(LATHE(q, B), low ? VERD : BRONZE, band ? -.25f : low ? .10f + .10f * sinf(atan2f(q.z, q.x) * 9) : .14f);
  put(torz(q, v3(0, .62f, 0), .15f, .050f), BRONZE, .2f); put(sph(q, v3(.05f + sway * 1.4f, -.70f, 0), .115f), IRON, .2f);
}
static void rook_feather(V p) {   // stone, every barb of it, with a chip out of one side
  static const float F[][2] = {{0, -.97f}, {.055f, -.62f}, {.20f, -.44f}, {.29f, -.12f}, {.30f, .22f}, {.23f, .56f}, {.11f, .84f}, {.02f, .97f}, {-.09f, .82f}, {-.20f, .58f}, {-.235f, .42f}, {-.13f, .37f}, {-.27f, .27f}, {-.30f, -.06f}, {-.22f, -.42f}, {-.055f, -.60f}};
  float c = .927f, s = .375f; V q = v3(p.x * c - p.y * s, p.y * c + p.x * s, p.z); q.x -= .10f * (q.y * q.y - .3f);
  float z = q.z - .11f * (1 - fabsf(q.x) * 2.2f) * .6f, d = slab(poly(F, 16, q.x, q.y), z, .060f, .03f);
  float barb = sinf((q.y + fabsf(q.x) * 1.15f) * 34.0f); int moss = q.y < -.30f && hash(floorf(q.x * 14) + 31 * floorf(q.y * 14)) > .74f;
  put(d * .86f, moss ? OLIVE : STONE, q.x > 0 ? .10f + .16f * barb : -.06f + .16f * barb);
  put(cap(q, v3(0, -.99f, .05f), v3(.01f, .84f, .05f), .046f, .016f), STONE, .42f);
}

typedef void (*Thing)(V);
static void z0(V p) { withPouch(p, 0); } static void z1(V p) { withPouch(p, 1); } static void z2(V p) { withPouch(p, 2); } static void z3(V p) { withPouch(p, 3); }
static void z4(V p) { withPouch(p, 4); } static void z5(V p) { withPouch(p, 5); } static void z6(V p) { withPouch(p, 6); } static void z7(V p) { withPouch(p, 7); }
static void fz(V p) { forkOf(p, LAPIS); } static void ft(V p) { forkOf(p, RED); } static void a0(V p) { anchorOf(p, 0); } static void a1(V p) { anchorOf(p, 1); }
static const struct { const char *n; Thing f; } ALL[] = {{"wakefire", wakefire}, {"fork_zig", fz}, {"fork_tomb", ft}, {"pocket", pocket}, {"pocket_key", z0}, {"pocket_plank", z1}, {"pocket_flame", z2}, {"pocket_snore", z3}, {"pocket_goat", z4}, {"pocket_order", z5}, {"pocket_brow", z6}, {"pocket_word", z7}, {"sun_wheel", sun_wheel}, {"dawn_horn", dawn_horn}, {"sleepers_anchor", a0}, {"anchor_out", a1}, {"khopesh", khopesh}, {"mirror_shield", mirror_shield}, {"night_oil", night_oil}, {"bronze_lamp", bronze_lamp}, {"flame_vessel", flame_vessel}, {"big_key", big_key}, {"ghost_key", ghost_key}, {"hill_key", hill_key}, {"figs", figs}, {"drumstick", drumstick}, {"scroll", scroll}, {"crown", crown}, {"gate_key", gate_key}, {"small_key", small_key}, {"gold_bar", gold_bar}, {"shekel", shekel}, {"life", life},
  {"vell_wick", vell_wick}, {"vell_sand", vell_sand}, {"vell_promise", vell_promise}, {"vell_bentkey", vell_bentkey}, {"vell_masterkey", vell_masterkey},
  {"tock_oil", tock_oil}, {"tock_plan", tock_plan},
  {"rook_rod", rook_rod}, {"rook_clapper", rook_clapper}, {"rook_feather", rook_feather}};
static Thing now; static float cy, sy, ct = 1, st = 0, cr = 1, sr = 0;
static inline float map(V p) { V q = v3(p.x * cy - p.z * sy, p.y, p.x * sy + p.z * cy); q = v3(q.x, q.y * ct - q.z * st, q.y * st + q.z * ct); q = v3(q.x * cr - q.y * sr, q.x * sr + q.y * cr, q.z); D = 1e9f; M = 0; T = 0; now(q); return D; }

// ---------------------------------------------------------------- light
static float env(V r) {      // what metal sees round it: a dark room, a fire to the left of us, the night through a door behind
  float e = .30f + .26f * r.y + .10f * sinf(r.y * 9.0f);
  e += .75f * ss(.66f, .93f, dot(r, nrm(v3(-.62f, .50f, .60f)))) + .30f * ss(.80f, .97f, dot(r, nrm(v3(.75f, .30f, .55f))));
  e += .34f * ss(.62f, 1.0f, dot(r, nrm(v3(-.10f, .22f, 1))));
  e -= .22f * ss(.20f, .0f, fabsf(r.y + .10f)) * (1 - .7f * ss(.6f, .95f, r.z));
  return cl(e, 0, 1.25f);
}
int main(int c, char **v) {
  if (c < 6) { for (size_t i = 0; i < sizeof ALL / sizeof ALL[0]; i++) printf("%s\n", ALL[i].n); return 0; }
  int S = atoi(v[2]), F = atoi(v[3]), SS = S <= 28 ? 8 : 4; float y0 = atof(v[4]) * .0174533f, y1 = atof(v[5]) * .0174533f; now = 0;
  for (size_t i = 0; i < sizeof ALL / sizeof ALL[0]; i++) if (!strcmp(ALL[i].n, v[1])) now = ALL[i].f;
  if (!now) { fprintf(stderr, "no such thing: %s\n", v[1]); return 1; }
  const float pitch = .30f, cp = cosf(pitch), sp = sinf(pitch), half = 1.10f;
  V fwd = v3(0, -sp, -cp), up = v3(0, cp, -sp), KEY = nrm(v3(-.58f, .66f, .62f)), RIM = nrm(v3(.70f, .32f, -.64f)), H = nrm(sub(KEY, fwd));
  uint8_t *out = calloc(S * S, 6);
  for (int f = 0; f < F; f++) {
    t01 = f / (float)F; float yaw = y0 + (y1 - y0) * t01; cy = cosf(yaw); sy = sinf(yaw);
    // (and for what is thrown: how far it lies back, and which way up it is by now)
    if (c > 6) { float a = atof(v[6]) * .0174533f; ct = cosf(a); st = sinf(a); }
    if (c > 8) { float a = (atof(v[7]) + (atof(v[8]) - atof(v[7])) * t01) * .0174533f; cr = cosf(a); sr = sinf(a); }
    memset(out, 0, S * S * 6);
    for (int py = 0; py < S; py++) for (int px = 0; px < S; px++) {
      float tone[NMAT] = {0}, glow = 0, near_ = 0, rim = 0; int n[NMAT] = {0}, hit = 0;
      for (int k = 0; k < SS * SS; k++) {
        float x = ((px + (k % SS + .5f) / SS) / S * 2 - 1) * half, y = -((py + (k / SS + .5f) / SS) / S * 2 - 1) * half;
        V o = add(add(v3(x, 0, 0), mul(up, y)), mul(fwd, -2.4f)); float t = 0; int m = 0; float tt = 0, close = 9;
        for (int i = 0; i < 110 && t < 5; i++) { float d = map(add(o, mul(fwd, t))); if (LIGHT[M] || M == GHOST) close = mn(close, d); if (d < .0035f) { m = M; tt = T; break; } t += d * .85f; }
        glow += cl(1 - close / .30f, 0, 1) * (m ? 0 : 1);
        if (!m) continue;
        V p = add(o, mul(fwd, t)); const float e = .006f;
        V nn = nrm(v3(map(add(p, v3(e, 0, 0))) - map(sub(p, v3(e, 0, 0))), map(add(p, v3(0, e, 0))) - map(sub(p, v3(0, e, 0))), map(add(p, v3(0, 0, e))) - map(sub(p, v3(0, 0, e)))));
        float val;
        if (LIGHT[m]) val = m == GLOW ? cl(.10f + tt * 1.02f - .22f * (1 - fabsf(dot(nn, fwd))), 0, 1) : cl(tt + .16f * nn.y + .10f * dot(nn, KEY) - .10f, 0, 1);
        else {
          float dif = cl(dot(nn, KEY), 0, 1), sh = 1, ao = 0;
          if (dif > 0) for (float s = .05f; s < 1.6f;) { float d = map(add(p, mul(KEY, s))); if (LIGHT[M]) { s += .08f; continue; } sh = mn(sh, 9 * d / s); if (d < .004f) { sh = 0; break; } s += cl(d, .03f, .20f); }
          for (int i = 1; i <= 4; i++) { float h = .05f * i, d = map(add(p, mul(nn, h))); if (!LIGHT[M]) ao += (h - d) / (1 << i); }
          ao = cl(1 - 3.2f * ao, .25f, 1); sh = cl(sh, 0, 1);
          V rf = sub(fwd, mul(nn, 2 * dot(fwd, nn))); float spc = cl(dot(nn, H), 0, 1), fr = powf(1 - fabsf(dot(nn, fwd)), 3);
          // (a flame of its own lights what holds it, from above)
          float own = 0; if (now == wakefire || now == flame_vessel) own = .30f * cl(1 - len(sub(p, v3(0, .30f, 0))) / 1.25f, 0, 1) * cl(.35f + nn.y * .8f, 0, 1);
          if (METAL[m]) val = (.04f + .66f * env(rf) + .30f * dif * sh) * (.55f + .45f * ao) + .35f * powf(spc, 40) * sh;
          else if (m == GHOST) val = .34f + .25f * dif + .60f * fr + .18f * nn.y;
          else if (m == BLUE) val = .20f + .28f * dif * sh + .70f * powf(spc, 36) + .34f * fr + .26f * cl(-dot(nn, KEY), 0, 1) + .25f * powf(cl(dot(nn, nrm(v3(.75f, .1f, .6f))), 0, 1), 30);
          else val = (.17f + .22f * (.5f + .5f * nn.y)) * ao + .58f * dif * sh + (m == LAPIS || m == FIG || m == BONE || m == CEDAR ? .40f : .10f) * powf(spc, m == LAPIS ? 50 : 24) * sh;
          val += tt + own;
          rim += powf(1 - fabsf(dot(nn, fwd)), 2.2f) * cl(dot(nn, RIM) * 1.6f, 0, 1);
        }
        tone[m] += cl(val, 0, 1.15f); n[m]++; hit++; near_ += cl((3.6f - t) / 2.4f, 0, 1);
      }
      uint8_t *q = out + (py * S + px) * 6; int best = 0; for (int m = 1; m < NMAT; m++) if (n[m] > n[best] || (!best && n[m])) best = m;
      q[2] = (uint8_t)(255 * hit / (SS * SS)); q[5] = (uint8_t)(255 * glow / (SS * SS));
      if (hit) { q[0] = best; q[1] = (uint8_t)(255 * cl(tone[best] / n[best] / 1.15f, 0, 1)); q[3] = (uint8_t)(255 * near_ / hit); q[4] = (uint8_t)(255 * cl(rim / hit, 0, 1)); }
    }
    fwrite(out, 6, S * S, stdout);
  }
  return 0;
}
