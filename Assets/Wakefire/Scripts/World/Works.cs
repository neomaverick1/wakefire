// What the Tock have built. None of it does anything by itself: it wants steam, or it wants winding.
//   works     a machine: its pictures go round for as long as there is steam
//   belt      a floor that goes: whatever stands on it goes with it, its own way, a little slower than he walks
//   spring    a pad that throws him to the one spot it is set for, over whatever lies between
//   vent      a grating over steam: on the fourth beat whoever stands on it goes up, and comes down on the next one the way he is looking; where there is none that way, where he was
//   jet       what comes up through it, seven pictures
//   windkey   a big key on a post: each press of the button is a turn of it, and it runs down again if he stops before it has had enough
//   crank     a handle on a post: it turns a belt round ("way"), or moves one hand of a clock on by one mark ("hand")
//   hand      one of the two hands of a clock: eight marks, and it stands at one of them
//   mark      a plate in the floor with two feet on it: lit while whoever it is meant for stands there
// In the map: "kind" and "id"; "who" says what it waits for (a flag of the story, or nothing at all), and before that, for a belt, its way ("W tk_steam"), or what a crank
// is a crank of; "text" is which of the seven notes a vent sings, or a belt's strip of floor ("x0,y0,x1,y1"), or the spot a spring throws to ("x,y"), or how many turns a key wants ("3"), or the mark a hand
// starts at, all in the map's own pixels; "off" for a machine whose first picture is it standing cold.
// Its pictures are <name>_0, <name>_1 and so on (Art/pixel/tock_kit.py), and which one is shown is decided here.
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;

namespace Wakefire
{
    public class Works : MonoBehaviour
    {
        public static readonly List<Works> All = new List<Works>();

        public Prop prop;
        public string flag;                     // what it waits for
        public Vector2 way;                     // a belt's way
        public Rect floor;                      // a belt's strip of the floor
        public Vector2 to;                      // where a spring throws him
        public int wants = 3;                   // how many turns a key wants
        /// <summary>Which of its pictures is up. (A hundred on: those of a belt that has been turned round.)</summary>
        public int Shown => shown;
        /// <summary>How many turns a key has had since it last stood still.</summary>
        public int Turns { get; private set; }

        /// <summary>A belt's pace, tiles a second. (Its four pictures are a quarter of a slat on, each: the slats go as fast as what stands on them.)</summary>
        public const float BeltPace = 1.9f;
        const float RunsDown = 2.4f;            // a key that is let be this long goes back to where it was

        string look, kind;
        int pics, shown = -1, spin;
        float clock, turnedAt = -9f;
        bool flying, cold;
        string other;                           // a belt's pictures for the other way

        void OnEnable() => All.Add(this);
        void OnDisable() => All.Remove(this);

        public static Works Of(Prop p) => p ? p.GetComponent<Works>() : null;
        public bool Runs => string.IsNullOrEmpty(flag) || Story.Has(flag);
        /// <summary>A key that has had all its turns, for good.</summary>
        public bool Wound => kind == "windkey" && Story.Has("on_" + prop.data.id);

        static float[] Numbers(string s)
        {
            if (string.IsNullOrEmpty(s)) return new float[0];
            var parts = s.Split(',');
            var n = new float[parts.Length];
            for (int i = 0; i < parts.Length; i++) float.TryParse(parts[i], NumberStyles.Float, CultureInfo.InvariantCulture, out n[i]);
            return n;
        }

        public static void Setup(Map m)
        {
            foreach (var pr in m.props)
            {
                if (!pr || pr.GetComponent<Works>()) continue;
                string k = pr.Kind;
                if (k == "belt_pics") { pr.sr.enabled = false; continue; }       // (in the map only so that its pictures are)
                if (k != "works" && k != "belt" && k != "spring" && k != "vent" && k != "jet" && k != "windkey" && k != "crank" && k != "hand" && k != "mark") continue;
                var w = pr.gameObject.AddComponent<Works>();
                w.prop = pr; w.kind = k;
                w.look = pr.data.s.EndsWith("_0") ? pr.data.s.Substring(0, pr.data.s.Length - 2) : pr.data.s;
                while (w.pics < 24 && Map.HasSprite(w.look + "_" + w.pics)) w.pics++;
                w.flag = pr.data.who;
                var n = Numbers(pr.data.text);
                switch (k)
                {
                    case "works":
                        w.cold = pr.data.text == "off" && w.pics > 1;
                        break;
                    case "crank": case "mark":
                        w.flag = null;
                        if (k == "mark") pr.sr.sortingOrder = -31996;
                        break;
                    case "hand":
                        w.flag = null; w.start = n.Length > 0 ? Mathf.RoundToInt(n[0]) : 0;
                        pr.sr.sortingOrder = Map.Order(pr.basePos.y) + 1;
                        w.Show(w.At);
                        continue;
                    case "belt":
                        string who = pr.data.who ?? "E"; int cut = who.IndexOf(' ');
                        w.way = Way(who[0]);
                        string turned = who[0] == 'E' ? "w" : who[0] == 'W' ? "e" : who[0] == 'N' ? "s" : "n";      // (its pictures are named for their way, last letter)
                        w.other = w.look.Substring(0, w.look.Length - 1) + turned;
                        w.flag = cut > 0 ? who.Substring(cut + 1) : null;
                        if (n.Length == 4)
                        {
                            Vector2 a = Map.ToWorld(n[0], n[3]), b = Map.ToWorld(n[2], n[1]);
                            w.floor = new Rect(a, b - a);
                        }
                        pr.sr.sortingOrder = -31997;            // (it is floor: everybody and everything is drawn over it)
                        break;
                    case "spring":
                        if (n.Length == 2) w.to = Map.ToWorld(n[0], n[1]);
                        pr.sr.sortingOrder = -31996;
                        break;
                    case "vent":
                        w.sings = n.Length > 0 ? Mathf.RoundToInt(n[0]) : 0; w.blewAt = Time.time;
                        pr.sr.sortingOrder = -31996;
                        break;
                    case "jet":
                        w.blewAt = Time.time; pr.sr.enabled = false;
                        break;
                    case "windkey":
                        if (n.Length > 0 && n[0] >= 1) w.wants = Mathf.RoundToInt(n[0]);
                        w.flag = null;
                        break;
                }
                w.Show(0);
            }
        }

        int start;
        /// <summary>The mark a clock's hand stands at, of eight, from twelve, the way a clock goes.</summary>
        public int At => (start + Story.Count("hand_" + prop.data.id)) % 8;
        public static int HandAt(string id) { foreach (var w in All) if (w && w.kind == "hand" && w.prop.data.id == id) return w.At; return -1; }

        /// <summary>A mark in the floor: burning, or not.</summary>
        public void Light(bool on) { if (kind == "mark") Show(on ? 1 : 0); }

        /// <summary>A belt that somebody has turned round goes the other way.</summary>
        public bool Turned => kind == "belt" && Story.Has("on_" + prop.data.id);
        public Vector2 Going => Turned ? -way : way;

        static Vector2 Way(char c) => c == 'N' ? Vector2.up : c == 'S' ? Vector2.down : c == 'W' ? Vector2.left : Vector2.right;

        void Show(int i)
        {
            int key = Turned ? i + 100 : i;
            if (pics < 2 || key == shown) return;
            shown = key;
            prop.SetSprite((Turned ? other : look) + "_" + i, prop.data.px, prop.data.py);
        }

        void Update()
        {
            if (!prop || Game.Paused) return;
            float dt = Time.deltaTime;
            switch (kind)
            {
                case "works":
                    if (!Runs) { Show(0); return; }
                    clock += dt * 6f;
                    Show(cold ? 1 + (int)clock % (pics - 1) : (int)clock % Mathf.Max(1, pics));
                    break;
                case "belt":
                    if (!Runs) { Show(0); return; }
                    clock += dt * BeltPace * 16f / 4f;
                    Show((int)clock % Mathf.Max(1, pics));
                    Carry(dt);
                    break;
                case "spring":
                    if (!flying && Runs && On(Player.I)) StartCoroutine(Throw(Player.I));
                    break;
                case "vent":
                    if (!Runs) { blewAt = Time.time; Show(0); return; }
                    if (Blows()) Blow();
                    Show(Time.time - blewAt < 0.3f ? 3 : (int)Beats % 4 == 2 ? 2 : 1);
                    break;
                case "jet":
                    if (!Runs) { blewAt = Time.time; prop.sr.enabled = false; return; }
                    if (Blows()) clock = 0;
                    clock += dt / 0.062f;
                    prop.sr.enabled = clock < pics;
                    if (clock < pics) Show((int)clock);
                    break;
                case "windkey":
                    if (Turns > 0 && !Wound && Time.time - turnedAt > RunsDown)
                    {
                        Turns = 0;                              // (it has run down again, and says so)
                        Sfx.Play("tock_unwind", 0.7f, 0.04f);
                        StartCoroutine(Spin(-3));
                    }
                    break;
            }
        }

        // ---- the belt
        void Carry(float dt)
        {
            var p = Player.I;
            var going = Going;
            if (p && floor.Contains(p.pos) && !(Story.I && Story.I.Running)) p.Ride(going * BeltPace * dt);
            foreach (var pr in Map.Current.props)
            {
                if (!pr || pr.Kind != "block") continue;
                var s = Stone.Of(pr);
                if (!s || s.Seated || !floor.Contains(pr.basePos + new Vector2(0, 0.3f))) continue;
                s.Carry(going, BeltPace);
                // (not over his toes: with him right in front of it, it waits)
                var next = pr.solid.r; next.position += going;
                if (!s.Moving && s.CanGo(going) && !(p && next.Overlaps(new Rect(p.pos - new Vector2(0.34f, 0.2f), new Vector2(0.68f, 0.4f))))) s.Shove(going);
            }
        }

        // ---- the flues
        int blew = -1, sings;
        float blewAt;
        static float heardAt = -9f;
        /// <summary>How often the flues have blown, and how far behind its beat the last time was, in seconds (for tests).</summary>
        public static int Blown; public static float BlownLate;

        /// <summary>The beats everything in there goes to: the tune's own while it is played, and others just like them when it is not.</summary>
        static float Beats => Music.Now == "tock" ? Music.At * 2f : Time.time * 2f;

        /// <summary>Is this the moment? Once in four beats, on the fourth. (A tune that has stopped, or is waiting for something, is no reason to leave anybody standing on a chimney: four seconds, and it goes without.)</summary>
        bool Blows()
        {
            float b = Beats; int beat = (int)b;
            bool due = beat % 4 == 3 && beat != blew && Time.time - blewAt > 1.2f;      // (and whoever has just come down has come down)
            if (!due && Time.time - blewAt < 4f) return false;
            if (due) BlownLate = (b - beat) * 0.5f;
            blew = beat; blewAt = Time.time;
            return true;
        }

        void Blow()
        {
            var p = Player.I;
            if (!p) return;
            if (Time.time - heardAt > 0.5f || Time.time < heardAt)                  // (they all go at once, and it is one sound)
            {
                heardAt = Time.time; Blown++;
                float off = 99f;
                foreach (var w in All) if (w && w.kind == "vent") off = Mathf.Min(off, Vector2.Distance(w.prop.basePos, p.pos));
                if (off < 12f) Sfx.Play("tock_vent", Mathf.Lerp(0.6f, 0.04f, off / 12f), 0.03f);
            }
            if (!On(p)) return;
            Sfx.Play("tock_flue" + sings, 0.5f, 0f);
            StartCoroutine(Toss(p));
        }

        /// <summary>The next one, looking that way: in line with this one, and no further than a good jump.</summary>
        Works Next(Facing f)
        {
            Vector2 d = f == Facing.Up ? Vector2.up : f == Facing.Down ? Vector2.down : f == Facing.Left ? Vector2.left : Vector2.right;
            Works best = null; float near = 5f;
            foreach (var w in All)
            {
                if (!w || w == this || w.kind != "vent") continue;
                Vector2 to = w.prop.basePos - prop.basePos;
                float along = Vector2.Dot(to, d);
                if (along > 1f && along < near && Mathf.Abs(to.x * d.y - to.y * d.x) < 0.7f) { near = along; best = w; }
            }
            return best;
        }

        IEnumerator Toss(Player p)
        {
            var next = Next(p.facing);
            Vector2 b = next ? next.prop.basePos + new Vector2(0, 0.5f) : p.pos;
            float far = (b - p.pos).magnitude;
            if (!p.Hold(this, "roll")) yield break;
            flying = true;
            yield return Fly(p, b, next ? 0.55f + far * 0.06f : 0.62f, next ? 1.9f + far * 0.17f : 1.8f);
            flying = false;
        }

        IEnumerator Fly(Player p, Vector2 to, float time, float high)
        {
            Vector2 a = p.pos;
            for (float t = 0; t < 1f && p && p.HeldBy(this);)
            {
                yield return null;
                if (Game.Paused) continue;
                t = Mathf.Min(1f, t + Time.deltaTime / time);
                p.pos = Vector2.Lerp(a, to, t);
                p.Lift(4f * high * t * (1f - t));
            }
            if (!p) yield break;
            p.Lift(0);
            p.Release(this);
            Fx.Dust(p.pos + new Vector2(-0.3f, 0), 2); Fx.Dust(p.pos + new Vector2(0.3f, 0), 2);
            Sfx.Play("tock_land", 0.6f, 0.05f);
        }

        // ---- the spring
        bool On(Player p)
        {
            if (!p || p.state != Player.State.Free) return false;
            Vector2 d = p.pos - prop.basePos;
            return kind == "vent" ? Mathf.Abs(d.x) < 0.8f && d.y > -0.25f && d.y < 1.3f : Mathf.Abs(d.x) < 0.5f && d.y > -0.1f && d.y < 0.85f;      // (a flue: whoever is anywhere on top of it)
        }

        IEnumerator Throw(Player p)
        {
            if (!p.Hold(this, "roll")) yield break;
            flying = true;
            Show(1);
            Sfx.Play("tock_spring", 0.9f, 0.03f);
            Vector2 a = p.pos, d = to - a;
            p.Face(Mathf.Abs(d.x) > Mathf.Abs(d.y) ? (d.x < 0 ? Facing.Left : Facing.Right) : (d.y < 0 ? Facing.Down : Facing.Up));
            float far = d.magnitude;
            yield return Fly(p, to, 0.42f + far * 0.055f, 1.2f + far * 0.17f);
            yield return new WaitForSeconds(0.25f);
            Show(0);
            yield return new WaitForSeconds(0.25f);
            flying = false;
        }

        // ---- the key, and the crank
        /// <summary>He has his hands on it, and gives it a turn.</summary>
        public void Turn()
        {
            if (kind == "crank") { Crank(); return; }
            if (Wound) { Sfx.Play("tock_ratchet", 0.5f, 0.04f); return; }
            Turns++; turnedAt = Time.time;
            Sfx.Play("tock_ratchet", 0.9f, 0.03f);
            PixelView.I.Shake(1, 0.08f);
            StartCoroutine(Spin(1));
            if (Turns < wants) return;
            Story.Set("on_" + prop.data.id);
            Sfx.Play("tock_wound", 0.9f, 0f);
        }

        void Crank()
        {
            string what = prop.data.who;
            Sfx.Play("tock_ratchet", 0.8f, 0.03f);
            PixelView.I.Shake(1, 0.06f);
            if (prop.data.text == "way")
            {
                if (Story.Has("on_" + what)) Story.Clear("on_" + what); else Story.Set("on_" + what);
                Sfx.Play("tock_clang", 0.6f, 0.04f);
                return;
            }
            if (Story.Has("tk_clock_right")) return;                // (it is set once)
            Story.Bump("hand_" + what);
            foreach (var w in All) if (w && w.kind == "hand" && w.prop.data.id == what) w.Show(w.At);
            Sfx.Play("tock_tick", 0.9f, 0f);
            Story.I.TockHands();
        }

        /// <summary>Its pictures are an eighth of a turn apart, and a half turn looks like none: four of them are as far round as it goes.</summary>
        IEnumerator Spin(int halves)
        {
            int n = Mathf.Abs(halves) * 4, step = halves < 0 ? -1 : 1;
            for (int i = 0; i < n; i++)
            {
                spin = ((spin + step) % 4 + 4) % 4;
                Show(pics >= 4 ? spin : 0);
                yield return new WaitForSeconds(0.045f);
            }
        }
    }

    public partial class Player
    {
        /// <summary>Taken along by the floor he stands on, as far as there is room for him.</summary>
        public void Ride(Vector2 by)
        {
            if (state != State.Free && state != State.Guard && state != State.Attack && state != State.Roll && state != State.Hurt && state != State.Throw && state != State.Use) return;
            pos = Solids.Move(pos, by, half, this, 0f);
        }

        /// <summary>In the air: whatever he is over, he does not fall into it.</summary>
        public bool Aloft { get; private set; }
        /// <summary>So high off the ground, in tiles (his shadow stays on it).</summary>
        public void Lift(float h) { Aloft = h > 0.01f; if (anim && anim.model) anim.model.height = h; }
    }
}
