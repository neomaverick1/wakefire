// Puts the night together on the display: the pixel world multiplied by the light layer
// (moonlit ambient plus torch rings), so fire pools warm the stone and the rest stays blue.
// Inside the dream there is no night: the world shows at full strength.
// Anything fiery (flames, the Wakefire, molten eyes, bright gold, the dream ring) throws a soft
// glow, and the corners of the picture fall away a little into the dark.
Shader "Wakefire/Composite"
{
    Properties
    {
        [PerRendererData] _MainTex ("World", 2D) = "white" {}
        _LightTex ("Light", 2D) = "white" {}
        _GlowTex ("Glow", 2D) = "black" {}
        _Strength ("Night strength", Float) = 1
    }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        Cull Off ZWrite Off ZTest Always
        Blend Off

        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            #include "WF2D.hlsl"

            sampler2D _MainTex;
            float4 _MainTex_TexelSize;
            float4 _WF_RTWorld;   // world camera centre xy, world size of the render target zw

            sampler2D _LightTex;
            sampler2D _GlowTex;      // what burns, blurred small (WFEmber)
            float _Strength;
            float4 _WF_Bends[4];     // xy = where (world), z = how wide, w = how strong (pixels)
            float _WF_BendCount;

            struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; float4 color : COLOR; };
            struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; };

            V vert(A i)
            {
                V o;
                o.pos = UnityObjectToClipPos(i.vertex);
                o.uv = i.uv;
                return o;
            }

            fixed4 frag(V i) : SV_Target
            {
                float2 uv = i.uv;
                float2 here = _WF_RTWorld.xy + (uv - 0.5) * _WF_RTWorld.zw;
                float2 push = 0;
                float haze = 0, rim = 0;
                for (int b = 0; b < 4; b++)
                {
                    float4 B = _WF_Bends[b];
                    float2 d = here - B.xy;
                    float r = length(d) / max(B.z, 0.001);
                    float on = step(r, 1.0) * step(b + 0.5, _WF_BendCount);
                    float f = sin(saturate(r) * 3.14159);
                    float wob = 0.72 + 0.28 * sin(_Time.y * 9.0 - r * 7.0);
                    push += normalize(d + 0.0001) * f * f * wob * B.w * on;
                    haze += f * on;
                    // the edge of it: a broken ring that goes round
                    float ang = atan2(d.y, d.x) + _Time.y * 1.7;
                    rim += on * step(0.84, r) * step(0.35, frac(ang * 0.955));
                }
                uv += floor(push + 0.5) * _MainTex_TexelSize.xy;
                float3 w = tex2D(_MainTex, uv).rgb;
                float3 l = tex2D(_LightTex, uv).rgb;
                float3 lit = w * lerp(float3(1, 1, 1), l, _Strength);
                // the dream is lit from within: no night, the fires still glow
                float2 wp = _WF_RTWorld.xy + (i.uv - 0.5) * _WF_RTWorld.zw;
                float dream = WF_DreamAt(wp);
                float3 dlit = w * max(l, float3(0.96, 0.94, 1.0));
                lit = lerp(lit, dlit, dream);
                // light above 1 blooms gently towards warm white instead of clipping
                float3 over = max(lit - 1, 0);
                lit = min(lit, 1) + over * float3(0.6, 0.45, 0.3);

                // the glow of fire, laid softly over everything near it
                lit += tex2D(_GlowTex, i.uv).rgb * float3(1.15, 0.94, 0.62);

                // bent air is a breath colder and paler than the air round it, and has an edge you can just see
                lit = lerp(lit, lit * float3(0.90, 0.98, 1.12) + float3(0.02, 0.03, 0.05), saturate(haze) * 0.55);
                lit += saturate(rim) * float3(0.10, 0.12, 0.16) * step(0.5, WF_Bayer(uv * _MainTex_TexelSize.zw));

                // weather: where there is sky over the picture, and never in a dream
                if (_WF_Sky.w * (1.0 - dream) > 0.5 && _WF_Sky.x + _WF_Sky.y > 0.01)
                {
                    float2 px = floor(wp * 16.0);
                    float t = _Time.y;
                    if (_WF_Sky.x > 0.01)
                    {
                        // rain: two sheets of it, the near one longer and brighter, both a little aslant
                        // the wind leans it over: the slant follows the gust
                        float wind = _WF_Storm.y;
                        float2 lean = float2(floor(wind * 3.0 * (px.y / 40.0)), 0.0);
                        float near = WF_Streak(px + lean, t, 250.0 + abs(wind) * 60.0, 7.0, 61.0, 0.17 * _WF_Sky.x, 3.0, 11.0);
                        float far = WF_Streak(px + lean * 0.5 + float2(37.0, 11.0), t, 170.0, 4.0, 43.0, 0.30 * _WF_Sky.x, 4.0, 5.0);
                        float3 drop = lerp(float3(0.60, 0.70, 0.88), float3(1.0, 1.0, 1.0), _WF_Storm.x);
                        lit = lerp(lit, drop, near * 0.50 + far * (1.0 - near) * 0.24);
                    }
                    if (_WF_Sky.y > 0.01)
                    {
                        // three depths of snowfall: small and slow at the back, bigger and quicker in front
                        float fl = WF_Flakes(px + 91.0, t, 11.0, 9.0, 1.0, 3.0) * 0.55 + WF_Flakes(px + 53.0, t, 17.0, 16.0, 2.0, 7.0) * 0.85 + WF_Flakes(px, t, 29.0, 26.0, 2.0, 13.0);
                        lit = lerp(lit, float3(0.97, 0.98, 1.0), saturate(fl) * _WF_Sky.y);
                    }
                }

                // lightning: the world lit from the side the bolt came down on, the bolt itself a tree of
                // segments grown fresh for every strike, living and flickering for half a second
                if (_WF_Storm.x > 0.001 && _WF_Sky.w > 0.5)
                {
                    float fl = _WF_Storm.x;
                    // the light falls off away from the strike: a far-off bolt only lights its own side
                    float side = _WF_Strike.y;
                    float dist = _WF_Strike.z;
                    float where = 1.0 - saturate(abs(i.uv.x - side) * (0.6 + dist * 1.8));
                    float lit0 = fl * lerp(1.0, where, 0.7);
                    float3 lum = w * (1.0 + lit0 * 0.9) + lit0 * float3(0.16, 0.20, 0.30);
                    lit = lerp(lit, lum, saturate(lit0 * 1.2));
                }
                if (_WF_Strike.x > 0.02 && _WF_Strike.w > 0.5 && _WF_Sky.w > 0.5)
                {
                    float bl = _WF_Strike.x;
                    float2 uv = float2(i.uv.x, i.uv.y);
                    float px = _MainTex_TexelSize.x;
                    float best = 1e6;
                    int n = (int)_WF_Strike.w;
                    for (int k = 0; k < 48; k++)
                    {
                        if (k >= n) break;
                        float4 sg = _WF_Bolt[k];
                        float2 a = sg.xy, b = sg.zw;
                        float2 ab = b - a;
                        float t = saturate(dot(uv - a, ab) / max(dot(ab, ab), 1e-5));
                        float2 q = a + ab * t;
                        // (in pixels, so the width is the same whatever the picture's shape)
                        float2 dd = (uv - q) / float2(px, _MainTex_TexelSize.y);
                        best = min(best, length(dd));
                    }
                    // core one pixel wide (two when blazing), a halo of blue out to six
                    float core = step(best, bl > 0.6 ? 1.5 : 0.8);
                    float halo = saturate(1.0 - best / 6.0) * bl;
                    lit = lerp(lit, float3(0.35, 0.45, 0.85), halo * halo * 0.9);
                    lit = lerp(lit, float3(1.0, 1.0, 1.0), core * saturate(bl * 1.5));
                    lit += core * bl * 0.4;
                }

                // the corners fall away into the night
                float2 q = i.uv - 0.5;
                lit *= 1.0 - smoothstep(0.16, 0.56, dot(q, q)) * 0.34 * (1.0 - 0.7 * _WF_Sky.z * _WF_Sky.w);      // (less so by day)
                return fixed4(min(lit, 1), 1);
            }
            ENDCG
        }
    }
}
