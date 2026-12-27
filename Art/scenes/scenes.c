// Every set there is, one after another. shot: where we stand and what lights it; set: what is there (LAYER: which layer of it is wanted,
// TT: when). Layer 0 is always the farthest.
#include "scenes_people.h"
typedef struct { const char *name; int layers; void (*shot)(Shot *); void (*set)(V); } Scene;
static const V MOONLIGHT = {.62f, .76f, 1.0f}, FIRE = {1.0f, .56f, .22f}, NIGHTBLUE = {.055f, .075f, .16f};
static void lamp(Shot *s, V at, V col, float k, float reach, int far) { Lamp a = {at, col, k, reach, far}; s->lamp[s->lamps++] = a; }

/// how far round an idle movement is (below 0: everything keeps still), and what is wanted of a layer: 1 without its flames, 2 only its flames, 4 not what another layer stands in front of
static float WAG = -1; static int MODE, WANTED;      // (WANTED: the layer that is being drawn)
static float sw(float k, float ph) { return WAG < 0 ? 0 : sinf(2 * PI * k * WAG + ph); }
static void blaze(V p, V c, float tall, float wide, int m) { if (MODE & 1) return; if (len(sub(p, v3(c.x, c.y + tall * .5f, c.z))) > tall * 1.6f) { put(len(sub(p, v3(c.x, c.y + tall * .5f, c.z))) - tall * 1.1f, NONE, 0); return; } float h; float d = flame(p, c, tall, wide, &h); put(d, m, MODE & 2 ? h + 100 : h); }

// ---------------------------------------------------------------- the Brazen Bull
/// cast in plates, riveted, with a furnace in it. h: how hot (0 out, 1 roaring); the middle of its forehead at the origin, looking along +z
static void bull_head(V p, float h, float jaw) {
  V q = v3(fabsf(p.x), p.y, p.z);
  float d = ell(q, v3(0, 0, -.06f), v3(.44f, .47f, .48f)); d = smin(d, cap(q, v3(0, -.10f, .16f), v3(0, -.60f, .60f), .335f, .245f), .14f);
  d = smin(d, box(q, v3(0, -.70f, .70f), v3(.275f, .150f, .165f), .11f), .10f); d = smin(d, ell(q, v3(.24f, -.12f, .12f), v3(.20f, .26f, .26f)), .08f);
  float eye = ell(q, v3(.285f, .015f, .325f), v3(.115f, .072f, .16f)); d = mx(d, -eye); float nos = ell(q, v3(.135f, -.690f, .885f), v3(.070f, .056f, .10f)); d = mx(d, -nos); float mouth = box(q, v3(0, -.835f - .02f * jaw, .72f), v3(.24f, .012f + .05f * jaw, .22f), .01f); d = mx(d, -mouth);
  // the plates it is made of: a seam down the middle of its face, one behind the eyes, one round the muzzle, and nails along them
  float g1 = fabsf(q.x) - .010f, g2 = fabsf(q.z - .13f + q.y * .25f) - .010f, g3 = fabsf(q.y + .47f - q.z * .18f) - .010f, seam = mn(mn(g1, g2), g3);
  put(d + .012f * ss(.010f, 0, seam), BRONZE, seam < 0 ? -.30f : 0);
  if (q.z > .12f && q.y > -.62f) put(mx(fabsf(d) - .013f, h2(q.x - .060f, rep(q.y * .80f - q.z * .60f, .125f)) - .021f) * .8f, GOLD, 0);
  // brows, like two hands
  put(cap(q, v3(.10f, .130f, .425f), v3(.45f, .115f, .205f), .062f, .078f), BRONZE, .04f); put(cap(q, v3(.12f, -.085f, .455f), v3(.42f, -.095f, .260f), .036f, .040f), BRONZE, 0);
  put(ell(q, v3(.285f, .010f, .300f), v3(.085f, .055f, .085f)), h > .02f ? GLOW : DARK, h > .02f ? .25f + .70f * h - 2.2f * h2(q.x - .285f, q.y - .010f) : .1f);
  put(ell(q, v3(.135f, -.690f, .83f), v3(.055f, .045f, .06f)), h > .3f ? GLOW : DARK, h > .3f ? .10f + .45f * h : 0); if (h > .3f) put(box(q, v3(0, -.835f, .70f), v3(.22f, .010f, .18f), .005f), GLOW, .15f + .5f * h);
  // a disc on its forehead, a ring in its nose, ears, and the horns
  V f = rotx(sub(p, v3(0, .20f, .43f)), -.35f); put(slab(h2(f.x, f.y) - .135f, f.z, .030f, .015f), GOLD, 0); float a = atan2f(f.y, f.x), rr = h2(f.x, f.y); put(slab(mx(rr - .100f, -(cosf(a * 8) * .030f + .055f - rr)), f.z - .018f, .024f, .006f), LAPIS, 0); put(sph(f, v3(0, 0, .032f), .034f), GOLD, .1f);
  put(torz(rotx(sub(p, v3(0, -.800f, .885f)), .35f), v3(0, 0, 0), .115f, .026f), GOLD, 0);
  put(ell(rotz(sub(q, v3(.40f, .10f, -.10f)), -.35f), v3(.17f, 0, 0), v3(.21f, .085f, .060f)), BRONZE, 0);
  static const float H[8][4] = {{.33f, .30f, -.04f, .165f}, {.56f, .37f, -.06f, .158f}, {.82f, .41f, -.02f, .140f}, {1.06f, .48f, .08f, .116f}, {1.24f, .62f, .24f, .090f}, {1.32f, .82f, .42f, .060f}, {1.30f, 1.02f, .58f, .030f}, {1.24f, 1.14f, .68f, .008f}};
  for (int k = 0; k < 7; k++) { V a0 = v3(H[k][0], H[k][1], H[k][2]), b0 = v3(H[k + 1][0], H[k + 1][1], H[k + 1][2]); put(cap(q, a0, b0, H[k][3], H[k + 1][3]), k < 1 ? GOLD : BONE, k < 1 ? 0 : .05f - .03f * k); if (k == 1 || k == 3) { V ax = nrm(sub(b0, a0)), w = sub(q, a0); float al = dot(w, ax); put(h2(len(sub(w, mul(ax, al))) - H[k][3] - .004f, al) - .026f, GOLD, 0); } }
}
static void bull_body(V p, float h) {
  V q = v3(fabsf(p.x), p.y, p.z); float d = cap(q, v3(0, -.10f, -.32f), v3(0, -.34f, -1.35f), .56f, .98f); d = smin(d, ell(q, v3(0, -.30f, -1.9f), v3(1.12f, 1.16f, 1.10f)), .20f); d = smin(d, ell(q, v3(0, -.55f, -3.3f), v3(1.05f, 1.02f, 1.5f)), .30f);
  float dew = ell(q, v3(0, -.95f, -.95f), v3(.20f, .55f, .50f)); d = smin(d, dew, .18f); d = smin(d, cap(q, v3(.62f, -.80f, -1.45f), v3(.72f, -1.85f, -1.10f), .46f, .27f), .16f);
  float hoop = fabsf(rep(p.z + .15f, .62f)) - .016f; put(d + .016f * ss(.02f, 0, hoop), BRONZE, hoop < 0 ? -.30f : 0);
  float an = atan2f(p.y + .35f, p.x), k = rep(an, .26f); V n = v3(0, 0, rep(p.z + .23f, .62f)); put(mx(fabsf(d) - .022f, h2(k * 1.0f, n.z) - .030f) * .7f, GOLD, 0);
  put(cap(q, v3(.72f, -1.85f, -1.10f), v3(.74f, -2.72f, -1.22f), .235f, .175f), BRONZE, 0); put(sph(q, v3(.72f, -1.85f, -1.06f), .285f), BRONZE, .03f); put(cap(q, v3(.74f, -2.72f, -1.20f), v3(.76f, -2.98f, -1.10f), .20f, .27f), GOLD, -.05f);
  // the door of the furnace, in its chest
  float gr = box(q, v3(0, -1.30f, -.62f), v3(.24f, .26f, .20f), .05f); if (h > .1f) { put(gr, GLOW, .12f + .6f * h - .5f * h2(q.x, q.y + 1.30f)); for (int j = 0; j < 3; j++) put(cap(q, v3(j * .10f, -1.02f, -.40f), v3(j * .10f, -1.58f, -.44f), .024f, .024f), BRONZE, 0); }
}
static void hall_back(V p) {
  // a wall of glazed blue brick with gold bulls walking along it, and piers standing out of it
  float z = -7.2f, pier = mx(fabsf(rep(p.x + 1.8f, 3.6f)) - .55f, 0); float w = p.z - z - (pier <= 0 ? .55f : 0); float u = p.x, y = p.y + 3.0f;
  float t = ashlar(u, y, .46f, .20f, 3), band = fabsf(y - 1.35f) < .06f || fabsf(y - 3.55f) < .06f; int gold = band; put(w * .8f, gold ? GOLD : BRICKB, gold ? 0 : t);
  put(plane(p, -3.0f), STONE, -.10f + ashlar(p.x, p.z, 1.3f, .9f, 5) * .7f);
}
static void bull1_shot(Shot *s) { s->eye = v3(1.05f, -1.15f, 4.2f); s->look = v3(.02f, -.10f, 0); s->lens = .70f; s->sky = 0; s->far = 26; s->dim_up = v3(.085f, .100f, .180f); s->dim_dn = v3(.10f, .050f, .035f);
  lamp(s, v3(-2.6f, 1.3f, 2.6f), FIRE, 3.6f, 4.0f, 0); lamp(s, v3(3.2f, 2.4f, -1.9f), v3(.42f, .60f, 1.0f), 4.2f, 3.6f, 0); lamp(s, v3(.1f, -1.42f, .75f), v3(1.0f, .40f, .12f), 2.4f, 1.5f, 0); lamp(s, v3(-4.8f, .6f, -5.6f), FIRE, 3.4f, 3.2f, 0); lamp(s, v3(5.6f, .6f, -5.8f), FIRE, 3.4f, 3.2f, 0);
  s->haze = v3(.040f, .032f, .062f); s->haze_k = .07f; s->haze_from = 5.0f; }
static void bull1_set(V p) { if (LAYER == 0) hall_back(p); else { bull_head(rotx(roty(p, .10f), .10f), TT, TT > .6f); bull_body(p, TT); } }


// ---------------------------------------------------------------- the Underbed
/// the first bed of the First Watch, from the floor, looking in under it. TT: how far they have come out
static float UNDER = 3.2f;      // how wide the dark under the bed is
static void bed_set(V p) {
  if (LAYER == 0) {      // the room behind it, and the floor
    float z = -6.5f; put(p.z - z + .06f * vn(p.x * 3, p.y * 3), STONE, ashlar(p.x, p.y, .9f, .42f, 2) - .05f); put(plane(p, 0) - .014f * ss(.05f, 0, mn(fabsf(rep(p.x + .35f * fmodf(fabsf(idx(p.z, .85f)), 2), 1.15f)) * 0 + fabsf(rep(p.z + .42f, .85f)), .5f)), STONE, .5f * ashlar(p.x, p.z, 1.15f, .85f, 7));
    for (int k = -1; k <= 1; k += 2) { V q = v3(p.x - k * 3.35f, p.y, p.z + 4.6f); put(cap(q, v3(0, 0, 0), v3(0, 2.0f, 0), .05f, .05f), WOOD, 0); put(cap(q, v3(0, 2.0f, 0), v3(0, 2.2f, 0), .11f, .16f), BRONZE, 0); blaze(q, v3(0, 2.16f, 0), .75f, .16f, GLOW); }
    return;
  }
  V q = v3(fabsf(p.x), p.y, p.z);
  if (LAYER == 1) {
    // the bed: cedar rails as thick as a man, bronze feet like a lion's, the blanket hanging down in front, and nothing under it
    put(box(q, v3(0, 1.36f, -1.6f), v3(2.35f, .17f, 2.1f), .04f), CEDAR, .06f * sinf(p.x * 5 + 2 * sinf(p.y * 30)) - (fabsf(rep(p.x, .6f)) < .012f ? .2f : 0)); put(box(q, v3(0, 1.36f, .52f), v3(2.42f, .20f, .07f), .03f), CEDAR, .05f * sinf(p.x * 4 + sinf(p.y * 40)));
    for (int k = 0; k < 9; k++) put(ell(v3(p.x - (k - 4) * .52f, p.y - 1.37f, p.z - .60f), v3(0, 0, 0), v3(.085f, .085f, .035f)), GOLD, 0);
    put(cap(q, v3(2.12f, 1.25f, .40f), v3(2.16f, .30f, .44f), .150f, .110f), BRONZE, .05f * sinf(p.y * 30)); put(ell(q, v3(2.18f, .13f, .54f), v3(.19f, .14f, .27f)), BRONZE, 0); for (int k = 0; k < 4; k++) put(ell(q, v3(2.05f + k * .085f, .070f, .78f), v3(.045f, .055f, .085f)), GOLD, 0);
    float hem = 1.10f + .10f * vn(p.x * 1.3f, 3) + .035f * sinf(p.x * 9), fold = .045f * sinf(p.x * 11 + 2 * sinf(p.x * 2.3f)); if (p.y > .8f) put(mx(fabsf(p.z - .66f - fold) - .018f, mx(fabsf(p.x) - 1.75f, mx(hem - p.y, p.y - 1.75f))) * .5f, RED, .10f * cosf(p.x * 11 + 2 * sinf(p.x * 2.3f)) + (fabsf(p.y - hem - .05f) < .018f ? .3f : 0)); 
    put(box(q, v3(0, 1.72f, -1.5f), v3(2.2f, .20f, 2.1f), .16f), RED, .05f * sinf(p.x * 11)); put(box(q, v3(0, .62f, -3.4f), v3(UNDER, .62f, .06f), .01f), DARK, -.2f); put(box(q, v3(0, .004f, -1.6f), v3(2.1f, .006f, 1.9f), .001f), DARK, -.2f);
    return;
  }
  // what is under it: arms. More of them than there should be, and every one of them a length too long
  float e = TT; const float A[7][8] = {{-1.55f, -.9f, .62f, -.75f, .80f, -1.35f, 1.65f, 1.0f}, {1.45f, -.7f, .66f, -.3f, .78f, 1.55f, 1.95f, .95f}, {-.62f, -1.4f, .50f, -.35f, .70f, -.55f, 2.35f, 1.10f}, {.52f, -1.2f, .56f, -.1f, .82f, .35f, 1.45f, .90f}, {-1.05f, -1.9f, .40f, -1.0f, .55f, -1.75f, .95f, .85f}, {1.05f, -1.8f, .42f, -.8f, .60f, .95f, .75f, .80f}, {.05f, -2.2f, .36f, -1.2f, .62f, -.10f, .65f, .80f}};
  for (int k = 0; k < 7; k++) { const float *a = A[k]; float w = cl(e * 1.6f - .09f * k, 0, 1), out = -1.1f + (a[6] + 1.1f) * w, tap = (WAG < 0 ? .05f * fabsf(sinf(TT * 9 + k * 1.7f)) : .10f * powf(fabsf(sinf(PI * WAG + k * .5f)), 3)) * w; V j[4] = {v3(a[0], .28f, a[1] - 1.2f), v3(a[0] + .10f * a[7], a[2], a[1]), v3(lerpv(v3(a[0], 0, 0), v3(a[5], 0, 0), .6f).x, a[4] * (.70f + .3f * w), lerpv(v3(0, 0, a[3]), v3(0, 0, out), .55f).z), v3(a[5], .175f + tap, out)};
    V f = nrm(v3((a[5] - a[0]) * .35f, -.10f - tap * 1.5f, 1)); long_arm(p, j, 4, .105f, .070f, BONE); hand(p, j[3], f, v3(0, 1, 0), .33f, 1.0f, BONE); }
}
static void bed1_shot(Shot *s) { s->eye = v3(.35f, .62f, 5.6f); s->look = v3(-.05f, .86f, 0); s->lens = .52f; s->tilt = .035f; s->sky = 0; s->far = 22; s->dim_up = v3(.040f, .050f, .095f); s->dim_dn = v3(.030f, .022f, .030f);
  lamp(s, v3(2.9f, 2.9f, 3.0f), FIRE, 3.4f, 3.4f, 0); lamp(s, v3(-3.2f, 1.2f, 2.2f), v3(.40f, .56f, 1.0f), 1.7f, 3.0f, 0); lamp(s, v3(3.35f, 2.4f, -4.4f), FIRE, 2.6f, 2.8f, 0); lamp(s, v3(-3.35f, 2.4f, -4.4f), FIRE, 2.6f, 2.8f, 0);
  s->haze = v3(.022f, .022f, .045f); s->haze_k = .06f; s->haze_from = 6; }

// ---------------------------------------------------------------- the Sleepless King
static void king_shot(Shot *s) { s->eye = v3(.34f, -.10f, 1.75f); s->look = v3(-.02f, .20f, 0); s->lens = .72f; s->sky = 0; s->far = 12; s->dim_up = v3(.060f, .070f, .130f); s->dim_dn = v3(.070f, .036f, .030f);
  lamp(s, v3(-.95f, .05f, 1.15f), FIRE, 2.9f, 1.3f, 0); lamp(s, v3(1.6f, .9f, -.9f), v3(.42f, .62f, 1.0f), 3.6f, 1.6f, 0); lamp(s, v3(.25f, -.75f, .95f), v3(1.0f, .45f, .16f), 1.2f, .9f, 0); lamp(s, v3(-2.4f, .5f, -2.6f), FIRE, 2.6f, 1.9f, 0);
  s->haze = v3(.040f, .026f, .050f); s->haze_k = .16f; s->haze_from = 2.4f; }
static void king_set(V p) {
  if (LAYER == 0) {      // the back of his throne: black stone, gold, and an eye that does not shut either
    float y = p.y, z = p.z + 1.25f; put(box(v3(p.x, y, z), v3(0, .2f, 0), v3(.92f, 1.9f, .12f), .03f), TOMBST, ashlar(p.x, y, .5f, .30f, 4) * .6f); float a = fabsf(fabsf(p.x) - .80f) - .03f; put(mx(a, fabsf(z - .125f) - .02f), GOLD, 0);
    V q = v3(p.x, y - .92f, z - .13f); put(torz(q, v3(0, 0, 0), .34f, .030f), GOLD, 0); put(slab(h2(q.x, q.y) - .30f, q.z, .015f, .005f), BRICKB, 0); for (int k = 0; k < 16; k++) { float g = k * PI / 8; put(cap(q, v3(.38f * cosf(g), .38f * sinf(g), 0), v3(.60f * cosf(g), .60f * sinf(g), 0), .026f, .006f), GOLD, 0); }
    put(p.z + 3.4f + .05f * vn(p.x * 4, y * 4), TOMBST, ashlar(p.x, y, .9f, .45f, 9)); for (int k = -1; k <= 1; k += 2) { V c = v3(p.x - k * 2.3f, p.y, p.z + 2.7f); put(mx(h2(c.x, c.z) - .30f - .02f * cosf(atan2f(c.z, c.x) * 14), fabsf(c.y) - 4), TOMBST, .10f); put(h2(h2(c.x, c.z) - .32f, rep(c.y, .8f)) - .05f, GOLD, 0); }
    return;
  }
  LOOK = .021f * sw(1, 0); king_head(p, TT, .18f); LOOK = 0;
  V q = v3(fabsf(p.x), p.y, p.z); put(smin(ell(q, v3(0, -.86f, -.06f), v3(.52f, .40f, .27f)), cap(q, v3(0, -.60f, -.03f), v3(0, -.25f, -.01f), .125f, .100f), .12f), NIGHT, .06f + .10f * sinf(p.x * 30 + 3 * sinf(p.y * 7)));
  put(ell(q, v3(.42f, -.66f, -.05f), v3(.165f, .13f, .16f)), GOLD, .06f * sinf(q.x * 60)); for (int k = 0; k < 4; k++) { float R = .20f + .065f * k; float d = h2(h2(p.x, (p.y + .47f) * 1.15f) - R, p.z - .19f + .30f * R * R + .05f) - .022f; if (p.y < -.36f) put(d * .8f, k % 2 ? BRICKB : GOLD, .05f); }
}

// ---------------------------------------------------------------- the Sun Roller
static void roll_shot(Shot *s) { s->eye = v3(-.9f, -1.35f, 5.4f); s->look = v3(.05f, .25f, 0); s->lens = .84f; s->tilt = -.05f; s->sky = 0; s->far = 44; s->dim_up = v3(.060f, .070f, .130f); s->dim_dn = v3(.110f, .060f, .030f);
  lamp(s, v3(-3.4f, 1.0f, 3.2f), FIRE, 3.2f, 3.8f, 0); lamp(s, v3(3.6f, 2.6f, -1.6f), v3(.40f, .60f, 1.0f), 4.0f, 3.6f, 0); lamp(s, v3(.5f, -1.8f, 2.6f), v3(1.0f, .62f, .22f), 1.9f, 2.2f, 0); lamp(s, v3(-4.2f, 1.2f, -5.0f), FIRE, 3.2f, 3.2f, 0); lamp(s, v3(4.4f, 1.2f, -5.0f), FIRE, 3.2f, 3.2f, 0);
  s->haze = v3(.040f, .030f, .050f); s->haze_k = .055f; s->haze_from = 6; }
static void roll_set(V p) {
  if (LAYER == 0) {
    float fl = -2.35f; put(plane(p, fl), TOMBST, .5f * ashlar(p.x, p.z, 1.4f, 1.1f, 5)); put(p.z + 7.5f, fabsf(p.y - .9f) < .42f && fabsf(rep(p.x, .9f)) < .16f ? RED : MUDB, ashlar(p.x, p.y, 1.0f, .5f, 9) * .7f); V c = v3(rep(p.x, 4.4f), p.y, p.z + 6.0f); if (fabsf(idx(p.x, 4.4f)) > .5f) { put(mx(h2(c.x, c.z) - .46f - .03f * cosf(atan2f(c.z, c.x) * 14), fabsf(c.y) - 6) * .8f, TOMBST, .10f); put(h2(h2(c.x, c.z) - .50f, rep(c.y + .3f, 1.3f)) - .07f, GOLD, 0); }
    return;
  }
  V b = v3(0, -.62f, 0); float R = 1.62f; V q = rotx(sub(p, b), -TT * 1.2f - .045f * sw(1, 0));
  if (LAYER == 1) {      // the sun: everything the thieves dropped, rolled into a ball. Cups, rings, plates, coin
    float r = len(q); if (r > R + .55f) { put(r - R - .35f, NONE, 0); return; }
    float th = acosf(cl(q.y / r, -1, 1)), rows = 11, ro = floorf(th / PI * rows), tc = (ro + .5f) * PI / rows, cn = mx(3, floorf(2 * PI * sinf(tc) * rows / PI)), ph = atan2f(q.z, q.x), ci = floorf((ph + PI) / (2 * PI) * cn), pc = (ci + .5f) * 2 * PI / cn - PI; float id = h1(ci + 3, ro + 7), j1 = h1(ci, ro) - .5f, j2 = h1(ro, ci + 9) - .5f; pc += j1 * .10f; tc += j2 * .08f;
    V n = v3(sinf(tc) * cosf(pc), cosf(tc), sinf(tc) * sinf(pc)), w = sub(q, mul(n, R - .02f)), tx = nrm(v3(-n.z + .001f, 0, n.x)), ty = v3(n.y * tx.z - n.z * tx.y, n.z * tx.x - n.x * tx.z, n.x * tx.y - n.y * tx.x); w = v3(dot(w, tx), dot(w, ty), dot(w, n)); float k = 1;
    put(r - R + .10f, GOLD, -.25f); float d; int m = GOLD;
    if (id < .30f) { d = torz(w, v3(0, 0, .05f), .165f, .050f); m = id < .06f ? SILVER : GOLD; } else if (id < .58f) { d = slab(h2(w.x, w.y) - .200f, w.z - .02f, .035f, .02f); d = mn(d, torz(w, v3(0, 0, .05f), .185f, .024f)); } else if (id < .80f) { V c = rotx(w, j1 * 2); d = mx(fabsf(h2(c.x, c.z) - .125f - .06f * c.y) - .020f, fabsf(c.y) - .15f); m = id < .64f ? BRICKB : GOLD; } else { d = ell(w, v3(0, 0, .02f), v3(.19f, .15f, .13f)); m = id < .86f ? RED : id < .90f ? LAPIS : GOLD; }
    put(d * .62f * k, m, .10f * j2); return;
  }
  scarab(rotz(sub(p, v3(0, 1.42f + .02f * sw(2, 0), -.10f)), .02f * sw(1, 1)), WAG < 0 ? TT * 4 : TT * 4 + WAG);
}

// ---------------------------------------------------------------- the Bronze Herdsman
static void herd_shot(Shot *s) { s->eye = v3(-1.15f, .55f, 6.6f); s->look = v3(.12f, 1.98f, 0); s->lens = .62f; s->tilt = .03f; s->sky = 0; s->far = 30; s->dim_up = v3(.060f, .072f, .135f); s->dim_dn = v3(.080f, .045f, .030f);
  lamp(s, v3(-3.4f, 2.6f, 2.6f), FIRE, 3.6f, 3.8f, 0); lamp(s, v3(3.4f, 4.4f, -2.2f), v3(.42f, .60f, 1.0f), 4.6f, 3.8f, 0); lamp(s, v3(4.6f, 1.3f, -4.2f), FIRE, 3.6f, 3.2f, 0); lamp(s, v3(-4.8f, 1.3f, -4.6f), FIRE, 3.6f, 3.2f, 0);
  s->haze = v3(.045f, .032f, .058f); s->haze_k = .05f; s->haze_from = 7; }
/// a bull's head let into a wall, breathing out: small, for a row of them
static void mouth(V p, float h) { V q = v3(fabsf(p.x), p.y, p.z); float d = ell(q, v3(0, 0, 0), v3(.30f, .34f, .26f)); d = smin(d, cap(q, v3(0, -.06f, .15f), v3(0, -.24f, .44f), .21f, .17f), .08f); d = mx(d, -box(q, v3(0, -.36f, .50f), v3(.13f, .035f, .16f), .01f)); put(d, BRONZE, 0); put(sph(q, v3(.17f, .06f, .24f), .045f), h > .1f ? GLOW : DARK, .3f + .5f * h); if (h > .1f) put(box(q, v3(0, -.36f, .46f), v3(.12f, .028f, .12f), .01f), GLOW, .2f + .6f * h);
  put(cap(q, v3(.22f, .22f, 0), v3(.52f, .26f, .06f), .085f, .070f), BONE, 0); put(cap(q, v3(.52f, .26f, .06f), v3(.68f, .52f, .18f), .070f, .012f), BONE, .05f); }
static void herd_set(V p) {
  if (LAYER == 0) {
    float z = -7.0f, y = p.y; float t = ashlar(p.x, y, .46f, .20f, 3); int gold = fabsf(y - .55f) < .06f || fabsf(y - 3.9f) < .06f; float pier = fabsf(rep(p.x + 1.9f, 3.8f)) - .50f; put(p.z - z, gold ? GOLD : BRICKB, gold ? 0 : t - .10f); put(mx(pier, p.z - z - .5f), gold ? GOLD : BRICKB, gold ? 0 : t);
    put(plane(p, 0), STONE, ashlar(p.x, p.z, 1.3f, 1.0f, 5) * .6f); V q = v3(rep(p.x, 3.8f), y - 2.35f, p.z - z - .10f); float k = idx(p.x, 3.8f); mouth(mul(q, 1 / 1.35f), TT * (.6f + .4f * h1(k, 2))); return;
  }
  { V q = p; q.x += .022f * sw(1, 0) * p.y * .4f; herdsman(q, TT, TT * (.85f + .15f * sw(2, 0))); }
}

// ---------------------------------------------------------------- the Last Piece
static void board_floor(V p) {      // the game of twenty squares, the size of a hall: blue and shell, rosettes, a frame of dark wood
  const float C = 2.0f; float x = p.x, z = p.z, cx = idx(x, C), cz = idx(z, C), u = rep(x, C), w = rep(z, C), e = mx(fabsf(u), fabsf(w)); int ros = (int)fabsf(fmodf(cx + cz * 2 + 40, 4)) == 0; float r = h2(u, w), a = atan2f(w, u); float t = 0; int m = LINEN;
  int five = !ros && (int)fabsf(fmodf(cx + cz + 40, 2)) == 1; if (e > .90f) { m = BRICKB; t = e > .97f ? -.25f : .05f; } else if (ros) { float pet = .74f * (.50f + .50f * powf(fabsf(cosf(a * 4)), .7f)); m = r < .17f ? RED : r < pet ? GOLD : r < .84f && r > .79f ? GOLD : BRICKB; t = r < pet ? (r > pet - .05f ? -.25f : .12f) : -.05f; } else { m = STONE; t = .14f * (vn(x * 5, z * 5) - .5f) + .10f; if (five) { float q5 = 9; for (int k = 0; k < 5; k++) q5 = mn(q5, h2(u - (k == 4 ? 0 : (k & 1 ? .5f : -.5f)), w - (k == 4 ? 0 : (k & 2 ? .5f : -.5f)))); if (q5 < .15f) { m = q5 < .05f ? GOLD : BRICKB; t = 0; } } }
  put(plane(p, 0) + (e > .985f ? .02f : 0), m, t - .10f + .08f * (vn(x * 3, z * 3) - .5f));
}
static void war_wall(V p, float z, float s) {      // the wall of the barrow: a banner for either side, and a torch by each
  put((p.z - z + .06f * vn(p.x, p.y)) * .9f, MUDB, ashlar(p.x, p.y, 1.0f, .34f, 3)); float k = p.x < 0 ? -1 : 1; V q = v3(p.x - k * 3.5f * s, p.y, p.z - z - .30f); if (q.z > 1.6f) return;
  float wv = .07f * sinf(p.y * 2.2f + k) + .035f * sinf(q.x * 5 + p.y), r = h2(q.x, p.y - 4.2f * s), a = atan2f(p.y - 4.2f * s, q.x); int gold = r < .50f * s * (.42f + .58f * fabsf(cosf(a * 4))) || fabsf(r - .62f * s) < .035f * s || fabsf(fabsf(q.x) - .74f * s) < .035f * s;
  put(mx(fabsf(q.z - wv) - .025f, mx(fabsf(q.x) - .84f * s, mx(p.y - 5.7f * s, (2.1f + .6f * (1 - fabsf(q.x) / (.84f * s))) * s - p.y))) * .7f, gold ? GOLD : k < 0 ? RED : BRICKB, .08f * cosf(q.x * 5 + p.y)); put(cap(q, v3(-1.0f * s, 5.75f * s, 0), v3(1.0f * s, 5.75f * s, 0), .05f, .05f), BRONZE, 0);
  V t = v3(fabsf(p.x) - 1.7f * s, p.y - 2.9f * s, p.z - z - .45f); put(cap(t, v3(0, -.5f, -.40f), v3(0, 0, 0), .05f, .09f), BRONZE, 0); blaze(t, v3(0, .05f, 0), .85f, .17f, GLOW);
}
static void piece_shot(Shot *s) { s->eye = v3(1.5f, .75f, 6.4f); s->look = v3(-.05f, 1.62f, 0); s->lens = .62f; s->tilt = -.03f; s->sky = 0; s->far = 34; s->dim_up = v3(.052f, .066f, .125f); s->dim_dn = v3(.080f, .048f, .034f);
  lamp(s, v3(-3.0f, 3.4f, 3.0f), FIRE, 3.7f, 3.8f, 0); lamp(s, v3(3.6f, 3.6f, -2.4f), v3(.42f, .60f, 1.0f), 4.4f, 3.6f, 0); lamp(s, v3(-1.6f, 6.0f, -1.4f), v3(.38f, .85f, .80f), 3.2f, 3.4f, 0); lamp(s, v3(2.4f, 6.2f, -1.2f), v3(.38f, .85f, .80f), 3.0f, 3.4f, 0); lamp(s, v3(2.6f, 4.1f, -9.5f), FIRE, 3.4f, 3.4f, 0); lamp(s, v3(-2.6f, 4.1f, -9.5f), FIRE, 3.4f, 3.4f, 0);
  s->haze = v3(.030f, .034f, .056f); s->haze_k = .03f; s->haze_from = 9; }
static void piece_set(V p) {
  if (LAYER == 0) { board_floor(p); war_wall(p, -11, 1.25f); return; }
  if (LAYER == 1) {      // the two of them, as big as houses, one over either shoulder of it: whose move is it
    float d = -2.1f * (1 - TT) * (1 - TT) + .14f * sw(1, 0); hand(p, v3(-3.6f, 5.35f - d, -2.4f), v3(.62f, -.62f, .30f), v3(-.45f, .75f, .30f), 1.55f, .35f, GHOST); put(cap(p, v3(-3.6f, 5.35f - d, -2.4f), v3(-7.0f, 7.4f, -3.4f), .52f, .85f), GHOST, 0); hand(p, v3(3.9f, 5.55f + d, -2.8f), v3(-.66f, -.55f, .30f), v3(.45f, .78f, .30f), 1.55f, .8f, GHOST); put(cap(p, v3(3.9f, 5.55f + d, -2.8f), v3(7.4f, 7.6f, -3.6f), .52f, .85f), GHOST, 0); return;
  }
  last_piece(p, TT * (.80f + .20f * sw(1, 0)));
}

// ---------------------------------------------------------------- the Best Bower
static void bower_shot(Shot *s) { s->eye = v3(-1.7f, -1.55f, 6.2f); s->look = v3(.10f, .15f, 0); s->lens = .74f; s->tilt = .06f; s->sky = 1; s->far = 60; s->dim_up = v3(.070f, .100f, .190f); s->dim_dn = v3(.055f, .045f, .050f);
  lamp(s, v3(.40f, .34f, -1.0f), v3(.72f, .84f, 1.0f), 1.25f, 0, 1); lamp(s, v3(-3.0f, .3f, 2.4f), FIRE, 3.4f, 3.4f, 0); lamp(s, v3(3.2f, -1.2f, 1.2f), FIRE, 1.6f, 2.4f, 0);
  s->haze = v3(.075f, .105f, .175f); s->haze_k = .030f; s->haze_from = 6; s->haze_low = 0; }
static void bower_set(V p) {
  float dk = -2.95f;
  if (LAYER == 0) {      // her bow: planks, bulwarks, a stem post with an eye on it, the forestay; and the sea, which is not doing anything
    float pl = fabsf(rep(p.x, .34f)) - .012f, side = 3.4f - .17f * mx(-p.z - 1, 0) * mx(-p.z - 1, 0) * .32f; put(mx(p.y - dk, fabsf(p.x) - side) , WOOD, (pl < 0 ? -.3f : .06f * sinf(p.z * 3 + 9 * h1(idx(p.x, .34f), 3)) + .10f * (h1(idx(p.x, .34f), 5) - .5f)));
    float bw = fabsf(fabsf(p.x) - side) - .10f; put(mx(mx(bw, fabsf(p.y - dk - .45f) - .55f), p.z - 8) * .8f, CEDAR, fabsf(rep(p.y - dk, .30f)) < .02f ? -.3f : 0); put(mx(mx(fabsf(fabsf(p.x) - side) - .16f, fabsf(p.y - dk - 1.05f) - .075f), p.z - 8) * .8f, WOOD, .08f);
    put(cap(p, v3(0, dk - 1, -6.0f), v3(0, dk + 3.4f, -7.6f), .26f, .20f), CEDAR, 0); V e = sub(p, v3(0, dk + 2.5f, -7.05f)); put(cap(p, v3(0, dk + 3.0f, -7.2f), v3(.4f, 9.0f, 6.0f), .045f, .045f), STRAW, 0); (void)e;
    put(p.y - (dk - 1.7f) - .05f * sinf(p.x * 1.7f + p.z * .9f) - .03f * sinf(p.x * 3.1f - p.z * 2.3f + 1), WATER, 0); for (int k = -1; k <= 1; k += 2) { V b = v3(p.x - k * 1.9f, p.y - dk, p.z + 1.9f); put(cap(b, v3(0, 0, 0), v3(0, .95f, 0), .20f, .17f), WOOD, 0); put(ell(b, v3(0, .98f, 0), v3(.26f, .12f, .26f)), WOOD, .05f); put(torzy(b, .45f, .24f, .055f), STRAW, .1f); }
    V l = sub(p, v3(-3.05f, dk + 1.15f, .9f)); put(box(l, v3(0, .30f, 0), v3(.12f, .20f, .12f), .02f), GLOW, .75f - 1.2f * h2(l.x, l.y - .30f)); for (int k = 0; k < 4; k++) put(cap(l, v3(k & 1 ? .13f : -.13f, .08f, k & 2 ? .13f : -.13f), v3(k & 1 ? .13f : -.13f, .52f, k & 2 ? .13f : -.13f), .020f, .020f), BRONZE, 0); put(cap(l, v3(0, .54f, 0), v3(0, .66f, 0), .15f, .04f), BRONZE, 0);
    return;
  }
  float hang = .20f * sinf((TT + (WAG < 0 ? 0 : WAG)) * 2 * PI); V o = v3(0, 1.25f, 0); best_bower(sub(p, o), hang);
  // the cable, up out of the picture, and round the stock of it
  V c = rotz(sub(p, o), hang); for (int k = 0; k < 3; k++) { float R = .22f + .02f * k; put(h2(h2(c.y - .06f, c.z) - R, c.x - .02f + .10f * (k - 1)) - .062f, STRAW, .12f * sinf(atan2f(c.z, c.y) * 12 + k)); } float tw = .012f * sinf(p.y * 16); put(cap(v3(p.x + tw, p.y, p.z), v3(o.x, o.y + .16f, o.z + .05f), v3(o.x + .12f, 7.5f, -.6f), .105f, .105f), STRAW, .16f * sinf(p.y * 20 + 2 * atan2f(p.z, p.x)));
}

#include "scenes_more.h"
#include "scenes_shots.h"

static const Scene SCENES[] = {MORE_SHOTS
  {"bull1", 2, bull1_shot, bull1_set}, {"bed1", 3, bed1_shot, bed_set}, {"king1", 2, king_shot, king_set}, {"roll1", 3, roll_shot, roll_set},
  {"herd1", 2, herd_shot, herd_set}, {"piece1", 3, piece_shot, piece_set}, {"bower1", 2, bower_shot, bower_set}};
#define NSCENES ((int)(sizeof SCENES / sizeof SCENES[0]))
