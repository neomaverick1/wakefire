// The Vell's home, walked into and looked at:  -wfScene vell
//   He stands before their door in the foot of the Lower Town's wall and walks up into it by his own feet; every one of them is there,
//   awake, and answers when spoken to (twice each: the second thing is not the first); the two on rounds go their rounds; asleep, he finds
//   nobody there (what does not sleep is in nobody's dream); each room is stood in and a picture taken of it; the grille of the sealed room
//   is down and the shop's door is locked; and he walks back out of their door into the orchard.
// And how their trust is earned, from the first asking to the last door, by his own feet and hands:  -wfScene velltrust
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public static class VellTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() { AutoTest.Scenes["vell"] = Run; AutoTest.Scenes["velltrust"] = Trust; }

        static readonly string[] All =
        {
            "vell_glim", "vell_mote", "vell_ward", "vell_pinch", "vell_round", "vell_flit", "vell_gloam", "vell_spark", "vell_fetch", "vell_umber", "vell_dusk", "vell_latch",
            "vell_bit", "vell_shank", "vell_tenor", "vell_treble", "vell_pearl", "vell_veil", "vell_hour", "vell_minute", "vell_wick",
        };
        // (a room, where he stands in it for its picture, in its own pixels)
        static readonly (string room, float x, float y)[] Stands =
        {
            ("vl_lane_w", 208, 130), ("vl_lane_m", 200, 128), ("vl_lane_e", 208, 130), ("vl_gate", 250, 128), ("vl_seal", 150, 140),
            ("vl_keys", 208, 150), ("vl_loft", 208, 150), ("vl_seer", 208, 160), ("vl_hour", 240, 150), ("vl_shop", 150, 160), ("vl_doors", 208, 160),
        };

        static Npc Who(string id) { foreach (var n in Npc.All) if (n && n.id == id) return n; return null; }

        /// <summary>Whatever is being said is heard to its end (a press finishes the page, the next one turns it).</summary>
        static IEnumerator Out()
        {
            float w = 0;
            while (Story.I.Running && w < 40f)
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

        static IEnumerator Stand(string room, float x, float y)
        {
            var r = Rooms.I ? Rooms.I.Find(room) : null;
            var p = Player.I;
            var at = r == null ? p.pos : new Vector2(r.rect.xMin + x / 16f, r.rect.yMax - y / 16f);
            p.DropRail();
            p.pos = at;
            p.transform.position = new Vector3(at.x, at.y, 0);
            if (Rooms.I) Rooms.I.Jump(at);
            PixelView.I.SnapTo(at);
            p.Face(Facing.Up);
            p.SetState(Player.State.Free, "idle");
            yield return Scene(0.5f);
        }

        static IEnumerator Asleep(bool yes)
        {
            if (yes) { Dream.I.Drowsiness = 1; Dream.I.Seconds = 9999; }
            Dream.I.SetInstant(yes);
            Story.I.ApplyItems();
            yield return new WaitForSeconds(0.3f);
        }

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
            var p = Player.I;

            // ---- their door, in the orchard under the old wall
            yield return SeaTest.Enter("lowtown", "lt_vell");
            yield return Asleep(false);
            Check($"he is set down before their door, in the Lower Town: {Game.I.CurrentMap}", Game.I.CurrentMap == "lowtown" && Vector2.Distance(p.pos, Map.ToWorld(132, 48)) < 1.2f);
            Check("their door is in the wall, and its board beside it", Map.Current.props.Exists(q => q && q.data != null && q.data.s == "lt_vell_door"));
            {
                var nook = Who("vell_nook");
                Check("one of them stands outside the door, awake, with its spark", nook && nook.Present && nook.GetComponentInChildren<LightBlob>());
                if (nook) { int c0 = Story.Count("vell_nook"); Story.Run(nook.talk(), nook); yield return Out(); Check("and answers when spoken to", Story.Count("vell_nook") == c0 + 1 && Story.Has("peek_vell_nook")); }
            }
            yield return t.Shot("vell_door", 0.3f);
            yield return Walk(Vector2.up, 4f, () => Game.I.CurrentMap == "vell_in", 0.2f);
            yield return Scene(1.2f);
            Check($"walking up into it takes him in: he is in {Game.I.CurrentMap}", Game.I.CurrentMap == "vell_in");
            Check($"and the place has a name of its own on a save: {Places.Name("vell_in")}", Places.Own("vell_in") && Places.Name("vell_in") == "Hush Lane");
            Check($"the place has a tune of its own ({JsonUtility.FromJson<MapJson>(Resources.Load<TextAsset>("Maps/vell_in").text).music}), and the dream the same minute of it ({Resources.Load<AudioClip>("Music/vell").length:0.0} s)", JsonUtility.FromJson<MapJson>(Resources.Load<TextAsset>("Maps/vell_in").text).music == "vell" && Resources.Load<AudioClip>("Music/vell").samples == Resources.Load<AudioClip>("Music/vell_dream").samples);

            // ---- everybody is there, awake
            int there = 0, lit = 0;
            foreach (var id in All) { var n = Who(id); if (n) { there++; if (n.GetComponentInChildren<LightBlob>()) lit++; } }
            Check($"all {All.Length} of them are there: {there}", there == All.Length);
            Check($"those who carry something lit carry a light (six with sparks, three wardens, two seers): {lit}", lit == 11);
            int asleepAnim = 0;
            foreach (var id in All) { var n = Who(id); if (n && n.anim.anim == "sleep") asleepAnim++; }
            Check($"none of them is asleep: {asleepAnim}", asleepAnim == 0);

            // ---- the two on rounds go their rounds
            var round = Who("vell_round"); var mote = Who("vell_mote");
            Vector2 r0 = round ? round.pos : Vector2.zero, m0 = mote ? mote.pos : Vector2.zero;
            p.pos = Map.ToWorld(3 * 416 + 250, 2 * 224 + 128);          // (out of their way: a walker stops rather than walk through him)
            yield return new WaitForSeconds(5f);
            Check($"the ringer on his round has gone {(round ? Vector2.Distance(round.pos, r0) : 0):0.0} along the lane, the runner {(mote ? Vector2.Distance(mote.pos, m0) : 0):0.0}",
                round && mote && Vector2.Distance(round.pos, r0) > 1f && Vector2.Distance(mote.pos, m0) > 1f);

            // ---- each answers, and the second thing it says is not the first
            int spoke = 0, twice = 0;
            foreach (var id in All)
            {
                var n = Who(id);
                if (!n || n.talk == null) continue;
                int c0 = Story.Count(id);
                Story.Run(n.talk(), n); yield return Out();
                if (Story.Count(id) == c0 + 1) spoke++;
                Story.Run(n.talk(), n); yield return Out();
                if (Story.Count(id) == c0 + 2) twice++;
            }
            Check($"each of them answers when spoken to: {spoke} of {All.Length}; and again: {twice}", spoke == All.Length && twice == All.Length);
            Check("the runners who were looked at under their hoods have been looked at once each", Story.Has("peek_vell_glim") && Story.Has("peek_vell_mote") && Story.Has("peek_vell_fetch"));

            // ---- each room, stood in, and its picture
            foreach (var (room, x, y) in Stands)
            {
                yield return Stand(room, x, y);
                var r = Rooms.I ? Rooms.I.Find(room) : null;
                Check($"{room}: he stands in it ({(r != null ? r.name : "no such room")})", r != null && Rooms.I.current == r);
                yield return t.Shot("vell_" + room.Substring(3), 0.4f);
                // (a room that is on no plan says its name when it is found, a moment after he is in it: that is let pass, or it is written over the next room's picture)
                if (r != null && r.Is("secret")) yield return new WaitForSeconds(4.5f);
            }

            // ---- what is shut is shut
            Check("the grille of the sealed room is down (nobody has rung for him)", !Story.Has("vell_rung"));
            Check("the shop's door is locked", !Story.Has("door_vl_shop_lock"));

            // ---- asleep: nobody
            yield return Stand("vl_lane_m", 200, 128);
            yield return Asleep(true);
            int dreamt = 0;
            foreach (var id in All) { var n = Who(id); if (n && n.Present) dreamt++; }
            Check($"asleep, he finds nobody in the lane: {dreamt} of them to be seen", dreamt == 0);
            yield return t.Shot("vell_lane_dream", 0.3f);
            yield return Asleep(false);

            // ---- and out again by their door
            yield return Stand("vl_lane_w", 208, 170);
            yield return Walk(Vector2.down, 4f, () => Game.I.CurrentMap == "lowtown", 0.2f);
            yield return Scene(1.2f);
            Check($"walking down out of the Doorstep brings him back into the orchard: {Game.I.CurrentMap}, {Vector2.Distance(p.pos, Map.ToWorld(132, 48)):0.0} from the door's step",
                Game.I.CurrentMap == "lowtown" && Vector2.Distance(p.pos, Map.ToWorld(132, 48)) < 2f);

            Application.logMessageReceived -= Heard;
            Check($"nothing went wrong on the way: {errors} errors", errors == 0);
            t.Note(bad == 0 ? "VELL OK" : $"VELL FAILED: {bad}");
        }

        // ------------------------------------------------------------------------------ their trust
        /// <summary>He goes up to one of them and speaks to it, with the button he speaks to everybody with. False when nothing was said.</summary>
        static IEnumerator Speak(string id, System.Action<bool> done = null)
        {
            var n = Who(id); var p = Player.I;
            bool said = false;
            for (int again = 0; n && again < 3 && !said; again++)
            {
                p.pos = n.pos + new Vector2(0, -0.8f);
                p.transform.position = p.pos;
                if (Rooms.I) Rooms.I.Jump(p.pos);
                PixelView.I.SnapTo(p.pos);
                p.SetState(Player.State.Free, "idle");
                p.Face(Facing.Up);
                yield return null; yield return null;
                Controls.FakePress = Controls.Interact; yield return null; Controls.FakePress = null;
                for (float w = 0; w < 0.5f && !said; w += Time.deltaTime) { said = Story.I.Running; yield return null; }
            }
            yield return Out();
            done?.Invoke(said);
        }

        static IEnumerator Hand(float wait = 0.4f)
        {
            Controls.FakePress = Controls.Interact; yield return null; Controls.FakePress = null;
            yield return new WaitForSeconds(wait);
            yield return Out();
            yield return Scene(0.3f);
        }

        static IEnumerator Again(string spawn)
        {
            yield return SeaTest.Enter("vell_in", spawn);
            Story.Abort();
            yield return Scene(0.5f);
        }

        static readonly string[] Towns = { "ashkel", "harbour", "cliffs", "necropolis" };
        static float X(string room) { var r = Rooms.I.Find(room); return (Player.I.pos.x - r.rect.xMin) * 16f; }
        static bool In(string room) => Rooms.I && Rooms.I.current != null && Rooms.I.current.id == room;

        static IEnumerator Trust(AutoTest t)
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
            var p = Player.I;
            yield return Again("lt_vell_in");
            yield return Asleep(false);
            bool said = false;
            void Said(bool b) => said = b;

            // ---- their doors in the other towns, for somebody without their key: shut, and something is said about it
            int open = 0, mute = 0;
            foreach (var town in Towns)
            {
                yield return SeaTest.Enter(town, "vell_door"); Story.Abort(); yield return Scene(0.6f);
                p.Face(Facing.Up); p.SetState(Player.State.Free, "idle"); yield return null; yield return null;
                Controls.FakePress = Controls.Interact; yield return null; Controls.FakePress = null; said = false;
                for (float w = 0; w < 0.8f && !said; w += Time.deltaTime) { said = Story.I.Running; yield return null; }
                if (!said) { mute++; t.Note($"     {town}: nothing is said at the door"); }
                yield return Out();
                yield return Walk(Vector2.up, 1.5f, () => Game.I.CurrentMap != town, 0.2f);
                if (Game.I.CurrentMap != town) { open++; t.Note($"     {town}: he got in"); }
            }
            Check($"a small door in each of {Towns.Length} towns, all of them shut: {open} open, {mute} with nothing to say", open == 0 && mute == 0);
            yield return Again("lt_vell_in");

            // ---- Warden Umber before anything is brought to him: nothing is lit, and nobody walks over the drop
            yield return Speak("vell_umber", Said);
            Check("the warden of the gate is spoken to with the button, and lights nothing for nothing", said && !Story.Has("on_vl_bridge"));
            int banks = 0; foreach (var s in ShadowFog.All) if (s.Lies) banks++;
            Check($"and the far side of his gate is under shadow fog: {banks} banks of it", banks == 15);
            yield return Stand("vl_gate", 56, 132);
            yield return t.Shot("trust_shadow_fog", 0.3f);
            yield return Stand("vl_gate", 90, 130);
            yield return Walk(Vector2.right, 2.5f);
            Check($"where the carpet stops he stops: at {X("vl_gate"):0} of the room, the drop begins at 112", X("vl_gate") < 112f);
            yield return t.Shot("trust_drop", 0.2f);

            // ---- the runner inside the door, and her three who are late
            yield return Speak("vell_glim", Said); yield return Speak("vell_glim");
            Check("Glim asks him to find the three who are late", said && Story.Has("vell_seek") && !Story.Has("vell_wick"));
            var mote = Who("vell_mote"); var flit = Who("vell_flit");
            Check($"the late ones run now: Mote at {(mote ? mote.walkSpeed : 0):0.0}, Flit at {(flit ? flit.walkSpeed : 0):0.0}", mote && flit && mote.walkSpeed > 1.5f && flit.walkSpeed > 1.5f);
            yield return Speak("vell_glim");
            Check("and gives nothing until all three are told", !Story.Has("vell_wick"));
            foreach (var id in new[] { "vell_mote", "vell_flit", "vell_fetch" }) { yield return Speak(id, Said); Check($"{id} is told that it is time", said && Story.Has("found_" + id)); }
            Check($"told, they walk again: Mote at {(mote ? mote.walkSpeed : 0):0.0}", mote && mote.walkSpeed < 1f);
            yield return Speak("vell_glim");
            Check($"all three told, she gives him the wick, and it is in his pack: {Items.Find("vell").Name}", Story.Has("vell_wick") && Items.Find("vell").have() && Items.Find("vell").Art == "vell_wick");

            // ---- from the door to the gate on his own feet: through three openings, past everybody on the lane
            yield return Stand("vl_lane_w", 120, 136);
            string way = "";
            {
                // (the openings are two tiles wide and the lane has people in it: where somebody stands in his way he goes round by the other side of the carpet)
                float row = 138f, was = -1f, held = 0f;
                for (float w = 0; w < 60f; w += Time.deltaTime)
                {
                    var r = Rooms.I.current;
                    string c = r != null ? r.id : "?";
                    if (!way.EndsWith(c)) way += " " + c;
                    if (c == "vl_gate" && X("vl_gate") > 60f) break;
                    float down = r != null ? (r.rect.yMax - p.pos.y) * 16f : row;
                    held = Mathf.Abs(p.pos.x - was) < 0.004f && !Rooms.Sliding ? held + Time.deltaTime : 0f; was = p.pos.x;
                    if (held > 0.5f) { row = row > 128f ? 119f : 138f; held = 0f; }
                    Controls.Fake = p.state != Player.State.Free ? Vector2.zero : new Vector2(1f, Mathf.Abs(down - row) < 1.5f ? 0f : down > row ? 0.8f : -0.8f);
                    yield return null;
                }
                Controls.Fake = Vector2.zero;
                yield return new WaitForSeconds(0.3f);
            }
            Check("he walks the whole lane by the controls:" + way, In("vl_gate"));

            // ---- the wick burns, and the way over was always there
            yield return Speak("vell_umber");
            var bridge = Map.Current.Find("vl_bridge");
            Check("Umber burns it: the way over is there", Story.Has("on_vl_bridge") && bridge && bridge.sr.enabled && bridge.gameObject.activeInHierarchy);
            yield return new WaitForSeconds(3f);
            int left = 0; foreach (var s in ShadowFog.All) if (s.Shown) left++;
            Check($"and the dark has backed away from his lamp: {left} banks of it left of {banks}", left == 0);
            yield return Again("vl_gate_up");
            foreach (var s in ShadowFog.All) if (s.Shown) left++;
            Check($"and does not come back: {left}", left == 0);
            yield return Stand("vl_gate", 100, 130);
            yield return Walk(Vector2.right, 4f, () => X("vl_gate") > 132f, 0.1f);
            Check($"he stands out on the middle of it: {X("vl_gate"):0}", X("vl_gate") > 120f && X("vl_gate") < 152f);
            yield return t.Shot("trust_bridge", 0.1f);
            yield return Walk(Vector2.up, 1.0f);
            float upAt = (Rooms.I.Find("vl_gate").rect.yMax - p.pos.y) * 16f;
            Check($"on it he cannot walk off its side: he is {upAt:0} down the room, its edge is at 112", upAt > 111f && upAt < 145f);
            yield return Stand("vl_gate", 100, 130);
            yield return Walk(Vector2.right, 6f, () => X("vl_gate") > 190f);
            Check($"and he walks over it to the far side: {X("vl_gate"):0}", X("vl_gate") > 168f);

            // ---- up to the Seer by her stair, and what she wants for it
            yield return Stand("vl_gate", 208, 100);
            yield return Walk(Vector2.up, 4f, () => In("vl_seer"));
            yield return Scene(0.8f);
            Check("her stair goes up to her", In("vl_seer"));
            yield return Speak("vell_pearl", Said); yield return Speak("vell_pearl");
            Check("the Seer wants a minute of sand", said && Story.Has("vell_asked_sand") && !Story.Has("vell_promise"));

            // ---- down the stair into the Hour Room, which comes down after him; and the glass, which makes it think better of it
            yield return Again("vl_hour_up");
            Check($"the stair is whole when he comes down it: {Steps.I.Missing} of its steps missing", Steps.I.Missing == 0 && !Story.Has("vl_steps_down"));
            yield return Walk(Vector2.down, 5f, () => Story.Has("vl_steps_down"), 0.1f);
            yield return Out(); yield return Scene(0.4f);
            Check($"behind him it lets go: {Steps.I.Missing} of its steps are on the floor", Story.Has("vl_steps_down") && Steps.I.Missing == 4);
            yield return Stand("vl_hour", 208, 110);
            yield return t.Shot("trust_stair_down", 0.2f);
            yield return Walk(Vector2.up, 2f, () => !In("vl_hour"), 0.2f);
            Check("and nobody goes up what is left of it", In("vl_hour") && Game.I.CurrentMap == "vell_in");
            yield return Again("vl_loft_dn"); yield return Stand("vl_hour", 208, 110);
            Check($"nor is it mended by going away: {Steps.I.Missing}", Steps.I.Missing == 4);
            yield return Speak("vell_hour", Said);
            Check($"Half-Past turns the glass, and it gets up again: {Steps.I.Missing} missing", said && !Story.Has("vl_steps_down") && Story.Has("vl_steps") && Steps.I.Missing == 0);
            yield return Stand("vl_hour", 208, 90);
            yield return Walk(Vector2.up, 3f, () => In("vl_lane_m"));
            yield return Scene(0.6f);
            Check("and he goes up it", In("vl_lane_m"));
            yield return Again("vl_hour_up");
            yield return Walk(Vector2.down, 1.5f);
            Check("and it does not come down twice", !Story.Has("vl_steps_down") && Steps.I.Missing == 0);

            // ---- the Hour Room: one weight, two pans
            yield return Stand("vl_hour", 280, 150);
            yield return Speak("vell_hour", Said); yield return Speak("vell_hour");
            Check("Half-Past says what is wanted, and turns nothing while nothing has been touched", said && !Story.Has("vell_sand"));
            var w0 = Map.Current.Find("vl_weight"); var st = Stone.Of(w0); var home = st.Home;
            string trouble = null;
            yield return Stones.Push("vl_weight", "1W", s => trouble = s);
            bool off = Vector2.Distance(w0.basePos, home) > 0.5f;
            yield return Speak("vell_hour");
            Check($"a weight pushed the wrong way is put back where it was when he is spoken to ({trouble})", off && Vector2.Distance(w0.basePos, home) < 0.01f && !st.Seated);
            yield return Stand("vl_hour", 280, 150);
            trouble = null;
            yield return Stones.Push("vl_weight", "2N 3E", s => trouble = s);
            Check($"the weight finds the first pan and sits ({trouble})", st.Seated && Story.Has("on_vl_pan_a") && !Story.Has("on_vl_pan_b"));
            yield return t.Shot("trust_first_pan", 0.3f);
            yield return Speak("vell_hour");
            var panA = Map.Current.Find("vl_pan_a");
            Check("the glass is turned: the weight is where it was, the pan is still down", !st.Seated && Vector2.Distance(w0.basePos, home) < 0.01f && Story.Has("on_vl_pan_a") && panA.lit && !Story.Has("vell_sand"));
            Check($"and nothing burns on it any more: {w0.GetComponentsInChildren<LightBlob>().Length} lights", w0.GetComponentsInChildren<LightBlob>().Length == 0);
            yield return t.Shot("trust_turned_back", 0.3f);
            yield return Again("vl_hour_up");
            w0 = Map.Current.Find("vl_weight"); st = Stone.Of(w0);
            Check("he goes out and comes back: still so", !st.Seated && Vector2.Distance(w0.basePos, st.Home) < 0.01f && Map.Current.Find("vl_pan_a").lit && !Map.Current.Find("vl_pan_b").lit);
            yield return Stand("vl_hour", 280, 150);
            trouble = null;
            yield return Stones.Push("vl_weight", "2S 2E", s => trouble = s);
            Check($"and it finds the second pan ({trouble})", st.Seated && Story.Has("on_vl_pan_b"));
            yield return Speak("vell_hour");
            Check($"both down with one weight: a pinch of sand ({Items.Find("vell").Name})", Story.Has("vell_sand") && Items.Find("vell").Art == "vell_sand");

            // ---- the promise, and the one ring
            yield return Speak("vell_pearl");
            Check($"the Seer reads, and writes it down: {Items.Find("vell").Name}", Story.Has("vell_promise") && Items.Find("vell").Art == "vell_promise");
            yield return Stand("vl_gate", 300, 130);
            yield return Walk(Vector2.right, 3f);
            Check($"the sealed room is sealed yet: he is at {X("vl_gate"):0}", In("vl_gate"));
            yield return Stand("vl_loft", 208, 150);
            var tenor = Who("vell_tenor"); bool rang = false;
            p.pos = tenor.pos + new Vector2(0, -0.8f); p.Face(Facing.Up); yield return null; yield return null;
            Controls.FakePress = Controls.Interact; yield return null; Controls.FakePress = null;
            for (float w = 0; w < 30f && (w < 0.5f || Story.I.Running); w += Time.unscaledDeltaTime)
            {
                if (tenor.anim.anim == "ring") { if (!rang) yield return t.Shot("trust_ring", 0.1f); rang = true; }
                Controls.FakePress = DialogueBox.I && DialogueBox.I.Busy ? Controls.Interact : null;
                yield return null;
            }
            Controls.FakePress = null;
            Check("Tenor rings, once, and his bell is seen to swing", Story.Has("vell_rung") && rang && tenor.anim.anim == "idle");

            // ---- what was sealed is not
            yield return Stand("vl_gate", 300, 130);
            yield return Walk(Vector2.right, 8f, () => In("vl_seal"));
            yield return Scene(0.8f);
            Check("he walks into the sealed room", In("vl_seal"));
            var chest = Map.Current.Find("vl_seal_chest");
            p.pos = chest.basePos + new Vector2(0, -0.7f); p.Face(Facing.Up); yield return null; yield return null;
            yield return Hand(1.2f);
            yield return t.Shot("trust_sealed_room", 0.2f);
            Check($"and there is a key in it, bent: {Items.Find("vell").Name}", Story.Has("vell_bentkey") && Items.Find("vell").Art == "vell_bentkey");

            // ---- the shop: no key but theirs opens it, and no small key is lost trying
            var door = Map.Current.Find("vl_shop_lock");
            yield return Stand("vl_hour", 386, 128);
            p.Face(Facing.Right); p.keys = 2; yield return null; yield return null;
            yield return Hand();
            Check($"the shop's door stays shut to any other key, and takes none: {p.keys} of 2", !Story.Has("door_vl_shop_lock") && p.keys == 2);
            yield return Speak("vell_bit");
            Check($"Bit straightens what he cut: {Items.Find("vell").Name}", Story.Has("vell_master") && Items.Find("vell").Art == "vell_masterkey");
            yield return Stand("vl_hour", 386, 128);
            p.Face(Facing.Right); yield return null; yield return null;
            yield return Hand();
            Check($"and it opens the door, and is not used up, nor is a small key: {p.keys} of 2", Story.Has("door_vl_shop_lock") && p.keys == 2 && Story.Has("vell_master"));
            p.keys = 0;
            yield return Walk(Vector2.right, 5f, () => In("vl_shop"));
            yield return Scene(0.8f);
            Check("he walks into the shop with no sign", In("vl_shop"));
            int v0 = Story.Count("vessels");
            chest = Map.Current.Find("vl_shop_chest");
            p.pos = chest.basePos + new Vector2(0, -0.7f); p.Face(Facing.Up); yield return null; yield return null;
            yield return Hand(1.2f);
            Check($"its stock is a flame vessel: {Story.Count("vessels")}, before {v0}", Story.Count("vessels") == v0 + 1);

            // ---- in by a town's door before the curtain has ever been drawn aside: what is said is said to somebody who is inside already
            foreach (var town in Towns) Story.Set("seen_" + town);
            string ear = ""; DialogueBox.Spoken = s => ear += s + " ";
            yield return Again("vl_door_harbour");
            Check($"in by one of their doors, and the curtain is shut: {Story.Has("vl_inside")}", Story.Has("vl_inside") && !Story.Has("vl_curtain") && In("vl_doors"));
            ear = ""; yield return Speak("vell_latch");
            Check("she says what she has to say to somebody who came by a door", ear.Contains("come in by a door") && !ear.Contains("We said"));
            yield return Stand("vl_doors", 208, 196);
            yield return Walk(Vector2.down, 2.5f, null, 0.4f);
            float Down() => (Rooms.I.Find("vl_lane_e").rect.yMax - p.pos.y) * 16f;
            Check($"the curtain is in his way, and he stands behind it: {Down():0} down", Curtain.Within && Down() > 8f && Down() < 50f);
            p.Face(Facing.Down); ear = ""; yield return null; yield return null;
            yield return Hand(0.6f);
            Check("it opens from behind as well, and knows on which side of it he is", Story.Has("vl_curtain") && ear.Contains("The back of a curtain") && ear.Contains("there is the lane") && !ear.Contains("a way in behind it"));
            yield return Walk(Vector2.down, 2f, () => Down() > 70f);
            Check($"and out he goes, into the lane: {Down():0} down", Down() > 60f && In("vl_lane_e"));
            ear = ""; Story.SetCount("vell_latch", 0); yield return Speak("vell_latch");
            Check("and she still knows that he came by a door", ear.Contains("come in by a door"));
            // (or he goes back by the door, and comes to the curtain from the lane another time)
            Story.Clear("vl_curtain"); Story.SetCount("vell_latch", 0);
            yield return Again("lt_vell_in");
            yield return Stand("vl_lane_e", 208, 62);
            p.Face(Facing.Up); ear = ""; yield return null; yield return null;
            yield return Hand(0.6f);
            Check("from the lane it knows him by then", Story.Has("vl_curtain") && ear.Contains("THE ONE WHO USES THE DOORS") && ear.Contains("You have seen what is behind it"));
            ear = ""; yield return Speak("vell_latch");
            Check("and now it has been said to him that they are not a shop", ear.Contains("We said that we were not open"));
            DialogueBox.Spoken = null;
            foreach (var f in new[] { "vl_curtain", "vl_inside", "vl_front" }) Story.Clear(f);
            Story.SetCount("vell_latch", 0);
            yield return Again("lt_vell_in");

            // ---- the curtain at the lane's end opens for the key that opens every small door; and behind it is not a shop
            yield return Stand("vl_lane_e", 208, 62);
            p.Face(Facing.Up); yield return null; yield return null;
            yield return Hand(0.6f);
            Check("the curtain has been waiting for that key", Story.Has("vl_curtain"));
            yield return Walk(Vector2.up, 4f, () => In("vl_doors"));
            yield return Scene(0.8f);
            Check("and there is a room behind it", In("vl_doors"));
            yield return Speak("vell_latch", Said);
            Check("somebody is in it, and it says what it is", said);
            foreach (var town in Towns) Story.Clear("seen_" + town);
            yield return Again("vl_door_ashkel");
            yield return t.Shot("trust_not_a_shop", 0.3f);
            open = 0;
            for (int k = 0; k < Towns.Length; k++) { yield return Stand("vl_doors", 124 + 56 * k, 62); yield return Walk(Vector2.up, 1.2f, () => !In("vl_doors"), 0.2f); if (!In("vl_doors") || Game.I.CurrentMap != "vell_in") { open++; yield return Again("vl_door_ashkel"); } }
            Check($"no door goes anywhere he has not been: {open} did", open == 0);
            foreach (var town in Towns) Story.Set("seen_" + town);
            int there = 0, back = 0;
            foreach (var town in Towns)
            {
                yield return Again("vl_door_" + town);
                float x0 = X("vl_doors");
                yield return Walk(Vector2.up, 3f, () => Game.I.CurrentMap == town, 0.1f);
                yield return Scene(1f); Story.Abort(); yield return Scene(0.4f);
                if (Game.I.CurrentMap == town) there++; else { t.Note($"     {town}: he is in {Game.I.CurrentMap}"); continue; }
                yield return t.Shot("trust_door_" + town, 0.2f);
                p.SetState(Player.State.Free, "idle");
                yield return Walk(Vector2.up, 3f, () => Game.I.CurrentMap == "vell_in", 0.1f);
                yield return Scene(1f);
                if (Game.I.CurrentMap == "vell_in" && In("vl_doors") && Mathf.Abs(X("vl_doors") - x0) < 12f) back++; else t.Note($"     from {town} he comes back into {Game.I.CurrentMap}, {(In("vl_doors") ? X("vl_doors") : 0):0} not {x0:0}");
            }
            Check($"and the others do: {there} of {Towns.Length} there, {back} back by the same one", there == Towns.Length && back == Towns.Length);

            // ---- all of it is so when he comes back another night
            yield return Again("lt_vell_in");
            bridge = Map.Current.Find("vl_bridge"); w0 = Map.Current.Find("vl_weight"); st = Stone.Of(w0);
            Check("another night: the bridge is there, the weight sits on the second pan, the first is bare and down",
                bridge && bridge.gameObject.activeInHierarchy && bridge.sr.enabled && st.Seated && Vector2.Distance(w0.basePos, Map.Current.Find("vl_pan_b").basePos) < 0.1f && Map.Current.Find("vl_pan_a").lit);
            yield return Stand("vl_gate", 190, 130);
            yield return Walk(Vector2.left, 6f, () => X("vl_gate") < 100f);
            Check($"he walks back over the bridge: {X("vl_gate"):0}", X("vl_gate") < 108f);
            yield return Stand("vl_gate", 300, 130);
            yield return Walk(Vector2.right, 8f, () => In("vl_seal"));
            Check("the grille is up for good", In("vl_seal"));
            yield return Stand("vl_hour", 380, 128);
            yield return Walk(Vector2.right, 5f, () => In("vl_shop"));
            Check("the shop's door stands open", In("vl_shop"));
            int spoke = 0;
            foreach (var id in All) { yield return Speak(id, Said); if (said) spoke++; }
            Check($"and every one of them still has something to say: {spoke} of {All.Length}", spoke == All.Length);

            // ---- the night it happened: nobody has waited forty nights yet. Their door is shut, and so is the round one in the cliff, and nobody stands outside either
            Story.Set("prequel"); bool later = Story.Has("prequel_done"); Story.Clear("prequel_done");
            yield return SeaTest.Enter("lowtown", "lt_vell");
            bool nook = false; foreach (var n in Npc.All) if (n && n.id == "vell_nook") nook = true;
            p.pos = Map.ToWorld(132, 50); p.Face(Facing.Up); yield return null; yield return null;
            yield return Walk(Vector2.up, 1.2f);
            Check($"on the first night the small door is shut, and nobody stands outside it: {Game.I.CurrentMap}, {p.Action}", Story.FirstNight && !nook && Game.I.CurrentMap == "lowtown" && p.Action == Player.Act.Look);
            yield return SeaTest.Enter("cliffs", "tk_beach");
            bool kid = false; foreach (var n in Npc.All) if (n && n.id == "tock_bobbin") kid = true;
            Check("and the round one in the cliff has no key in it, and there is no child on the sand", !kid && !Map.Current.Find("tk_door"));
            if (later) Story.Set("prequel_done"); else Story.Clear("prequel");

            Application.logMessageReceived -= Heard;
            Check($"nothing went wrong on the way: {errors} errors", errors == 0);
            t.Note(bad == 0 ? "VELLTRUST OK" : $"VELLTRUST FAILED: {bad}");
        }
    }
}
