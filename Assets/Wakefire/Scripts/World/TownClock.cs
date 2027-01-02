// The clock on the Lower Town's square. Three peoples built it together and have not spoken since (Story/StoryClock.cs has what they say about that).
// FIRST IT IS TOLD: behind the small door in its foot are twelve bells (the master key opens it, ck_hours), and from then on its one hand points at whoever walks round it;
//   on the right one of the twelve stones he calls the hour, the way he does every night (ck_told). Which one that is the dream knows: there it has never stopped.
// THEN IT IS WOUND: three turns of the key in its side (on_ck_wind; World/Works.cs). The weight swings a hand's breadth and no more, until something in its way pushes back: a shield
//   with a spring behind it, held up where it comes by, three times (ck_going).
// THEN IT IS STRUCK: a slab with two hollows, and a chain from it to the hammer. A man is too light for it. A man of stone is not (ck_goes).
// Its pieces are pictures laid over one another on the same foot (Art/pixel/clock_kit.py), and which one is up is decided here.
using System.Collections;
using UnityEngine;

namespace Wakefire
{
    public class TownClock : MonoBehaviour, IAnswers
    {
        public static TownClock I;
        /// <summary>The hour it stopped at.</summary>
        public const int Right = 9;
        const int Places = 13;                   // the pictures there are of the weight, from its far left to its far right
        const float Reach = 0.5f;                // how far it goes either way, in tiles
        const float Lazy = 0.34f;                // how much of that it does by itself, before anybody has pushed it

        Prop tower, hand, bob, hammer, door, key, slab;
        readonly Prop[] stones = new Prop[13];   // (one to twelve; six is the slab)
        LightBlob glow;
        Vector2 at;
        int shownHand = 6, shownBob = -1, shownHammer = -1, lit = -1, pushes;
        float handClock, amp, phase, was, cool, pull, light, strikes = 24f, heard = -1f;
        bool down, leans;

        public static bool Goes => Story.Has("ck_goes");
        static bool Told => Story.Has("ck_told");
        static bool Wound => Told && Story.Has("on_ck_wind");
        static bool Going => Story.Has("ck_going");
        /// <summary>Which of the hours its hand stands at.</summary>
        public int Hour => shownHand;
        /// <summary>How much of its way the weight swings, 0 to 1.</summary>
        public float Swing => amp;
        /// <summary>Which side of the middle it is on, and how far.</summary>
        public float Out => amp * Mathf.Sin(phase);
        public bool Down => down;
        public Vector2 Foot => at;
        /// <summary>The middle of one of the twelve stones (six is the slab).</summary>
        public Vector2 StoneAt(int k) => stones[k] ? stones[k].basePos + new Vector2(0, k == 6 ? 0.33f : 0.16f) : at;

        public static void Begin(Map m)
        {
            var t = m.Find("ck_tower");
            if (!t) return;
            var c = m.gameObject.AddComponent<TownClock>();
            I = c; c.tower = t; c.at = t.basePos;
            c.hand = m.Find("ck_hand"); c.bob = m.Find("ck_bob"); c.hammer = m.Find("ck_hammer"); c.door = m.Find("ck_door"); c.key = m.Find("ck_wind"); c.slab = m.Find("ck_slab");
            for (int k = 1; k <= 12; k++)
            {
                c.stones[k] = k == 6 ? c.slab : m.Find("ck_h" + k);
                if (c.stones[k]) c.stones[k].sr.sortingOrder = -31996;      // (they are let into the paving: everybody is drawn over them)
            }
            if (Story.Has("ck_hours")) c.door.SetSprite("ck_door_1", c.door.data.px, c.door.data.py);
            if (Told) { c.ShowHand(Right); c.LightStone(Right); }
            if (Goes) c.Light();
        }

        void OnDestroy()
        {
            if (I == this) I = null;
            if (leans && PixelView.I) PixelView.I.bias = Vector2.zero;
        }

        void ShowHand(int k)
        {
            shownHand = k;
            if (hand) hand.SetSprite(Goes ? "ck_hand_lit" : "ck_hand_" + k % 12, hand.data.px, hand.data.py);
        }

        void LightStone(int k)
        {
            if (lit == k) return;
            if (lit > 0 && lit != 6 && stones[lit]) stones[lit].SetSprite("ck_stone_0", stones[lit].data.px, stones[lit].data.py);
            lit = k;
            if (k > 0 && k != 6 && stones[k]) stones[k].SetSprite("ck_stone_1", stones[k].data.px, stones[k].data.py);
        }

        /// <summary>It goes: there is a light behind its face.</summary>
        public void Light()
        {
            tower.SetSprite("ck_tower_lit", tower.data.px, tower.data.py);
            ShowHand(Right);
            if (glow) return;
            glow = LightBlob.Create(transform, at + new Vector2(0, 4.7f), 4.2f, new Color(1f, 0.80f, 0.42f), 0.75f, false);
            glow.height = 3.2f; glow.quiet = true;                 // (the clock does not stand in its own light)
        }

        // ------------------------------------------------------------------------------ told
        /// <summary>The stone he stands on, or none.</summary>
        int Stone(Player p)
        {
            for (int k = 1; k <= 12; k++) if (stones[k] && Vector2.Distance(p.pos, StoneAt(k)) < (k == 6 ? 0.55f : 0.40f)) return k;
            return 0;
        }

        // (in front of it and with his face to it, the button is for what is there: its door, its key)
        public bool Answers(Player p) => Story.Has("ck_hours") && !Told && !Dream.I.IsDreamAt(p.pos) && !(p.facing == Facing.Up && p.pos.y < at.y && Mathf.Abs(p.pos.x - at.x) < 1.6f) && Stone(p) > 0;
        public IEnumerator Answer() => Story.I.ClockCalled(Stone(Player.I));

        /// <summary>It has been told.</summary>
        public void Tell() { ShowHand(Right); LightStone(Right); }

        void Follow(Player p, float dt)
        {
            if (!Story.Has("ck_hours") || Told || Goes) return;
            LightStone(Stone(p));
            var d = p.pos - (at + new Vector2(0, 0.25f));
            d = new Vector2(d.x / 2.5f, d.y / 1.6f);
            if (d.magnitude > 2.4f || d.magnitude < 0.3f) return;
            int want = Mathf.RoundToInt(Mathf.Atan2(d.x, d.y) / (Mathf.PI * 2f) * 12f);
            want = ((want % 12) + 12) % 12; if (want == 0) want = 12;
            if (want == shownHand || (handClock -= dt) > 0) return;
            handClock = 0.06f;
            int way = ((want - shownHand) % 12 + 12) % 12;
            ShowHand((shownHand - 1 + (way <= 6 ? 1 : 11)) % 12 + 1);
            Sfx.Play("ck_click", 0.35f, 0.08f);
        }

        // ------------------------------------------------------------------------------ wound
        void Weight(Player p, float dt)
        {
            if (!Told && Story.Has("on_ck_wind"))
            {
                Story.Clear("on_ck_wind");                       // (it runs down again by itself: World/Works.cs)
                Story.RunWhenFree(Story.I.ClockUntold());
                return;
            }
            // (with the weight swinging, the button in front of it is his shield)
            bool loose = Wound && !Going;
            tower.data.kind = loose ? "clockwork" : "look"; door.data.kind = loose ? "clockwork" : "look"; key.data.kind = loose ? "clockwork" : "windkey";
            if (!Wound) { amp = 0; ShowBob(0); return; }
            if (loose && amp == 0 && !Story.Has("ck_wound_said")) { Story.Set("ck_wound_said"); amp = 1f; phase = Mathf.PI / 2f; Story.RunWhenFree(Story.I.ClockWound()); }
            amp = Going ? Mathf.MoveTowards(amp, 1f, dt) : Mathf.Max(Lazy, amp * Mathf.Exp(-dt * (pushes > 0 ? 0.10f : 0.55f)));
            phase += dt * Mathf.PI * 2f / (Goes ? 2f : 1.7f);          // (once it goes, it goes right: a tick a second)
            if (Goes) InStep(dt);
            float x = amp * Mathf.Sin(phase);
            cool -= dt;
            if (loose && cool <= 0 && p.state == Player.State.Guard && InFront(p) && !Dream.I.IsDreamAt(p.pos))
            {
                float there = Mathf.Clamp((p.pos.x - at.x) / Reach, -0.3f, 0.3f);
                if ((was - there) * (x - there) <= 0) { Meets(p, there); x = amp * Mathf.Sin(phase); }
            }
            if (Goes && (was < 0) != (x < 0)) Sfx.Play("ck_tick", 0.20f * Near(), 0f);
            was = x;
            ShowBob(x);
        }

        /// <summary>While the tune is played that it is the beat of (the tunes of the three homes at once), it ticks where the tune does.</summary>
        void InStep(float dt)
        {
            float now = Music.Now == "clock" ? Music.At : -1f;
            if (now >= 0 && now != heard) phase += (Mathf.Repeat(now - phase / Mathf.PI + 0.5f, 1f) - 0.5f) * Mathf.PI * Mathf.Min(1f, 4f * dt);
            heard = now;
        }

        bool InFront(Player p) => Mathf.Abs(p.pos.x - at.x) < 0.95f && p.pos.y < at.y + 0.05f && p.pos.y > at.y - 1.5f;
        float Near() => Player.I ? Mathf.Clamp01(1.15f - Vector2.Distance(Player.I.pos, at) / 11f) : 0f;

        /// <summary>The weight comes up against his shield.</summary>
        void Meets(Player p, float there)
        {
            cool = 0.28f;
            phase = Mathf.PI - phase;
            var spot = at + new Vector2(there * Reach, 0.9f);
            if (!Story.Has("item_sprung"))
            {
                amp = Lazy * 0.5f; cool = 1.2f;
                Sfx.Play("shield_block", 0.8f, 0.05f);
                if (!Story.Has("ck_only_stops")) { Story.Set("ck_only_stops"); Story.RunWhenFree(Story.I.ClockStopped()); }
                return;
            }
            pushes++;
            amp = Mathf.Min(1.1f, amp + 0.27f);
            Sfx.Play("tock_spring", 0.85f, 0.03f);
            Sfx.Play("ck_hour_" + Mathf.Min(11, 3 + pushes * 2), 0.7f, 0f);
            PixelView.I.Shake(1, 0.08f);
            Fx.Sparks(spot, new Color(1f, 0.86f, 0.5f), 9);
            if (amp < 1f) return;
            Story.Set("ck_going");
            Story.RunWhenFree(Story.I.ClockGoing());
        }

        void ShowBob(float x)
        {
            int i = Mathf.Clamp(Mathf.RoundToInt(Places / 2 + x * (Places / 2)), 0, Places - 1);
            if (i == shownBob) return;
            shownBob = i;
            bob.SetSprite("ck_bob_" + i, bob.data.px, bob.data.py);
        }

        // ------------------------------------------------------------------------------ struck
        void Chain(Player p, float dt)
        {
            var d = p.pos - StoneAt(6);
            bool on = Mathf.Abs(d.x) < 0.62f && Mathf.Abs(d.y) < 0.42f && !Dream.I.IsDreamAt(p.pos);
            bool heavy = on && p.Patient;
            if (on && !heavy && !down && p.state == Player.State.Free && !Story.Has("item_patience") && (light += dt) > 0.9f && !Story.Has("ck_too_light"))
            {
                Story.Set("ck_too_light"); Story.RunWhenFree(Story.I.ClockTooLight());
            }
            if (!on) light = 0;
            if (heavy && !down)
            {
                down = true; pull = 0;
                slab.SetSprite("ck_slab_1", slab.data.px, slab.data.py);
                Sfx.Play("rook_thud", 0.9f, 0f); PixelView.I.Shake(1, 0.12f);
            }
            if (down && heavy && pull < 2f)
            {
                int before = (int)pull; pull = Mathf.Min(2f, pull + dt * 3.2f);
                if ((int)pull != before) Sfx.Play("tock_ratchet", 0.8f, 0.03f);
            }
            if (down && !heavy)
            {
                down = false; bool all = pull >= 2f; pull = 0;
                slab.SetSprite("ck_slab_0", slab.data.px, slab.data.py);
                if (all) Strike(true);
            }
            ShowHammer((int)pull);
        }

        void ShowHammer(int i)
        {
            if (i == shownHammer) return;
            shownHammer = i;
            hammer.SetSprite("ck_hammer_" + i, hammer.data.px, hammer.data.py);
        }

        /// <summary>The hammer comes down on the bell. his: it was he who let it.</summary>
        public void Strike(bool his)
        {
            ShowHammer(0);
            bool real = Going || Goes;
            Sfx.Play("ck_bong", his || (Story.I && Story.I.Running) ? real ? 1f : 0.7f : 0.5f * Near(), 0f);
            if (his || (Story.I && Story.I.Running)) PixelView.I.Shake(real ? 2 : 1, real ? 0.45f : 0.2f);
            for (int i = 0; i < 6; i++) Fx.Sparks(at + new Vector2(Random.Range(-0.5f, 0.5f), 6.2f), new Color(1f, 0.84f, 0.5f), 1);
            if (!his || Goes) return;
            if (Going) Story.RunWhenFree(Story.I.ClockStruck(this));
            else Story.RunWhenFree(Story.I.ClockStruckTooSoon());
        }

        /// <summary>It is a good deal taller than he is: in front of it the picture is moved up a little, so that its face is in it.</summary>
        void Lean(Player p, float dt)
        {
            var v = PixelView.I;
            bool want = Mathf.Abs(p.pos.x - at.x) < 3.2f && p.pos.y < at.y + 0.6f && p.pos.y > at.y - 3.4f;
            if (!v || (!want && !leans)) return;
            leans = true;
            v.bias = Vector2.MoveTowards(Vector2.Lerp(v.bias, new Vector2(0, want ? 2.1f : 0f), 1f - Mathf.Exp(-3f * dt)), new Vector2(0, want ? 2.1f : 0f), dt * 0.05f);
            if (!want && v.bias.sqrMagnitude < 0.0004f) { v.bias = Vector2.zero; leans = false; }
        }

        void Update()
        {
            var p = Player.I;
            if (Game.Paused || !p || !Dream.I) return;
            float dt = Time.deltaTime;
            bool busy = Story.I && Story.I.Running;
            Lean(p, dt);
            if (!busy) Follow(p, dt);
            Weight(p, dt);
            if (!busy) Chain(p, dt);
            if (Goes && !busy && (strikes -= dt) <= 0) { strikes = Random.Range(150f, 230f); Strike(false); }
        }
    }
}
