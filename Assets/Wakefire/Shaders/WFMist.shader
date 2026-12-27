// A bank of mist (World/Mist.cs hangs them): a drawn picture, laid over whatever it lies on and seen through. The game's own
// sprites are cut out at half strength, because a drawn thing is there or it is not; mist is the one thing that is neither, so
// it has this. The picture's own three thicknesses and its ragged grain make the edge, so it is pixel art like the rest and
// never a blur. It parts for whoever walks through it, and takes a moment to close behind him. There is none of it in a
// dream, and none by day.
Shader "Wakefire/Mist"
{
    Properties
    {
        [PerRendererData] _MainTex ("Picture", 2D) = "white" {}
        _Color ("Tint", Color) = (1, 1, 1, 1)
    }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "IgnoreProjector"="True" "PreviewType"="Plane" }
        Cull Off ZWrite Off ZTest Always
        Blend SrcAlpha OneMinusSrcAlpha, Zero One

        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "WF2D.hlsl"

            TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
            CBUFFER_START(UnityPerMaterial)
                float4 _MainTex_ST;
                float4 _Color;
            CBUFFER_END

            float4 _WF_Walk;        // xy = where he is, zw = where he was a moment ago (World/Mist.cs)

            struct A { float4 positionOS : POSITION; float2 uv : TEXCOORD0; float4 color : COLOR; };
            struct V { float4 positionCS : SV_POSITION; float2 uv : TEXCOORD0; float4 color : COLOR; float2 world : TEXCOORD1; };

            V vert(A i)
            {
                V o;
                float3 ws = TransformObjectToWorld(i.positionOS.xyz);
                o.positionCS = TransformWorldToHClip(ws);
                o.uv = i.uv;
                o.color = i.color * _Color;
                o.world = ws.xy;
                return o;
            }

            half4 frag(V i) : SV_Target
            {
                half4 c = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv) * i.color;
                c.a *= (1.0 - WF_DreamAt(i.world)) * (1.0 - _WF_Sky.z);
                clip(c.a - 0.01);
                // how far this pixel is from the way he has just come (it lies on the ground, so north and south count for more)
                float2 p = (floor(i.world * 16.0) + 0.5) / 16.0;
                float2 a = _WF_Walk.xy, b = _WF_Walk.zw, k = float2(1.0, 1.45);
                float2 ab = (b - a) * k, ap = (p - a) * k;
                float d = length(ap - ab * saturate(dot(ap, ab) / max(dot(ab, ab), 0.0001)));
                clip(saturate((d - 0.75) / 0.9) - WF_Bayer(i.positionCS.xy));
                return c;
            }
            ENDHLSL
        }
    }
}
