// The Best Bower. A ship's best bower is the heaviest anchor she owns, kept at the bow for the
// night nothing else will hold her. The Prompt's is a slab of Dilmun limestone as tall as a man,
// shod in bronze, on eighteen fathoms of cable as thick as a wrist. They let it go forty nights
// ago, four lengths from a harbour with no fire on its mole, to stop her. It did not stop her.
// Nobody has told it. It has been trying ever since: the cable runs from her hawse to the stone,
// and the stone goes about her foredeck on its two stakes looking for something to hold.
//
// It cannot be hurt. A blade rings off it. It is beaten the way a sailor deals with any cable
// that has something on the end of it: a turn round a bitt. There are two bitts on her foredeck.
// The stone comes straight at whoever is there, always, and its cable comes after it; led round a
// bitt, the cable takes a turn, and every turn is less cable for it to go about on. When there is
// none left it is made fast, and that is all an anchor ever wanted.
//
//   It comes on           rocking from one stake to the other. A slow walk, that gets quicker
//                         with every turn it has taken.
//   Near enough           it lifts on its cable and comes down flukes first where he is standing.
//                         It is stuck in the deck for a moment afterwards.
//   Brought up short      (he is somewhere its cable will not let it go) it leans back on the
//                         cable and swings on it, the short way round to him. A swing takes turns
//                         as well as a walk does. It has never worked that out.
//   A turn the wrong way  comes off again. A cable does not mind which way it is led.
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public class Bower : Enemy
    {
        public enum S { Wait, Haul, Rise, Slam, Down, Strain, Swing, Fast }
        public S s = S.Wait;
        public static Bower Current;

        /// <summary>How much cable it has, from the hawse, in tiles; and how much of that it must be down to before it is fast.</summary>
        public const float Cable = 18f, Short = 2.3f;
        const float BittR = 0.42f, Eye = 2.0f;

        class Turn { public int bitt; public float sign, wound; }
        readonly List<Turn> turns = new List<Turn>();
        Vector2 hawse;
        Vector2[] bitts = new Vector2[0];
        Vector2 was, slamAt, swingAbout;
        float swingFrom, swingTo, swingR, swingClock, sinceSwing, eyeLift;
        int most;
        bool rang;
        Rope rope;

        public static Bower Spawn(Vector2 at)
        {
            SpriteAnim.Timing["bower:idle"] = (1.5f, true);
            SpriteAnim.Timing["bower:haul"] = (5f, true);
            SpriteAnim.Timing["bower:rise"] = (7f, false);
            SpriteAnim.Timing["bower:slam"] = (16f, false);
            SpriteAnim.Timing["bower:strain"] = (9f, true);
            SpriteAnim.Timing["bower:swing"] = (6f, true);
            SpriteAnim.Timing["bower:fast"] = (1f, true);
            return Make<Bower>("bower", "idle", at, WorldLayer.Both, 99);
        }

        protected override void Init()
        {
            Current = this;
            speed = 2.2f; half = new Vector2(0.62f, 0.26f); touchDamage = 0; roams = false;
            var map = Map.Current;
            var hw = map ? map.Marker("hawse") : null;
            hawse = hw != null ? Map.ToWorld(hw.x, hw.y) : pos + new Vector2(0, 2f);
            var list = new List<Vector2>();
            if (map) foreach (var mk in map.data.markers) if (mk.kind == "bitt") list.Add(Map.ToWorld(mk.x, mk.y));
            bitts = list.ToArray();
            was = pos;
            rope = Rope.Make(transform, WorldLayer.Both, 2);
            rope.a = new Color(0.66f, 0.54f, 0.34f); rope.b = new Color(0.43f, 0.33f, 0.20f);
            rope.lay = 3; rope.orderBias = -1;
        }

        protected override void OnDestroy()
        {
            if (Current == this) Current = null;
            base.OnDestroy();
        }

        public override bool Sleeps => false;
        public override bool Holdable => false;
        protected override bool WaitsOutStories => true;
        protected override float KnockScale => 0f;
        protected override string HurtSound => "clank";
        public override Rect HitBox => new Rect(pos.x - 0.8f, pos.y - 0.3f, 1.6f, 2.9f);

        /// <summary>A blade rings off it, and that is all a blade does.</summary>
        protected override bool Accepts(HitInfo h)
        {
            if (!rang && s != S.Wait && Story.I) { rang = true; Story.I.BowerRings(); }
            return false;
        }

        // ------------------------------------------------------------------ the cable
        public int Turns => turns.Count;
        Vector2 Fixed => turns.Count > 0 ? bitts[turns[turns.Count - 1].bitt] : hawse;

        /// <summary>How much of it is taken up between the hawse and the last thing it goes round.</summary>
        public float Used
        {
            get
            {
                float d = 0;
                var at = hawse;
                foreach (var t in turns) { d += Vector2.Distance(at, bitts[t.bitt]) + BittR * Mathf.Max(0, t.wound); at = bitts[t.bitt]; }
                return d;
            }
        }
        /// <summary>...and how much it has left to go about on.</summary>
        public float Free => Mathf.Max(0.2f, Cable - Used);
        public bool Taut => Vector2.Distance(pos, Fixed) > Free - 0.08f;

        static float Cross(Vector2 a, Vector2 b) => a.x * b.y - a.y * b.x;

        /// <summary>Is there room for the stone here? (Up on its cable it goes over nothing taller than a coil of rope: it
        /// is never put down, or left, inside a bitt, a wall or her rail.)</summary>
        bool Room(Vector2 q) => !Solids.Overlaps(new Rect(q - half, half * 2), q, this);

        static bool Inside(Vector2 p, Vector2 a, Vector2 b, Vector2 c)
        {
            float d1 = Cross(b - a, p - a), d2 = Cross(c - b, p - b), d3 = Cross(a - c, p - c);
            bool neg = d1 < 0 || d2 < 0 || d3 < 0, pos = d1 > 0 || d2 > 0 || d3 > 0;
            return !(neg && pos);
        }

        /// <summary>The stone has moved: what its cable has swept across since, and whether the last turn is still a turn.</summary>
        void Wrap()
        {
            if (bitts.Length == 0) { was = pos; return; }
            for (int guard = 0; guard < 4; guard++)
            {
                var fix = Fixed;
                int last = turns.Count > 0 ? turns[turns.Count - 1].bitt : -1;
                // the last turn: wound further, or coming off
                if (turns.Count > 0)
                {
                    var t = turns[turns.Count - 1];
                    var a0 = was - fix; var a1 = pos - fix;
                    if (a0.sqrMagnitude > 0.0001f && a1.sqrMagnitude > 0.0001f)
                        t.wound += Vector2.SignedAngle(a0, a1) * Mathf.Deg2Rad * t.sign;
                    if (t.wound < -0.05f)
                    {
                        turns.RemoveAt(turns.Count - 1);
                        Sfx.Play("bower_slip", 0.7f, 0.05f);
                        continue;
                    }
                }
                // a bitt the reach of it has swept across: a new turn
                bool took = false;
                float sweep = Cross(was - fix, pos - fix);
                if (Mathf.Abs(sweep) > 0.00001f)
                    for (int i = 0; i < bitts.Length; i++)
                    {
                        if (i == last) continue;
                        if ((bitts[i] - fix).sqrMagnitude < 0.01f) continue;
                        if (!Inside(bitts[i], fix, was, pos)) continue;
                        turns.Add(new Turn { bitt = i, sign = Mathf.Sign(sweep), wound = 0f });
                        // (what is past the bitt now swings on the bitt)
                        OnTurn(i);
                        took = true;
                        break;
                    }
                if (!took) break;
            }
            // it goes no further from the last thing its cable is round than there is cable
            var f2 = Fixed;
            float free = Free;
            var off = pos - f2;
            if (off.magnitude > free)
                for (float k = free; k > 0.3f; k -= 0.25f)
                {
                    var q = f2 + off.normalized * k;
                    if (Room(q)) { pos = q; break; }
                }
            was = pos;
        }

        void OnTurn(int bitt)
        {
            Sfx.Play("bower_turn", 1f, 0.03f);
            PixelView.I.Shake(2, 0.2f);
            Fx.Dust(bitts[bitt] + new Vector2(-0.3f, 0), 4); Fx.Dust(bitts[bitt] + new Vector2(0.3f, 0), 4);
            Fx.Sparks(bitts[bitt] + new Vector2(0, 0.7f), new Color(1f, 0.8f, 0.45f), 5);
            Noise.Make(bitts[bitt], 10f);
            if (turns.Count > most)
            {
                most = turns.Count;
                if (Story.I) Story.I.BowerTurn(most);
            }
        }

        void DrawCable()
        {
            if (!rope) return;
            rope.Begin();
            var at = hawse + new Vector2(0, 0.35f);
            foreach (var t in turns)
            {
                var b = bitts[t.bitt] + new Vector2(0, 0.55f);
                rope.Span(at, b);
                at = b;
            }
            rope.Span(at, pos + new Vector2(0, Eye + eyeLift + hover));
            rope.End();
        }

        // ------------------------------------------------------------------ what it does
        protected override void Think(float dt, Player p)
        {
            sinceSwing += dt;
            float toHim = Vector2.Distance(p.pos, pos);
            bool sameWorld = Dream.I.IsDreamAt(p.pos) == Dream.I.IsDreamAt(pos);
            switch (s)
            {
                case S.Wait:
                    anim.Play("idle", Facing.Down);
                    eyeLift = 0;
                    if (toHim < 6.5f && sameWorld && Story.I && !Story.I.Running) Story.I.BowerWakes(this);
                    break;

                case S.Haul:
                {
                    anim.Play("haul", Facing.Down);
                    eyeLift = 0;
                    var d = p.pos - pos;
                    float pace = speed + 0.4f * Mathf.Min(3, turns.Count);
                    if (toHim > 1.2f) Move(d.normalized * pace, dt);
                    if (anim.Frame % 2 == 0 && (int)(stateClock * 5f) != (int)((stateClock - dt) * 5f))
                    {
                        Sfx.Play("bower_step", 0.55f, 0.1f);
                        Fx.Dust(pos + new Vector2(Random.Range(-0.5f, 0.5f), 0), 2);
                        PixelView.I.Shake(1, 0.06f);
                    }
                    Wrap();
                    if (Made()) break;
                    if (toHim < 2.3f && stateClock > 0.7f) { s = S.Rise; stateClock = 0; slamAt = p.pos; anim.Play("rise", Facing.Down, true); Sfx.Play("bower_rise", 0.8f, 0.04f); }
                    else if (Taut && Vector2.Distance(p.pos, Fixed) > Free + 0.6f && stateClock > 0.5f) { s = S.Strain; stateClock = 0; }
                    break;
                }
                case S.Rise:
                    // up on its cable, over where he is; it follows him until it has made up its mind
                    hover = Mathf.Lerp(0f, 1.0f, Mathf.Clamp01(stateClock / 0.42f));
                    if (stateClock < 0.34f) slamAt = Vector2.MoveTowards(slamAt, p.pos, 7f * dt);
                    var up = Vector2.MoveTowards(pos, Reach(slamAt + new Vector2(0, 0.5f)), 5.5f * dt);
                    if (Room(up)) pos = up;
                    Wrap();
                    if (stateClock > 0.62f) { s = S.Slam; stateClock = 0; anim.Play("slam", Facing.Down, true); }
                    break;

                case S.Slam:
                    hover = Mathf.Lerp(1.0f, 0f, Mathf.Clamp01(stateClock / 0.14f));
                    if (stateClock >= 0.14f)
                    {
                        hover = 0;
                        // flukes first, a body's length in front of where it stood
                        var hit = pos + new Vector2(0, -0.9f);
                        Sfx.Play("bower_slam", 1f, 0.03f);
                        PixelView.I.Shake(4, 0.28f);
                        Noise.Make(pos, 12f);
                        for (int i = 0; i < 5; i++) Fx.Dust(hit + new Vector2(Random.Range(-1.1f, 1.1f), Random.Range(-0.5f, 0.5f)), 4);
                        for (int i = 0; i < 6; i++)
                            Fx.Spawn(hit + new Vector2(Random.Range(-0.8f, 0.8f), 0.2f), new Vector2(Random.Range(-3f, 3f), Random.Range(0.5f, 2f)), 0.3f, Random.Range(2f, 5f), Random.Range(0.4f, 0.8f),
                                new Color(0.62f, 0.44f, 0.28f), new Color(0.2f, 0.13f, 0.1f), 18f, 1);
                        if (sameWorld && Mathf.Abs(p.pos.x - hit.x) < 1.25f && Mathf.Abs(p.pos.y - hit.y) < 1.05f)
                            p.Hurt(new HitInfo { damage = 2, from = pos, knockback = 9f, kind = HitKind.Slash, source = gameObject });
                        s = S.Down; stateClock = 0;
                    }
                    break;

                case S.Down:
                    // its flukes are in her deck, and it has to work them out again
                    eyeLift = -0.4f;
                    if (stateClock > 1.15f - 0.12f * Mathf.Min(3, turns.Count)) { s = S.Haul; stateClock = 0; anim.Play("haul", Facing.Down, true); }
                    break;

                case S.Strain:
                    anim.Play("strain", Facing.Down);
                    eyeLift = 0.1f;
                    if ((int)(stateClock * 6f) != (int)((stateClock - dt) * 6f)) { Sfx.Play("bower_creak", 0.5f, 0.15f); PixelView.I.Shake(1, 0.05f); }
                    if (stateClock > 0.75f)
                    {
                        if (sinceSwing > 2.2f) StartSwing(p);
                        else { s = S.Haul; stateClock = 0; }
                    }
                    break;

                case S.Swing:
                {
                    anim.Play("swing", Facing.Down);
                    swingClock += dt;
                    float k = Mathf.Clamp01(swingClock / 0.85f);
                    float e = k * k * (3 - 2 * k);
                    float ang = Mathf.Lerp(swingFrom, swingTo, e);
                    hover = Mathf.Sin(k * Mathf.PI) * 0.5f;
                    var want = swingAbout + new Vector2(Mathf.Cos(ang), Mathf.Sin(ang)) * swingR;
                    // (through the air, but not through her bitts or her sides: whatever it meets, it stops on)
                    bool met = !Room(want);
                    if (!met) pos = want;
                    Wrap();
                    if (sameWorld && hover < 0.75f && Mathf.Abs(p.pos.x - pos.x) < 1.0f && Mathf.Abs(p.pos.y - pos.y) < 0.8f)
                        p.Hurt(new HitInfo { damage = 1, from = pos, knockback = 9f, kind = HitKind.Slash, source = gameObject });
                    if (Made()) break;
                    // a turn taken in the middle of a swing: what it was swinging on is not what it is swinging on now
                    if (k >= 1f || met || Fixed != swingAbout) { hover = 0; sinceSwing = 0; s = S.Down; stateClock = 0.5f; PixelView.I.Shake(met ? 3 : 2, 0.15f); Sfx.Play(met ? "bower_slam" : "bower_step", 0.8f, 0.05f); Fx.Dust(pos, 4); }
                    break;
                }
                case S.Fast:
                    anim.Play("fast", Facing.Down);
                    eyeLift = -0.9f;
                    hover = 0;
                    break;
            }
            DrawCable();
        }

        void LateUpdate()
        {
            if (Story.I && Story.I.Running) DrawCable();
        }

        /// <summary>The nearest it can get to a place, on the cable it has.</summary>
        Vector2 Reach(Vector2 to)
        {
            var f = Fixed;
            var off = to - f;
            float free = Free - 0.05f;
            return off.magnitude > free ? f + off.normalized * free : to;
        }

        /// <summary>It swings on its cable, round whatever the cable is fast to, the short way to where he is.</summary>
        void StartSwing(Player p)
        {
            swingAbout = Fixed;
            var a = pos - swingAbout; var b = p.pos - swingAbout;
            swingR = Mathf.Min(Free - 0.05f, Mathf.Max(1.2f, a.magnitude));
            swingFrom = Mathf.Atan2(a.y, a.x);
            float turn = Vector2.SignedAngle(a, b) * Mathf.Deg2Rad;
            // past him, as far again as it had to come and no more than most of the way round
            turn = Mathf.Sign(turn == 0 ? 1 : turn) * Mathf.Min(Mathf.Abs(turn) + 0.9f, 4.2f);
            swingTo = swingFrom + turn;
            swingClock = 0;
            s = S.Swing; stateClock = 0;
            Sfx.Play("bower_swing", 0.9f, 0.04f);
        }

        /// <summary>No cable left to go about on: it is made fast.</summary>
        bool Made()
        {
            if (turns.Count < 2 || Free > Short) return false;
            s = S.Fast; stateClock = 0; hover = 0;
            touchDamage = 0;
            anim.Play("fast", Facing.Down, true);
            if (Story.I) Story.I.BowerFast(this);
            return true;
        }

        /// <summary>The turns it has, as a number that can be written down: a digit for each, the bitt it is round.</summary>
        public int Code
        {
            get
            {
                int c = 0;
                foreach (var t in turns) c = c * 10 + (t.bitt + 1);
                return c;
            }
        }

        /// <summary>Made fast, some night before this one: where it was left, on the turns it was left with.</summary>
        public static Bower Lying(Vector2 at, int code)
        {
            var b = Spawn(at);
            b.markerId = "pr_bower";
            b.s = S.Fast;
            var digits = code.ToString();
            foreach (char ch in digits)
            {
                int i = ch - '1';
                if (i >= 0 && i < b.bitts.Length) b.turns.Add(new Turn { bitt = i, sign = 1f, wound = 0f });
            }
            b.most = b.turns.Count;
            b.was = b.pos;
            b.anim.Play("fast", Facing.Down, true);
            b.DrawCable();
            return b;
        }

        /// <summary>The story has done with waking it: it comes on.</summary>
        public void Begin() { if (s == S.Wait) { s = S.Haul; stateClock = 0; } }

        /// <summary>For tests: where its bitts are, and its hawse.</summary>
        public Vector2 Bitt(int i) => bitts.Length > 0 ? bitts[Mathf.Clamp(i, 0, bitts.Length - 1)] : pos;
        public Vector2 Hawse => hawse;
    }
}
