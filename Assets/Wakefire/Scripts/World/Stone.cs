// The stones that can be pushed. Azar leans on one, it takes a moment to get going, and then it goes on for as long as he does, a
// tile at a time, grinding. On a button it goes down and stays there, and the sign on it burns. A stone that has not found its
// button is back where it stood when he leaves the room, so nobody is ever stuck with one in a corner.
//
// A stone that is there in both worlds is one stone. Some are two: one of them for the waking and one for whoever is asleep
// ("layer" 1 and 2 in the map), and they start from the same spot: asleep, a stone dreams that it never moved.
//
// On a floor polished like the night (the king's), one that has been set going does not stop where he stops ("glide"): it goes on
// until something catches it - a button, a wall, another stone - with its light drawn out along the floor behind it.
//
// A stone with a mirror standing on it ("mirror ne", "mirror nw": which way the mirror leans, seen from above) throws whatever
// light falls on it round the corner (Mech.Shine), and turns a quarter round when he puts his hand to it.
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public class Stone : MonoBehaviour
    {
        public Prop prop;
        public Vector2 Home { get; private set; }
        /// <summary>Down on its button, for good.</summary>
        public bool Seated { get; private set; }
        public bool Moving { get; private set; }
        /// <summary>When it last came to rest.</summary>
        public float Stopped { get; private set; } = -9f;
        /// <summary>How many tiles it has been pushed since it last stood where it belongs (the tests ask).</summary>
        public int Pushes { get; private set; }

        const float Tile = 0.40f;                  // how long it takes over a tile of floor, once it is going
        string look;                               // its picture; "<look>_lit" is the same with its sign burning
        float leanAt = -9f, saidNo = -9f;
        Vector2 leanWay;
        int grind;
        Coroutine going;

        /// <summary>Goes on, once it is going, until something stops it.</summary>
        public bool Glides { get; private set; }

        public static Stone Of(Prop p) => p ? p.GetComponent<Stone>() : null;

        /// <summary>Which way its mirror leans: 1 = up to the right (/), -1 = up to the left (\), 0 = it has none.</summary>
        public int Mirror { get; private set; }

        public static void Setup(Map m)
        {
            var all = new List<Stone>();
            foreach (var pr in m.props)
            {
                if (!pr || pr.Kind != "block" || pr.GetComponent<Stone>()) continue;
                var s = pr.gameObject.AddComponent<Stone>();
                s.prop = pr;
                s.Home = pr.basePos;
                s.look = pr.data.s;
                string who = pr.data.who ?? "";
                s.Mirror = who.Contains("mirror ne") ? 1 : who.Contains("mirror nw") ? -1 : 0;
                s.Glides = who.Contains("glide");
                all.Add(s);
            }
            // a button that was pressed on an earlier visit has a stone on it: the one that pressed it, if anybody made a note of it
            foreach (var pl in m.props)
            {
                if (!pl || pl.Kind != "plate" || string.IsNullOrEmpty(pl.data.id) || !Story.Has("on_" + pl.data.id) || Story.Has("bare_" + pl.data.id)) continue;
                Stone best = null;
                float bd = 26f;
                foreach (var s in all)
                {
                    if (s.Seated || s.Mirror != 0) continue;
                    if (Story.Has(SeatFlag(pl, s))) { best = s; break; }
                    if (Rooms.Of(s.Home) != Rooms.Of(pl.basePos) || s.look == "in_flour_bin") continue;
                    float d = Vector2.Distance(s.Home, pl.basePos);
                    if (d < bd && !SpokenFor(m, s, pl)) { bd = d; best = s; }
                }
                if (best) best.Put(pl.basePos, true);
            }
        }

        /// <summary>Is there a stone standing on this?</summary>
        public static bool Covers(Rect r)
        {
            foreach (var pr in Map.Current.props)
                if (pr && pr.Kind == "block" && pr.solid != null && pr.solid.enabled && pr.solid.r.Contains(r.center)) return true;
            return false;
        }

        static string SeatFlag(Prop plate, Stone s) => "seat_" + plate.data.id + "_" + s.prop.data.id;

        static bool SpokenFor(Map m, Stone s, Prop but)
        {
            foreach (var pl in m.props)
                if (pl && pl != but && pl.Kind == "plate" && Story.Has(SeatFlag(pl, s))) return true;
            return false;
        }

        void Start() => Rooms.Entered += OnRoom;
        void OnDestroy() => Rooms.Entered -= OnRoom;

        /// <summary>He has gone into another room: a stone he left out on the floor goes back to where it stood.</summary>
        void OnRoom(Room r)
        {
            if (Seated || prop.basePos == Home || (r != null && r.rect.Contains(Home)) || !Wanted()) return;
            GoHome();
        }

        /// <summary>Is there anything in its room still waiting for it? (A bin that only had to be got out of the way stays out of the way.)</summary>
        public bool Wanted()
        {
            var room = Rooms.Of(Home);
            foreach (var pr in Map.Current.props)
            {
                if (!pr || Rooms.Of(pr.basePos) != room) continue;
                if (Mirror == 0 ? pr.Kind == "plate" && !pr.lit : pr.Kind == "disc" && !Story.Has("on_" + pr.data.id)) return true;
            }
            return false;
        }

        public void GoHome()
        {
            if (going != null) StopCoroutine(going);
            going = null;
            Moving = false;
            Pushes = 0;
            Put(Home, false);
        }

        /// <summary>As if nobody had ever touched it: off its button too, and back where it stood. The button stays down: nobody tells a button.</summary>
        public void TurnBack()
        {
            if (Seated)
            {
                Seated = false;
                foreach (var pl in Map.Current.props)
                    if (pl && pl.Kind == "plate" && Story.Has(SeatFlag(pl, this))) { Story.Clear(SeatFlag(pl, this)); Story.Set("bare_" + pl.data.id); }
                foreach (var l in GetComponentsInChildren<LightBlob>()) if (l && l.gameObject != gameObject) Destroy(l.gameObject);
                prop.SetSprite(look, prop.data.px, prop.data.py);
            }
            GoHome();
        }

        void Put(Vector2 at, bool seated)
        {
            var d = at - prop.basePos;
            if (prop.solid != null) prop.solid.r.position += d;
            prop.basePos = at;
            transform.position = at;
            prop.sr.sortingOrder = Map.Order(at.y);
            if (seated) Sit();
        }

        void Sit()
        {
            Seated = true;
            if (look != "block" && Resources.Load<Texture2D>("Objects/" + look + "_lit")) prop.SetSprite(look + "_lit", prop.data.px, prop.data.py);
            bool cold = look.Contains("star");
            var l = LightBlob.Create(transform, prop.basePos + new Vector2(0, 0.9f), 1.9f, cold ? new Color(0.60f, 0.78f, 1f) : new Color(1f, 0.76f, 0.38f), 0.5f, true);
            l.height = 0.8f;
        }

        /// <summary>It has come to rest on a button, and the button has gone down under it.</summary>
        public void Seat(Prop plate)
        {
            if (Seated) return;
            Story.Set(SeatFlag(plate, this));
            Put(plate.basePos, true);
            if (look.Contains("star")) Sfx.Play("star_set", 0.9f, 0.02f);
            PixelView.I.Shake(2, 0.16f);
            for (int i = 0; i < 6; i++) Fx.Dust(plate.basePos + new Vector2(-0.6f + 0.24f * i, 0f), 2);
        }

        // ------------------------------------------------------------------------------ being pushed
        /// <summary>He has his weight on it, this way. (Called every frame that he does.)</summary>
        public void Lean(Vector2 way) { leanAt = Time.time; leanWay = way; }

        /// <summary>It stands on a belt (World/Works.cs): it goes the belt's way at the belt's pace. (Called every frame that it does.)</summary>
        public void Carry(Vector2 way, float pace) { carriedAt = Time.time; carriedWay = way; carriedPace = pace; Lean(way); }
        float carriedAt = -9f, carriedPace = 1f;
        Vector2 carriedWay;
        bool OnBelt => Time.time - carriedAt < 0.12f;

        /// <summary>Is there room for it one tile that way?</summary>
        public bool CanGo(Vector2 way)
        {
            if (prop.solid == null || Seated) return false;
            var r = prop.solid.r;
            r.position += way;
            r.xMin += 0.02f; r.yMin += 0.02f; r.xMax -= 0.02f; r.yMax -= 0.02f;
            // (a doorway is a way out for him, not for a stone)
            var room = Rooms.Of(prop.basePos);
            if (room != null)
            {
                var f = room.rect;
                if (r.xMin < f.xMin + 1f || r.xMax > f.xMax - 1f || r.yMin < f.yMin + 1f || r.yMax > f.yMax - 2.9f) return false;
            }
            foreach (var o in Solids.All)
                if (o != prop.solid && o.enabled && o.r.Overlaps(r) && (o.layer == prop.solid.layer || o.layer == WorldLayer.Both || prop.solid.layer == WorldLayer.Both)) return false;
            return true;
        }

        /// <summary>Start it that way. False when it will not go.</summary>
        public bool Shove(Vector2 way)
        {
            if (Moving || Seated) return false;
            if (OnBelt && Vector2.Dot(way, carriedWay) < -0.5f) { No(); return false; }          // (a whole foundry is pushing the other way)
            if (!CanGo(way)) { No(); return false; }
            going = StartCoroutine(Glides ? Glide(way) : Go(way));
            return true;
        }

        void No()
        {
            if (Time.time - saidNo < 0.7f) return;
            saidNo = Time.time;
            Sfx.Play("stone_stuck", 0.8f, 0.05f);
            Fx.Dust(prop.basePos, 2);
        }

        IEnumerator Go(Vector2 way)
        {
            Moving = true;
            bool first = true;
            float puff = 0;
            while (true)
            {
                var from = prop.basePos;
                var r0 = prop.solid.r.position;
                bool belt = OnBelt && carriedWay == way;
                if (!belt) { Sfx.Play("stone_grind" + grind, 0.85f, 0.04f); grind = (grind + 1) % 3; }
                float time = belt ? 1f / carriedPace : first ? Tile * 1.25f : Tile;
                for (float t = 0; t < 1;)
                {
                    float dt = Time.deltaTime;
                    t = Mathf.Min(1f, t + dt / time);
                    float k = first && !belt ? t * t * (2f - t) : t;             // (slow to start, and then it keeps its speed)
                    prop.basePos = from + way * k;
                    transform.position = prop.basePos;
                    prop.solid.r.position = r0 + way * k;
                    prop.sr.sortingOrder = Map.Order(prop.basePos.y);
                    if (!belt && (puff -= dt) <= 0)
                    {
                        puff = 0.075f;
                        // what it grinds off the floor comes up at the foot of it, along the side it is leaving
                        var side = Mathf.Abs(way.x) > 0.5f ? new Vector2(-way.x * 0.55f, Random.Range(0.0f, 0.7f)) : new Vector2(Random.Range(-0.5f, 0.5f), way.y > 0 ? -0.02f : 0.75f);
                        Fx.Dust(prop.basePos + side, 1);
                    }
                    Crush(way);
                    if (t < 1) yield return null;
                }
                prop.basePos = from + way;
                transform.position = prop.basePos;
                prop.solid.r.position = r0 + way;
                prop.sr.sortingOrder = Map.Order(prop.basePos.y);
                Pushes++;
                first = false;
                Map.Current.CheckPlates();
                if (Seated) break;
                if (Time.time - leanAt > 0.12f || leanWay != way || !CanGo(way)) break;
                yield return null;
            }
            Moving = false;
            Stopped = Time.time;
            going = null;
            if (!Seated)
            {
                Sfx.Play("stone_rest", 0.6f, 0.06f);
                Fx.Dust(prop.basePos + new Vector2(-0.4f, 0), 1); Fx.Dust(prop.basePos + new Vector2(0.4f, 0), 1);
            }
        }

        void Stand(Vector2 at, Vector2 solidAt)
        {
            prop.basePos = at;
            transform.position = at;
            prop.solid.r.position = solidAt;
            prop.sr.sortingOrder = Map.Order(at.y);
        }

        /// <summary>A push, and it is off: slowly for as long as it takes to notice, and then like a star falling.</summary>
        IEnumerator Glide(Vector2 way)
        {
            Moving = true;
            Pushes++;
            float v = 2.2f;
            var tail = Streak.Create(prop.basePos + new Vector2(0, 0.4f));
            Sfx.Play("star_fall", 0.9f, 0.03f);
            while (true)
            {
                var from = prop.basePos;
                var r0 = prop.solid.r.position;
                for (float t = 0; t < 1;)
                {
                    float dt = Time.deltaTime;
                    v = Mathf.Min(14f, v + 24f * dt);
                    t = Mathf.Min(1f, t + dt * v);
                    Stand(from + way * t, r0 + way * t);
                    tail.To(prop.basePos + new Vector2(0, 0.4f));
                    Crush(way);
                    if (t < 1) yield return null;
                }
                Stand(from + way, r0 + way);
                Map.Current.CheckPlates();
                if (Seated || !CanGo(way)) break;
                yield return null;
            }
            tail.Done();
            Moving = false;
            Stopped = Time.time;
            going = null;
            if (Seated) yield break;
            // whatever stopped it has been told
            float hard = Mathf.InverseLerp(3f, 14f, v);
            Sfx.Play("star_stop", 0.45f + 0.5f * hard, 0.04f);
            if (hard > 0.3f) PixelView.I.Shake(1, 0.12f);
            Fx.Sparks(prop.basePos + new Vector2(way.x * 0.55f, 0.4f + way.y * 0.4f), new Color(0.72f, 0.86f, 1f), 3 + Mathf.RoundToInt(6 * hard));
        }

        /// <summary>Whatever is standing in the way of a stone that weighs what this one weighs finds out about it.</summary>
        void Crush(Vector2 way)
        {
            var r = prop.solid.r;
            for (int i = Enemy.All.Count - 1; i >= 0; i--)
            {
                var e = Enemy.All[i];
                if (!e || !e.Treads || !e.Present || e.health.Dead || !r.Contains(e.pos + new Vector2(0, 0.05f))) continue;
                e.pos += way * 0.35f;
                e.Hit(new HitInfo { damage = 1, from = e.pos - way, knockback = 9f, kind = HitKind.Crush, source = gameObject });
            }
        }

        // ------------------------------------------------------------------------------ the ones with a mirror
        /// <summary>A quarter turn: what the light did, it now does the other way.</summary>
        public void Turn()
        {
            if (Mirror == 0 || Moving) return;
            Mirror = -Mirror;
            Sfx.Play("clank", 0.5f, 0.05f);
            StartCoroutine(Swing());
        }

        IEnumerator Swing()
        {
            string b = look.EndsWith("_ne") || look.EndsWith("_nw") ? look.Substring(0, look.Length - 3) : look;
            prop.SetSprite(b + "_edge", prop.data.px, prop.data.py);
            yield return new WaitForSeconds(0.09f);
            look = b + (Mirror > 0 ? "_ne" : "_nw");
            prop.SetSprite(look, prop.data.px, prop.data.py);
        }

        /// <summary>The way light goes on that came in this way.</summary>
        public Vector2 Throw(Vector2 d) => Mirror > 0 ? new Vector2(d.y, d.x) : new Vector2(-d.y, -d.x);
    }

    /// <summary>The light a falling star draws out along a polished floor behind it, and what becomes of it afterwards.</summary>
    public class Streak : MonoBehaviour
    {
        readonly SpriteRenderer[] lines = new SpriteRenderer[3];
        static readonly int[] Half = { 5, 3, 1 };
        static readonly Color[] Tone = { new Color(0.42f, 0.60f, 1f, 0.16f), new Color(0.62f, 0.80f, 1f, 0.34f), new Color(0.94f, 0.98f, 1f, 0.85f) };
        LightBlob glow;
        Vector2 a, b;
        float dying = -1f;

        public static Streak Create(Vector2 at)
        {
            var s = new GameObject("Streak").AddComponent<Streak>();
            if (Map.Current) s.transform.SetParent(Map.Current.transform, false);
            s.a = s.b = at;
            for (int i = 0; i < 3; i++) s.lines[i] = Beam.Bit(s.transform, Tone[i]);
            s.glow = LightBlob.Create(s.transform, at, 2.6f, new Color(0.62f, 0.80f, 1f), 0.9f, false);
            s.glow.height = 0.4f;
            return s;
        }

        public void To(Vector2 at) { b = at; Draw(); }
        public void Done() { dying = 0; }

        void Update()
        {
            // the far end of it comes after the star, and never quite catches it while it is going
            a = Vector2.MoveTowards(a, b, Mathf.Max(1.5f, Vector2.Distance(a, b) * 2.6f) * Time.deltaTime);
            if (dying >= 0)
            {
                dying += Time.deltaTime;
                if (dying > 0.55f) { Destroy(gameObject); return; }
            }
            Draw();
        }

        void Draw()
        {
            float k = dying < 0 ? 1f : 1f - dying / 0.55f;
            for (int i = 0; i < 3; i++)
            {
                // the brighter the line, the sooner it goes out behind it
                var far = Vector2.Lerp(a, b, 0.28f * i);
                Beam.Lay(lines[i], far, b, Half[i], -31980 + i);
                var c = Tone[i]; c.a *= k;
                lines[i].color = c;
            }
            glow.transform.position = b;
            glow.intensity = 0.9f * k;
        }
    }
}
