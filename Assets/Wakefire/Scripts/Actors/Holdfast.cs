// Holdfasts. A ship of the Prompt's size carries a dozen anchors, and loses most of them: a stone
// the size of a loaf with one hole for the cable and two stakes of olive wood through its foot.
// When a cable parts, the stone is not told. It lies where it fell, among the sacks or on the
// bottom of the hold, with a fathom of rope still through its eye, and goes on doing the one
// thing it knows: whatever moves, it takes hold of, and holds.
//
// It does not see. It feels the deck. A man who goes by slowly is weather; a man who runs, a great
// jar rolling, another Holdfast in the air, is a thing getting away. It gets up on its two teeth,
// throws itself at where that thing is going, and bites.
//
//   On Azar      he can still walk, at less than half his pace, dragging it. Each one that has him
//                takes its share. A blade knocks it off him (it is on its back for a moment, and
//                two blows break it). A roll at the right moment and it bites the deck instead.
//   On a jar     the jar stops, for as long as the Holdfast is on it. This is the only thing in
//                the ship that can be said to be doing its job.
//   On another   they have each other, and neither will be the first to let go. They can be
//                left to it.
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public class Holdfast : Enemy
    {
        public enum S { Lie, Wake, Fly, Hold, Tangle, Spent }
        public S s;
        /// <summary>How far off it feels something moving, how fast that has to be going (tiles a second), how
        /// much rope it keeps between itself and what it has, and how far it can throw itself.</summary>
        public const float Sense = 2.7f, Brisk = 2.0f, Line = 1.25f, Throw = 3.3f;
        const float FlyTime = 0.34f, Bite = 0.62f, Apart = 1.0f;

        Object on;                      // what it has hold of: Azar, a jar, another of its own kind
        Object after;                   // what it is throwing itself at
        Vector2 from, to, grip;
        float cool, scrape;
        Rope rope;
        static int serials;
        readonly int serial = ++serials;

        public static Holdfast Spawn(Vector2 at, WorldLayer layer = WorldLayer.Both)
        {
            SpriteAnim.Timing["holdfast:idle"] = (2f, true);
            SpriteAnim.Timing["holdfast:wake"] = (11f, false);
            SpriteAnim.Timing["holdfast:fly"] = (18f, true);
            SpriteAnim.Timing["holdfast:bite"] = (5f, true);
            SpriteAnim.Timing["holdfast:hurt"] = (2f, true);
            return Make<Holdfast>("holdfast", "idle", at, layer, 2);
        }

        protected override void Init()
        {
            speed = 0; half = new Vector2(0.28f, 0.14f); touchDamage = 0; roams = false;
            rope = Rope.Make(transform, WorldLayer.Both);
            rope.a = new Color(0.72f, 0.60f, 0.38f); rope.b = new Color(0.50f, 0.39f, 0.24f);
            cool = Random.Range(0.2f, 0.6f);
        }

        protected override string HurtSound => "clank";
        protected override Color BurstColor => new Color(0.55f, 0.55f, 0.58f);
        protected override int OrderBias => s == S.Lie || s == S.Spent ? -3 : 0;
        public override bool Holdable => s != S.Fly;
        public bool InAir => s == S.Fly;
        public Vector2 Landing => to;

        /// <summary>How many of them have hold of him.</summary>
        public static int On(Player p)
        {
            int n = 0;
            foreach (var e in All) if (e is Holdfast h && h.s == S.Hold && h.on == p && p) n++;
            return n;
        }

        /// <summary>What is left of his stride with that many on him.</summary>
        public static float Drag(int n) => Mathf.Pow(0.45f, n);

        protected override void Think(float dt, Player p)
        {
            if (cool > 0) cool -= dt;
            switch (s)
            {
                case S.Lie:
                {
                    anim.Play("idle", Facing.Down);
                    var m = Mover(p, dt);
                    if (m != null && cool <= 0 && !Pinned)
                    {
                        after = m;
                        s = S.Wake; stateClock = 0;
                        anim.Play("wake", Facing.Down, true);
                        Sfx.Play("holdfast_wake", 0.6f, 0.1f);
                    }
                    break;
                }
                case S.Wake:
                    if (stateClock < 0.3f) break;
                    if (!after) { s = S.Lie; cool = 0.5f; break; }
                    from = pos;
                    to = Aim(p);
                    s = S.Fly; stateClock = 0; flying = true;
                    anim.Play("fly", Facing.Down, true);
                    Sfx.Play("holdfast_fly", 0.7f, 0.1f);
                    break;

                case S.Fly:
                {
                    float k = Mathf.Clamp01(stateClock / FlyTime);
                    pos = Vector2.Lerp(from, to, k);
                    hover = Mathf.Sin(k * Mathf.PI) * 0.9f;
                    if (k >= 1f) Land(p);
                    break;
                }
                case S.Hold:
                    anim.Play("bite", Facing.Down);
                    if (on is Player pl) HoldHim(pl, dt);
                    else if (on is LooseJar jar && jar) pos = jar.pos + grip;
                    else LetGo(false);
                    break;

                case S.Tangle:
                    anim.Play("bite", Facing.Down);
                    if (!on) { s = S.Lie; cool = 1f; }
                    break;

                case S.Spent:
                    anim.Play("hurt", Facing.Down);
                    if (stateClock > 1.1f) { s = S.Lie; cool = 0.7f; }
                    break;
            }
            Cable();
        }

        void LateUpdate()
        {
            // (a story is speaking, or he is down: the rope still runs to whatever it has)
            if (rope && (Story.I && Story.I.Running)) Cable();
        }

        void Cable()
        {
            if (!rope) return;
            Vector2? end = null;
            if (s == S.Hold && on is Player pl && pl) end = pl.pos + new Vector2(0, 0.18f);
            else if (s == S.Hold && on is LooseJar jar && jar) end = jar.pos + new Vector2(0, 0.5f);
            else if (s == S.Tangle && on is Holdfast other && other && serial < other.serial) end = other.pos + new Vector2(0, 0.3f);
            if (end == null) { rope.Hide(); return; }
            rope.Begin();
            rope.Span(pos + new Vector2(0, 0.3f), end.Value);
            rope.End();
        }

        /// <summary>The nearest thing that is getting away.</summary>
        Object Mover(Player p, float dt)
        {
            float best = Sense;
            Object who = null;
            if (p)
            {
                // (his own last step, over his own frame: where he was a frame ago, set against our frame, would make a man
                // walking past on a picture that runs unevenly, as a phone's does, look like a man running every other frame)
                float sp = p.Moved.magnitude;
                if (sp > Brisk && sp < 30f && CanSee(p, Sense) && !p.Hidden) { best = Vector2.Distance(p.pos, pos); who = p; }
            }
            foreach (var e in All)
            {
                if (!e || e == this || !e.Present) continue;
                float d = Vector2.Distance(e.pos, pos);
                if (d >= best) continue;
                if (e is LooseJar j && j.Rolling) { best = d; who = j; }
                else if (e is Holdfast h && h.InAir) { best = d; who = h; }
            }
            return who;
        }

        /// <summary>Where the thing it is after will be by the time it gets there; no further than it can throw itself, and
        /// nowhere it could not lie.</summary>
        Vector2 Aim(Player p)
        {
            Vector2 at = pos;
            if (after is Player pl) at = pl.pos + pl.Velocity * FlyTime;            // (where he will be when it comes down: a man running is caught, one who turns is not)
            else if (after is LooseJar j) at = j.pos + new Vector2(j.Velocity * 0.3f, -0.2f);
            else if (after is Holdfast h)
            {
                // (beside it, not on top of it: two that have each other are seen to be two, with their rope between them)
                var toIt = h.Landing - pos;
                at = toIt.magnitude > Apart ? h.Landing - toIt.normalized * Apart : pos;
            }
            var d = at - pos;
            if (d.magnitude > Throw) d = d.normalized * Throw;
            for (float k = 1f; k > 0.05f; k -= 0.1f)
            {
                var q = pos + d * k;
                if (!Solids.Overlaps(new Rect(q - half, half * 2), q, this) && !Solids.PitAt(q)) return q;   // (never into a wall, never onto water that is there)
            }
            return pos;
        }

        void Land(Player p)
        {
            hover = 0; flying = false;
            Fx.Dust(pos, 3);
            Sfx.Play("holdfast_land", 0.7f, 0.1f);
            if (after is Player pl && pl && Vector2.Distance(pl.pos, pos) < Bite && CanSee(pl, 3f) &&
                pl.health.invulnerable <= 0 && pl.state != Player.State.Roll && pl.state != Player.State.Cutscene && pl.state != Player.State.Dead)
            {
                on = pl; s = S.Hold; stateClock = 0;
                Sfx.Play("holdfast_bite", 0.9f, 0.05f);
                PixelView.I.Shake(1, 0.1f);
                if (Story.I) Story.I.HoldfastHasHim();
            }
            else if (after is LooseJar jar && jar && Mathf.Abs(jar.pos.x - pos.x) < 0.9f && Mathf.Abs(jar.pos.y - pos.y) < 1.0f)
            {
                on = jar; s = S.Hold; stateClock = 0;
                grip = pos - jar.pos;
                jar.Snag(this);
                Sfx.Play("holdfast_bite", 0.9f, 0.05f);
            }
            else if (after is Holdfast other && other && other != this && other.s != S.Tangle && other.s != S.Hold && Vector2.Distance(other.pos, pos) < Apart + 0.4f)
            {
                on = other; s = S.Tangle; stateClock = 0;
                other.on = this; other.s = S.Tangle; other.stateClock = 0; other.hover = 0; other.flying = false;
                Sfx.Play("holdfast_bite", 0.9f, 0.05f);
                if (Story.I) Story.I.HoldfastsHaveEachOther();
            }
            else { s = S.Lie; cool = 1.1f; }
            after = null;
        }

        void HoldHim(Player pl, float dt)
        {
            if (!pl || pl.state == Player.State.Dead || Dream.I.IsDreamAt(pl.pos) != Dream.I.IsDreamAt(pos)) { LetGo(false); return; }
            float d = Vector2.Distance(pl.pos, pos);
            if (d > 30f) { LetGo(false); return; }                 // (he has gone by some way that is not walking)
            if (d <= Line) return;
            // it comes with him, on its face, complaining
            var want = pl.pos + (pos - pl.pos).normalized * Line;
            var before = pos;
            pos = Pinned ? pos : Solids.Move(pos, want - pos, half, this);
            if ((pos - before).sqrMagnitude > 0.00002f)
            {
                scrape -= dt;
                if (scrape <= 0) { scrape = 0.22f; Fx.Dust(pos, 1); Sfx.Play("holdfast_drag", 0.35f, 0.15f); }
            }
            // caught on something it cannot come round: the rope pulls out of his greave
            if (!Pinned && Vector2.Distance(pl.pos, pos) > Line + 0.9f) LetGo(true);
        }

        /// <summary>It has lost what it had (and whatever that was is free of it).</summary>
        void LetGo(bool onItsBack)
        {
            if (on is LooseJar jar && jar) jar.Unsnag(this);
            if (on is Holdfast other && other && other.on == this) { other.on = null; other.s = S.Spent; other.stateClock = 0; }
            on = null;
            s = onItsBack ? S.Spent : S.Lie;
            stateClock = 0;
            cool = 1.2f;
            if (rope) rope.Hide();
        }

        protected override void OnHurt(HitInfo h)
        {
            hover = 0; flying = false;
            LetGo(true);
        }

        protected override void Die()
        {
            LetGo(true);
            base.Die();
        }
    }

    public partial class Player
    {
        /// <summary>The way he is going, a tile a second or so of it (zero if he is standing).</summary>
        public Vector2 Heading => vel.sqrMagnitude > 0.5f ? vel.normalized : Vector2.zero;

        /// <summary>How fast he is going, and which way (tiles a second).</summary>
        public Vector2 Velocity => vel;
    }
}
