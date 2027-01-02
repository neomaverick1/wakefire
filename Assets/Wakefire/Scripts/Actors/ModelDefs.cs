// Which model plays each character, and which stretch of which clip plays each of the game's
// animation names. The names (run, attack1, nod...) and their frame counts are the ones the
// game logic already uses, so a strike still lands on the frame it always landed on.
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    /// <summary>One game animation, as a stretch of a clip.</summary>
    public class ClipMap
    {
        public string clip;
        public AnimationClip asset;
        public float t0, t1;                 // the stretch used, in seconds (t1 = 0: to the end)
        public bool own;                     // runs on its own clock instead of following the sprite frames
        public bool loop = true;
        public float speed = 1f;
        public float phase;                  // for strides that follow the frames: where frame 0 falls in the cycle
        public float[] warp;                 // pairs (fraction of the frames, fraction of the stretch): pins a strike to its frame,
                                             // or slows the planted part of a stride so the foot doesn't slide
        public float shift;                  // after warping a loop: where in the clip the cycle starts
        public bool bounce;                  // an own-clock clip that plays forward then back (hands working at something)
        public float stride;                 // for walks and runs: the ground speed (units a second) the clip is true at; the
                                             // legs then keep pace with however fast the actor is really moving
        public float paceMin = 0.4f, paceMax = 1.3f;
        public float yaw;                    // the body is turned this much from the way the actor faces (someone lying across the road)
        public Vector3 nudge;                // and moved this far (metres, in its own frame), to lie where the actor stands
        public float fps;                    // frames a second for the game's clock (0: the usual table)
        public int frames;                   // how many frames the game counts (0: as the sprite sheet has)
        public float fade = 0.09f;           // seconds to blend in from whatever came before
        public float step = 30f;             // poses a second; drawn animation moves in steps, not a blur
        public bool stands, faces, still;    // both feet under him, his face up to us, and nothing else to do (Stance)
        public bool up;                      // asleep with his face to us (whoever has one)
        public bool lies;                    // on his back on the ground, or in a bed
        public bool quiet, asleep;           // a way of standing that does not move (Ways); his eyes are shut (Faces)
        public bool once;                    // for a built creature: plays through once and holds (the game's clock does not loop it)
        public Action<ModelActor, float> pose;   // a gesture layered on by hand (a nodding head, a shrug)

        public float End => t1 > 0 ? t1 : asset.length;

        public float At(float n, float clock)
        {
            float a = t0, b = End;
            if (own) return a + (bounce ? Mathf.PingPong(clock, b - a) : loop ? Mathf.Repeat(clock, b - a) : Mathf.Min(clock, b - a));
            float k = loop ? Mathf.Repeat(n + phase, 1f) : Mathf.Clamp01(n);
            if (warp != null)
            {
                for (int i = 0; i + 3 < warp.Length; i += 2)
                    if (k <= warp[i + 2]) { k = Mathf.Lerp(warp[i + 1], warp[i + 3], Mathf.InverseLerp(warp[i], warp[i + 2], k)); break; }
            }
            if (loop) k = Mathf.Repeat(k + shift, 1f);
            return a + (b - a) * k;
        }
    }

    public class ModelDef
    {
        public string model;
        public float scale = 1.45f;          // world units to a metre of model
        public float sized = 1f, heads = 1f; // how it was made beside 3.1.11's: its body, and its head against its body (ModelDefs.Size, Heads)
        public bool whole;                   // one of those that are kept as they always were
        public float stout = 1f;             // how sturdy its body was made (ModelDefs.Stout)
        public bool robed;                   // wears a robe to the knee or below: its thighs are not seen, and are left as they are under it
        public float forward = 180f;         // which way the model faces as imported (these face backwards)
        public int span = 1;                 // squares of the stage along each side
        public bool manner;                  // he stands his own way, with his own things (Cast.Manner)
        public readonly Dictionary<string, ClipMap> anims = new Dictionary<string, ClipMap>();
        public Action<ModelActor> dress;
        /// <summary>For a creature with no stock model: builds its skeleton and skin, and returns what will pose it.</summary>
        public Func<ModelActor, IPoser> build;

        public ClipMap Map(string anim)
        {
            if (anims.TryGetValue(anim, out var m) && (m.asset || build != null)) return m;
            return anims.TryGetValue("idle", out m) ? m : null;
        }

        /// <summary>For a built creature: how the game's clock runs for one of its animations.</summary>
        public ClipMap Time(string anim, float fps, int frames, float stride = 0, float paceMax = 3f, bool once = false)
        {
            var m = new ClipMap { fps = fps, frames = frames, stride = stride, paceMax = paceMax, paceMin = 0.2f, once = once };
            anims[anim] = m;
            return m;
        }

        /// <summary>A stride or pose that follows the sprite's frames.</summary>
        public ClipMap Fit(string anim, string clip, float t0 = 0, float t1 = 0, bool loop = false, float phase = 0, float[] warp = null, float fade = 0.07f)
        {
            var m = new ClipMap { clip = clip, t0 = t0, t1 = t1, loop = loop, phase = phase, warp = warp, fade = fade };
            anims[anim] = m;
            return m;
        }

        /// <summary>A clip that runs at its own pace for as long as the animation is showing.</summary>
        public ClipMap Own(string anim, string clip, float t0 = 0, float t1 = 0, bool loop = true, float speed = 1f, float fade = 0.12f)
        {
            var m = new ClipMap { clip = clip, t0 = t0, t1 = t1, own = true, loop = loop, speed = speed, fade = fade };
            anims[anim] = m;
            return m;
        }
    }

    public static partial class ModelDefs
    {
        static Dictionary<string, ModelDef> defs;
        public static bool Off;
        /// <summary>How big a man stands beside 3.1.11's (1 = that size).</summary>
        public static float Size = 0.9f;
        /// <summary>How big a head with a face drawn on it is against its own body, beside 3.1.11's (1 = as it was). A head shrinks with its body now,
        /// and this is how far down it comes besides. The faces are drawn for it
        /// (Art/pixel/faces.py, HEADS = Size x Heads).</summary>
        public static float Heads = 1.1111f;
        static bool whole;
        /// <summary>How sturdy a body is under its head, beside 3.1.11's (1 = as it was): arms and legs that much thicker, shoulders wider, the robe broader.
        /// The head and the face on it are not touched by it.</summary>
        public static float Stout = 1.3f;

        /// <summary>Makes the limbs of a figure as sturdy as Stout says: a bone is made thicker across, and stays as long as it was.</summary>
        static void Sturdy(ModelActor m, float k)
        {
            if (k <= 1.001f) return;
            var set = new List<(Transform bone, Vector3 scale)>();
            void Add(string name, string child, float across, float along)
            {
                Transform b = m.Bone(name), c = m.Bone(child);
                if (!b || !c) return;
                var ax = c.localPosition.normalized;              // (which way the bone runs, in its own frame: towards the next joint)
                set.Add((b, new Vector3(Mathf.Lerp(across, along, Mathf.Abs(ax.x)), Mathf.Lerp(across, along, Mathf.Abs(ax.y)), Mathf.Lerp(across, along, Mathf.Abs(ax.z)))));
            }
            foreach (var side in new[] { "_l", "_r" })
            {
                Add("clavicle" + side, "upperarm" + side, 1f, 1f + (k - 1f) * 0.7f);
                Add("upperarm" + side, "lowerarm" + side, k, 1f);
                if (!m.def.robed) Add("thigh" + side, "calf" + side, 1f + (k - 1f) * 0.9f, 1f);
            }
            if (set.Count > 0) m.Posed += (a, dt) => { foreach (var (bone, scale) in set) bone.localScale = scale; };
        }

        /// <summary>Made at the size it always had, head and all: the seven fights are kept as they are, and the god is a hill and not a man.</summary>
        static ModelDef Whole(Func<ModelDef> make)
        {
            float size = Size, heads = Heads; bool was = whole;
            Size = 1f; Heads = 1f; whole = true;
            try { return make(); } finally { Size = size; Heads = heads; whole = was; }
        }

        /// <summary>The same man nearer the lens (the title, the cover): made as he is made now, and not shrunk, because the lens did not move.</summary>
        static ModelDef Near(Func<ModelDef> make) { float size = Size; Size = 1f; try { return make(); } finally { Size = size; } }
        static int sized;

        /// <summary>For looking at sizes side by side, which is a test's business: everybody once more at another size, under his own name with something after it.</summary>
        public static void Also(float size, string after)
        {
            For("azar");
            if (defs == null || defs.ContainsKey("azar" + after)) return;
            var keep = defs; float was = Size;
            Size = size; Build();
            foreach (var kv in defs) keep[kv.Key + after] = kv.Value;
            defs = keep; Size = was;
        }

        public static ModelDef For(string sheet)
        {
            if (Off || !ModelLibrary.I) return null;
            if (defs == null) Build();
            return defs.TryGetValue(sheet, out var d) ? d : null;
        }

        /// <summary>Everybody there is a model of (for looking at them all).</summary>
        public static List<string> All() { For("azar"); return defs == null ? new List<string>() : new List<string>(defs.Keys); }

        static void Add(string sheet, ModelDef d)
        {
            var lib = ModelLibrary.I;
            if (d.build != null) { defs[sheet] = d; return; }
            if (!lib.Prefab(d.model)) return;
            foreach (var m in d.anims.Values) m.asset = lib.Clip(m.clip);
            Upright(d);
            defs[sheet] = d;
        }

        static void Build()
        {
            defs = new Dictionary<string, ModelDef>();
            Off = Boot.Flag("-sprites");
            if (Off) return;
            // (-wfSize 0.8: a size to look at, which is a test's business)
            if (sized == 0 && float.TryParse(Boot.Arg("-wfSize") ?? "", System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out float asked)) { Size = asked; sized = 1; }
            // (-wfStout 1.3: a body to look at, the same way)
            if (float.TryParse(Boot.Arg("-wfStout") ?? "", System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out float stoutAsked)) Stout = stoutAsked;
            // (-wfHeads 0.76: a head to look at, the same way)
            if (float.TryParse(Boot.Arg("-wfHeads") ?? "", System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out float headsAsked)) Heads = headsAsked;
            Add("azar", Azar(1.33f));            // the same build as the people he guards; the helmet does the rest
            var portrait = Near(() => Azar(2.5f));          // the same man, nearer the lens: the title screen and the cover
            portrait.span = 2;
            Add("azar_title", portrait);
            Add("captain", Human(1.40f, Cast.Dur));
            var sentinel = Human(1.52f, Cast.Sentinel);
            Run(sentinel, sentinel.scale, 6.5f).With(Gesture.Level);
            Add("sentinel", sentinel);
            // a Medusa: at her hair with her back to the room, then turning, then the look
            var medusa = Human(1.46f, Cast.Medusa);
            medusa.Own("comb", "Idle_TalkingPhone_Loop", fade: 0.25f);
            medusa.Own("stare", "Spell_Simple_Idle_Loop", fade: 0.12f);
            var glide = medusa.Fit("walk", "Walk_Formal_Loop", loop: true, fade: 0.16f);
            glide.fps = 8f / 1.333f; glide.frames = 8; glide.stride = 0.95f * medusa.scale; glide.paceMax = 3f;
            Add("medusa", medusa);
            // a thurifer: the arm stays up whatever the rest of him is doing
            var thurifer = Human(1.40f, Cast.Thurifer);
            thurifer.Own("swing", "Idle_Loop", fade: 0.15f).With(Gesture.Swing);
            thurifer.Map("walk").pose = Gesture.Swing;
            thurifer.Map("idle").pose = Gesture.Swing;
            var fling = thurifer.Fit("cast", "OverhandThrow", 0f, 0.95f, warp: new[] { 0f, 0f, 0.30f, 0.36f, 1f, 1f }, fade: 0.06f);
            fling.frames = 9; fling.fps = 14f;
            thurifer.Own("cough", "Idle_Loop", fade: 0.12f).With(Gesture.Cough);
            Add("thurifer", thurifer);
            Add("censer", Built(1.55f, a => CenserProp.Make(a)));
            Add("glass", Built(1.18f, a => GlassProp.Make(a)));
            // the Herdsman: half as tall again as the men he was cast to outlast
            var herd = Whole(() => Human(1.95f, Cast.Herdsman));
            herd.span = 2;
            Walk(herd, "walk", 1.95f);
            herd.Own("raise", "Sword_Regular_C", 0.02f, 0.40f, loop: false, speed: 0.75f, fade: 0.08f);
            herd.Own("sweep", "Sword_Regular_B", 0.12f, 0.62f, loop: false, speed: 1.1f, fade: 0.04f);
            herd.Own("lean", "Idle_Loop", speed: 0.5f).With(Gesture.Leaning);
            herd.Own("call", "Idle_Torch_Loop", fade: 0.1f);
            Add("herdsman", herd);
            foreach (var who in new[] { "baker", "potter", "oracle", "fisher", "priest", "sleeper_a", "sleeper_b", "sleeper_c" })
                Add(who, Cast.Manner(Human(1.33f * Cast.Tall(who), Cast.Person(who)), who));
            foreach (var who in Cast.Neighbours) Add(who, Cast.Manner(Human((Cast.Small.Contains(who) ? 0.98f : 1.33f) * Cast.Tall(who), Cast.Person(who)), who));
            Add("captain_child", Cast.Manner(Human(0.98f, Cast.Person("captain_child")), "captain_child"));
            var god = Whole(() => Human(4.2f, Cast.Person("god")));
            god.span = 2;
            Add("god", god);
            Add("goat", Built(1.30f, a => Beast.Make<Goat>(a, Goat.Body)));
            Add("dog", Built(1.30f, a => Beast.Make<Dog>(a, Dog.Body)));
            Add("cat", Built(1.30f, a => Beast.Make<Dog>(a, Dog.Cat)));
            Add("jackal", Built(1.62f, a => Beast.Make<JackalBeast>(a, JackalBeast.Body)));
            Add("den_mother", Built(2.3f, a => Beast.Make<JackalBeast>(a, JackalBeast.Mother), 2));
            Add("bull", Built(1.60f, a => Beast.Make<BullBeast>(a, BullBeast.Body), 2));
            Add("crab", Built(1.85f, a => CrabBeast.Make(a)));
            Add("moth", Built(1.60f, a => MothBeast.Make(a)));
            Hill();
            Dreams();
            Harbour();
        }

        /// <summary>A creature whose skeleton and skin are made by code.</summary>
        static ModelDef Built(float scale, Func<ModelActor, IPoser> build, int span = 1) =>
            new ModelDef { scale = scale, forward = 0f, build = build, span = span };

        /// <summary>A walk that keeps its feet under it: eight frames to the stride, true at the pace the clip was made for.</summary>
        static ClipMap Walk(ModelDef d, string anim, float scale)
        {
            var m = d.Fit(anim, "Walk_Loop", loop: true, fade: 0.14f);
            m.fps = 8f / 1.333f;
            m.frames = 8;
            m.stride = 0.9f * scale;
            m.paceMax = 3f;
            return m;
        }

        /// <summary>The run. The clip is a bounding 5.3 m/s; the planted part of each step is slowed to
        /// the true ground speed and the airborne part quickened, so feet stay where they land and
        /// the cadence stays a runner's (about 160 steps a minute at Azar's pace).</summary>
        static ClipMap Run(ModelDef d, float scale, float speed = 5.4f)
        {
            float natural = 5.26f * scale;                       // ground speed the clip's planted foot implies
            float plant = 0.14f * natural / speed;               // seconds each foot must stay down at our speed
            float air = Mathf.Clamp(0.34f - plant * 0.85f, 0.10f, 0.30f);
            float cycle = 2f * (plant + air);
            float a = plant / cycle, h = 0.5f;
            // the left foot lands as frame 2 begins, the right as frame 6 does
            var m = d.Fit("run", "Jog_Fwd_Loop", loop: true, phase: -0.25f, warp: new[] { 0f, 0f, a, 0.15f, h, 0.49f, h + a, 0.64f, 1f, 1f });
            m.shift = 0.03f;
            m.fps = 8f / cycle;
            m.frames = 8;
            m.stride = speed;
            return m;
        }

        static ClipMap With(this ClipMap m, Action<ModelActor, float> pose) { m.pose = pose; return m; }

        /// <summary>What every human in the game can do; each character adds or replaces as needed.</summary>
        static ModelDef Human(float scale, Action<ModelActor> dress)
        {
            scale *= Size;
            var d = new ModelDef { model = "UAL1", scale = scale, sized = Size, heads = Heads, whole = whole };
            float stout = whole ? 1f : Stout;
            d.stout = stout;
            d.dress = m => { Stance.Put(m); dress(m); Sturdy(m, stout); };
            d.Own("idle", "Idle_Loop");
            d.Own("talk", "Idle_Talking_Loop");
            d.Own("sleep", "Idle_Loop", speed: 0.5f).With(Gesture.Asleep());
            d.Own("lean", "Idle_Loop", speed: 0.5f).With(Gesture.Leaning);
            var lie = d.Own("lie", "Death01", 2.30f, 2.40f, loop: false, fade: 0f).With(Gesture.Lying);
            lie.yaw = 90f;
            lie.nudge = new Vector3(0, 0, -0.55f);
            Walk(d, "walk", scale);
            Walk(d, "sleepwalk", scale).With(Gesture.Sleepwalk);
            var knead = d.Own("knead", "PickUp_Table", 0.10f, 0.42f, speed: 0.75f).With(Gesture.Kneading);
            knead.bounce = true;
            d.Own("cower", "Crouch_Idle_Loop").With(Gesture.Cower);
            d.Own("point", "Idle_Loop").With(Gesture.Point);
            d.Own("shrug", "Idle_Loop").With(Gesture.Shrug);
            d.Own("sigh", "Idle_Loop").With(Gesture.Sigh);
            d.Own("itemget", "Idle_Torch_Loop");
            d.Own("open", "Chest_Open", loop: false, fade: 0.08f);
            d.Own("hurt", "Hit_Chest", loop: false, fade: 0.03f);
            d.Own("death", "Death01", loop: false, fade: 0.08f);
            return d;
        }

        /// <summary>What a man can do with his head down, or with his feet where they are: Stance leaves these alone.</summary>
        static readonly HashSet<string> HeadDown = new HashSet<string> { "sleep", "lean", "lie", "sleepwalk", "knead", "cower", "hurt", "death", "roll", "climb", "stairs", "duck", "nod", "doze", "wake",
                                                                         "yawn", "idle_nod", "scrub", "rail" }, FeetBusy = new HashSet<string> { "climb", "stairs" };

        /// <summary>What is done with his eyes shut.</summary>
        static readonly HashSet<string> Sleeping = new HashSet<string> { "sleep", "lean", "lie", "sleepwalk", "knead", "nod", "doze", "idle_nod", "stamp", "mallet", "hang", "carry", "sound", "handon", "armlock", "stitch", "onefoot", "pour" };

        /// <summary>Said once the whole list of a figure is written: which of its clips are standing, and which are looking up.</summary>
        static void Upright(ModelDef d)
        {
            foreach (var a in d.anims)
            {
                a.Value.stands = a.Value.clip != null && a.Value.clip.StartsWith("Idle_") && !a.Value.clip.Contains("Shield") && !FeetBusy.Contains(a.Key);
                a.Value.faces = a.Value.up || !HeadDown.Contains(a.Key);
                a.Value.lies = a.Key == "lie";
                a.Value.still = a.Value.stands && a.Value.faces && a.Value.own && (a.Value.pose == null || a.Value.quiet) && !a.Value.clip.Contains("Talk");
                a.Value.asleep = Sleeping.Contains(a.Key);
                if (a.Value.still && a.Value.step == 30f) a.Value.step = 2.5f;       // (he breathes in, he breathes out; drawn thirty times a second it is a shimmer)
            }
        }

        static ModelDef Azar(float scale)
        {
            var d = Human(scale, Cast.Azar);
            Run(d, d.scale);        // (measured on him as he stands)
            // the three cuts, chained the way a swordsman chains them: a rising cut from the left hip,
            // a backhand cut across at the shoulder, and an overhead chop that ends it. Each clip begins
            // where the one before left the blade; the strike of each falls on the frame the game hits on.
            d.Fit("attack1", "Sword_Regular_A", 0.10f, 0.433f, warp: new[] { 0f, 0f, 0.333f, 0.45f, 1f, 1f }, fade: 0.04f);
            d.Fit("attack2", "Sword_Regular_B", 0.12f, 0.533f, warp: new[] { 0f, 0f, 0.333f, 0.363f, 1f, 1f }, fade: 0.04f);
            var chop = d.Fit("attack3", "Sword_Regular_C", 0.22f, 1.02f, warp: new[] { 0f, 0f, Player.ChopHit / (float)Player.ChopFrames, 0.54f, 1f, 1f }, fade: 0.05f);
            chop.frames = Player.ChopFrames;
            chop.fps = 17f;
            d.Fit("roll", "Roll", 0.30f, 1.02f, fade: 0.05f);
            d.Own("push", "Push_Loop");
            // hand over hand on a ladder, foot by foot on a stair: standing still, and all of it laid over that (Climb)
            d.Own("climb", "Idle_Loop", fade: 0.14f).With(Climb.Hero);
            // bent double, in at a hole that was not made for a man to walk through
            d.Own("duck", "Crouch_Fwd_Loop", fade: 0.09f);
            d.Own("stairs", "Idle_Loop", fade: 0.14f).With(Climb.Hero);
            d.Own("use", "Spell_Simple_Shoot", loop: false, fade: 0.06f);
            d.Own("block", "Idle_Shield_Loop", fade: 0.05f);
            d.Own("guard", "Idle_Shield_Loop", fade: 0.07f);
            // the throw: the arm comes over, and the wheel leaves his hand on the frame the game lets it go
            var thr = d.Fit("throw", "OverhandThrow", 0.10f, 1.05f, warp: new[] { 0f, 0f, Player.ThrowFrame / (float)Player.ThrowFrames, 0.25f, 1f, 1f }, fade: 0.05f);
            thr.frames = Player.ThrowFrames;
            thr.fps = 15f;
            d.Own("nod", "Idle_Loop", fade: 0.05f).With(Gesture.NodOff);
            d.Own("wake", "Idle_Loop", fade: 0.03f).With(Gesture.WakeUp);
            d.Own("doze", "Idle_Loop", speed: 0.5f).With(Gesture.Doze);
            d.Own("yawn", "Idle_Loop").With(Gesture.Yawn);
            d.Own("idle_nod", "Idle_Loop").With(Gesture.CatchHimself);
            return d;
        }
    }
}
