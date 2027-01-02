// The Sleeper's Anchor. A small stone anchor shod in bronze, on a coil of rope at his belt. The
// night ferrymen carried one: sleep drifts, and they liked to wake where they had left themselves.
//
//   Item button, awake       he sets it down where he stands. It stays there.
//   Asleep                   a thin gold line runs from him back to it.
//   Waking                   by choice, or because the meter ran out: he is pulled back along the line
//                            in an instant, and wakes at the anchor and not where he was standing.
//   Item button beside it    he picks it up. With no anchor down, waking is what it always was.
//   Awake, facing something  it is thrown one step, lands hard, and whatever it lands on stays put for
//   a step away that will    as long as it lies there: a thing that rolls spins on the spot, a thing
//   not keep still           that walks walks on the spot, a floor plate stays pressed.
//
// One anchor, so one thing at a time. Where it lies is part of the journey (a flag "anchor@<map>" and four
// counts), so it is still lying there after a save, a fall, or a week away.
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    /// <summary>Something the Sleeper's Anchor can land on and hold where it is.</summary>
    public interface IHoldable
    {
        /// <summary>Where it is: where the anchor comes down.</summary>
        Vector2 HoldPoint { get; }
        /// <summary>Is it there to be landed on, this moment, by a man who is awake?</summary>
        bool CanHold { get; }
        /// <summary>The anchor has landed on it (true), or has been lifted off it (false).</summary>
        void Hold(bool on);
    }

    public class Anchor : MonoBehaviour
    {
        /// <summary>The one lying in this place, if it is lying in this place.</summary>
        public static Anchor I;
        /// <summary>One step: how far it is thrown.</summary>
        public const float Step = 1.15f;
        /// <summary>Near enough to pick it up (he threw it one step, and may not want to stand any nearer what it is on).</summary>
        public const float Beside = 1.6f;
        /// <summary>...and how near to the place where it left his hand he has to stand to haul it in from there, wherever it lies by now.</summary>
        public const float Home = 0.6f;
        const string AtFlag = "anchor@";

        /// <summary>Other things that can be held, which are not creatures and not plates (they say so themselves).</summary>
        public static readonly List<IHoldable> Others = new List<IHoldable>();

        public Vector2 pos;
        IHoldable held;
        SpriteRenderer sr, shadow;
        LightBlob glow;
        bool flying;
        float lift;

        // ------------------------------------------------------------------ where it is, for the journey's record
        public static bool Have => Story.Has("item_anchor");

        /// <summary>The place it is lying in, or null: it is at his belt.</summary>
        public static string DownMap
        {
            get
            {
                foreach (var f in Story.Flags) if (f.StartsWith(AtFlag)) return f.Substring(AtFlag.Length);
                return null;
            }
        }
        public static bool Down => DownMap != null;
        public static bool DownHere => Game.I && DownMap != null && DownMap == Game.I.CurrentMap;
        /// <summary>Where it lies, and where he stood when it left his hand (which is where he wakes).</summary>
        public static Vector2 Lies => new Vector2(Story.Count("anchor_x") / 100f, Story.Count("anchor_y") / 100f);
        public static Vector2 Stood => new Vector2(Story.Count("anchor_sx") / 100f, Story.Count("anchor_sy") / 100f);
        /// <summary>What it is lying on, if that is something that would rather be elsewhere.</summary>
        public static bool Holding(IHoldable h) => I && I.held == h && h != null;

        static void Record(Vector2 lies, Vector2 stood)
        {
            Forget();
            Story.Set(AtFlag + Game.I.CurrentMap);
            Story.SetCount("anchor_x", Mathf.RoundToInt(lies.x * 100f));
            Story.SetCount("anchor_y", Mathf.RoundToInt(lies.y * 100f));
            Story.SetCount("anchor_sx", Mathf.RoundToInt(stood.x * 100f));
            Story.SetCount("anchor_sy", Mathf.RoundToInt(stood.y * 100f));
        }

        static void Forget()
        {
            var old = new List<string>();
            foreach (var f in Story.Flags) if (f.StartsWith(AtFlag)) old.Add(f);
            foreach (var f in old) Story.Clear(f);
        }

        public static string Art => Down ? "anchor_out" : "sleepers_anchor";
        public static string About => Down
            ? "It is down: the coil at your belt ends in an empty loop.|You wake beside it. There, or where you threw it from, press again to take it up."
            : "A small stone anchor shod in bronze.|Set it down, and when you wake you wake where it lies. Thrown at something a step away, it holds it there.";

        // ------------------------------------------------------------------ when a place loads
        public static void Setup(Map m)
        {
            I = null;
            Others.Clear();
            // (the line is there for the whole visit, whether or not he has the anchor yet: it shows itself only when he
            // has it, it is down, and he is asleep. Got in this place and set down at once, it is there as well.)
            var go = new GameObject("Anchor line");
            go.transform.SetParent(m.transform, false);
            go.AddComponent<AnchorLine>().entry = Player.I ? Player.I.pos : Vector2.zero;
            if (!Have) return;
            if (DownHere) Create(Lies);
        }

        static Material ownMat;
        static Anchor Create(Vector2 at)
        {
            var go = new GameObject("Sleeper's Anchor");
            go.transform.SetParent(Map.Current ? Map.Current.transform : null, false);
            var a = go.AddComponent<Anchor>();
            a.pos = at;
            var body = new GameObject("Sprite");
            body.transform.SetParent(go.transform, false);
            a.sr = body.AddComponent<SpriteRenderer>();
            // (it is the one thing in a dream that is exactly what it was when he lay down)
            if (!ownMat) { ownMat = new Material(Map.SpriteMat); ownMat.SetFloat("_DreamKeep", 1f); }
            a.sr.sharedMaterial = ownMat;
            a.sr.sprite = Map.GetSprite("Items/anchor_down", 12, 20);
            a.shadow = Npc.MakeShadow(go.transform, WorldLayer.Both, 10);
            a.glow = LightBlob.Create(go.transform, at, 2.4f, new Color(1f, 0.82f, 0.42f), 0.55f, false);
            a.glow.height = 0.35f;
            a.glow.world = WorldLayer.Dream;
            I = a;
            a.Place();
            return a;
        }

        void OnDestroy() { if (I == this) I = null; }

        void Place()
        {
            transform.position = new Vector3(pos.x, pos.y, 0);
            sr.transform.localPosition = new Vector3(0, Mathf.Round(lift * 16f) / 16f, 0);
            // (it lies on the floor: whoever stands at it stands over it)
            sr.sortingOrder = Map.Order(pos.y) - 3 + (flying ? 8 : 0);
            if (shadow) shadow.sortingOrder = Map.Order(pos.y) - 4;
        }

        void Update()
        {
            // what it was lying on has gone (cut down, or the room let go of it): it lies on the floor
            if (held != null && (held is Object o && !o)) held = null;
            if (held != null && !flying) pos = held.HoldPoint;
            Place();
        }

        // ------------------------------------------------------------------ the item button
        /// <summary>The item button, with the anchor on it.</summary>
        public static void Use(Player p)
        {
            if (Dream.I && Dream.I.Dreaming) { Tug(p); return; }
            if (Down)
            {
                if (I && !I.flying && (Vector2.Distance(I.pos, p.pos) <= Beside || Vector2.Distance(Stood, p.pos) <= Home)) { p.AnchorReach(true); return; }
                Elsewhere();
                return;
            }
            var on = Ahead(p, out var at);
            if (on != null) { p.AnchorCast(on, at); return; }
            p.AnchorReach(false);
        }

        /// <summary>His hand has got there: it goes down where he stands, or comes up.</summary>
        public static void Hand(Player p, bool lift)
        {
            if (lift)
            {
                if (!I) return;
                if (I.held != null) I.held.Hold(false);
                if (Vector2.Distance(I.pos, p.pos) > Beside) Streak(I.pos, p.pos);      // (hauled in, along its line)
                Fx.Dust(I.pos, 2);
                Destroy(I.gameObject);
                I = null;
                Forget();
                Sfx.Play("anchor_up", 0.85f, 0.03f);
                Hud.Pulse();
                return;
            }
            if (Down) return;
            // at his feet, a little the way he is facing, so that it is there to be seen; never in a wall or over a drop
            var at = p.pos + p.Dir * 0.4f;
            if (Solids.Overlaps(new Rect(at - new Vector2(0.2f, 0.1f), new Vector2(0.4f, 0.2f)), p.pos, p) || Player.OverPit(at)) at = p.pos;
            var a = Create(at);
            Record(at, p.pos);
            Sfx.Play("anchor_down", 0.9f, 0.03f);
            Fx.Dust(at, 2);
            a.Press();
            Hud.Pulse();
            if (Story.I && !Story.I.Running && Story.Bump("anchor_set") == 0)
                Story.Run(Story.Narrate("The anchor goes down, and the rope pays out from your belt to nothing: a loop, and the idea of a line.^It is not going anywhere. That is the one thing it knows how to do."));
        }

        /// <summary>It has left his hand: one step through the air, and down on whatever is there.</summary>
        public static void Fly(Player p, IHoldable on, Vector2 at)
        {
            if (Down) return;
            var a = Create(p.pos + new Vector2(0, 0.2f));
            a.flying = true;
            Record(at, p.pos);
            a.StartCoroutine(a.Arc(p.pos, on, at));
        }

        IEnumerator Arc(Vector2 from, IHoldable on, Vector2 at)
        {
            var frames = new Sprite[8];
            for (int i = 0; i < 8; i++) frames[i] = Map.GetSprite("Items/anchor_fly_" + i, 12, 12);
            const float time = 0.24f;
            for (float t = 0; t < time; t += Time.deltaTime)
            {
                float k = t / time;
                // (if what it was thrown at is still going, it comes down where that has got to)
                if (on != null && !(on is Object o && !o)) at = on.HoldPoint;
                pos = Vector2.Lerp(from, at, k);
                lift = 0.9f * (1 - k) + Mathf.Sin(k * Mathf.PI) * 0.7f;
                if (frames[0]) sr.sprite = frames[Mathf.Min(7, (int)(k * 8f))];
                yield return null;
            }
            pos = at; lift = 0; flying = false;
            sr.sprite = Map.GetSprite("Items/anchor_down", 12, 20);
            Record(at, Stood);
            Sfx.Play("anchor_land", 1f, 0.03f);
            PixelView.I.Shake(2, 0.14f);
            Fx.Dust(at + new Vector2(-0.3f, 0), 3); Fx.Dust(at + new Vector2(0.3f, 0), 3);
            if (on != null && !(on is Object gone && !gone) && on.CanHold)
            {
                held = on;
                on.Hold(true);
            }
            Press();
            Hud.Pulse();
            if (held != null && Story.I && !Story.I.Running && Story.Bump("anchor_held") == 0)
                Story.Run(Story.Narrate("It lands the way a decision lands.^Whatever is under it is going to go on doing what it was doing. It is going to do it there."));
        }

        /// <summary>A floor plate under it is a floor plate with something heavy on it.</summary>
        void Press()
        {
            var map = Map.Current;
            if (!map) return;
            foreach (var pr in map.props)
                if (pr && pr.Kind == "plate" && !pr.lit && Vector2.Distance(pr.basePos, pos) < 0.7f) map.Press(pr);
        }

        /// <summary>What is a step in front of him that will not keep still, and where it is.</summary>
        static IHoldable Ahead(Player p, out Vector2 at)
        {
            var q = p.pos + p.Dir * Step;
            at = q;
            IHoldable best = null;
            float bd = 0.95f;
            foreach (var e in Enemy.All)
            {
                if (!e) continue;
                IHoldable h = e;
                if (!h.CanHold) continue;
                float d = Vector2.Distance(h.HoldPoint, q);
                if (d < bd && !Solids.WallBetween(p.pos, h.HoldPoint)) { bd = d; best = h; at = h.HoldPoint; }          // (never through a wall)
            }
            foreach (var h in Others)
            {
                if (h == null || (h is Object o && !o) || !h.CanHold) continue;
                float d = Vector2.Distance(h.HoldPoint, q);
                if (d < bd && !Solids.WallBetween(p.pos, h.HoldPoint)) { bd = d; best = h; at = h.HoldPoint; }
            }
            if (best != null) return best;
            var map = Map.Current;
            if (map)
                foreach (var pr in map.props)
                    if (pr && pr.Kind == "plate" && !pr.lit && Vector2.Distance(pr.basePos, q) < 0.8f && !Solids.WallBetween(p.pos, pr.basePos)) { at = pr.basePos; return new PlateUnder(pr); }
            return null;
        }

        class PlateUnder : IHoldable
        {
            readonly Prop plate;
            public PlateUnder(Prop p) { plate = p; }
            public Vector2 HoldPoint => plate ? plate.basePos : Vector2.zero;
            public bool CanHold => false;          // (nothing to hold: the anchor only has to lie on it, and Press sees to that)
            public void Hold(bool on) { }
        }

        static void Elsewhere()
        {
            Sfx.Play("deny", 0.5f);
            if (Story.I && !Story.I.Running && Story.Bump("anchor_elsewhere") % 3 == 0)
                Story.Run(Story.Narrate("The coil at your belt ends in a loop with nothing in it.^The anchor is where you left it. That is the whole of what an anchor is for."));
        }

        /// <summary>Asleep there is nothing at his belt but the line: he gives it a pull, and it shows him where it goes.</summary>
        static void Tug(Player p)
        {
            if (!Down) { Sfx.Play("deny", 0.5f); return; }
            Sfx.Play("anchor_tug", 0.7f, 0.04f);
            AnchorLine.Glint();
        }

        // ------------------------------------------------------------------ waking
        /// <summary>He is waking with the anchor down. In this place: he is where it lies before his eyes are open, and
        /// the caller wakes him there (false). In another: this sees to all of it (true).</summary>
        public static bool Recall(Player p)
        {
            if (!Have || !Down || !Game.I) return false;
            var to = Stood;
            if (DownHere)
            {
                if (Vector2.Distance(p.pos, to) < 0.3f) return false;
                Streak(p.pos, to);
                p.HauledTo(to);
                if (Rooms.I) Rooms.I.Jump(to);
                Game.I.View.SnapTo(to);
                Sfx.Play("anchor_haul", 0.9f, 0.02f);
                return false;
            }
            Game.I.StartCoroutine(Across(p, DownMap, to));
            return true;
        }

        static IEnumerator Across(Player p, string map, Vector2 to)
        {
            Game.Busy = true;
            p.SetState(Player.State.Cutscene, "idle");
            Sfx.Play("anchor_haul", 0.9f, 0.02f);
            Streak(p.pos, p.pos + new Vector2(0, 9f));
            yield return Fade.Out(0.16f);
            if (Dream.I) Dream.I.SetInstant(false);
            Game.I.EnterMap(map, null);
            p.HauledTo(to);
            if (Rooms.I) Rooms.I.Jump(to);
            Game.I.View.SnapTo(to);
            Save.Write(map, Game.I.CurrentSpawn);
            if (!Game.Houses(map)) Notices.Place(map);
            yield return null;
            yield return Fade.In(0.22f);
            Sfx.Play("dream_out");
            p.SetState(Player.State.Free, "idle");
            Game.Busy = false;
        }

        /// <summary>The line, for the instant it is a road: gold along the whole of it.</summary>
        static void Streak(Vector2 from, Vector2 to)
        {
            float d = Vector2.Distance(from, to);
            int n = Mathf.Clamp(Mathf.RoundToInt(d * 2.5f), 6, 60);
            for (int i = 0; i <= n; i++)
            {
                var at = Vector2.Lerp(from, to, i / (float)n) + new Vector2(0, 0.55f) + Random.insideUnitCircle * 0.08f;
                Fx.Spawn(at, (to - from).normalized * 1.2f, 0f, 0f, 0.28f + 0.3f * i / n, new Color(1f, 0.9f, 0.55f), new Color(0.85f, 0.5f, 0.15f), 0f, 1);
            }
        }
    }

    /// <summary>The line from a sleeper back to his anchor: thin, gold, and only there in the dream.</summary>
    class AnchorLine : MonoBehaviour
    {
        public Vector2 entry;
        public bool Showing { get; private set; }
        Rope rope;
        LightBlob glint;
        static float pulse = -1f;

        /// <summary>A pull on the line: a light runs along it, from his hand to where it is made fast.</summary>
        public static void Glint() => pulse = 0f;

        void Start()
        {
            rope = Rope.Make(transform, WorldLayer.Dream);
            rope.Own(WorldLayer.Dream, 1f);
            rope.a = new Color(1f, 0.84f, 0.42f);
            rope.b = new Color(0.86f, 0.62f, 0.22f);
            rope.lay = 2;
            rope.orderBias = 5;
            glint = LightBlob.Create(transform, Vector2.zero, 1.6f, new Color(1f, 0.86f, 0.5f), 0f, false);
            glint.height = 0.5f;
            glint.world = WorldLayer.Dream;
        }

        void LateUpdate()
        {
            var p = Player.I;
            bool show = p && Anchor.Have && Anchor.Down && Dream.I && Dream.I.Dreaming && p.state != Player.State.Dead;
            Showing = show;
            if (!show) { rope.Hide(); glint.intensity = 0; pulse = -1f; return; }
            Vector2 from = p.pos + new Vector2(0, 0.55f);
            // (lying in another place: the line goes back the way he came in, and on from there)
            Vector2 to = Anchor.I ? Anchor.I.pos + new Vector2(0, 0.2f) : entry + new Vector2(0, 0.2f);
            rope.clip = new Rect(p.pos.x - 13f, p.pos.y - 9f, 26f, 18f);
            rope.Begin();
            rope.Span(from, to);
            rope.End();
            if (pulse >= 0)
            {
                pulse += Time.deltaTime * 2.2f;
                float reach = Mathf.Min(1f, 14f / Mathf.Max(0.01f, Vector2.Distance(from, to)));
                glint.transform.position = Vector2.Lerp(from, to, Mathf.Clamp01(pulse) * reach);
                glint.intensity = pulse < 1f ? 0.9f : Mathf.Max(0, 0.9f - (pulse - 1f) * 3f);
                if (pulse > 1.4f) pulse = -1f;
            }
            else glint.intensity = 0;
        }
    }

    public partial class Player
    {
        int anchorHand;                 // the reach in progress: 1 setting it down, 2 taking it up
        IHoldable anchorOn;
        Vector2 anchorAt;

        /// <summary>He bends to put the anchor down, or to take it up.</summary>
        public void AnchorReach(bool lift)
        {
            StartUse();
            anchorHand = lift ? 2 : 1;
        }

        /// <summary>He throws it, one step, at what is there.</summary>
        public void AnchorCast(IHoldable on, Vector2 at)
        {
            anchorOn = on;
            anchorAt = at;
            var d = at - pos;
            if (d.sqrMagnitude > 0.01f) Face(FacingOf(d, facing));
            StartThrow("anchor");
        }

        /// <summary>The line has him: he is where the anchor is, and that is the last place he stood awake.</summary>
        public void HauledTo(Vector2 to)
        {
            pos = to;
            lastSafe = to;
            vel = Vector2.zero;
            Place();
        }
    }
}
