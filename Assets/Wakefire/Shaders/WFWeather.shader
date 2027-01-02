// The weather, worked out at the game's own size, one pixel of the picture at a time, over the finished picture of the world:
// what the wet ground gives back of whatever stands behind it, rain in three depths leaning with the wind, the drops bursting on
// stone and running off roofs, snow in four depths, powder snaking along the ground in a gust, the lightning, and on a clear night
// the shadows of the clouds. All of it is lit by the light it is in: rain beside a torch is gold.
//
// Out of it comes one picture (colour already multiplied by how much of it there is, and that much in alpha), which the composite
// lays over the lit world. The world's own alpha says what each pixel is (see WFSprite.shader).
Shader "Hidden/Wakefire/Weather"
{
    Properties { _MainTex ("World", 2D) = "black" {} _LightTex ("Light", 2D) = "white" {} _Strength ("Night strength", Float) = 1 }
    SubShader
    {
        Cull Off ZWrite Off ZTest Always Blend Off
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.5
            #include "UnityCG.cginc"
            #include "WF2D.hlsl"

            sampler2D _MainTex, _LightTex;
            float4 _MainTex_TexelSize;
            float _Strength;
            float4 _WF_RTWorld;          // the middle of the picture (world) and its size (world)
            float4 _WF_Ambient;
            float4 _WF_Lights[12];
            float4 _WF_LightColors[12];
            float _WF_LightCount;
            float4 _WF_Fog;              // x = how much fog there is
            float4 _WF_Air;              // x = how much the clouds shade the ground, y = how much a sheet of water gives back, z = a polished floor

            struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; };
            V vert(appdata_img i) { V o; o.pos = UnityObjectToClipPos(i.vertex); o.uv = i.texcoord; return o; }

            float4 World(float2 uv) { return tex2Dlod(_MainTex, float4(uv, 0, 0)); }
            float3 Light(float2 uv) { return lerp(float3(1, 1, 1), tex2Dlod(_LightTex, float4(uv, 0, 0)).rgb, _Strength); }

            // One depth of rain. `at` = the pixel, leaned; the head of a drop is its brightest pixel and the tail thins out upwards.
            float Drops(float2 at, float t, float speed, float len, float gap, float dens, float seed)
            {
                float h = WF_Hash(at.x * 1.37 + seed);
                float y = at.y + floor(t * speed * (0.86 + 0.28 * h)) + floor(h * 977.0);
                float n = floor(y / gap), ph = y - n * gap;
                float on = step(WF_Hash2(float2(at.x + seed * 3.0, fmod(n, 509.0))), dens);
                return on * step(ph, len - 0.5) * (1.0 - ph / len);
            }

            // One depth of snow: at most a flake to a cell. Its size is 1 (a speck), 2, 3 (a round one) or more (one right in front of
            // the eye, soft and out of focus).
            float Flakes(float2 at, float t, float cell, float fall, float sway, float size, float dens, float seed)
            {
                at = floor(at + 0.5);                 // (whole pixels, however far the wind has carried it)
                float yy = at.y + floor(t * fall);
                float row = floor(yy / cell);
                float xx = at.x + floor(sin(t * (0.55 + 0.5 * WF_Hash(row + seed)) + row * 1.9 + seed) * sway + 0.5);
                float2 c = floor(float2(xx, yy) / cell), l = float2(xx, yy) - c * cell;
                c.y = fmod(c.y, 509.0);
                float2 f = floor(float2(WF_Hash2(c + seed), WF_Hash2(c * 1.7 + seed + 9.0)) * (cell - size));
                float on = step(WF_Hash2(c * 2.3 + seed), dens);
                float2 d = l - f - (size - 1.0) * 0.5;
                if (size < 1.5) return on * step(max(abs(d.x), abs(d.y)), 0.25);
                float r = length(d) / (size * 0.5);
                if (size > 4.0) return on * (r < 0.45 ? 0.70 : r < 0.85 ? 0.42 : r < 1.15 ? 0.16 : 0.0);
                // (a round flake and not a star: its corners are only a little thinner than its sides)
                return on * (size < 2.5 ? step(max(abs(d.x), abs(d.y)), 0.6) * (d.x + d.y > 0.6 ? 0.55 : 1.0) : r < 0.5 ? 1.0 : r < 0.75 ? 0.92 : r < 1.0 ? 0.60 : 0.0);
            }

            void Over(inout float3 C, inout float A, float3 c, float a) { C = C * (1.0 - a) + c * a; A = A * (1.0 - a) + a; }

            float4 frag(V i) : SV_Target
            {
                float2 rt = _MainTex_TexelSize.zw, tx = _MainTex_TexelSize.xy;
                float2 ip = floor(i.uv * rt), uv = (ip + 0.5) * tx;
                float2 wp = _WF_RTWorld.xy + (uv - 0.5) * _WF_RTWorld.zw;
                float dream = WF_DreamAt(wp), awake = 1.0 - dream;
                if (awake < 0.5) return float4(0, 0, 0, 0);
                float2 px = floor(wp * 16.0), eye = floor(_WF_RTWorld.xy * 16.0);
                float t = fmod(_Time.y, 1800.0);
                float4 m = World(uv);
                float3 l = Light(uv);
                float open = _WF_Sky.w, rain = _WF_Sky.x * open, snow = _WF_Sky.y * open, day = _WF_Sky.z * open, flash = _WF_Storm.x * open, wind = _WF_Storm.y;
                float bayer = WF_Bayer(ip);
                float3 C = 0; float A = 0;
                bool stands = WF_StandsUp(m.a), figure = WF_IsFigure(m.a), ground = !stands;

                // ---- what the ground gives back
                if (ground && m.a < 0.985)
                {
                    float back = 1.0 - m.a;
                    bool sea = abs(back - 0.5) < 0.04, pool = back > 0.7, floors = abs(back - 0.4) < 0.03;
                    // it is never quite still: the sea least of all, and a wet stone has a face of its own
                    float shiver = sea ? floor(sin(px.y * 0.62 + t * 1.5 + sin(px.x * 0.06 + t * 0.4) * 2.0) * 1.5 + 0.5)
                                 : pool ? floor(sin(px.y * 0.9 + t * 3.1) * (0.35 + abs(wind) * 0.9) + 0.5)
                                 : floors ? 0.0
                                        : floor((WF_Hash2(floor(px / float2(3.0, 1.0))) - 0.5) * 3.0 + 0.5);
                    float ring = rain > 0.01 && (sea || pool) ? WF_Rings(px, t, sea ? 27.0 : 15.0) * rain * (sea ? 0.45 : 0.75) : 0.0;
                    // what stands behind it: straight up the picture to the foot of it, and as far again up the thing itself
                    float3 seen = 0; float have = 0;
                    int far = sea ? 40 : pool ? 46 : floors ? 34 : 22;
                    for (int k = 1; k <= 46; k++)
                    {
                        if (k > far) break;
                        float2 a = uv + float2(shiver, k) * tx;
                        if (a.y > 1.0) break;
                        if (WF_StandsUp(World(a).a))
                        {
                            float2 b = uv + float2(shiver, 2.0 * k) * tx;
                            float4 w = World(b);
                            if (b.y < 1.0 && WF_StandsUp(w.a)) { seen = w.rgb * Light(b); have = saturate((far - k) / 9.0); }
                            break;
                        }
                    }
                    // the sky in it, and under every fire a long broken road of light
                    float3 sky = lerp(float3(0.009, 0.015, 0.038), float3(0.30, 0.38, 0.50), day) + flash * float3(0.30, 0.36, 0.52);
                    float3 road = 0;
                    for (int j = 0; j < 12; j++)
                    {
                        if (j >= _WF_LightCount) break;
                        float4 L = _WF_Lights[j];
                        float down = (L.y - L.w) - wp.y;                         // how far in front of the foot of it
                        if (down < -0.1 || down > L.z * 1.7) continue;
                        float wide = (sea ? 0.30 : pool ? 0.22 : floors ? 0.34 : 0.26) + down * (sea ? 0.17 : floors ? 0.15 : 0.11);
                        float dx = (wp.x + shiver / 16.0 - L.x) / wide;
                        float f = exp(-dx * dx) * saturate(1.0 - down / (L.z * 1.7)) * saturate(down * 3.0 + 0.4);
                        road += _WF_LightColors[j].rgb * f;
                    }
                    if (sea)
                    {
                        // broken into dashes by the swell
                        float dash = smoothstep(0.42, 0.62, WF_Noise(float2(px.x / 9.0 + t * 0.35, px.y / 2.1 + t * 0.8)));
                        float give = _WF_Air.y * (1.0 - snow);
                        Over(C, A, seen * float3(0.62, 0.74, 0.94), have * 0.52 * lerp(0.35, 1.0, dash) * give);
                        C += road * dash * float3(0.62, 0.46, 0.34) * give;
                        C += ring * (float3(0.10, 0.14, 0.20) + l * 0.10);
                    }
                    else if (pool)
                    {
                        // water: blue, by night too, in two tones that lie in lines along it; the bank behind it dark, the brim in front of it bright.
                        // (Black, with nothing but the night in it, it could be taken for a hole, or for something that lives there.)
                        float above = World(uv + float2(0, 1) * tx).a, under = World(uv - float2(0, 1) * tx).a;
                        float bank = above > 0.35 ? 1.0 : 0.0, brim = under > 0.35 ? 1.0 : 0.0;
                        float near = World(uv - float2(0, 2) * tx).a > 0.35 ? 1.0 : 0.0;
                        float lie = step(0.60, WF_Noise(float2(px.x / 11.0 + shiver * 0.12 + t * 0.14, px.y / 1.8 + 11.0)));
                        float glint = lie * step(0.80, WF_Noise(float2(px.x / 5.0 - t * 0.5, px.y / 1.5 + 41.0)));
                        float much = 0.60 + 0.34 * saturate(dot(l, float3(0.333, 0.333, 0.333)));
                        float3 water = lerp(lerp(float3(0.034, 0.084, 0.245), float3(0.066, 0.150, 0.370), max(lie, near)), lerp(float3(0.22, 0.37, 0.58), float3(0.34, 0.52, 0.74), max(lie, near)), day) * much;
                        water += glint * float3(0.16, 0.24, 0.32) * much + flash * float3(0.30, 0.36, 0.52);
                        float3 c = lerp(water, seen * float3(0.62, 0.78, 1.04) + water * 0.35, have * 0.62);
                        c += road * 0.30 * (0.35 + 0.65 * lie) * (1.0 - have * 0.6);
                        c += ring * (float3(0.13, 0.19, 0.28) + l * 0.12);
                        c = lerp(c, c * 0.34, bank);
                        c = lerp(c, float3(0.30, 0.44, 0.64) * much + road * 0.4, brim * (1.0 - bank));
                        Over(C, A, c, 0.96);
                    }
                    else if (floors)
                    {
                        // it is stone, however long somebody rubbed it: what stands on it goes down into it a little way and is lost
                        float k = _WF_Air.z;
                        Over(C, A, seen * float3(0.80, 0.86, 1.0), have * have * 0.40 * k);
                        C += road * 0.20 * k * (0.75 + 0.5 * WF_Noise(px / float2(5.0, 2.0)));
                    }
                    else
                    {
                        float wet = saturate(back / 0.34);
                        Over(C, A, seen * 0.85, have * 0.34 * wet);
                        C += road * wet * wet * 0.42 * (0.55 + 0.9 * WF_Hash2(floor(px / float2(2.0, 1.0)))) + flash * wet * float3(0.10, 0.12, 0.18);
                    }
                }

                // ---- clouds going over the moon: long soft shadows crossing the ground, and nothing of them where a fire is
                if (_WF_Air.x > 0.01)
                {
                    float2 c = px + float2(-t * 5.5 - _WF_Storm.w * 0.25, t * 1.3);
                    float n = WF_Noise(c / float2(190.0, 118.0)) * 0.66 + WF_Noise(c / float2(71.0, 47.0) + 31.0) * 0.34;
                    float s = floor(smoothstep(0.49, 0.60, n) * 3.0 + bayer) / 3.0;                // (a cloud has an edge)
                    float moon = saturate(dot(_WF_Ambient.rgb, float3(0.33, 0.34, 0.33)) / max(dot(l, float3(0.33, 0.34, 0.33)), 0.01));
                    Over(C, A, C * 0.0, s * 0.30 * _WF_Air.x * moon * moon);
                }

                float3 own = _WF_Ambient.rgb, fire = max(l - own, 0.0);

                // ---- in thick air every lamp has a ball of light round it: in fog most of all, in rain and falling snow a little
                float thick = saturate(max(_WF_Fog.x * open, max(rain * 0.62, snow * 0.40)));
                if (thick > 0.02)
                {
                    float3 ball = 0;
                    for (int g = 0; g < 12; g++)
                    {
                        if (g >= _WF_LightCount) break;
                        float4 L = _WF_Lights[g];
                        float b = saturate(1.0 - length(wp - L.xy) / (0.8 + L.z * 0.40));
                        b *= b * (0.80 + 0.32 * WF_Noise(px / float2(11.0, 6.0) + float2(t * 0.6 - _WF_Storm.w * 0.02, t * 0.25)));
                        ball += _WF_LightColors[g].rgb * floor(b * 7.0 + bayer) / 7.0;
                    }
                    // (it is in the air behind whoever stands in it, and not on him: a man keeps his own colours, Azar his red)
                    if (!figure) C += ball * thick * 0.34 * (1.0 - 0.7 * day);
                }

                // ---- where the clouds part the light comes down in shafts: the sun's by day, and at night, thinner, the moon's
                float clear_ = open * (1.0 - rain) * (1.0 - snow) * (1.0 - 0.8 * _WF_Fog.x);
                if (clear_ > 0.02)
                {
                    float lean = px.x + px.y * 0.58;
                    float r = WF_Noise(float2(lean / 43.0 - t * 0.050, 3.0 + t * 0.013)) * 0.62 + WF_Noise(float2(lean / 15.0 + t * 0.030, 9.0)) * 0.38;
                    float part = smoothstep(0.42, 0.62, WF_Noise(float2(px.x / 210.0 - t * 0.021, px.y / 260.0 + 17.0)));
                    float s = floor(smoothstep(0.56, 0.80, r) * part * 4.0 + bayer) / 4.0;
                    C += s * clear_ * lerp(float3(0.020, 0.028, 0.050), float3(0.120, 0.100, 0.058), day) * (stands ? 0.65 : 1.0);
                }

                // ---- rain
                if (rain > 0.01)
                {
                    float3 air = own * float3(0.34, 0.42, 0.56) + fire * float3(0.72, 0.66, 0.58) + flash * float3(0.55, 0.62, 0.80);
                    // drops land: on the stone in little crowns, on whatever stands up along the top of it, all day long
                    float beat = floor(t * 13.0);
                    if (ground)
                    {
                        float hard = saturate((1.0 - m.a) / 0.10), land = m.a > 0.984 && m.a < 0.996 ? 0.0 : 1.0;
                        float2 c = floor(px / float2(7.0, 6.0));
                        float h = WF_Hash2(c), b = t * (2.2 + h * 1.6) + h * 9.0, n = floor(b), f = floor((b - n) * 9.0);
                        float2 at = c * float2(7.0, 6.0) + floor(float2(WF_Hash2(c + n + 1.0), WF_Hash2(c + n + 5.0)) * float2(4.0, 4.0)) + float2(1.0, 0.0);
                        float2 d = px - at;
                        float hit = f == 0.0 ? step(abs(d.x) + abs(d.y), 0.5) : f == 1.0 ? step(abs(d.x), 0.5) * step(abs(d.y - 1.0), 0.5) + step(abs(abs(d.x) - 1.0), 0.1) * step(abs(d.y), 0.5) * 0.7
                                  : f == 2.0 ? step(abs(abs(d.x) - 2.0), 0.1) * step(abs(d.y - 1.0), 0.5) * 0.8 : 0.0;
                        Over(C, A, air * 1.5, saturate(hit * land * step(h, 0.62) * (0.18 + 0.52 * hard) * rain));
                    }
                    else
                    {
                        float roof = step(0.5, fmod(floor(m.a * 255.0 + 0.5), 2.0));
                        float hit = roof * step(WF_Hash2(px + beat * float2(5.0, 3.0)), 0.010);
                        Over(C, A, air * 1.6, hit * 0.62 * rain);
                    }
                    float below = World(uv - float2(0, 1) * tx).a, two = World(uv - float2(0, 2) * tx).a;
                    float top = !stands ? (WF_StandsUp(below) ? 0.20 : WF_StandsUp(two) ? 0.07 : 0.0) : 0.0;
                    Over(C, A, air * 1.7, step(WF_Hash2(px + beat * float2(7.0, 11.0) + 3.0), top) * 0.66 * rain);
                    // it comes over in sheets
                    float sheet = WF_Noise(float2(px.x / 74.0 - t * (0.7 + wind * 1.6), t * 0.23 + 5.0)), sheet2 = WF_Noise(float2(px.x / 41.0 - t * (1.1 + wind * 2.2) + 60.0, t * 0.31));
                    float2 back = float2(floor((ip.y - rt.y * 0.5) * (0.10 + wind * 0.22)), 0.0), near = float2(floor((ip.y - rt.y * 0.5) * (0.13 + wind * 0.38)), 0.0);
                    float far0 = Drops(px + back + 37.0, t, 210.0, 5.0, 29.0, 0.20 + 0.34 * sheet, 5.0);
                    float mid0 = Drops(px + near + 211.0, t, 330.0, 9.0, 53.0, 0.08 + 0.26 * sheet2, 11.0);
                    float2 lens = float2(ip.x + floor(eye.x * 1.35), px.y);
                    float big0 = Drops(lens + floor(near * 1.15), t, 470.0, 15.0, 131.0, 0.03 + 0.13 * sheet, 23.0);
                    Over(C, A, air * 0.85, saturate(far0 * 1.2) * 0.30 * rain);
                    Over(C, A, air * 1.15, saturate(mid0 * 1.3) * 0.48 * rain);
                    Over(C, A, air * 1.45, saturate(big0 * 1.3) * 0.54 * rain);
                    // and the air between is never quite clear
                    float veil = smoothstep(0.46, 0.80, WF_Noise(float2(px.x / 88.0 - t * (0.5 + wind), px.y / 19.0 + t * 0.4)));
                    Over(C, A, air * 0.55, floor(veil * 3.0 + bayer) / 3.0 * 0.07 * rain);
                }

                // ---- snow
                if (snow > 0.01)
                {
                    float3 air = own * float3(0.86, 0.92, 1.0) + fire * float3(0.95, 0.80, 0.62);
                    float blown = _WF_Storm.w, g = saturate(abs(wind) * 1.25);
                    // a gust lifts the powder off the ground and takes it along in snakes
                    if (g > 0.05)
                    {
                        float2 c = float2(px.x - blown * 1.9 - px.y * 0.35 * sign(wind), px.y);
                        float n = WF_Noise(c / float2(58.0, 4.2)) * 0.66 + WF_Noise(c / float2(19.0, 2.6) + 21.0) * 0.34;
                        float s = smoothstep(0.64 - g * 0.05, 0.80 - g * 0.05, n) * g * (ground ? 1.0 : 0.0);
                        Over(C, A, air * 0.92, floor(s * 4.0 + bayer) / 4.0 * 0.34 * snow);
                    }
                    float curl = sin(px.y / 37.0 + t * 0.9) * 3.0 * (0.4 + g);
                    float dens = snow * (0.80 + 0.5 * g);
                    float s0 = Flakes(px + float2(-blown * 0.55 + curl, 0.0) + 91.0, t, 8.0, 11.0, 1.5, 1.0, 0.62 * dens, 3.0);
                    float s1 = Flakes(px + float2(-blown * 0.95 + curl * 1.4, 0.0) + 53.0, t, 13.0, 21.0, 2.5, 1.0, 0.72 * dens, 7.0);
                    float2 sc = float2(ip.x, ip.y);
                    float s2 = Flakes(sc + floor(eye * 1.12) + float2(-blown * 1.4 + curl * 1.6, 0.0), t, 27.0, 33.0, 3.5, 2.0, 0.66 * dens, 13.0);
                    float s3 = Flakes(sc + floor(eye * 1.3) + float2(-blown * 2.0 + curl * 2.0, 0.0), t, 49.0, 48.0, 5.0, 3.0, 0.62 * dens, 19.0);
                    float s4 = Flakes(sc + floor(eye * 1.8) + float2(-blown * 3.1, 0.0), t, 109.0, 78.0, 8.0, 5.0, 0.60 * dens, 29.0);
                    Over(C, A, air * 0.80, s0 * 0.42 * snow);
                    Over(C, A, air * 1.00, s1 * 0.74 * snow);
                    Over(C, A, air * 1.10, s2 * 0.90 * snow);
                    Over(C, A, air * 1.18, s3 * 0.96 * snow);
                    Over(C, A, air * 1.16, s4 * snow);
                }

                // ---- the bolt: a tree of segments grown fresh for every strike, living and flickering for half a second
                if (_WF_Strike.x > 0.02 && _WF_Strike.w > 0.5 && open > 0.5)
                {
                    float bl = _WF_Strike.x, best = 1e6, main = 1e6;
                    int n = (int)_WF_Strike.w;
                    for (int s = 0; s < 48; s++)
                    {
                        if (s >= n) break;
                        float4 sg = _WF_Bolt[s];
                        float2 a = sg.xy * rt, ab = sg.zw * rt - a;
                        float k = saturate(dot(ip + 0.5 - a, ab) / max(dot(ab, ab), 1e-4));
                        float d = length(ip + 0.5 - a - ab * k);
                        best = min(best, d);
                    }
                    float halo = saturate(1.0 - best / 9.0), core = step(best, bl > 0.55 ? 1.35 : 0.75);
                    halo = floor(halo * halo * 6.0 + bayer) / 6.0;
                    Over(C, A, float3(0.22, 0.32, 0.86), halo * bl * 0.80);
                    Over(C, A, best < 0.75 ? float3(1.0, 1.0, 1.0) : float3(0.70, 0.80, 1.0), core * saturate(bl * 1.5));
                }
                return float4(C, saturate(A));
            }
            ENDCG
        }
    }
}
