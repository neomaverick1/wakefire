// What stands between a place and a fire. The map's walls are written down small in _WF_Walls (a texel to a quarter of a tile: how high what is there
// stands, in tiles / 8; red in the waking world, green in the dream: Render/Shades.cs). A pixel of the picture says how high above its own foot it is in
// the picture's alpha (WFSprite), so that a wall's face or the head of a statue is looked at from where it stands and not from the floor behind it.
#ifndef WF_SHADOW_INCLUDED
#define WF_SHADOW_INCLUDED

TEXTURE2D(_WF_Walls);
TEXTURE2D(_WF_World);
float4 _WF_WallsAt;      // x, y = one texel to the world's tile (both in uv), z, w = the uv of the world's origin
float4 _WF_RTWorld;      // the middle of the picture (world) and its size (world)
float _WF_Shadows;       // 1 while fires throw shadows

// How high over its own foot this pixel of the picture is, in tiles.
float WF_High(float2 world)
{
    float note = SAMPLE_TEXTURE2D_LOD(_WF_World, sampler_PointClamp, (world - _WF_RTWorld.xy) / _WF_RTWorld.zw + 0.5, 0).a;
    return note < 0.10 ? floor(floor(note * 255.0 + 0.5) * 0.5) / 3.0 : 0.0;
}

float WF_WallAt(float2 world, float dream)
{
    float4 w = SAMPLE_TEXTURE2D_LOD(_WF_Walls, sampler_PointClamp, world * _WF_WallsAt.xy + _WF_WallsAt.zw, 0);
    return (dream > 0.5 ? w.g : w.r) * 8.0;
}

// 1 where the fire can be seen from, 0 where something is in the way. P = the place (xy on the ground, z up), L = the fire (the same).
float WF_Seen(float3 P, float3 L, float dream, float bay)
{
    float3 d = L - P;
    float far = length(d.xy);
    int n = (int)clamp(ceil(far / 0.26), 2.0, 26.0);
    bool clear_ = false;                                            // (the leaning wall of a room is written down as wall: he looks out of it first)
    for (int k = 0; k < 26; k++)
    {
        if (k >= n) break;
        float t = (k + bay) / n, at = t * far;
        if (far - at < 0.42) break;                                 // (nor what the fire stands on)
        float3 p = P + d * t;
        if (WF_WallAt(p.xy, dream) > p.z + 0.05) { if (clear_ || at > 1.3) return 0.0; }
        else clear_ = true;
    }
    return 1.0;
}
#endif
