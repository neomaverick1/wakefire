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
        _Sway ("Sway in the wind (trees, bushes)", Float) = 0
        _Peek ("Thins where the walker is behind it (a ship hanging over the bed of the sea)", Float) = 0
        _Stone ("Turned to stone (0 = flesh)", Float) = 0
        _Ghost ("One of the dead: how much of its colour has gone cold (0 = alive)", Float) = 0
        _GhostFade ("A ghost thins to nothing between these heights of its picture", Vector) = (0.285, 0.40, 0, 0)
        _GhostGain ("How brightly a ghost holds what light it had", Float) = 1.1
        _GhostGold ("Gold on a ghost is still gold (0 = it has gone cold with the rest)", Float) = 0
        _GhostRim ("A cold light along a ghost's outline", Float) = 0
        [PerRendererData] _NormalTex ("Normals (rgb) and height (a)", 2D) = "bump" {}
        _HasNormal ("Has a normal map", Float) = 0
    }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "IgnoreProjector"="True" "PreviewType"="Plane" }
        Cull Off ZWrite Off ZTest Always
        Blend SrcAlpha OneMinusSrcAlpha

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
                float _Layer;
                float _Flash;
                float4 _FlashColor;
                float _Dissolve;
                float _DreamGlow;
                float _DreamKeep;
                float _Model;
                float4 _Cell;
                float _Sway;
                float _HasNormal;
                float _Stone;
                float _Peek;
                float _Ghost;
                float4 _GhostFade;
                float _GhostGain;
                float _GhostGold;
                float _GhostRim;
            CBUFFER_END
            float4 _MainTex_TexelSize;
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
            // Returned as the factor to multiply the pixel by before the light layer does its part.
            float3 FireShape(float3 n, float h, float2 world, float2 pix)
            {
                float bay = (WF_Bayer(pix) - 0.5) * 0.5;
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
                    assumed += b;
                    shaped += b * g;
                }
                return shaped / assumed;
            }

            // How near a fire this piece of ground is (0..1). Snow does not lie beside one, and the Wakefire is one.
            float WF_Warm(float2 world)
            {
                float w = 0.0;
                for (int k = 0; k < 12; k++)
                {
                    if (k >= _WF_LightCount) break;
                    float4 L = _WF_Lights[k];
                    w = max(w, saturate(1.0 - length(world - L.xy) / (L.z * 0.55)));
                }
                return w;
            }

            // A figure keeps its own colours beside a fire: the flat wash of the light layer is turned
            // down on it (the model is lit from the fire's side instead, in its own shader).
            float3 FireOnFigure(float2 world, float2 pix)
            {
                float bay = (WF_Bayer(pix) - 0.5) * 0.5;
                float3 sum = 0;
                for (int k = 0; k < 12; k++)
                {
                    if (k >= _WF_LightCount) break;
                    float4 L = _WF_Lights[k];
                    float f = saturate(1.0 - length(world - L.xy) / L.z);
                    f = f * f * (3.0 - 2.0 * f);
                    sum += _WF_LightColors[k].rgb * (max(floor(f * 5.0 + 0.5 + bay), 0.0) / 5.0);
                }
                return (_WF_Ambient.rgb + sum * 0.38) / (_WF_Ambient.rgb + sum);
            }

            TEXTURE2D(_WFModels);          // sampler_PointClamp comes with Core.hlsl
            float4 _WFModels_TexelSize;
            // A character posed on the model stage, read out of its square of the stage sheet and
            // inked: a dark line round the outside, and a line wherever one part of the body
            // passes in front of another (the sheet's alpha is depth).
            half4 ModelPixel(float2 uv, out float edge)
            {
                edge = 0;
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
                    return half4(best.rgb * float3(0.16, 0.13, 0.24) + float3(0.012, 0.010, 0.026), 1);
                }
                float nearest = min(min(a.a < 0.25 ? 1.0 : a.a, b.a < 0.25 ? 1.0 : b.a), min(c.a < 0.25 ? 1.0 : c.a, d.a < 0.25 ? 1.0 : d.a));
                float crease = step(0.030, m.a - nearest);
                return half4(m.rgb * lerp(float3(1, 1, 1), float3(0.42, 0.36, 0.52), crease), 1);
            }

            struct A { float4 positionOS : POSITION; float2 uv : TEXCOORD0; float4 color : COLOR; };
            struct V { float4 positionCS : SV_POSITION; float2 uv : TEXCOORD0; float4 color : COLOR; float2 world : TEXCOORD1; };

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
                return o;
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
                clip(c.a - 0.5);
                if (_Peek > 0.5 && _WF_Peek.w > 0.5)
                {
                    // he is behind this, and it is over him, not round him: it thins in a ring about him so he can be seen
                    float2 pd = (i.world - _WF_Peek.xy) * float2(1.0, 0.85);
                    clip(bayer - saturate((_WF_Peek.z - length(pd)) / 0.5) * 0.8);
                }
                float3 col = c.rgb;
                if (_Model > 0.5 && _WF_LightCount > 0.5) col *= FireOnFigure(i.world, i.positionCS.xy);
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
                    float gold = smoothstep(0.38, 0.58, (c.g - c.b) / max(c.g, 0.02)) * (1.0 - edge) * _GhostGold;
                    col = lerp(dead, col * 1.12, gold);
                    col = lerp(col, float3(0.62, 0.96, 0.92), edge * _GhostRim);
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
                if (_HasNormal > 0.5)
                {
                    half4 nt = SAMPLE_TEXTURE2D(_NormalTex, sampler_PointClamp, i.uv);
                    float3 n = nt.xyz * 2.0 - 1.0;
                    float open = _WF_Sky.w * (1.0 - dream);
                    if (nt.a < 0.002)
                    {
                        float2 p = floor(i.world * 16.0) / 16.0;
                        float t = _Time.y;
                        if (open * _WF_Sky.y > 0.5)
                        {
                            // the cold has it: ice the colour of the sky it stopped under, cracked where it stopped
                            float2 q = floor(i.world * 16.0);
                            float crack = step(0.955, WF_Hash2(floor((q + float2(q.y * 0.5, 0.0)) / float2(9.0, 2.0))));
                            float sheen = step(0.80, frac((q.x + q.y * 2.0) / 61.0)) * 0.05;
                            col = lerp(col, float3(0.46, 0.60, 0.74) + sheen - crack * 0.16, 0.86);
                        }
                        else
                        {
                            // the sea (marked by a zero in the height): moonlight breaking on the swell
                            float a = sin(p.x * 2.3 + sin(p.y * 1.7 + t * 0.6) * 1.4 + t * 0.9);
                            float b = sin(p.y * 5.1 - t * 1.1 + sin(p.x * 0.9 + t * 0.4) * 2.0);
                            col += step(1.55, a + b) * float3(0.10, 0.16, 0.26);
                            col *= 1.0 - step(a + b, -1.7) * 0.2;
                            // ...and rain coming down on it
                            col += WF_Rings(i.world, t) * float3(0.16, 0.20, 0.26) * _WF_Sky.x * open;
                        }
                    }
                    // flames and lit windows carry no normal: they are light, they don't take it
                    else if (dot(n, n) > 0.25)
                    {
                        float h = max(nt.a * 255.0 - 1.0, 0.0) / 24.0;
                        float3 nn = normalize(n);
                        if (_WF_LightCount > 0.5) col *= FireShape(nn, h, i.world, i.positionCS.xy);
                        // what the sky is doing lands on whatever faces the sky
                        float up = smoothstep(0.78, 0.94, nn.z) * open;
                        if (up > 0.0 && _WF_Sky.x + _WF_Sky.y > 0.01)
                        {
                            float2 q = floor(i.world * 16.0);
                            // wet stone is darker, and the rain makes rings on the flat of it
                            col *= 1.0 - 0.18 * _WF_Sky.x * up;
                            float flat = up * step(h, 0.2);
                            // puddles gather in the hollows as the rain goes on: a sheet of sky with the fires in it
                            float pud = WF_Puddle(i.world, _WF_Storm.z) * flat * _WF_Sky.x;
                            if (pud > 0.0)
                            {
                                float3 sky = lerp(float3(0.16, 0.19, 0.27), float3(0.55, 0.60, 0.72), _WF_Sky.z);
                                float3 refl = sky;
                                for (int k = 0; k < 12; k++)
                                {
                                    if (k >= _WF_LightCount) break;
                                    float4 L = _WF_Lights[k];
                                    // the fire's reflection hangs below it in the puddle, stretched, shimmering
                                    float2 d = i.world - float2(L.x, L.y - L.w * 0.9);
                                    d.x *= 2.6;
                                    float f = saturate(1.0 - length(d) / (L.z * 0.6));
                                    f *= 0.7 + 0.3 * sin(_Time.y * 7.0 + i.world.y * 9.0);
                                    refl += _WF_LightColors[k].rgb * f * f * 0.8;
                                }
                                refl += _WF_Storm.x * 0.8;
                                col = lerp(col, refl, pud * 0.85);
                            }
                            col += WF_Rings(i.world, _Time.y) * flat * float3(0.10, 0.13, 0.18) * _WF_Sky.x * (1.0 - pud);
                            // drops landing: little crowns, everywhere, every moment
                            col += WF_Splash(q, _Time.y) * flat * _WF_Sky.x * float3(0.30, 0.34, 0.42);
                            // snow lies on it: a blanket, not a speckle. Deep where it drifted and worn through in
                            // patches, with a blue shadow in the hollows and a few pixels that catch the light.
                            float2 w = i.world;
                            float drift = 0.5 + 0.5 * sin(w.x * 1.1 + sin(w.y * 0.8 + 1.3) * 1.4) * sin(w.y * 1.4 + sin(w.x * 0.7) * 1.4);
                            float grain = WF_Hash2(floor(q / 2.0));
                            // (snow sits on the tops of walls and roofs too: anything that faces up at all takes some)
                            float depth = saturate(_WF_Sky.y * 1.6 - 0.5) * max(up, smoothstep(0.45, 0.8, nn.z) * open * 0.7);
                            // worn through only where it is thin and the drift is low
                            float lie = step(grain * 0.35 + (1.0 - drift) * 0.45, depth);
                            float hollow = smoothstep(0.35, 0.75, drift);
                            float3 snow = lerp(float3(0.74, 0.80, 0.94), float3(0.96, 0.97, 1.0), hollow);
                            // the shape under it still shows a little
                            float l = dot(col, float3(0.30, 0.59, 0.11));
                            snow *= 0.86 + 0.14 * saturate(l * 1.4 + 0.3);
                            float glint = step(0.985, WF_Hash2(q + 7.0)) * hollow;
                            snow = min(snow + glint * 0.12, 1.0);
                            col = lerp(col, snow, lie);
                        }
                    }
                }
                float3 dcol = lerp(WF_DreamPalette(col) + col * _DreamGlow, col * 1.08, _DreamKeep);
                col = lerp(col, dcol, dream);
                col = lerp(col, float3(1.0, 0.55, 0.14), saturate(WF_RingAt(i.world)));
                col = lerp(col, _FlashColor.rgb, saturate(_Flash));
                return half4(col, 1);
            }
            ENDHLSL
        }
    }
}
