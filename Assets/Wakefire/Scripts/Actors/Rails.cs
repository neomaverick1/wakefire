// Stairs up the front of a house, and ladders. Neither is a place a man walks about on: he is on
// it or he is off it, and while he is on it there is only up and down. The map marks each as a
// "rail": where its foot is, and its head. Walking on to the foot carries him up it to the roof;
// walking back on to its head carries him down to the street. So does the action button, which
// says "Climb" whenever he is standing at either end of one. Once he is on it he goes the whole
// way by himself, unless the stick is pushed back the way he came. How he does it, hand over hand on the
// rungs that are drawn and foot by foot on the treads, is in Climb.cs; here is only where he is on it.
using UnityEngine;

namespace Wakefire
{
    public partial class Player
    {
        MarkerJson rail;
        readonly Vector2[] railPts = new Vector2[4];
        readonly float[] railLen = new float[3];
        Vector2 railUp;
        float railS, railTotal, railGo;
        bool railLadder;
        int railHold;
        /// <summary>His hands and feet on it (Climb lays them over his figure).</summary>
        public readonly Climb.State climb = new Climb.State();
        /// <summary>Both hands on the rungs: the blade is at his belt, and so is the light.</summary>
        public bool HandsFull => rail != null && railLadder;

        // a rung every sixth of a second or so: a man in a hurry on a ladder, tiles a second; and on a stair, two treads at a stride
        const float LadderPace = 1.95f, StairPace = 2.7f;

        /// <summary>How near the foot of one (or the head, up on the roof) he has to be standing for the action button to offer it.</summary>
        const float RailReach = 0.8f;

        /// <summary>Standing at the foot of a stair or a ladder, or at the head of one.</summary>
        bool RailNear(out MarkerJson found, out bool foot)
        {
            found = null; foot = false;
            var map = Map.Current;
            if (!map) return false;
            float best = RailReach;
            foreach (var mk in map.data.markers)
            {
                if (mk.kind != "rail" || !RailThere(mk)) continue;
                RailPoints(mk, railPts);
                float df = Vector2.Distance(pos, railPts[0]), dh = Vector2.Distance(pos, railPts[3]);
                if (df < best) { best = df; found = mk; foot = true; }
                if (dh < best) { best = dh; found = mk; foot = false; }
            }
            return found != null;
        }

        void StartRail(MarkerJson mk, bool foot)
        {
            RailPoints(mk, railPts);
            // he steps across to it from wherever he was standing
            if (foot) railPts[0] = pos; else railPts[3] = pos;
            rail = mk;
            railUp = (railPts[2] - railPts[1]).normalized;
            railLadder = mk.who == "ladder";
            railTotal = 0;
            for (int i = 0; i < 3; i++) { railLen[i] = Vector2.Distance(railPts[i], railPts[i + 1]); railTotal += railLen[i]; }
            railS = foot ? 0.01f : railTotal - 0.01f;
            railGo = foot ? 1 : -1;
            climb.on = Holds.Of(mk);
            climb.weight = 0;
            climb.way = railGo;
            climb.look = railGo * 0.2f;
            climb.pos = pos;
            railHold = Mathf.FloorToInt(climb.on.Up(pos));
            state = State.Rail;
            stateClock = 0;
            vel = Vector2.zero;
            ledgeClock = 0;
        }

        /// <summary>Put on one by the game (a ladder that goes up out of the room): from its foot; or coming down it, from so far up.</summary>
        public void ClimbOn(MarkerJson mk, bool up, float from = 0)
        {
            StartRail(mk, up);
            if (up) return;
            RailPoints(mk, railPts);
            railS = Mathf.Min(from, railTotal - 0.01f);
            pos = RailAt(railS);
            climb.weight = 1f;
            climb.pos = pos;
        }

        /// <summary>How far up it he is (tiles from its foot).</summary>
        public float Climbed => rail != null ? railS : 0f;

        /// <summary>Is this one there to be climbed? Some wait for the story; and a rope that hangs down to the bottom of the
        /// sea ("dream" in its text) is only a way up for a man who is standing on the bottom of the sea.</summary>
        bool RailThere(MarkerJson mk)
        {
            if (!Map.Wanted(mk.need)) return false;
            if (mk.text == "dream" && !(Dream.I && Dream.I.IsDreamAt(pos))) return false;
            return true;
        }

        /// <summary>How near to us he is, for who is drawn over whom: on a ladder or a stair he is where its foot is.</summary>
        float RailNear0 => rail != null ? Mathf.Min(pos.y, railPts[0].y) : pos.y;
        /// <summary>The shadow under him stays on the ground at the foot of a ladder, until he has a roof to throw it on.</summary>
        float RailUnder => rail != null && railLadder && railS > railLen[0] && railS < railTotal - railLen[2] * 0.6f ? railPts[1].y - pos.y : 0f;

        /// <summary>On a stair or a ladder, between the street and a roof.</summary>
        public bool OnRail => rail != null;

        static void RailPoints(MarkerJson mk, Vector2[] p)
        {
            Vector2 a = Map.ToWorld(mk.x, mk.y), b = Map.ToWorld(mk.x + mk.w, mk.y + mk.h);
            bool ladder = mk.who == "ladder";
            p[1] = a; p[2] = b;
            p[0] = ladder ? a + new Vector2(0, -0.28f) : a + new Vector2(b.x > a.x ? -0.56f : 0.56f, 0);     // on the street, clear of the foot
            p[3] = b + new Vector2(0, 0.72f);                                                               // on the roof, clear of the edge
            // (a stair is climbed to the end of its last tread, and from there he steps across on to the roof)
            if (!ladder) p[2] = b + new Vector2(b.x > a.x ? 0.46f : -0.46f, 0);
        }

        /// <summary>Free, and walking at the foot of a stair or back at the head of one: he is on it.</summary>
        bool TakeRail(Vector2 input)
        {
            var map = Map.Current;
            if (!map || input.sqrMagnitude < 0.2f) return false;
            var dir = input.normalized;
            foreach (var mk in map.data.markers)
            {
                if (mk.kind != "rail" || !RailThere(mk)) continue;
                RailPoints(mk, railPts);
                Vector2 up = (railPts[2] - railPts[1]).normalized;
                bool ladder = mk.who == "ladder";
                // a ladder is climbed by walking up at it; a stair along a wall by walking along the wall at its foot
                // (so that a door beside the foot of a stair is still a door). Either is left by walking back at its head.
                float on = ladder ? dir.y : dir.x * Mathf.Sign(up.x);
                bool foot = on > 0.6f && Vector2.Distance(pos, railPts[0]) < 0.6f;
                bool head = (on < -0.6f || dir.y < -0.6f) && Vector2.Distance(pos, railPts[3]) < 0.6f;
                if (!foot && !head) continue;
                StartRail(mk, foot);
                return true;
            }
            return false;
        }

        Vector2 RailAt(float s)
        {
            for (int i = 0; i < 3; i++)
            {
                if (s <= railLen[i] || i == 2) return Vector2.Lerp(railPts[i], railPts[i + 1], railLen[i] > 0.001f ? Mathf.Clamp01(s / railLen[i]) : 1f);
                s -= railLen[i];
            }
            return railPts[3];
        }

        void RailUpdate(Vector2 input, float dt)
        {
            vel = Vector2.zero;
            health.invulnerable = Mathf.Max(health.invulnerable, 0.12f);
            float along = input.sqrMagnitude > 0.01f ? Vector2.Dot(input, railUp) : 0f;
            // he goes the whole way by himself; pushed back the way he came, he turns round on it
            if (Mathf.Abs(along) > 0.45f) railGo = Mathf.Sign(along);
            // he goes up by pulling, a rung at a time: quick while the new hand takes his weight, slower while the other one reaches
            var hold = climb.on;
            float up = hold.Up(pos), pull = Mathf.Sin((up + 0.2f) * (railLadder ? 2f : 1f) * Mathf.PI);
            bool level = railS < railLen[0] || railS > railTotal - railLen[2];         // (the last steps on the roof, the first in the street)
            float pace = railLadder ? LadderPace * (level ? 1.25f : 1f + 0.42f * pull) : StairPace * (level ? 1.2f : 1f + 0.16f * pull);
            railS += railGo * pace * dt;
            bool rising = railGo > 0;
            Facing f = railLadder ? Facing.Up : (railUp.x > 0) == rising ? Facing.Right : Facing.Left;
            // (to the foot of a stair and away from the head of it he walks like anybody)
            bool walks = level && !railLadder;
            if (walks && railS > railLen[0]) f = rising ? Facing.Up : Facing.Down;
            facing = f;
            anim.Play(railLadder ? "climb" : walks ? "run" : "stairs", f);
            anim.SetFacing(f);
            if (railS <= 0 || railS >= railTotal)
            {
                pos = railS <= 0 ? railPts[0] : railPts[3];
                rail = null;
                climb.on = null;
                state = State.Free;
                stateClock = 0;
                lastSafe = pos;
                return;
            }
            pos = RailAt(railS);
            // hands and feet come on to it as he steps up to it, and are his own again as he steps off
            float far = rising ? railTotal - railS : railS;
            climb.pos = new Vector2(Mathf.Round(pos.x * 16f), Mathf.Round(pos.y * 16f)) / 16f;           // (where he is drawn: a hand on a rung does not tremble)
            climb.way = railGo;
            climb.weight = railLadder ? Mathf.Min(Mathf.MoveTowards(climb.weight, 1f, dt * 7f), Mathf.Clamp01(far / 0.34f)) : Mathf.MoveTowards(climb.weight, walks ? 0f : 1f, dt * 10f);
            // every rung he takes hold of, every tread he puts his weight on
            int on = Mathf.FloorToInt(railLadder ? hold.Up(pos) + 0.1f : (hold.Up(pos) + 2.1f) / 2f);
            if (on != railHold)
            {
                railHold = on;
                bool wood = railLadder && on > 0 && on <= hold.count + 1;
                Sfx.Play((wood ? "step_wood" : "step") + (on & 1), wood ? 0.42f : 0.32f, 0.08f);
            }
        }

        /// <summary>Where he stands at the foot of one, or at the head of it.</summary>
        public Vector2 RailEnd(MarkerJson mk, bool foot) { var p = new Vector2[4]; RailPoints(mk, p); return foot ? p[0] : p[3]; }

        /// <summary>Taken off whatever he was climbing (the map went, a story took him by the hand).</summary>
        public void DropRail() { rail = null; climb.on = null; }
    }
}
