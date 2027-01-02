// Every sprite and the ground: crisp alpha-tested pixels, hit flash, dissolve, and the
// waking/dream flip (the dream repaints colours inside/outside the travelling ring; dream-only
// and waking-only things appear and vanish as the ring passes).
Shader "Wakefire/Sprite"
{
    Properties
    {
        [PerRendererData] _MainTex ("Sprite", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)
        _Layer ("World layer (0 both, 1 waking, 2 dream)", Float) = 0
        _Flash ("Flash", Float) = 0
        _FlashColor ("Flash colour", Color) = (1,1,1,1)
        _Dissolve ("Dissolve", Float) = 0
        _DreamGlow ("Dream glow", Float) = 0
        _DreamKeep ("Keep own colours in the dream", Float) = 0
        _Model ("Drawn from the model stage", Float) = 0
        _Cell ("Square of the model stage (uv origin, uv size)", Vector) = (0,0,0,0)
        _Face ("The face drawn on a figure's head: the pixel of the stage between his eyes, whose it is, which cell of it (Faces.cs)", Vector) = (0,0,0,0)
        _FaceDeep ("How far away his face is: what is in front of it is not drawn over", Float) = 0
        _Sway ("Sway in the wind (trees, bushes)", Float) = 0
        _Hole ("Going in at a doorway: what can be seen through it (world: x from, x to, its foot, its lintel)", Vector) = (0,0,0,0)
        _Cut ("Nothing of it shows under or over these (world, y): a grille on its way into the floor", Vector) = (0,0,0,0)
        _HoleDark ("The light in there (rgb), and how far in he is (a)", Vector) = (0,0,0,0)
        _Peek ("Thins where the walker is behind it (a ship hanging over the bed of the sea)", Float) = 0
        _Stone ("Turned to stone (0 = flesh)", Float) = 0
        _Person ("A drawn picture that is somebody (the three peoples)", Float) = 0
        _Ghost ("One of the dead: how much of its colour has gone cold (0 = alive)", Float) = 0
        _GhostFade ("A ghost thins to nothing between these heights of its picture", Vector) = (0.285, 0.40, 0, 0)
        _GhostGain ("How brightly a ghost holds what light it had", Float) = 1.1
        _GhostGold ("Gold on a ghost is still gold (0 = it has gone cold with the rest)", Float) = 0
        _GhostRim ("A cold light along a ghost's outline", Float) = 0
        [PerRendererData] _NormalTex ("Normals (rgb) and height (a)", 2D) = "bump" {}
        _HasNormal ("Has a normal map", Float) = 0
        _Ground ("The ground of a map (0 = something that stands on it)", Float) = 0
        [PerRendererData] _SnowTex ("The same ground under the snow (a = how soon it goes white)", 2D) = "white" {}
        [PerRendererData] _SnowNormal ("Its shape", 2D) = "bump" {}
        [PerRendererData] _WetTex ("The same ground in the rain: when a puddle takes it, how it shines, how hard it is", 2D) = "black" {}
        [PerRendererData] _BladeTex ("What stands up on it, lifted off it: tufts and flowers (a = which plant, and how far up)", 2D) = "black" {}
        _Blades ("Is there any of that", Float) = 0
        _Laid ("Which of those are there (1 = snow, 2 = rain, 3 = both)", Float) = 0
        _Leafy ("Leaves: snow lies on them in clumps, and drops patter in them", Float) = 0
        _Settled ("How much snow has settled on a figure", Float) = 0
        _Printed ("Drawn on a page of the menus and not in the world (its alpha is how solid it is, not a note for the weather)", Float) = 0
        _Void ("There is nothing there: the dark round a room, and in the dream the sky", Float) = 0
        _Lies ("Lies flat on the floor (a button): the floor has nothing of it to give back", Float) = 0
        _Burns ("There is a flame in it, that no weather touches (1 = a warm one, 2 = one of the cold ones of the dead)", Float) = 0
    }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "IgnoreProjector"="True" "PreviewType"="Plane" }
        Cull Off ZWrite Off ZTest Always
        // (nothing here is see-through: every pixel is there or cut away. What goes into the picture's alpha is a note for the
        // weather, WFWeather.shader: 1 = dry ground, a little less = ground that gives back so much of what stands behind it,
        // next to nothing = something that stands up; its top, where a drop can land, a hair more)
        Blend One Zero

        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "WF2D.hlsl"
            #include "WFShadow.hlsl"

            TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
            CBUFFER_START(UnityPerMaterial)
                float4 _MainTex_ST;
                float4 _Color;
                float _Layer;
                float _Flash;
                float4 _FlashColor;
                float _Dissolve;
                float _DreamGlow;
                float _DreamKeep;
                float _Model;
                float4 _Cell;
                float4 _Face;
                float _FaceDeep;
                float _Sway;
                float4 _Hole;
                float4 _HoleDark;
                float4 _Cut;
                float _HasNormal;
                float _Stone;
                float _Person;
                float _Peek;
                float _Ghost;
                float4 _GhostFade;
                float _GhostGain;
                float _GhostGold;
                float _GhostRim;
                float _Ground;
                float _Laid;
                float _Leafy;
                float _Settled;
                float _Burns;
                float _Blades, _Printed, _Lies, _Void;
            CBUFFER_END
            float4 _MainTex_TexelSize;
            TEXTURE2D(_SnowTex);
            TEXTURE2D(_SnowNormal);
            TEXTURE2D(_WetTex);
            TEXTURE2D(_BladeTex);
            float4 _WF_Walk;       // where his feet are (xy), and whether they are on the ground (z)
            float4 _WF_Hearths[4];      // fires that burn low enough to keep the snow off: xy = where, z = how far (World/Weathering.cs)
            float4 _WF_Peek;       // xy = the walker's middle (world), z = how wide a window he gets, w = 1 while there is one
            TEXTURE2D(_NormalTex);
            float4 _WF_Ambient;
            // the fires nearest the camera: xy = where, z = how far the light reaches, w = strength
            float4 _WF_Lights[12];
            float4 _WF_LightColors[12];
            float _WF_LightCount;

            // The light layer treats the world as flat ground: a fire brightens everything inside its
            // rings alike. This puts that right for one pixel whose true shape is known: a wall
            // turned to the fire takes more of it, a wall turned away or a roof above it takes none.
            // Returned as the factor to multiply the pixel by before the light layer does its part (and `fire`: how much of the light here is
            // the fires', colour by colour).
            // (and if it stands up, whether anything is between it and the fire: the floor asks that of the light layer itself)
            float3 FireShape(float3 n, float h, float2 world, float2 pix, float stands, float dream, out float3 fire)
            {
                float dot4 = WF_Bayer(pix), bay = (dot4 - 0.5) * 0.5;
                float3 assumed = _WF_Ambient.rgb, shaped = _WF_Ambient.rgb;
                float3 P = float3(world.x, world.y - h, h);
                for (int k = 0; k < 12; k++)
                {
                    if (k >= _WF_LightCount) break;
                    float4 L = _WF_Lights[k];
                    float f = saturate(1.0 - length(world - L.xy) / L.z);
                    f = f * f * (3.0 - 2.0 * f);
                    float q = max(floor(f * 5.0 + 0.5 + bay), 0.0) / 5.0;
                    float3 b = _WF_LightColors[k].rgb * q;
                    float3 at = float3(L.x, L.y - L.w, L.w);
                    float3 dir = normalize(at - P);
                    float flatZ = normalize(at - float3(world, 0.0)).z;
                    float g = min(saturate(dot(n, dir)) / max(flatZ, 0.05), 1.9);
                    float seen = 1.0;
                    if (_WF_Shadows * stands * q * g > 0.01) seen = WF_Seen(P, at, dream, dot4);
                    assumed += b;
                    shaped += b * g * seen;
                }
                fire = (assumed - _WF_Ambient.rgb) / assumed;
                return shaped / assumed;
            }

            // How much of the snow a low fire has eaten here (0..1), with a ragged edge to it.
            float Thawed(float2 world, float2 q)
            {
                float w = 0.0;
                for (int k = 0; k < 4; k++)
                {
                    float4 L = _WF_Hearths[k];
                    if (L.z < 0.01) continue;
                    float2 d = (world - L.xy) * float2(1.0, 1.25);
                    w = max(w, saturate((L.z * (0.80 + 0.40 * WF_Noise(q / 7.0)) - length(d)) * 3.0 + 0.5));
                }
                return w;
            }

            // A pixel of the flame itself, in something that burns: bright, and strongly coloured.
            bool Flame(float3 c)
            {
                float hi = max(c.r, max(c.g, c.b)), lo = min(c.r, min(c.g, c.b));
                return _Burns > 0.5 && hi > 0.45 && hi - lo > hi * 0.52 && (_Burns > 1.5 || c.r > c.b);
            }

            // Snow on one thing that stands up. It lies along the tops of it, hangs over their edge by a pixel or three and throws a
            // shadow under itself, lets down ice where a face is long enough, rounds off the outline of everything else, and sits in
            // clumps on leaves. `q` = pixels of the thing's own picture, `seed` = a number of its own.
            float3 SnowOn(float3 col, float2 uv, float3 nn, float hgt, float2 q, float seed, float amount, float bayer)
            {
                float d = (bayer - 0.5) * 0.5;
                float2 s = q + float2(seed * 3.0, seed * 7.0);
                float2 ty = float2(0.0, _MainTex_TexelSize.y);
                float3 o = col;
                bool done = false;                   // (one way out of each loop: what comes out is always something that was put in)
                // (nothing lies on a flame, nor on what has one over it: the bowl of a torch, the coals)
                if (_Burns > 0.5)
                    for (int f = 0; f < 8; f++)
                    {
                        float2 v = uv + ty * f;
                        if (v.y >= 1.0) break;
                        float4 a = SAMPLE_TEXTURE2D_LOD(_MainTex, sampler_PointClamp, v, 0);
                        if (a.a > 0.5 && Flame(a.rgb)) { done = true; break; }
                    }
                if (done) return o;
                float topHere = step(0.80, nn.z) * (1.0 - _Leafy);
                float thick = saturate(amount * 1.5 - 0.35);
                if (topHere > 0.5)
                {
                    float n1 = WF_Noise(s / float2(21.0, 12.0)), n2 = WF_Noise(s / float2(7.0, 5.0));
                    float have = 0.88 * n1 + 0.12 * n2;
                    if (have < lerp(1.02, 0.03, thick)) return col * lerp(float3(1, 1, 1), float3(0.66, 0.74, 0.92), amount);
                    float4 b = SAMPLE_TEXTURE2D_LOD(_NormalTex, sampler_PointClamp, uv - ty, 0);
                    float under = SAMPLE_TEXTURE2D_LOD(_MainTex, sampler_PointClamp, uv - ty, 0).a;
                    float edge = 1.0 - step(0.80, b.z * 2.0 - 1.0) * step(0.5, under);
                    float tone = 4.4 + (n1 - 0.5) * 2.6;
                    return WF_Snow(edge > 0.5 ? 5.2 : tone);
                }
                // how far up it is to a top, or to the open air
                float lump = WF_Noise(s / float2(5.5, 4.0));
                float cap = _Leafy > 0.5 ? 0.0 : 1.0 + floor(2.7 * WF_Noise(float2(s.x / 4.5, seed)));
                cap = floor(cap * thick + 0.5);
                float hang = step(0.80, WF_Hash(q.x * 1.7 + seed)) * step(0.9, hgt) * thick;
                float len = 3.0 + floor(6.0 * WF_Hash(q.x * 1.31 + seed + 5.0));
                for (int k = 1; k < 13; k++)
                {
                    float2 v = uv + ty * k;
                    float there = v.y < 1.0 ? step(0.5, SAMPLE_TEXTURE2D_LOD(_MainTex, sampler_PointClamp, v, 0).a) : 0.0;
                    float4 a = SAMPLE_TEXTURE2D_LOD(_NormalTex, sampler_PointClamp, v, 0);
                    float atop = there * step(0.80, a.z * 2.0 - 1.0) * _HasNormal * (1.0 - _Leafy);
                    if (there > 0.5 && atop < 0.5) { if (k > cap + 1 && hang < 0.5) break; continue; }
                    // (between leaves the open air is a gap no wider than a leaf: nothing lies on that)
                    if (k <= cap) { o = WF_Snow(k < 1.5 ? 5.0 : k >= cap - 0.5 ? 2.0 : 4.0); done = true; }
                    else if (atop > 0.5 && hang > 0.5 && k <= cap + len) { o = k >= cap + len - 1.0 ? float3(0.72, 0.89, 1.0) : float3(0.27, 0.45, 0.75); done = true; }
                    else if (k <= cap + 1.5 && cap > 0.5) { o = col * 0.34; done = true; }
                    break;
                }
                if (done) return o;
                if (_Leafy > 0.5)
                {
                    // (the line round it stays, all the way round)
                    float2 tx1 = float2(_MainTex_TexelSize.x, 0.0);
                    float round4 = min(min(SAMPLE_TEXTURE2D_LOD(_MainTex, sampler_PointClamp, uv + ty, 0).a, SAMPLE_TEXTURE2D_LOD(_MainTex, sampler_PointClamp, uv - ty, 0).a),
                                       min(SAMPLE_TEXTURE2D_LOD(_MainTex, sampler_PointClamp, uv + tx1, 0).a, SAMPLE_TEXTURE2D_LOD(_MainTex, sampler_PointClamp, uv - tx1, 0).a));
                    if (round4 < 0.5) return col * lerp(float3(1, 1, 1), float3(0.36, 0.49, 0.61), amount);
                    float up = (nn.y + nn.z) * 0.62;
                    if (thick > 0.02 && col.g > col.r * 1.03 && max(col.g, col.b) > 0.02)
                    {
                        if (up > lerp(0.92, 0.80, thick)) return WF_Snow(6.0);
                        if (up > lerp(0.88, 0.60, thick)) return WF_Snow(4.0);
                    }
                    return col * lerp(float3(1, 1, 1), float3(0.36, 0.49, 0.61), amount);
                }
                return col * lerp(float3(1, 1, 1), float3(0.80, 0.86, 0.96), amount);
            }

            // A figure keeps its own colours beside a fire: the flat wash of the light layer is turned
            // down on it (the model is lit from the fire's side instead, in its own shader).
            // (lamps: a bit for every fire that gets to where he stands)
            float3 FireOnFigure(float2 world, float2 pix, float lamps)
            {
                float bay = (WF_Bayer(pix) - 0.5) * 0.5;
                float3 sum = 0, have = 0;
                for (int k = 0; k < 12; k++)
                {
                    if (k >= _WF_LightCount) break;
                    float4 L = _WF_Lights[k];
                    float f = saturate(1.0 - length(world - L.xy) / L.z);
                    f = f * f * (3.0 - 2.0 * f);
                    float3 b = _WF_LightColors[k].rgb * (max(floor(f * 5.0 + 0.5 + bay), 0.0) / 5.0);
                    sum += b;
                    have += b * step(0.5, fmod(floor(lamps / exp2(k) + 0.001), 2.0));
                }
                return (_WF_Ambient.rgb + have * 0.38) / (_WF_Ambient.rgb + sum);
            }

            // What is under and round everything in the dream: the sky, a picture of it (Art/pixel/dream_sky.py), going by at half the speed of the ground
            // and drifting by itself.
            TEXTURE2D(_WF_DreamSky);
            float3 DreamSky(float2 world)
            {
                float2 q = floor(world * 16.0) - floor(_WF_RTWorld.xy * 8.0) + floor(float2(_Time.y * 2.2, _Time.y * 0.9));
                q.x += floor(sin(q.y * 0.035 + _Time.y * 0.35) * 2.0 + 0.5);
                float3 s = SAMPLE_TEXTURE2D_LOD(_WF_DreamSky, sampler_PointRepeat, (q + 0.5) / 512.0, 0).rgb;
                // (the stars are never all out at once)
                float twinkle = 0.70 + 0.30 * step(0.3, frac(WF_Hash2(floor(q / 5.0)) * 7.0 + _Time.y * 0.23));
                return s * (max(s.r, s.g) > 0.18 ? twinkle : 1.0);
            }

            // How the light falls there: as if down through water. Two slow swells, each bent by a third, and where they are level with one another there is a line of it.
            float3 DreamLight(float3 c, float2 world, float much)
            {
                float2 px = floor(world * 16.0), p = px / 16.0 * float2(0.55, 0.80);
                float t = _Time.y * 0.42;
                float2 w = float2(WF_Noise(p * 0.7 + float2(3.0 + t * 0.31, -t * 0.23)), WF_Noise(p * 0.7 + float2(11.0 - t * 0.27, 5.0 + t * 0.19)));
                float a = WF_Noise(p + w * 1.6 + float2(t * 0.35, -t * 0.22)), b = WF_Noise(p * 1.25 + float2(-1.3, 1.2) * w + float2(17.0 - t * 0.30, 9.0 + t * 0.27));
                float r = abs(a - b);
                float bright = floor(saturate(1.0 - r / 0.085) * 2.0 + 0.35) * 0.5;                    // (two tones of it, with an edge: it is drawn, not blurred)
                float near = floor(saturate(1.0 - r / 0.30) * 3.0 + WF_Bayer(px)) / 3.0;
                c *= 1.0 - 0.20 * much * (1.0 - near);
                return c + (c * float3(0.60, 0.95, 1.08) + float3(0.002, 0.006, 0.007)) * bright * much;
            }

            TEXTURE2D(_WFModels);          // sampler_PointClamp comes with Core.hlsl
            TEXTURE2D(_WF_Faces);
            float4 _WF_FacesSize;
            float4 _WFModels_TexelSize;
            // A character posed on the model stage, read out of its square of the stage sheet and
            // inked: a dark line round the outside, and a line wherever one part of the body
            // passes in front of another (the sheet's alpha is depth).
            static float burning = 0;
            half4 ModelPixel(float2 uv, out float edge)
            {
                edge = 0;
                float settled = _Settled * saturate(_WF_Sky.y * _WF_Sky.w * 1.4);      // (there is none of it on anybody once the snow is gone, or under a roof)
                float2 t = _WFModels_TexelSize.xy;
                float2 p = (floor((_Cell.xy + uv * _Cell.zw) * _WFModels_TexelSize.zw) + 0.5) * t;
                half4 m = SAMPLE_TEXTURE2D(_WFModels, sampler_PointClamp, p);
                half4 a = SAMPLE_TEXTURE2D(_WFModels, sampler_PointClamp, p + float2(t.x, 0));
                half4 b = SAMPLE_TEXTURE2D(_WFModels, sampler_PointClamp, p - float2(t.x, 0));
                half4 c = SAMPLE_TEXTURE2D(_WFModels, sampler_PointClamp, p + float2(0, t.y));
                half4 d = SAMPLE_TEXTURE2D(_WFModels, sampler_PointClamp, p - float2(0, t.y));
                if (m.a < 0.25)
                {
                    half4 best = a.a > b.a ? a : b;
                    best = c.a > best.a ? c : best;
                    best = d.a > best.a ? d : best;
                    if (best.a < 0.25) return half4(0, 0, 0, 0);
                    edge = 1;
                    // (the outline over a head or a shoulder is where snow settles on somebody who does not move)
                    if (settled > 0.01 && d.a > 0.25 && c.a < 0.25 && WF_Hash(floor(uv.x * _Cell.z * _WFModels_TexelSize.z)) < settled * 1.2) { edge = 2; return half4(WF_Snow(5.0), 1); }
                    return half4(best.rgb * float3(0.045, 0.034, 0.080) + float3(0.0050, 0.0038, 0.0110), 1);       // (a line, and not a haze: it is what lifts him off the ground)
                }
                if (settled > 0.35 && c.a < 0.25 && WF_Hash(floor(uv.x * _Cell.z * _WFModels_TexelSize.z) + 3.0) < settled) { edge = 2; return half4(WF_Snow(3.4), 1); }
                burning = fmod(floor(m.a * 255.0 + 0.5), 2.0);
                float nearest = min(min(a.a < 0.25 ? 1.0 : a.a, b.a < 0.25 ? 1.0 : b.a), min(c.a < 0.25 ? 1.0 : c.a, d.a < 0.25 ? 1.0 : d.a));
                float crease = step(0.030, m.a - nearest);
                float3 col = m.rgb * lerp(float3(1, 1, 1), float3(0.26, 0.21, 0.36), crease);
                // his face: a drawing of sixteen by sixteen, laid over the head with its middle on the pixel between his eyes (a hand held up in front of it stays in front)
                if (_Face.z > 0.5 && m.a > _FaceDeep - 0.022)
                {
                    float2 at = floor(p * _WFModels_TexelSize.zw) - _Face.xy;
                    float which = abs(_Face.w), over = floor(which / 100.0);          // (over: he lies, the top of his head to the right (1) or to the left (2))
                    which -= over * 100.0;
                    if (over > 1.5) at = float2(at.y, -at.x); else if (over > 0.5) at = float2(-at.y, at.x);
                    float2 q = float2(7.0 + (_Face.w < 0.0 ? -at.x : at.x), 7.0 - at.y);
                    if (q.x > -0.5 && q.x < 15.5 && q.y > -0.5 && q.y < 15.5)
                    {
                        q += float2((which - 1.0) * 16.0, (_Face.z - 1.0) * 16.0) + 0.5;
                        half4 f = SAMPLE_TEXTURE2D_LOD(_WF_Faces, sampler_PointClamp, float2(q.x / _WF_FacesSize.x, 1.0 - q.y / _WF_FacesSize.y), 0);
                        if (f.a > 0.5) col = f.rgb;
                    }
                }
                return half4(col, 1);
            }

            struct A { float4 positionOS : POSITION; float2 uv : TEXCOORD0; float4 color : COLOR; };
            struct V { float4 positionCS : SV_POSITION; float2 uv : TEXCOORD0; float4 color : COLOR; float2 world : TEXCOORD1; float2 foot : TEXCOORD2; nointerpolation float lamps : TEXCOORD3; };

            V vert(A i)
            {
                V o;
                float3 ws = TransformObjectToWorld(i.positionOS.xyz);
                // leaves move in the night wind: the top of a tree leans a pixel or so, its foot stays put
                float3 foot = TransformObjectToWorld(float3(0, 0, 0));
                ws.x += _Sway * max(i.positionOS.y, 0.0) * (sin(_Time.y * 1.1 + foot.x * 0.35 + foot.y * 0.2) + _WF_Storm.y * 2.5 * (1.0 + 0.3 * sin(_Time.y * 6.0 + foot.x)));
                o.positionCS = TransformWorldToHClip(ws);
                o.uv = i.uv;
                o.color = i.color * _Color;
                o.world = ws.xy;
                o.foot = foot.xy;
                o.lamps = 4095.0;
                if (_Model > 0.5 && _WF_Shadows > 0.5)
                {
                    o.lamps = 0.0;
                    float dream = WF_DreamAt(foot.xy);
                    for (int k = 0; k < 12; k++)
                    {
                        if (k >= _WF_LightCount) break;
                        float4 L = _WF_Lights[k];
                        if (length(foot.xy - L.xy) < L.z + 1.5 && WF_Seen(float3(foot.xy, 0.8), float3(L.x, L.y - L.w, L.w), dream, 0.5) > 0.5) o.lamps += exp2(k);
                    }
                }
                return o;
            }

            // The wind in the grass. Every tuft and every flower was lifted off the ground it was painted on (Art/pixel/grass.py) and is laid back
            // here, a pixel or two over to one side while a gust goes by, or away from whoever walks through it: its upper half first and farthest.
            // In the dream there is no wind: it all swings together, slowly, like weed on the floor of the sea.
            float Lean(float code, float swing)
            {
                float v = code - 128.0, a = swing + (fmod(v, 32.0) / 31.0 - 0.5) * 0.30;
                float far = a > 0.76 ? 2.0 : a > 0.57 ? 1.0 : 0.0;
                return v > 63.5 ? far : max(far - 1.0, 0.0);
            }
            float3 InTheWind(float3 bare, float2 uv, float2 world, float dream)
            {
                float2 q = floor(world * 16.0), d = q - floor(_WF_Walk.xy * 16.0);
                float t = floor(_Time.y * 8.0) / 8.0, blow = saturate(abs(_WF_Storm.y)), way = 1.0, swing;
                if (dream > 0.5) { swing = sin(t * 1.15 + q.x * 0.021 - q.y * 0.013); way = swing < 0.0 ? -1.0 : 1.0; swing = abs(swing) * 0.88; }
                else swing = WF_Noise(q / float2(82.0, 46.0) - float2(t * (0.50 + 1.4 * blow), t * 0.08)) + blow * 0.30;
                if (_WF_Walk.z > 0.5 && abs(d.x) < 9.0 && d.y > -5.0 && d.y < 6.0) { way = d.x < 0.0 ? -1.0 : 1.0; swing = 1.3; }
                for (int k = 2; k >= 0; k--)
                {
                    half4 b = SAMPLE_TEXTURE2D(_BladeTex, sampler_PointClamp, uv - float2(way * k * _MainTex_TexelSize.x, 0.0));
                    float code = floor(b.a * 255.0 + 0.5);
                    if (code > 127.5 && abs(Lean(code, swing) - k) < 0.5) return b.rgb;
                }
                return bare;
            }

            half4 frag(V i) : SV_Target
            {
                float bayer = WF_Bayer(i.positionCS.xy);
                clip(bayer - _Dissolve - 0.0001);
                float dream = WF_DreamAt(i.world);
                float vis = _Layer < 0.5 ? 1 : (_Layer < 1.5 ? 1 - dream : dream);
                clip(vis - 0.5);
                half4 c;
                float edge = 0;
                if (_Model > 0.5) c = ModelPixel(i.uv, edge) * i.color;
                else c = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv) * i.color;
                if (_Ground > 0.5 && _Blades > 0.5) c.rgb = InTheWind(c.rgb, i.uv, i.world, dream);
                clip(c.a - 0.5);
                if (_Cut.y > _Cut.x) clip(min(i.world.y - _Cut.x, _Cut.y - i.world.y));
                // (in at a doorway: nothing of him shows over the lintel or through the wall beside it)
                // (and down through a floor: nothing of him that is under the rim)
                if (_Model > 0.5 && _Hole.y > _Hole.x)
                {
                    if (_Hole.w < _Hole.z) clip(i.world.y - _Hole.z);
                    else if (i.world.y > _Hole.z) clip(i.world.x < _Hole.x || i.world.x > _Hole.y || i.world.y > _Hole.w ? -1.0 : 1.0);
                }
                if (_Peek > 0.5 && _WF_Peek.w > 0.5)
                {
                    // he is behind this, and it is over him, not round him: it thins in a ring about him so he can be seen
                    float2 pd = (i.world - _WF_Peek.xy) * float2(1.0, 0.85);
                    clip(bayer - saturate((_WF_Peek.z - length(pd)) / 0.5) * 0.8);
                }
                float3 col = c.rgb;
                if (_Model > 0.5 && _WF_LightCount > 0.5) col *= FireOnFigure(i.world, i.positionCS.xy, i.lamps);
                if (_HoleDark.a > 0.001) col = lerp(col, col * _HoleDark.rgb, floor(_HoleDark.a * 6.0 + bayer) / 6.0);
                if (_Ghost > 0.01)
                {
                    // the dead keep a memory of their colours and none of their weight: cold from head to
                    // knee, and thinning away to nothing before they reach the ground
                    float gone = 1.0 - smoothstep(_GhostFade.x, _GhostFade.y, i.uv.y);
                    clip(bayer - gone);
                    float l = saturate(dot(col, float3(0.30, 0.59, 0.11)) * _GhostGain);
                    float3 cold = lerp(float3(0.03, 0.09, 0.16), float3(0.60, 0.92, 0.92), l);
                    float3 dead = lerp(col, cold, _Ghost);
                    // a king is buried in his gold, and gold does not die: it is as warm on him now as
                    // it was in the ground
                    float gold = smoothstep(0.38, 0.58, (c.g - c.b) / max(c.g, 0.02)) * (1.0 - saturate(edge)) * _GhostGold;
                    col = lerp(dead, col * 1.12, gold);
                    col = lerp(col, float3(0.62, 0.96, 0.92), saturate(edge) * _GhostRim);
                }
                if (_Stone > 0.01)
                {
                    // stone: the colour goes out of it, and what is left is the grey of the hill, pitted
                    float l = dot(col, float3(0.30, 0.59, 0.11));
                    float2 q = floor(i.world * 16.0);
                    float pit = frac(sin(dot(q, float2(12.9898, 78.233))) * 43758.5453);
                    float3 stone = float3(0.52, 0.53, 0.58) * (0.16 + pow(saturate(l), 1.25) * 1.05) * (0.86 + pit * 0.22);
                    col = lerp(col, stone, saturate(_Stone));
                }
                float note = 0.0;         // (a figure, a flame, a thing with no shape of its own to tell: it stands up)
                float high = max(i.world.y - i.foot.y, 0.0);
                float cloth = 0.0;        // (a rug, a tile, a painted wall: as gold as it may be, it does not burn. What burns on the ground carries no normal)
                float nothing = _Void, floored = _Lies;                // (floored: how much of the dream's light lies on it)
                if (_HasNormal > 0.5)
                {
                    half4 nt = SAMPLE_TEXTURE2D(_NormalTex, sampler_PointClamp, i.uv);
                    // (a drop, marked by a three in the height; and in a place with a roof, whatever was left black)
                    if (_Ground > 0.5 && dream > 0.5)
                        nothing = max(abs(nt.a * 255.0 - 3.0) < 0.5 ? 1.0 - smoothstep(0.005, 0.022, dot(col, 0.333)) : 0.0, (1.0 - _WF_Sky.w) * max(step(dot(col, 0.333), 0.0042), step(length(col - float3(0.0040, 0.0033, 0.0075)), 0.0012)));       // (the second is the dark round the rooms of a house)
                    float2 q = floor(i.world * 16.0);
                    float open = _WF_Sky.w * (1.0 - dream), t = _Time.y;
                    float rain = open * _WF_Sky.x, cold = open * _WF_Sky.y;
                    bool white = false;
                    // (a wall, a stair or a cliff that is let into the ground stands up all the same: the snow goes on top of it, not over it)
                    bool raised = _Ground > 0.5 && nt.a * 255.0 > 3.5;
                    if (_Ground > 0.5) floored = raised ? 0.35 : nt.a < 0.002 ? 0.6 : 1.0;
                    if (_Ground > 0.5 && !raised && cold > 0.01 && fmod(_Laid, 2.0) > 0.5)
                    {
                        // the cold has it: the ground the snow has not reached yet, or the one it has
                        half4 s = SAMPLE_TEXTURE2D(_SnowTex, sampler_PointClamp, i.uv);
                        if (1.0 - s.a < cold * 1.02 - Thawed(i.world, q) * 2.0)
                        {
                            col = s.rgb;
                            nt = SAMPLE_TEXTURE2D(_SnowNormal, sampler_PointClamp, i.uv);
                            white = true;
                        }
                    }
                    float3 n = nt.xyz * 2.0 - 1.0;
                    if (nt.a < 0.002)
                    {
                        // the sea (marked by a zero in the height): the swell going over it, and the moon breaking on the swell
                        float w = WF_Swell(q, t);
                        // (the foam along the shore comes and goes with it, a few pixels at a time)
                        if (dot(col, float3(0.30, 0.59, 0.11)) > 0.6 && WF_Noise(float2(q.x / 6.0 + t * 0.21, q.y / 4.0 - t * 0.38)) < 0.42) col = float3(0.0612, 0.2159, 0.4342);
                        float lane = smoothstep(0.42, 0.72, WF_Noise(q / float2(120.0, 60.0) + float2(t * 0.02, 7.0)));
                        col += max(w, 0.0) * (col * 1.1 + float3(0.012, 0.030, 0.065) * (1.0 + lane * 1.6));
                        col *= 1.0 + min(w, 0.0) * 0.30;
                        col += step(0.955, WF_Hash2(q + floor(t * 5.0) * float2(3.0, 7.0))) * max(w, 0.0) * lane * float3(0.42, 0.52, 0.66) * (1.0 - _WF_Sky.x);
                        note = 0.5;
                    }
                    // flames and lit windows carry no normal: they are light, they don't take it
                    else if (dot(n, n) > 0.25)
                    {
                        cloth = _Ground;
                        float h = max(nt.a * 255.0 - 1.0, 0.0) / 24.0;
                        float3 nn = normalize(n);
                        high = h;
                        if (_Ground > 0.5 || (nn.z > 0.8 && h < 0.10)) note = nn.z > 0.5 ? 1.0 : 0.0;
                        else note = nn.z > 0.8 ? 0.05 : 0.0;
                        // a floor somebody polished (marked by a two in the height: Art/pixel/ground.py)
                        if (_Ground > 0.5 && abs(nt.a * 255.0 - 2.0) < 0.5 && nn.z > 0.85) note = 0.60;
                        if ((_Ground < 0.5 || raised) && cold > 0.01)
                            col = SnowOn(col, i.uv, nn, h, floor(i.uv * _MainTex_TexelSize.zw), raised ? 5.0 : frac(i.foot.y * 0.173 + i.foot.x * 0.071) * 97.0, cold, bayer);
                        if (_WF_LightCount > 0.5)
                        {
                            float3 fire;
                            col *= FireShape(nn, h, i.world, i.positionCS.xy, note < 0.10 ? 1.0 : 0.0, dream, fire);
                            // snow is no colour of its own: beside a torch it is the torch's
                            float f = max(fire.r, max(fire.g, fire.b));
                            if (cold > 0.01 && f > 0.01) col *= lerp(float3(1.0, 1.0, 1.0), fire / f * 1.22, f * 0.62 * cold);
                        }
                        if (rain > 0.01 || (_Ground > 0.5 && open * _WF_Storm.z > 0.05 && _Laid > 1.5 && !white))
                        {
                            float pool = 0.0;
                            if (_Ground > 0.5)
                            {
                                // the ground: darker and deeper in colour, throwing back the light it is in a stone at a time,
                                // and the hollows of it filling
                                half4 w = _Laid > 1.5 ? SAMPLE_TEXTURE2D(_WetTex, sampler_PointClamp, i.uv) : half4(0, 0.3, 0.5, 1);
                                float wet = max(rain, saturate(_WF_Storm.z * 1.5));
                                float l = dot(col, float3(0.30, 0.59, 0.11));
                                col = max(lerp(float3(l, l, l), col, 1.0 + 0.10 * wet), 0.0) * lerp(float3(1.0, 1.0, 1.0), float3(0.58, 0.60, 0.68), wet * nn.z);
                                float full = _WF_Storm.z * 1.02;
                                pool = w.r > 0.01 ? step(1.07 - w.r, full * 0.86) : 0.0;
                                float rim = w.r > 0.01 ? step(1.07 - w.r, full * 0.86 + 0.055) - pool : 0.0;
                                if (nn.z > 0.5)
                                {
                                    note = pool > 0.5 ? 0.18 : w.b < 0.01 ? 0.99 : min(1.0 - w.g * wet * 0.34, 0.98);      // (0.99: a hole. Nothing lands in it)
                                    col = pool > 0.5 ? col * 0.42 + float3(0.004, 0.007, 0.016) : col * (1.0 - rim * 0.38);
                                }
                            }
                            else if (!Flame(c.rgb))
                            {
                                // what stands in it: wet through, the tops of it shining, water finding its way down the faces
                                float l = dot(col, float3(0.30, 0.59, 0.11));
                                col = max(lerp(float3(l, l, l), col, 1.0 + 0.22 * rain), 0.0) * (1.0 - 0.26 * rain);
                                float face = step(nn.z, 0.5) * (1.0 - _Leafy);
                                float hc = WF_Hash(q.x * 1.31 + floor(i.foot.y * 16.0) * 0.17);
                                float run = step(hc, 0.24) * face * step(0.25, h);
                                float ph = frac(q.y / (17.0 + hc * 60.0) + t * (0.55 + hc * 2.6) + hc * 31.0);
                                col = lerp(col, col * 0.72, run * rain);
                                col += run * step(ph, 0.16) * rain * (col * 1.1 + _WF_Ambient.rgb * 0.05);
                                float gleam = step(0.86, WF_Noise(q / float2(6.0, 2.0) + float2(0.0, floor(t * 6.0) * 0.37))) * step(0.8, nn.z) * (1.0 - _Leafy);
                                col += gleam * rain * (col * 0.55 + float3(0.012, 0.017, 0.030));
                                float patter = _Leafy * step(0.985, WF_Hash2(q + floor(t * 9.0) * 5.0));
                                col += patter * rain * float3(0.10, 0.14, 0.17);
                            }
                        }
                    }
                }
                if (_Lies > 0.5) note = 1.0;
                // (somebody who is a drawn picture says it as a figure does, but for what is lit on him: an eye, a furnace, a wick)
                if (_Person > 0.5 && note < 0.10 && !(c.r > 0.80 && c.r - c.b > c.r * 0.70 && c.g > c.r * 0.55)) note = (floor(min(high * 3.0, 9.0)) * 2.0 + 26.2) / 255.0;
                // (what stands up says how far up this pixel of it is, in thirds of a tile, and whether it is a top: for the fires, WFShadow.hlsl)
                // (somebody drawn from the model stage says it 26 higher, but for what burns on him: WF2D.hlsl)
                if (note < 0.10) note = _Model > 0.5 && burning < 0.5 ? (floor(min(high * 3.0, 9.0)) * 2.0 + (note > 0.02 ? 1.0 : 0.0) + 26.2) / 255.0
                                                                      : (floor(min(high * 3.0, 10.0)) * 2.0 + (note > 0.02 ? 1.0 : 0.0) + 0.2) / 255.0;
                // (the dream repaints the world, and not the living: whoever has a face keeps most of his colours, a grey face is a dead man's)
                float own = _Model > 0.5 && _Face.z > 0.5 && _Ghost < 0.01 ? max(_DreamKeep, 0.6) : _DreamKeep;
                float3 dcol = lerp(WF_DreamPalette(col) + col * _DreamGlow, col * 1.08, own);
                if (dream > 0.5 && floored > 0.01) dcol = DreamLight(dcol, i.world, floored);
                if (dream > 0.5 && nothing > 0.01) dcol = lerp(dcol, DreamSky(i.world), nothing);
                col = lerp(col, dcol, dream);
                col = lerp(col, float3(1.0, 0.55, 0.14), saturate(WF_RingAt(i.world)));
                col = lerp(col, _FlashColor.rgb, saturate(_Flash));
                // (gold on the ground keeps its colour, and is never as bright as a flame)
                if (_Model < 0.5 && cloth > 0.5 && _Flash < 0.01 && col.r >= col.b)
                {
                    float top = max(col.r, col.g), full = (top - min(col.b, col.g)) / max(top, 0.001);
                    col *= lerp(1.0, min(1.0, 0.70 / max(top, 0.001)), smoothstep(0.66, 0.75, full));
                }
                // (a figure needs no such rule: the glow knows him by his note and takes nothing of him for fire, so his red is his own)
                return half4(col, _Printed > 0.5 ? 1.0 : note);
            }
            ENDHLSL
        }
    }
}
