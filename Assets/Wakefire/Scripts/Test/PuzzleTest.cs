// The stone puzzles, done the way he would do them:  -wfScene puzzles
//   the crypt       two stones up between the captains and out to their buttons; one in a corner comes back when he leaves the room;
//                   the light runs along the floor before the bars go up
//   the ziggurat    one stone and two buttons: he does the second one asleep, where the stone has never been moved
//   the west light  two mirrors pushed and turned until the moon gets round a wall and into the sun
//   the king's sky  three stars that glide until something stops them, and the constellation they belong to
//   a reload        what was on its button is on its button, and the button is down
// Also the helper the other tests push stones with: Stones.Push("crypt_block2", "2E 4N 5E").
using System.Collections;
using UnityEngine;

namespace Wakefire
{
    public static class Stones
    {
        public static Vector2 Way(char c) => c == 'N' ? Vector2.up : c == 'S' ? Vector2.down : c == 'E' ? Vector2.right : Vector2.left;

        /// <summary>He goes round to the far side of the stone and leans on it, run after run ("3W 2N"); a stone that glides takes one push a run
        /// ("W N"). He lets go when it has started on the last tile, which it finishes by itself (at seven frames a second, any later is too late).</summary>
        public static IEnumerator Push(string id, string runs, System.Action<string> trouble = null)
        {
            var p = Player.I;
            var pr = Map.Current.Find(id);
            var st = Stone.Of(pr);
            if (!st) { trouble?.Invoke(id + " is not a stone"); yield break; }
            foreach (var run in runs.Split(' '))
            {
                if (run.Length == 0) continue;
                var way = Way(run[run.Length - 1]);
                int n = run.Length > 1 ? int.Parse(run.Substring(0, run.Length - 1)) : 1;
                for (float w = 0; w < 4f && (st.Moving || p.state != Player.State.Free); w += Time.deltaTime) yield return null;
                var from = pr.basePos;
                var hold = way.x > 0 ? new Vector2(-0.95f, 0.36f) : way.x < 0 ? new Vector2(0.95f, 0.36f) : way.y > 0 ? new Vector2(0, -0.28f) : new Vector2(0, 1.0f);
                p.pos = from + hold;
                p.transform.position = p.pos;
                p.health.hp = p.health.max;
                p.Face(way.x > 0 ? Facing.Right : way.x < 0 ? Facing.Left : way.y > 0 ? Facing.Up : Facing.Down);
                Controls.Fake = way;
                float t = 0;
                int pushes = st.Pushes;
                while (t < 1.2f + n * 0.7f && !st.Seated && (st.Glides ? st.Pushes == pushes : Vector2.Dot(pr.basePos - from, way) < n - 0.9f)) { t += Time.deltaTime; yield return null; }
                Controls.Fake = Vector2.zero;
                // (he keeps up with it to the end of the tile: a man who stops where it stood may be standing on what it stood on)
                for (float w = 0; w < 4f && st.Moving; w += Time.deltaTime)
                {
                    if (!st.Glides) { p.pos = pr.basePos + hold; p.transform.position = p.pos; }
                    yield return null;
                }
                yield return new WaitForSeconds(0.08f);
                float far = Vector2.Dot(pr.basePos - from, way);
                if (!st.Seated && !st.Glides && Mathf.Abs(far - n) > 0.06f) trouble?.Invoke($"{id} {run}: it went {far:0.00} tiles");
            }
        }
    }

    public static class PuzzleTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["puzzles"] = Run;

        static Vector2 InRoom(string id, float x, float y)
        {
            var r = Rooms.I.Find(id);
            return new Vector2(r.rect.xMin + x / 16f, r.rect.yMax - y / 16f);
        }

        static IEnumerator Scene(float atLeast = 0.4f, float atMost = 40f)
        {
            float w = 0;
            while ((w < atLeast || (Story.I && Story.I.Running) || Game.Busy || Rooms.Sliding) && w < atMost) { w += Time.deltaTime; yield return null; }
        }

        static void Away() { foreach (var e in Enemy.All.ToArray()) if (e) Object.Destroy(e.gameObject); }

        static IEnumerator Stand(string room, float x, float y, Facing face)
        {
            var p = Player.I;
            var at = InRoom(room, x, y);
            p.pos = at;
            p.transform.position = at;
            if (Rooms.I) Rooms.I.Jump(at);
            PixelView.I.SnapTo(at);
            p.Face(face);
            p.SetState(Player.State.Free, "idle");
            yield return Scene(0.25f);
            Away();
            p.pos = at;
            p.Face(face);
            p.health.hp = p.health.max;
            yield return new WaitForSeconds(0.1f);
        }

        static IEnumerator Enter(string map, string spawn)
        {
            Game.I.EnterMap(map, spawn);
            Story.Abort();
            Fade.Set(0);
            Player.I.SetState(Player.State.Free, "idle");
            yield return new WaitForSeconds(0.5f);
            yield return Scene(0.2f);
            Away();
        }

        static IEnumerator Asleep(bool on)
        {
            var p = Player.I;
            if (on) { Dream.I.Drowsiness = 1; Dream.I.Seconds = 9999; Dream.I.Flip(p.pos, true); yield return new WaitForSeconds(1.2f); }
            else { Dream.I.Flip(p.pos, false); yield return new WaitForSeconds(1.2f); Dream.I.SetInstant(false); Story.I.ApplyItems(); Dream.I.Drowsiness = 1; }
        }

        static bool Shut(string id) { var b = Map.Current.Find(id); return b && b.solid != null; }

        static IEnumerator Until(System.Func<bool> done, float atMost) { for (float w = 0; w < atMost && !done(); w += Time.deltaTime) yield return null; }

        /// <summary>The shield up, facing this way, until `until` holds or the time runs out.</summary>
        static IEnumerator Shield(Facing way, System.Func<bool> until, float atMost)
        {
            var p = Player.I;
            Controls.FakeHold = Controls.Interact; Controls.FakePress = Controls.Interact;
            for (float held = 0; held < atMost && !until(); held += Time.deltaTime)
            {
                if (p.state == Player.State.Free) { p.Face(way); Controls.FakePress = Controls.Interact; }
                yield return null;
            }
        }

        static IEnumerator Run(AutoTest t)
        {
            int bad = 0;
            void Check(string what, bool ok) { t.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }
            void Trouble(string what) => Check(what, false);
            DialogueBox.AutoAdvance = 0.1f;
            Save.ClearAll(); Save.Use(0);
            Game.I.Begin(false);
            Story.Abort();
            Story.GiveKit();
            Story.Set("item_shield");
            Story.I.ApplyItems();
            var p = Player.I;

            // ================================================================== the crypt: the hall of lamps
            yield return Enter("crypt", "south");
            yield return Stand("lamps", 208, 196, Facing.Up);
            var one = Map.Current.Find("crypt_plate"); var two = Map.Current.Find("crypt_plate2");
            var a = Stone.Of(Map.Current.Find("crypt_block3")); var b = Stone.Of(Map.Current.Find("crypt_block2"));
            Check("the hall of lamps has two buttons and two stones, and its way west is barred", one && two && a && b && Shut("crypt_den"));
            if (!one || !two || !a || !b) { t.Note("RESULT 1 bad"); yield break; }
            yield return t.Shot("p01-lamps", 0.3f);
            // a man on a button is not a stone
            var pl = Plate.Of(one);
            p.pos = one.basePos + new Vector2(0, 0.25f); p.Face(Facing.Down);
            yield return new WaitForSeconds(0.4f);
            Check($"a button dips under him ({pl.Depth}) and does nothing", pl.Depth == 1 && !one.lit && !Story.Has("on_crypt_plate"));
            yield return t.Shot("p02-on-a-button", 0.05f);
            p.pos = InRoom("lamps", 208, 190);
            yield return new WaitForSeconds(0.4f);
            Check($"it comes up again when he gets off it ({pl.Depth})", pl.Depth == 0);
            // straight at it does not do it
            yield return Stones.Push("crypt_block3", "2W", null);
            Check($"the straight way has a pillar in it ({(a.prop.basePos - a.Home).x:0.0} tiles west)", Mathf.Abs((a.prop.basePos - a.Home).x + 2f) < 0.06f);
            // leave it there, and go out
            yield return Stand("beds", 208, 160, Facing.Down);
            Check("he leaves the room, and the stone is back where it stood", a.prop.basePos == a.Home);
            yield return Stand("lamps", 208, 196, Facing.Up);
            // up between the captains, and out to its own side
            float t0 = Time.time;
            yield return Stones.Push("crypt_block3", "2E 4N", Trouble);
            Controls.Fake = null;
            yield return t.Shot("p03-between-the-captains", 0.02f);
            yield return Stones.Push("crypt_block3", "5W", Trouble);
            yield return Until(() => pl.Depth == 3, 1f);
            Check($"up between the captains and west: the stone is on the button, down and burning ({Time.time - t0:0.0} s)", a.Seated && one.lit && pl.Depth == 3 && Story.Has("on_crypt_plate"));
            yield return new WaitForSeconds(0.35f);
            float mid = Inlay.Far("crypt_plate");
            yield return t.Shot("p04-light-on-its-way", 0.12f);
            yield return Until(() => !Inlay.Busy("crypt_plate"), 4f);
            Check($"light runs along the floor to the door ({mid:0.00} of the way at first, then {Inlay.Far("crypt_plate"):0.00}), and one of two is not enough", Inlay.Far("crypt_plate") >= 1f && Shut("crypt_den"));
            yield return Stones.Push("crypt_block2", "2W", Trouble);
            Check($"it stood on a stair, and he goes over the stair behind it without going down ({Rooms.I.current.id})", Rooms.I.current.id == "lamps");
            yield return Stones.Push("crypt_block2", "4N 5E", Trouble);
            Check("the second one the same way, out to the east", b.Seated && two.lit);
            bool waited = Shut("crypt_den");
            yield return Until(() => !Shut("crypt_den"), 6f);
            Check($"the bars wait for the light ({waited}), and then they go up", waited && !Shut("crypt_den") && Inlay.Far("crypt_plate2") >= 1f);
            yield return Scene();
            yield return t.Shot("p05-both", 0.6f);
            // come back another day
            yield return Enter("crypt", "south");
            yield return Stand("lamps", 208, 196, Facing.Up);
            a = Stone.Of(Map.Current.Find("crypt_block3")); b = Stone.Of(Map.Current.Find("crypt_block2"));
            one = Map.Current.Find("crypt_plate"); two = Map.Current.Find("crypt_plate2");
            Check($"another day: each stone is where he left it, the buttons are down and the lines are lit",
                a.Seated && b.Seated && Vector2.Distance(a.prop.basePos, one.basePos) < 0.05f && Vector2.Distance(b.prop.basePos, two.basePos) < 0.05f && Plate.Of(one).Depth == 3 && Plate.Of(two).Depth == 3
                && Inlay.Far("crypt_plate") >= 1f && !Shut("crypt_den"));
            yield return t.Shot("p06-another-day", 0.3f);

            // ================================================================== the ziggurat: one stone, two buttons
            yield return Enter("zig_1", "south");
            yield return Stand("west", 208, 190, Facing.Up);
            yield return t.Shot("p10-weighing-room", 0.3f);
            var w1 = Stone.Of(Map.Current.Find("z1_block")); var d1 = Stone.Of(Map.Current.Find("z1_block_d"));
            Check("one stone awake, the same one asleep, and two buttons", w1 && d1 && w1.Home == d1.Home && Map.Current.Find("z1_plate2") && Shut("z1_bars"));
            yield return Stones.Push("z1_block", "4W 2N", Trouble);
            yield return Until(() => !Inlay.Busy("z1_plate"), 4f);
            Check("awake, it goes on the first button, and one is not enough", w1.Seated && Story.Has("on_z1_plate") && Shut("z1_bars"));
            yield return Stand("west", 208, 190, Facing.Up);
            yield return Asleep(true);
            Check($"asleep, the stone has never moved ({Vector2.Distance(d1.prop.basePos, d1.Home):0.0}), and the one he moved is nothing to him", d1.prop.basePos == d1.Home && !Solids.Blocks(new Rect(w1.prop.basePos + new Vector2(-0.2f, 0.2f), new Vector2(0.4f, 0.2f)), w1.prop.basePos));
            yield return t.Shot("p11-asleep", 0.3f);
            yield return Stones.Push("z1_block_d", "4E 2N", Trouble);
            Check("and it goes on the second", d1.Seated && Story.Has("on_z1_plate2"));
            yield return Until(() => !Shut("z1_bars"), 6f);
            Check("the bars go up", !Shut("z1_bars"));
            yield return Scene();
            yield return t.Shot("p12-both-asleep", 0.4f);
            yield return Asleep(false);
            Check("awake again, both buttons are still down", Plate.Of(Map.Current.Find("z1_plate")).Depth == 3 && Plate.Of(Map.Current.Find("z1_plate2")).Depth == 3);
            yield return t.Shot("p13-both-awake", 0.4f);

            // ================================================================== the west light: the moon round a corner
            yield return Enter("zig_hi", "south");
            yield return Stand("west", 312, 166, Facing.Left);
            var m1 = Stone.Of(Map.Current.Find("zh_m1")); var m2 = Stone.Of(Map.Current.Find("zh_m2"));
            Check("the west light has two mirrors", m1 && m2 && m1.Mirror == 1 && m2.Mirror == -1);
            yield return Shield(Facing.Up, () => false, 1.0f);
            yield return t.Shot("p20-the-moon-in-a-shield", 0.05f);
            Controls.FakeHold = null;
            Check("on its own, the moon does not get round the wall", !Story.Has("on_zh_d1"));
            yield return new WaitForSeconds(0.3f);
            // the first one into the moon's way, the second under the sun
            yield return Stones.Push("zh_m1", "2E 2N", Trouble);
            yield return Stones.Push("zh_m2", "3W 3N", Trouble);
            p.pos = m1.prop.basePos + new Vector2(0, -0.4f); p.Face(Facing.Up);
            yield return new WaitForSeconds(0.25f);
            Check($"in front of a mirror the button says Turn ({p.Action})", p.Action == Player.Act.Turn);
            Controls.FakePress = Controls.Interact;
            yield return new WaitForSeconds(0.5f);
            Check($"he turns it ({m1.Mirror})", m1.Mirror == -1);
            yield return Stand("west", 312, 166, Facing.Up);
            yield return Shield(Facing.Up, () => Story.Has("on_zh_d1"), 0.45f);
            yield return t.Shot("p21-round-two-corners", 0.02f);
            yield return Shield(Facing.Up, () => Story.Has("on_zh_d1"), 3f);
            Check("up off the shield, round the first mirror, round the second, and the sun is lit", Story.Has("on_zh_d1"));
            yield return t.Shot("p22-the-sun-lit", 0.4f);
            Controls.FakeHold = null;
            yield return new WaitForSeconds(0.4f);

            // ================================================================== the king's sky: three stars
            yield return Enter("tomb_1", "south");
            yield return Stand("sky", 208, 80, Facing.Down);
            yield return t.Shot("p30-the-kings-sky", 0.4f);
            var s0 = Stone.Of(Map.Current.Find("t1_stone0")); var s1 = Stone.Of(Map.Current.Find("t1_stone1")); var s2 = Stone.Of(Map.Current.Find("t1_stone2"));
            Check("three loose stars, and a grille", s0 && s1 && s2 && s0.Glides && s1.Glides && s2.Glides && Shut("t1_skybars"));
            // out through the door is not a way for a star
            yield return Stones.Push("t1_stone0", "N", Trouble);
            Check($"a push, and the first goes up the post of the bed to its place ({s0.Seated})", s0.Seated && Story.Has("on_t1_star0"));
            p.pos = s1.prop.basePos + new Vector2(0, 1.0f); p.Face(Facing.Down);
            Controls.Fake = Vector2.down;
            yield return Until(() => s1.Moving, 1.5f);
            Controls.Fake = Vector2.zero;
            yield return Until(() => !s1.Moving, 3f);
            Check($"the second stops at a star that is fixed ({(s1.prop.basePos - s1.Home).y:0.0})", Mathf.Abs((s1.prop.basePos - s1.Home).y + 1f) < 0.05f);
            yield return Stones.Push("t1_stone1", "W", Trouble);
            Check("and then goes west into the pillow", s1.Seated && Story.Has("on_t1_star1"));
            yield return Stones.Push("t1_stone2", "N E S", Trouble);
            // the long one, caught on its way
            p.pos = s2.prop.basePos + new Vector2(-0.95f, 0.36f); p.Face(Facing.Right);
            Controls.Fake = Vector2.right;
            yield return Until(() => s2.Moving, 1.5f);
            Controls.Fake = Vector2.zero;
            yield return Until(() => s2.prop.basePos.x > InRoom("sky", 206, 0).x, 3f);
            yield return t.Shot("p31-a-star-falling", 0f);
            yield return Until(() => !s2.Moving, 3f);
            Check("the third goes round by the first, and the whole way across the sky to the foot of the bed", s2.Seated && Story.Has("on_t1_star2"));
            Check("the bed is not made until the light has been all along it", Shut("t1_skybars") && !Story.Has("on_t1_sky"));
            yield return new WaitForSeconds(1.1f);
            yield return t.Shot("p32-the-bed-lighting-up", 0f);
            yield return Until(() => !Shut("t1_skybars"), 8f);
            Check("then the constellation burns from end to end, and the grille goes up", Story.Has("on_t1_sky") && !Shut("t1_skybars"));
            yield return Scene();
            yield return t.Shot("p33-the-bed", 0.6f);
            yield return Enter("tomb_1", "south");
            yield return Stand("sky", 208, 80, Facing.Down);
            Check("another night: it still burns", Inlay.Far("t1_star0+t1_star1+t1_star2") >= 1f && !Shut("t1_skybars") && Stone.Of(Map.Current.Find("t1_stone2")).Seated);
            yield return t.Shot("p34-another-night", 0.4f);
            t.Note(bad == 0 ? "RESULT all good" : $"RESULT {bad} bad");
        }
    }
}
