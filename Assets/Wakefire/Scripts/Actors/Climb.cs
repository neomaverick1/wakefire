// A man on a ladder, or on a stair along a wall. He is not a man running with a wall behind him: one hand and the
// other foot go up together, while all the rest of him hangs on the two that stay; and what stays, stays on its rung
// until it lets go of it. So none of this is a drawn loop. Where each hand and foot is follows from how far up he is,
// and from where the rungs (or the treads) are drawn: it runs backwards when he comes down, stops when he stops, and
// a hand is always on a rung there is.
//   Holds says where the rungs of one ladder, or the treads of one stair, are on the map.
//   Pose lays it over the figure, after the clip: two bones and a target for every limb.
using UnityEngine;

namespace Wakefire
{
    /// <summary>The rungs of a ladder or the treads of a stair, as they are drawn, in tiles of the map.</summary>
    public class Holds
    {
        public bool ladder;
        public int count;                   // rungs, or treads
        public Vector2 foot;                // where hold 0 is: the ground at its foot
        public Vector2 step;                // from one to the next
        public float wide;                  // half the width of the ladder, to its poles
        /// <summary>Which way he faces on it.</summary>
        public Facing facing;

        /// <summary>The wall's ladders lean out half a tile, reach a fifth of a tile over the roof and have a rung every third of a tile
        /// (Art/pixel/town.py, ladder); the stairs along a wall have a tread every quarter of a tile of height (stairs).</summary>
        public static Holds Of(MarkerJson mk)
        {
            var h = new Holds { ladder = mk.who == "ladder" };
            if (h.ladder)
            {
                // the marker runs from nine pixels under the wall's foot to three under the edge of the roof
                float wall = -mk.h - 6f, all = (0.5f + 0.2f) * 16f + wall;
                h.count = Mathf.Max(2, (int)(wall / 16f / 0.3f));
                h.foot = Map.ToWorld(mk.x, mk.y - 1f);
                h.step = new Vector2(0, all / (h.count + 1) / 16f);
                h.wide = 0.2f;
                h.facing = Facing.Up;
            }
            else
            {
                // from three pixels short of its first tread to ten short of the end of its last
                float sgn = Mathf.Sign(mk.w), wall = -mk.h, x0 = mk.x + 3f * sgn, x1 = mk.x + mk.w + 10f * sgn;
                h.count = Mathf.Max(2, Mathf.RoundToInt(wall / 16f / 0.25f));
                h.step = new Vector2((x1 - x0) / h.count, wall / h.count) / 16f;
                h.foot = Map.ToWorld(x0 - (x1 - x0) * 0.5f / h.count, mk.y);
                h.wide = 0.27f;
                h.facing = sgn > 0 ? Facing.Right : Facing.Left;
            }
            return h;
        }

        public Vector2 At(float i) => foot + step * i;
        /// <summary>How many holds up something at this place is (a stair is counted along its slope).</summary>
        public float Up(Vector2 p) => Vector2.Dot(p - foot, step) / step.sqrMagnitude;
    }

    public static class Climb
    {
        // ---- what the test asks: how far a hand or foot that has hold of something moves on it, how far off its hold it is, and how many holds
        public static float Slipped, Short;
        public static readonly float[] SlipOf = new float[4], ShortOf = new float[4];          // right hand, left hand, right foot, left foot
        public static readonly float[] FarOf = new float[4], NearOf = new float[4];           // how far out, and how near, it is asked to reach (1 = as long as it is)
        static float asked;
        public static int Taken;
        static bool watching;
        static readonly Vector2[] held = new Vector2[4];
        static readonly float[] heldOn = new float[4];
        public static void Watch() { watching = true; Slipped = Short = 0; Taken = 0; for (int i = 0; i < 4; i++) { heldOn[i] = float.NaN; SlipOf[i] = ShortOf[i] = FarOf[i] = 0; NearOf[i] = 9; } }
        static void Look(int limb, ModelActor m, State s, string bone, Vector3 to, float hold, float air)
        {
            if (!watching) return;
            var b = m.Bone(bone);
            if (!b || air > 0 || s.weight < 0.999f) { heldOn[limb] = float.NaN; return; }
            FarOf[limb] = Mathf.Max(FarOf[limb], asked); NearOf[limb] = Mathf.Min(NearOf[limb], asked);
            Vector2 at = s.pos + m.Offset(b.position);
            ShortOf[limb] = Mathf.Max(ShortOf[limb], m.Offset(b.position - to + m.anchor.position).magnitude);
            Short = Mathf.Max(Short, ShortOf[limb]);
            if (heldOn[limb] != hold) { heldOn[limb] = hold; held[limb] = at; Taken++; }
            else { SlipOf[limb] = Mathf.Max(SlipOf[limb], Vector2.Distance(at, held[limb])); Slipped = Mathf.Max(Slipped, SlipOf[limb]); }
        }

        // how far over his own feet each limb takes hold, in tiles of the picture, and how much of a cycle it is in the air
        const float HandHigh = 2.22f, FootHigh = 0.54f, Air = 0.42f;
        // (they were measured on Azar as he was in 3.1.11: somebody made smaller or bigger since takes hold that much lower or higher)
        static float Sized(ModelActor m) => m.def != null && m.def.sized > 0f ? m.def.sized : 1f;
        // on a stair he takes the treads two at a time, and each foot comes down this many treads ahead of him
        const float Two = 2f, Ahead = 2.1f;

        static float Ease(float k) { k = Mathf.Clamp01(k); return k * k * (3 - 2 * k); }

        /// <summary>Where a limb is when he is this many holds up: the hold it is on, or how far it is on the way to the next but one.
        /// Every other hold is its own (even: 0, odd: 1). air: 0 on a hold, 1 half way between two.</summary>
        static float Hold(float up, float high, int own, out float air)
        {
            float v = up + high, n = Mathf.Floor((v - own) / 2f), j = n * 2f + own, k = (v - j) / 2f;
            air = 0;
            if (k <= 1f - Air) return j;
            k = (k - (1f - Air)) / Air;
            air = Mathf.Sin(k * Mathf.PI);
            return j + 2f * Ease(k);
        }

        /// <summary>Two bones and what is at the end of them, brought to a place; the joint between them goes the way it is told.</summary>
        public static void Reach(Transform a, Transform b, Transform c, Vector3 to, Vector3 joint, float k)
        {
            if (!a || !b || !c || k <= 0.001f) return;
            to = Vector3.Lerp(c.position, to, k);
            Vector3 at = a.position, line = to - at;
            float l1 = (b.position - at).magnitude, l2 = (c.position - b.position).magnitude;
            asked = line.magnitude / Mathf.Max(0.01f, l1 + l2);
            float d = Mathf.Clamp(line.magnitude, Mathf.Abs(l1 - l2) + 0.01f, (l1 + l2) * 0.995f);
            if (line.sqrMagnitude < 0.0001f || l1 < 0.01f || l2 < 0.01f) return;
            line.Normalize();
            var side = joint - line * Vector3.Dot(joint, line);
            var was = b.position - at;
            was -= line * Vector3.Dot(was, line);
            side = side.sqrMagnitude < 0.0001f ? was : side.normalized;
            if (k < 0.999f && was.sqrMagnitude > 0.0001f) side = Vector3.Slerp(was.normalized, side.normalized, k);
            float cos = Mathf.Clamp((l1 * l1 + d * d - l2 * l2) / (2f * l1 * d), -1f, 1f);
            var mid = at + line * (l1 * cos) + side.normalized * (l1 * Mathf.Sqrt(1f - cos * cos));
            a.rotation = Quaternion.FromToRotation(b.position - at, mid - at) * a.rotation;
            b.rotation = Quaternion.FromToRotation(c.position - b.position, at + line * d - b.position) * b.rotation;
        }

        /// <summary>A hand closed round a rung: the back of it to us, the fingers over the top, the thumbs towards each other.</summary>
        static void Grip(ModelActor m, string s, float k)
        {
            var hand = m.Bone("hand" + s); var finger = m.Bone("middle_01" + s); var thumb = m.Bone("thumb_01" + s);
            if (!hand || !finger || !thumb) return;
            var f = m.Frame;
            Vector3 along = (finger.position - hand.position).normalized, across = thumb.position - hand.position;
            across = (across - along * Vector3.Dot(across, along)).normalized;
            Vector3 up = (f * new Vector3(0, 0.86f, 0.5f)).normalized, inward = f * (s == "_l" ? Vector3.right : Vector3.left);
            var turn = Quaternion.LookRotation(up, inward) * Quaternion.Inverse(Quaternion.LookRotation(along, across));
            hand.rotation = Quaternion.Slerp(hand.rotation, turn * hand.rotation, k);
            var axis = f * Vector3.right;
            foreach (var name in Fingers)
                for (int i = 1; i <= 2; i++)
                {
                    var b = m.Bone(name + i + s);
                    if (b) b.rotation = Quaternion.AngleAxis(62f * k, axis) * b.rotation;
                }
        }
        static readonly string[] Fingers = { "index_0", "middle_0", "ring_0", "pinky_0" };

        /// <summary>A place on the picture (tiles from his feet), so far north of him, as a point of the stage.</summary>
        static Vector3 Stage(ModelActor m, Vector2 from, float north)
        {
            const float up = 0.8660254f, deep = 0.5f;           // (the stage is looked down on at thirty degrees)
            return m.anchor.TransformPoint(new Vector3(from.x, (from.y - deep * north) / up, north));
        }

        /// <summary>Everything a climb needs to know, kept by whoever is climbing.</summary>
        public class State
        {
            public Holds on;
            public Vector2 pos;             // where his feet are taken to be
            public float weight;            // how much of the climb there is in him: 0 stepping up to it, 1 on it
            public float way = 1;           // up or down
            public float look;              // eased: -1 looking down past his arm, 1 up at where he is going
        }

        /// <summary>For Azar's figure: the climb he is on.</summary>
        public static void Hero(ModelActor m, float n)
        {
            var p = Player.I;
            if (p && p.anim.model == m) Pose(m, p.climb, Time.deltaTime);
        }

        public static void Pose(ModelActor m, State s, float dt)
        {
            if (s.on == null || s.weight <= 0.001f) return;
            if (s.on.ladder) Ladder(m, s, dt); else Stair(m, s, dt);
        }

        static void Ladder(ModelActor m, State s, float dt)
        {
            var on = s.on;
            float z = Sized(m);
            float k = Ease(s.weight), up = on.Up(s.pos), rung = on.step.y, swing = Mathf.Sin((up + HandHigh * z / rung) * Mathf.PI);
            var f = m.Frame;
            // the weight goes over on to the side that is holding, and the shoulders turn after the hand that is reaching
            m.rig.position += f * new Vector3(swing * 0.045f * k, -0.03f * k, 0.03f * k);
            m.Bend("pelvis", 5f * k, 0, swing * 3f * k);
            m.Bend("spine_02", 4f * k, swing * 7f * k, -swing * 5f * k);
            m.Bend("spine_03", 2f * k, swing * 5f * k, -swing * 3f * k);
            s.look = Mathf.MoveTowards(s.look, s.way, dt * 5f);
            float down = Mathf.Clamp01(-s.look), high = Mathf.Clamp01(s.look);
            m.Bend("neck_01", (-10f * high + 14f * down) * k, 18f * down * k);
            m.Bend("Head", (-16f * high + 22f * down) * k, (30f * down - swing * 6f) * k);

            for (int side = 0; side < 2; side++)
            {
                bool right = side == 0;
                string b = right ? "_r" : "_l";
                float x = right ? 1f : -1f;
                // ---- the hand: on its rung, or on the end of the pole when there are no more rungs
                float h = Hold(up, HandHigh * z / rung, right ? 0 : 1, out float air);
                float top = on.count + 1;
                float past = Mathf.InverseLerp(top + 0.2f, top - 0.8f, h);                 // (0 on the head of the pole, 1 on a rung)
                h = Mathf.Min(h, top);
                Vector2 at = on.At(h) - s.pos;
                float still = Mathf.InverseLerp(0.75f * z, 1.05f * z, at.y);                       // he pushes himself up off it, and lets go at his hip
                at.x += x * Mathf.Lerp(on.wide, 0.135f * z, past);
                float lean = 0.20f + 0.16f * Mathf.Max(0, at.y);
                var grip = Stage(m, at, lean - 0.13f * air);
                Reach(m.Bone("upperarm" + b), m.Bone("lowerarm" + b), m.Bone("hand" + b), grip, f * new Vector3(x * 0.8f, -0.75f, -0.35f), k * still);
                Look(side, m, s, "hand" + b, grip, h, still < 1f || h >= top ? 1f : air);
                Grip(m, b, k * still * (1f - 0.6f * air));
                // ---- the foot: the ball of it on the rung, the knee out past the pole
                float g = Hold(up, FootHigh * z / rung, right ? 1 : 0, out air);
                at = on.At(g) - s.pos;
                at.x += x * 0.115f * z;
                float ground = Mathf.InverseLerp(0.4f, -0.4f, g), roof = Mathf.InverseLerp(top - 0.9f, top - 0.1f, g);
                float flat = Mathf.Max(ground, roof);                                      // (off the ladder it is a step on the ground, no longer than a step is)
                at.y = Mathf.Lerp(at.y, Mathf.Clamp(at.y, -0.10f, 0.15f), flat);
                float north = Mathf.Lerp(0.16f + 0.16f * Mathf.Max(0, at.y), at.y / 0.5f, flat);
                Foot(m, s, 2 + side, b, Stage(m, at, north - 0.16f * air), f * new Vector3(x * 0.55f, 0.1f, 1f), -14f + 26f * air, k, g, flat > 0 ? 1f : air);
            }
        }

        static void Stair(ModelActor m, State s, float dt)
        {
            var on = s.on;
            float k = Ease(s.weight), up = on.Up(s.pos), sgn = Mathf.Sign(on.step.x), swing = Mathf.Sin((up + Ahead) / Two * Mathf.PI);
            var f = m.Frame;
            bool rising = s.way > 0;
            // leaning into it going up, back against it coming down; the arms go against the legs
            m.Bend("spine_01", (rising ? 9f : -3f) * k);
            m.Bend("spine_03", (rising ? 5f : 2f) * k, swing * 6f * k);
            m.Bend("Head", (rising ? -8f : 12f) * k);
            m.rig.position += f * new Vector3(0, -0.05f * k * (0.4f + 0.6f * Mathf.Abs(swing)), 0);
            m.Bend("upperarm_l", (-6f + 24f * swing) * k); m.Bend("lowerarm_l", (-26f + 10f * swing) * k);
            m.Bend("upperarm_r", (-6f - 24f * swing) * k); m.Bend("lowerarm_r", (-26f - 10f * swing) * k);
            // where each foot is; and if the one that stays behind on its tread is further off than his leg is long, he gives at the knee of the other
            float sink = 0;
            for (int side = 0; side < 2; side++)
            {
                bool right = side == 0;
                float g = Hold(up / Two, Ahead / Two, right ? 0 : 1, out float air) * Two;
                Vector2 at = on.At(g) - s.pos;
                if (g < 0.5f) at.y = on.foot.y - s.pos.y;                 // (the street he comes to it from)
                if (g > on.count) at.y = on.At(on.count).y - s.pos.y;     // (and the level of the roof he comes to)
                float x = right ? 1f : -1f, north = -x * (sgn > 0 ? 1f : -1f) * 0.10f;
                at.y += 0.10f * air + 0.5f * north;
                treadOf[side] = g; airOf[side] = air; footTo[side] = Stage(m, at, north);
                sink = Mathf.Max(sink, Short0(m, right ? "_r" : "_l", footTo[side]) * (1f - air));
            }
            m.rig.position -= f * new Vector3(0, Mathf.Min(sink, 0.3f) * k, 0);
            for (int side = 0; side < 2; side++) LetGo(m, side == 0 ? "_r" : "_l", side);
            for (int side = 0; side < 2; side++)
            {
                float x = side == 0 ? 1f : -1f;
                Foot(m, s, 2 + side, side == 0 ? "_r" : "_l", footTo[side], f * new Vector3(x * 0.12f, 0.1f, 1f), 18f * airOf[side] * (rising ? 1f : -1f), k, treadOf[side], airOf[side]);
            }
        }
        static readonly Vector3[] footTo = new Vector3[2];
        static readonly float[] treadOf = new float[2], airOf = new float[2];

        /// <summary>A tread that is further off than his leg is long, whatever his hips do, he has to let go of: that foot is on its way a moment sooner.</summary>
        static void LetGo(ModelActor m, string b, int side)
        {
            Transform hip = m.Bone("thigh" + b), knee = m.Bone("calf" + b), foot = m.Bone("foot" + b);
            if (!hip || !knee || !foot) return;
            Vector3 ankle = m.Frame * new Vector3(0, 0.09f, -0.10f), d = footTo[side] + ankle - hip.position;
            float most = ((knee.position - hip.position).magnitude + (foot.position - knee.position).magnitude) * 0.998f;
            if (d.magnitude <= most) return;
            footTo[side] = hip.position + d.normalized * most - ankle;
            airOf[side] = Mathf.Max(airOf[side], 0.5f);
        }

        /// <summary>How far down his hips have to come for this leg to reach that place.</summary>
        static float Short0(ModelActor m, string b, Vector3 to)
        {
            Transform hip = m.Bone("thigh" + b), knee = m.Bone("calf" + b), foot = m.Bone("foot" + b);
            if (!hip || !knee || !foot) return 0;
            to += m.Frame * new Vector3(0, 0.09f, -0.10f);
            float most = ((knee.position - hip.position).magnitude + (foot.position - knee.position).magnitude) * 0.985f;
            var from = hip.position - to;
            float high = Vector3.Dot(from, m.Frame * Vector3.up), left = high * high - from.sqrMagnitude + most * most;
            return from.magnitude <= most || left < 0 ? 0 : Mathf.Max(0, high - Mathf.Sqrt(left));
        }

        static void Foot(ModelActor m, State s, int limb, string b, Vector3 to, Vector3 knee, float toes, float k, float hold, float air)
        {
            var foot = m.Bone("foot" + b);
            if (!foot) return;
            var was = foot.rotation;
            to += m.Frame * new Vector3(0, 0.09f, -0.10f);                    // (the ankle, over the ball of the foot)
            Reach(m.Bone("thigh" + b), m.Bone("calf" + b), foot, to, knee, k);
            Look(limb, m, s, "foot" + b, to, hold, air);
            foot.rotation = Quaternion.Slerp(foot.rotation, Quaternion.AngleAxis(toes, m.Frame * Vector3.right) * was, k);
        }
    }
}
