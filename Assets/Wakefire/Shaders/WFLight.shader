// A light drawn into the light layer: warm stepped rings (pixel-art falloff) with a little
// dither between steps, added on top of the moonlit ambient. It stops where something stands in its way: the walls of the place are
// looked for along the line from each pixel to the fire (WFShadow.hlsl), and what stands or walks about on the floor has written its
// shadow into the layer's alpha just before this is drawn (WFCast.shader); drawing the light wipes that clean for the next one.
Shader "Wakefire/Light"
{
    Properties
    {
        _Color ("Colour", Color) = (1, 0.6, 0.3, 1)
        _Steps ("Steps", Float) = 5
        _World ("Which world it burns in (0 both, 1 waking, 2 dream)", Float) = 0
        _Pane ("It comes in at a window (half the width of its square, in tiles; 0: it is a lamp)", Float) = 0
        _At ("The ground under it (xy), how high it burns, 1 = it throws shadows", Vector) = (0, 0, 1, 0)
    }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" }
        Cull Off ZWrite Off ZTest Always
        Blend OneMinusDstAlpha One, Zero Zero

        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "WF2D.hlsl"
            #include "WFShadow.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _Color;
                float _Steps;
                float _World, _Pane;
                float4 _At;
            CBUFFER_END

            struct A { float4 positionOS : POSITION; float2 uv : TEXCOORD0; float4 color : COLOR; };
            struct V { float4 positionCS : SV_POSITION; float2 uv : TEXCOORD0; float4 color : COLOR; float2 world : TEXCOORD1; };

            V vert(A i)
            {
                V o;
                float3 ws = TransformObjectToWorld(i.positionOS.xyz);
                o.positionCS = TransformWorldToHClip(ws);
                o.uv = i.uv;
                o.color = i.color;
                o.world = ws.xy;
                return o;
            }

            half4 frag(V i) : SV_Target
            {
                float d = length(i.uv * 2 - 1);
                float f = saturate(1 - d);
                f = f * f * (3 - 2 * f);
                float bay = WF_Bayer(i.positionCS.xy), asleep = WF_DreamAt(i.world);
                // (in the dream a fire's light goes out from it in rings, and never stops)
                f = lerp(f, saturate(f * (0.70 + 0.60 * (0.5 + 0.5 * sin(d * 15.0 - _Time.y * 2.3)))), asleep);
                float q = floor(f * _Steps + 0.5 + (bay - 0.5) * 0.5) / _Steps;
                if (_Pane > 0.5)
                {
                    // the window lying on the floor, leaning away from the moon, a bar down the middle and one across; and the way the light takes to it through the air
                    float2 p = floor((i.uv * 2.0 - 1.0) * _Pane * 16.0 + 0.5) / 16.0;
                    float swing = asleep * sin(_Time.y * 0.55) * 0.34;
                    float v = (1.0 - p.y) / 1.72, s = (2.85 - p.y) / 3.57;
                    float u = (p.x - 0.08 - (0.68 + swing) * v) / (0.44 + 0.10 * v), a = (p.x - (0.72 + swing) * s) / (0.34 + 0.20 * s);
                    float lies = step(0.0, v) * step(v, 1.0) * step(abs(u), 1.0) * (1.0 - 0.78 * max(step(abs(u), 0.075), step(abs(v - 0.5), 0.020)));
                    lies *= step(bay, saturate((1.0 - max(abs(u), abs(v * 2.0 - 1.0))) * 6.0 + 0.4));
                    float air = step(0.0, s) * step(s, 1.0) * step(abs(a), 1.0) * (0.45 + 0.55 * WF_Noise(float2(a * 2.6 + 7.0, p.y * 0.5 - _Time.y * 0.12)));
                    q = max(lies * 1.15, floor(air * 2.0 + bay) * 0.5 * 0.30) + floor(f * 3.0 + bay) / 3.0 * 0.16;
                }
                // a light that belongs to one world goes with it as the ring passes
                float dream = WF_DreamAt(i.world);
                q *= _World < 0.5 ? 1.0 : (_World < 1.5 ? 1.0 - dream : dream);
                // (what stands up has been asked already, in its own shader, where the way each pixel of it faces is known)
                if (_At.w * _WF_Shadows > 0.5 && q > 0.01 && !WF_StandsUp(SAMPLE_TEXTURE2D_LOD(_WF_World, sampler_PointClamp, (i.world - _WF_RTWorld.xy) / _WF_RTWorld.zw + 0.5, 0).a))
                    q *= lerp(0.08, 1.0, WF_Seen(float3(i.world, 0.0), _At.xyz, dream, bay));
                // (under the sun a lamp is only a lamp; a dream has no sun over it)
                return half4(_Color.rgb * i.color.rgb * i.color.a * q * (1.0 - 0.8 * _WF_Sky.z * _WF_Sky.w * (1.0 - dream)), 1);
            }
            ENDHLSL
        }
    }
}
