// Who wears what. Each character is a rigged body painted and dressed by code: the body's own
// skin is painted where cloth lies close, and whatever shapes the outline (helmets and crests,
// breastplates, kilts and robes, hats, hair and beards, blades, spears, shields, the lantern,
// capes) is built onto it by the Kit. Measurements come from the body itself.
using System;
using UnityEngine;

namespace Wakefire
{
    public static partial class Cast
    {
        /// <summary>The measure of a body: where its parts are at rest and how wide.</summary>
        public class Fit
        {
            public readonly Tailor t;
            public Vector3 head, neck, pelvis, chest, hc, hr, waist, trunk;
            public float crown, hw, hh, hf, hb, headMid, waistY, kneeY, ankleY, wx, hipX, deep, chestX, chestFront, chestBack, deepChest, shoulderX;

            public Fit(Tailor tailor)
            {
                t = tailor;
                head = t.At("Head"); neck = t.At("neck_01"); pelvis = t.At("pelvis"); chest = t.At("spine_03");
                bool IsHead(string b) => b == "Head";
                bool IsTrunk(string b) => b == "pelvis" || b.StartsWith("spine") || b.StartsWith("thigh");
                bool IsSpine(string b) => b.StartsWith("spine");
                // a plumb line through the body, so "along it" is simply height
                Vector3 plumb0 = new Vector3(0, 0, head.z), plumb1 = plumb0 + Vector3.up;
                crown = t.Top(IsHead);
                hh = (crown - head.y) * 0.5f;
                headMid = head.y + hh;
                hw = t.Reach(plumb0, plumb1, headMid, hh, Vector3.right, IsHead);
                hf = t.Reach(plumb0, plumb1, headMid, hh, Vector3.forward, IsHead);
                hb = t.Reach(plumb0, plumb1, headMid, hh, Vector3.back, IsHead);
                hc = new Vector3(0, headMid, head.z + (hf - hb) * 0.5f);
                hr = new Vector3(hw, hh, (hf + hb) * 0.5f);

                kneeY = t.At("calf_l").y;
                ankleY = t.At("foot_l").y;
                waistY = pelvis.y + 0.11f;
                Vector3 mid0 = new Vector3(0, 0, pelvis.z), mid1 = mid0 + Vector3.up;
                wx = t.Reach(mid0, mid1, waistY, 0.04f, Vector3.right, IsTrunk);
                float wf = t.Reach(mid0, mid1, waistY, 0.04f, Vector3.forward, IsTrunk);
                float wb = t.Reach(mid0, mid1, waistY, 0.04f, Vector3.back, IsTrunk);
                hipX = t.Reach(mid0, mid1, pelvis.y - 0.02f, 0.06f, Vector3.right, IsTrunk);
                waist = new Vector3(0, 0, pelvis.z + (wf - wb) * 0.5f);
                deep = ((wf + wb) * 0.5f + 0.02f) / (wx + 0.02f);
                chestX = t.Reach(mid0, mid1, chest.y - 0.05f, 0.07f, Vector3.right, IsSpine);
                chestFront = t.Reach(mid0, mid1, chest.y - 0.05f, 0.07f, Vector3.forward, IsSpine);
                chestBack = t.Reach(mid0, mid1, chest.y - 0.02f, 0.09f, Vector3.back, IsSpine);
                trunk = new Vector3(0, 0, pelvis.z + (chestFront - chestBack) * 0.5f);
                deepChest = ((chestFront + chestBack) * 0.5f + 0.035f) / (chestX + 0.05f);
                shoulderX = t.At("upperarm_r").x;
            }

            /// <summary>Carried by the spine, by whichever part of it is at that height.</summary>
            public Func<Vector3, BoneWeight> Spine()
            {
                int s1 = t.Index("spine_01"), s2 = t.Index("spine_02"), s3 = t.Index("spine_03");
                float lo = waistY, hi = neck.y;
                return p =>
                {
                    float k = Mathf.InverseLerp(lo, hi, p.y);
                    return k < 0.4f
                        ? new BoneWeight { boneIndex0 = s1, weight0 = 1 - k / 0.4f, boneIndex1 = s2, weight1 = k / 0.4f }
                        : new BoneWeight { boneIndex0 = s2, weight0 = 1 - (k - 0.4f) / 0.6f, boneIndex1 = s3, weight1 = (k - 0.4f) / 0.6f };
                };
            }

            /// <summary>Carried by the hips at the waist and more and more by the legs further down, so a
            /// skirt or robe swings with the stride.</summary>
            public Func<Vector3, BoneWeight> Skirt(float hemY)
            {
                int pel = t.Index("pelvis"), tl = t.Index("thigh_l"), tr = t.Index("thigh_r"), cl = t.Index("calf_l"), cr = t.Index("calf_r");
                float wy = waistY, ky = kneeY;
                return p =>
                {
                    float down = Mathf.Clamp01(Mathf.InverseLerp(wy, Mathf.Max(ky, hemY), p.y));
                    float side = Mathf.Clamp01((Mathf.Abs(p.x) - 0.015f) / 0.07f);
                    float leg = 0.8f * down * side;
                    float below = p.y < ky && hemY < ky ? Mathf.Clamp01(Mathf.InverseLerp(ky, hemY, p.y)) * 0.85f : 0f;
                    bool right = p.x > 0;
                    return new BoneWeight
                    {
                        boneIndex0 = pel, weight0 = 1 - leg,
                        boneIndex1 = right ? tr : tl, weight1 = leg * (1 - below),
                        boneIndex2 = right ? cr : cl, weight2 = leg * below,
                    };
                };
            }
        }

        static float Table(float k, params float[] pairs)
        {
            for (int i = 0; i + 3 < pairs.Length; i += 2)
                if (k <= pairs[i + 2]) return Mathf.Lerp(pairs[i + 1], pairs[i + 3], Mathf.InverseLerp(pairs[i], pairs[i + 2], k));
            return pairs[pairs.Length - 1];
        }

        static readonly Color Dark = new Color(0.07f, 0.05f, 0.07f);

        // ============================================================================ soldiers
        public class Look
        {
            public Color skin = new Color(0.78f, 0.52f, 0.36f);
            public Color tunic = new Color(0.91f, 0.87f, 0.76f);
            public Color tunicFold = new Color(0.78f, 0.72f, 0.62f);
            public Color trim = new Color(0.93f, 0.72f, 0.26f);
            public Color leather = new Color(0.36f, 0.20f, 0.12f);
            public Color bronze = new Color(0.80f, 0.54f, 0.20f);
            public Color blade = new Color(0.97f, 0.82f, 0.40f);
            public Color crest = new Color(0.86f, 0.13f, 0.12f);
            public Color cape = new Color(0.70f, 0.10f, 0.12f);
            public Color eyes = new Color(1.0f, 0.93f, 0.78f);
            public Color flame = new Color(1.0f, 0.76f, 0.28f);
            public Color shield = new Color(0.80f, 0.54f, 0.20f);
            public float crestHeight = 0.12f;
            public bool hasCape = true, hasBlade = true, hasLantern = true, hasSpear, hasShield, plateSkin;
            public bool horns, goad;             // a bull's horns on the helm; a hook under the spear's head
            public bool nightcap;                // a nightcap pulled on over the helm (the Sleeping Watch)
            public bool sun;                     // the sun on the helm: a half disc of gold over the crown, and its rays (a sentinel of the god's house)
            public bool cracked;                 // fired clay with a crack from collar to belt, and the light inside it showing through (the king's guard)
            public float shieldWide = 1f, shieldTall = 1f;   // a warden's is the size of a door
            public float metal = 1f;             // how bright the plate is: 1 polished bronze, 0 fired clay
            public bool lampLit = true;          // the lamp in his fist: burning, or out
            public float bladeMetal = 1f;        // a spearhead of bronze, or (0) of the same clay as the rest of him
            public string who;                   // his name in the list of faces: an open helm, with him in it, and not two eyes in the dark
            public bool fine;                    // Azar's own kit: the same things, with more work in them
        }

        public static void Azar(ModelActor m) => Soldier(m, new Look { fine = true, crestHeight = 0.14f });

        public static void Dur(ModelActor m) => Soldier(m, new Look
        {
            who = "captain",
            tunic = new Color(0.36f, 0.56f, 0.36f), tunicFold = new Color(0.27f, 0.45f, 0.29f), crest = new Color(0.10f, 0.09f, 0.12f),
            cape = new Color(0.16f, 0.24f, 0.20f), hasBlade = false, hasLantern = false, hasSpear = true, hasShield = true,
            shield = new Color(0.30f, 0.48f, 0.32f),
        });

        /// <summary>A Print: a spearman pressed in wet clay by the temple's seal and got up out of it. All one clay,
        /// paler where the light falls and darker in the cut; no shield, because the seal-cutter ran out of room.</summary>
        public static void PrintMan(ModelActor m) => Soldier(m, new Look
        {
            plateSkin = true, metal = 0f, skin = new Color(0.80f, 0.69f, 0.52f), bronze = new Color(0.72f, 0.60f, 0.44f),
            tunic = new Color(0.74f, 0.62f, 0.46f), tunicFold = new Color(0.56f, 0.45f, 0.32f), trim = new Color(0.86f, 0.76f, 0.58f),
            leather = new Color(0.52f, 0.41f, 0.29f), crest = new Color(0.62f, 0.50f, 0.36f), crestHeight = 0.08f, eyes = new Color(0.30f, 0.22f, 0.15f),
            blade = new Color(0.84f, 0.74f, 0.56f), flame = new Color(0.84f, 0.74f, 0.56f), bladeMetal = 0f,
            hasCape = false, hasBlade = false, hasLantern = false, hasSpear = true, hasShield = false,
        });

        public static void Sentinel(ModelActor m) => Soldier(m, new Look
        {
            plateSkin = true, tunic = new Color(0.62f, 0.40f, 0.16f), tunicFold = new Color(0.50f, 0.31f, 0.12f), trim = new Color(0.88f, 0.64f, 0.24f),
            leather = new Color(0.42f, 0.26f, 0.10f), crest = new Color(0.66f, 0.42f, 0.14f), eyes = new Color(1.0f, 0.62f, 0.16f),
            sun = true, crestHeight = 0f,
            hasCape = false, hasBlade = false, hasLantern = false, hasSpear = true, hasShield = true,
        });

        /// <summary>One of the night watch, out on his round when the city went down: Azar's own harness under a cloak
        /// the colour of the hour. Every other helm of the watch has two eyes in the dark of it. His are shut. The lamp
        /// in his fist went out forty nights ago, and he is still holding it up to see by.</summary>
        public static void NightWatch(ModelActor m) => Soldier(m, new Look
        {
            crest = new Color(0.17f, 0.21f, 0.36f), cape = new Color(0.13f, 0.17f, 0.31f), eyes = new Color(0.07f, 0.05f, 0.07f),
            hasBlade = false, hasLantern = true, lampLit = false, flame = new Color(0.21f, 0.20f, 0.22f),
            nightcap = true, crestHeight = 0f,
        });

        /// <summary>The Bronze Herdsman: the sentinels' bronze gone dark, a helm horned like the herd he keeps, and the goad.</summary>
        public static void Herdsman(ModelActor m) => Soldier(m, new Look
        {
            plateSkin = true, bronze = new Color(0.62f, 0.40f, 0.17f), tunic = new Color(0.46f, 0.28f, 0.12f), tunicFold = new Color(0.36f, 0.21f, 0.09f),
            trim = new Color(0.93f, 0.72f, 0.26f), leather = new Color(0.30f, 0.18f, 0.08f), crestHeight = 0f, eyes = new Color(1.0f, 0.52f, 0.12f),
            blade = new Color(0.95f, 0.78f, 0.36f), hasCape = false, hasBlade = false, hasLantern = false, hasSpear = true, hasShield = false, horns = true, goad = true,
        });

        /// <summary>A man of the watch: crested bronze helm, linen breastplate and kilt, plates at shoulder, forearm and shin.</summary>
        public static void Soldier(ModelActor m, Look look)
        {
            var t = new Tailor(m);
            var f = new Fit(t);
            var kit = new Kit(t);
            float hemY = f.kneeY + 0.12f;
            bool open = look.who != null;
            if (open) f.hr.x *= HeadWidth;
            var hc = f.hc + new Vector3(0, open ? 0.016f : 0.022f, open ? -0.006f : 0);
            var hr = f.hr + (open ? new Vector3(0.024f, 0.030f, 0.026f) : new Vector3(0.042f, 0.040f, 0.042f));

            // ---- the body's own paint (what shows between the pieces)
            var skin = look.plateSkin ? look.bronze : look.skin;
            float skinMetal = look.plateSkin ? look.metal : 0f;
            t.Paint((p, bone) =>
            {
                if (bone.StartsWith("spine") || bone.StartsWith("clavicle") || bone == "pelvis") return (look.tunic, 0f);
                if (bone.StartsWith("thigh")) return p.y > hemY - 0.03f ? (look.tunic, 0f) : (skin, skinMetal);
                if (bone.StartsWith("foot") || bone.StartsWith("ball")) return (look.leather, 0f);
                return (skin, skinMetal);
            });

            // ---- helmet: a bronze bowl with a T cut for the eyes and mouth, darkness behind it, two eyes in the dark
            kit.Paint(look.bronze, look.metal).On("Head");
            var inner = hr - Vector3.one * 0.016f;
            if (open)
            {
                // ---- or an open helm: a bowl to the brow, a plate down each cheek, and his face between them
                kit.Egg(hc, hr, 18, 11, -40, 90, d => !(d.z > 0.12f && Mathf.Abs(d.x) < 0.84f && d.y < 0.60f));
                kit.Paint(look.trim, look.metal).Turned(new Vector3(0, 0, hc.z), new[] { (hr.x + 0.004f, f.hc.y + 0.080f), (hr.x + 0.006f, f.hc.y + 0.108f) }, 14, hr.z / hr.x);
                kit.Paint(look.skin).Egg(f.hc, f.hr, 16, 12).Egg(f.hc + new Vector3(0, -0.16f * f.hr.y, f.hr.z * 0.96f), new Vector3(0.026f, 0.029f, 0.042f), 6, 4);
                Stance.Brow(t, f.hc + new Vector3(0, 0.0796f * f.hr.y + 0.026f, 0.8855f * f.hr.z + 0.012f), f.hc);
                m.face = Faces.Row(look.who);
                var headBone = m.Bone("Head");
                float k = HeadK(m) * 0.96f;
                m.faceHalf = f.hr.x * k * m.def.scale;
                m.Posed += (a, dt) => headBone.localScale = Vector3.one * k;
            }
            else
            {
            kit.Egg(hc, hr, 16, 9, -44, 90, d => !(d.z > 0.2f && ((Mathf.Abs(d.x) < 0.2f && d.y < 0.25f) || (Mathf.Abs(d.x) < 0.7f && d.y > -0.12f && d.y < 0.22f))));
            kit.Paint(Dark).Egg(hc, inner, 10, 6, -44, 50, null, -80, 80);
            kit.Paint(look.eyes, 0, 1);
            foreach (int s in new[] { -1, 1 })
            {
                var d = new Vector3(0.38f * s, 0.07f, 0.92f).normalized;
                var c = hc + Vector3.Scale(d, inner) + new Vector3(0, 0, 0.004f);
                kit.Face(c + new Vector3(-0.025f, -0.027f, 0), c + new Vector3(0.025f, -0.027f, 0), c + new Vector3(0.025f, 0.027f, 0), c + new Vector3(-0.025f, 0.027f, 0), Vector3.forward);
            }
            Stance.Brow(t, hc + new Vector3(0, 0.0702f * inner.y, 0.9220f * inner.z + 0.004f), hc);
            }
            // ---- (Azar's helmet: as big as the people's heads are, and it goes with them)
            if (look.fine && !open && m.def != null && !m.def.whole)
            {
                var helmBone = m.Bone("Head");
                float helm = HelmSize * m.def.heads;
                m.Posed += (a, dt) => helmBone.localScale = Vector3.one * helm;
            }

            // ---- the crest: a fin from above the brow, over the crown, down to the nape
            if (look.crestHeight > 0)
            {
                const int n = 12;
                var foot = new Vector3[n + 1];
                var top = new Vector3[n + 1];
                for (int i = 0; i <= n; i++)
                {
                    float k = i / (float)n, phi = Mathf.Lerp(56f, 216f, k) * Mathf.Deg2Rad;
                    var d = new Vector3(0, Mathf.Sin(phi), Mathf.Cos(phi));
                    foot[i] = hc + Vector3.Scale(d, hr) * 0.96f;
                    var outward = new Vector3(0, d.y / hr.y, d.z / hr.z).normalized;
                    float h = look.crestHeight * (open ? 0.62f : 1f) * Table(k, 0f, 0.45f, 0.10f, 0.95f, 0.35f, 1.0f, 0.70f, 0.80f, 1f, 0.55f);
                    top[i] = foot[i] + outward * h;
                }
                kit.Paint(look.crest).Fin(foot, top, look.fine ? 0.082f : 0.052f);
                if (look.fine)
                {
                    // the ridge it stands in, a band round the brow, and a rim to the foot of the helm (open at the front, where his face is)
                    var low = new Vector3[n + 1];
                    for (int i = 0; i <= n; i++) low[i] = foot[i] + (top[i] - foot[i]).normalized * 0.020f;
                    kit.Paint(look.bronze, look.metal).Fin(foot, low, 0.118f);
                    kit.Paint(look.trim, look.metal).Turned(new Vector3(0, 0, hc.z), new[] { (hr.x * 0.955f + 0.004f, hc.y + hr.y * 0.27f), (hr.x * 0.935f + 0.006f, hc.y + hr.y * 0.36f) }, 16, hr.z / hr.x);
                    kit.Turned(new Vector3(0, 0, hc.z), new[] { (hr.x * 0.72f + 0.006f, hc.y - hr.y * 0.695f - 0.012f), (hr.x * 0.74f + 0.010f, hc.y - hr.y * 0.695f + 0.016f) }, 16, hr.z / hr.x, 16, 344);
                }
            }
            // ---- or horns: out from the temples and up, a hand longer than a bull's
            if (look.horns)
                foreach (int s in new[] { -1, 1 })
                    kit.Paint(look.trim, 1).Tube(new[]
                    {
                        new Vector3(s * (hr.x - 0.01f), hc.y + 0.05f, hc.z), new Vector3(s * (hr.x + 0.13f), hc.y + 0.09f, hc.z + 0.01f),
                        new Vector3(s * (hr.x + 0.20f), hc.y + 0.20f, hc.z + 0.02f), new Vector3(s * (hr.x + 0.17f), hc.y + 0.33f, hc.z + 0.03f),
                    }, new[] { 0.044f, 0.038f, 0.026f, 0.006f }, 6);

            // ---- or the sun: a half disc standing across the crown, ear to ear, and seven rays out of its rim
            if (look.sun)
            {
                var sun = hc + new Vector3(0, 0.004f, -0.012f);
                float rx = hr.x + 0.13f, ry = hr.y + 0.13f;
                kit.Paint(look.trim, 1).On("Head").Egg(sun, new Vector3(rx, ry, 0.022f), 18, 8, -8, 90);
                for (int r = 0; r < 7; r++)
                {
                    float phi = Mathf.Lerp(-72f, 72f, r / 6f) * Mathf.Deg2Rad;
                    var d = new Vector3(Mathf.Sin(phi), Mathf.Cos(phi), 0);
                    var at = sun + new Vector3(d.x * rx, d.y * ry, 0) * 0.93f;
                    kit.Tube(new[] { at, at + d * (r % 2 == 0 ? 0.20f : 0.13f) }, new[] { 0.032f, 0.005f }, 5);
                }
            }
            // ---- or a nightcap, pulled on over the helm: wool, in bands, fallen over to one side, and a bobble on the end of it
            if (look.nightcap)
            {
                Color wool = new Color(0.95f, 0.93f, 0.86f), band = new Color(0.30f, 0.42f, 0.82f);
                var tip = new Vector3(hr.x + 0.24f, hc.y - 0.02f, hc.z - 0.01f);
                kit.On("Head").Stain(p => Mathf.Repeat((p.y - hc.y) * 11f + Mathf.Max(0f, p.x - hr.x * 0.3f) * 9f, 1f) < 0.36f ? band : (Color?)null);
                kit.Paint(wool).Egg(hc + new Vector3(0, hr.y * 0.30f, 0), new Vector3(hr.x * 1.07f, hr.y * 0.86f, hr.z * 1.07f), 12, 7, 8, 90);
                kit.Tube(new[] { hc + new Vector3(0, hr.y * 0.95f, 0), hc + new Vector3(hr.x * 0.70f, hr.y * 1.50f, 0), hc + new Vector3(hr.x * 1.50f, hr.y * 1.20f, 0), tip },
                    new[] { hr.x * 0.82f, hr.x * 0.58f, hr.x * 0.38f, 0.034f }, 8);
                kit.Stain(null);
                kit.Paint(wool).Egg(tip + new Vector3(0.01f, -0.045f, 0), Vector3.one * 0.062f, 7, 5);
                kit.Paint(band).Turned(new Vector3(0, 0, hc.z), new[] { (hr.x * 1.09f, hc.y + hr.y * 0.10f), (hr.x * 1.10f, hc.y + hr.y * 0.26f) }, 14, hr.z / hr.x);       // (the turned-up edge of it)
            }

            // ---- breastplate of stiffened linen: broad at the chest, drawn in at the waist, a strap across it
            kit.On(f.Spine());
            Vector2 strapA = new Vector2(f.shoulderX * 0.8f, f.neck.y - 0.04f), strapB = new Vector2(-f.wx - 0.02f, f.waistY);
            Vector2 strapDir = (strapB - strapA).normalized;
            kit.Stain(p =>
            {
                var q = new Vector2(p.x, p.y) - strapA;
                return Mathf.Abs(q.x * strapDir.y - q.y * strapDir.x) < 0.034f ? look.leather : (Color?)null;
            });
            kit.Paint(look.tunic, look.plateSkin ? look.metal : 0).Turned(f.trunk, new[]
            {
                (f.wx + 0.030f, f.waistY + 0.02f), (f.wx + 0.050f, f.waistY + 0.12f), (f.chestX + 0.050f, f.chest.y - 0.10f),
                (f.chestX + 0.062f, f.chest.y - 0.01f), (f.chestX + 0.036f, f.neck.y - 0.055f), (0.085f, f.neck.y - 0.012f),
            }, 16, f.deepChest);
            kit.Stain(null);
            kit.Paint(look.bronze, look.metal).On("spine_03").Egg(new Vector3(0.025f, f.chest.y - 0.045f, f.trunk.z + (f.chestX + 0.062f) * f.deepChest), new Vector3(0.078f, 0.078f, 0.03f), 10, 5);

            Limbs(kit, t, skin, skinMetal, look.bronze, look.leather, true, null, 1f, look.metal);

            // ---- (Azar's: a bronze cap on each shoulder, and the two gold pins his cape hangs from)
            if (look.fine)
            {
                foreach (string side in new[] { "_l", "_r" })
                {
                    Vector3 sh = t.At("upperarm" + side), el = t.At("lowerarm" + side);
                    kit.On("upperarm" + side).Paint(look.bronze, look.metal).Egg(Vector3.Lerp(sh, el, 0.10f) + new Vector3(0, 0.028f, 0), new Vector3(0.078f, 0.056f, 0.082f), 8, 5);
                    kit.Paint(look.trim, look.metal).Egg(Vector3.Lerp(sh, el, 0.10f) + new Vector3(0, 0.002f, 0), new Vector3(0.082f, 0.016f, 0.086f), 8, 3);
                }
                foreach (int s in new[] { -1, 1 })
                    kit.On("spine_03").Paint(look.trim, 1).Egg(new Vector3(s * f.shoulderX * 0.70f, f.neck.y - 0.045f, f.trunk.z + (f.chestX + 0.04f) * f.deepChest), new Vector3(0.036f, 0.036f, 0.018f), 8, 4);
            }

            // ---- (a clay guard's: the crack it was fired with, collar to belt, and a branch of it up to the shoulder; what is in it is the light its eyes are)
            if (look.cracked)
            {
                float top = f.neck.y - 0.055f, bot = f.waistY + 0.045f;
                float zTop = f.trunk.z + (f.chestX + 0.04f) * f.deepChest + 0.010f, zBot = f.waist.z + (f.wx + 0.03f) * f.deep + 0.014f;
                var crack = new[] { (-0.095f, 0f), (0.010f, 0.26f), (-0.060f, 0.50f), (0.070f, 0.74f), (0.005f, 1f) };
                Vector3 At((float x, float k) c) => new Vector3(c.x, Mathf.Lerp(top, bot, c.k), Mathf.Lerp(zTop, zBot, c.k));
                kit.On(f.Spine()).Paint(look.eyes, 0, 1);
                for (int i = 0; i < crack.Length - 1; i++) kit.Tube(new[] { At(crack[i]), At(crack[i + 1]) }, new[] { 0.034f, 0.034f }, 4);
                kit.Tube(new[] { At(crack[1]), At((0.105f, 0.07f)) + new Vector3(0, 0, -0.012f) }, new[] { 0.028f, 0.020f }, 4);
            }

            // ---- kilt of linen strips: swings with the thighs, hemmed in gold
            kit.On(f.Skirt(hemY));
            float r0 = f.wx + 0.02f, r1 = Mathf.Max(f.hipX, f.wx) + 0.05f, r2 = r1 * 1.22f + 0.025f, r3 = r1 * 1.42f + 0.04f;
            float y1 = Mathf.Lerp(f.waistY, hemY, 0.3f), y2 = Mathf.Lerp(f.waistY, hemY, 0.68f);
            var waist = f.waist;
            kit.Stain(p => Mathf.FloorToInt((Mathf.Atan2(p.x, p.z - waist.z) + Mathf.PI) / (Mathf.PI * 2f) * 16f + 0.5f) % 2 == 0 ? look.tunicFold : (Color?)null);
            kit.Paint(look.tunic, look.plateSkin ? look.metal : 0).Turned(waist, new[] { (r0, f.waistY + 0.03f), (r1, y1), (r2, y2), (r3, hemY + 0.04f) }, 16, f.deep);
            kit.Stain(null);
            kit.Paint(look.trim, look.plateSkin ? look.metal : 0).Turned(waist, new[] { (r3, hemY + 0.04f), (r3 + 0.014f, hemY) }, 16, f.deep);
            if (look.fine) kit.Paint(look.crest).Turned(waist, new[] { (Mathf.Lerp(r2, r3, 0.55f) + 0.006f, hemY + 0.095f), (r3 + 0.006f, hemY + 0.042f) }, 16, f.deep);      // (a red band above the gold)

            // ---- belt and buckle
            kit.Paint(look.leather).On("pelvis", "spine_01", 0.5f);
            kit.Turned(waist, new[] { (r0 + 0.02f, f.waistY - 0.035f), (r0 + 0.036f, f.waistY + 0.005f), (r0 + 0.02f, f.waistY + 0.045f) }, 16, f.deep);
            kit.Paint(look.bronze, look.metal).Egg(waist + new Vector3(0, f.waistY + 0.005f, (r0 + 0.036f) * f.deep), new Vector3(0.046f, 0.046f, 0.022f), 8, 4);

            // ---- the khopesh, in the right fist: blade out past the thumb, edge towards the knuckles
            Grip(t, "_r", out var grip, out var fingers, out var across, out var palm);
            if (look.hasBlade)
            {
                // carried the way a tired man carries a blade: tipped forward and down out of the fist, not held square
                const float tip = 28f * Mathf.Deg2Rad;
                Vector3 along = across * Mathf.Cos(tip) + fingers * Mathf.Sin(tip), edge = fingers * Mathf.Cos(tip) - across * Mathf.Sin(tip);
                var bk = new Kit(t);
                bk.On("hand_r").Frame(grip, along, edge, palm);
                bk.Paint(look.leather).Ribbon(new[] { new Vector2(-0.12f, 0), new Vector2(0.03f, 0) }, new[] { 0.042f, 0.042f }, 0.042f);
                bk.Paint(look.bronze, look.metal).Box(new Vector3(-0.145f, 0, 0), new Vector3(0.055f, 0.066f, 0.06f));
                bk.Paint(look.blade, 1).Ribbon(
                    new[] { new Vector2(0.03f, 0), new Vector2(0.21f, 0), new Vector2(0.32f, 0.03f), new Vector2(0.43f, 0.09f), new Vector2(0.54f, 0.15f), new Vector2(0.65f, 0.178f), new Vector2(0.75f, 0.162f), new Vector2(0.82f, 0.118f) },
                    new[] { 0.07f, 0.07f, 0.085f, 0.105f, 0.11f, 0.10f, 0.078f, 0.04f }, 0.05f);
                bk.Frame();
                m.props["blade"] = bk.Wear("Blade").transform;
                var handBone = m.Bone("hand_r");
                Vector3 Mark(Vector3 p) => handBone.InverseTransformPoint(t.rig.TransformPoint(t.FromTailor(p)));
                m.marks["blade0"] = (handBone, Mark(grip + along * 0.10f));
                m.marks["blade1"] = (handBone, Mark(grip + along * 0.84f + edge * 0.13f));
                Trail.Make(m);
                // and through his belt, down the left hip with the hook of it behind him, for when he needs both hands
                if (look.hasLantern)
                {
                    var wk = new Kit(t);
                    wk.On("pelvis").Frame(new Vector3(-(f.hipX + 0.085f), f.waistY + 0.03f, f.waist.z - 0.02f), new Vector3(-0.10f, -0.90f, -0.42f).normalized, new Vector3(0, -0.42f, 0.90f), Vector3.left);
                    wk.Paint(look.leather).Ribbon(new[] { new Vector2(-0.12f, 0), new Vector2(0.03f, 0) }, new[] { 0.042f, 0.042f }, 0.042f);
                    wk.Paint(look.bronze, look.metal).Box(new Vector3(-0.145f, 0, 0), new Vector3(0.055f, 0.066f, 0.06f));
                    wk.Paint(look.blade, 1).Ribbon(
                    new[] { new Vector2(0.03f, 0), new Vector2(0.21f, 0), new Vector2(0.32f, 0.03f), new Vector2(0.43f, 0.09f), new Vector2(0.54f, 0.15f), new Vector2(0.65f, 0.178f), new Vector2(0.75f, 0.162f), new Vector2(0.82f, 0.118f) },
                    new[] { 0.07f, 0.07f, 0.085f, 0.105f, 0.11f, 0.10f, 0.078f, 0.04f }, 0.05f);
                    wk.Frame();
                    m.props["belted"] = wk.Wear("Belted").transform;
                    m.props["belted"].gameObject.SetActive(false);
                    var hips = m.Bone("pelvis");
                    m.marks["belt"] = (hips, hips.InverseTransformPoint(t.rig.TransformPoint(t.FromTailor(new Vector3(f.hipX + 0.09f, f.waistY - 0.02f, f.waist.z - 0.03f)))));
                }
            }
            // ---- or a spear, held along the arm: upright at a guard's side, levelled when the arm comes up
            if (look.hasSpear)
            {
                kit.On("hand_r").Frame(grip, across, fingers, palm);
                kit.Paint(look.leather).Ribbon(new[] { new Vector2(0, -1.02f), new Vector2(0, 0.78f) }, new[] { 0.04f, 0.04f }, 0.04f);
                kit.Paint(look.blade, look.bladeMetal).Ribbon(new[] { new Vector2(0, -1.02f), new Vector2(0, -1.10f), new Vector2(0, -1.22f), new Vector2(0, -1.34f) }, new[] { 0.05f, 0.11f, 0.08f, 0.012f }, 0.035f);
                // an ox-goad has a hook under the point, for turning a bull's head
                if (look.goad)
                    kit.Paint(look.blade, 1).Ribbon(new[] { new Vector2(0.01f, -1.04f), new Vector2(0.10f, -1.09f), new Vector2(0.15f, -1.00f), new Vector2(0.11f, -0.92f) }, new[] { 0.045f, 0.045f, 0.035f, 0.008f }, 0.03f);
                kit.Frame();
            }
            kit.Wear("Kit");

            // ---- a round shield on the left forearm (Azar carries his once he has won it)
            if (look.hasShield || look.hasLantern)
            {
                Vector3 el = t.At("lowerarm_l"), wr = t.At("hand_l");
                var sk = new Kit(t);
                var c = Vector3.Lerp(el, wr, 0.55f) + new Vector3(0, 0.075f, 0);
                bool mirror = !look.hasShield;                    // Azar's is the Bronze Mirror: bright as a lamp
                var face = mirror ? new Color(0.98f, 0.90f, 0.62f) : look.shield;
                sk.On("lowerarm_l");
                float sw = look.shieldWide, st = look.shieldTall;
                sk.Stain(p => (new Vector2((p.x - c.x) / sw, (p.z - c.z) / st)).magnitude > 0.25f ? look.bronze : (Color?)null);
                sk.Paint(face, mirror ? 1 : look.metal).Egg(c, new Vector3(0.31f * sw, 0.06f, 0.31f * st), 14, 5, 0, 90);
                sk.Stain(null);
                sk.Paint(look.bronze, look.metal).Egg(c + new Vector3(0, 0.05f, 0), new Vector3(0.07f, 0.04f, 0.07f), 8, 4, 0, 90);
                sk.Paint(look.leather).Egg(c, new Vector3(0.30f * sw, 0.02f, 0.30f * st), 12, 3, -90, 0);
                var shield = sk.Wear("Shield");
                m.props["shield"] = shield.transform;
                if (mirror) shield.gameObject.SetActive(false);
            }

            // ---- the Wakefire, swinging from the left fist
            if (look.hasLantern)
            {
                Grip(t, "_l", out var lgrip, out _, out _, out _);
                var lk = new Kit();
                float s = m.def.scale;
                lk.Paint(look.bronze, 1).Box(new Vector3(0, -0.05f, 0) * s, new Vector3(0.024f, 0.10f, 0.024f) * s);
                lk.Turned(Vector3.zero, new[] { (0.0f, -0.085f * s), (0.085f * s, -0.13f * s) }, 8);
                lk.Paint(look.flame, 0, look.lampLit ? 1 : 0).Turned(Vector3.zero, new[] { (0.062f * s, -0.13f * s), (0.072f * s, -0.20f * s), (0.062f * s, -0.27f * s) }, 8);
                lk.Paint(look.bronze, 1).Turned(Vector3.zero, new[] { (0.085f * s, -0.27f * s), (0.065f * s, -0.305f * s), (0.0f, -0.305f * s) }, 8);
                // (and the bars of its cage, which the flame stands behind)
                if (look.fine) for (int b = 0; b < 4; b++) { float an = (45f + b * 90f) * Mathf.Deg2Rad; lk.Box(new Vector3(Mathf.Cos(an) * 0.080f, -0.20f, Mathf.Sin(an) * 0.080f) * s, new Vector3(0.014f, 0.15f, 0.014f) * s); }
                var lantern = lk.Loose("Lantern", m.anchor);
                var dangle = lantern.gameObject.AddComponent<Dangle>();
                dangle.actor = m;
                dangle.hand = m.Bone("hand_l");
                dangle.grip = dangle.hand.InverseTransformPoint(t.rig.TransformPoint(t.FromTailor(lgrip)));
                dangle.length = 0.2f * s;
                m.props["lantern"] = lantern.transform;
            }

            // ---- the cape, pinned across the back of the shoulders
            if (look.hasCape)
            {
                float y = f.neck.y - 0.02f, z = f.trunk.z - (f.chestX + 0.05f) * f.deepChest - 0.02f;
                float wide = look.fine ? 1.14f : 0.95f;        // (Azar's is a hand wider than his shoulders: its red shows either side of him from the front)
                Cape.Make(m, t, look.cape, new Vector3(-f.shoulderX * wide, y, z), new Vector3(f.shoulderX * wide, y, z), 1.0f, look.fine ? 1.06f : 0.80f,
                    belt: new Vector3(0, f.waistY + 0.02f, f.waist.z - (f.wx + 0.06f) * f.deep - 0.045f));
            }
        }

        /// <summary>Arms and legs with some meat on them: upper arms, fists, thighs; plated (or sleeved) at
        /// shoulder, forearm, knee and shin when armoured.</summary>
        static void Limbs(Kit kit, Tailor t, Color skin, float skinMetal, Color plate, Color shoe, bool armoured, Color? sleeve = null, float build = 1f, float plateMetal = 1f)
        {
            foreach (string side in new[] { "_l", "_r" })
            {
                Vector3 sh = t.At("upperarm" + side), el = t.At("lowerarm" + side), wr = t.At("hand" + side), fi = t.At("middle_01" + side);
                float s = Mathf.Sign(sh.x), upper = Mathf.Abs(el.x - sh.x), fore = Mathf.Abs(wr.x - el.x);
                if (sleeve.HasValue) kit.Paint(sleeve.Value); else kit.Paint(skin, skinMetal);
                kit.On("upperarm" + side).Egg(Vector3.Lerp(sh, el, 0.48f), new Vector3(upper * 0.56f, 0.068f * build, 0.072f * build), 10, 6);
                if (armoured)
                {
                    kit.Paint(plate, plateMetal).On("clavicle" + side, "upperarm" + side, 0.5f).Egg(sh + new Vector3(s * 0.012f, 0.032f, 0), new Vector3(0.105f, 0.086f, 0.11f), 10, 5, -8, 90);
                    kit.Paint(plate, plateMetal).On("lowerarm" + side).Egg(Vector3.Lerp(el, wr, 0.52f), new Vector3(fore * 0.45f, 0.064f, 0.066f), 10, 6);
                }
                else kit.Paint(skin, skinMetal).On("lowerarm" + side).Egg(Vector3.Lerp(el, wr, 0.5f), new Vector3(fore * 0.52f, 0.054f * build, 0.056f * build), 8, 5);
                kit.Paint(skin, skinMetal).On("hand" + side).Egg(wr + (fi - wr).normalized * 0.075f, Vector3.one * 0.056f, 8, 5);

                Vector3 hip = t.At("thigh" + side), kn = t.At("calf" + side), an = t.At("foot" + side), ba = t.At("ball" + side);
                float thigh = hip.y - kn.y, shin = kn.y - an.y;
                kit.Paint(skin, skinMetal).On("thigh" + side).Egg(Vector3.Lerp(hip, kn, 0.5f), new Vector3(0.088f * build, thigh * 0.56f, 0.096f * build), 10, 6);
                if (armoured)
                {
                    kit.Paint(plate, plateMetal).On("calf" + side).Egg(Vector3.Lerp(kn, an, 0.45f) + new Vector3(0, 0, 0.006f), new Vector3(0.073f, shin * 0.53f, 0.084f), 10, 6);
                    kit.Egg(kn + new Vector3(0, 0.005f, 0.045f), new Vector3(0.058f, 0.064f, 0.05f), 8, 5);
                }
                else kit.Paint(skin, skinMetal).On("calf" + side).Egg(Vector3.Lerp(kn, an, 0.42f), new Vector3(0.064f * build, shin * 0.52f, 0.072f * build), 8, 5);
                kit.Paint(shoe).On("foot" + side).Egg(Vector3.Lerp(an, ba, 0.6f) + new Vector3(0, -0.012f, 0.012f), new Vector3(0.06f, 0.05f, 0.135f), 8, 5);
            }
        }

        // ============================================================================ townsfolk
        public class Folk
        {
            public string who;                   // his name in the list: his face (Faces) and his way of standing (Ways) go by it
            public Color skin = new Color(0.80f, 0.56f, 0.40f);
            public Color hair = new Color(0.20f, 0.13f, 0.09f);
            public Color tunic = new Color(0.78f, 0.42f, 0.24f);
            public Color fold = new Color(0.62f, 0.31f, 0.17f);
            public Color sash = new Color(0.36f, 0.20f, 0.12f);
            public Color hat = new Color(0.86f, 0.80f, 0.62f);
            public Color shoe = new Color(0.36f, 0.20f, 0.12f);
            public float hem = 0.45f;            // how far the robe comes down between knee (0) and ankle (1); negative is above the knee
            public string top;                   // scarf, bald, veil, strawhat, tallcap, headband, curls, kidhelm, crown
            public bool beard, longBeard, longHair, apron, sleeves = true, gold;
            public string beardStyle;            // stepped: square, in bands
            public Color beardColour = new Color(0.20f, 0.13f, 0.09f);
            public float headScale = 1.2f, build = 1f;      // heads a touch large, so a face reads at this size
        }

        static readonly Color Warm = new Color(0.82f, 0.58f, 0.42f), Tan = new Color(0.72f, 0.48f, 0.32f), Deep = new Color(0.50f, 0.32f, 0.22f);

        public static readonly System.Collections.Generic.Dictionary<string, Folk> People = new System.Collections.Generic.Dictionary<string, Folk>
        {
            { "baker", new Folk { skin = Warm, hair = new Color(0.78f, 0.72f, 0.56f), tunic = new Color(0.96f, 0.58f, 0.22f), fold = new Color(0.73f, 0.44f, 0.17f), top = "kerchief", hat = new Color(0.96f, 0.94f, 0.88f), apron = true, longHair = true, build = 1.18f, hem = 0.7f } },
            { "potter", new Folk { skin = Tan, hair = new Color(0.60f, 0.59f, 0.64f), tunic = new Color(0.36f, 0.70f, 0.34f), fold = new Color(0.27f, 0.53f, 0.26f), top = "fez", beard = true, beardColour = new Color(0.66f, 0.65f, 0.70f), hem = 0.1f, hat = new Color(0.58f, 0.15f, 0.19f), sash = new Color(0.96f, 0.78f, 0.28f) } },
            { "oracle", new Folk { skin = Warm, hair = new Color(0.43f, 0.27f, 0.66f), tunic = new Color(0.76f, 0.64f, 0.96f), fold = new Color(0.58f, 0.49f, 0.73f), top = "hood", hat = new Color(0.58f, 0.36f, 0.84f), sash = new Color(0.96f, 0.78f, 0.28f), longHair = true, hem = 0.9f } },
            { "fisher", new Folk { skin = Deep, hair = new Color(0.18f, 0.13f, 0.11f), tunic = new Color(0.42f, 0.64f, 0.96f), fold = new Color(0.32f, 0.49f, 0.73f), top = "strawhat", hat = new Color(0.80f, 0.66f, 0.34f), beard = true, hem = -0.3f, sleeves = false } },
            { "priest", new Folk { skin = Warm, hair = new Color(0.86f, 0.84f, 0.90f), tunic = new Color(0.96f, 0.94f, 0.88f), fold = new Color(0.73f, 0.71f, 0.67f), top = "tallcap", hat = new Color(0.96f, 0.94f, 0.88f), beard = true, longBeard = true, beardColour = new Color(0.90f, 0.88f, 0.94f), sash = new Color(0.93f, 0.72f, 0.26f), gold = true, hem = 0.95f, beardStyle = "stepped" } },
            { "sleeper_a", new Folk { skin = Tan, hair = new Color(0.14f, 0.09f, 0.06f), tunic = new Color(0.86f, 0.22f, 0.18f), fold = new Color(0.65f, 0.17f, 0.14f), top = "topknot", hat = new Color(0.96f, 0.78f, 0.28f), hem = 0.0f } },
            { "sleeper_b", new Folk { skin = Warm, hair = new Color(0.29f, 0.20f, 0.12f), tunic = new Color(0.36f, 0.70f, 0.34f), fold = new Color(0.27f, 0.53f, 0.26f), beard = true, beardColour = new Color(0.29f, 0.20f, 0.12f), hem = 0.3f, build = 1.12f, top = "bighair" } },
            { "sleeper_c", new Folk { skin = Deep, hair = new Color(0.10f, 0.06f, 0.05f), tunic = new Color(0.18f, 0.62f, 0.62f), fold = new Color(0.14f, 0.47f, 0.47f), top = "ponytail", hem = -0.2f, hat = new Color(0.96f, 0.78f, 0.28f) } },
            { "captain_child", new Folk { skin = Warm, hair = new Color(0.23f, 0.14f, 0.09f), tunic = new Color(0.78f, 0.25f, 0.25f), fold = new Color(0.63f, 0.16f, 0.18f), top = "kidhelm", hem = -0.5f, headScale = 1.34f } },
            // ---- the Hill of Sleepers: the dead (drawn pale and thin by their material), and three living thieves
            { "namtar", new Folk { skin = Tan, hair = new Color(0.62f, 0.62f, 0.66f), tunic = new Color(0.86f, 0.86f, 0.80f), fold = new Color(0.65f, 0.65f, 0.61f), top = "fez", beard = true, beardColour = new Color(0.70f, 0.70f, 0.74f), sash = new Color(0.17f, 0.23f, 0.52f), hem = 0.95f, hat = new Color(0.64f, 0.64f, 0.68f), beardStyle = "stepped" } },
            { "gran", new Folk { skin = Warm, hair = new Color(0.92f, 0.92f, 0.94f), tunic = new Color(0.58f, 0.15f, 0.19f), fold = new Color(0.44f, 0.11f, 0.14f), top = "hood", hat = new Color(0.76f, 0.64f, 0.96f), longHair = true, sash = new Color(0.93f, 0.72f, 0.26f), hem = 0.92f, build = 0.94f, headScale = 1.14f } },
            { "belu", new Folk { skin = Deep, hair = new Color(0.88f, 0.87f, 0.90f), tunic = new Color(0.96f, 0.78f, 0.28f), fold = new Color(0.73f, 0.59f, 0.21f), top = "widehat", hat = new Color(0.80f, 0.66f, 0.34f), beard = true, longBeard = true, beardColour = new Color(0.90f, 0.89f, 0.92f), hem = 0.35f, sash = new Color(0.58f, 0.15f, 0.19f) } },
            { "poet", new Folk { skin = Warm, hair = new Color(0.16f, 0.12f, 0.14f), tunic = new Color(0.76f, 0.64f, 0.96f), fold = new Color(0.58f, 0.49f, 0.73f), top = "wreath", longHair = true, sash = new Color(0.93f, 0.72f, 0.26f), hem = 0.6f, build = 0.92f, hat = new Color(0.36f, 0.70f, 0.34f) } },
            { "herald", new Folk { skin = Tan, hair = new Color(0.14f, 0.10f, 0.10f), tunic = new Color(0.24f, 0.40f, 0.82f), fold = new Color(0.18f, 0.30f, 0.62f), top = "cone", hat = new Color(0.24f, 0.40f, 0.82f), beard = true, longBeard = true, beardColour = new Color(0.14f, 0.10f, 0.10f), sash = new Color(0.96f, 0.78f, 0.28f), gold = true, hem = 0.95f } },
            { "servant", new Folk { skin = Tan, hair = new Color(0.14f, 0.10f, 0.10f), tunic = new Color(0.96f, 0.94f, 0.88f), fold = new Color(0.73f, 0.71f, 0.67f), top = "bald", sash = new Color(0.86f, 0.22f, 0.18f), hem = -0.15f, sleeves = false } },
            // ---- the dead at home
            { "t_sweeper", new Folk { skin = Warm, hair = new Color(0.34f, 0.24f, 0.20f), tunic = new Color(0.72f, 0.84f, 0.96f), fold = new Color(0.55f, 0.64f, 0.73f), top = "kerchief", hat = new Color(0.42f, 0.64f, 0.96f), apron = true, longHair = true, hem = 0.8f } },
            { "t_shepherd", new Folk { skin = Deep, hair = new Color(0.72f, 0.70f, 0.68f), tunic = new Color(0.93f, 0.86f, 0.68f), fold = new Color(0.71f, 0.65f, 0.52f), top = "hood", hat = new Color(0.54f, 0.35f, 0.20f), beard = true, beardColour = new Color(0.76f, 0.74f, 0.72f), hem = 0.1f, sleeves = false } },
            { "t_proud", new Folk { skin = Tan, hair = new Color(0.12f, 0.09f, 0.10f), tunic = new Color(0.58f, 0.15f, 0.19f), fold = new Color(0.44f, 0.11f, 0.14f), top = "turban", hat = new Color(0.96f, 0.78f, 0.28f), beard = true, longBeard = true, beardColour = new Color(0.12f, 0.09f, 0.10f), sash = new Color(0.86f, 0.22f, 0.18f), gold = true, hem = 0.95f, build = 1.05f, beardStyle = "stepped" } },
            { "t_wife", new Folk { skin = Warm, hair = new Color(0.80f, 0.78f, 0.80f), tunic = new Color(0.97f, 0.64f, 0.72f), fold = new Color(0.74f, 0.49f, 0.55f), top = "buns", hat = new Color(0.90f, 0.66f, 0.70f), longHair = true, sash = new Color(0.93f, 0.72f, 0.26f), hem = 0.92f, build = 0.96f } },
            { "t_husband", new Folk { skin = Tan, hair = new Color(0.70f, 0.69f, 0.72f), tunic = new Color(0.68f, 0.82f, 0.38f), fold = new Color(0.52f, 0.62f, 0.29f), top = "bald", beard = true, beardColour = new Color(0.74f, 0.73f, 0.76f), hem = 0.5f, build = 1.15f } },
            { "t_rich", new Folk { skin = Warm, hair = new Color(0.14f, 0.10f, 0.12f), tunic = new Color(0.58f, 0.36f, 0.84f), fold = new Color(0.44f, 0.27f, 0.64f), top = "turban", hat = new Color(0.58f, 0.36f, 0.84f), beard = true, longBeard = true, beardColour = new Color(0.14f, 0.10f, 0.12f), sash = new Color(0.96f, 0.78f, 0.28f), gold = true, hem = 0.97f, build = 1.3f } },
            { "t_knocker", new Folk { skin = Tan, hair = new Color(0.22f, 0.15f, 0.10f), tunic = new Color(0.96f, 0.78f, 0.28f), fold = new Color(0.73f, 0.59f, 0.21f), top = "bighair", hem = 0.2f, build = 0.95f } },
            { "t_scribe", new Folk { skin = Warm, hair = new Color(0.60f, 0.59f, 0.62f), tunic = new Color(0.93f, 0.86f, 0.68f), fold = new Color(0.71f, 0.65f, 0.52f), top = "topknot", beard = true, beardColour = new Color(0.64f, 0.63f, 0.66f), sash = new Color(0.22f, 0.30f, 0.66f), hem = 0.9f, build = 0.9f, hat = new Color(0.86f, 0.22f, 0.18f) } },
            { "t_listener", new Folk { skin = Warm, hair = new Color(0.92f, 0.92f, 0.94f), tunic = new Color(0.26f, 0.52f, 0.40f), fold = new Color(0.20f, 0.40f, 0.30f), top = "kerchief", hat = new Color(0.66f, 0.86f, 0.74f), longHair = true, hem = 0.92f, build = 0.94f, headScale = 1.14f } },
            { "t_watchman", new Folk { skin = Deep, hair = new Color(0.74f, 0.73f, 0.74f), tunic = new Color(0.86f, 0.22f, 0.18f), fold = new Color(0.65f, 0.17f, 0.14f), top = "feather", hat = new Color(0.96f, 0.78f, 0.28f), beard = true, beardColour = new Color(0.78f, 0.77f, 0.78f), hem = 0.0f, sleeves = false, build = 1.12f, sash = new Color(0.86f, 0.22f, 0.18f) } },
            { "robber", new Folk { skin = Tan, hair = new Color(0.12f, 0.09f, 0.08f), tunic = new Color(0.34f, 0.30f, 0.36f), fold = new Color(0.26f, 0.23f, 0.27f), top = "hood", hat = new Color(0.17f, 0.15f, 0.19f), beard = true, beardColour = new Color(0.12f, 0.09f, 0.08f), sash = new Color(0.58f, 0.46f, 0.28f), hem = -0.1f } },
            { "robber_b", new Folk { skin = Deep, hair = new Color(0.10f, 0.07f, 0.06f), tunic = new Color(0.54f, 0.35f, 0.20f), fold = new Color(0.41f, 0.27f, 0.15f), top = "kerchief", hat = new Color(0.86f, 0.22f, 0.18f), sash = new Color(0.58f, 0.46f, 0.28f), hem = -0.25f, sleeves = false, build = 1.2f } },
            { "shade", new Folk { skin = new Color(0.50f, 0.58f, 0.62f), hair = new Color(0.20f, 0.24f, 0.30f), tunic = new Color(0.26f, 0.32f, 0.40f), fold = new Color(0.18f, 0.22f, 0.30f), top = "veil", hat = new Color(0.22f, 0.27f, 0.36f), sash = new Color(0.14f, 0.17f, 0.24f), longHair = true, hem = 1.0f, build = 0.9f } },
            { "king", new Folk { skin = Tan, hair = new Color(0.10f, 0.08f, 0.10f), tunic = new Color(0.50f, 0.12f, 0.20f), fold = new Color(0.86f, 0.66f, 0.24f), top = "bald", beard = true, longBeard = true, beardColour = new Color(0.10f, 0.08f, 0.10f), sash = new Color(0.93f, 0.72f, 0.26f), gold = true, hem = 0.97f, longHair = true, build = 1.22f, headScale = 1.06f } },
            { "god", new Folk { skin = new Color(0.86f, 0.72f, 0.44f), hair = new Color(0.93f, 0.92f, 0.98f), tunic = new Color(0.93f, 0.91f, 0.98f), fold = new Color(0.74f, 0.74f, 0.90f), top = "crown", hat = new Color(0.98f, 0.82f, 0.34f), beard = true, longBeard = true, beardColour = new Color(0.95f, 0.94f, 1.0f), sash = new Color(0.98f, 0.82f, 0.34f), gold = true, hem = 0.95f, longHair = true, build = 1.15f } },
            // ---- the harbour
            { "nabu", new Folk { skin = Warm, hair = new Color(0.62f, 0.60f, 0.62f), tunic = new Color(0.17f, 0.23f, 0.52f), fold = new Color(0.13f, 0.17f, 0.40f), top = "tallcap", hat = new Color(0.17f, 0.23f, 0.52f), beard = true, longBeard = true, beardColour = new Color(0.70f, 0.68f, 0.70f), sash = new Color(0.93f, 0.72f, 0.26f), gold = true, hem = 0.95f, build = 1.24f, beardStyle = "stepped" } },
            { "ziru", new Folk { skin = Deep, hair = new Color(0.90f, 0.89f, 0.90f), tunic = new Color(0.50f, 0.66f, 0.60f), fold = new Color(0.38f, 0.50f, 0.46f), top = "kerchief", hat = new Color(0.18f, 0.62f, 0.62f), beard = true, beardColour = new Color(0.92f, 0.91f, 0.92f), hem = 0.05f, sleeves = false, build = 0.92f } },
            { "dudu", new Folk { skin = Tan, hair = new Color(0.10f, 0.08f, 0.08f), tunic = new Color(0.58f, 0.15f, 0.19f), fold = new Color(0.44f, 0.11f, 0.14f), top = "topknot", beard = true, beardColour = new Color(0.10f, 0.08f, 0.08f), sash = new Color(0.80f, 0.54f, 0.20f), hem = -0.2f, sleeves = false, build = 1.3f, hat = new Color(0.86f, 0.22f, 0.18f) } },
            { "urkesh", new Folk { skin = Tan, hair = new Color(0.66f, 0.64f, 0.62f), tunic = new Color(0.96f, 0.78f, 0.28f), fold = new Color(0.73f, 0.59f, 0.21f), top = "bighair", beard = true, beardColour = new Color(0.70f, 0.68f, 0.66f), apron = true, hem = 0.3f, build = 1.1f } },
            { "docker_a", new Folk { skin = Deep, hair = new Color(0.10f, 0.07f, 0.06f), tunic = new Color(0.42f, 0.64f, 0.96f), fold = new Color(0.32f, 0.49f, 0.73f), top = "kerchief", hat = new Color(0.93f, 0.86f, 0.68f), hem = -0.3f, sleeves = false, build = 1.22f } },
            { "docker_b", new Folk { skin = Warm, hair = new Color(0.30f, 0.20f, 0.12f), tunic = new Color(0.44f, 0.54f, 0.26f), fold = new Color(0.33f, 0.41f, 0.20f), top = "bald", beard = true, beardColour = new Color(0.30f, 0.20f, 0.12f), hem = -0.3f, sleeves = false, build = 1.2f } },
            { "customs", new Folk { skin = Warm, hair = new Color(0.16f, 0.12f, 0.10f), tunic = new Color(0.93f, 0.86f, 0.68f), fold = new Color(0.71f, 0.65f, 0.52f), top = "fez", hat = new Color(0.18f, 0.62f, 0.62f), beard = true, beardColour = new Color(0.16f, 0.12f, 0.10f), sash = new Color(0.96f, 0.78f, 0.28f), hem = 0.8f, build = 0.9f } },
            { "ropewalker", new Folk { skin = Tan, hair = new Color(0.50f, 0.46f, 0.42f), tunic = new Color(0.70f, 0.64f, 0.52f), fold = new Color(0.53f, 0.49f, 0.40f), top = "ponytail", hat = new Color(0.86f, 0.22f, 0.18f), beard = true, beardColour = new Color(0.56f, 0.52f, 0.48f), hem = 0.2f, build = 0.96f } },
            { "sailor", new Folk { skin = Deep, hair = new Color(0.10f, 0.07f, 0.06f), tunic = new Color(0.96f, 0.94f, 0.88f), fold = new Color(0.73f, 0.71f, 0.67f), top = "feather", hat = new Color(0.86f, 0.22f, 0.18f), hem = -0.35f, sleeves = false, build = 1.0f, sash = new Color(0.96f, 0.94f, 0.88f) } },
            { "keeper", new Folk { skin = Warm, hair = new Color(0.92f, 0.91f, 0.93f), tunic = new Color(0.54f, 0.35f, 0.20f), fold = new Color(0.41f, 0.27f, 0.15f), top = "headband", hat = new Color(0.96f, 0.58f, 0.22f), beard = true, longBeard = true, beardColour = new Color(0.94f, 0.93f, 0.95f), hem = 0.85f, build = 0.92f, beardStyle = "stepped" } },
            { "fishwife", new Folk { skin = Warm, hair = new Color(0.26f, 0.17f, 0.12f), tunic = new Color(0.18f, 0.62f, 0.62f), fold = new Color(0.14f, 0.47f, 0.47f), top = "kerchief", hat = new Color(0.96f, 0.58f, 0.22f), apron = true, longHair = true, hem = 0.75f, build = 1.16f } },
            // ---- the Prompt of Dilmun
            { "pr_master", new Folk { skin = Tan, hair = new Color(0.88f, 0.87f, 0.88f), tunic = new Color(0.93f, 0.86f, 0.68f), fold = new Color(0.71f, 0.65f, 0.52f), top = "turban", hat = new Color(0.17f, 0.23f, 0.52f), beard = true, longBeard = true, beardColour = new Color(0.90f, 0.89f, 0.90f), sash = new Color(0.96f, 0.94f, 0.88f), hem = 0.9f, build = 1.0f, beardStyle = "stepped" } },
            { "pr_mate", new Folk { skin = Deep, hair = new Color(0.12f, 0.09f, 0.08f), tunic = new Color(0.86f, 0.22f, 0.18f), fold = new Color(0.65f, 0.17f, 0.14f), top = "headband", hat = new Color(0.93f, 0.86f, 0.68f), beard = true, beardColour = new Color(0.12f, 0.09f, 0.08f), sash = new Color(0.90f, 0.87f, 0.76f), hem = -0.2f, sleeves = false, build = 1.28f } },
            { "pr_cook", new Folk { skin = Warm, hair = new Color(0.20f, 0.14f, 0.10f), tunic = new Color(0.74f, 0.66f, 0.44f), fold = new Color(0.56f, 0.50f, 0.33f), top = "kerchief", apron = true, hem = 0.2f, build = 1.42f, hat = new Color(0.96f, 0.94f, 0.88f) } },
            // ---- indoors at the harbour
            { "master", new Folk { skin = Tan, hair = new Color(0.24f, 0.22f, 0.22f), tunic = new Color(0.58f, 0.15f, 0.19f), fold = new Color(0.44f, 0.11f, 0.14f), top = "fez", beard = true, beardColour = new Color(0.24f, 0.22f, 0.22f), sash = new Color(0.96f, 0.78f, 0.28f), hem = 0.3f, build = 1.12f, hat = new Color(0.93f, 0.46f, 0.52f) } },
            { "weigher", new Folk { skin = Warm, hair = new Color(0.52f, 0.50f, 0.50f), tunic = new Color(0.93f, 0.86f, 0.68f), fold = new Color(0.71f, 0.65f, 0.52f), top = "headband", sash = new Color(0.20f, 0.42f, 0.34f), hem = 0.5f, build = 0.95f, hat = new Color(0.18f, 0.62f, 0.62f) } },
            { "merchant", new Folk { skin = Warm, hair = new Color(0.14f, 0.10f, 0.08f), tunic = new Color(0.68f, 0.38f, 0.64f), fold = new Color(0.52f, 0.29f, 0.49f), top = "turban", hat = new Color(0.93f, 0.46f, 0.52f), beard = true, longBeard = true, beardColour = new Color(0.14f, 0.10f, 0.08f), sash = new Color(0.96f, 0.78f, 0.28f), gold = true, hem = 0.9f, build = 1.3f, beardStyle = "stepped" } },
            { "landlady", new Folk { skin = Tan, hair = new Color(0.58f, 0.22f, 0.14f), tunic = new Color(0.24f, 0.40f, 0.82f), fold = new Color(0.18f, 0.30f, 0.62f), top = "buns", hat = new Color(0.86f, 0.30f, 0.22f), apron = true, longHair = true, hem = 0.75f, build = 1.24f } },
            { "wrestler_a", new Folk { skin = Deep, hair = new Color(0.08f, 0.06f, 0.06f), tunic = new Color(0.58f, 0.15f, 0.19f), fold = new Color(0.44f, 0.11f, 0.14f), top = "bald", beard = true, beardColour = new Color(0.08f, 0.06f, 0.06f), hem = -0.3f, sleeves = false, build = 1.4f } },
            { "wrestler_b", new Folk { skin = Warm, hair = new Color(0.70f, 0.50f, 0.22f), tunic = new Color(0.36f, 0.70f, 0.34f), fold = new Color(0.27f, 0.53f, 0.26f), top = "ponytail", hat = new Color(0.17f, 0.15f, 0.19f), hem = -0.3f, sleeves = false, build = 1.38f } },
            { "teller", new Folk { skin = Tan, hair = new Color(0.92f, 0.91f, 0.92f), tunic = new Color(0.58f, 0.36f, 0.84f), fold = new Color(0.44f, 0.27f, 0.64f), top = "cone", beard = true, longBeard = true, beardColour = new Color(0.93f, 0.92f, 0.93f), hem = 0.9f, build = 0.9f, hat = new Color(0.58f, 0.36f, 0.84f), sash = new Color(0.96f, 0.78f, 0.28f) } },
            { "shipboy", new Folk { skin = Tan, hair = new Color(0.16f, 0.11f, 0.08f), tunic = new Color(0.96f, 0.78f, 0.28f), fold = new Color(0.73f, 0.59f, 0.21f), top = "bighair", apron = true, hem = -0.4f, sleeves = false, headScale = 1.3f } },
            { "sailmaker", new Folk { skin = Tan, hair = new Color(0.14f, 0.10f, 0.08f), tunic = new Color(0.96f, 0.78f, 0.28f), fold = new Color(0.73f, 0.59f, 0.21f), top = "braids", hat = new Color(0.88f, 0.86f, 0.80f), apron = true, longHair = true, hem = 0.6f } },
        };

        public static Action<ModelActor> Person(string who) => m => Citizen(m, People[who]);

        /// <summary>Two slits that burn, where his eyes are (a Stay-Up's: they are all of him that is seen in his shadow).</summary>
        public static void Slits(ModelActor m)
        {
            var t = new Tailor(m); var f = new Fit(t);
            var kit = new Kit(t);
            kit.On("Head").Paint(new Color(1f, 0.97f, 0.78f), 0, 1f);
            // (a shadow has no back and no front: so they are on every side of his head, and whichever way he stands two of them are seen)
            foreach (int face in new[] { -1, 1 })
                foreach (int s in new[] { -1, 1 })
                {
                    var c = f.hc + new Vector3(s * f.hr.x * 0.50f, f.hr.y * 0.06f, face * f.hr.z * 0.98f);
                    // (slanted, the inner end lower: it is not pleased)
                    kit.Tube(new[] { c + new Vector3(s * 0.036f, 0.020f, 0), c + new Vector3(-s * 0.034f, -0.014f, face * 0.004f) }, new[] { 0.022f, 0.022f }, 4);
                    // (and from the side: one on the cheek nearer the front, one nearer the back)
                    var q = f.hc + new Vector3(s * f.hr.x * 0.98f, f.hr.y * 0.06f, face * f.hr.z * 0.45f);
                    kit.Tube(new[] { q + new Vector3(0, 0.020f, face * 0.034f), q + new Vector3(s * 0.004f, -0.014f, -face * 0.032f) }, new[] { 0.022f, 0.022f }, 4);
                }
            kit.Wear("Slits");
        }

        /// <summary>One of the people of Ashkel: a robe or tunic to the knee or the ankle, a sash, and a head
        /// you can tell from across the square (hat, hair, beard).</summary>
        public static void Citizen(ModelActor m, Folk look) => Clothe(m, look);

        /// <summary>Dresses a citizen and hands back the body's measure, for whoever has more to add.</summary>
        static Fit Clothe(ModelActor m, Folk look)
        {
            var t = new Tailor(m);
            var f = new Fit(t);
            var kit = new Kit(t);
            var way = WayOf(look.who);
            float b = (way != null ? way.wide : look.build) * (1f + (m.def.stout - 1f) * 0.75f);      // (and the robe as much broader as the body under it is sturdier)
            if (way != null) f.hr.x *= HeadWidth;
            float hemY = look.hem >= 0 ? Mathf.Lerp(f.kneeY, f.ankleY + 0.06f, look.hem) : Mathf.Lerp(f.kneeY, f.pelvis.y, -look.hem * 0.6f);
            m.def.robed = look.hem >= 0;                   // (Sturdy() leaves the thighs alone under a robe: scaled, each about its own axis, they pull its skirt to teeth)

            t.Paint((p, bone) =>
            {
                if (way != null && way.bare && (bone == "spine_02" || bone == "spine_03" || bone.StartsWith("clavicle"))) return (look.skin, 0f);
                if (bone.StartsWith("spine") || bone.StartsWith("clavicle") || bone == "pelvis") return (look.tunic, 0f);
                if (bone.StartsWith("thigh") || bone.StartsWith("calf")) return p.y > hemY - 0.03f ? (look.tunic, 0f) : (look.skin, 0f);
                if (bone.StartsWith("foot") || bone.StartsWith("ball")) return (look.shoe, 0f);
                return (look.skin, 0f);
            });

            // ---- robe: body, then skirt
            kit.On(f.Spine());
            var trunk = f.trunk;
            if (look.apron) kit.Stain(p => p.z > trunk.z + 0.02f && Mathf.Abs(p.x) < 0.13f * b && p.y < f.chest.y - 0.02f ? new Color(0.94f, 0.92f, 0.84f) : (Color?)null);
            bool bare = way != null && way.bare;
            if (bare) kit.Stain(p => p.y < f.waistY + 0.10f ? look.tunic : p.z > trunk.z && Mathf.Abs(p.x) < 0.012f ? Color.Lerp(look.skin, Color.black, 0.35f) : (Color?)null);
            kit.Paint(bare ? look.skin : look.tunic).Turned(trunk, new[]
            {
                ((f.wx + 0.035f) * b, f.waistY + 0.02f), ((f.wx + 0.05f) * b, f.waistY + 0.12f), ((f.chestX + 0.04f) * b, f.chest.y - 0.10f),
                ((f.chestX + 0.045f) * b, f.chest.y - 0.01f), ((f.chestX + 0.03f) * b, f.neck.y - 0.055f), (0.08f, f.neck.y - 0.012f),
            }, 16, f.deepChest);
            kit.On(f.Skirt(hemY));
            var waist = f.waist;
            float r0 = (f.wx + 0.03f) * b, r1 = (Mathf.Max(f.hipX, f.wx) + 0.05f) * b;
            float flare = hemY < f.kneeY ? 1.16f : 1.30f, rHem = r1 * flare + 0.03f;
            if (!look.apron) kit.Stain(p => Mathf.FloorToInt((Mathf.Atan2(p.x, p.z - waist.z) + Mathf.PI) / (Mathf.PI * 2f) * 12f + 0.5f) % 3 == 0 ? look.fold : (Color?)null);
            else kit.Stain(p => p.z > waist.z + 0.03f && Mathf.Abs(p.x) < 0.15f * b && p.y > hemY + 0.088f ? new Color(0.94f, 0.92f, 0.84f) : (Color?)null);
            var skirt = new System.Collections.Generic.List<(float r, float y)>
            {
                (r0, f.waistY + 0.03f), (r1, Mathf.Lerp(f.waistY, hemY, 0.25f)), (Mathf.Lerp(r1, rHem, 0.5f), Mathf.Lerp(f.waistY, hemY, 0.6f)), (rHem, hemY + 0.03f), (rHem + 0.006f, hemY),
            };
            if (look.apron && skirt[2].y > hemY + 0.11f)
            {
                // (an apron ends in a hem: two rings close together there. Without them its white ran out into the skirt over a third of its length, in teeth)
                float At(float y) => Mathf.Lerp(rHem, skirt[2].r, Mathf.InverseLerp(hemY + 0.03f, skirt[2].y, y));
                skirt.Insert(3, (At(hemY + 0.096f), hemY + 0.096f));
                skirt.Insert(4, (At(hemY + 0.080f), hemY + 0.080f));
            }
            kit.Paint(look.tunic).Turned(waist, skirt.ToArray(), 16, f.deep);
            kit.Stain(null);
            if (look.gold) kit.Paint(new Color(0.93f, 0.72f, 0.26f)).Turned(waist, new[] { (rHem + 0.006f, hemY + 0.05f), (rHem + 0.016f, hemY) }, 16, f.deep);

            // ---- a front to him, if he has one
            if (way != null && way.belly > 0)
            {
                float r = (f.wx + 0.035f) * b;
                kit.On(f.Spine()).Paint(bare ? look.skin : look.tunic);
                if (look.apron) kit.Stain(p => Mathf.Abs(p.x) < 0.15f * b ? new Color(0.94f, 0.92f, 0.84f) : (Color?)null);
                kit.Egg(new Vector3(0, f.waistY + 0.07f, trunk.z + r * 0.30f), new Vector3(r * 0.98f, 0.17f, r * (0.55f + way.belly)), 14, 8);
                kit.Stain(null);
            }

            // ---- sash
            kit.Paint(look.sash).On("pelvis", "spine_01", 0.5f);
            kit.Turned(waist, new[] { (r0 + 0.012f, f.waistY - 0.03f), (r0 + 0.026f, f.waistY + 0.005f), (r0 + 0.012f, f.waistY + 0.04f) }, 16, f.deep);

            Limbs(kit, t, look.skin, 0, look.skin, look.shoe, false, look.sleeves ? look.tunic : (Color?)null, b);

            // ---- the head: eyes, hair, beard, and whatever is worn on it
            Head(kit, f, look);
            kit.Wear("Clothes");
            m.face = Faces.Row(look.who);
            if (way != null) Thing(m, f, look, way);
            if (look.headScale != 1f || way != null)
            {
                var headBone = m.Bone("Head");
                float k = way != null ? way.head * HeadK(m) : look.headScale;
                m.faceHalf = f.hr.x * k * m.def.scale;
                // (with the pose, and not here: whatever is put on his head after this, a crown or a fish, is measured on the head as it was made and grows with it)
                m.Posed += (a, dt) => headBone.localScale = Vector3.one * k;
            }
            return f;
        }

        static void Head(Kit kit, Fit f, Folk look)
        {
            var hc = f.hc;
            var hr = f.hr;
            kit.On("Head");
            var way = WayOf(look.who);
            // (somebody with a drawn face has a head broad enough to draw it on)
            if (way != null) kit.Paint(look.skin).Egg(hc, hr, 16, 12);
            if (way != null && way.nose > 0) kit.Paint(look.skin).Egg(hc + new Vector3(0, -0.16f * hr.y, hr.z * 0.96f), new Vector3(way.nose * 0.9f, way.nose, way.nose * 1.5f), 6, 4);
            // eyes: two dark marks on the face (of whoever has none drawn for him)
            kit.Paint(new Color(0.10f, 0.07f, 0.08f));
            if (Faces.Row(look.who) == 0) foreach (int s in new[] { -1, 1 })
            {
                var d = new Vector3(0.46f * s, 0.08f, 0.89f).normalized;
                var c = hc + Vector3.Scale(d, hr) + new Vector3(0, 0, 0.012f);
                kit.Face(c + new Vector3(-0.024f, -0.030f, 0), c + new Vector3(0.024f, -0.030f, 0), c + new Vector3(0.024f, 0.030f, 0), c + new Vector3(-0.024f, 0.030f, 0), Vector3.forward);      // (a whole pixel each: smaller, and they are only there now and then)
            }
            // (seen from above, a face has more brow than chin: a drawn one sits a pixel higher, and the rims of hats with it)
            Stance.Brow(kit.tailor, hc + new Vector3(0, 0.0796f * hr.y + (way != null ? 0.026f : 0f), 0.8855f * hr.z + 0.012f), hc);
            float up = way != null ? 0.024f : 0f;
            float brow = way != null ? 0.66f : 0.52f;
            bool Face(Vector3 d) => d.z > 0.30f && d.y < brow;
            string top = look.top ?? "hair";
            if (top != "bald" && top != "veil" && top != "scarf" && top != "hood" && top != "turban" && top != "kerchief")
            {
                float puff = top == "bighair" ? 0.105f : top == "curls" ? 0.05f : 0.016f;
                kit.Paint(look.hair).Egg(hc + new Vector3(0, top == "bighair" ? 0.03f : 0.008f, -0.01f), hr + Vector3.one * puff, 14, 8, top == "bighair" ? -30 : top == "curls" ? -20 : -8, 90, d => !Face(d));
            }
            if (look.longHair) kit.Paint(look.hair).On("Head", "spine_03", 0.5f).Egg(new Vector3(0, f.neck.y + 0.0f, f.head.z - f.hb * 0.75f), new Vector3(hr.x * 0.95f, 0.17f, 0.075f), 10, 6);
            kit.On("Head");
            if (look.beard)
            {
                float len = look.longBeard ? 0.17f : 0.075f;
                // (a square beard in bands, the way the kings wear it cut in stone: "stepped")
                if (look.beardStyle == "stepped") { len = 0.21f; kit.Stain(p => Mathf.FloorToInt((p.y + 4f) / 0.034f) % 2 == 0 ? Color.Lerp(look.beardColour, Color.white, 0.22f) : (Color?)null); }
                kit.Paint(look.beardColour).Egg(new Vector3(0, f.head.y + f.hh * 0.42f - len * 0.5f, f.head.z + f.hf * 0.72f), new Vector3(hr.x * (look.beardStyle == "stepped" ? 0.80f : 0.74f), 0.05f + len * 0.5f, look.beardStyle == "stepped" ? 0.062f : 0.055f), 10, 6);
                kit.Stain(null);
            }
            float crown = f.crown;
            switch (top)
            {
                case "scarf":
                    kit.Paint(look.hat).Egg(hc + new Vector3(0, 0.012f, -0.012f), hr + Vector3.one * 0.022f, 14, 8, 2, 90, d => !Face(d));
                    kit.Egg(new Vector3(0, hc.y - 0.02f, hc.z - hr.z - 0.03f), new Vector3(0.05f, 0.05f, 0.045f), 8, 5);
                    break;
                case "veil":
                    kit.Paint(look.hat).Egg(hc + new Vector3(0, 0.012f, -0.014f), hr + Vector3.one * 0.026f, 14, 8, -30, 90, d => !Face(d));
                    kit.On("Head", "spine_03", 0.6f).Egg(new Vector3(0, f.neck.y - 0.05f, f.head.z - f.hb * 0.6f), new Vector3(hr.x * 1.25f, 0.24f, 0.09f), 10, 6);
                    kit.On("Head").Paint(new Color(0.93f, 0.72f, 0.26f)).Turned(new Vector3(0, 0, hc.z), new[] { (hr.x + 0.03f, hc.y + 0.050f + up), (hr.x + 0.034f, hc.y + 0.080f + up) }, 14, hr.z / hr.x);
                    break;
                case "strawhat":
                    // (pushed to the back of his head: there is a face under it)
                    kit.Paint(look.hat).Turned(new Vector3(0, 0, hc.z - 0.075f), new[] { (0.225f, crown - 0.045f), (0.217f, crown - 0.027f), (hr.x + 0.014f, crown - 0.01f), (hr.x * 0.8f, crown + 0.055f), (0f, crown + 0.072f) }, 16);
                    kit.Turned(new Vector3(0, 0, hc.z - 0.075f), new[] { (0.225f, crown - 0.045f), (0f, crown - 0.032f) }, 16);
                    break;
                case "tallcap":
                    kit.Paint(look.hat).Turned(new Vector3(0, 0, hc.z), new[] { (hr.x + 0.022f, hc.y + 0.052f + up), (hr.x + 0.012f, crown + 0.115f), (hr.x * 0.72f, crown + 0.15f), (0f, crown + 0.15f) }, 14, hr.z / hr.x);
                    kit.Paint(new Color(0.93f, 0.72f, 0.26f)).Turned(new Vector3(0, 0, hc.z), new[] { (hr.x + 0.03f, hc.y + 0.052f + up), (hr.x + 0.03f, hc.y + 0.094f + up) }, 12, hr.z / hr.x);
                    break;
                case "headband":
                    kit.Paint(look.hat).Turned(new Vector3(0, 0, hc.z), new[] { (hr.x + 0.022f, hc.y + 0.048f + up), (hr.x + 0.026f, hc.y + 0.086f + up) }, 12, hr.z / hr.x);
                    break;
                case "kidhelm":
                    // his father's helmet, three sizes too big, down over his eyes
                    kit.Paint(new Color(0.80f, 0.54f, 0.20f), 1).Egg(hc + new Vector3(0, 0.03f, 0), hr + new Vector3(0.05f, 0.05f, 0.055f), 14, 7, -4, 90);
                    var foot = new Vector3[7];
                    var tip = new Vector3[7];
                    for (int i = 0; i < 7; i++)
                    {
                        float phi = Mathf.Lerp(50f, 170f, i / 6f) * Mathf.Deg2Rad;
                        var d = new Vector3(0, Mathf.Sin(phi), Mathf.Cos(phi));
                        foot[i] = hc + new Vector3(0, 0.03f, 0) + Vector3.Scale(d, hr + new Vector3(0.05f, 0.05f, 0.055f)) * 0.97f;
                        tip[i] = foot[i] + d * 0.075f;
                    }
                    kit.Paint(new Color(0.86f, 0.13f, 0.12f)).Fin(foot, tip, 0.045f);
                    break;
                case "hood":
                    // a hood with room in it: round over the whole head, its peak fallen over behind, paler round the face where it is turned back
                    kit.Paint(look.hat).Stain(p => (p - hc).normalized.z > 0.26f ? Color.Lerp(look.hat, Color.white, 0.34f) : (Color?)null);
                    kit.Egg(hc + new Vector3(0, 0.018f, -0.022f), hr + new Vector3(0.060f, 0.064f, 0.070f), 16, 10, -34, 90, d => !Face(d));
                    kit.Stain(null);
                    kit.Egg(new Vector3(0, crown + 0.030f, hc.z - hr.z - 0.040f), new Vector3(0.062f, 0.056f, 0.070f), 8, 5);
                    break;
                case "cone":
                    // a hat like a roof: a brim as wide as his shoulders and a point as tall as his head again
                    kit.Paint(look.hat).Turned(new Vector3(0, 0, hc.z - 0.030f), new[] { (hr.x + 0.120f, hc.y + 0.058f + up), (hr.x + 0.110f, hc.y + 0.080f + up), (hr.x + 0.012f, hc.y + 0.100f + up), (hr.x * 0.62f, crown + 0.10f), (hr.x * 0.30f, crown + 0.21f), (0.012f, crown + 0.30f), (0f, crown + 0.305f) }, 14, hr.z / hr.x);
                    kit.Paint(look.sash).Turned(new Vector3(0, 0, hc.z - 0.030f), new[] { (hr.x + 0.020f, hc.y + 0.098f + up), (hr.x * 0.88f + 0.016f, hc.y + 0.136f + up) }, 12, hr.z / hr.x);
                    break;
                case "turban":
                    // wound round and round: wider than his head, and a stone where the end of it is tucked in
                    kit.Paint(look.hat).Stain(p => Mathf.FloorToInt((p.y + p.x * 0.45f + 2f) / 0.034f) % 2 == 0 ? Color.Lerp(look.hat, Color.black, 0.17f) : (Color?)null);
                    kit.Egg(new Vector3(0, crown + 0.034f, hc.z - 0.014f), new Vector3(hr.x + 0.082f, 0.108f, hr.z + 0.086f), 16, 9);
                    kit.Stain(null);
                    kit.Paint(look.sash, 1).Egg(new Vector3(0, crown + 0.030f, hc.z + hr.z + 0.074f), new Vector3(0.028f, 0.032f, 0.018f), 6, 4);
                    break;
                case "buns":
                    foreach (int s in new[] { -1, 1 }) kit.Paint(look.hair).Egg(hc + new Vector3(s * (hr.x + 0.042f), 0.072f, -0.015f), new Vector3(0.068f, 0.072f, 0.068f), 10, 6);
                    break;
                case "topknot":
                    kit.Paint(look.hair).Egg(new Vector3(0, crown + 0.058f, hc.z - 0.02f), new Vector3(0.060f, 0.068f, 0.060f), 10, 6);
                    kit.Paint(look.hat).Turned(new Vector3(0, 0, hc.z - 0.02f), new[] { (0.042f, crown + 0.002f), (0.048f, crown + 0.024f) }, 10);
                    break;
                case "widehat":
                    // a hat for the road: a brim out past his shoulders, pushed to the back of his head, and not much crown
                    kit.Paint(look.hat).Turned(new Vector3(0, 0, hc.z - 0.085f), new[] { (hr.x + 0.200f, crown - 0.045f), (hr.x + 0.194f, crown - 0.026f), (hr.x + 0.018f, crown - 0.008f), (hr.x * 0.84f, crown + 0.050f), (hr.x * 0.45f, crown + 0.070f), (0f, crown + 0.072f) }, 16);
                    kit.Turned(new Vector3(0, 0, hc.z - 0.085f), new[] { (hr.x + 0.200f, crown - 0.045f), (0f, crown - 0.030f) }, 16);
                    kit.Paint(look.sash).Turned(new Vector3(0, 0, hc.z - 0.085f), new[] { (hr.x + 0.026f, crown - 0.010f), (hr.x * 0.90f + 0.012f, crown + 0.026f) }, 12);
                    break;
                case "fez":
                    kit.Paint(look.hat).Turned(new Vector3(0, 0, hc.z - 0.01f), new[] { (hr.x + 0.014f, hc.y + 0.056f + up), (hr.x * 0.82f, crown + 0.105f), (0f, crown + 0.108f) }, 12, hr.z / hr.x);
                    kit.Paint(look.sash).Tube(new[] { new Vector3(0, crown + 0.108f, hc.z - 0.01f), new Vector3(0.065f, crown + 0.100f, hc.z - 0.02f), new Vector3(0.105f, crown + 0.020f, hc.z - 0.03f) }, new[] { 0.011f, 0.011f, 0.024f }, 5);
                    break;
                case "wreath":
                    kit.Paint(look.hat).Turned(new Vector3(0, 0, hc.z), new[] { (hr.x + 0.018f, hc.y + 0.048f + up), (hr.x + 0.054f, hc.y + 0.076f + up), (hr.x + 0.018f, hc.y + 0.104f + up) }, 12, hr.z / hr.x);
                    break;
                case "feather":
                    kit.Paint(look.hat).Turned(new Vector3(0, 0, hc.z), new[] { (hr.x + 0.022f, hc.y + 0.048f + up), (hr.x + 0.026f, hc.y + 0.086f + up) }, 12, hr.z / hr.x);
                    kit.Paint(look.sash).Fin(new[] { new Vector3(hr.x * 0.86f, hc.y + 0.07f, hc.z + 0.01f), new Vector3(hr.x * 0.90f, hc.y + 0.07f, hc.z - 0.03f), new Vector3(hr.x * 0.86f, hc.y + 0.07f, hc.z - 0.07f) },
                                            new[] { new Vector3(hr.x * 1.00f, crown + 0.12f, hc.z - 0.01f), new Vector3(hr.x * 1.12f, crown + 0.24f, hc.z - 0.05f), new Vector3(hr.x * 1.06f, crown + 0.13f, hc.z - 0.10f) }, 0.022f);
                    break;
                case "kerchief":
                    // tied at the back, with the two ends of it standing out: a sailor's, or a woman's at the wash
                    kit.Paint(look.hat).Egg(hc + new Vector3(0, 0.014f, -0.012f), hr + Vector3.one * 0.024f, 14, 8, 6, 90, d => !Face(d));
                    foreach (int s in new[] { -1, 1 })
                        kit.Tube(new[] { new Vector3(0, hc.y + 0.01f, hc.z - hr.z - 0.02f), new Vector3(s * 0.07f, hc.y + 0.03f, hc.z - hr.z - 0.07f), new Vector3(s * 0.13f, hc.y - 0.03f, hc.z - hr.z - 0.09f) }, new[] { 0.030f, 0.026f, 0.010f }, 5);
                    break;
                case "braids":
                    foreach (int s in new[] { -1, 1 })
                        kit.Paint(look.hair).Tube(new[] { new Vector3(s * hr.x * 0.96f, hc.y - 0.01f, hc.z + 0.01f), new Vector3(s * (hr.x + 0.022f), f.neck.y + 0.03f, hc.z + 0.05f), new Vector3(s * (hr.x + 0.010f), f.neck.y - 0.09f, hc.z + 0.07f), new Vector3(s * hr.x, f.neck.y - 0.17f, hc.z + 0.07f) },
                                                  new[] { 0.034f, 0.036f, 0.032f, 0.020f }, 6);
                    break;
                case "ponytail":
                    kit.Paint(look.hair).Tube(new[] { new Vector3(0, crown - 0.01f, hc.z - hr.z * 0.8f), new Vector3(0, crown + 0.05f, hc.z - hr.z - 0.07f), new Vector3(0, hc.y, hc.z - hr.z - 0.13f), new Vector3(0, f.neck.y - 0.06f, hc.z - hr.z - 0.10f) },
                                              new[] { 0.040f, 0.050f, 0.044f, 0.016f }, 6);
                    kit.Paint(look.hat).Turned(new Vector3(0, 0, hc.z), new[] { (hr.x + 0.022f, hc.y + 0.048f + up), (hr.x + 0.026f, hc.y + 0.080f + up) }, 12, hr.z / hr.x);
                    break;
                case "crown":
                    kit.Paint(look.hat, 1).Turned(new Vector3(0, 0, hc.z), new[] { (hr.x + 0.02f, hc.y + 0.05f + up), (hr.x + 0.035f, crown + 0.02f), (hr.x + 0.06f, crown + 0.09f) }, 12, hr.z / hr.x);
                    break;
            }
        }

        // ============================================================================ the Hill of Sleepers
        /// <summary>One of the king's clay soldiers: fired earth from helm to shin, a real bronze spearhead,
        /// and two points of cold light where a face would be looking out.</summary>
        public static void Clay(ModelActor m) => Soldier(m, new Look
        {
            plateSkin = true, metal = 0f, skin = new Color(0.66f, 0.40f, 0.28f), bronze = new Color(0.70f, 0.44f, 0.30f),
            tunic = new Color(0.60f, 0.36f, 0.25f), tunicFold = new Color(0.48f, 0.28f, 0.20f), trim = new Color(0.80f, 0.58f, 0.40f),
            leather = new Color(0.42f, 0.24f, 0.18f), crest = new Color(0.52f, 0.30f, 0.22f), crestHeight = 0.07f, eyes = new Color(0.45f, 1.0f, 0.86f),
            shield = new Color(0.62f, 0.38f, 0.27f), hasCape = false, hasBlade = false, hasLantern = false, hasSpear = true, hasShield = true,
            cracked = true,
        });

        /// <summary>A warden of the king's inner doors: the guard's clay, a gold crest, and a shield the size of
        /// the door he was made to stand in.</summary>
        public static void Warden(ModelActor m) => Soldier(m, new Look
        {
            plateSkin = true, metal = 0f, skin = new Color(0.62f, 0.37f, 0.26f), bronze = new Color(0.72f, 0.50f, 0.26f),
            tunic = new Color(0.52f, 0.30f, 0.22f), tunicFold = new Color(0.40f, 0.22f, 0.17f), trim = new Color(0.93f, 0.72f, 0.26f),
            leather = new Color(0.40f, 0.22f, 0.17f), crest = new Color(0.93f, 0.72f, 0.26f), crestHeight = 0.11f, eyes = new Color(0.45f, 1.0f, 0.86f),
            hasCape = false, hasBlade = false, hasLantern = false, hasSpear = false, hasShield = false,       // (his shield is a door: it is its own thing, see WardenDoor)
        });

        /// <summary>The clay armies of the Generals' Barrow: the king's guard's cousins, in their general's
        /// colour. Ushur's (0) carry a spear and a red shield; Baltu's (1) carry nothing you can see, and
        /// throw it.</summary>
        public static Action<ModelActor> ClayOf(int side) => m => Soldier(m, new Look
        {
            plateSkin = true, metal = 0f, skin = new Color(0.66f, 0.40f, 0.28f), bronze = new Color(0.70f, 0.44f, 0.30f),
            tunic = side == 0 ? new Color(0.62f, 0.17f, 0.15f) : new Color(0.20f, 0.30f, 0.62f),
            tunicFold = side == 0 ? new Color(0.46f, 0.11f, 0.12f) : new Color(0.13f, 0.21f, 0.46f),
            trim = side == 0 ? new Color(0.93f, 0.72f, 0.26f) : new Color(0.88f, 0.88f, 0.92f),
            leather = new Color(0.42f, 0.24f, 0.18f), crest = side == 0 ? new Color(0.80f, 0.20f, 0.16f) : new Color(0.26f, 0.38f, 0.78f), crestHeight = 0.10f,
            eyes = new Color(0.45f, 1.0f, 0.86f), shield = side == 0 ? new Color(0.62f, 0.17f, 0.15f) : new Color(0.20f, 0.30f, 0.62f),
            hasCape = false, hasBlade = false, hasLantern = false, hasSpear = side == 0, hasShield = side == 0,
        });

        /// <summary>The Last Piece: the one both generals claim. Ushur's red on its body, Baltu's blue down its
        /// back, a gold crest neither of them paid for, and a shield as wide as a door.</summary>
        public static void Piece(ModelActor m) => Soldier(m, new Look
        {
            plateSkin = true, metal = 0f, skin = new Color(0.62f, 0.37f, 0.26f), bronze = new Color(0.66f, 0.41f, 0.28f),
            tunic = new Color(0.60f, 0.16f, 0.15f), tunicFold = new Color(0.44f, 0.10f, 0.11f), trim = new Color(0.93f, 0.72f, 0.26f),
            leather = new Color(0.40f, 0.22f, 0.17f), crest = new Color(0.93f, 0.72f, 0.26f), crestHeight = 0.2f, eyes = new Color(1.0f, 0.86f, 0.5f),
            cape = new Color(0.18f, 0.28f, 0.62f), shield = new Color(0.70f, 0.46f, 0.26f),
            hasCape = true, hasBlade = false, hasLantern = false, hasSpear = false, hasShield = true,
        });

        /// <summary>The two generals at their game: armour they were buried in, each his own side's colour.</summary>
        public static Action<ModelActor> General(int side) => m => Soldier(m, new Look
        {
            who = side == 0 ? "general_a" : "general_b", skin = side == 0 ? Warm : Tan,
            tunic = side == 0 ? new Color(0.60f, 0.16f, 0.16f) : new Color(0.18f, 0.28f, 0.60f),
            tunicFold = side == 0 ? new Color(0.46f, 0.10f, 0.12f) : new Color(0.12f, 0.20f, 0.46f),
            crest = side == 0 ? new Color(0.93f, 0.72f, 0.26f) : new Color(0.92f, 0.92f, 0.96f), crestHeight = 0.16f,
            cape = side == 0 ? new Color(0.46f, 0.10f, 0.12f) : new Color(0.12f, 0.20f, 0.46f),
            hasBlade = false, hasLantern = false, hasSpear = false, hasShield = false,
        });

        /// <summary>Kurashtar: a king's robe with a gold fringe, the squared beard of his line, the tall
        /// horned crown (which comes off), and the mace of his office in his right fist.</summary>
        public static void King(ModelActor m)
        {
            var f = Clothe(m, People["king"]);
            var t = f.t;
            Color gold = new Color(0.96f, 0.78f, 0.30f), lapis = new Color(0.16f, 0.26f, 0.66f), horn = new Color(0.94f, 0.92f, 0.84f);
            // ---- the crown: a tall cap of gold, a blue band, two horns turned in
            var ck = new Kit(t);
            var hc = f.hc; var hr = f.hr * 1.06f; float crown = f.crown + 0.01f;
            ck.On("Head");
            // (ribbed, or it is an egg: every other rib of it in the shade)
            ck.Stain(p => Mathf.FloorToInt((Mathf.Atan2(p.x, p.z - hc.z) + Mathf.PI) / (Mathf.PI * 2f) * 16f + 0.5f) % 2 == 0 ? new Color(0.62f, 0.40f, 0.13f) : (Color?)null);
            ck.Paint(new Color(0.84f, 0.62f, 0.22f), 0.7f).Turned(new Vector3(0, 0, hc.z), new[]
            {
                (hr.x + 0.022f, hc.y + 0.066f), (hr.x + 0.030f, crown + 0.04f), (hr.x * 0.92f, crown + 0.115f), (hr.x * 0.5f, crown + 0.165f), (0f, crown + 0.18f),
            }, 16, hr.z / hr.x);
            ck.Stain(null);
            ck.Paint(lapis).Turned(new Vector3(0, 0, hc.z), new[] { (hr.x + 0.034f, hc.y + 0.070f), (hr.x + 0.037f, hc.y + 0.108f) }, 12, hr.z / hr.x);
            foreach (int s in new[] { -1, 1 })
                ck.Paint(horn).Tube(new[]
                {
                    new Vector3(s * (hr.x + 0.02f), hc.y + 0.11f, hc.z + 0.03f), new Vector3(s * (hr.x + 0.105f), crown + 0.02f, hc.z + 0.05f),
                    new Vector3(s * (hr.x + 0.095f), crown + 0.10f, hc.z + 0.06f), new Vector3(s * (hr.x + 0.035f), crown + 0.17f, hc.z + 0.06f),
                }, new[] { 0.032f, 0.030f, 0.023f, 0.007f }, 6);
            var worn = ck.Wear("Crown");
            m.props["crown"] = worn.transform;
            // ---- the mace: a shaft of dark wood, a head of gold with a blue ring
            Grip(t, "_r", out var grip, out var fingers, out var across, out var palm);
            var mk = new Kit(t);
            mk.On("hand_r").Frame(grip, across, fingers, palm);
            mk.Paint(new Color(0.24f, 0.14f, 0.10f)).Ribbon(new[] { new Vector2(0, 0.26f), new Vector2(0, -0.66f) }, new[] { 0.045f, 0.045f }, 0.045f);
            mk.Frame();
            Vector3 head = grip + across * -0.74f;
            mk.Paint(gold, 1).Egg(head, Vector3.one * 0.115f, 10, 6);
            mk.Paint(lapis).Egg(head + across * 0.085f, new Vector3(0.07f, 0.07f, 0.07f), 8, 4);
            mk.Paint(gold, 1).Egg(grip + across * 0.27f, Vector3.one * 0.05f, 6, 4);
            mk.Wear("Mace");
            var hand = m.Bone("hand_r");
            m.marks["mace"] = (hand, hand.InverseTransformPoint(t.rig.TransformPoint(t.FromTailor(head))));
        }

        /// <summary>A thurifer: a censer-bearer's saffron robe gone grey to the knee with forty nights of his own
        /// smoke, arms bare for the work, a shaved head, and a cloth over his nose and mouth (he has met incense).</summary>
        /// <summary>The temple's rain-dancer, in the proper dress: a fish. Its head goes over his own like a hood, nose to the sky;
        /// the rest of it hangs down his back and ends in a tail. Under it a temple servant's white kilt and a lapis sash. In
        /// his right fist the rain cane: as long as he is, banded with bronze, and full of seeds.</summary>
        public static void RainDancer(ModelActor m)
        {
            var look = new Folk
            {
                who = "raindancer", skin = Tan, hair = new Color(0.12f, 0.09f, 0.08f), tunic = new Color(0.86f, 0.84f, 0.76f), fold = new Color(0.64f, 0.62f, 0.56f),
                sash = new Color(0.14f, 0.28f, 0.60f), shoe = Tan, top = "bald", sleeves = false, hem = 0.05f, build = 0.96f,
            };
            var f = Clothe(m, look);
            var t = f.t;
            Color scale = new Color(0.38f, 0.52f, 0.56f), dark = new Color(0.22f, 0.33f, 0.40f), fin = new Color(0.66f, 0.36f, 0.20f), eye = new Color(0.07f, 0.07f, 0.09f);
            Color? Scales(Vector3 p) => (Mathf.FloorToInt(p.y * 30f) + Mathf.FloorToInt(p.x * 30f + 100f)) % 2 == 0 ? dark : (Color?)null;
            var ck = new Kit(t);
            float hx = f.hr.x;
            // the fish's head over his own, from the brow up: its nose points at the sky
            ck.On("Head").Paint(scale).Stain(Scales).Turned(new Vector3(0, 0, f.hc.z - 0.01f),
                new[] { (hx + 0.022f, f.hc.y + 0.074f), (hx + 0.028f, f.crown - 0.01f), (hx * 0.94f, f.crown + 0.065f), (hx * 0.56f, f.crown + 0.13f), (0.02f, f.crown + 0.17f) }, 12, f.hr.z / f.hr.x);
            ck.Stain(null).Paint(eye);
            foreach (int s in new[] { -1, 1 })
                ck.Egg(new Vector3(s * (hx + 0.020f), f.crown + 0.05f, f.hc.z + 0.01f), new Vector3(0.014f, 0.026f, 0.026f), 6, 4);
            // the rest of it down his back, carried by the spine
            float zb = f.pelvis.z - f.chestBack - 0.05f;
            float tailY = Mathf.Lerp(f.kneeY, f.pelvis.y, 0.30f);
            ck.On(f.Spine()).Paint(scale).Stain(Scales).Loft(new[]
            {
                (new Vector3(0, f.neck.y + 0.03f, zb + 0.03f), hx * 0.9f, 0.032f),
                (new Vector3(0, f.chest.y, zb), f.chestX * 0.96f, 0.042f),
                (new Vector3(0, f.waistY, zb + 0.01f), f.wx * 0.96f, 0.040f),
                (new Vector3(0, f.pelvis.y - 0.10f, zb + 0.005f), f.wx * 0.74f, 0.032f),
                (new Vector3(0, tailY, zb), f.wx * 0.40f, 0.022f),
            }, 2.6f, 10);
            ck.Stain(null).Paint(fin).Fin(new[] { new Vector3(-0.03f, tailY, zb), new Vector3(0.03f, tailY, zb) },
                                          new[] { new Vector3(-0.16f, tailY - 0.21f, zb - 0.01f), new Vector3(0.16f, tailY - 0.21f, zb - 0.01f) }, 0.014f);
            // a side fin on each shoulder
            foreach (int s in new[] { -1, 1 })
                ck.On("spine_03").Paint(fin).Fin(new[] { new Vector3(s * f.chestX * 0.9f, f.chest.y + 0.02f, zb + 0.02f), new Vector3(s * f.chestX * 0.9f, f.chest.y - 0.08f, zb + 0.02f) },
                                                 new[] { new Vector3(s * (f.chestX + 0.13f), f.chest.y - 0.06f, zb - 0.02f), new Vector3(s * (f.chestX + 0.10f), f.chest.y - 0.14f, zb - 0.02f) }, 0.012f);
            ck.Wear("Fish");
            // the rain cane: upright in his fist when his arm hangs, tipped level when the arm comes up
            Grip(t, "_r", out var grip, out var fingers, out var across, out var palm);
            var rk = new Kit(t);
            rk.On("hand_r").Frame(grip, across, fingers, palm);
            rk.Paint(new Color(0.70f, 0.56f, 0.30f)).Ribbon(new[] { new Vector2(0, -0.86f), new Vector2(0, 0.84f) }, new[] { 0.062f, 0.062f }, 0.062f);
            foreach (float y in new[] { -0.84f, -0.42f, 0.02f, 0.44f, 0.82f })
                rk.Paint(new Color(0.84f, 0.58f, 0.24f), 1).Ribbon(new[] { new Vector2(0, y - 0.03f), new Vector2(0, y + 0.03f) }, new[] { 0.076f, 0.076f }, 0.076f);
            rk.Frame();
            rk.Wear("Cane");
        }

        public static void Thurifer(ModelActor m)
        {
            var look = new Folk
            {
                who = "thurifer", skin = Tan, hair = new Color(0.14f, 0.10f, 0.10f), tunic = new Color(0.88f, 0.60f, 0.16f), fold = new Color(0.66f, 0.42f, 0.12f),
                sash = new Color(0.52f, 0.10f, 0.10f), shoe = new Color(0.30f, 0.18f, 0.12f), top = "bald", sleeves = false, hem = 0.82f, build = 1.1f,
            };
            var f = Clothe(m, look);
            var ck = new Kit(f.t);
            ck.On("Head").Paint(new Color(0.26f, 0.22f, 0.22f)).Egg(f.hc + new Vector3(0, -f.hr.y * 0.44f, f.hr.z * 0.30f), new Vector3(f.hr.x * 0.98f, f.hr.y * 0.44f, f.hr.z * 0.84f), 10, 6);
            // a band of red at the brow, and the soot that has settled on his shoulders
            ck.Paint(new Color(0.60f, 0.12f, 0.10f)).Turned(new Vector3(0, 0, f.hc.z), new[] { (f.hr.x + 0.012f, f.hc.y + 0.078f), (f.hr.x + 0.014f, f.hc.y + 0.110f) }, 12, f.hr.z / f.hr.x);
            ck.On("spine_03").Paint(new Color(0.34f, 0.30f, 0.28f)).Turned(new Vector3(0, 0, f.trunk.z), new[] { (0.09f, f.neck.y - 0.015f), (f.chestX + 0.052f, f.neck.y - 0.06f), (f.chestX + 0.056f, f.neck.y - 0.10f) }, 14, f.deepChest);
            ck.Wear("Cloth");
        }

        /// <summary>A Medusa: a doorkeeper's gown the green of deep water with a gold hem, a gold collar and
        /// gold on her bare arms, a face the colour of old bronze, and the hair. The hair is eleven snakes.
        /// They hang about her head while she is at them with the comb, and stand up when she looks.</summary>
        public static void Medusa(ModelActor m)
        {
            Color gold = new Color(0.96f, 0.76f, 0.28f), pallor = new Color(0.58f, 0.68f, 0.54f);
            var look = new Folk
            {
                who = "medusa", skin = pallor, hair = new Color(0.10f, 0.20f, 0.14f), tunic = new Color(0.09f, 0.31f, 0.27f), fold = new Color(0.05f, 0.20f, 0.19f),
                sash = gold, shoe = new Color(0.20f, 0.14f, 0.10f), top = "bald", sleeves = false, gold = true, hem = 0.97f, build = 0.96f, headScale = 1.14f,
            };
            var f = Clothe(m, look);
            var t = f.t;
            const float k = 1f, snake = 0.66f, thick = 0.70f;          // (her head grows with the pose, and the snakes on it with her head: so they are made shorter and thinner)
            // ---- gold: a broad collar, a band on each arm and each wrist
            var jk = new Kit(t);
            jk.On("spine_03").Paint(gold, 1).Turned(new Vector3(0, 0, f.trunk.z), new[] { (0.085f, f.neck.y - 0.02f), (0.15f, f.neck.y - 0.05f), (0.185f, f.neck.y - 0.085f) }, 14, f.deepChest);
            foreach (string side in new[] { "_l", "_r" })
            {
                Vector3 sh = t.At("upperarm" + side), el = t.At("lowerarm" + side), wr = t.At("hand" + side);
                jk.On("upperarm" + side).Paint(gold, 1).Egg(Vector3.Lerp(sh, el, 0.52f), new Vector3(0.030f, 0.076f, 0.080f), 8, 6);
                jk.On("lowerarm" + side).Paint(gold, 1).Egg(Vector3.Lerp(el, wr, 0.82f), new Vector3(0.026f, 0.062f, 0.064f), 8, 6);
            }
            jk.Wear("Gold");
            // ---- her eyes with the light in them: only there while she looks
            var gk = new Kit(t);
            gk.On("Head").Paint(new Color(0.74f, 1f, 0.62f), 0, 2.4f);
            foreach (int s in new[] { -1, 1 })
            {
                var d = new Vector3(0.36f * s, 0.10f, 0.93f).normalized;
                var c = f.hc + Vector3.Scale(d, f.hr) + new Vector3(0, 0, 0.010f);
                gk.Face(c + new Vector3(-0.027f, -0.022f, 0), c + new Vector3(0.027f, -0.022f, 0), c + new Vector3(0.027f, 0.022f, 0), c + new Vector3(-0.027f, 0.022f, 0), Vector3.forward);
            }
            var glare = gk.Wear("Glare");
            glare.enabled = false;
            // ---- the hair: each snake is two bones of its own on her head, so it can hang, sway and stand
            var headBone = m.Bone("Head");
            Vector3 OnHead(Vector3 p) => f.head + (p - f.head) * k;          // (her head is drawn a little large, and they grow from it as drawn)
            var plan = new (float az, float el, float len)[]
            {
                (0, 84, 0.25f), (-28, 60, 0.26f), (28, 60, 0.26f), (-64, 40, 0.31f), (64, 40, 0.31f), (-102, 32, 0.35f), (102, 32, 0.35f),
                (-140, 36, 0.35f), (140, 36, 0.35f), (-172, 44, 0.32f), (172, 44, 0.32f),
            };
            int n = plan.Length;
            var roots = new Transform[n];
            var tips = new Transform[n];
            var rear = new float[n];
            var bones = new System.Collections.Generic.List<Transform>();
            var origin = new Vector3[n];
            var ax = new Vector3[n]; var ay = new Vector3[n]; var az = new Vector3[n];
            Quaternion World(Vector3 y, Vector3 z) => Quaternion.LookRotation(t.rig.TransformDirection(t.FromTailor(z)), t.rig.TransformDirection(t.FromTailor(y)));
            for (int i = 0; i < n; i++)
            {
                float a = plan[i].az * Mathf.Deg2Rad, e = plan[i].el * Mathf.Deg2Rad;
                var d = new Vector3(Mathf.Sin(a) * Mathf.Cos(e), Mathf.Sin(e), Mathf.Cos(a) * Mathf.Cos(e));
                origin[i] = OnHead(f.hc + Vector3.Scale(d, f.hr) * 0.9f);
                // at rest: the ones on top lie forward and up, the rest hang out and down about her head
                Vector3 dir = i == 0 ? new Vector3(0, 0.75f, -0.5f) : i < 3 ? new Vector3(d.x * 0.9f, 0.45f, 0.65f) : new Vector3(d.x, d.y * 0.2f - 0.42f, d.z);
                ay[i] = dir.normalized;
                ax[i] = Vector3.Cross(Vector3.up, ay[i]);
                ax[i] = ax[i].sqrMagnitude < 0.001f ? Vector3.right : ax[i].normalized;
                az[i] = Vector3.Cross(ax[i], ay[i]);
                float fromUp = Vector3.Angle(ay[i], Vector3.up);
                rear[i] = Mathf.Max(0f, fromUp - (24f + 30f * ((i * 37) % 10) / 10f));
                roots[i] = new GameObject("sn" + i + "a").transform;
                roots[i].SetParent(headBone, false);
                roots[i].position = t.rig.TransformPoint(t.FromTailor(origin[i]));
                roots[i].rotation = World(ay[i], az[i]);
                tips[i] = new GameObject("sn" + i + "b").transform;
                tips[i].SetParent(roots[i], false);
                tips[i].position = t.rig.TransformPoint(t.FromTailor(origin[i] + ay[i] * plan[i].len * 0.5f * snake));
                tips[i].rotation = roots[i].rotation;
                bones.Add(roots[i]); bones.Add(tips[i]);
            }
            var sk = new Kit(m, t.rig, bones.ToArray());
            for (int i = 0; i < n; i++)
            {
                float len = plan[i].len * snake, half = len * 0.5f;
                Color body = i % 2 == 0 ? new Color(0.22f, 0.58f, 0.22f) : new Color(0.10f, 0.36f, 0.24f), band = new Color(0.05f, 0.17f, 0.10f);
                Color snout = i % 2 == 0 ? new Color(0.62f, 0.86f, 0.36f) : new Color(0.40f, 0.70f, 0.40f);
                Vector3 o = t.FromTailor(origin[i]), x = t.FromTailor(ax[i]), y = t.FromTailor(ay[i]), z = t.FromTailor(az[i]);
                sk.Frame(o, x, y, z);
                sk.Stain(p => Mathf.FloorToInt(Vector3.Dot(p - o, y) / 0.045f + 20f) % 3 == 0 ? band : (Color?)null);
                sk.On("sn" + i + "a").Paint(body).Tube(new[] { new Vector3(0, -0.03f, 0), new Vector3(0, half * 0.5f, 0), new Vector3(0, half + 0.01f, 0) }, new[] { 0.047f * thick, 0.043f * thick, 0.038f * thick }, 6);
                // the far half turns up at the end, and has the head on it
                var up1 = new Vector3(0, half + half * 0.5f, -half * 0.16f);
                var up2 = new Vector3(0, half + half * 0.92f, -half * 0.5f);
                sk.On("sn" + i + "b").Paint(body).Tube(new[] { new Vector3(0, half - 0.01f, 0), up1, up2 }, new[] { 0.038f * thick, 0.034f * thick, 0.030f * thick }, 6);
                sk.Stain(null);
                sk.Paint(snout).Egg(up2 + new Vector3(0, 0.024f, -0.016f) * thick, new Vector3(0.046f, 0.052f, 0.046f) * thick, 6, 4);
                sk.Paint(new Color(1f, 0.25f, 0.10f), 0, 1.6f).Egg(up2 + new Vector3(0, 0.05f, -0.04f) * thick, Vector3.one * 0.014f, 4, 3);       // (a tongue, or an eye: at this distance, a warning)
            }
            sk.Frame();
            sk.Wear("Hair");
            var restA = new Quaternion[n];
            var restB = new Quaternion[n];
            for (int i = 0; i < n; i++) { restA[i] = roots[i].localRotation; restB[i] = tips[i].localRotation; }
            Wakefire.Medusa who = null;
            bool looked = false;
            m.Posed += (a, dt) =>
            {
                if (!looked) { looked = true; who = a.sr ? a.sr.GetComponentInParent<Wakefire.Medusa>() : null; }
                float r = who ? who.Reared : a.anim == "stare" ? 1f : 0f;
                if (glare) glare.enabled = r > 0.35f;
                float time = a.life;
                for (int i = 0; i < n; i++)
                {
                    float ph = i * 1.7f;
                    float lift = -r * rear[i] + Mathf.Sin(time * (1.6f + r * 3.2f) + ph) * (5f + 7f * r);
                    float wig = Mathf.Sin(time * (2.1f + r * 4f) + ph * 1.3f) * (7f + 6f * r);
                    roots[i].localRotation = restA[i] * Quaternion.Euler(lift, 0, wig * 0.6f);
                    tips[i].localRotation = restB[i] * Quaternion.Euler(-r * 16f + Mathf.Sin(time * (2.4f + r * 4f) + ph + 1.1f) * (11f + 9f * r), 0, wig);
                }
            };
        }

        /// <summary>Where a closed fist holds a handle: the middle of the grip, the direction the fingers
        /// reach, the direction across the knuckles (little finger to forefinger), and the palm's facing.</summary>
        static void Grip(Tailor t, string side, out Vector3 grip, out Vector3 fingers, out Vector3 across, out Vector3 palm)
        {
            Vector3 hand = t.At("hand" + side), mid = t.At("middle_01" + side), fore = t.At("index_01" + side), little = t.At("pinky_01" + side);
            fingers = (mid - hand).normalized;
            across = fore - little;
            across = (across - fingers * Vector3.Dot(across, fingers)).normalized;
            palm = Vector3.Cross(fingers, across).normalized;
            if (palm.y > 0) palm = -palm;                       // at rest the arms are out level, palms down
            grip = hand + fingers * 0.085f + palm * 0.035f;
        }
    }

    /// <summary>Gestures layered on a clip by hand: the things no stock animation has, like a guard
    /// asleep on his feet or a watchman's head dropping and jerking back up.</summary>
    public static class Gesture
    {
        static float Ease(float k) { k = Mathf.Clamp01(k); return k * k * (3 - 2 * k); }

        /// <summary>A head falling forward in sleep.</summary>
        public static void Droop(ModelActor m, float amount)
        {
            // (somebody with a face keeps it where it can be seen: his head goes over to one side, and not down on his chest)
            if (m.face > 0)
            {
                float over = (m.face & 1) == 0 ? amount : -amount;
                m.Bend("spine_03", 3f * amount);
                m.Bend("neck_01", 3f * amount, 0, 5f * over);
                m.Bend("Head", 5f * amount, 0, 9f * over);
                return;
            }
            m.Bend("spine_03", 7f * amount);
            m.Bend("neck_01", 14f * amount);
            m.Bend("Head", 24f * amount);
        }

        /// <summary>A sleeper's yawn, on top of however they are sleeping: the head comes up and back, the arms out a little (k: 0..1..0).</summary>
        public static void Stretch(ModelActor m, float k)
        {
            Droop(m, -1.7f * k);
            m.Bend("spine_03", -8f * k);
            Arms(m, -10f * k, 22f * k);
        }

        static void Arms(ModelActor m, float pitch, float spread = 0, float elbow = 0)
        {
            m.Bend("upperarm_l", pitch, 0, -spread);
            m.Bend("upperarm_r", pitch, 0, spread);
            if (elbow != 0) { m.Bend("lowerarm_l", elbow); m.Bend("lowerarm_r", elbow); }
        }

        public static Action<ModelActor, float> Asleep(float droop = 0.8f, float sway = 2.5f) => (m, n) =>
        {
            Droop(m, droop + Mathf.Sin(m.life * 1.5f) * 0.07f);
            m.Bend("spine_01", 0, 0, Mathf.Sin(m.life * 0.62f) * sway);
        };

        /// <summary>Asleep leaning on a spear: the weight on one hip, the helmet down on the chest.</summary>
        public static Action<ModelActor, float> Leaning => (m, n) =>
        {
            m.Bend("pelvis", 3f, 0, 7f);
            m.Bend("spine_02", 0, 0, -5f);
            Droop(m, 1.15f + Mathf.Sin(m.life * 1.4f) * 0.08f);
        };

        public static Action<ModelActor, float> Lying => (m, n) =>
        {
            var chest = m.Bone("spine_02");
            if (chest) chest.localScale = Vector3.one * (1f + Mathf.Sin(m.life * 1.5f) * 0.035f);
        };

        public static Action<ModelActor, float> Sleepwalk => (m, n) =>
        {
            Arms(m, -74f, 4f);
            Droop(m, 0.95f);
            m.Bend("spine_01", 0, 0, Mathf.Sin(m.life * 1.1f) * 3f);
        };

        public static Action<ModelActor, float> Kneading => (m, n) => Droop(m, 0.9f + Mathf.Sin(m.life * 1.5f) * 0.06f);

        public static Action<ModelActor, float> Cower => (m, n) =>
        {
            Arms(m, -150f, 14f, -70f);
            Droop(m, 0.8f);
            m.Bend("spine_02", 0, 0, Mathf.Sin(m.life * 31f) * 1.6f);       // shaking
        };

        public static Action<ModelActor, float> Point => (m, n) => { m.Bend("upperarm_r", -82f * Ease(n * 3f), -8f); };

        // ---- the harbour's sleepers: each stopped in the middle of what he was doing, and still doing it
        /// <summary>The stamp up, about to come down on something: it has been about to for forty nights.</summary>
        public static Action<ModelActor, float> StampUp => (m, n) =>
        {
            Droop(m, 0.95f + Mathf.Sin(m.life * 1.5f) * 0.06f);
            m.Bend("upperarm_r", -112f + Mathf.Sin(m.life * 0.9f) * 3f, -6f);
            m.Bend("lowerarm_r", -58f);
        };

        /// <summary>A mallet over a drum: the arm right up, the other hand flat on the skin.</summary>
        public static Action<ModelActor, float> MalletUp => (m, n) =>
        {
            Droop(m, 0.8f + Mathf.Sin(m.life * 1.5f) * 0.06f);
            m.Bend("upperarm_r", -148f + Mathf.Sin(m.life * 0.8f) * 4f, 0, 8f);
            m.Bend("upperarm_l", -48f, 0, -6f);
            m.Bend("lowerarm_l", -30f);
        };

        /// <summary>Asleep halfway up the rigging: one arm straight up to what he is holding, the rest of him hanging off it.</summary>
        public static Action<ModelActor, float> HangOn => (m, n) =>
        {
            Droop(m, 1.0f);
            m.Bend("upperarm_l", -172f, 0, -4f);
            m.Bend("spine_01", 0, 0, 4f + Mathf.Sin(m.life * 0.7f) * 2.5f);
            m.Bend("thigh_r", 0, 0, 5f);
        };

        /// <summary>Both arms out in front and a little down, round something heavy: he has not put it down.</summary>
        public static Action<ModelActor, float> Lugging => (m, n) =>
        {
            Droop(m, 0.85f + Mathf.Sin(m.life * 1.5f) * 0.05f);
            Arms(m, -58f, -10f, -34f);
            m.Bend("spine_01", 5f);
        };

        /// <summary>The sounding line in one fist, held out over the edge; the other hand ready to haul.</summary>
        public static Action<ModelActor, float> Sounding => (m, n) =>
        {
            Droop(m, 0.7f + Mathf.Sin(m.life * 1.5f) * 0.06f);
            m.Bend("upperarm_r", -70f, 0, 10f);
            m.Bend("upperarm_l", -34f, 0, -8f);
            m.Bend("lowerarm_l", -46f);
        };

        /// <summary>One hand flat on a plank at the height of his hip, the other hanging: he is asking it.</summary>
        public static Action<ModelActor, float> HandOn => (m, n) =>
        {
            Droop(m, 1.0f + Mathf.Sin(m.life * 1.5f) * 0.05f);
            m.Bend("upperarm_r", -40f, 0, 16f);
            m.Bend("lowerarm_r", -20f);
        };

        /// <summary>An arm on the table, locked with another man's: it has not moved in forty nights.</summary>
        public static Action<ModelActor, float> ArmLock => (m, n) =>
        {
            Droop(m, 0.7f + Mathf.Sin(m.life * 1.5f) * 0.05f);
            m.Bend("spine_01", 13f);
            m.Bend("upperarm_r", -64f, 0, 14f);
            m.Bend("lowerarm_r", -98f + Mathf.Sin(m.life * 0.9f) * 3f);
            m.Bend("upperarm_l", -30f, 0, -10f);
            m.Bend("lowerarm_l", -48f);
        };

        /// <summary>Bent over a sail with the needle through and the thread not pulled.</summary>
        public static Action<ModelActor, float> Stitching => (m, n) =>
        {
            Droop(m, 0.9f + Mathf.Sin(m.life * 1.5f) * 0.05f);
            m.Bend("spine_01", 20f);
            m.Bend("spine_02", 10f);
            m.Bend("upperarm_r", -54f, 0, 8f);
            m.Bend("lowerarm_r", -42f);
            m.Bend("upperarm_l", -32f, 0, -8f);
            m.Bend("lowerarm_l", -26f);
        };

        /// <summary>A censer going round overhead: the right arm up, the wrist doing the work.</summary>
        public static Action<ModelActor, float> Swing => (m, n) =>
        {
            float t = m.life * 4.6f;
            m.Bend("upperarm_r", -152f + Mathf.Sin(t) * 9f, 0, 10f + Mathf.Cos(t) * 9f);
            m.Bend("lowerarm_r", Mathf.Sin(t) * 22f - 10f, 0, Mathf.Cos(t) * 22f);
            m.Bend("spine_02", 0, Mathf.Sin(t) * 4f, 0);
        };

        /// <summary>Bent over with both hands at his throat, coughing.</summary>
        public static Action<ModelActor, float> Cough => (m, n) =>
        {
            float k = Mathf.Abs(Mathf.Sin(m.life * 8.5f));
            m.Bend("spine_02", 16f + k * 12f);
            m.Bend("upperarm_l", -64f, 22f); m.Bend("upperarm_r", -64f, -22f);
            m.Bend("lowerarm_l", -96f); m.Bend("lowerarm_r", -96f);
            Droop(m, 0.5f + k * 0.4f);
        };

        public static Action<ModelActor, float> Shrug => (m, n) =>
        {
            float k = Ease(n * 3f);
            m.Bend("clavicle_l", 0, 0, 14f * k);
            m.Bend("clavicle_r", 0, 0, -14f * k);
            m.Bend("lowerarm_l", -58f * k, 20f * k);
            m.Bend("lowerarm_r", -58f * k, -20f * k);
            m.Bend("Head", 0, 0, 9f * k);
        };

        public static Action<ModelActor, float> Sigh => (m, n) =>
        {
            float k = Mathf.Sin(Mathf.Clamp01(n) * Mathf.PI);
            m.Bend("spine_03", 10f * k);
            Droop(m, 0.55f * k);
        };

        // ---- Azar
        public static Action<ModelActor, float> NodOff => (m, n) =>
        {
            float k = Ease(n);
            Droop(m, 1.35f * k);
            m.Bend("spine_01", 9f * k);
        };

        public static Action<ModelActor, float> WakeUp => (m, n) =>
        {
            float k = 1f - Ease(n * 1.7f);
            Droop(m, 1.35f * k - Mathf.Sin(Mathf.Clamp01(n) * Mathf.PI) * 0.35f);        // snaps past upright and settles
            m.Bend("spine_01", 9f * k);
        };

        public static Action<ModelActor, float> Doze => (m, n) =>
        {
            float k = Ease(n);
            Droop(m, 1.4f * k + Mathf.Sin(m.life * 1.5f) * 0.07f * k);
            m.Bend("spine_01", 8f * k, 0, Mathf.Sin(m.life * 0.7f) * 3f * k);
        };

        public static Action<ModelActor, float> Yawn => (m, n) =>
        {
            float k = Mathf.Sin(Mathf.Clamp01(n) * Mathf.PI);
            Droop(m, -0.9f * k);
            m.Bend("spine_03", -9f * k);
            Arms(m, -12f * k, 26f * k);
        };

        /// <summary>The watchman's head sinks... and jerks back up.</summary>
        public static Action<ModelActor, float> CatchHimself => (m, n) =>
        {
            float k = n < 0.72f ? Ease(n / 0.72f) : 1f - Ease((n - 0.72f) / 0.12f);
            Droop(m, 1.25f * k - (n > 0.84f ? Mathf.Sin((n - 0.84f) / 0.16f * Mathf.PI) * 0.3f : 0f));
        };

        /// <summary>Tips the shoulders so an overhead chop comes down across the body instead.</summary>
        public static Action<ModelActor, float> Across(float degrees) => (m, n) =>
        {
            float k = Mathf.Sin(Mathf.Clamp01(n * 1.15f) * Mathf.PI);
            m.Bend("spine_02", 0, 0, degrees * k);
            m.Bend("spine_03", 0, 0, degrees * 0.45f * k);
            m.Bend("Head", 0, 0, -degrees * 0.6f * k);
        };

        /// <summary>The last cut of the combo leaves the ground: up with the blade, down with all his weight.</summary>
        public static Action<ModelActor, float> Leap => (m, n) =>
        {
            float k = Mathf.Clamp01(n / 0.5f);
            m.height = Mathf.Sin(k * Mathf.PI) * 0.34f;
            m.Bend("spine_01", 10f * Mathf.Clamp01((n - 0.4f) / 0.2f) * (1f - Mathf.Clamp01((n - 0.8f) / 0.2f)));
        };

        public static Action<ModelActor, float> Block => (m, n) =>
        {
            m.Bend("upperarm_l", -62f, 38f);
            m.Bend("lowerarm_l", -64f, 20f);
        };

        /// <summary>The eleventh step of the rain dance, held for forty nights: one knee up, and asleep on the other leg.</summary>
        public static Action<ModelActor, float> OneLeg => (m, n) =>
        {
            Droop(m, 0.6f);
            Knee(m, 1f);
            m.Bend("spine_01", 0, 0, Mathf.Sin(m.life * 0.9f) * 2.2f);        // a man asleep on one leg is never quite still
        };

        /// <summary>One knee out to the side and the foot against the other leg: the way a heron stands, and a rain-dancer.</summary>
        public static void Knee(ModelActor m, float k)
        {
            m.Bend("thigh_l", -10f * k, 0, -58f * k);
            m.Bend("calf_l", 0, 0, 112f * k);
        }

        /// <summary>The cane held out level at arm's length: tipped, so that everything in it runs to the far end.</summary>
        public static Action<ModelActor, float> Tipped => (m, n) => m.Bend("upperarm_r", 0, 0, 78f);

        /// <summary>The same step danced, in a dream, four thousand times: the knee comes up and goes down again.</summary>
        public static Action<ModelActor, float> RainStep => (m, n) =>
        {
            float k = 0.5f + 0.5f * Mathf.Sin(m.life * 5.2f);
            Knee(m, k);
            m.height = Mathf.Abs(Mathf.Sin(m.life * 5.2f)) * 0.05f;
            Tipped(m, n);
        };

        /// <summary>A sentinel at the charge: the spear comes down level.</summary>
        /// <summary>Both arms out in front at the height of the chest: a man walking a door along.</summary>
        public static Action<ModelActor, float> Carry => (m, n) =>
        {
            m.Bend("upperarm_r", -70f, -8f);
            m.Bend("upperarm_l", -70f, 8f);
        };

        public static Action<ModelActor, float> Level => (m, n) =>
        {
            m.Bend("upperarm_r", -78f, -6f);
            m.Bend("spine_02", 10f);
        };
    }
}
