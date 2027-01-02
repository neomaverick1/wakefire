// Shared 2D helpers: ordered dither, the waking/dream ring, the dream palette.
#ifndef WF_2D_INCLUDED
#define WF_2D_INCLUDED

float4 _WF_Flip;       // xy = ring centre (world), w = ring radius
float4 _WF_FlipState;  // x = 1 if inside the ring is the dream, y = ring glow, z = dream amount, w = time

float WF_Bayer(float2 pixel)
{
    uint2 p = uint2(pixel) & 3u;
    const float m[16] = { 0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5 };
    return (m[p.y * 4u + p.x] + 0.5) / 16.0;
}

float WF_DreamAt(float2 world)
{
    float inside = step(distance(world, _WF_Flip.xy), _WF_Flip.w);
    return lerp(1.0 - inside, inside, _WF_FlipState.x);
}

// The ring is a crisp gold line two pixels wide with a dithered fringe, not a soft glow.
float WF_RingAt(float2 world)
{
    float edge = abs(distance(world, _WF_Flip.xy) - _WF_Flip.w);
    float core = step(edge, 0.07);
    float fringe = step(edge, 0.19) * step(0.5, frac((floor(world.x * 16) + floor(world.y * 16)) * 0.5));
    // two echoes run after it, each fainter than the last
    float behind = _WF_Flip.w - distance(world, _WF_Flip.xy), net = step(0.5, frac((floor(world.x * 16) + floor(world.y * 16)) * 0.5));
    float after = max(step(abs(behind - 1.15), 0.05) * 0.55, step(abs(behind - 2.05), 0.05) * net * 0.45);
    return max(max(core, fringe * 0.6), after) * _WF_FlipState.y;
}

float WF_Luma(float3 c) { return dot(c, float3(0.299, 0.587, 0.114)); }

// What a pixel of the picture says of itself in its alpha (WFSprite writes it). Below 0.10 it stands up, and says how high over its own foot it is: thirds of
// a tile, doubled, and one more for a top. Somebody drawn from the model stage says the same thing 26 higher (26 to 45: under the puddle's 0.18, which is
// 46), so that the air and the glow can tell a man from a wall and leave his colours alone. What burns on him (a lamp, a flame) says it the plain way.
bool WF_IsFigure(float note) { return note > 0.1005 && note < 0.1785; }
bool WF_StandsUp(float note) { return note < 0.10 || WF_IsFigure(note); }
float WF_NoteCode(float note) { float c = floor(note * 255.0 + 0.5); return c >= 26.0 ? c - 26.0 : c; }

// ---- the sky: x = rain, y = snow and the cold, z = day (each 0..1), w = 1 where there is sky over the picture
float4 _WF_Sky;
// ---- the storm: x = lightning flash (0..1 this frame), y = wind (−1..1, sideways), z = how long it has rained (0..1, puddles), w = how far the wind has blown so far (pixels)
float4 _WF_Storm;
// which way standing things throw their shadow (the moon's, or the lightning's for a frame)
float4 _WF_Cast;
// the bolt: segments (x0,y0,x1,y1) in picture fractions, and _WF_Strike = (blaze 0..1, side across the picture, distance, segment count)
float4 _WF_Bolt[48];
float4 _WF_Strike;

float WF_Hash(float n) { return frac(sin(n * 12.9898) * 43758.5453); }
float WF_Hash2(float2 p) { return frac(sin(dot(p, float2(12.9898, 78.233))) * 43758.5453); }

// smooth value noise
float WF_Noise(float2 p)
{
    float2 c = floor(p), f = p - c;
    f = f * f * (3.0 - 2.0 * f);
    return lerp(lerp(WF_Hash2(c), WF_Hash2(c + float2(1, 0)), f.x), lerp(WF_Hash2(c + float2(0, 1)), WF_Hash2(c + float2(1, 1)), f.x), f.y);
}

// The seven colours of snow by night, from the blue foot of a drift to a grain that has the moon in it
// (the same seven the ground under it is painted with: Art/pixel/weather.py).
float3 WF_Snow(float tone)
{
    const float3 r[7] = { float3(0.0284, 0.0452, 0.1221),
                          float3(0.0630, 0.1022, 0.2384),
                          float3(0.1356, 0.2016, 0.3813),
                          float3(0.2582, 0.3419, 0.5395),
                          float3(0.4342, 0.5271, 0.7157),
                          float3(0.6584, 0.7454, 0.8796),
                          float3(0.9131, 0.9473, 1.0000) };
    return r[(int)clamp(floor(tone + 0.5), 0.0, 6.0)];
}

// The swell, in whole pixels: long low crests that wander, meet and part. 1 on a crest, -1 in the trough under it.
float WF_Swell(float2 px, float t)
{
    float2 q = px + float2(sin(px.y * 0.11 + t * 0.5) * 2.0, 0.0);
    float a = WF_Noise(float2(q.x / 27.0 + t * 0.11, q.y / 6.5 + t * 0.21)), b = WF_Noise(float2(q.x / 33.0 - t * 0.09 + 40.0, q.y / 8.0 + t * 0.13 + 9.0));
    float d = a - b;
    float gate = WF_Noise(px / float2(61.0, 24.0) + float2(t * 0.05, 3.0));
    return step(abs(d), 0.030) * step(0.40, gate) - step(abs(d + 0.075), 0.026) * step(0.34, gate);
}

// Rain on a flat surface: a ring to a cell, opening and fading, seen aslant like the ground it is on.
float WF_Rings(float2 px, float t, float cell)
{
    float2 c = floor(px / float2(cell, cell * 0.62));
    float h = WF_Hash2(c), beat = t * (0.9 + h * 0.7) + h * 7.0, n = floor(beat), ph = beat - n;
    float2 at = floor((c + 0.25 + 0.5 * float2(WF_Hash2(c + 3.1 + n), WF_Hash2(c + 7.7 + n))) * float2(cell, cell * 0.62));
    float2 d = px - at; d.y *= 1.9;
    float r = length(d), want = 0.6 + ph * cell * 0.52;
    // (not every cell has one, and it is brightest where it faces the light and gone where it does not)
    return step(abs(r - want), 0.55) * step(ph, 0.72) * (1.0 - ph) * step(WF_Hash2(c + n * 1.3 + 2.0), 0.42) * (d.y > 0.0 ? 0.45 : 1.0);
}

// The dream keeps every shape and repaints it: violet shadows, magenta and teal middles, gold
// lights. Worked out in display (sRGB) space so the gradient keeps its depth in a linear project.
float3 WF_ToGamma(float3 c) { return pow(max(c, 0), 1.0 / 2.2); }
float3 WF_ToLinear(float3 c) { return pow(max(c, 0), 2.2); }

float3 WF_DreamPalette(float3 c)
{
    float3 g = WF_ToGamma(c);
    float l = saturate(dot(g, float3(0.299, 0.587, 0.114)) * 1.08);
    float3 s0 = float3(0.09, 0.04, 0.20);
    float3 s1 = float3(0.33, 0.12, 0.50);
    float3 s2 = float3(0.12, 0.56, 0.64);
    float3 s3 = float3(1.00, 0.88, 0.52);
    float3 grad = l < 0.30 ? lerp(s0, s1, l / 0.30) : (l < 0.62 ? lerp(s1, s2, (l - 0.30) / 0.32) : lerp(s2, s3, (l - 0.62) / 0.38));
    // stone, earth and leaves take the dream's colours; strongly coloured things (fire, cloth,
    // gold, faces) keep more of their own so people and props stay recognisable
    float mx = max(g.r, max(g.g, g.b)), mn = min(g.r, min(g.g, g.b));
    float sat = mx > 0.001 ? (mx - mn) / mx : 0;
    float keep = lerp(0.22, 0.78, saturate(sat * 1.6 - 0.25));
    float3 own = g * float3(0.9, 0.95, 1.1);
    return WF_ToLinear(lerp(grad, own, keep));
}
#endif
