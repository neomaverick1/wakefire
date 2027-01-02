// Sprite sheets: rows are (animation, direction), columns are frames. Right-facing frames are
// the left ones mirrored. A character with a rigged model (ModelDefs) is drawn from the model
// stage instead; its sheet then only supplies the frame counts the game logic keeps time by.
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public enum Facing { Down, Up, Left, Right }

    [Serializable] public class SheetJson { public int size; public float[] pivot; public AnimJson[] anims; public string looks; }
    [Serializable] public class AnimJson { public string name, dir; public int row, frames; }

    public class SpriteSheet
    {
        public readonly Dictionary<string, Sprite[]> anims = new Dictionary<string, Sprite[]>();
        public string name;
        static readonly Dictionary<string, SpriteSheet> cache = new Dictionary<string, SpriteSheet>();

        /// <summary>The sheet of one of the three peoples who has a cloth of his own ("vell_orb" of "vell_glim": vell_orb_glim), or that of his kind.</summary>
        public static string Own(string sheet, string id)
        {
            if (id == null || !(sheet.StartsWith("vell_") || sheet.StartsWith("tock_"))) return sheet;
            string own = sheet + id.Substring(id.LastIndexOf('_'));
            return Resources.Load<TextAsset>("Sprites/" + own) ? own : sheet;
        }

        public static SpriteSheet Load(string name)
        {
            if (cache.TryGetValue(name, out var s)) return s;
            s = new SpriteSheet { name = name };
            // (whoever has a model is drawn from that: of his old sheet only how many pictures a movement has is wanted, and not one of them is loaded)
            bool drawn = ModelDefs.For(name) == null;
            var tex = drawn ? Resources.Load<Texture2D>("Sprites/" + name) : null;
            if (drawn) tex.filterMode = FilterMode.Point;
            var meta = JsonUtility.FromJson<SheetJson>(Resources.Load<TextAsset>("Sprites/" + name).text);
            int S = meta.size;
            var pivot = new Vector2(meta.pivot[0] / S, 1f - meta.pivot[1] / S);
            foreach (var a in meta.anims)
            {
                var arr = new Sprite[a.frames];
                for (int i = 0; drawn && i < a.frames; i++)
                {
                    var rect = new Rect(i * S, tex.height - (a.row + 1) * S, S, S);
                    arr[i] = Sprite.Create(tex, rect, pivot, 16f, 0, SpriteMeshType.FullRect);
                }
                s.anims[a.name + ":" + a.dir] = arr;
            }
            s.looks = meta.looks;
            cache[name] = s;
            return s;
        }

        /// <summary>A sheet that has only the one picture of somebody: which way it looks ("left", "right", or straight out of it). The other way it is turned over.</summary>
        public string looks;

        public Sprite[] Get(string anim, Facing f, out bool flip)
        {
            flip = f == Facing.Right;
            string d = f == Facing.Down ? "down" : f == Facing.Up ? "up" : "left";
            if (anims.TryGetValue(anim + ":" + d, out var arr)) return arr;
            if (anims.TryGetValue(anim + ":down", out arr)) { flip = looks == "right" ? f == Facing.Left : looks == "left" && f == Facing.Right; return arr; }
            return null;
        }
    }

    public class SpriteAnim : MonoBehaviour
    {
        public SpriteRenderer sr;
        SpriteSheet sheetValue;
        public ModelActor model;
        public string modelAs;                 // set before the sheet to be played by another model (the big Azar of the title screen)
        public SpriteSheet sheet
        {
            get => sheetValue;
            set
            {
                sheetValue = value;
                var def = value != null ? ModelDefs.For(modelAs ?? value.name) : null;
                if (def != null && !model && sr) model = ModelActor.Attach(this, def);
            }
        }
        public string anim = "idle";
        public Facing facing = Facing.Down;
        public float fps = 8f;
        public bool loop = true;
        public float time;
        public int Frame { get; private set; }
        public int FrameCount { get; private set; }
        public bool Done => !loop && time * fps >= FrameCount;
        Sprite[] frames;
        public event Action<string, int> FrameChanged;

        public static readonly Dictionary<string, (float fps, bool loop)> Timing = new Dictionary<string, (float, bool)>
        {
            { "idle", (3f, true) }, { "run", (14f, true) }, { "walk", (10f, true) }, { "attack1", (20f, false) }, { "attack2", (20f, false) },
            { "attack3", (17f, false) }, { "roll", (24f, false) }, { "hurt", (10f, false) }, { "death", (8f, false) }, { "nod", (12f, false) },
            { "wake", (12f, false) }, { "use", (10f, false) }, { "itemget", (2f, false) }, { "push", (8f, true) }, { "block", (8f, false) }, { "guard", (3f, true) }, { "throw", (15f, false) },
            { "doze", (9f, false) }, { "yawn", (7f, false) }, { "shrug", (2f, false) }, { "point", (2f, false) }, { "sigh", (3f, false) },
            { "idle_nod", (8f, false) }, { "open", (1f, false) },
            // townsfolk
            { "sleep", (1.6f, true) }, { "lean", (1.4f, true) }, { "lie", (0.7f, true) }, { "talk", (7f, true) }, { "knead", (5f, true) },
            { "sleepwalk", (6f, true) }, { "cower", (3f, true) },
            // the goat
            { "goat:idle", (6f, true) }, { "goat:walk", (9f, true) }, { "stare", (0.5f, true) }, { "eat", (5f, true) }, { "bleat", (6f, false) },
            { "butt", (14f, false) },
            // creatures and the bull
            { "crab:attack", (12f, false) }, { "bull:shoot", (8f, false) }, { "bull:charge", (14f, true) }, { "bull:stun", (5f, true) },
            // the Hill of Sleepers
            { "wait", (3f, true) }, { "no", (3f, true) }, { "yes", (3f, true) }, { "sit", (3f, true) }, { "sit_talk", (3f, true) }, { "lamp", (3f, true) },
            { "comb", (3f, true) }, { "swing", (3f, true) }, { "cough", (3f, true) }, { "gather", (3f, true) }, { "fire", (3f, true) }, { "scratch", (12f, false) }, { "slam", (13f, false) }, { "cast", (12f, false) }, { "rise", (1f, false) }, { "reel", (1.2f, false) }, { "kneel", (1f, true) },
        };

        public void Play(string name, Facing f, bool restart = false)
        {
            if (name == anim && f == facing && !restart && frames != null) return;
            if (model && name == anim && !restart && played)
            {
                facing = f;                     // turning in mid-stride keeps the stride
                model.Face(f);
                return;
            }
            played = true;
            plays++;
            anim = name;
            facing = f;
            var t = Timing.TryGetValue(sheet.name + ":" + name, out var tm) ? tm : Timing.TryGetValue(name, out tm) ? tm : (8f, true);
            fps = t.Item1;
            loop = t.Item2;
            frames = sheet.Get(name, f, out bool flip);
            FrameCount = frames != null ? frames.Length : 1;
            time = 0;
            Frame = -1;
            if (model)
            {
                var map = model.def.Map(name);
                if (map != null && map.fps > 0) fps = map.fps;
                if (map != null && map.frames > 0) FrameCount = map.frames;
                if (map != null && map.once) loop = false;
                model.Face(f, !shown);
                model.Play(name, restart);
                shown = true;
            }
            else sr.flipX = flip;
            Tick(0);
        }

        bool played, shown;
        int plays;                              // how many times Play has started something: see Reach

        /// <summary>From the frame last shown to the one the clock has reached, announcing every frame on the way.
        /// When a tick is a long one (a stutter on a slow phone) the picture skips frames; what happens on a frame
        /// (the blade landing, the flame held out) still happens. False if somebody listening started another
        /// animation or did away with this one: the tick stops there.</summary>
        bool Reach(int g, int n)
        {
            if (g == Frame) return true;
            int from = Frame;
            int steps = from < 0 ? g + 1 : loop ? ((g - from) % n + n) % n : g - from;
            if (steps < 1) steps = 1;                        // (the clock was put back: straight there)
            int serial = plays;
            for (int i = steps - 1; i >= 0; i--)
            {
                int f = loop ? ((g - i) % n + n) % n : g - i;
                Frame = f;
                if (!model && frames != null && f < frames.Length) sr.sprite = frames[f];
                FrameChanged?.Invoke(anim, f);
                if (!this || plays != serial) return false;
            }
            return true;
        }

        public void SetFacing(Facing f)
        {
            if (f == facing) return;
            if (model) { facing = f; model.Face(f); return; }
            float keep = time;
            int keepFrame = Frame;
            frames = sheet.Get(anim, f, out bool flip);
            facing = f;
            sr.flipX = flip;
            time = keep;
            Frame = keepFrame;
            if (frames != null && Frame >= 0) sr.sprite = frames[Mathf.Clamp(Frame, 0, frames.Length - 1)];
        }

        public void Tick(float dt)
        {
            if (model)
            {
                // a walk or run keeps pace with the ground actually covered, so feet don't slide
                var stride = model.Current;
                float step = stride != null && stride.stride > 0 ? dt * Mathf.Clamp(model.velocity.magnitude / stride.stride, stride.paceMin, stride.paceMax) : dt;
                time += step;
                int n = Mathf.Max(1, FrameCount);
                int g = (int)(time * fps);
                g = loop ? g % n : Mathf.Min(g, n - 1);
                if (!Reach(g, n)) return;
                float through = time * fps / n;
                model.Advance(dt, loop ? Mathf.Repeat(through, 1f) : Mathf.Clamp01(through));
                return;
            }
            if (frames == null || frames.Length == 0) return;
            time += dt;
            int f = (int)(time * fps);
            f = loop ? f % frames.Length : Mathf.Min(f, frames.Length - 1);
            Reach(f, frames.Length);
        }
    }
}
