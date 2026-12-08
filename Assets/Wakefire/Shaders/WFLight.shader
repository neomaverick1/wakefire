// A light drawn into the light layer: warm stepped rings (pixel-art falloff) with a little
// dither between steps, added on top of the moonlit ambient.
Shader "Wakefire/Light"
{
    Properties
    {
        _Color ("Colour", Color) = (1, 0.6, 0.3, 1)
        _Steps ("Steps", Float) = 5
        _World ("Which world it burns in (0 both, 1 waking, 2 dream)", Float) = 0
    }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" }
        Cull Off ZWrite Off ZTest Always
        Blend One One

        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "WF2D.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _Color;
                float _Steps;
                float _World;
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
                float q = floor(f * _Steps + 0.5 + (WF_Bayer(i.positionCS.xy) - 0.5) * 0.5) / _Steps;
                // a light that belongs to one world goes with it as the ring passes
                float dream = WF_DreamAt(i.world);
                q *= _World < 0.5 ? 1.0 : (_World < 1.5 ? 1.0 - dream : dream);
                // (under the sun a lamp is only a lamp; a dream has no sun over it)
                return half4(_Color.rgb * i.color.rgb * i.color.a * q * (1.0 - 0.8 * _WF_Sky.z * _WF_Sky.w * (1.0 - dream)), 1);
            }
            ENDHLSL
        }
    }
}
