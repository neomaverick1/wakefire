// The light that comes off a fire in a cut scene, laid over the picture the way a 32-bit machine did it: added to what is there.
Shader "Wakefire/CinemaLight"
{
    Properties
    {
        [PerRendererData] _MainTex ("Light", 2D) = "black" {}
        _Color ("Tint", Color) = (1,1,1,1)
    }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" "PreviewType"="Plane" }
        Cull Off ZWrite Off
        ZTest [unity_GUIZTestMode]
        Blend One One, Zero One
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex;
            struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; fixed4 color : COLOR; };
            struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; fixed4 color : COLOR; };
            V vert(A i) { V o; o.pos = UnityObjectToClipPos(i.vertex); o.uv = i.uv; o.color = i.color; return o; }
            fixed4 frag(V i) : SV_Target { return fixed4(tex2D(_MainTex, i.uv).rgb * i.color.a, 0); }
            ENDCG
        }
    }
}
