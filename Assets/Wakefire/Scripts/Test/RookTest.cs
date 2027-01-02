// The roofs, and everybody on them, from the ladder's head to the oldest of them, by his own feet and hands:  -wfScene rook
//   all of them stone; the bell struck, and all of them awake; the one who leaps stopped where he is wanted, and walked over; the one who hits pushed up to a wall; the one
//   who holds the gate stood in front of for ten breaths; the herald given his bell back, and stopped on the right pole; the bolt, the fog, the stair, the gift.
// Then again on another night: what was done is done; and how it is to be stone.
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public static class RookTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["rook"] = Run;

        static readonly string[] All = { "rook_nib", "rook_corbel", "rook_finial", "rook_gable", "rook_eave", "rook_buttress", "rook_gutter", "rook_keystone" };

        static Npc Who(string id) { foreach (var n in Npc.All) if (n && n.id == id) return n; return null; }
        static Vector2 P(float x, float y) => Map.ToWorld(x, y);
        static float X => Player.I.pos.x * 16f;
        static float Y => -Player.I.pos.y * 16f;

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
            while ((w < atLeast || (Story.I && Story.I.Running) || Game.Busy) && w < atMost) { w += Time.deltaTime; yield return null; }
        }

        static void Set(Vector2 at, Facing f)
        {
            var p = Player.I;
            p.DropRail();
            p.pos = at; p.transform.position = new Vector3(at.x, at.y, 0);
            PixelView.I.SnapTo(at);
            p.Face(f);
            p.SetState(Player.State.Free, "idle");
        }

        static IEnumerator Walk(Vector2 dir, float seconds, System.Func<bool> until = null, float settle = 0.2f)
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

        static IEnumerator Press(float wait = 0.3f)
        {
            Controls.FakePress = Controls.Interact; yield return null; Controls.FakePress = null;
            yield return new WaitForSeconds(wait);
        }

        /// <summary>The bell, struck with the hand, from in front of it.</summary>
        static IEnumerator Ring(string id)
        {
            var b = Map.Current.Find(id);
            Set(b.basePos + new Vector2(0, -0.6f), Facing.Up);
            yield return null; yield return null;
            yield return Press(0.1f);
        }

        /// <summary>The hour is ended, or begun and ended, so that one of them stops on the ledge he is wanted on.</summary>
        static IEnumerator Stop(string bell, string who, int ledge, System.Action<bool> done)
        {
            if (!Roofs.StormHour) { yield return Ring(bell); yield return new WaitForSeconds(0.3f); yield return Out(); }
            var o = Roofs.I.Find(who);
            var b = Map.Current.Find(bell);
            Set(b.basePos + new Vector2(0, -0.6f), Facing.Up);
            for (float w = 0; w < 40f && !(o.at == ledge && !o.moving && o.clock > 0.3f); w += Time.deltaTime) { if (Story.I.Running) yield return Out(); yield return null; }
            yield return Press(0.1f);
            yield return new WaitForSeconds(1.0f);
            done(!Roofs.StormHour && o.at == ledge && !o.moving && o.n.anim.anim == "stone");
        }

        /// <summary>He goes and stands by somebody, and does nothing at all, until he is spoken to.</summary>
        static IEnumerator StandBy(Vector2 at, System.Action<float> spoken)
        {
            Set(at, Facing.Up);
            float w = 0;
            while (w < 6f && !Story.I.Running) { w += Time.deltaTime; yield return null; }
            bool said = Story.I.Running;
            yield return Out(); yield return Out();
            spoken(said ? w : -1f);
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
            bool good = false; float after = 0;
            void Good(bool b) => good = b;
            void After(float s) => after = s;

            // ------------------------------------------------ up out of the Vell's Bell Loft
            yield return SeaTest.Enter("vell_in", "vl_loft_dn");
            Dream.I.SetInstant(false);
            var loft = Rooms.I.Find("vl_loft").rect;
            Set(new Vector2(loft.xMin + 208 / 16f, loft.yMax - 92 / 16f), Facing.Up);
            Rooms.I.Jump(p.pos);
            yield return new WaitForSeconds(0.3f);
            yield return Walk(Vector2.up, 5f, () => Game.I.CurrentMap == "roofs");
            yield return Scene(1f);
            Check($"a stair goes up out of the Bell Loft, and he comes out on the roofs: {Game.I.CurrentMap} {X:0} {Y:0}", Game.I.CurrentMap == "roofs" && Vector2.Distance(p.pos, P(344, 577)) < 1.5f);
            Check($"on a save it has a name of its own: {Places.Name("roofs")}; on the map page it is the town: {Game.Outer("roofs")}", Places.Own("roofs") && Places.Name("roofs") == "The Eaves" && Game.Outer("roofs") == "lowtown");
            Check($"the place has a tune of its own ({JsonUtility.FromJson<MapJson>(Resources.Load<TextAsset>("Maps/roofs").text).music}), and the dream the same minute of it ({Resources.Load<AudioClip>("Music/rook").length:0.0} s)", JsonUtility.FromJson<MapJson>(Resources.Load<TextAsset>("Maps/roofs").text).music == "rook" && Resources.Load<AudioClip>("Music/rook").samples == Resources.Load<AudioClip>("Music/rook_dream").samples);
            int there = 0, stone = 0; foreach (var id in All) { var n = Who(id); if (n) { there++; if (n.anim.anim == "stone") stone++; } }
            Check($"all eight of them that move are there, and stone: {there}, {stone}; and the biggest, as a block", there == All.Length && stone == there && Map.Current.Find("rk_brute"));
            var nib = Who("rook_nib");
            Set(nib.pos + new Vector2(0, -0.8f), Facing.Up); yield return null; yield return null;
            Check($"the button says what there is to do with a statue: {p.Action}", p.Action == Player.Act.Look);
            yield return Press(); Check("and it is looked at", DialogueBox.I && DialogueBox.I.Busy); yield return Out();
            Set(nib.pos + new Vector2(-1.9f, -0.5f), Facing.Right); yield return t.Shot("rook_landing", 0.3f);

            // ------------------------------------------------ what can and cannot be walked
            Set(P(400, 520), Facing.Up);
            yield return Walk(Vector2.up, 4f, () => Y < 440f);
            Check($"over the wet bridge to the roof with the bell: {Y:0}", Y < 446f);
            Set(P(290, 384), Facing.Left); yield return Walk(Vector2.left, 1.6f);
            Check($"west of it is a gap, and he stops at the edge: {X:0}, it begins at 272", X > 268f);
            Set(P(510, 384), Facing.Right); yield return Walk(Vector2.right, 1.6f);
            Check($"and east of it another: {X:0}, it begins at 528", X < 532f);
            Set(P(400, 322), Facing.Up); yield return Walk(Vector2.up, 1.6f);
            Check($"and the stair is full of fog that will not let him by: {Y:0}", Y > 300f);
            yield return t.Shot("rook_fog", 0.3f);

            // ------------------------------------------------ the bell
            Roofs.HourLasts = 9999f;
            string told = ""; DialogueBox.Spoken = s => told += s;
            yield return Ring("rk_bell_m");
            Check("struck: it is storm-hour", Roofs.StormHour && Sky.Raining);
            yield return new WaitForSeconds(1.2f); yield return Out(); DialogueBox.Spoken = null;
            Check($"and what is said of the rain is so: {told.Split('^')[0]}", told.Contains("They are eyes.") && told.Contains(Story.Has("sky_rain") ? "raining already" : "sent for"));
            yield return new WaitForSeconds(1.0f);
            int up = 0, eyes = 0; foreach (var id in All) { var n = Who(id); if (n && n.anim.anim != "stone") up++; if (n && n.GetComponentInChildren<LightBlob>()) eyes++; }
            Check($"and every one of them is awake, with its eyes lit: {up}, {eyes}", up == All.Length && eyes == All.Length);
            Set(P(400, 404), Facing.Up); yield return t.Shot("rook_hour", 0.5f);
            Set(nib.pos + new Vector2(0, -0.8f), Facing.Up); yield return null; yield return null;
            yield return Press(); Check("the button gets a look", DialogueBox.I && DialogueBox.I.Busy && Story.Count("says_rook_nib") == 0); yield return Out();
            yield return StandBy(nib.pos + new Vector2(0, -0.9f), After);
            Check($"standing still beside one gets a word: after {after:0.0} s", after > 1.5f && after < 3.5f && Story.Count("says_rook_nib") > 0);
            int said = Story.Count("says_rook_nib");
            yield return Walk(Vector2.left, 1.5f, null, 0f);
            Check("and walking about gets none", Story.Count("says_rook_nib") == said);

            // ------------------------------------------------ west, over somebody's back
            yield return Stop("rk_bell_m", "rook_corbel", 1, Good);
            Check("struck again while the one who leaps is on the western ledge: he is stone there, across the gap", good && Roofs.I.Lies("rook_corbel"));
            yield return t.Shot("rook_lies", 0.2f);
            Set(P(300, 386), Facing.Left); yield return Walk(Vector2.left, 4f, () => X < 236f);
            Check($"and he is walked over: {X:0}", X < 246f);

            string trouble = null;
            yield return Stones.Push("rk_brute", "3N 3W", s => trouble = s);
            var brute = Map.Current.Find("rk_brute");
            Check($"the biggest of them, as stone, is pushed in front of the bricks ({trouble})", brute && Stone.Of(brute).Seated && Story.Has("on_rk_dent"));
            Set(P(170, 392), Facing.Up); yield return t.Shot("rook_before", 0.3f);
            yield return Ring("rk_bell_w");
            Set(P(180, 400), Facing.Up);
            bool shot = false;
            for (float w = 0; w < 8f && !Story.Has("rk_wall_down"); w += Time.deltaTime) yield return null;
            if (Story.Has("rk_wall_down")) { shot = true; yield return t.Shot("rook_punch", 0f); }
            yield return new WaitForSeconds(2.4f); yield return Out(); yield return Out();
            Check("one punch: the wall is down, he is beside it, and the block is gone", shot && Who("rook_lintel") && !Map.Current.Find("rk_brute") && !Map.Current.Find("rk_wall"));
            var chest = Map.Current.Find("rk_rod_chest");
            Set(chest.basePos + new Vector2(0, -0.5f), Facing.Up); yield return null; yield return null;
            yield return Press(1.6f); yield return Out(); yield return Scene(0.3f);
            Check($"what was behind it: {Items.Find("rook").Name}", Story.Has("rook_rod") && Items.Find("rook").have() && Items.Find("rook").Art == "rook_rod");
            yield return StandBy(Who("rook_lintel").pos + new Vector2(0.2f, -0.9f), After); Check("he has something to say about it", after > 0);
            yield return StandBy(P(100, 434), After); Check("and so has the one with the nest", after > 0 && Story.Count("says_rook_gable") > 0);
            for (int i = 0; i < 4 && !Story.Has("rk_monk_lost"); i++) yield return StandBy(P(100, 434), After);
            Check($"who plays a game with him, and loses it: {Story.Count("vessels")} vessel", Story.Has("rk_monk_lost") && Story.Count("vessels") == 1);

            // ------------------------------------------------ back, and a third pole
            yield return Stop("rk_bell_w", "rook_corbel", 1, Good);
            Set(P(228, 386), Facing.Right); yield return Walk(Vector2.right, 4f, () => X > 290f);
            Check($"back over him to the bell's roof: {X:0}", good && X > 274f);
            Set(P(448, 332), Facing.Up); yield return null; yield return null;
            yield return Press(0.8f); yield return Out();
            var rod = Map.Current.Find("rk_rod");
            Check("the rod stands in the empty socket", Story.Has("rk_rod_set") && !Story.Has("rook_rod") && rod && rod.sr.enabled);

            // ------------------------------------------------ east: somebody who cannot abide fidgeting
            yield return Stop("rk_bell_m", "rook_corbel", 2, Good);
            Set(P(510, 386), Facing.Right); yield return Walk(Vector2.right, 4f, () => X > 566f);
            Check($"and over him on the other side: {X:0}", good && X > 554f);
            Set(P(664, 388), Facing.Right); yield return Walk(Vector2.right, 1.4f);
            Check($"the gate is shut: {X:0}", X < 686f);
            yield return Ring("rk_bell_e"); yield return new WaitForSeconds(0.9f);
            yield return StandBy(P(652, 390), After);
            Check("the warden of the gate says what he wants", after > 0 && Story.Has("rk_told_feet"));
            Set(P(636, 390), Facing.Up);
            yield return new WaitForSeconds(3.0f);
            float some = Roofs.I.OnFeet;
            yield return Walk(Vector2.left, 0.25f, null, 0.5f); yield return Out();
            Check($"three breaths ({some:0.0}) and a step: from the beginning", some > 2f && Roofs.I.OnFeet < 1f && !Story.Has("rk_gate_open") && Story.Count("rk_moved") == 1);
            Set(P(636, 390), Facing.Up);
            yield return new WaitForSeconds(5f); yield return t.Shot("rook_ten_breaths", 0f);
            for (float w = 0; w < 9f && !Story.Has("rk_gate_open"); w += Time.deltaTime) yield return null;
            yield return new WaitForSeconds(0.3f); yield return Out();
            Check("ten breaths: the gate goes up", Story.Has("rk_gate_open"));
            Set(P(664, 388), Facing.Right); yield return Walk(Vector2.right, 4f, () => X > 706f);
            Check($"and he goes through: {X:0}", X > 696f);
            chest = Map.Current.Find("rk_gate_chest");
            Set(chest.basePos + new Vector2(0, -0.7f), Facing.Up); yield return null; yield return null;
            yield return Press(1.6f); yield return Out(); yield return Scene(0.3f);
            Check($"the evidence: {Items.Find("rook").Name}", Story.Has("rook_clapper") && Items.Find("rook").Art == "rook_clapper");
            yield return StandBy(P(744, 440), After); Check("the other warden speaks", after > 0);

            // ------------------------------------------------ the herald
            yield return Stop("rk_bell_e", "rook_corbel", 2, Good);
            Set(P(574, 386), Facing.Left); yield return Walk(Vector2.left, 4f, () => X < 510f);
            Check($"back to the bell's roof: {X:0}", good && X < 526f);
            yield return Ring("rk_bell_m"); yield return new WaitForSeconds(0.9f);
            var finial = Roofs.I.Find("rook_finial");
            Check($"without his bell he does not fly: he sits {finial.at}, {finial.high:0.0} up", finial.at == 0 && !finial.moving);
            yield return StandBy(P(492, 444), After); yield return new WaitForSeconds(0.4f); yield return Out();
            Check("it is his, and he has it back", Story.Has("rk_belled") && !Story.Has("rook_clapper"));
            float high = 0; for (float w = 0; w < 6f && finial.at == 0; w += Time.deltaTime) { high = Mathf.Max(high, finial.n.lift); yield return null; }
            Check($"and he flies: {high:0.0} up", finial.at != 0 && high > finial.high + 0.5f);
            yield return Stop("rk_bell_m", "rook_finial", 2, Good);
            Check("struck while he is on the third pole: he is stone on it", good);
            Set(P(424, 350), Facing.Right); yield return t.Shot("rook_third_pole", 0.3f);
            yield return Ring("rk_bell_m");
            Set(P(424, 350), Facing.Right);
            for (float w = 0; w < 5f && !Story.Has("rk_fog_gone"); w += Time.deltaTime) yield return null;
            yield return t.Shot("rook_bolt", 0f);
            yield return new WaitForSeconds(1.8f); yield return Out(); yield return Out();
            Check("struck again: the bolt comes down his pole, and the fog has gone", Story.Has("rk_fog_gone"));
            Set(P(400, 322), Facing.Up); yield return Walk(Vector2.up, 4f, () => Y < 246f);
            Check($"he goes up the stair: {Y:0}", Y < 256f);

            // ------------------------------------------------ the oldest of them
            yield return StandBy(P(400, 242), After); yield return StandBy(P(400, 242), After);
            Set(P(434, 242), Facing.Left); yield return t.Shot("rook_elder", 0.2f);
            yield return StandBy(P(400, 242), After); yield return new WaitForSeconds(0.3f); yield return Out(); yield return Out();
            Check($"said nothing to three times, he gives him what they have: {Items.Find("rook").Name}", Story.Has("item_patience") && Items.Find("rook").Art == "rook_feather");

            // ------------------------------------------------ patience
            yield return Ring("rk_bell_m");
            Set(P(460, 400), Facing.Down); yield return Walk(Vector2.left, 0.3f, null, 0.1f);
            Check("moving, he is himself", !p.Patient);
            yield return new WaitForSeconds(1.9f);
            int hp = p.health.hp; p.Hurt(new HitInfo { damage = 1, from = p.pos + Vector2.right, knockback = 4f, kind = HitKind.Slash });
            yield return null;
            Check($"standing still he is stone: hurt or not {p.health.hp} of {hp}, looked at {!p.Hidden}", p.Patient && p.health.hp == hp && p.Hidden);
            yield return t.Shot("rook_patience", 0.4f);
            yield return Walk(Vector2.left, 0.2f, null, 0.05f);
            Check("one step, and he is not", !p.Patient && !p.Hidden);

            // ------------------------------------------------ an hour runs out by itself
            Roofs.HourLasts = 3f;
            if (Roofs.StormHour) yield return Ring("rk_bell_m");
            yield return new WaitForSeconds(0.5f);
            yield return Ring("rk_bell_m"); bool on = Roofs.StormHour;
            yield return Walk(Vector2.left, 4.4f, null, 0.2f); yield return Out();
            stone = 0; foreach (var id in All) { var n = Who(id); if (n && n.anim.anim == "stone") stone++; }
            Check($"left alone, the hour ends by itself, and they are stone again: {stone}", on && !Roofs.StormHour && Sky.Raining == Story.Has("sky_rain") && stone == All.Length);

            {
                string stoned = ""; DialogueBox.Spoken = s => stoned += s; Story.Run(Who("rook_finial").talk()); yield return Out(); DialogueBox.Spoken = null;
                Check($"in stone again, he has all his bells: {stoned}", stoned.Contains("There are nine."));
            }

            // ------------------------------------------------ another night
            Roofs.HourLasts = 34f;
            yield return SeaTest.Enter("roofs", "rk_head");
            var lintel = Who("rook_lintel");
            Check("another night: the wall is down and he sits beside it, the rod is up, the gate is open, the fog is gone",
                lintel && lintel.anim.anim == "stone" && !Map.Current.Find("rk_brute") && !Map.Current.Find("rk_wall") && Map.Current.Find("rk_rod").sr.enabled);
            Set(P(400, 322), Facing.Up); yield return Walk(Vector2.up, 4f, () => Y < 246f);
            Check($"and the stair is a stair: {Y:0}", Y < 256f);
            Set(P(290, 384), Facing.Left); yield return Walk(Vector2.left, 1.2f);
            Check($"the gap is a gap again: {X:0}", X > 268f);
            Dream.I.Drowsiness = 1; Dream.I.Seconds = 9999; Dream.I.SetInstant(true); yield return new WaitForSeconds(0.4f);
            int dreams = 0; foreach (var id in All) { var n = Who(id); if (n && n.Present) dreams++; }
            Check($"they are in nobody's dream: {dreams}", dreams == 0);
            Dream.I.SetInstant(false); yield return new WaitForSeconds(0.2f);
            Set(P(344, 582), Facing.Up);
            yield return Walk(Vector2.up, 4f, () => Game.I.CurrentMap == "vell_in");
            yield return Scene(1f);
            Check($"and down the hole he is in the Bell Loft: {Game.I.CurrentMap}", Game.I.CurrentMap == "vell_in" && Rooms.I.current != null && Rooms.I.current.id == "vl_loft");

            Application.logMessageReceived -= Heard;
            Check($"nothing went wrong on the way: {errors} errors", errors == 0);
            t.Note(bad == 0 ? "ROOK OK" : $"ROOK FAILED: {bad}");
        }
    }
}
