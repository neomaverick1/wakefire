// The scene maker: sets and figures built as solids, lit by lamps, seen through a lens, and painted with the game's own colours.
// A scene (scenes.c) says what is there, where the lamps are and where we are standing; stage.c draws it, one layer at a time.
#ifndef STAGE_H
#define STAGE_H
#include "../items/solids.h"
#define PI 3.14159265f

typedef struct { V at, col; float k, reach; int far; } Lamp;           // far: it is the moon (at = the way to it); reach: how far a fire's light gets
typedef struct Shot {
  V eye, look; float lens, tilt;                                       // lens: how many units of height the picture takes in, one unit away
  Lamp lamp[6]; int lamps; V dim_up, dim_dn;                           // the light there is from nowhere in particular, from above and from below
  V haze; float haze_k, haze_from, haze_low;                           // what the air is, how thick, from how far off; and how much of it lies on the ground
  int sky;                                                             // 1: what is behind everything is the night (stage.c: sky()); 0: nothing, and the layer is see-through there
  float far; int soft;                                                 // how far to look; and whether to work out shadows
  float ortho;                                                         // above 0: no lens, everything as big as it is near or far (for a picture that goes by behind a man walking): so many units of height
} Shot;
static _Thread_local float NOD, LOLL;                                  // how far his head has gone forward, and over to one side
extern _Thread_local int LAYER; extern _Thread_local float TT_; extern float WHEN;
#define TT TT_                                     // which layer of the picture, and when in it (0 to 1)

static inline V rotx(V p, float a) { float c = cosf(a), s = sinf(a); return v3(p.x, p.y * c - p.z * s, p.y * s + p.z * c); }
static inline V roty(V p, float a) { float c = cosf(a), s = sinf(a); return v3(p.x * c + p.z * s, p.y, -p.x * s + p.z * c); }
static inline V rotz(V p, float a) { float c = cosf(a), s = sinf(a); return v3(p.x * c - p.y * s, p.x * s + p.y * c, p.z); }
static inline V lerpv(V a, V b, float k) { return add(a, mul(sub(b, a), k)); }
static inline float fr(float x) { return x - floorf(x); }
static inline float h1(float x, float y) { float s = sinf(x * 12.9898f + y * 78.233f) * 43758.5453f; return s - floorf(s); }
static float vn(float x, float y) { float X = floorf(x), Y = floorf(y), u = x - X, w = y - Y; u = u * u * (3 - 2 * u); w = w * w * (3 - 2 * w);
  return (h1(X, Y) * (1 - u) + h1(X + 1, Y) * u) * (1 - w) + (h1(X, Y + 1) * (1 - u) + h1(X + 1, Y + 1) * u) * w; }
static float fbm(float x, float y) { return .5f * vn(x, y) + .27f * vn(x * 2.03f + 5, y * 2.03f + 3) + .15f * vn(x * 4.1f + 9, y * 4.1f + 1) + .08f * vn(x * 8.3f, y * 8.3f + 7); }
static inline float rep(float x, float c) { return x - c * floorf(x / c + .5f); }
static inline float idx(float x, float c) { return floorf(x / c + .5f); }
/// a wall of dressed stone, seen flat on at (u, w): what its joints do to the tone; bw by bh a block, every other course moved along by half
static float ashlar(float u, float w, float bw, float bh, float seed) { float r = floorf(w / bh), x = u / bw + (fmodf(fabsf(r), 2) > .5f ? .5f : 0) + .17f * h1(r, seed), a = fr(x) * bw, b = fr(w / bh) * bh, e = mn(mn(a, bw - a), mn(b, bh - b)); return (e < .045f * bh + .004f ? -.24f : 0) + .17f * (h1(floorf(x) + seed, r) - .5f); }
static inline float plane(V p, float y) { return p.y - y; }
/// only bother with what is in this ball when we are near it: returns 1 when it has been dealt with (it is too far off)
static inline int off(V p, V c, float r) { float d = len(sub(p, c)) - r; if (d > r * .35f + .08f) { put(d, NONE, 0); return 1; } return 0; }

// ---------------------------------------------------------------- the watchman, and people in general
typedef struct { V hip, chest, head, sL, eL, hL, sR, eR, hR, kL, fL, kR, fR; float yaw, face; } Pose;      // his left, his right; y up; about 1.8 from the ground to the top of him; which way he is turned, and his head
static void limb(V p, V a, V b, V c, float ra, float rb, float rc, int m) { put(cap(p, a, b, ra, rb), m, 0); put(cap(p, b, c, rb * .96f, rc), m, 0); }
static void helmet(V q, int crest) {      // on its own, looking along +z, the middle of the head at the origin
  float d = ell(q, v3(0, .035f, -.012f), v3(.112f, .135f, .138f)); d = mx(d, -(q.y + .045f - .10f * ss(.0f, .10f, -q.z) * 0 ) * (q.z > .03f ? 1 : .3f) - .0f);
  float face = mx(fabsf(q.x) - .062f, mx(q.y - .030f, -q.z)); put(mx(d, -face), BRONZE, 0);
  for (int s = -1; s <= 1; s += 2) put(ell(q, v3(s * .083f, -.052f, .055f), v3(.030f, .080f, .062f)), BRONZE, 0);
  put(mx(fabsf(ell(q, v3(0, .035f, -.012f), v3(.119f, .142f, .145f))) - .006f, fabsf(q.y - .045f) - .016f), GOLD, 0);
  put(box(q, v3(0, -.005f, .132f), v3(.012f, .050f, .014f), .006f), BRONZE, .05f);
  if (crest) { float r = h2(q.y - .02f, q.z + .02f), a = atan2f(q.z + .02f, q.y - .02f); put(mx(mx(r - .275f - .016f * sinf(a * 26), .135f - r), mx(fabsf(q.x) - .022f - .010f * sinf(a * 30 + 1), fabsf(a + .42f) - 1.35f)) * .75f, crest, .10f * sinf(a * 34) + .15f * ss(.16f, .28f, r)); }
}
// what he wears, as the game has it: a breastplate of stiffened linen with a strap across it, a kilt of linen strips hemmed in gold, bronze on his
// shoulders, arms and shins; and in the dark of the helm two eyes, while he is awake
typedef struct { int tunic, crest, cape, eyes; } Wears;
#define AZAR {LINEN, RED, RED, 1}
static _Thread_local Wears WEARS = AZAR;
static void watchman(V p, const Pose *b, float wind) {
  if (off(p, v3(b->hip.x, b->hip.y + .05f, b->hip.z), 1.55f)) return;
  V up = nrm(sub(b->chest, b->hip)), sway = v3(-sinf(b->yaw), 0, -cosf(b->yaw));      // (sway: behind him)
  for (int s = 0; s < 2; s++) {
    V k = s ? b->kR : b->kL, f = s ? b->fR : b->fL, h = add(b->hip, roty(v3((s ? -1 : 1) * .095f, -.02f, 0), b->yaw));
    limb(p, h, k, f, .088f, .062f, .042f, CLAY); put(cap(p, lerpv(k, f, .10f), lerpv(k, f, .82f), .070f, .050f), BRONZE, 0); put(cap(p, add(f, v3(0, -.02f, 0)), add(f, add(v3(0, -.03f, 0), mul(sway, -.15f))), .048f, .038f), WOOD, 0);
  }
  V q = roty(sub(p, b->hip), -b->yaw); float hg = q.y, a = atan2f(q.z, q.x), r = h2(q.x, q.z * 1.18f);
  float w = .150f + .130f * ss(.06f, -.42f, hg) + .012f * sinf(a * 15) * ss(.05f, -.2f, hg);
  put(mx(r - w, fabsf(hg + .18f) - .23f) * .72f, WEARS.tunic, .05f * sinf(a * 15) - (((int)floorf(a * 16 / (2 * PI) + 8.5f)) & 1 ? .15f : 0)); put(mx(r - w - .008f, fabsf(hg + .372f) - .026f) * .72f, GOLD, 0);
  // the breastplate, the strap from his right shoulder to his left hip and the disc on it, and a belt with a buckle
  V c = roty(sub(p, b->chest), -b->yaw); float ch = smin(ell(c, v3(0, .02f, 0), v3(.212f, .195f, .150f)), ell(q, v3(0, .13f, 0), v3(.165f, .20f, .125f)), .17f);
  ch = smin(ch, sph(v3(fabsf(c.x), c.y, c.z), v3(.085f, .035f, .086f), .078f), .08f); put(ch, WEARS.tunic, .02f + .05f * sinf(c.x * 40 + 2.5f * sinf(c.y * 8)) - .10f * ss(-.05f, -.26f, c.y));
  put(mx(ch - .013f, fabsf((c.x + .17f) * -.779f - (c.y - .16f) * .627f) - .030f) * .9f, WOOD, .10f); put(ell(c, v3(-.022f, -.022f, .172f), v3(.058f, .058f, .024f)), BRONZE, .05f);
  put(mx(fabsf(hg - .03f) - .034f, r - .184f) * .8f, WOOD, .06f); put(ell(q, v3(0, .03f, .160f), v3(.046f, .046f, .026f)), BRONZE, .05f);
  for (int s = 0; s < 2; s++) {
    V S = s ? b->sR : b->sL, E = s ? b->eR : b->eL, H = s ? b->hR : b->hL; limb(p, S, E, H, .070f, .052f, .038f, CLAY);
    put(cap(p, lerpv(E, H, .30f), lerpv(E, H, .86f), .058f, .047f), BRONZE, 0); put(sph(p, H, .050f), CLAY, 0);
    put(ell(p, add(S, v3(0, .012f, 0)), v3(.108f, .088f, .104f)), BRONZE, .04f);
  }
  put(cap(p, add(b->chest, mul(up, .14f)), b->head, .060f, .058f), CLAY, 0);
  V h = rotz(rotx(roty(sub(p, b->head), -b->face), -NOD), LOLL); put(ell(h, v3(0, 0, .012f), v3(.086f, .115f, .096f)), DARK, -.05f); if (WEARS.eyes) for (int s = -1; s <= 1; s += 2) put(ell(h, v3(s * .035f, .003f, .101f), v3(.019f, .0115f, .012f)), GLOW, .95f); helmet(h, WEARS.crest);
  // the cape, from his shoulders, and the wind in it
  float dn = b->chest.y + .15f - p.y, spread = .19f + .10f * ss(0, .9f, dn); V k = roty(sub(p, v3(b->chest.x, 0, b->chest.z)), -b->yaw);
  float back = -.135f - .10f * ss(0, .35f, dn) - wind * .42f * dn * dn - .030f * sinf(k.x * 34 + dn * 3 + wind * 5) * ss(.05f, .6f, dn) - .06f * wind * sinf(dn * 9 + k.x * 6);
  float sheet = mx(fabsf(k.z - back) - .013f, mx(fabsf(k.x - wind * .10f * dn) - spread, mx(-dn, dn - 1.10f - .03f * sinf(k.x * 25)))); put(sheet * .55f, WEARS.cape, .10f * cosf(k.x * 34 + dn * 3 + wind * 5) * ss(.05f, .6f, dn) - .05f);
  for (int s = -1; s <= 1; s += 2) put(sph(c, v3(s * .135f, .135f, .085f), .034f), GOLD, 0);
}
static Pose standing(V at, float yaw) {
  Pose b; memset(&b, 0, sizeof b); b.yaw = yaw; b.face = yaw;
#define L_(x, y, z) add(at, roty(v3(x, y, z), yaw))
  b.hip = L_(0, .93f, 0); b.chest = L_(0, 1.27f, .01f); b.head = L_(0, 1.60f, .03f);
  b.sL = L_(.215f, 1.40f, 0); b.eL = L_(.30f, 1.12f, -.03f); b.hL = L_(.27f, .87f, .08f); b.sR = L_(-.215f, 1.40f, 0); b.eR = L_(-.30f, 1.12f, -.03f); b.hR = L_(-.27f, .87f, .08f);
  b.kL = L_(.12f, .50f, .04f); b.fL = L_(.13f, .07f, 0); b.kR = L_(-.12f, .50f, .04f); b.fR = L_(-.13f, .07f, 0);
  return b;
}
#endif
