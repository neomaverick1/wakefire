// What the god is dreaming of goes over the city, and all anybody sees of it is its shadow. The figure is one of the game's own, walking on the model stage
// (World/Giants.cs); here its square is laid over the picture many times its size, its edge worked out between the pixels so that it is not made of blocks,
// and everything under it goes a tone darker. Only in the dream.
Shader "Wakefire/Giant"
{
    Properties
    {
        _Cell ("Its square of the model stage", Vector) = (0,0,0,0)
        _Dark ("How dark", Float) = 0.5
        _Flip ("It goes the other way", Float) = 0
    }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "IgnoreProjector"="True" }
        Cull Off ZWrite Off ZTest Always
        Blend DstColor Zero, Zero One

        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "WF2D.hlsl"

            TEXTURE2D(_WFModels);
            float4 _WFModels_TexelSize;
            CBUFFER_START(UnityPerMaterial)
                float4 _Cell;
                float _Dark;
                float _Flip;
            CBUFFER_END

            struct A { float4 positionOS : POSITION; float2 uv : TEXCOORD0; };
            struct V { float4 positionCS : SV_POSITION; float2 uv : TEXCOORD0; float2 world : TEXCOORD1; };

            V vert(A i)
            {
                V o;
                float3 ws = TransformObjectToWorld(i.positionOS.xyz);
                o.positionCS = TransformWorldToHClip(ws);
                o.uv = i.uv;
                o.world = ws.xy;
                return o;
            }

            float There(float2 px) { return step(0.25, SAMPLE_TEXTURE2D_LOD(_WFModels, sampler_PointClamp, (px + 0.5) * _WFModels_TexelSize.xy, 0).a); }

            half4 frag(V i) : SV_Target
            {
                clip(WF_DreamAt(i.world) - 0.5);
                float2 uv = i.uv;
                if (_Flip > 0.5) uv.x = 1.0 - uv.x;
                // (it is a long way up, and the air between is not still)
                float2 q = floor(i.world * 16.0);
                uv.x += sin(q.y * 0.045 + _Time.y * 0.9) * 0.006;
                float2 p = (_Cell.xy + uv * _Cell.zw) * _WFModels_TexelSize.zw - 0.5, c = floor(p), f = p - c;
                float a = lerp(lerp(There(c), There(c + float2(1, 0)), f.x), lerp(There(c + float2(0, 1)), There(c + float2(1, 1)), f.x), f.y);
                float k = smoothstep(0.34, 0.66, a);
                k = floor(k * 3.0 + WF_Bayer(i.positionCS.xy)) / 3.0;
                clip(k - 0.01);
                // blue goes last: it is a shadow in moonlight
                return half4(lerp(float3(1, 1, 1), float3(0.42, 0.40, 0.58), saturate(k) * _Dark), 1);
            }
            ENDHLSL
        }
    }
}
