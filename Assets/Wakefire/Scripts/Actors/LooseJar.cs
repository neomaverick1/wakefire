// The great jars. The Prompt carried barley in jars as tall as a boy, racked along the fore hold
// and lashed. Three of them got out of the rack when she struck, and have been going from one
// side of the hold to the other ever since, with the lift of her on the stones: across, a knock
// against her frames that can be heard from the mole, a pause, and back.
//
// A blade does nothing to a jar that size but ring. It is stopped by being held: a Holdfast that
// throws itself at one bites it and holds it, and the Sleeper's Anchor, landed on one, does the
// same. Stopped, it is something to walk round. Only in the waking world: in the mate's dream
// every jar is in the rack.
using UnityEngine;

namespace Wakefire
{
    public class LooseJar : Enemy
    {
        Vector2 a, b;                   // the two ends of its run
        int dir = 1;
        float v, pause;
        Holdfast snag;
        Solid block;

        public static LooseJar Spawn(Vector2 at)
        {
            SpriteAnim.Timing["loosejar:roll"] = (8f, true);
            SpriteAnim.Timing["loosejar:still"] = (1.2f, true);
            return Make<LooseJar>("loosejar", "still", at, WorldLayer.Waking, 99);
        }

        protected override void Init()
        {
            speed = 2.7f; half = new Vector2(0.46f, 0.6f); touchDamage = 0; roams = false; flying = true;       // (it goes where its run takes it)
            a = pos + new Vector2(-4f, 0); b = pos + new Vector2(4f, 0);
            block = Solids.Add(new Rect(pos - half, half * 2), WorldLayer.Waking, this);
            block.enabled = false;
        }

        protected override void OnDestroy()
        {
            if (block != null) Solids.Remove(block);
            base.OnDestroy();
        }

        /// <summary>"beat:x0,x1": the two ends of its run, in the map's own pixels, along the line it starts on.</summary>
        public void SetBeat(string text)
        {
            if (string.IsNullOrEmpty(text)) return;
            int i = text.IndexOf("beat:");
            if (i < 0) return;
            var xs = text.Substring(i + 5).Split(' ')[0].Split(',');
            var inv = System.Globalization.CultureInfo.InvariantCulture;
            if (xs.Length == 2 && float.TryParse(xs[0], System.Globalization.NumberStyles.Float, inv, out float x0) &&
                float.TryParse(xs[1], System.Globalization.NumberStyles.Float, inv, out float x1))
            {
                a = new Vector2(x0 / 16f + half.x, pos.y);
                b = new Vector2(x1 / 16f - half.x, pos.y);
                // (they did not all get loose on the same roll of her)
                dir = ((Mathf.RoundToInt(pos.y * 16f) / 8) & 1) == 0 ? 1 : -1;
            }
        }

        public override bool Sleeps => false;
        public override bool Holdable => true;
        protected override bool WaitsOutStories => true;
        protected override float KnockScale => 0f;
        protected override bool Accepts(HitInfo h) => false;
        public override Rect HitBox => new Rect(pos.x - 0.5f, pos.y - 0.65f, 1.0f, 1.9f);
        public bool Stopped => Pinned || snag;
        public bool Rolling => !Stopped && Mathf.Abs(v) > 0.6f;
        /// <summary>How fast it is going along its run, eastward (tiles a second).</summary>
        public float Velocity => v * dir;

        public void Snag(Holdfast h) { snag = h; }
        public void Unsnag(Holdfast h) { if (snag == h) snag = null; }

        protected override void Think(float dt, Player p)
        {
            hover = 0;
            if (Stopped)
            {
                if (v > 0.3f) { Sfx.Play("jar_stop", 0.8f, 0.05f); Fx.Dust(pos, 3); }
                v = 0;
                anim.Play("still", Facing.Down);
                block.enabled = true;
                block.r = new Rect(pos - half, half * 2);
                if (Story.I) Story.I.JarsTally();
                return;
            }
            block.enabled = false;
            if (pause > 0)
            {
                pause -= dt;
                anim.Play("still", Facing.Down);
                return;
            }
            v = Mathf.MoveTowards(v, speed, 3.2f * dt);
            var end = dir > 0 ? b : a;
            pos = Vector2.MoveTowards(pos, end, v * dt);
            anim.Play("roll", dir > 0 ? Facing.Right : Facing.Left);
            anim.fps = 2.77f * v;
            if ((int)(stateClock * 3f) != (int)((stateClock - dt) * 3f) && CanSee(p, 9f)) Sfx.Play("jar_roll", 0.35f, 0.12f);
            if (Vector2.Distance(pos, end) < 0.03f)
            {
                // her frames: the knock that can be heard from the mole
                Sfx.Play("jar_knock", CanSee(p, 12f) ? 0.9f : 0.3f, 0.05f);
                if (CanSee(p, 8f)) PixelView.I.Shake(1, 0.1f);
                Fx.Dust(pos + new Vector2(dir * 0.5f, 0), 3);
                Noise.Make(pos, 8f);
                dir = -dir; v = 0; pause = 0.55f;
            }
            // whoever is in the way of it
            if (p && Present && !Dream.I.IsDreamAt(p.pos) && Mathf.Abs(p.pos.x - pos.x) < half.x + 0.3f && Mathf.Abs(p.pos.y - pos.y) < half.y + 0.12f && v > 0.8f)
                p.Hurt(new HitInfo { damage = 1, from = pos - new Vector2(dir * 0.6f, 0), knockback = 8f, kind = HitKind.Slash, source = gameObject });
        }
    }
}
