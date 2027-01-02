// The shadow of one thing in the light of one fire, written into the alpha of the light layer, where the fire's own shader finds it. The thing is a flat
// picture standing on its foot, turned to the fire (or running east and west, if it is a grille); for every pixel here: does the line from it to the fire
// go through the picture? A pixel says how high above its own foot it is, so a shadow bends up a wall as it should.
Shader "Wakefire/Cast"
{
    Properties
    {
        [PerRendererData] _MainTex ("Its picture", 2D) = "white" {}
        _At ("The fire (its foot, how high it burns)", Vector) = (0,0,1,0)
        _Foot ("The thing (its foot, how far off the ground; 1 = it runs east and west)", Vector) = (0,0,0,0)
        _Cell ("A figure's square of the model stage", Vector) = (0,0,0,0)
        _Piv ("A picture's foot and size, in pixels", Vector) = (8,0,16,16)
        _Reach ("How far the fire's light goes, how dark, which world", Vector) = (5,0.8,0,0)
        _Kind ("1 = a figure", Float) = 0
    }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" }
        Cull Off ZWrite Off ZTest Always
        ColorMask A
        BlendOp Max
        Blend One One

        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "WF2D.hlsl"
            #include "WFShadow.hlsl"

            TEXTURE2D(_MainTex);
            TEXTURE2D(_WFModels);
            float4 _WFModels_TexelSize;
            float4 _WF_StagePivot;
            CBUFFER_START(UnityPerMaterial)
                float4 _At;
                float4 _Foot;
                float4 _Cell;
                float4 _Piv;
                float4 _Reach;
                float _Kind;
            CBUFFER_END

            struct A { float4 positionOS : POSITION; };
            struct V { float4 positionCS : SV_POSITION; float2 world : TEXCOORD0; };

            V vert(A i)
            {
                V o;
                float3 ws = TransformObjectToWorld(i.positionOS.xyz);
                o.positionCS = TransformWorldToHClip(ws);
                o.world = ws.xy;
                return o;
            }

            half4 frag(V i) : SV_Target
            {
                float dream = WF_DreamAt(i.world);
                if (_Reach.z > 0.5) clip((_Reach.z < 1.5 ? 1.0 - dream : dream) - 0.5);
                float note = SAMPLE_TEXTURE2D_LOD(_WF_World, sampler_PointClamp, (i.world - _WF_RTWorld.xy) / _WF_RTWorld.zw + 0.5, 0).a;
                float z = WF_StandsUp(note) ? floor(WF_NoteCode(note) * 0.5) / 3.0 : 0.0;
                float3 P = float3(i.world.x, i.world.y - z, z), Q = _At.xyz;
                // (the side of a wall that is turned to us takes nothing from a fire behind it, so there is nothing to take away)
                if (WF_StandsUp(note)) clip(P.y - Q.y - 0.05);
                float2 F = _Foot.xy, n = _Foot.w > 0.5 ? float2(0.0, 1.0) : normalize(F - Q.xy);
                float a = dot(Q.xy - F, n), b = dot(P.xy - F, n);
                clip(-a * b - 0.0004);                                  // (the fire on one side of it and this place on the other)
                float t = b / (b - a);
                float3 X = P + (Q - P) * t;
                float2 s = float2(n.y, -n.x);
                if (s.x < 0.0) s = -s;
                float side = dot(X.xy - F, s), up = X.z - _Foot.z;
                clip(up + 0.02);
                float have;
                if (_Kind > 0.5)
                {
                    float2 cellPx = _Cell.zw * _WFModels_TexelSize.zw;
                    float2 suv = _WF_StagePivot.xy + float2(side, up * 0.94) * 16.0 / cellPx;
                    if (suv.x < 0.01 || suv.x > 0.99 || suv.y > 0.99) discard;
                    float2 p = (floor((_Cell.xy + suv * _Cell.zw) * _WFModels_TexelSize.zw) + 0.5) * _WFModels_TexelSize.xy;
                    have = SAMPLE_TEXTURE2D_LOD(_WFModels, sampler_PointClamp, p, 0).a - 0.25;
                }
                else
                {
                    float2 q = floor(_Piv.xy + float2(side, up) * 16.0) + 0.5;
                    if (q.x < 0.0 || q.y < 0.0 || q.x > _Piv.z || q.y > _Piv.w) discard;
                    have = SAMPLE_TEXTURE2D_LOD(_MainTex, sampler_PointClamp, q / _Piv.zw, 0).a - 0.5;
                }
                clip(have);
                // it is darkest at the foot of what throws it, and further off the light has found its way round it
                float dark = _Reach.y * saturate(1.10 - abs(b) * 0.13);
                return half4(0, 0, 0, floor(dark * 8.0 + WF_Bayer(i.positionCS.xy)) / 8.0);
            }
            ENDHLSL
        }
    }
}
