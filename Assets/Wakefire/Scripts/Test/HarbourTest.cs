// The harbour's rooms, and the Harbour Fire:  -wfScene harbour
//   every street door of the row opens on its room and comes back out on the quay. The bonded store's does not, until
//   the store is come into by its drain, from the bottom of the sea, and unbarred from inside; nor does the Harbour
//   Fire's, until its tower is come into by the foot of its ash shaft. Up the ladder the Wakefire is put to the fire,
//   and from then on it burns: in its room, on its tower on the mole, and the fog over the harbour is thinner for it.
using System.Collections;
using UnityEngine;

namespace Wakefire
{
    public static class HarbourTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["harbour"] = Run;

        static Vector2 At() => SeaTest.At();
        /// <summary>A place in the world, as the map counts it (pixels, down the page).</summary>
        static Vector2 Px(Vector2 world) => new Vector2(world.x * 16f, -world.y * 16f);
        static bool In(string map, string spawn) => Game.I.CurrentMap == map && Game.I.CurrentSpawn == spawn;

        /// <summary>Stand him somewhere in a room of a floor of rooms. The room is laid out first, the way a ladder lays out
        /// the room it comes up in: with no doorway there is no slide. (Left to slide, the picture walks him a few steps the
        /// way it thinks he came, and from the room below that is up the foot of a ladder and away to the other end of it.)</summary>
        internal static IEnumerator PutIn(float x, float y, Facing face)
        {
            if (Rooms.I) Rooms.I.Jump(Map.ToWorld(x, y));
            yield return SeaTest.Put(x, y, face);
            yield return null; yield return null;
            for (float w = 0; w < 3f && (Rooms.Sliding || Game.Busy); w += Time.deltaTime) yield return null;
            yield return SeaTest.Put(x, y, face);
        }

        static IEnumerator Press(UnityEngine.InputSystem.InputAction a, float settle = 0.6f)
        {
            Controls.FakePress = a;
            yield return new WaitForSeconds(0.4f);
            yield return SeaTest.Scene(settle);
        }

        static IEnumerator Run(AutoTest t)
        {
            int bad = 0;
            void Check(string what, bool ok) { t.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }
            DialogueBox.AutoAdvance = 0.1f;
            Save.ClearAll(); Save.Use(0);
            Game.I.Begin(false);
            Story.Abort();
            Story.GiveKit();
            foreach (var f in new[] { "item_oil", "item_pocket", "chapter_done", "chapter2_done", "item_horn", "ch2", "ch3", "sea_awake", "on_sea_gate" }) Story.Set(f);
            Sky.Set("fog", true);
            Story.I.ApplyItems();
            var p = Player.I;
            const float Cw = 416f, Ch = 224f;

            // ================================================================== the row: every open door has a room behind it
            foreach (var door in new[] { "hb_shed", "hb_office", "hb_customs", "hb_tavern" })
            {
                yield return SeaTest.Enter("harbour", door);
                yield return SeaTest.Walk(Vector2.up, 3f, () => Game.I.CurrentMap != "harbour" || Game.Busy);
                yield return SeaTest.Scene(0.8f);
                bool inside = In("harbour_in", door + "_in");
                if (door == "hb_tavern") yield return t.Shot("h0-the-slack-tide", 0.4f);
                if (door == "hb_office") yield return t.Shot("h0-the-harbour-office", 0.4f);
                yield return SeaTest.Walk(Vector2.down, 3f, () => Game.I.CurrentMap != "harbour_in" || Game.Busy);
                yield return SeaTest.Scene(0.8f);
                Check($"{door}: in by the street door ({inside}), and out again on to the quay ({Game.I.CurrentMap}/{Game.I.CurrentSpawn})", inside && In("harbour", door));
            }
            // upstairs and down again in the office; up to the loft from the shed
            yield return SeaTest.Enter("harbour_in", "hb_office_in");
            yield return SeaTest.Put(208, 96, Facing.Up);
            yield return SeaTest.Walk(Vector2.up, 3f, () => Game.I.CurrentSpawn == "hb_berths_dn" || Game.Busy);
            yield return SeaTest.Scene(0.8f);
            bool up = Game.I.CurrentSpawn == "hb_berths_dn" && At().x > Cw;
            yield return SeaTest.Walk(Vector2.up, 3f, () => Game.I.CurrentSpawn == "hb_office_up" || Game.Busy);
            yield return SeaTest.Scene(0.8f);
            Check($"the office: up its stair to the room over it ({up}) and down the hatch again ({Game.I.CurrentSpawn}, at {At().x:0},{At().y:0})", up && Game.I.CurrentSpawn == "hb_office_up" && At().x < Cw);
            yield return SeaTest.Enter("harbour_in", "hb_shed_in");
            yield return SeaTest.Put(208, 2 * Ch + 96, Facing.Up);
            yield return SeaTest.Walk(Vector2.up, 3f, () => Game.I.CurrentSpawn == "hb_loft_dn" || Game.Busy);
            yield return SeaTest.Scene(0.8f);
            Check($"the shed: up its stair to the sail loft ({Game.I.CurrentSpawn}, at {At().x:0},{At().y:0})", Game.I.CurrentSpawn == "hb_loft_dn" && At().x > Cw && At().x < 2 * Cw);
            yield return t.Shot("h1-the-sail-loft", 0.4f);

            // ================================================================== the bonded store: shut, from the quay
            yield return SeaTest.Enter("harbour", "hb_customs_1");
            yield return SeaTest.Walk(Vector2.up, 1.2f);
            Check($"the bonded store's street door is shut ({Game.I.CurrentMap}, y {At().y:0})", Game.I.CurrentMap == "harbour");
            // ...and come into by its drain, from the bottom of the sea
            yield return SeaTest.Enter("harbour", "quay");
            yield return SeaTest.Sleep(true);
            yield return SeaTest.Put(440, 366, Facing.Up);
            yield return t.Shot("h2-the-drain-mouth", 0.3f);
            yield return SeaTest.Walk(Vector2.up, 3f, () => Game.I.CurrentMap != "harbour" || Game.Busy);
            yield return SeaTest.Scene(0.8f);
            Check($"asleep, up the drain in the foot of the quay, into the store ({Game.I.CurrentMap}/{Game.I.CurrentSpawn}; asleep {Dream.I.Dreaming})", In("harbour_in", "hb_drain_in") && Dream.I.Dreaming);
            // the way back down it is a dreamer's too
            yield return SeaTest.Walk(Vector2.up, 2f, () => Game.I.CurrentMap != "harbour_in" || Game.Busy);
            yield return SeaTest.Scene(0.8f);
            Check($"asleep, back down it to the bottom ({Game.I.CurrentMap}/{Game.I.CurrentSpawn}; at {At().x:0},{At().y:0})", In("harbour", "hb_drain") && Dream.I.Dreaming && At().y > 352);
            yield return SeaTest.Walk(Vector2.up, 3f, () => Game.I.CurrentMap != "harbour" || Game.Busy);
            yield return SeaTest.Scene(0.8f);
            int hp = p.health.hp;
            yield return SeaTest.Sleep(false);
            Check($"he wakes in the store, dry ({Game.I.CurrentMap}; life {hp} -> {p.health.hp})", Game.I.CurrentMap == "harbour_in" && p.health.hp == hp);
            yield return SeaTest.Walk(Vector2.up, 1.2f);
            Check($"awake, the drain is no way out ({Game.I.CurrentMap})", Game.I.CurrentMap == "harbour_in");
            yield return t.Shot("h3-the-bonded-store", 0.3f);
            // the bolt of the grille, and the bar of the door
            yield return SeaTest.Put(3 * Cw + 40, 82, Facing.Up);
            yield return Press(Controls.Interact);
            Check($"the bolt of the grille comes back ({Story.Has("on_hb_store_bolt")})", Story.Has("on_hb_store_bolt"));
            yield return SeaTest.Put(3 * Cw + 60, 128, Facing.Left);
            yield return SeaTest.Walk(Vector2.left, 2.5f, () => At().x < 3 * Cw - 30);
            yield return SeaTest.Scene(0.8f);
            Check($"and through it is the customs hall (at {At().x:0},{At().y:0})", At().x < 3 * Cw - 16 && At().x > 2 * Cw);
            yield return PutIn(3 * Cw + 208, 194, Facing.Down);
            yield return Press(Controls.Interact);
            Check($"the bar of the store's door lifts out ({Story.Has("on_hb_customs_latch")})", Story.Has("on_hb_customs_latch"));
            yield return SeaTest.Walk(Vector2.down, 3f, () => Game.I.CurrentMap != "harbour_in" || Game.Busy);
            yield return SeaTest.Scene(0.8f);
            bool outByDoor = In("harbour", "hb_customs_1");
            yield return SeaTest.Walk(Vector2.up, 3f, () => Game.I.CurrentMap != "harbour" || Game.Busy);
            yield return SeaTest.Scene(0.8f);
            Check($"out by it on to the quay ({outByDoor}), and in by it again ({Game.I.CurrentMap}/{Game.I.CurrentSpawn})", outByDoor && In("harbour_in", "hb_customs_1_in"));

            // ================================================================== the Harbour Fire: barred, from the mole
            yield return SeaTest.Enter("harbour", "hf_door");
            yield return SeaTest.Walk(Vector2.up, 1.2f);
            Check($"the door of the Harbour Fire is barred ({Game.I.CurrentMap}, y {At().y:0})", Game.I.CurrentMap == "harbour");
            float fogBefore = Sky.FogWanted;
            yield return t.Shot("h4-the-harbour-fire-cold", 0.3f);
            // ...and come into by the foot of its ash shaft
            yield return SeaTest.Sleep(true);
            yield return SeaTest.Put(624, 738, Facing.Up);
            yield return t.Shot("h5-the-ash-shaft", 0.3f);
            yield return SeaTest.Walk(Vector2.up, 3f, () => Game.I.CurrentMap != "harbour" || Game.Busy);
            yield return SeaTest.Scene(0.8f);
            Check($"asleep, up the ash shaft at the foot of the mole, into the tower ({Game.I.CurrentMap}/{Game.I.CurrentSpawn})", In("harbour_in", "hf_ash_in") && Dream.I.Dreaming);
            hp = p.health.hp;
            yield return SeaTest.Sleep(false);
            Check($"he wakes in the tower, dry (life {hp} -> {p.health.hp})", Game.I.CurrentMap == "harbour_in" && p.health.hp == hp);
            yield return SeaTest.Put(2 * Cw + 208, 2 * Ch + 194, Facing.Down);
            yield return Press(Controls.Interact);
            Check($"the bar of its door lifts out ({Story.Has("on_hf_bar")})", Story.Has("on_hf_bar"));
            // up the ladder
            yield return SeaTest.Put(2 * Cw + 196, 2 * Ch + 66, Facing.Up);
            yield return SeaTest.Walk(Vector2.up, 3f, () => At().x > 3 * Cw || Game.Busy);
            yield return SeaTest.Scene(0.8f);
            Check($"up the ladder is the fire (at {At().x:0},{At().y:0})", At().x > 3 * Cw && At().x < 4 * Cw && At().y > 2 * Ch);
            yield return t.Shot("h6-the-fire-laid", 0.3f);
            // the Wakefire, put to it
            Prop fire = null;
            foreach (var pr in Map.Current.props) if (pr && pr.Kind == "brazier" && pr.data.id == "harbour_fire") fire = pr;
            yield return SeaTest.Put(3 * Cw + 208, 2 * Ch + 138, Facing.Up);
            Items.Chosen = "wakefire";
            yield return Press(Controls.Item, 1.0f);
            yield return SeaTest.Scene(1.0f, 60f);
            Check($"the Wakefire lights it ({(fire ? fire.lit : false)}; the story knows: {Story.Has("on_harbour_fire")}, {Story.Has("harbour_fire_lit")}; its picture: {(fire ? fire.sr.sprite.texture.name : "none")})",
                fire && fire.lit && Story.Has("on_harbour_fire") && Story.Has("harbour_fire_lit") && fire.sr.sprite.texture.name.StartsWith("cresset_lit"));
            string fireSaved = $"{Save.Read()?.map}/{Save.Read()?.spawn}", cameIn = $"{Game.I.CurrentMap}/{Game.I.CurrentSpawn}";
            yield return t.Shot("h7-the-fire-lit", 0.4f);
            // down, and out by the door
            yield return SeaTest.Put(3 * Cw + 172, 2 * Ch + 170, Facing.Up);
            yield return SeaTest.Walk(Vector2.up, 3f, () => Game.I.CurrentSpawn == "hf_base_up" || Game.Busy);
            yield return SeaTest.Scene(0.8f);
            bool down = Game.I.CurrentSpawn == "hf_base_up" && At().x < 3 * Cw;
            yield return SeaTest.Put(2 * Cw + 208, 2 * Ch + 190, Facing.Down);
            yield return SeaTest.Walk(Vector2.down, 3f, () => Game.I.CurrentMap != "harbour_in" || Game.Busy);
            // (he is shown what the fire lights: a picture of it once the eye has got there and stopped)
            {
                Vector2 last = PixelView.I.focus; float still = 0;
                for (float w = 0; w < 25f; w += Time.deltaTime)
                {
                    var f = PixelView.I.focus;
                    still = Vector2.Distance(f, last) < 0.01f ? still + Time.deltaTime : 0; last = f;
                    // (...and what is being said about it is all in the box: the pages are left up a little longer for that)
                    if (Story.Has("fire_seen") && Vector2.Distance(f, Player.I.pos) > 5f && still > 0.5f)
                    {
                        float turn = DialogueBox.AutoAdvance;
                        DialogueBox.AutoAdvance = 1.2f;
                        for (float u = 0; u < 8f && !(DialogueBox.I && DialogueBox.I.Busy && DialogueBox.I.PageShown); u += Time.deltaTime) yield return null;
                        yield return t.Shot("h8a-the-prompt", 0.1f);
                        DialogueBox.AutoAdvance = turn;
                        break;
                    }
                    yield return null;
                }
            }
            yield return SeaTest.Scene(1.0f, 60f);
            Check($"down the hatch ({down}) and out by the door on to the mole ({Game.I.CurrentMap}/{Game.I.CurrentSpawn})", down && In("harbour", "hf_door"));
            bool tower = false;
            foreach (var pr in Map.Current.props) if (pr && pr.sr && pr.sr.enabled && pr.data != null && pr.data.s != null && pr.data.s.StartsWith("harbour_fire_lit")) tower = true;
            Check($"on the mole the tower is burning ({tower}); he has been shown what it lights ({Story.Has("fire_seen")}); the fog is thinner ({fogBefore:0.0} -> {Sky.FogWanted:0.0})",
                tower && Story.Has("fire_seen") && Sky.FogWanted < fogBefore - 0.3f);
            yield return new WaitForSeconds(2.5f);
            yield return t.Shot("h8-the-harbour-fire-burning", 0.4f);
            yield return SeaTest.Walk(Vector2.up, 3f, () => Game.I.CurrentMap != "harbour" || Game.Busy);
            yield return SeaTest.Scene(0.8f);
            Check($"and its door is a door now ({Game.I.CurrentMap}/{Game.I.CurrentSpawn})", In("harbour_in", "hf_door_in"));
            // (the save made as it was lit says this room, and not the office at the map's first door)
            Check($"the journey saved as the fire was lit picks up where he came in ({fireSaved})", fireSaved == cameIn && !fireSaved.EndsWith("/"));
            // the fire is still burning when the room is come back to
            yield return SeaTest.Enter("harbour_in", "hf_top_dn");
            fire = null;
            foreach (var pr in Map.Current.props) if (pr && pr.Kind == "brazier" && pr.data.id == "harbour_fire") fire = pr;
            Check($"come back to, the fire is burning ({(fire ? fire.lit : false)})", fire && fire.lit);
            // ================================================================== the Lead: the pilot sounds for whoever walks his bottom
            Story.DreamsQuiet = false;
            yield return SeaTest.Enter("harbour", "quay");
            Enemy.Frozen = false;
            Game.I.EnterMap("harbour", "quay");                        // (again: Enter cleared the bottom of what hangs over it)
            Fade.Set(0);
            p.SetState(Player.State.Free, "idle");
            yield return new WaitForSeconds(0.4f);
            int leads = 0; Lead near = null;
            foreach (var e in Enemy.All) if (e is Lead l) { leads++; if (!near || Vector2.Distance(l.home, Map.ToWorld(548, 446)) < Vector2.Distance(near.home, Map.ToWorld(548, 446))) near = l; }
            Check($"three leads hang over the harbour ({leads}); awake on the quay none of them is anywhere ({(near ? near.Present : true)})", leads == 3 && near && !near.Present);
            yield return SeaTest.Sleep(true);
            yield return SeaTest.Put(548, 452, Facing.Down);
            // stood still under it: the shadow comes, then the lead
            hp = p.health.hp;
            bool aimed = false, fell = false;
            for (float w = 0; w < 9f && near && near.s != Lead.S.Down; w += Time.deltaTime)
            {
                aimed |= near.s == Lead.S.Aim; fell |= near.s == Lead.S.Fall;
                yield return null;
            }
            yield return SeaTest.Scene(0.3f);
            Check($"asleep on the bottom, stood still: its shadow came ({aimed}), it fell ({fell}), and it cost him a flame ({hp} -> {p.health.hp}); he was told what it was ({Story.Count("lead_coming")})",
                aimed && fell && p.health.hp == hp - 1 && Story.Count("lead_coming") == 1);
            yield return t.Shot("h9-the-lead-down", 0.1f);
            // the next cast: he steps out from under it
            for (float w = 0; w < 9f && near && near.s != Lead.S.Aim; w += Time.deltaTime) yield return null;
            hp = p.health.hp;
            p.health.invulnerable = 0;
            yield return SeaTest.Walk(Vector2.right, 1.3f);
            for (float w = 0; w < 4f && near && near.s != Lead.S.Down; w += Time.deltaTime) yield return null;
            Check($"stepped out from under the shadow, it finds only sand ({hp} -> {p.health.hp}; it lies at {(near ? Px(near.pos).x : 0):0}, he stands at {At().x:0})", near && near.s == Lead.S.Down && p.health.hp == hp);
            // on the bottom its line is taut: two strokes
            if (near)
            {
                var at = Px(near.pos);
                yield return SeaTest.Put(at.x + 13, at.y, Facing.Left);
                for (int k = 0; k < 6 && near.s != Lead.S.Lost; k++)
                {
                    if (near.s != Lead.S.Down) { for (float w = 0; w < 9f && near.s != Lead.S.Down; w += Time.deltaTime) yield return null; at = Px(near.pos); yield return SeaTest.Put(at.x + 13, at.y, Facing.Left); }
                    Controls.FakePress = Controls.Attack;
                    yield return new WaitForSeconds(0.45f);
                }
                yield return SeaTest.Scene(0.4f);
            }
            Check($"two strokes at its line part it: the lead stays on the bottom for good ({(near ? near.s.ToString() : "gone")}; the story knows: {Story.Has("dead_hb_lead0")}; told once: {Story.Count("lead_lost")})",
                near && near.s == Lead.S.Lost && Story.Has("dead_hb_lead0") && Story.Count("lead_lost") == 1);
            yield return t.Shot("h10-the-lead-lost", 0.2f);
            // ================================================================== everybody has something to say
            // every one of the harbour's people, asleep where he stopped and as he is in the dream: spoken to twice, start to finish
            {
                int spoke = 0, errors = 0;
                var who = new System.Collections.Generic.HashSet<string>();
                var stuck = new System.Collections.Generic.List<string>();
                void Heard(string msg, string trace, LogType type) { if (type == LogType.Exception || type == LogType.Error) errors++; }
                Application.logMessageReceived += Heard;
                foreach (var map in new[] { "harbour", "harbour_in" })
                {
                    yield return SeaTest.Enter(map, null);
                    foreach (var n in Npc.All.ToArray())
                    {
                        if (!n || n.talk == null) continue;
                        for (int k = 0; k < 2; k++)
                        {
                            Story.Run(n.talk(), n);
                            float w = 0;
                            // (a press finishes the page, the next one turns it)
                            while (Story.I.Running && w < 30f)
                            {
                                w += Time.unscaledDeltaTime;
                                Controls.FakePress = DialogueBox.I && DialogueBox.I.Busy ? Controls.Interact : null;
                                yield return null;
                            }
                            Controls.FakePress = null;
                            if (Story.I.Running) { stuck.Add(map + "/" + n.id); Story.Abort(); break; }
                            spoke++; who.Add(n.id);
                            yield return null;
                        }
                    }
                }
                Application.logMessageReceived -= Heard;
                Check($"everybody in the harbour has his say, awake and asleep, twice over: {who.Count} of them, {spoke} speeches, {errors} errors (never finished: {(stuck.Count == 0 ? "none" : string.Join(", ", stuck))})",
                    who.Count >= 30 && errors == 0 && stuck.Count == 0);
            }
            t.Note(bad == 0 ? "harbour: all ok" : $"harbour: {bad} FAILED");
        }
    }
}
