// The ones who are worth a picture of their own: a hand, a beetle, a king, a soldier of clay, a man of bronze.
#ifndef PEOPLE_H
#define PEOPLE_H
#include "stage.h"
/// a hand at the end of an arm. at: the wrist; f: the way the fingers point; n: the way its back faces; s: its size; open: 1 spread, 0 closed
static void hand(V p, V at, V f, V n, float s, float open, int m) {
  if (len(sub(p, at)) > 3.2f * s) { put(len(sub(p, at)) - 2.6f * s, NONE, 0); return; }
  f = nrm(f); V r = nrm(v3(f.y * n.z - f.z * n.y, f.z * n.x - f.x * n.z, f.x * n.y - f.y * n.x)); n = v3(r.y * f.z - r.z * f.y, r.z * f.x - r.x * f.z, r.x * f.y - r.y * f.x);
  V q = mul(sub(p, at), 1 / s); q = v3(dot(q, r), dot(q, f), dot(q, n)); float keep = D; int km = M; float kt = T; D = 1e9f;      // (x across the palm, y along it, z out of the back of it)
  float d = box(q, v3(0, .44f, 0), v3(.36f, .40f, .115f), .11f); d = smin(d, cap(q, v3(0, -.30f, 0), v3(0, .10f, 0), .165f, .20f), .16f);
  for (int k = 0; k < 4; k++) {
    float x = -.27f + .18f * k, sp = (k - 1.5f) * .13f * open, l = k == 0 ? .74f : k == 3 ? .62f : k == 1 ? .86f : .82f, cu = .25f + (1 - open) * 1.3f; V a = v3(x, .80f, 0), b = add(a, v3(sp, l * .46f, -.05f - .10f * cu)), c = add(b, v3(sp * .8f, l * .32f * (1.1f - .4f * cu), -.20f * cu)), e = add(c, v3(sp * .4f, l * .22f * (1.05f - .6f * cu), -.24f * cu));
    float g = mn(cap(q, a, b, .096f, .086f), mn(cap(q, b, c, .092f, .074f), cap(q, c, e, .076f, .050f))); g = mn(g, sph(q, b, .100f)); g = mn(g, sph(q, c, .086f)); d = smin(d, g, .045f);
  }
  { V a = v3(.30f, .22f, -.03f), b = v3(.62f + .10f * open, .52f, -.10f), c = v3(.72f + .20f * open, .86f, -.16f); d = smin(d, mn(cap(q, a, b, .125f, .100f), cap(q, b, c, .098f, .060f)), .09f); }
  put(d, m, .07f * sinf(q.y * 26) * ss(.6f, .9f, q.y) * (q.z > 0)); for (int k = 0; k < 4; k++) (void)k;
  D *= s; if (keep < D) { D = keep; M = km; T = kt; }
}
/// an arm that is longer than it has any business to be, along these places
static void long_arm(V p, const V *j, int n, float r0, float r1, int m) { for (int i = 0; i + 1 < n; i++) { float a = r0 + (r1 - r0) * i / (n - 1), b = r0 + (r1 - r0) * (i + 1) / (n - 1); put(cap(p, j[i], j[i + 1], a, b), m, .04f * sinf(p.x * 17 + p.z * 23)); if (i) put(sph(p, j[i], a * 1.16f), m, .03f); } }

static float torzy(V p, float y, float R, float r) { return h2(h2(p.x, p.z) - R, p.y - y) - r; }
static float vn3b(V p) { float a = vn(p.x * 3.1f + p.z * 1.7f, p.y * 3.1f - p.z * .9f), b = vn(p.z * 3.3f - p.y * 1.1f + 7, p.x * 2.7f + 3); return .5f * (a + b) + .12f * (vn(p.x * 11 + p.z * 7, p.y * 11) - .5f); }

/// a beard of the old cities: long, square at the end, in rows of curls
static void beard(V q, float w, float h, float dep, int m) {
  float wy = w * (1 + .10f * q.y / h), d = box(q, v3(0, -h * .5f, 0), v3(wy, h * .5f, dep), mn(dep * .92f, w * .55f)); if (d > w * .5f) { put(d - .02f, m, 0); return; }
  float row = h / 9.0f, r = floorf(-q.y / row), cw = w * .29f, x = rep(q.x + (fmodf(fabsf(r), 2) > .5f ? cw * .5f : 0), cw), y = (-q.y - (r + .5f) * row) * cw / row, k = h2(x, y) / (cw * .5f), a = atan2f(y, x), turn = .5f + .5f * cosf(a - k * 7.0f); float up = ss(1.05f, .55f, k); put(d - w * .055f * up * (.62f + .38f * turn), m, .16f + .20f * up * turn - (k > .92f ? .30f : 0)); }

/// the king who would not sleep. his head at the origin, looking along +z. wide: how far his eyes are open; ca: how much of the light is in them
static _Thread_local float LOOK;      // which way his eyes are: he does not shut them, but they do go round the room
static void king_head(V p, float wide, float turn) {
  V q = roty(p, turn), s = v3(fabsf(q.x), q.y, q.z);
  float d = ell(q, v3(0, .06f, -.03f), v3(.205f, .270f, .235f)); d = smin(d, ell(q, v3(0, -.13f, .055f), v3(.135f, .155f, .150f)), .08f);
  d = smin(d, ell(s, v3(.110f, -.020f, .150f), v3(.062f, .040f, .055f)), .05f); d = smin(d, cap(s, v3(.028f, .098f, .212f), v3(.135f, .100f, .150f), .026f, .022f), .035f);      // cheekbones, brows
  float so = ell(s, v3(.082f, .040f, .215f), v3(.066f, .050f, .055f)); d = -smin(-d, so, .02f);                                                                                         // sunk eyes
  d = -smin(-d, ell(s, v3(.120f, -.130f, .135f), v3(.040f, .070f, .050f)), .04f);                                                                                                        // hollow cheeks
  d = smin(d, cap(q, v3(0, .085f, .205f), v3(0, -.050f, .275f), .020f, .034f), .025f); d = smin(d, sph(s, v3(.024f, -.058f, .250f), .022f), .02f);
  put(d, GHOST, -.10f - .25f * ss(.090f, .055f, h2(s.x - .082f, q.y - .035f)));
  float e = sph(s, v3(.080f, .040f, .172f), .050f); float lid = .034f * wide, up = q.y - .040f; if (e < .06f) { float iris = h2(s.x - .080f - LOOK * (q.x < 0 ? -1 : 1), up); int in = fabsf(up) < lid * sqrtf(cl(1 - (s.x - .080f) * (s.x - .080f) / .0023f, 0, 1)); put(e, in ? (iris < .010f ? DARK : iris < .021f ? GOLD : LINEN) : GHOST, in ? (iris < .021f ? .1f : .35f) : -.25f); }
  put(cap(s, v3(.040f, .108f, .232f), v3(.140f, .118f, .160f), .013f, .009f), NIGHT, .10f);
  put(cap(s, v3(.012f, -.098f, .236f), v3(.095f, -.120f, .180f), .021f, .014f), NIGHT, .22f); beard(sub(q, v3(0, -.118f, .140f)), .142f, .54f, .072f, NIGHT);
  put(ell(s, v3(.205f, .010f, -.02f), v3(.022f, .055f, .036f)), GHOST, 0); put(torz(roty(sub(s, v3(.215f, -.085f, -.02f)), 1.2f), v3(0, 0, 0), .034f, .009f), GOLD, 0);
  put(mx(ell(q, v3(0, .02f, -.09f), v3(.235f, .30f, .20f)), q.y - .16f), NIGHT, .06f * sinf(q.y * 60));
  // the crown: gold, fluted, tall, two pairs of horns going up round it, a band of blue stones
  float a = atan2f(q.z + .03f, q.x), r = h2(q.x, q.z + .03f), y = q.y - .16f, w = .248f - .10f * ss(.10f, .62f, y); put(mx(r - w - .006f * cosf(a * 22), mx(-y, y - .62f)) * .8f, GOLD, .10f * cosf(a * 22)); put(ell(q, v3(0, .80f, -.03f), v3(.145f, .085f, .145f)), GOLD, 0); put(sph(q, v3(0, .90f, -.03f), .040f), GOLD, .1f);
  put(h2(r - .250f, y - .020f) - .026f, GOLD, 0); put(h2(r - .250f, y - .125f) - .022f, GOLD, 0); put(mx(fabsf(r - .250f) - .012f, fabsf(y - .072f) - .036f), BRICKB, .05f); float ka = rep(a - PI / 2, .42f); put(len(v3(ka * .26f, y - .072f, r - .262f)) - .024f, RED, .2f);
  for (int t = 0; t < 2; t++) { float y0 = .16f + .14f * t; static const float H[6][3] = {{.235f, 0, .034f}, {.330f, -.010f, .034f}, {.395f, .055f, .030f}, {.400f, .145f, .023f}, {.355f, .225f, .015f}, {.300f, .275f, .006f}}; for (int k = 0; k < 5; k++) put(cap(s, v3(H[k][0] * (1 - .12f * t), .16f + y0 + H[k][1], .03f), v3(H[k + 1][0] * (1 - .12f * t), .16f + y0 + H[k + 1][1], .03f), H[k][2], H[k + 1][2]), BONE, .05f); }
}
/// a scarab as big as a cart, seen from in front and below; the middle of it at the origin
static void scarab(V p, float lift) {
  V q = p, s = v3(fabsf(p.x), p.y, p.z); float back = ell(q, v3(0, .10f, -.55f), v3(.92f, .66f, 1.10f)); float gr = fabsf(q.x) - .018f, st = fabsf(rep(q.x, .23f)) - .010f;
  put(back + .02f * ss(.03f, 0, gr) + .008f * ss(.02f, 0, st), LAPIS, gr < 0 ? -.3f : st < 0 && q.y > 0 ? -.10f : 0); put(mx(fabsf(back) - .030f, fabsf(q.z - .28f + .10f * s.x) - .050f), GOLD, 0);
  put(mx(fabsf(ell(q, v3(0, .10f, -.55f), v3(.95f, .69f, 1.13f))) - .02f, fabsf(q.y + .08f) - .05f), GOLD, 0);
  float hd = ell(q, v3(0, .06f, .62f), v3(.52f, .36f, .34f)); put(hd, LAPIS, .02f); put(ell(q, v3(0, -.02f, .92f), v3(.40f, .16f, .20f)), GOLD, 0);
  for (int k = 0; k < 5; k++) put(cap(q, v3((k - 2) * .15f, -.02f, 1.04f), v3((k - 2) * .20f, .02f, 1.26f - .05f * abs(k - 2)), .060f, .014f), GOLD, .03f);
  put(sph(s, v3(.33f, .14f, .86f), .105f), GLOW, .55f - 1.6f * h2(s.x - .33f, q.y - .14f)); put(cap(q, v3(0, .30f, .72f), v3(0, .72f, .92f), .075f, .020f), GOLD, 0);
  for (int k = 0; k < 3; k++) { float z = .42f - .55f * k, o = .18f * sinf(lift * 6.28f + k * 2.1f); V a = v3(.60f, -.10f, z), b = v3(1.25f, .28f + o, z + .10f - .20f * k), c = v3(1.55f, -.62f + o * .4f, z + .30f - .45f * k), e = v3(1.72f, -.98f + o * .3f, z + .46f - .6f * k); put(cap(s, a, b, .105f, .085f), BRONZE, 0); put(cap(s, b, c, .085f, .055f), BRONZE, 0); put(cap(s, c, e, .055f, .020f), GOLD, 0); put(sph(s, b, .105f), GOLD, 0); }
}

/// cast, hollow, twice the size of a man; leaning on his goad. up: how far his head has come up; hot: how much light there is in his eyes. His feet at the origin, about 3.4 to the top of him
static void herdsman(V p, float up, float hot) {
  if (off(p, v3(0, 1.8f, 0), 2.6f)) return;
  V q = v3(fabsf(p.x), p.y, p.z); float a = atan2f(p.z, p.x);
  // the skirt: fringes, one row over another, down to his shins
  float w = .46f + .16f * ss(1.75f, .35f, p.y), rr = h2(p.x, p.z * 1.25f), row = fr(p.y / .24f); put(mx(rr - w - .030f * (1 - row) - .010f * cosf(a * 34), fabsf(p.y - 1.05f) - .72f) * .7f, BRONZE, -.10f + .16f * (1 - row) + .06f * cosf(a * 34));
  put(mx(rr - w + .02f, fabsf(p.y - 1.80f) - .095f) * .8f, GOLD, 0); put(sph(p, v3(0, 1.80f, .40f), .10f), LAPIS, 0); put(torz(p, v3(0, 1.80f, .43f), .105f, .022f), GOLD, 0);
  for (int s = -1; s <= 1; s += 2) { put(cap(p, v3(s * .24f, .42f, .02f), v3(s * .26f, .12f, .02f), .135f, .110f), BRONZE, 0); put(ell(p, v3(s * .27f, .075f, .14f), v3(.13f, .085f, .26f)), BRONZE, 0); }
  // a chest like a door, plates and nails, and shoulders to go with it
  float ch = smin(ell(p, v3(0, 2.32f, .02f), v3(.60f, .46f, .37f)), ell(p, v3(0, 1.95f, 0), v3(.43f, .30f, .30f)), .16f); ch = smin(ch, ell(q, v3(.22f, 2.42f, .22f), v3(.24f, .19f, .16f)), .08f);
  float seam = mn(fabsf(p.x) - .010f, fabsf(p.y - 2.16f + .10f * q.x) - .010f); put(ch + .014f * ss(.012f, 0, seam), BRONZE, seam < 0 ? -.3f : 0); for (int k = 0; k < 4; k++) put(sph(q, v3(.08f + .13f * k, 2.115f - .02f * k, .335f - .035f * k * k * .6f), .026f), GOLD, 0);
  float hy = 2.98f + .06f * up; V h = rotx(sub(p, v3(0, hy, .10f)), .55f * (1 - up)); V s = v3(fabsf(h.x), h.y, h.z);
  put(cap(p, v3(0, 2.65f, .02f), v3(0, hy, .08f), .17f, .16f), BRONZE, 0);
  // his face: a mask, with nothing behind the eyes but what is lit in there
  float f = ell(h, v3(0, .03f, 0), v3(.215f, .265f, .235f)); f = smin(f, cap(h, v3(0, .05f, .215f), v3(0, -.055f, .285f), .026f, .042f), .03f); float e = ell(s, v3(.090f, .045f, .215f), v3(.062f, .030f, .060f)); f = mx(f, -e); put(f, BRONZE, 0);
  put(ell(s, v3(.090f, .045f, .185f), v3(.055f, .027f, .030f)), hot > .02f ? GLOW : DARK, hot > .02f ? .25f + .65f * hot : 0); put(cap(s, v3(.015f, .105f, .240f), v3(.165f, .110f, .165f), .026f, .018f), BRONZE, .06f);
  beard(sub(h, v3(0, -.10f, .155f)), .175f, .62f, .095f, BRONZE); for (int k = 0; k < 3; k++) put(cap(s, v3(.20f, .02f - .13f * k, -.06f), v3(.225f, -.07f - .13f * k, -.05f), .060f, .055f), BRONZE, -.05f);
  // the round cap with the horns of his herd on it
  put(mx(ell(h, v3(0, .16f, -.01f), v3(.245f, .255f, .245f)), .13f - h.y), BRONZE, .05f); put(torzy(h, .155f, .238f, .028f), GOLD, 0);
  static const float H[6][4] = {{.17f, .235f, .10f, .060f}, {.34f, .275f, .13f, .056f}, {.47f, .355f, .17f, .046f}, {.53f, .475f, .20f, .034f}, {.51f, .590f, .21f, .020f}, {.46f, .670f, .20f, .006f}}; for (int k = 0; k < 5; k++) put(cap(s, v3(H[k][0], H[k][1], H[k][2]), v3(H[k + 1][0], H[k + 1][1], H[k + 1][2]), H[k][3], H[k + 1][3]), GOLD, .02f);
  // both hands on the goad, one over the other
  V tip = v3(.62f, 3.55f, .62f), foot = v3(.50f, .02f, .70f); put(cap(p, foot, tip, .052f, .044f), WOOD, .06f * sinf(p.y * 22)); put(cap(p, tip, v3(.63f, 3.86f, .61f), .058f, .010f), GOLD, 0); put(torzy(sub(p, lerpv(foot, tip, .97f)), 0, .062f, .024f), GOLD, 0);
  V g1 = lerpv(foot, tip, .60f), g2 = lerpv(foot, tip, .53f);
  V sR = v3(-.60f, 2.52f, 0), eR = v3(-.52f, 1.98f, .42f), sL = v3(.60f, 2.52f, 0), eL = v3(.92f, 1.98f, .30f);
  put(cap(p, sR, eR, .180f, .135f), BRONZE, 0); put(cap(p, eR, g2, .130f, .085f), BRONZE, 0); put(cap(p, sL, eL, .180f, .135f), BRONZE, 0); put(cap(p, eL, g1, .130f, .085f), BRONZE, 0); put(sph(p, eR, .150f), GOLD, -.05f); put(sph(p, eL, .150f), GOLD, -.05f);
  for (int k = 0; k < 2; k++) { V g = k ? g2 : g1; put(ell(p, add(g, v3(0, 0, .02f)), v3(.105f, .115f, .115f)), BRONZE, 0); for (int j = 0; j < 4; j++) put(cap(p, add(g, v3(-.055f, .078f - .050f * j, .10f)), add(g, v3(.075f, .072f - .050f * j, .085f)), .026f, .024f), BRONZE, .06f); }
  put(ell(q, v3(.60f, 2.58f, 0), v3(.235f, .190f, .235f)), BRONZE, .03f); put(ell(q, v3(.60f, 2.58f, 0), v3(.242f, .06f, .242f)), GOLD, -.05f);
}
/// a champion of clay on a round base, as tall as a door: helmet, shield, no face to speak of. lit: how much light there is in the cracks. His base at the origin, about 2.6 to the top of him
static void last_piece(V p, float lit) {
  if (off(p, v3(0, 1.35f, 0), 2.2f)) return;
  V q = v3(fabsf(p.x), p.y, p.z); float a = atan2f(p.z, p.x), r = h2(p.x, p.z), ck = fabsf(vn3b(p) - .5f); int crack = ck < .018f; float ct = crack ? -.40f : .10f * (vn(p.x * 9 + p.z * 5, p.y * 9) - .5f); int cm = crack && lit > .05f ? GLOW : CLAY; if (cm == GLOW) ct = .15f + .6f * lit;
  static const float B[9][2] = {{-1, 0}, {.72f, 0}, {.74f, .10f}, {.68f, .20f}, {.60f, .24f}, {.60f, .30f}, {.50f, .36f}, {.42f, .52f}, {-1, .56f}}; put(poly(B, 9, r, p.y) - .012f, cm, ct); put(mx(fabsf(r - .71f) - .02f, fabsf(p.y - .10f) - .045f), BRICKB, fabsf(rep(a, .30f)) < .05f ? .5f : 0);
  static const float C[11][2] = {{-1, .5f}, {.42f, .5f}, {.44f, .70f}, {.36f, 1.05f}, {.40f, 1.40f}, {.52f, 1.68f}, {.50f, 1.84f}, {.34f, 1.94f}, {.20f, 1.98f}, {.18f, 2.08f}, {-1, 2.10f}}; put(poly(C, 11, h2(p.x, p.z * 1.18f), p.y) - .02f + .010f * cosf(a * 20) * ss(1.05f, .95f, p.y), cm, ct + .06f * cosf(a * 20) * ss(1.05f, .95f, p.y));
  put(mx(fabsf(h2(p.x, p.z * 1.18f) - .395f) - .03f, fabsf(p.y - 1.08f) - .055f), CLAY, -.12f);
  V h = sub(p, v3(0, 2.26f, .02f)), s = v3(fabsf(h.x), h.y, h.z); float hd = ell(h, v3(0, 0, 0), v3(.205f, .245f, .225f)); float vis = mx(mx(fabsf(h.y - .02f) - .030f, s.x - .125f), .08f - h.z), slot = mx(mx(s.x - .022f, fabsf(h.y + .09f) - .11f), .08f - h.z); hd = mx(hd, -mn(vis, slot)); put(hd, CLAY, crack ? -.30f : ct * (cm == GLOW ? 0 : 1)); put(ell(h, v3(0, .01f, .06f), v3(.15f, .12f, .12f)), lit > .05f ? GLOW : DARK, lit > .05f ? .2f + .7f * lit : 0);
  put(mx(mx(fabsf(h2(h.y + .02f, h.z + .02f) - .29f) - .055f, fabsf(h.x) - .030f), -h.y - .10f), CLAY, .08f * sinf(atan2f(h.z, h.y) * 30)); put(torzy(h, -.13f, .200f, .028f), GOLD, 0); put(cap(h, v3(0, .22f, -.02f), v3(0, .40f, -.04f), .045f, .040f), GOLD, 0); put(ell(h, v3(0, .58f, -.06f), v3(.070f, .24f, .11f)), GOLD, .10f * sinf(h.y * 40)); put(h2(h2(p.x, p.z) - .445f, p.y - .66f) - .055f, GOLD, .08f * cosf(a * 22));
  // shield on his left arm, the rosette of the Board on it; and a sword, down by his side
  V sh = roty(sub(p, v3(.40f, 1.38f, .46f)), -.42f); float sr = h2(sh.x, sh.y), sa = atan2f(sh.y, sh.x), dome = sh.z + .35f * sr * sr; put(mx(fabsf(dome) - .040f, sr - .50f) * .85f, cm, ct); put(h2(sr - .49f, dome) - .040f, CLAY, .08f); float pet = sr - .30f * (.45f + .55f * fabsf(cosf(sa * 4))); put(mx(fabsf(dome - .045f) - .016f, pet) * .7f, sr < .075f ? GOLD : BRICKB, .15f);
  put(cap(q, v3(.52f, 1.78f, 0), v3(.62f, 1.40f, .06f), .150f, .120f), cm, ct); put(cap(p, v3(-.62f, 1.40f, .06f), v3(-.60f, 1.02f, .30f), .115f, .085f), cm, ct); put(cap(p, v3(-.60f, 1.10f, .22f), v3(-.60f, .92f, .42f), .06f, .06f), CLAY, -.1f); put(cap(p, v3(-.60f, .98f, .36f), v3(-.62f, .30f, .98f), .058f, .030f), CLAY, .05f);
}
/// the heaviest anchor she owns. The hole its cable goes through at the origin, the flukes hanging down
static void best_bower(V p, float swing) {
  V q = rotz(p, swing), s = v3(fabsf(q.x), q.y, q.z); static const float S[6][2] = {{-.30f, .28f}, {.30f, .28f}, {.46f, .10f}, {.74f, -1.75f}, {-.74f, -1.75f}, {-.46f, .10f}};
  float hole = h2(q.x, q.y) - .150f, wear = .03f * vn(q.x * 6, q.y * 6); put(mx(slab(poly(S, 6, q.x, q.y), q.z, .30f, .09f) + wear, -hole), STONE, .14f * (fbm(q.x * 5, q.y * 5 + q.z * 3) - .5f) - (fabsf(rep(q.y + .55f + .30f * q.x * q.x, .34f)) < .018f && fabsf(q.x) < .34f && q.y < -.35f && q.y > -1.3f ? .3f : 0));
  static const float F[10][2] = {{-1.45f, -1.15f}, {-1.05f, -1.42f}, {-.70f, -1.56f}, {.70f, -1.56f}, {1.05f, -1.42f}, {1.45f, -1.15f}, {1.22f, -1.85f}, {.70f, -2.28f}, {-.70f, -2.28f}, {-1.22f, -1.85f}};
  put(slab(poly(F, 10, q.x, q.y), q.z, .385f - .20f * ss(.6f, 1.45f, s.x), .07f), BRONZE, .16f * (fbm(q.x * 4 + 3, q.y * 7) - .5f)); for (int k = 0; k < 4; k++) put(sph(v3(s.x, q.y, fabsf(q.z)), v3(.17f + .22f * k, -1.70f, .385f - .03f * k), .055f), VERD, .1f);
  if (q.y > .10f) put(mx(slab(poly(S, 6, q.x, q.y) - .02f, q.z, .315f, .09f) + .035f * vn(q.x * 9, q.y * 9 + q.z * 5), mx(-hole + .03f, .17f + .05f * vn(q.x * 7, 3) - q.y)), LINEN, -.15f + .15f * vn(q.x * 12, q.y * 12));
  for (int k = 0; k < 7; k++) { float t = k / 6.0f; put(ell(q, v3(-.40f - .22f * t, -.15f - 1.15f * t + .05f * sinf(k * 5.0f), .20f - .10f * sinf(k * 3.0f)), v3(.17f + .05f * sinf(k * 7.0f), .20f, .19f)) + .05f * vn(q.x * 14 + k, q.y * 14), VERD, -.10f + .25f * vn(q.x * 20, q.y * 20)); }
  for (int k = 0; k < 5; k++) if (q.z > 0) put(cap(q, v3(-.06f + .085f * k, -.62f - .03f * k, .30f), v3(-.03f + .085f * k + (k == 4 ? -.40f : 0), -.98f + (k == 4 ? .22f : 0), .31f), .014f, .010f), DARK, .1f);
  put(cap(s, v3(1.28f, -1.72f, 0), v3(1.24f, -2.42f, 0), .16f, .035f), BRONZE, .05f);
}
#endif
