// What makes one of them different from the next, before he has said a word: how tall he is and how wide, how he holds himself, and what he has in his
// hands. His face is Faces' business and his clothes are in People; this is the rest of him. Everybody in the game who is not in armour is in this list.
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public static partial class Cast
    {
        /// <summary>How somebody is made and how he stands. Lengths are in metres of him, angles in degrees.</summary>
        public class Way
        {
            public float tall = 1f, wide = 1f, head = 1f, belly, hunch, back, nose = 0.022f;     // back: he leans back from the hips, the way a big man has to
            public string stand = "", thing = "";
            public bool bare;                    // nothing over his chest but his chest
        }

        public static readonly Dictionary<string, Way> Ways = new Dictionary<string, Way>
        {
            // ---- the town
            { "baker", new Way { tall = 0.90f, wide = 1.40f, belly = 0.45f, back = 4f, stand = "hold", thing = "loaves" } },
            { "potter", new Way { tall = 0.94f, wide = 1.02f, hunch = 8f, nose = 0.032f, stand = "hold", thing = "pot" } },
            { "oracle", new Way { tall = 1.02f, wide = 0.90f, stand = "hold", thing = "bowl" } },
            { "fisher", new Way { tall = 1.05f, wide = 0.92f, nose = 0.030f, stand = "shoulder", thing = "rod" } },
            { "priest", new Way { tall = 1.04f, wide = 1.04f, nose = 0.030f, stand = "staff", thing = "crescent" } },
            { "sleeper_a", new Way { wide = 1.05f, stand = "hips" } },
            { "sleeper_b", new Way { tall = 0.97f, wide = 1.34f, nose = 0.030f, stand = "fold" } },
            { "sleeper_c", new Way { tall = 1.02f, wide = 0.86f, stand = "scratch" } },
            { "captain_child", new Way { head = 0.90f, stand = "present", thing = "toysword" } },
            { "gran", new Way { tall = 0.80f, wide = 0.98f, hunch = 14f, nose = 0.034f, stand = "staff", thing = "cane" } },
            { "belu", new Way { tall = 0.94f, wide = 0.96f, hunch = 9f, nose = 0.034f, stand = "present", thing = "fig" } },
            { "poet", new Way { tall = 1.03f, wide = 0.82f, stand = "hold", thing = "lyre" } },
            { "herald", new Way { tall = 1.02f, wide = 1.10f, back = 6f, nose = 0.030f, stand = "horn", thing = "horn" } },
            { "servant", new Way { wide = 0.82f, nose = 0.028f, stand = "tray", thing = "tray" } },
            // ---- the dead at home, and three thieves who are not
            { "namtar", new Way { tall = 1.02f, wide = 0.98f, nose = 0.030f, stand = "write", thing = "tablet" } },
            { "t_sweeper", new Way { tall = 0.95f, wide = 1.02f, stand = "broom", thing = "broom" } },
            { "t_shepherd", new Way { tall = 0.98f, wide = 0.96f, hunch = 6f, nose = 0.034f, stand = "staff", thing = "crook" } },
            { "t_proud", new Way { tall = 1.04f, wide = 1.14f, back = 9f, nose = 0.030f, stand = "hips" } },
            { "t_wife", new Way { tall = 0.95f, wide = 0.98f, stand = "fold" } },
            { "t_husband", new Way { tall = 0.92f, wide = 1.36f, belly = 0.40f, back = 3f, nose = 0.034f, stand = "belly" } },
            { "t_rich", new Way { tall = 0.95f, wide = 1.62f, belly = 0.60f, back = 7f, stand = "belly" } },
            { "t_knocker", new Way { wide = 0.90f, nose = 0.028f, stand = "scratch" } },
            { "t_scribe", new Way { tall = 0.95f, wide = 0.82f, hunch = 13f, nose = 0.030f, stand = "write", thing = "tablet" } },
            { "t_listener", new Way { tall = 0.86f, wide = 0.96f, hunch = 13f, stand = "ear" } },
            { "t_watchman", new Way { tall = 1.02f, wide = 1.22f, belly = 0.25f, nose = 0.034f, stand = "staff", thing = "lamp" } },
            { "robber", new Way { wide = 1.02f, hunch = 8f, stand = "shoulder", thing = "sack" } },
            { "robber_b", new Way { tall = 1.05f, wide = 1.36f, nose = 0.030f, stand = "shoulder", thing = "crowbar" } },
            { "shade", new Way { wide = 0.86f, hunch = 12f, nose = 0f } },
            { "king", new Way { wide = 1.22f, head = 1.08f, nose = 0.026f } },
            // ---- the harbour
            { "nabu", new Way { tall = 0.96f, wide = 1.50f, belly = 0.55f, back = 5f, nose = 0.036f, stand = "write", thing = "tablet" } },
            { "ziru", new Way { tall = 0.96f, wide = 0.94f, hunch = 6f, nose = 0.030f, stand = "hip", thing = "coil" } },
            { "dudu", new Way { wide = 1.50f, belly = 0.20f, nose = 0.034f, stand = "fold", bare = true } },
            { "urkesh", new Way { tall = 0.98f, wide = 1.26f, nose = 0.034f, stand = "mallet", thing = "mallet" } },
            { "docker_a", new Way { tall = 1.03f, wide = 1.36f, nose = 0.030f, stand = "shoulder", thing = "sack", bare = true } },
            { "docker_b", new Way { tall = 0.96f, wide = 1.42f, belly = 0.25f, nose = 0.034f, stand = "hips" } },
            { "customs", new Way { tall = 1.02f, wide = 0.96f, back = 4f, nose = 0.032f, stand = "write", thing = "tablet" } },
            { "ropewalker", new Way { tall = 1.05f, wide = 0.86f, nose = 0.030f, stand = "back", thing = "coil" } },
            { "sailor", new Way { wide = 1.06f, stand = "hips", thing = "coil" } },
            { "keeper", new Way { tall = 0.92f, wide = 0.96f, hunch = 11f, nose = 0.034f, stand = "staff", thing = "lamp" } },
            { "fishwife", new Way { tall = 0.94f, wide = 1.42f, belly = 0.20f, stand = "present", thing = "fish" } },
            { "pr_master", new Way { tall = 1.03f, wide = 1.08f, back = 4f, nose = 0.032f, stand = "back" } },
            { "pr_mate", new Way { tall = 1.02f, wide = 1.34f, nose = 0.030f, stand = "fold" } },
            { "pr_cook", new Way { tall = 0.90f, wide = 1.66f, belly = 0.60f, back = 6f, nose = 0.034f, stand = "present", thing = "ladle" } },
            { "master", new Way { wide = 1.24f, belly = 0.25f, nose = 0.034f, stand = "hold", thing = "jug" } },
            { "weigher", new Way { tall = 1.05f, wide = 0.82f, nose = 0.030f, stand = "present", thing = "scales" } },
            { "merchant", new Way { tall = 0.97f, wide = 1.36f, belly = 0.35f, back = 4f, nose = 0.034f, stand = "present", thing = "purse" } },
            { "landlady", new Way { tall = 0.96f, wide = 1.42f, belly = 0.15f, stand = "jughip", thing = "jug" } },
            { "wrestler_a", new Way { tall = 1.02f, wide = 1.62f, nose = 0.032f, stand = "fold", bare = true } },
            { "wrestler_b", new Way { tall = 1.04f, wide = 1.58f, nose = 0.030f, stand = "hips", bare = true } },
            { "teller", new Way { tall = 0.95f, wide = 0.92f, hunch = 9f, nose = 0.034f, stand = "tale" } },
            { "shipboy", new Way { head = 0.92f, wide = 0.96f, stand = "bucket", thing = "bucket" } },
            { "sailmaker", new Way { tall = 0.98f, wide = 1.00f, stand = "hold", thing = "cloth" } },
            // ---- in a dress of their own (they have their own things, and their own ways of standing)
            { "raindancer", new Way { wide = 0.96f } },
            { "thurifer", new Way { wide = 1.10f, nose = 0f } },
            { "medusa", new Way { wide = 0.96f } },
        };

        /// <summary>How big a head with a drawn face is, whoever has it (his scale times the scale of his head): about ten pixels across and twelve high.</summary>
        const float HeadSize = 2.80f, HeadWidth = 1.30f, HelmSize = 1.32f;
        /// <summary>How much bigger than the rig's own a drawn head is made. One size of head for every grown man, whatever his height (and a child's is as big as
        /// his father's); it shrinks with the body (ModelDef.sized) and comes down against it (ModelDef.heads).</summary>
        static float HeadK(ModelActor m) => HeadSize * m.def.heads * m.def.sized / m.def.scale;

        static Cast() { Meet(); foreach (var p in People) p.Value.who = p.Key; }

        public static Way WayOf(string who) => who != null && Ways.TryGetValue(who, out var w) ? w : null;
        /// <summary>How tall he is, for whoever makes him (1 = as tall as Azar).</summary>
        public static float Tall(string who) => WayOf(who)?.tall ?? 1f;

        /// <summary>His own way of standing goes under what he does standing: awake, talking, asleep on his feet, and walking when his hands are full.</summary>
        public static ModelDef Manner(ModelDef d, string who)
        {
            var w = WayOf(who);
            if (w == null) return d;
            d.manner = true;
            foreach (var key in new[] { "idle", "talk", "sleep", "walk" })
            {
                if (!d.anims.TryGetValue(key, out var c)) continue;
                if (key == "walk" && (w.thing == "" || w.thing == "coil")) continue;
                var had = c.pose;
                bool idle = key == "idle" && had == null;
                c.pose = (m, n) => { had?.Invoke(m, n); Stand(m, w); };
                if (idle) c.quiet = true;
                if (key == "sleep") { c.up = true; c.step = 5f; }
            }
            return d;
        }

        static void Hand(ModelActor m, float side, string from, Vector3 to, Vector3 elbow)
        {
            string s = side > 0 ? "_r" : "_l";
            var o = m.Bone(from);
            if (!o) return;
            var f = m.Frame;
            Climb.Reach(m.Bone("upperarm" + s), m.Bone("lowerarm" + s), m.Bone("hand" + s), o.position + f * to * m.def.scale, f * elbow, 1f);
        }

        /// <summary>Puts him the way he stands. Places are from his chest or his hips: x to his right, y up, z in front of him.</summary>
        static void Stand(ModelActor m, Way w)
        {
            float b = w.wide, out_ = (w.belly > 0 ? 0.10f + w.belly * 0.16f : 0.10f) + 0.09f * b;       // (how far his front is in front of him)
            if (w.back != 0) m.Bend("spine_01", -w.back);
            if (w.hunch != 0) { m.Bend("spine_01", w.hunch * 0.5f); m.Bend("spine_02", w.hunch * 0.7f); m.Bend("neck_01", -w.hunch * 0.5f); m.Bend("Head", -w.hunch * 0.6f); }
            const string C = "spine_03", P = "pelvis";
            // ---- and what he does all day while he stands there, eight pictures a second of it, everybody in his own time
            bool awake = m.anim == "idle" || m.anim == "talk";
            float t = Mathf.Floor((m.life + m.seed * 3f) * 8f) / 8f;
            float Now(float every, float lasts) { float r = Mathf.Repeat(t, every); return awake && r < lasts ? Mathf.Sin(r / lasts * Mathf.PI) : 0f; }
            float Wave(float fast, float after = 0) => awake ? Mathf.Sin(t * fast + after) : 0f;
            m.habit = m.toss = 0;
            void Both(string from, Vector3 to, Vector3 elbow) { Hand(m, 1, from, to, elbow); Hand(m, -1, from, new Vector3(-to.x, to.y, to.z), new Vector3(-elbow.x, elbow.y, elbow.z)); }
            switch (w.stand)
            {
                case "hips": Both(P, new Vector3(0.15f * b + 0.05f, 0.10f, 0.03f), new Vector3(1f, 0.1f, -0.5f)); break;
                case "hip": Hand(m, -1, P, new Vector3(-0.15f * b - 0.05f, 0.10f, 0.03f), new Vector3(-1f, 0.1f, -0.5f)); break;
                case "fold":
                    Hand(m, 1, C, new Vector3(-0.14f * b, -0.12f, out_ - 0.02f), new Vector3(1f, -0.7f, 0.1f));
                    Hand(m, -1, C, new Vector3(0.14f * b, -0.15f, out_ + 0.03f), new Vector3(-1f, -0.7f, 0.1f));
                    break;
                case "belly": Both(P, new Vector3(0.05f, 0.14f, out_ + 0.06f), new Vector3(1f, -0.2f, -0.3f)); break;
                case "back": Both(P, new Vector3(0.05f, 0.06f, -0.10f - 0.07f * b), new Vector3(0.9f, 0, -0.8f)); break;
                case "scratch":
                    float itch = Now(6f, 1.75f) > 0 ? Wave(19f) : 0f;
                    Hand(m, 1, C, new Vector3(0.13f + 0.02f * itch, 0.46f + 0.035f * itch, -0.02f), new Vector3(1f, 0.2f, -0.1f));
                    Hand(m, -1, P, new Vector3(-0.15f * b - 0.05f, 0.10f, 0.03f), new Vector3(-1f, 0.1f, -0.5f));
                    break;
                case "ear": Hand(m, 1, C, new Vector3(0.21f, 0.30f, 0.03f), new Vector3(1f, -0.4f, 0)); Hand(m, -1, P, new Vector3(-0.04f, 0.12f, out_ + 0.04f), new Vector3(-1f, -0.2f, -0.3f)); break;
                case "hold":
                    float play = w.thing == "lyre" ? 1f : 0f;      // (he plays it)
                    Hand(m, 1, C, new Vector3(0.13f - play * (0.07f + 0.05f * Wave(6.3f)), -0.20f + play * (0.09f + 0.03f * Wave(3.1f)), out_ + 0.07f + play * 0.05f), new Vector3(0.9f, -0.8f, -0.2f));
                    Hand(m, -1, C, new Vector3(-0.13f, -0.20f, out_ + 0.07f), new Vector3(-0.9f, -0.8f, -0.2f));
                    break;
                case "write": Hand(m, -1, C, new Vector3(-0.10f, -0.17f, out_ + 0.07f), new Vector3(-0.9f, -0.8f, -0.2f)); float line = Mathf.Repeat(t, 4.5f) < 3f ? 1f : 0f; Hand(m, 1, C, new Vector3(0.06f + 0.035f * line * Wave(9f), -0.06f + 0.012f * line * Wave(17f), out_ + 0.11f), new Vector3(1f, -0.6f, -0.1f)); break;
                case "staff": Hand(m, 1, C, new Vector3(0.15f + 0.13f * b, -0.10f + (w.thing == "lamp" ? 0.13f * Now(8f, 2.2f) : 0f), 0.20f), new Vector3(0.6f, -1f, -0.3f)); break;
                case "broom": m.habit = Mathf.Repeat(t, 7f) < 4.7f ? Wave(4f) : 0f; Hand(m, 1, C, new Vector3(0.16f - 0.03f * m.habit, -0.06f, out_ + 0.12f), new Vector3(1f, -0.7f, 0)); Hand(m, -1, C, new Vector3(0.02f + 0.06f * m.habit, -0.30f, out_ + 0.12f), new Vector3(-1f, -0.6f, 0)); break;
                case "shoulder": Hand(m, 1, C, new Vector3(0.12f + 0.09f * b, 0.04f + 0.06f * Now(6.5f, 0.5f), 0.13f), new Vector3(0.5f, -1f, 0.1f)); break;
                case "present":
                    if (w.thing == "purse" || w.thing == "fig" || w.thing == "coin") m.toss = Now(4f, 0.75f); else if (w.thing != "oillamp" && w.thing != "handle") m.habit = w.thing == "scales" ? Wave(1.6f) : w.thing == "ladle" || w.thing == "toysword" || w.thing == "stick" || w.thing == "spoon" ? Now(5f, 1.5f) * Wave(9f) : Wave(2.2f) * 0.6f;
                    Hand(m, 1, C, new Vector3(0.12f + 0.13f * b, -0.10f + 0.03f * m.toss, 0.27f), new Vector3(0.5f, -1f, -0.2f)); Hand(m, -1, P, new Vector3(-0.15f * b - 0.05f, 0.10f, 0.03f), new Vector3(-1f, 0.1f, -0.5f)); break;
                case "tray": m.habit = Wave(1.7f) * 0.4f; Hand(m, 1, C, new Vector3(0.27f + 0.02f * m.habit, 0.12f, 0.12f), new Vector3(0.7f, -1f, 0.1f)); Hand(m, -1, P, new Vector3(-0.05f, 0.05f, -0.16f), new Vector3(-0.9f, 0, -0.8f)); break;
                case "horn": float blow = Mathf.Min(1f, 1.8f * Now(9f, 2.5f)); Hand(m, 1, C, Vector3.Lerp(new Vector3(0.18f, -0.06f, 0.27f), new Vector3(0.12f, 0.17f, 0.24f), blow), new Vector3(1f, -0.4f, 0)); Hand(m, -1, P, new Vector3(-0.15f * b - 0.05f, 0.10f, 0.03f), new Vector3(-1f, 0.1f, -0.5f)); break;
                case "mallet": m.habit = Now(5f, 1.5f) * Wave(9f); Hand(m, 1, C, new Vector3(0.14f + 0.12f * b, -0.05f + 0.04f * m.habit, 0.18f), new Vector3(0.6f, -1f, -0.2f)); Hand(m, -1, P, new Vector3(-0.15f * b - 0.05f, 0.10f, 0.03f), new Vector3(-1f, 0.1f, -0.5f)); break;
                case "jughip": Hand(m, -1, C, new Vector3(-0.14f * b - 0.08f, -0.22f, 0.13f), new Vector3(-1f, -0.6f, -0.3f)); Hand(m, 1, P, new Vector3(0.15f * b + 0.05f, 0.10f, 0.03f), new Vector3(1f, 0.1f, -0.5f)); break;
                case "tale": Hand(m, 1, C, new Vector3(0.32f, 0.02f + 0.09f * Wave(2.1f), 0.24f), new Vector3(0.5f, -1f, -0.2f)); Hand(m, -1, C, new Vector3(-0.32f, 0.02f + 0.09f * Wave(2.1f, 2f), 0.24f), new Vector3(-0.5f, -1f, -0.2f)); break;
                case "bucket": Both(P, new Vector3(0.10f, 0.06f, 0.22f), new Vector3(0.9f, -0.6f, -0.2f)); break;
            }
        }

        // ============================================================================ what they have in their hands
        /// <summary>A thing of his own, made in metres round the place where it is held, and moved with him: from is the bone it goes with (a hand, or the chest it is held in
        /// front of), at where it is from there in his own terms. It is put away while his hands are doing something else.</summary>
        static void Carry(ModelActor m, Kit k, string name, string from, Vector3 at, Vector3 turned = default, float swings = 0)
        {
            var mr = k.Loose(name, m.anchor);
            var t = mr.transform;
            t.localScale = Vector3.one * m.def.scale;
            m.parts.Add(mr);
            var bone = m.Bone(from);
            var turn = Quaternion.Euler(turned);
            m.props[name] = t;
            m.Posed += (a, dt) =>
            {
                bool here = a.def.manner && (a.anim == "idle" || a.anim == "talk" || a.anim == "sleep" || a.anim == "walk");      // (somebody else in his clothes, a lamp-bearer in the servant's, has his hands free)
                if (mr.enabled != here) mr.enabled = here;
                if (!here) return;
                var f = a.Frame;
                t.SetPositionAndRotation(bone.position + f * (at + new Vector3(0, 0.26f * a.toss, 0)) * a.def.scale, f * turn * Quaternion.Euler(0, 0, swings * a.habit));
            };
        }

        static readonly Color Wood = new Color(0.52f, 0.33f, 0.19f), DarkWood = new Color(0.34f, 0.21f, 0.13f), Straw = new Color(0.86f, 0.70f, 0.36f), Pot = new Color(0.76f, 0.42f, 0.26f), Gold = new Color(0.96f, 0.76f, 0.28f),
            Bronze = new Color(0.80f, 0.54f, 0.20f), Rope = new Color(0.84f, 0.71f, 0.46f), Linen = new Color(0.94f, 0.91f, 0.82f), Crust = new Color(0.86f, 0.58f, 0.26f), Iron = new Color(0.46f, 0.48f, 0.54f), Tablet = new Color(0.80f, 0.62f, 0.42f), Sackcloth = new Color(0.60f, 0.47f, 0.31f);

        static void Thing(ModelActor m, Fit f, Folk look, Way w)
        {
            float front = (w.belly > 0 ? 0.10f + w.belly * 0.16f : 0.10f) + 0.09f * w.wide;
            var inArms = new Vector3(0, -0.16f, front + 0.10f);
            Vector3 V(float x, float y, float z) => new Vector3(x, y, z);
            var k = new Kit();
            switch (w.thing)
            {
                case "loaves":
                    k.Paint(Straw).Turned(V(0, 0, 0), new[] { (0.0f, -0.07f), (0.11f, -0.07f), (0.17f, 0.03f), (0.185f, 0.05f) }, 12);
                    k.Paint(DarkWood).Turned(V(0, 0, 0), new[] { (0.188f, 0.035f), (0.19f, 0.06f), (0.16f, 0.06f) }, 12);
                    k.Paint(Crust).Egg(V(-0.075f, 0.085f, 0.02f), V(0.075f, 0.06f, 0.075f), 8, 5).Egg(V(0.075f, 0.085f, 0.03f), V(0.075f, 0.06f, 0.075f), 8, 5).Egg(V(0f, 0.12f, -0.05f), V(0.085f, 0.065f, 0.075f), 8, 5);
                    Carry(m, k, "loaves", "spine_03", inArms); break;
                case "pot":
                    k.Paint(Pot).Turned(V(0, 0, 0), new[] { (0.0f, -0.14f), (0.07f, -0.14f), (0.15f, -0.03f), (0.14f, 0.06f), (0.08f, 0.12f), (0.075f, 0.15f), (0.10f, 0.18f) }, 12);
                    k.Paint(new Color(0.22f, 0.30f, 0.62f)).Turned(V(0, 0, 0), new[] { (0.153f, -0.01f), (0.151f, 0.035f) }, 12); k.Paint(Dark).Turned(V(0, 0, 0), new[] { (0.085f, 0.181f), (0f, 0.176f) }, 10);
                    Carry(m, k, "pot", "spine_03", inArms); break;
                case "bowl":
                    k.Paint(Bronze, 1).Turned(V(0, 0, 0), new[] { (0.05f, -0.09f), (0.03f, -0.05f), (0.13f, 0.01f), (0.15f, 0.045f), (0.12f, 0.045f) }, 12);
                    k.Paint(new Color(0.45f, 0.72f, 1.0f), 0, 1).Egg(V(0, 0.10f, 0), V(0.085f, 0.08f, 0.085f), 8, 6); k.Paint(new Color(0.86f, 0.96f, 1.0f), 0, 1).Egg(V(0, 0.15f, 0), V(0.045f, 0.10f, 0.045f), 8, 6);
                    Carry(m, k, "bowl", "spine_03", inArms); break;
                case "rod":
                    k.Paint(Wood).Tube(new[] { V(-0.02f, -0.30f, 0.20f), V(0.03f, 0.30f, -0.12f), V(0.10f, 1.05f, -0.44f) }, new[] { 0.022f, 0.018f, 0.012f }, 6);
                    k.Paint(Linen).Tube(new[] { V(0.10f, 1.05f, -0.44f), V(0.12f, 0.62f, -0.44f) }, new[] { 0.008f, 0.008f }, 4);
                    k.Paint(new Color(0.56f, 0.70f, 0.82f)).Egg(V(0.12f, 0.50f, -0.44f), V(0.055f, 0.13f, 0.035f), 8, 6); k.Fin(new[] { V(0.12f, 0.40f, -0.44f), V(0.12f, 0.38f, -0.44f) }, new[] { V(0.05f, 0.32f, -0.44f), V(0.19f, 0.32f, -0.44f) }, 0.02f);
                    Carry(m, k, "rod", "hand_r", V(0, 0.02f, 0.02f)); break;
                case "crescent":
                    k.Paint(DarkWood).Tube(new[] { V(0, -1.18f, 0), V(0, 0.52f, 0) }, new[] { 0.024f, 0.022f }, 6);
                    k.Paint(Gold, 1).Tube(new[] { V(-0.13f, 0.76f, 0), V(-0.12f, 0.62f, 0), V(0, 0.54f, 0), V(0.12f, 0.62f, 0), V(0.13f, 0.76f, 0) }, new[] { 0.012f, 0.032f, 0.042f, 0.032f, 0.012f }, 6);
                    k.Paint(new Color(0.22f, 0.36f, 0.86f)).Egg(V(0, 0.48f, 0), V(0.045f, 0.045f, 0.045f), 8, 5);
                    Carry(m, k, "crescent", "hand_r", V(0, 0, 0.02f)); break;
                case "cane":
                    k.Paint(DarkWood).Tube(new[] { V(0, -0.92f, 0.04f), V(0, 0.02f, 0), V(0, 0.09f, -0.04f), V(0, 0.07f, -0.10f) }, new[] { 0.024f, 0.024f, 0.026f, 0.024f }, 6);
                    Carry(m, k, "cane", "hand_r", V(0, 0.02f, 0.02f)); break;
                case "crook":
                    k.Paint(Wood).Tube(new[] { V(0, -1.12f, 0), V(0, 0.50f, 0), V(0.02f, 0.64f, 0), V(0.11f, 0.68f, 0), V(0.17f, 0.60f, 0), V(0.14f, 0.52f, 0) }, new[] { 0.022f, 0.022f, 0.022f, 0.022f, 0.020f, 0.016f }, 6);
                    Carry(m, k, "crook", "hand_r", V(0, 0, 0.02f)); break;
                case "lamp":
                    k.Paint(DarkWood).Tube(new[] { V(0, -1.14f, 0), V(0, 0.56f, 0), V(0.03f, 0.62f, 0.02f), V(0.16f, 0.62f, 0.05f) }, new[] { 0.022f, 0.022f, 0.022f, 0.018f }, 6);
                    k.Paint(Bronze, 1).Turned(V(0.16f, 0, 0.05f), new[] { (0.0f, 0.58f), (0.075f, 0.53f) }, 8).Turned(V(0.16f, 0, 0.05f), new[] { (0.075f, 0.38f), (0.05f, 0.35f), (0f, 0.35f) }, 8);
                    k.Paint(new Color(1f, 0.80f, 0.36f), 0, 1).Turned(V(0.16f, 0, 0.05f), new[] { (0.055f, 0.53f), (0.066f, 0.455f), (0.055f, 0.38f) }, 8);
                    Carry(m, k, "lamp", "hand_r", V(0, 0, 0.02f)); break;
                case "broom":
                    k.Paint(Wood).Tube(new[] { V(0.10f, 0.34f, -0.05f), V(-0.14f, -0.72f, 0.05f) }, new[] { 0.020f, 0.020f }, 6);
                    k.Paint(Straw).Tube(new[] { V(-0.12f, -0.66f, 0.05f), V(-0.17f, -0.86f, 0.07f), V(-0.20f, -1.02f, 0.08f) }, new[] { 0.035f, 0.085f, 0.115f }, 8);
                    k.Paint(new Color(0.62f, 0.16f, 0.14f)).Egg(V(-0.135f, -0.70f, 0.05f), V(0.05f, 0.025f, 0.05f), 8, 4);
                    Carry(m, k, "broom", "hand_r", V(0, 0, 0.02f), default, 13f); break;
                case "tablet":
                    k.Paint(Tablet).Box(V(0, 0, 0), V(0.22f, 0.035f, 0.27f));
                    k.Paint(new Color(0.42f, 0.27f, 0.17f)); for (int i = 0; i < 4; i++) k.Box(V(i % 2 * 0.02f, 0.02f, -0.09f + i * 0.055f), V(0.15f, 0.008f, 0.018f));
                    Carry(m, k, "tablet", "hand_l", V(0.09f, 0.05f, 0.05f), V(-38f, 0, 0));
                    var s = new Kit(); s.Paint(Linen).Tube(new[] { V(0, -0.10f, 0.05f), V(0.03f, 0.12f, -0.03f) }, new[] { 0.010f, 0.016f }, 5); Carry(m, s, "stylus", "hand_r", V(-0.01f, 0.02f, 0.05f)); break;
                case "lyre":
                    k.Paint(Wood).Turned(V(0, -0.14f, 0), new[] { (0.0f, -0.06f), (0.13f, -0.04f), (0.15f, 0.04f), (0.12f, 0.09f), (0f, 0.10f) }, 12, 0.45f);
                    k.Paint(Gold, 1).Tube(new[] { V(-0.11f, -0.08f, 0), V(-0.17f, 0.12f, 0), V(-0.13f, 0.28f, 0), V(-0.17f, 0.36f, 0) }, new[] { 0.024f, 0.022f, 0.020f, 0.016f }, 6).Tube(new[] { V(0.11f, -0.08f, 0), V(0.17f, 0.12f, 0), V(0.13f, 0.28f, 0), V(0.17f, 0.36f, 0) }, new[] { 0.024f, 0.022f, 0.020f, 0.016f }, 6);
                    k.Tube(new[] { V(-0.16f, 0.27f, 0), V(0.16f, 0.27f, 0) }, new[] { 0.018f, 0.018f }, 6); k.Paint(Linen); for (int i = -1; i < 2; i++) k.Tube(new[] { V(i * 0.05f, -0.06f, 0.05f), V(i * 0.05f, 0.27f, 0) }, new[] { 0.009f, 0.009f }, 4);
                    Carry(m, k, "lyre", "spine_03", inArms + V(-0.05f, 0.03f, 0.02f), V(-10f, 0, 14f)); break;
                case "horn":
                    k.Paint(Bronze, 1).Tube(new[] { V(-0.12f, 0.11f, -0.06f), V(-0.02f, 0.02f, 0.10f), V(0.08f, -0.06f, 0.34f), V(0.14f, -0.02f, 0.52f), V(0.17f, 0.05f, 0.60f) }, new[] { 0.014f, 0.022f, 0.032f, 0.055f, 0.105f }, 8);
                    Carry(m, k, "horn", "hand_r", V(-0.02f, 0.03f, 0.02f)); break;
                case "tray":
                    k.Paint(Bronze, 1).Turned(V(0, 0, 0), new[] { (0f, 0f), (0.19f, 0f), (0.215f, 0.03f) }, 14); k.Paint(new Color(0.94f, 0.90f, 0.80f));
                    foreach (var (x, z) in new[] { (-0.08f, 0.05f), (0.08f, 0.05f), (0f, -0.08f) }) k.Turned(V(x, 0, z), new[] { (0.030f, 0.01f), (0.045f, 0.09f), (0.045f, 0.11f), (0f, 0.10f) }, 8);
                    Carry(m, k, "tray", "hand_r", V(0.02f, 0.08f, 0.02f), default, 12f); break;
                case "fig": k.Paint(new Color(0.46f, 0.22f, 0.50f)).Turned(V(0, 0, 0), new[] { (0f, -0.055f), (0.055f, -0.02f), (0.05f, 0.03f), (0.015f, 0.075f), (0f, 0.09f) }, 10); k.Paint(new Color(0.40f, 0.62f, 0.28f)).Egg(V(0.02f, 0.09f, 0), V(0.035f, 0.012f, 0.02f), 6, 4); Carry(m, k, "fig", "hand_r", V(0, 0.08f, 0.04f)); break;
                case "spoon": k.Paint(Iron, 0.6f).Tube(new[] { V(0, -0.06f, 0), V(0.01f, 0.14f, 0.01f) }, new[] { 0.014f, 0.014f }, 6).Egg(V(0.012f, 0.185f, 0.012f), V(0.035f, 0.05f, 0.018f), 8, 5); Carry(m, k, "spoon", "hand_r", V(0, 0.03f, 0.03f), V(0, 0, -16f), 26f); break;
                case "stick": k.Paint(Wood).Tube(new[] { V(0, -0.14f, 0), V(0.02f, 0.62f, -0.03f) }, new[] { 0.020f, 0.015f }, 6); Carry(m, k, "stick", "hand_r", V(0, 0.02f, 0.03f), V(0, 0, -20f), 30f); break;
                case "oillamp":
                    k.Paint(Pot).Turned(V(0, 0, 0), new[] { (0f, -0.03f), (0.075f, -0.015f), (0.085f, 0.02f), (0.03f, 0.045f), (0f, 0.045f) }, 10).Egg(V(-0.09f, 0.015f, 0.02f), V(0.05f, 0.02f, 0.03f), 6, 4);
                    k.Paint(new Color(1f, 0.70f, 0.24f), 0, 1).Egg(V(-0.12f, 0.085f, 0.02f), V(0.035f, 0.065f, 0.035f), 8, 6); k.Paint(new Color(1f, 0.93f, 0.70f), 0, 1).Egg(V(-0.12f, 0.065f, 0.0f), V(0.018f, 0.035f, 0.018f), 6, 4); Carry(m, k, "oillamp", "hand_r", V(0, 0.08f, 0.05f)); break;
                case "coin": k.Paint(Gold, 1).Egg(V(0, 0, 0), V(0.05f, 0.05f, 0.016f), 10, 5); Carry(m, k, "coin", "hand_r", V(0, 0.10f, 0.05f)); break;
                case "cup": k.Paint(Pot).Turned(V(0, 0, 0), new[] { (0f, -0.05f), (0.045f, -0.045f), (0.058f, 0.05f), (0.048f, 0.05f) }, 10); k.Paint(Linen).Turned(V(0, 0, 0), new[] { (0.050f, 0.045f), (0f, 0.055f) }, 8); k.Paint(Pot).Tube(new[] { V(0.05f, 0.03f, 0), V(0.095f, 0.01f, 0), V(0.05f, -0.03f, 0) }, new[] { 0.012f, 0.013f, 0.012f }, 5); Carry(m, k, "cup", "hand_r", V(0, 0.08f, 0.04f), default, 10f); break;
                case "handle": k.Paint(Pot).Tube(new[] { V(-0.05f, -0.03f, 0), V(-0.06f, 0.06f, 0), V(0.01f, 0.11f, 0), V(0.07f, 0.05f, 0), V(0.05f, -0.03f, 0) }, new[] { 0.022f, 0.020f, 0.020f, 0.020f, 0.024f }, 6); Carry(m, k, "handle", "hand_r", V(0, 0.08f, 0.04f)); break;
                case "purse": k.Paint(new Color(0.50f, 0.20f, 0.22f)).Egg(V(0, -0.04f, 0), V(0.085f, 0.085f, 0.075f), 10, 6).Turned(V(0, 0, 0), new[] { (0.03f, 0.03f), (0.055f, 0.09f) }, 8); k.Paint(Gold, 1).Turned(V(0, 0, 0), new[] { (0.036f, 0.025f), (0.036f, 0.045f) }, 8).Egg(V(0.02f, 0.10f, 0.02f), V(0.035f, 0.035f, 0.02f), 6, 4); Carry(m, k, "purse", "hand_r", V(0, 0.06f, 0.05f)); break;
                case "scales":
                    k.Paint(Bronze, 1).Tube(new[] { V(0, 0.03f, 0), V(0, 0.17f, 0) }, new[] { 0.013f, 0.013f }, 6).Tube(new[] { V(-0.17f, 0.13f, 0), V(0, 0.16f, 0), V(0.17f, 0.10f, 0) }, new[] { 0.013f, 0.016f, 0.013f }, 6);
                    foreach (var (x, y) in new[] { (-0.17f, 0.13f), (0.17f, 0.10f) }) { k.Tube(new[] { V(x, y, 0), V(x, y - 0.17f, 0) }, new[] { 0.007f, 0.007f }, 4); k.Turned(V(x, y - 0.17f, 0), new[] { (0f, -0.02f), (0.065f, 0f), (0.075f, 0.02f) }, 8); }
                    Carry(m, k, "scales", "hand_r", V(0, 0.02f, 0.04f), default, 9f); break;
                case "fish":
                    k.Paint(new Color(0.42f, 0.58f, 0.78f)).Egg(V(0, -0.15f, 0), V(0.075f, 0.19f, 0.045f), 10, 8); k.Paint(new Color(0.92f, 0.94f, 0.96f)).Egg(V(0.025f, -0.16f, 0.012f), V(0.052f, 0.16f, 0.040f), 8, 6);
                    k.Paint(new Color(0.34f, 0.48f, 0.68f)).Fin(new[] { V(-0.02f, 0.02f, 0), V(0.02f, 0.02f, 0) }, new[] { V(-0.085f, 0.13f, 0), V(0.085f, 0.13f, 0) }, 0.022f); k.Paint(Dark).Egg(V(-0.03f, -0.27f, 0.04f), V(0.016f, 0.016f, 0.012f), 5, 3);
                    Carry(m, k, "fish", "hand_r", V(0, 0.0f, 0.05f), default, 14f); break;
                case "ladle": k.Paint(Wood).Tube(new[] { V(0, -0.10f, 0), V(0.02f, 0.34f, 0.02f) }, new[] { 0.018f, 0.018f }, 6).Egg(V(0.03f, 0.40f, 0.03f), V(0.075f, 0.055f, 0.065f), 8, 5); Carry(m, k, "ladle", "hand_r", V(0, 0.02f, 0.03f), default, 24f); break;
                case "jug":
                    k.Paint(Pot).Turned(V(0, 0, 0), new[] { (0f, -0.17f), (0.08f, -0.17f), (0.135f, -0.04f), (0.11f, 0.06f), (0.055f, 0.13f), (0.052f, 0.19f), (0.075f, 0.22f) }, 12); k.Paint(Linen).Turned(V(0, 0, 0), new[] { (0.137f, -0.03f), (0.128f, 0.015f) }, 12);
                    k.Paint(Pot).Tube(new[] { V(0.06f, 0.18f, 0), V(0.15f, 0.16f, 0), V(0.14f, 0.02f, 0) }, new[] { 0.016f, 0.018f, 0.016f }, 6);
                    if (w.stand == "jughip") Carry(m, k, "jug", "hand_l", V(-0.02f, 0.07f, 0.02f), V(0, 0, 10f)); else Carry(m, k, "jug", "spine_03", inArms); break;
                case "mallet": k.Paint(Wood).Tube(new[] { V(0, -0.14f, 0), V(0, 0.34f, 0) }, new[] { 0.020f, 0.020f }, 6); k.Paint(DarkWood).Tube(new[] { V(-0.14f, 0.36f, 0), V(0.14f, 0.36f, 0) }, new[] { 0.075f, 0.075f }, 8); Carry(m, k, "mallet", "hand_r", V(0, 0, 0.03f), V(-12f, 0, -14f), 18f); break;
                case "sack": k.Paint(Sackcloth).Egg(V(0.02f, 0.17f, -0.20f), V(0.17f, 0.22f, 0.17f), 12, 8); k.Turned(V(0.0f, 0, -0.04f), new[] { (0.075f, 0.06f), (0.035f, 0.01f), (0.06f, -0.05f) }, 8); k.Paint(new Color(0.62f, 0.16f, 0.14f)).Turned(V(0, 0, -0.04f), new[] { (0.042f, 0.0f), (0.042f, 0.025f) }, 8); Carry(m, k, "sack", "hand_r", V(0, 0.05f, 0)); break;
                case "crowbar": k.Paint(Iron, 0.6f).Tube(new[] { V(-0.03f, -0.28f, 0.17f), V(0.03f, 0.40f, -0.18f), V(0.05f, 0.58f, -0.26f), V(0.02f, 0.64f, -0.20f) }, new[] { 0.022f, 0.022f, 0.024f, 0.012f }, 6); Carry(m, k, "crowbar", "hand_r", V(0, 0.02f, 0.02f)); break;
                case "bucket": k.Paint(Wood).Turned(V(0, -0.14f, 0), new[] { (0f, -0.13f), (0.10f, -0.13f), (0.135f, 0.08f), (0.12f, 0.08f) }, 12); k.Paint(Iron, 0.6f).Turned(V(0, -0.14f, 0), new[] { (0.112f, -0.07f), (0.118f, -0.04f) }, 12).Tube(new[] { V(-0.13f, -0.07f, 0), V(0, 0.06f, 0), V(0.13f, -0.07f, 0) }, new[] { 0.010f, 0.010f, 0.010f }, 5); k.Paint(new Color(0.40f, 0.66f, 0.86f)).Turned(V(0, -0.14f, 0), new[] { (0.125f, 0.055f), (0f, 0.06f) }, 10); Carry(m, k, "bucket", "pelvis", V(0, 0.02f, 0.24f)); break;
                case "cloth": k.Paint(Linen).Box(V(0, -0.04f, 0), V(0.30f, 0.22f, 0.07f)); k.Paint(new Color(0.76f, 0.22f, 0.20f)).Box(V(-0.08f, -0.04f, 0.004f), V(0.05f, 0.222f, 0.072f)).Box(V(0.08f, -0.04f, 0.004f), V(0.05f, 0.222f, 0.072f)); Carry(m, k, "cloth", "spine_03", inArms); break;
                case "toysword": k.Paint(new Color(0.80f, 0.60f, 0.36f)).Box(V(0, 0.24f, 0), V(0.05f, 0.42f, 0.022f)).Box(V(0, 0.03f, 0), V(0.18f, 0.035f, 0.035f)); Carry(m, k, "toysword", "hand_r", V(0, 0.02f, 0.03f), V(0, 0, -14f), 34f); break;
                case "coil":
                    // (over one shoulder and under the other arm: it goes with his chest)
                    var c = new Kit(f.t); var path = new Vector3[15]; float rx = (f.chestX + 0.055f) * w.wide, rz = rx * f.deepChest;
                    for (int i = 0; i < 15; i++) { float a = i / 14f * Mathf.PI * 2f; path[i] = new Vector3(-Mathf.Sin(a) * rx, f.chest.y - 0.06f + Mathf.Sin(a) * 0.19f, f.trunk.z + Mathf.Cos(a) * rz); }
                    var rad = new float[15]; for (int i = 0; i < 15; i++) rad[i] = 0.036f;
                    c.On("spine_03").Paint(Rope).Tube(path, rad, 6); c.Wear("Coil"); break;
            }
        }
    }
}
