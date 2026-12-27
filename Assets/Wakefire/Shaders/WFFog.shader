// Sea fog, lying in the streets. The world hangs it in rows across a map, one row every two
// tiles going down, each row a strip about a tile and a half tall that is sorted by where it
// stands like anything else: what is south of a row is in front of it, what is north of it has
// its feet in it and its head out. Each strip is two sheets of slow noise going different ways,
// and it is laid in whole pixels with an ordered dither, so it is pixel art like the rest and
// never a blur. There is none in a dream (the dream has its own weather, which is none), and
// the Dawn Horn's morning burns it off.
Shader "Wakefire/Fog"
{
    Properties
    {
        _Tint ("Tint", Color) = (0.70, 0.76, 0.86, 1)
        _Thick ("How thick, 0..1", Float) = 0.6
        _Seed ("Row seed", Float) = 0
        _Drift ("Drift, tiles a second", Float) = 0.12
    }
    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "RenderPipeline" = "UniversalPipeline" }
        Cull Off ZWrite Off ZTest Always
        Blend SrcAlpha OneMinusSrcAlpha, Zero One

        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "WF2D.hlsl"

            float4 _Tint;
            float _Thick, _Seed, _Drift;
            float4 _WF_Fog;        // x = how much fog there is (0..1), y = wind, z = time

            struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; };
            struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float2 world : TEXCOORD1; };

            V vert(A i)
            {
                V o;
                float3 w = TransformObjectToWorld(i.vertex.xyz);
                o.pos = TransformWorldToHClip(w);
                o.uv = i.uv;
                o.world = w.xy;
                return o;
            }

            // smooth value noise on whole pixels of the world
            float Noise(float2 p)
            {
                float2 c = floor(p), f = frac(p);
                f = f * f * (3.0 - 2.0 * f);
                float a = WF_Hash2(c), b = WF_Hash2(c + float2(1, 0)), d = WF_Hash2(c + float2(0, 1)), e = WF_Hash2(c + float2(1, 1));
                return lerp(lerp(a, b, f.x), lerp(d, e, f.x), f.y);
            }

            half4 frag(V i) : SV_Target
            {
                float2 px = floor(i.world * 16.0);
                float t = _WF_Fog.z;
                float fog = saturate(_WF_Fog.x);
                // two sheets: long low banks going with the wind, and a finer one going a little against it
                float2 a = (px + float2(t * 16.0 * (_Drift + 0.3 * _WF_Fog.y), _Seed * 31.0)) / float2(58.0, 17.0);
                float2 b = (px + float2(-t * 16.0 * _Drift * 0.6, _Seed * 17.0 + t * 1.5)) / float2(27.0, 10.0);
                float n = Noise(a) * 0.66 + Noise(b) * 0.34;
                // thick along the ground line of the strip, thinning upwards and at its foot. (Where its top and its foot are
                // wanders along the row: a bank of fog has no ruled edges.)
                float wander = (Noise((px + float2(t * 16.0 * _Drift * 0.5, _Seed * 53.0)) / float2(23.0, 61.0)) - 0.5) * 0.44;
                float up = i.uv.y + wander;
                float body = smoothstep(0.02, 0.26, up) * (1.0 - smoothstep(0.42, 0.98, up));
                // a bank is a solid thing with a ragged rim: the less fog there is, the higher one has to stand to show at all
                // (so thin fog is a few whole wisps, not a sprinkling of dots)
                float cut = lerp(0.50, 0.25 - 0.05 * _Thick, fog);
                float k = saturate((n * body - cut) * 4.5) * step(0.01, fog);
                k *= 1.0 - WF_DreamAt(i.world);
                // whole pixels: an ordered dither decides who is fog and who is not along the rim. (By the picture's own pixels:
                // the world's run negative southwards, and the dither's table does not.)
                float on = step(WF_Bayer(i.pos.xy), k);
                clip(on - 0.5);
                float core = smoothstep(0.8, 1.0, k);
                return half4(_Tint.rgb, lerp(0.24, 0.40, core));
            }
            ENDHLSL
        }
    }
}
