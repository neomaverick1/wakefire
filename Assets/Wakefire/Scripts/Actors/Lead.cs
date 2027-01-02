// The Lead. Ziru the pilot has sounded Ashkel harbour for forty years: a lead the size of a jar on a marked
// line, over the side, "by the mark, two". For forty nights he has gone on doing it in his sleep, and in the dream
// the harbour has no water in it, so the lead comes all the way down. It comes down wherever he is thinking of, and
// what a pilot thinks about is whatever is moving on his bottom.
//
// Its shadow comes first: small, on the sand, at a man's feet, and growing. Then the lead. It lies where it fell
// for as long as it takes to read a line, and is hauled up to be cast again. While it lies there its line is
// taut, and a taut line can be cut: two strokes, and the lead stays on the bottom for good. Somewhere overhead a
// pilot says, in his sleep, a word all pilots know.
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public class Lead : Enemy
    {
        public enum S { Wait, Aim, Fall, Down, Haul, Lost }
        public S s { get; private set; }
        /// <summary>How high it hangs between casts (out of the picture), and how far from where it was put it will cast.</summary>
        const float Top = 10f, Range = 7.5f;
        const float AimFor = 0.85f, FallFor = 0.2f, LieFor = 1.5f, HaulFor = 0.7f;
        float cool;
        Vector2 mark;
        SpriteRenderer line;
        readonly List<SpriteRenderer> shades = new List<SpriteRenderer>();
        /// <summary>How hard it has just come down (1 at the blow, dying away): the model rocks on its foot.</summary>
        public float Jolt { get; private set; }

        public static Lead Spawn(Vector2 at) => Make<Lead>("moth", "idle", at, WorldLayer.Dream, 2, "lead");

        static Sprite dot;
        static Sprite Dot()
        {
            if (dot) return dot;
            var t = new Texture2D(1, 1) { filterMode = FilterMode.Point };
            t.SetPixel(0, 0, Color.white);
            t.Apply();
            return dot = Sprite.Create(t, new Rect(0, 0, 1, 1), new Vector2(0.5f, 0f), 16f);
        }

        SpriteRenderer Strip(Transform parent, Vector2 at, Vector2 size, Color c)
        {
            var go = new GameObject("line");
            go.transform.SetParent(parent, false);
            go.transform.localPosition = at;
            go.transform.localScale = new Vector3(size.x, size.y, 1);
            var sr = go.AddComponent<SpriteRenderer>();
            sr.sprite = Dot();
            sr.sharedMaterial = Npc.Mat(layer);
            sr.color = c;
            return sr;
        }

        protected override void Init()
        {
            speed = 0; half = new Vector2(0.28f, 0.16f); touchDamage = 0; flying = true; roams = true;
            hover = Top;
            if (shadow) { Destroy(shadow.gameObject); shadow = null; }
            // its shadow, as it comes: five sizes of it
            foreach (int w in new[] { 6, 10, 14, 18, 22 })
            {
                var sh = Npc.MakeShadow(transform, layer, w);
                sh.enabled = false;
                shades.Add(sh);
            }
            // the line: a pixel wide, straight up out of the picture, with the marks a pilot reads it by
            line = Strip(transform, Vector2.zero, new Vector2(1, 16 * 14), new Color(0.74f, 0.62f, 0.40f));
            Strip(line.transform, new Vector2(0, 1.3f / 14f), new Vector2(3, 2f / (16 * 14)), new Color(0.93f, 0.92f, 0.88f));     // two fathoms: white rag
            Strip(line.transform, new Vector2(0, 2.5f / 14f), new Vector2(3, 2f / (16 * 14)), new Color(0.80f, 0.20f, 0.16f));     // three: red
            Strip(line.transform, new Vector2(0, 3.7f / 14f), new Vector2(3, 3f / (16 * 14)), new Color(0.40f, 0.26f, 0.16f));     // five: leather
            cool = Random.Range(0.8f, 1.8f);
        }

        public override bool Sleeps => false;
        protected override bool WaitsOutStories => true;
        protected override float KnockScale => 0f;
        protected override string HurtSound => "lead_cut";
        protected override Color BurstColor => new Color(0.74f, 0.62f, 0.40f);
        public override Rect HitBox => new Rect(pos.x - 0.5f, pos.y - 0.3f, 1.0f, 1.5f);
        protected override int OrderBias => s == S.Fall || s == S.Haul || s == S.Wait || s == S.Aim ? 600 : 0;      // in the air it is over everything

        /// <summary>Only on the bottom, with its line taut, is there anything a blade can find.</summary>
        protected override bool Untouchable(HitInfo h) => s != S.Down;

        void Shade(float k)
        {
            int show = k <= 0 ? -1 : Mathf.Clamp(Mathf.FloorToInt(k * shades.Count), 0, shades.Count - 1);
            for (int i = 0; i < shades.Count; i++) if (shades[i]) { shades[i].enabled = i == show; shades[i].sortingOrder = Map.Order(pos.y) - 1; }
        }

        /// <summary>Is there anybody on the bottom to sound for: asleep, on the bed of a sea, within reach of where it hangs?</summary>
        bool Sees(Player p) => p && Dream.I.IsDreamAt(p.pos) && Dream.I.IsDreamAt(home) && Player.OverPit(p.pos)
                               && Vector2.Distance(p.pos, home) < Range && p.state != Player.State.Dead && !p.Hidden;

        protected override void Think(float dt, Player p)
        {
            if (Jolt > 0) Jolt = Mathf.Max(0, Jolt - dt * 2.2f);
            switch (s)
            {
                case S.Wait:
                    hover = Top; Shade(0);
                    if ((cool -= dt) > 0 || !Sees(p)) break;
                    s = S.Aim; stateClock = 0; mark = p.pos; pos = mark;
                    Sfx.Play("lead_coming", 0.8f, 0.04f);
                    if (Story.I && !Story.I.Running) Story.I.LeadComing(this);
                    break;

                case S.Aim:
                {
                    // for the first of it he is still being thought about; then the hand has let go
                    if (stateClock < AimFor * 0.55f && Sees(p)) mark = Vector2.MoveTowards(mark, p.pos, 7.5f * dt);
                    pos = mark; hover = Top;
                    Shade(Mathf.Lerp(0.08f, 0.7f, stateClock / AimFor));
                    if (stateClock >= AimFor) { s = S.Fall; stateClock = 0; }
                    break;
                }

                case S.Fall:
                {
                    float k = Mathf.Clamp01(stateClock / FallFor);
                    hover = Top * (1f - k * k);
                    Shade(Mathf.Lerp(0.7f, 1f, k));
                    if (k < 1f) break;
                    hover = 0; Jolt = 1f;
                    s = S.Down; stateClock = 0;
                    Sfx.Play("lead_land", 1f, 0.03f);
                    Noise.Make(pos, 12f);
                    PixelView.I.Shake(2, 0.22f);
                    Fx.Dust(pos, 14);
                    for (int i = 0; i < 10; i++)
                        Fx.Spawn(pos + new Vector2(0, 0.1f), new Vector2(Random.Range(-3.4f, 3.4f), Random.Range(0.6f, 2.6f)), Random.Range(0.1f, 0.4f), Random.Range(3f, 7f), Random.Range(0.35f, 0.7f),
                            new Color(0.80f, 0.76f, 0.62f), new Color(0.46f, 0.44f, 0.40f), 14f, 1);
                    // (it sends him off to one side of it, so that what hit him is there to be seen, with its line going up)
                    if (p && p.state != Player.State.Roll && Vector2.Distance(p.pos, pos) < 0.85f && Dream.I.IsDreamAt(p.pos))
                        p.Hurt(new HitInfo { damage = 1, from = pos + new Vector2(p.pos.x >= pos.x ? -0.6f : 0.6f, 0.2f), knockback = 7f, kind = HitKind.Crush, source = gameObject });
                    break;
                }

                case S.Down:
                    hover = 0; Shade(1f);
                    if (stateClock >= LieFor) { s = S.Haul; stateClock = 0; Sfx.Play("lead_haul", 0.8f, 0.05f); }
                    break;

                case S.Haul:
                {
                    float k = Mathf.Clamp01(stateClock / HaulFor);
                    hover = Top * k * k;
                    Shade(Mathf.Lerp(1f, 0.05f, k));
                    if (k >= 1f) { s = S.Wait; cool = Random.Range(1.0f, 1.9f); Shade(0); }
                    break;
                }

                case S.Lost:
                    hover = 0; Shade(1f);
                    break;
            }
            // the line: from the eye of the lead straight up out of the picture; gone when it has been cut
            if (line)
            {
                line.enabled = s != S.Lost && s != S.Wait && s != S.Aim;
                foreach (var m in line.GetComponentsInChildren<SpriteRenderer>()) { m.enabled = line.enabled; m.sortingOrder = Map.Order(pos.y) + 601; }
                line.transform.localPosition = new Vector3(0, Mathf.Round((hover + 0.74f) * 16f) / 16f, 0);
            }
        }

        protected override void OnHurt(HitInfo h)
        {
            Jolt = 0.6f;
            Fx.Sparks(pos + new Vector2(0, 1.1f), new Color(0.86f, 0.74f, 0.50f), 5);
        }

        /// <summary>The line parts. The lead is nobody's any more: it stays where it lies, and it is only a lump of lead.</summary>
        protected override void Die()
        {
            s = S.Lost; hover = 0; Jolt = 1f;
            Sfx.Play("lead_part", 1f, 0.03f);
            for (int i = 0; i < 12; i++)
                Fx.Spawn(pos + new Vector2(0, 0.9f + i * 0.5f), new Vector2(Random.Range(-1.2f, 1.2f), Random.Range(5f, 11f)), 0f, 0f, Random.Range(0.25f, 0.5f),
                    new Color(0.80f, 0.68f, 0.44f), new Color(0.40f, 0.30f, 0.18f), 0f, 1);
            if (line) { foreach (var m in line.GetComponentsInChildren<SpriteRenderer>()) m.enabled = false; }
            Pickup.Chance(pos + new Vector2(0.6f, -0.2f), 0.7f, 0.3f);
            if (spawnId != null) Story.Set("dead_" + spawnId);
            if (Story.I) Story.I.LeadLost(this);
            // (it is still there to walk round, and to look at; it is not anything's enemy)
            All.Remove(this);
            health.invulnerable = 1e9f;
        }
    }

    // ------------------------------------------------------------------------------- the model
    /// <summary>A sounding lead: seven pounds of it the size of a wine jar's neck, flared at the foot, a hollow in the
    /// base for the tallow that brings up a sample of the bottom, an iron eye for the line. Metres; y up.</summary>
    public class LeadProp : IPoser
    {
        Transform body;
        Lead who;
        bool looked;
        float time;

        public static LeadProp Make(ModelActor a)
        {
            var c = new LeadProp();
            var go = new GameObject("lead");
            go.transform.SetParent(a.rig, false);
            c.body = go.transform;
            a.bones[c.body.name] = c.body;
            var kit = new Kit(a, a.rig, new[] { c.body });
            kit.On("lead");
            Color lead = new Color(0.44f, 0.46f, 0.53f), worn = new Color(0.63f, 0.65f, 0.70f), dark = new Color(0.25f, 0.26f, 0.32f), iron = new Color(0.17f, 0.16f, 0.19f);
            Color hemp = new Color(0.74f, 0.62f, 0.40f), tallow = new Color(0.90f, 0.86f, 0.70f);
            // the weight: flared foot, long shoulder, a neck
            kit.Paint(lead, 0.35f).Turned(Vector3.zero, new[] { (0.02f, 0.0f), (0.20f, 0.0f), (0.23f, 0.05f), (0.21f, 0.16f), (0.17f, 0.40f), (0.12f, 0.58f), (0.075f, 0.68f), (0.06f, 0.74f), (0.0f, 0.75f) }, 10);
            // where forty years of hands and gunwales have polished it; and the founder's ring, cast in
            kit.Paint(worn, 0.5f).Turned(Vector3.zero, new[] { (0.212f, 0.20f), (0.222f, 0.21f), (0.215f, 0.27f), (0.205f, 0.28f) }, 10);
            kit.Paint(dark, 0.2f).Turned(Vector3.zero, new[] { (0.135f, 0.50f), (0.150f, 0.51f), (0.146f, 0.545f), (0.130f, 0.555f) }, 10);
            // tallow, squeezed out round the foot when it struck
            kit.Paint(tallow).Turned(Vector3.zero, new[] { (0.20f, 0.0f), (0.245f, 0.0f), (0.24f, 0.022f), (0.215f, 0.03f) }, 10);
            // the eye, and the first of the line, made fast with a pilot's bend
            var ring = new Vector3[9]; var rr = new float[9];
            for (int i = 0; i < 9; i++) { float an = i * Mathf.PI * 2f / 8f; ring[i] = new Vector3(Mathf.Cos(an) * 0.05f, 0.80f + Mathf.Sin(an) * 0.05f, 0); rr[i] = 0.016f; }
            kit.Paint(iron, 0.6f).Tube(ring, rr, 5);
            kit.Paint(hemp).Egg(new Vector3(0, 0.875f, 0), new Vector3(0.034f, 0.04f, 0.034f), 6, 4);
            kit.Paint(hemp).Tube(new[] { new Vector3(0, 0.90f, 0), new Vector3(0, 1.02f, 0) }, new[] { 0.016f, 0.014f }, 4);
            // (the eye painted on it, as on the bow of every ship in the harbour: so that it can see where it is going down)
            kit.Paint(new Color(0.97f, 0.96f, 0.90f)).Egg(new Vector3(0, 0.37f, 0.140f), new Vector3(0.125f, 0.085f, 0.045f), 10, 6);
            kit.Paint(new Color(0.12f, 0.32f, 0.78f)).Egg(new Vector3(0, 0.37f, 0.170f), new Vector3(0.062f, 0.062f, 0.026f), 8, 5);
            kit.Paint(new Color(0.05f, 0.05f, 0.08f)).Egg(new Vector3(0, 0.37f, 0.190f), new Vector3(0.030f, 0.030f, 0.016f), 6, 4);
            kit.Paint(new Color(0.08f, 0.08f, 0.12f)).Tube(new[] { new Vector3(-0.135f, 0.43f, 0.105f), new Vector3(0, 0.485f, 0.150f), new Vector3(0.135f, 0.43f, 0.105f) }, new[] { 0.014f, 0.020f, 0.014f }, 4);
            kit.Wear("Lead");
            return c;
        }

        public void Pose(ModelActor a, string anim, float n, float dt)
        {
            if (!looked) { looked = true; who = a.sr ? a.sr.GetComponentInParent<Lead>() : null; }
            time += dt;
            // it rocks on its foot where it has come down, and settles
            float j = who ? who.Jolt : 0f;
            body.localRotation = Quaternion.Euler(Mathf.Sin(time * 23f) * 9f * j, 0, Mathf.Cos(time * 19f) * 7f * j);
            body.localPosition = new Vector3(0, -0.02f * j, 0);
        }
    }
}
