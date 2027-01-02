// The Tock's foundry got going again, from the beach to the oldest drawing in the world, by his own feet and hands:  -wfScene tock
//   the kid on the sand (three turns in a row, and not two and a wait); the door, which wants the same; the boiler; the clock; the belt that goes the
//   wrong way; the flues, over and back on the steam; the guard, who go as far as they are wound; the runner who wants oil; the springs; the Governor; the chute; a spring in his shield.
// Then another night: everything that was got going still goes, and everybody has a second thing to say; asleep, he finds none of them there.
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public static class TockTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["tock"] = Run;

        static readonly string[] All =
        {
            "tock_pip", "tock_bolt", "tock_bellows", "tock_cinder", "tock_skip", "tock_quarter", "tock_penny", "tock_washer", "tock_gasket",
            "tock_clank", "tock_rivet", "tock_plate", "tock_zip", "tock_governor",
        };

        static Npc Who(string id) { foreach (var n in Npc.All) if (n && n.id == id) return n; return null; }
        static bool Wound(string id) => Story.Has("wound_" + id);

        static IEnumerator Out()
        {
            float w = 0;
            while (Story.I.Running && w < 60f)
            {
                w += Time.unscaledDeltaTime;
                Controls.FakePress = DialogueBox.I && DialogueBox.I.Busy ? Controls.Interact : null;
                yield return null;
            }
            Controls.FakePress = null;
            if (Story.I.Running) Story.Abort();
            yield return null; yield return null;
        }

        static IEnumerator Scene(float atLeast = 0.4f, float atMost = 30f)
        {
            float w = 0;
            while ((w < atLeast || (Story.I && Story.I.Running) || Game.Busy || Rooms.Sliding) && w < atMost) { w += Time.deltaTime; yield return null; }
        }

        static IEnumerator Walk(Vector2 dir, float seconds, System.Func<bool> until = null, float settle = 0.3f)
        {
            var p = Player.I;
            for (float w = 0; w < seconds; w += Time.deltaTime)
            {
                Controls.Fake = p.state == Player.State.Free || p.state == Player.State.Rail ? dir : Vector2.zero;
                if (until != null && until()) break;
                yield return null;
            }
            Controls.Fake = Vector2.zero;
            yield return new WaitForSeconds(settle);
        }

        static void Set(Vector2 at, Facing f)
        {
            var p = Player.I;
            p.DropRail();
            p.pos = at;
            p.transform.position = new Vector3(at.x, at.y, 0);
            if (Rooms.I) Rooms.I.Jump(at);
            PixelView.I.SnapTo(at);
            p.Face(f);
            p.SetState(Player.State.Free, "idle");
        }

        static IEnumerator Stand(string room, float x, float y, Facing f = Facing.Up)
        {
            var r = Rooms.I ? Rooms.I.Find(room) : null;
            Set(r == null ? Player.I.pos : new Vector2(r.rect.xMin + x / 16f, r.rect.yMax - y / 16f), f);
            yield return Scene(0.5f);
        }

        /// <summary>He looks that way until the steam comes, and then until he is down again.</summary>
        static IEnumerator Flue(Facing way)
        {
            var p = Player.I; float w = 0;
            p.Face(way);
            while (p.state != Player.State.Held && w < 9f) { w += Time.deltaTime; yield return null; }
            while (p.state == Player.State.Held && w < 12f) { w += Time.deltaTime; yield return null; }
            yield return new WaitForSeconds(0.1f);
        }

        /// <summary>He goes up to one of them and presses the button, so many times, so far apart.</summary>
        static IEnumerator Press(string id, int times = 1, float apart = 0.45f, bool hear = true)
        {
            var n = Who(id);
            if (!n) yield break;
            Set(n.pos + new Vector2(0, -0.8f), Facing.Up);
            yield return null; yield return null;
            for (int i = 0; i < times; i++)
            {
                for (float w = 0; w < 1.5f && (Story.I.Running || Player.I.state != Player.State.Free); w += Time.deltaTime)
                {
                    if (DialogueBox.I && DialogueBox.I.Busy) { if (!hear) break; yield return Out(); }
                    yield return null;
                }
                Controls.FakePress = Controls.Interact; yield return null; Controls.FakePress = null;
                float until = Time.time + apart;
                while (Time.time < until) yield return null;
            }
            if (hear) yield return Out();
        }

        static IEnumerator Talk(string id, System.Action<bool> done = null)
        {
            bool said = false;
            var n = Who(id);
            if (n)
            {
                Set(n.pos + new Vector2(0, -0.8f), Facing.Up);
                yield return null; yield return null;
                Controls.FakePress = Controls.Interact; yield return null; Controls.FakePress = null;
                for (float w = 0; w < 0.8f && !said; w += Time.deltaTime) { said = DialogueBox.I && DialogueBox.I.Busy; yield return null; }
            }
            yield return Out();
            done?.Invoke(said);
        }

        /// <summary>The same with a thing that is not one of them: a key on a post, a crank.</summary>
        static IEnumerator Hands(string prop, int times, float apart = 0.45f)
        {
            var pr = Map.Current.Find(prop);
            if (!pr) yield break;
            Set(pr.basePos + new Vector2(0, -0.7f), Facing.Up);
            yield return null; yield return null;
            for (int i = 0; i < times; i++)
            {
                Controls.FakePress = Controls.Interact; yield return null; Controls.FakePress = null;
                float until = Time.time + apart;
                while (Time.time < until) yield return null;
            }
        }

        /// <summary>The Wakefire, held out.</summary>
        static IEnumerator Flame()
        {
            for (float w = 0; w < 2f && Player.I.state != Player.State.Free; w += Time.deltaTime) yield return null;
            Items.Choose("wakefire");
            Controls.FakePress = Controls.Item; yield return null; Controls.FakePress = null;
            yield return new WaitForSeconds(0.9f);
            yield return Out();
            yield return Scene(0.3f);
        }

        static float X(string room) { var r = Rooms.I.Find(room); return (Player.I.pos.x - r.rect.xMin) * 16f; }
        static float Y(string room) { var r = Rooms.I.Find(room); return (r.rect.yMax - Player.I.pos.y) * 16f; }
        static bool In(string room) => Rooms.I && Rooms.I.current != null && Rooms.I.current.id == room;
        static float Px(Prop p, string room) { var r = Rooms.I.Find(room); return (p.basePos.x - r.rect.xMin) * 16f; }

        static IEnumerator Run(AutoTest t)
        {
            int bad = 0;
            void Check(string what, bool ok) { t.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }
            int errors = 0;
            void Heard(string msg, string trace, LogType type) { if (type == LogType.Exception || type == LogType.Error) errors++; }
            Application.logMessageReceived += Heard;
            DialogueBox.AutoAdvance = 0.1f;
            Save.ClearAll(); Save.Use(0);
            Game.I.Begin(false);
            Story.Abort();
            Story.GiveKit();
            Story.KidRuns = 9999f;
            var p = Player.I;
            bool said = false;
            void Said(bool b) => said = b;

            // ------------------------------------------------ the beach: a kid who has stopped, and a door that has
            yield return SeaTest.Enter("cliffs", "tk_beach");
            Dream.I.SetInstant(false);
            yield return new WaitForSeconds(0.3f);
            foreach (var e in new List<Enemy>(Enemy.All)) if (e) Object.Destroy(e.gameObject);          // (the crabs have their own test)
            yield return null;
            Check($"he is set down before their door, on the beach: {Game.I.CurrentMap}", Game.I.CurrentMap == "cliffs" && Vector2.Distance(p.pos, Map.ToWorld(318, 426)) < 0.6f);
            yield return Walk(Vector2.up, 1.5f);
            Check("the door is shut: he walks against it", Game.I.CurrentMap == "cliffs");
            p.Face(Facing.Up); yield return null; yield return null;
            Controls.FakePress = Controls.Interact; yield return null; Controls.FakePress = null;
            yield return new WaitForSeconds(0.3f);
            Check("what is cut into its rim can be read", DialogueBox.I && DialogueBox.I.Busy);
            yield return Out();
            var bob = Who("tock_bobbin");
            Check("a kid stands on the sand, and it has stopped", bob && bob.Present && !Wound("tock_bobbin") && bob.anim.anim == "still");
            yield return t.Shot("tock_beach", 0.3f);
            Set(bob.pos + new Vector2(0, -0.8f), Facing.Up); yield return null; yield return null;
            Check($"the button says what his hands would do: {p.Action}", p.Action == Player.Act.Turn);
            yield return Press("tock_bobbin", 1, 0.3f);                                        // (the first time there is something to say about it)
            yield return new WaitForSeconds(3.4f);
            yield return Press("tock_bobbin", 2, 0.45f);
            yield return new WaitForSeconds(3.4f);
            Check("two turns and a wait: it has not started", !Wound("tock_bobbin"));
            yield return Press("tock_bobbin", 3, 0.45f);
            Check($"three in a row: it goes ({bob.anim.anim})", Wound("tock_bobbin") && bob.anim.anim != "still");
            Check($"and now the button talks to it: {p.Action}", p.Action == Player.Act.Talk);
            var b0 = bob.pos; p.pos = Map.ToWorld(318, 428);
            yield return new WaitForSeconds(4f);
            Check($"it runs: {Vector2.Distance(bob.pos, b0):0.0} tiles from where it stood", Vector2.Distance(bob.pos, b0) > 0.8f || bob.anim.anim == "walk");
            yield return Talk("tock_bobbin", Said);
            Check("it says what the door wants", said);

            // its three turns run down again, and it asks for three more, as loudly as it can
            Story.KidRuns = 1f; Story.I.KidsAgain();
            p.pos = bob.pos + new Vector2(-2.6f, 0);
            for (float w = 0; w < 9f && !Story.Has("tock_kid_asks"); w += Time.deltaTime) yield return null;
            Check($"its spring runs down in the middle of a step, and it asks for three turns ({bob.anim.anim})", Story.Has("tock_kid_asks") && bob.anim.anim == "still");
            yield return new WaitForSeconds(0.4f); yield return t.Shot("tock_three_turns", 0f); yield return Out();
            Story.KidRuns = 9999f;
            yield return Press("tock_bobbin", 3, 0.45f);
            Check($"three turns: it is off again ({bob.anim.anim}, {Story.Count("tock_kids_wound")})", Story.Count("tock_kids_wound") == 1 && bob.anim.anim != "still");

            var key = Map.Current.Find("tk_door"); var kw = Works.Of(key);
            Set(key.basePos + new Vector2(0, -0.7f), Facing.Up); yield return null; yield return null;
            Check($"at the key the button says: {p.Action}", p.Action == Player.Act.Turn);
            yield return Hands("tk_door", 2);
            int had = kw.Turns;
            yield return new WaitForSeconds(3.2f);
            Check($"two turns of it ({had}) and a wait: it has run down again ({kw.Turns})", had == 2 && kw.Turns == 0 && !Story.Has("on_tk_door"));
            yield return Hands("tk_door", 3);
            Check("three in a row: it runs the rest of the way by itself", Story.Has("on_tk_door"));
            yield return Scene(0.8f); yield return Out();
            yield return t.Shot("tock_door_open", 0.3f);
            Set(Map.ToWorld(318, 428), Facing.Up);
            yield return Walk(Vector2.up, 4f, () => Game.I.CurrentMap == "tock_in", 0.2f);
            yield return Scene(1.2f);
            Check($"the door has gone up, and he walks in: {Game.I.CurrentMap}", Game.I.CurrentMap == "tock_in" && In("tk_hall"));
            Check($"on a save the place has a name of its own: {Places.Name("tock_in")}", Places.Own("tock_in") && Places.Name("tock_in") == "The Works");
            Check($"the place has a tune of its own ({JsonUtility.FromJson<MapJson>(Resources.Load<TextAsset>("Maps/tock_in").text).music}), and the dream the same minute of it ({Resources.Load<AudioClip>("Music/tock").length:0.0} s)", JsonUtility.FromJson<MapJson>(Resources.Load<TextAsset>("Maps/tock_in").text).music == "tock" && Resources.Load<AudioClip>("Music/tock").samples == Resources.Load<AudioClip>("Music/tock_dream").samples);

            // ------------------------------------------------ everybody is there, and everybody has stopped
            int there = 0, still = 0;
            foreach (var id in All) { var n = Who(id); if (n) { there++; if (n.anim.anim == "still") still++; } }
            Check($"all {All.Length} of them are there: {there}; stopped: {still} (all but the oldest)", there == All.Length && still == All.Length - 1);
            yield return Stand("tk_hall", 210, 130);
            yield return t.Shot("tock_hall_cold", 0.3f);
            foreach (var id in new[] { "tock_pip", "tock_bolt" }) { yield return Press(id, 3); Check($"{id} goes", Wound(id)); }

            // ------------------------------------------------ the Foundry Floor: nothing goes, and nothing east of it can be got to
            yield return Stand("tk_hall", 380, 128);
            yield return Walk(Vector2.right, 5f, () => In("tk_floor"));
            yield return Scene(0.8f);
            Check("he walks through to the Foundry Floor", In("tk_floor"));
            yield return Stand("tk_floor", 370, 128);
            yield return Walk(Vector2.right, 2f);
            Check($"the gate to the belts is down while the boiler is out: he is at {X("tk_floor"):0}", In("tk_floor"));
            yield return Stand("tk_floor", 200, 140);
            yield return t.Shot("tock_floor_cold", 0.3f);
            yield return Talk("tock_bellows", Said);
            Check("the smith has no key: what he wants is said", said && !Wound("tock_bellows"));
            yield return Flame();
            Check("the Wakefire held to his grate: he goes", Wound("tock_bellows") && Who("tock_bellows").GetComponentInChildren<LightBlob>());
            yield return Press("tock_cinder"); Set(Who("tock_cinder").pos + new Vector2(0, -0.8f), Facing.Up); yield return null; yield return null;
            yield return Flame();
            Check("and so does the other one", Wound("tock_cinder"));
            var gears = new List<Works>(); foreach (var w in Works.All) if (w && w.prop.Kind == "works") gears.Add(w);
            Set(Map.Current.Find("tk_boiler").basePos + new Vector2(0, -0.9f), Facing.Up); yield return null; yield return null;
            yield return Flame();
            yield return Scene(0.5f); yield return Out();
            Check("the Wakefire held to the boiler's fire door: steam", Story.Has("tk_steam"));
            var looks = new Dictionary<Works, int>(); foreach (var w in gears) looks[w] = w.Shown;
            yield return new WaitForSeconds(0.35f);
            int going = 0; foreach (var w in gears) if (w.Shown != looks[w]) going++;
            Check($"every machine in the cliff goes: {going} of {gears.Count}", gears.Count > 4 && going == gears.Count);
            yield return Stand("tk_floor", 200, 140);
            yield return t.Shot("tock_floor_going", 0.3f);
            yield return Press("tock_skip", 3);
            Check("the runner on the floor goes", Wound("tock_skip"));
            yield return Talk("tock_bellows", Said);
            Check("the smith says where to go and what to bring", said);

            // ------------------------------------------------ the Counting House, and an hour there isn't
            yield return Stand("tk_floor", 208, 90);
            yield return Walk(Vector2.up, 4f, () => In("tk_count"));
            yield return Scene(0.8f);
            Check("the stair goes up to the Counting House", In("tk_count"));
            yield return Press("tock_quarter", 3); yield return Press("tock_penny", 3);
            Check("both of its clerks go", Wound("tock_quarter") && Wound("tock_penny"));
            yield return Talk("tock_quarter", Said);
            yield return Stand("tk_count", 208, 120);
            yield return t.Shot("tock_counting_house", 0.3f);
            Check($"the clock's hands stand where they were leaned on: {Works.HandAt("tk_hand_long")} and {Works.HandAt("tk_hand_short")}", Works.HandAt("tk_hand_long") == 3 && Works.HandAt("tk_hand_short") == 5);
            yield return Hands("tk_crank_long", 4);
            Check($"four turns of the red crank: {Works.HandAt("tk_hand_long")}", Works.HandAt("tk_hand_long") == 7 && !Story.Has("tk_clock_right"));
            yield return Hands("tk_crank_short", 4);
            yield return Scene(1f, 3f); yield return Out(); yield return Scene(0.5f); yield return Out();
            Check($"four of the dark one ({Works.HandAt("tk_hand_short")}): the clock is right, and it strikes", Story.Has("tk_clock_right"));
            Check($"and it is worth a can of the good oil: {Items.Find("tock").Name}", Story.Has("tock_oil") && Items.Find("tock").have() && Items.Find("tock").Art == "tock_oil");
            yield return Stand("tk_count", 208, 120);
            yield return t.Shot("tock_clock_right", 0.3f);
            yield return Hands("tk_crank_long", 1);
            Check("set once, it is not set again", Works.HandAt("tk_hand_long") == 7);

            // ------------------------------------------------ the Flues: left, up, left, left, down, left, and on the fourth beat every time
            yield return Stand("tk_count", 60, 128);
            yield return Walk(Vector2.left, 5f, () => In("tk_flues"));
            yield return Scene(0.8f);
            Check("west of the Counting House are the Flues", In("tk_flues"));
            {
                const string F = "tk_flues";
                System.Func<float, float, bool> stands = (x, y) => p.state == Player.State.Free && Mathf.Abs(X(F) - x) < 4f && Mathf.Abs(Y(F) - y) < 4f;
                Story.Clear("tk_steam"); yield return Stand(F, 368, 133, Facing.Left);
                yield return new WaitForSeconds(5f);
                Check($"no steam, no jump: {X(F):0}", stands(368, 133));
                // (and with the stick held every way there is, nobody walks off a chimney)
                int off = 0; int life0 = p.health.hp;
                foreach (var d in new[] { Vector2.left, Vector2.up, Vector2.right, Vector2.down, new Vector2(-0.7f, -0.7f), new Vector2(0.7f, 0.7f) })
                {
                    yield return Stand(F, 304, 133, Facing.Left);
                    yield return Walk(d, 1f, null, 0.1f);
                    if (!In(F) || Mathf.Abs(X(F) - 304f) > 13f || Y(F) < 120f || Y(F) > 145f || p.health.hp != life0) { off++; t.Note($"     {d}: {X(F):0} {Y(F):0}, life {p.health.hp} of {life0}"); }
                }
                Check($"he can lean any way he likes up there: off it {off} times of 6", off == 0);
                Story.Set("tk_steam");
                yield return Stand(F, 368, 133, Facing.Left);
                yield return t.Shot("tock_flues", 0.2f);
                yield return Flue(Facing.Left);
                Check($"he looks left, and the steam puts him down on the first chimney: {X(F):0} {Y(F):0}", stands(304, 133));
                p.Face(Facing.Left); for (float w = 0; w < 6f && p.state != Player.State.Held; w += Time.deltaTime) yield return null;
                yield return t.Shot("tock_flues_steam", 0.14f);
                for (float w = 0; w < 3f && p.state == Player.State.Held; w += Time.deltaTime) yield return null;
                yield return new WaitForSeconds(0.1f);
                Check($"there is no other that way: up, and down where he was: {X(F):0} {Y(F):0}", stands(304, 133));
                int wrong = 0;
                foreach (var (way, x, y) in new[] { (Facing.Up, 304, 77), (Facing.Left, 240, 77) }) { yield return Flue(way); if (!stands(x, y)) { wrong++; t.Note($"     {way}: {X(F):0} {Y(F):0}, not {x} {y}"); } }
                yield return Walk(Vector2.up, 0.5f, null, 0.1f); p.Face(Facing.Up); yield return null; bool read = false;
                Controls.FakePress = Controls.Interact; yield return null; Controls.FakePress = null;
                for (float w = 0; w < 0.8f && !read; w += Time.deltaTime) { read = DialogueBox.I && DialogueBox.I.Busy; yield return null; }
                yield return Out();
                Check("from the middle one he can read what it says on the pipes", read);
                foreach (var (way, x, y) in new[] { (Facing.Left, 176, 77), (Facing.Down, 176, 133), (Facing.Left, 112, 133) }) { yield return Flue(way); if (!stands(x, y)) { wrong++; t.Note($"     {way}: {X(F):0} {Y(F):0}, not {x} {y}"); } }
                Check($"up, left, left, down, left: over, with {wrong} landings wrong, and nothing broken: life {p.health.hp} of {life0}", wrong == 0 && p.health.hp == life0);
                yield return t.Shot("tock_flues_far", 0.2f);
                int v0 = Story.Count("vessels"); var chest = Map.Current.Find("tk_flues");
                Set(chest.basePos + new Vector2(0, -0.7f), Facing.Up); yield return null; yield return null;
                Controls.FakePress = Controls.Interact; yield return null; Controls.FakePress = null;
                yield return Scene(1.2f, 4f); yield return Out();
                Check($"and the chest over there has a flame vessel in it: {Story.Count("vessels")}, before {v0}", Story.Count("vessels") == v0 + 1);
                yield return Stand(F, 112, 133, Facing.Right);
                foreach (var (way, x, y) in new[] { (Facing.Right, 176, 133), (Facing.Up, 176, 77), (Facing.Right, 240, 77), (Facing.Right, 304, 77), (Facing.Down, 304, 133), (Facing.Right, 368, 133) })
                { yield return Flue(way); if (!stands(x, y)) { wrong++; t.Note($"     {way}: {X(F):0} {Y(F):0}, not {x} {y}"); } }
                Check($"and back the same way, {wrong} landings wrong", wrong == 0);
                yield return Walk(Vector2.right, 5f, () => In("tk_count"));
                Check("and out again, on his feet", In("tk_count"));
            }

            // ------------------------------------------------ the Belt Room: it goes the wrong way very well
            yield return Stand("tk_floor", 370, 128);
            yield return Walk(Vector2.right, 5f, () => In("tk_belts"));
            yield return Scene(0.8f);
            Check("with steam up the gate has gone, and he walks through to the belts", In("tk_belts"));
            foreach (var id in new[] { "tock_washer", "tock_gasket" }) { yield return Press(id, 3); Check($"{id} goes", Wound(id)); }
            var weight = Map.Current.Find("tk_weight"); var stone = Stone.Of(weight);
            yield return Stand("tk_belts", 112, 100);
            yield return t.Shot("tock_belts", 0.3f);
            yield return Stand("tk_belts", 210, 100);
            float x0 = X("tk_belts");
            yield return new WaitForSeconds(0.8f);
            Check($"standing on it he goes with it, west: from {x0:0} to {X("tk_belts"):0}", X("tk_belts") < x0 - 14f);
            yield return Stand("tk_belts", 200, 100);
            yield return Walk(Vector2.up, 0.4f, null, 0f);
            Check($"off its side is the drop, and he does not step into it: {Y("tk_belts"):0} down the room, the belt is 80 to 112", Y("tk_belts") > 79f && Y("tk_belts") < 113f);
            // the weight, leaned on with all he has, against it
            yield return Stand("tk_belts", 72, 108, Facing.Right);
            yield return Walk(Vector2.right, 6f, null, 0f);
            float far = Px(weight, "tk_belts");
            yield return Stand("tk_belts", 70, 150);
            yield return new WaitForSeconds(2.5f);
            Check($"he cannot push the weight against it: it got to {far:0} (the belt begins at 128), and came back to {Px(weight, "tk_belts"):0}", far < 145f && Px(weight, "tk_belts") < 129f && !stone.Seated);
            yield return Stand("tk_belts", 112, 92);
            yield return Walk(Vector2.right, 8f, () => X("tk_belts") > 300f);
            Check($"he walks over it himself, the other way: {X("tk_belts"):0}", X("tk_belts") > 290f);
            yield return Hands("tk_crank_belt", 1, 0.8f);
            Check("a turn of the crank: it goes the other way", Story.Has("on_tk_belt"));
            yield return Stand("tk_belts", 300, 92);
            yield return Walk(Vector2.left, 8f, () => X("tk_belts") < 116f);
            Check($"and he walks back: {X("tk_belts"):0}", X("tk_belts") < 128f);
            int cells = Mathf.RoundToInt((136f - Px(weight, "tk_belts")) / 16f);
            for (int i = 0; i < 4 && Px(weight, "tk_belts") < 127f; i++) yield return Stones.Push("tk_weight", "1E");
            yield return Stand("tk_belts", 70, 150);
            bool shot = false;
            for (float w = 0; w < 14f && !stone.Seated; w += Time.deltaTime)
            {
                if (!shot && Px(weight, "tk_belts") > 200f) { shot = true; yield return Stand("tk_belts", 112, 92); yield return t.Shot("tock_weight_rides", 0f); }
                yield return null;
            }
            Check($"the weight rides over by itself and sits on the plate ({cells} pushes)", stone.Seated && Story.Has("on_tk_scale"));
            yield return Scene(0.6f); yield return Out();

            // ------------------------------------------------ the Guardroom: one turn, one plate of the floor
            yield return Stand("tk_belts", 370, 128);
            yield return Walk(Vector2.right, 5f, () => In("tk_guard"));
            yield return Scene(0.8f);
            Check("the gate has gone up, and he walks through to the guard", In("tk_guard"));
            yield return Stand("tk_guard", 60, 128);
            yield return t.Shot("tock_guard", 0.3f);
            yield return Stand("tk_guard", 208, 96);
            yield return Walk(Vector2.up, 2f);
            Check($"the grille keeps him from the stair: {Y("tk_guard"):0} down the room", In("tk_guard") && Y("tk_guard") > 60f);
            var plate = Who("tock_plate"); float from = plate.pos.x;
            yield return Press("tock_plate", 1, 0.3f); yield return new WaitForSeconds(1.8f);       // (the first time there is something to say about it)
            for (float w = 0; w < 20f && plate.anim.anim == "walk"; w += Time.deltaTime) yield return null;
            Check($"one turn: it goes one plate of the floor and stops: {(plate.pos.x - from) * 16f:0} pixels", Mathf.Abs(plate.pos.x - from - 2f) < 0.05f && plate.anim.anim == "still");
            Set(Map.ToWorld(3 * 416 + 60, 2 * 224 + 128), Facing.Right);
            yield return Press("tock_plate", 9, 0.4f, false);
            Set(Map.ToWorld(3 * 416 + 60, 2 * 224 + 128), Facing.Right);
            yield return new WaitForSeconds(1.6f);
            float most = 0;
            for (float w = 0; w < 40f && plate.anim.anim == "walk"; w += Time.deltaTime) { most = Mathf.Max(most, plate.pos.x - from); yield return null; }
            Check($"too many: it goes to the wall ({most * 16f:0}) and back to where it began ({(plate.pos.x - from) * 16f:0})", most > 15f && Mathf.Abs(plate.pos.x - from) < 0.05f);
            foreach (var (id, turns) in new[] { ("tock_clank", 4), ("tock_rivet", 2), ("tock_plate", 6) })
            {
                var g = Who(id);
                yield return Press(id, turns, 0.4f, false);
                Set(Map.ToWorld(3 * 416 + 60, 2 * 224 + 128), Facing.Right);
                yield return new WaitForSeconds(1.6f);
                for (float w = 0; w < 20f && g.anim.anim == "walk"; w += Time.deltaTime) yield return null;
                if (id == "tock_rivet") yield return t.Shot("tock_guard_two", 0.1f);
            }
            yield return Scene(0.6f, 4f); yield return Out(); yield return Scene(0.5f); yield return Out();
            int lit = 0; foreach (var w in Works.All) if (w && w.prop.Kind == "mark" && w.Shown == 1) lit++;
            Check($"each so many turns as there are plates: all three on their marks ({lit} lit)", Story.Has("tk_parade_done") && lit == 3);
            yield return t.Shot("tock_parade", 0.2f);
            yield return Stand("tk_guard", 208, 96);
            yield return Walk(Vector2.up, 4f, () => In("tk_shaft"));
            yield return Scene(0.8f);
            Check("the grille is up, and the stair goes to the Shaft", In("tk_shaft"));

            // ------------------------------------------------ the Shaft: a runner who wants oil, and the only way over
            Story.Clear("tock_oil");
            yield return Talk("tock_zip", Said);
            Check("without oil he can only be looked at", said && !Wound("tock_zip"));
            yield return Stand("tk_shaft", 338, 116);
            yield return new WaitForSeconds(0.8f);
            Check($"and the pads do nothing: {X("tk_shaft"):0}", X("tk_shaft") > 325f);
            Story.Set("tock_oil");
            yield return Talk("tock_zip", Said);
            Check($"two coats of it: he goes, and his pads are set (in the pack now: {(Items.Find("tock").have() ? Items.Find("tock").Name : "nothing of theirs")})", Wound("tock_zip") && Story.Has("tk_springs") && !Story.Has("tock_oil"));
            yield return Stand("tk_shaft", 352, 140);
            yield return t.Shot("tock_shaft", 0.3f);
            int hp = p.health.hp;
            Set(Map.ToWorld(3 * 416 + 352, 116), Facing.Left);
            yield return Walk(Vector2.left, 3f, () => p.Aloft, 0f);
            for (float w = 0; w < 0.35f; w += Time.deltaTime) yield return null;
            yield return t.Shot("tock_in_the_air", 0f);
            for (float w = 0; w < 4f && p.state != Player.State.Free; w += Time.deltaTime) yield return null;
            Check($"he walks onto the first and is thrown to the pillar: {X("tk_shaft"):0} {Y("tk_shaft"):0}", Mathf.Abs(X("tk_shaft") - 224f) < 3f && Mathf.Abs(Y("tk_shaft") - 126f) < 3f);
            yield return Walk(Vector2.left, 3f, () => p.Aloft, 0f);
            for (float w = 0; w < 4f && p.state != Player.State.Free; w += Time.deltaTime) yield return null;
            yield return new WaitForSeconds(0.3f);
            Check($"and from there to the far side, with nothing broken: {X("tk_shaft"):0}, life {p.health.hp} of {hp}", X("tk_shaft") < 100f && p.health.hp == hp);
            // ...and back the same way
            Set(Map.ToWorld(3 * 416 + 100, 108), Facing.Up);
            yield return Walk(Vector2.up, 2f, () => p.Aloft, 0f);
            for (float w = 0; w < 4f && p.state != Player.State.Free; w += Time.deltaTime) yield return null;
            Check($"back onto the pillar: {X("tk_shaft"):0} {Y("tk_shaft"):0}", Mathf.Abs(X("tk_shaft") - 212f) < 3f);
            yield return Walk(Vector2.right, 2f, () => p.Aloft, 0f);
            for (float w = 0; w < 4f && p.state != Player.State.Free; w += Time.deltaTime) yield return null;
            Check($"and back to the stair side: {X("tk_shaft"):0}", X("tk_shaft") > 330f);

            // ------------------------------------------------ the Drawing Loft
            yield return Stand("tk_shaft", 60, 128);
            yield return Walk(Vector2.left, 5f, () => In("tk_loft"));
            yield return Scene(0.8f);
            Check("west of the Shaft is the Drawing Loft", In("tk_loft"));
            yield return Stand("tk_loft", 208, 150);
            yield return t.Shot("tock_loft", 0.3f);
            yield return Talk("tock_governor", Said);
            Check("the oldest of them never stopped: he speaks", said && !Story.Has("tock_plan"));
            yield return Talk("tock_governor", Said); yield return Out();
            Check($"and gives him a drawing: {Items.Find("tock").Name}", Story.Has("tock_plan") && Items.Find("tock").Art == "tock_plan");
            yield return Stand("tk_loft", 340, 166);
            yield return Walk(Vector2.up, 4f, () => In("tk_floor"));
            yield return Scene(1f);
            Check("the chute goes straight back down to the Foundry Floor", In("tk_floor"));

            // ------------------------------------------------ a spring in a shield
            Story.Clear("item_shield"); Story.Clear("vell_bentkey");
            yield return Talk("tock_bellows", Said);
            Check("no shield: he says so, and makes nothing", said && !Story.Has("item_sprung"));
            Story.Set("item_shield"); Story.I.ApplyItems();
            yield return Talk("tock_bellows", Said);
            Check("no key of the hooded people's: he says what he wants it for", said && !Story.Has("item_sprung") && Story.Has("tock_plan"));
            Story.Set("vell_bentkey");
            yield return Talk("tock_bellows", Said); yield return Out();
            Check($"with all three he makes it, and gives the key back: {Items.Find("shield").Name} (made {Story.Has("item_sprung")}, drawing left {Story.Has("tock_plan")}, key {Story.Has("vell_bentkey")})", Story.Has("item_sprung") && !Story.Has("tock_plan") && Story.Has("vell_bentkey") && Items.Find("shield").Name.StartsWith("Sprung"));
            {
                // what hits it goes back where it came from, and further than it used to: the shield up by the button, a crab's blow on the front of it
                float[] back = new float[2];
                for (int k = 0; k < 2; k++)
                {
                    if (k == 0) Story.Clear("item_sprung"); else Story.Set("item_sprung");
                    yield return Stand("tk_floor", 180, 150, Facing.Right);
                    var foe = Crab.Spawn(p.pos + new Vector2(1.1f, 0));
                    Controls.FakePress = Controls.Interact; Controls.FakeHold = Controls.Interact; yield return null; Controls.FakePress = null;
                    for (float w = 0; w < 0.6f && p.state != Player.State.Guard; w += Time.deltaTime) yield return null;
                    if (!foe || p.state != Player.State.Guard) { t.Note($"     the shield did not go up: {p.state}"); Controls.FakeHold = null; break; }
                    foe.pos = p.pos + new Vector2(1.1f, 0);
                    p.Face(Facing.Right); p.health.invulnerable = 0;
                    var f0 = foe.pos; int life = p.health.hp;
                    p.Hurt(new HitInfo { damage = 1, from = foe.pos, knockback = 4f, kind = HitKind.Slash, source = foe.gameObject });
                    for (float w = 0; w < 0.45f; w += Time.deltaTime) { back[k] = Mathf.Max(back[k], foe ? foe.pos.x - f0.x : 0); yield return null; }
                    Controls.FakeHold = null;
                    if (p.health.hp != life) back[k] = -1f;
                    if (foe) Object.Destroy(foe.gameObject);
                    yield return new WaitForSeconds(0.3f);
                }
                Check($"off the plain shield a crab went back {back[0]:0.0} tiles, off this one {back[1]:0.0}", back[0] > 0.3f && back[1] > back[0] * 1.5f);
            }

            // ------------------------------------------------ another night
            yield return SeaTest.Enter("tock_in", "tk_hall_in");
            Story.Abort();
            yield return Scene(0.6f);
            int up = 0; foreach (var id in All) { var n = Who(id); if (n && n.anim.anim != "still") up++; }
            Check($"another night: everybody still goes: {up} of {All.Length}", up == All.Length);
            var marks = 0; foreach (var w in Works.All) if (w && w.prop.Kind == "mark" && w.Shown == 1) marks++;
            weight = Map.Current.Find("tk_weight"); stone = Stone.Of(weight);
            Check($"the guard is on its marks ({marks}), the weight on its plate, the clock right ({Works.HandAt("tk_hand_long")}, {Works.HandAt("tk_hand_short")})",
                marks == 3 && stone.Seated && Works.HandAt("tk_hand_long") == 7 && Works.HandAt("tk_hand_short") == 1);
            Works belt = null; foreach (var w in Works.All) if (w && w.prop.Kind == "belt") belt = w;
            Check($"and the belt goes the way he turned it: {(belt ? belt.Going.x : 0)}", belt && belt.Going.x > 0);
            int spoke = 0;
            foreach (var id in All) { yield return Talk(id, Said); bool one = said; yield return Talk(id, Said); if (one && said) spoke++; }
            Check($"and every one of them still has something to say, twice: {spoke} of {All.Length}", spoke == All.Length);

            // ------------------------------------------------ and asleep
            Dream.I.Drowsiness = 1; Dream.I.Seconds = 9999; Dream.I.SetInstant(true); Story.I.ApplyItems();
            yield return new WaitForSeconds(0.5f);
            int dreams = 0; foreach (var id in All) { var n = Who(id); if (n && n.Present) dreams++; }
            Check($"it is not in anybody's dream: {dreams} of them there", dreams == 0);
            yield return Stand("tk_floor", 200, 140);
            yield return t.Shot("tock_floor_asleep", 0.3f);
            Dream.I.SetInstant(false); Story.I.ApplyItems();
            yield return new WaitForSeconds(0.3f);

            yield return Stand("tk_hall", 208, 180, Facing.Down);
            yield return Walk(Vector2.down, 4f, () => Game.I.CurrentMap == "cliffs", 0.2f);
            yield return Scene(1f);
            Check($"and out of the front door he is on the beach: {Game.I.CurrentMap}", Game.I.CurrentMap == "cliffs" && Vector2.Distance(p.pos, Map.ToWorld(318, 426)) < 1.5f);

            // ------------------------------------------------ what is said of a thing once it is done, whatever was done first
            {
                yield return SeaTest.Enter("tock_in", null);
                string told = ""; DialogueBox.Spoken = s => told += s;
                foreach (var id in new[] { "tock_bellows", "tock_cinder" }) { var n = Who(id); if (n) { Story.Run(Story.I.TockLit(n), n); yield return Out(); } }
                Check("neither smith asks for a boiler that is lit already", Story.Has("tk_steam") && told.Contains("Who lit my boiler?") && told.Contains("Somebody has.") && !told.Contains("LET MY BOILER OUT") && !told.Contains("Fire door."));
                told = ""; Prop face = null; foreach (var q in Map.Current.props) if (q && q.data != null && q.data.s == "tk_clock") face = q;
                if (face)
                {
                    Rooms.I.Jump(face.basePos + new Vector2(0, -0.9f)); Set(face.basePos + new Vector2(0, -0.9f), Facing.Up); yield return null; yield return null;
                    Controls.FakePress = Controls.Interact; yield return null; Controls.FakePress = null; yield return new WaitForSeconds(0.2f); yield return Out();
                }
                DialogueBox.Spoken = null;
                Check($"and the works' clock goes, once it is set: {told}", face && Story.Has("tk_clock_right") && told.Contains("You were."));
            }

            Application.logMessageReceived -= Heard;
            Check($"nothing went wrong on the way: {errors} errors", errors == 0);
            t.Note(bad == 0 ? "TOCK OK" : $"TOCK FAILED: {bad}");
        }
    }
}
