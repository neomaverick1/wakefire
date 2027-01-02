// Moving through Ashkel: walking off the edge of one place into the next (with a dithered
// fade), saving on arrival, falling and getting back up, and the things every map shares:
// chests, locked doors, blocks to shove and the plates they press.
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public partial class Game
    {
        public string CurrentMap, CurrentSpawn;
        /// <summary>How many ways in and out he has gone through since the game was started.</summary>
        public static int Passed;
        public static bool Busy;
        bool exitArmed;

        public void Go(string map, string spawn, MarkerJson by = null)
        {
            if (Busy) return;
            StartCoroutine(GoRoutine(map, spawn, by));
        }

        /// <summary>The insides of a town's houses are a map of their own: rooms, not a place with a name.</summary>
        public static bool Houses(string map) => !string.IsNullOrEmpty(map) && map.EndsWith("_in");

        /// <summary>The place a map belongs to on the world map: itself, or for the rooms of a town's houses, the town.</summary>
        public static string Outer(string map) => map == "vell_in" || map == "roofs" ? "lowtown" : map == "tock_in" ? "cliffs" : Houses(map) ? map.Substring(0, map.Length - 3) : map;

        IEnumerator GoRoutine(string map, string spawn, MarkerJson by = null)
        {
            Busy = true;
            Passed++;
            var p = Player.I;
            if (p) p.SetState(Player.State.Cutscene);
            // (in at the doorway, if it is one: he walks through it)
            var hole = p && by != null ? Doorways.For(by) : null;
            if (hole != null) yield return Doorways.In(p, hole);
            else if (p && by != null) yield return Doorways.Leave(p, p.Moved.sqrMagnitude > 0.5f ? p.Moved.normalized : p.Dir);
            else yield return Fade.Out(0.22f);
            bool newPlace = map != CurrentMap;
            string was = CurrentMap;
            // (going indoors: where the door was, for the world map)
            if (p && (Houses(map) || map == "roofs") && !Houses(was) && was != "roofs") { Story.SetCount("outer_x", Mathf.RoundToInt(p.pos.x * 16f)); Story.SetCount("outer_y", Mathf.RoundToInt(-p.pos.y * 16f)); }
            EnterMap(map, spawn);
            if (Dream.I && Dream.I.Sweeping) Dream.I.SetInstant(Dream.I.Dreaming);      // (the ring belongs to the place he left)
            Save.Write(map, CurrentSpawn ?? spawn);
            // into a house, or from one room of it to another: the room says what it is; out of one, the town does not need to
            // (one with a name of its own says that first, whichever way he comes in)
            if (newPlace && Places.Own(map)) Notices.Place(map);
            else if (Houses(map)) { if (Rooms.I && Rooms.I.current != null && !string.IsNullOrEmpty(Rooms.I.current.name)) Notices.Room(Rooms.I.current.name); }
            else if (newPlace && !Houses(was)) Notices.Place(map);
            yield return null;
            hole = p ? Doorways.Behind(p.pos, p.Dir) : null;
            var rungs = hole == null && p ? Doorways.LadderAt(p.pos) : null;
            if (rungs != null) yield return Doorways.DownLadder(p, rungs);
            else if (hole != null) { p.SetState(Player.State.Cutscene); yield return Doorways.Out(p, hole); }
            else if (p && by != null) yield return Doorways.Arrive(p);
            else yield return Fade.In(0.22f);
            if (p) { p.SetState(Player.State.Free, "idle"); CameOut(p); }
            Busy = false;
        }

        /// <summary>He stands with his back to the way he came by. If the stick is still pushed at it, that push is over.</summary>
        static void CameOut(Player p) { if (Vector2.Dot(Controls.MoveVector, p.Dir) < -0.12f) Controls.Hush(); }

        float darkFor;

        void Update()
        {
            TouchControls.Poll();
            if (Paused) return;
            Save.PlayTime += Time.unscaledDeltaTime;
            var p = Player.I;
            var m = Map.Current;
            Vector2 was = seenAt;
            // (the step he took from there to here may have been the last frame's, and that may have been the long one: a stutter once carried him
            // clean through a gate and out of the country, because it was measured by the short frame after it)
            float step = Mathf.Max(Time.deltaTime, seenFor);
            seenFor = Time.deltaTime;
            if (p) seenAt = p.pos;
            if (!p || !m || Busy) return;
            if (p.state == Player.State.Dead) { StartCoroutine(Respawn()); return; }
            // (a way out is a way out however he comes at it: head over heels, behind his shield, or with the blade out. Only a ladder or a hole wants him on his feet)
            bool free = p.state == Player.State.Free, rolls = p.state == Player.State.Roll;
            if (!free && !rolls && p.state != Player.State.Guard && p.state != Player.State.Attack) return;
            // nothing may leave him walking about in the dark: if the screen is still black with nobody holding it so
            // (no scene playing, no title up, no way through a door), the game lifts it itself
            if (Fade.Amount > 0.98f && Title.I == null && !(Story.I && Story.I.Running))
            {
                darkFor += Mathf.Min(Time.unscaledDeltaTime, 0.1f);          // (one long frame, while a town is being put up, is one frame)
                if (darkFor > 1.2f) { darkFor = 0; Debug.LogWarning("[game] the screen was left dark; lifting it"); StartCoroutine(Fade.In(0.4f)); }
            }
            else darkFor = 0;
            bool inside = false;
            foreach (var mk in m.data.markers)
            {
                // a way out to another place; or a way that comes out somewhere else in this one (a burrow, a ladder)
                bool warp = mk.kind == "warp";
                if (mk.kind != "exit" && !(warp && free)) continue;
                if (!Map.Wanted(mk.need)) continue;                  // (a way that the story has opened, or shut)
                var a = Map.ToWorld(mk.x, mk.y + mk.h);
                var r = new Rect(a.x, a.y, mk.w / 16f, mk.h / 16f);
                if (!r.Contains(p.pos) && !Swept(r, was, p.pos, step * (rolls ? 1.6f : 1f))) continue;
                inside = true;
                if (!exitArmed) continue;
                if (!string.IsNullOrEmpty(mk.who) && !ExitOpen(mk.who, p.pos)) continue;
                if (p.Pushing || Stone.Covers(r)) continue;          // (his weight is on a stone, not on what the stone was standing on)
                if (warp) StartCoroutine(WarpRoutine(mk));
                else Go(mk.id, mk.text, mk);
                return;
            }
            if (!inside) exitArmed = true;
        }

        Vector2 seenAt;
        float seenFor;

        /// <summary>What a way out waits for: a flag of the story; or "@dream", a way that is only there for a man with his
        /// eyes shut (down a drain to the bottom of a sea that a dreamer does not have).</summary>
        public static bool ExitOpen(string need, Vector2 at) => need == "@dream" ? Dream.I && Dream.I.IsDreamAt(at) : Story.Has(need);

        /// <summary>Did he pass through this on his way from there to here? (One frame's walk: anything longer was
        /// not a walk, and counts for nothing.)</summary>
        static bool Swept(Rect r, Vector2 a, Vector2 b, float dt)
        {
            float d = Vector2.Distance(a, b);
            // (a frame that took a third of a second is a long step, and still a step: he was once walked clean through a stair)
            if (d < 0.02f || d > Mathf.Max(1.2f, 7f * dt)) return false;
            int n = Mathf.CeilToInt(d / 0.08f);
            for (int i = 1; i < n; i++) if (r.Contains(Vector2.Lerp(a, b, i / (float)n))) return true;
            return false;
        }

        /// <summary>Would this step take him through a way out of here? (Somebody who is knocked over is not knocked out of the house.)</summary>
        public static bool Leaves(Vector2 a, Vector2 b)
        {
            if (!Map.Current) return false;
            foreach (var mk in Map.Current.data.markers)
            {
                if (mk.kind != "exit" || !Map.Wanted(mk.need)) continue;
                var c = Map.ToWorld(mk.x, mk.y + mk.h);
                var r = new Rect(c.x, c.y, mk.w / 16f, mk.h / 16f);
                if (!r.Contains(a) && (r.Contains(b) || Swept(r, a, b, 1f))) return true;
            }
            return false;
        }

        /// <summary>Through a burrow or up a ladder: in at one end, and out at the other end of it on the same floor.</summary>
        IEnumerator WarpRoutine(MarkerJson mk)
        {
            Passed++;
            Busy = true;
            var p = Player.I;
            bool ladder = mk.id == "ladder";
            var rungs = ladder ? Doorways.LadderAt(p.pos) : null;
            var mouth = ladder ? null : Doorways.For(mk);
            if (rungs != null) yield return Doorways.UpLadder(p, rungs);
            else if (mouth != null) { Sfx.Play("roll", 0.6f, 0.05f); yield return Doorways.In(p, mouth); }
            else
            {
                p.SetState(Player.State.Cutscene, ladder ? "idle" : "roll");
                Sfx.Play(ladder ? "step_wood0" : "roll", 0.7f, 0.05f);
                yield return Fade.Out(0.2f);
            }
            var sp = Map.Current.Marker("spawn", mk.text);
            if (sp != null)
            {
                var at = Map.ToWorld(sp.x, sp.y);
                p.pos = at;
                p.transform.position = new Vector3(at.x, at.y, 0);
                p.Face(Facing.Down);
                if (Rooms.I) Rooms.I.Jump(at);
                View.SnapTo(at);
            }
            exitArmed = false;
            yield return null;
            // (up a ladder is up out of a hole in the floor of the room over it; or at the head of one, and down it)
            var hole = ladder || mouth != null ? Doorways.Behind(p.pos, p.Dir) : null;
            rungs = ladder && hole == null ? Doorways.LadderAt(p.pos) : null;
            if (hole != null) yield return Doorways.Out(p, hole);
            else if (rungs != null) yield return Doorways.DownLadder(p, rungs);
            else { if (ladder) Sfx.Play("step_wood1", 0.7f, 0.05f); yield return Fade.In(0.22f); }
            p.SetState(Player.State.Free, "idle");
            CameOut(p);
            Busy = false;
            if (!ladder && Story.I) Story.I.Burrowed();
        }

        /// <summary>He has gone down a hole that has a floor under it: he comes down on that floor, on another
        /// map or in another room of this one.</summary>
        public void Drop(string map, string spawn)
        {
            if (!Busy) StartCoroutine(DropRoutine(map, spawn));
        }

        IEnumerator DropRoutine(string map, string spawn)
        {
            Busy = true;
            var p = Player.I;
            yield return Fade.Out(0.22f);
            if (map == CurrentMap)
            {
                var sp = Map.Current.Marker("spawn", spawn) ?? Map.Current.Marker("spawn");
                var at = Map.ToWorld(sp.x, sp.y);
                p.pos = at;
                p.transform.position = new Vector3(at.x, at.y, 0);
                if (Rooms.I) Rooms.I.Jump(at);
                View.SnapTo(at);
                exitArmed = false;
            }
            else
            {
                EnterMap(map, spawn);
                Save.Write(map, spawn);
                Notices.Place(map);
            }
            p.SetState(Player.State.Cutscene, "hurt");
            yield return null;
            var fade = StartCoroutine(Fade.In(0.25f));
            yield return p.Land();
            yield return fade;
            Busy = false;
            if (Story.I) Story.I.CameDown();
        }

        IEnumerator Respawn()
        {
            Busy = true;
            yield return new WaitForSeconds(1.6f);
            yield return Fade.Out(0.6f);
            // where to pick up: here, at the player's own save, or the title
            yield return Fallen.Ask(CurrentMap);
            var p = Player.I;
            p.health.hp = p.health.max;
            p.health.invulnerable = 1.5f;
            if (Dream.I.Dreaming) Dream.I.SetInstant(false);
            if (Fallen.Choice == Fallen.ToTitle)
            {
                // he fell, so the game's own save still stands at the way into this place
                p.SetState(Player.State.Free, "idle");
                Busy = false;
                Title.Show();
                Fade.Set(0);
                yield break;
            }
            var saved = Fallen.Choice == Fallen.LoadSave ? Save.Read(Fallen.Slot) : null;
            if (saved != null) { Save.Use(Fallen.Slot); Begin(saved); }
            else
            {
                EnterMap(CurrentMap, CurrentSpawn);
                p.SetState(Player.State.Free, "idle");
            }
            yield return Fade.In(0.5f);
            Busy = false;
        }

        /// <summary>Go back to what one of the three journeys last saved, from the pause screen. That
        /// journey becomes the one in play.</summary>
        public void LoadGame(int slot)
        {
            var d = Save.Read(slot);
            if (d == null || Busy) return;
            StartCoroutine(LoadRoutine(slot, d));
        }

        IEnumerator LoadRoutine(int slot, SaveData d)
        {
            Busy = true;
            var p = Player.I;
            if (p) p.SetState(Player.State.Cutscene);
            yield return Fade.Out(0.35f);
            Save.Use(slot);
            Begin(d);
            yield return null;
            yield return Fade.In(0.4f);
            Busy = false;
        }

        /// <summary>Puts down the enemy a map marker stands for.</summary>
        public static Enemy SpawnEnemy(MarkerJson mk)
        {
            if ((mk.who == "unremembered" || mk.who == "bearer") && Story.Has("chapter2_done")) return null;      // they are asleep now, like everyone else up there
            if (!Map.Wanted(mk.need)) return null;                                           // not in the story yet (or no longer)
            if (Story.FirstNight && Game.I.CurrentMap != "crypt") return null;             // the first night: nothing has come down out of the hills yet
            // the sky has a say: under the sun the night's own do not walk, and with no moon nothing's shadow stays up
            if (Sky.Open(Game.I.CurrentMap) && ((Sky.Day && Story.NightOnly(mk.who)) || (Sky.Raining && mk.who == "stayup"))) return null;
            var at = Map.ToWorld(mk.x, mk.y);
            Enemy e = mk.who switch
            {
                "crab" => Crab.Spawn(at),
                "jackal" => Jackal.Spawn(at),
                "den_mother" => DenMother.Spawn(at),
                "herdsman" => Herdsman.Spawn(at),
                "moth" => Moth.Spawn(at),
                "sentinel" => Sentinel.Spawn(at),
                "unremembered" => Shade.Spawn(at),
                "ushabti" => Ushabti.Spawn(at),
                "scarab" => Scarab.Spawn(at),
                "clay_red" => Spearman.Spawn(at),
                "clay_blue" => Slinger.Spawn(at),
                "last_piece" => LastPiece.Spawn(at),
                "bearer" => LampBearer.Spawn(at),
                "warden" => Warden.Spawn(at),
                "sun_roller" => SunRoller.Spawn(at),
                "vulture" => Vulture.Spawn(at),
                "medusa" => Medusa.Spawn(at),
                "thurifer" => Thurifer.Spawn(at),
                "glass" => BurningGlass.Spawn(at),
                "snuffer" => Snuffer.Spawn(at),
                "wick" => Wick.Spawn(at),
                "dragnet" => Dragnet.Spawn(at),
                "lead" => Lead.Spawn(at),
                "stayup" => StayUp.Spawn(at),
                "yawn" => Yawn.Spawn(at),
                "watch" => SleepWatch.Spawn(at),
                "debt" => Debt.Spawn(at),
                "reach" => Reach.Spawn(at),
                "underbed" => Underbed.Spawn(at),
                "seal" => Seal.Spawn(at),
                // (one lying on the bottom of the sea is there only for a dreamer: awake it is under the water)
                "holdfast" => Holdfast.Spawn(at, Map.Current && Map.Current.HasBed && Player.OverPit(at) ? WorldLayer.Dream : WorldLayer.Both),
                "loosejar" => LooseJar.Spawn(at),
                "bower" => Bower.Spawn(at),
                "raft" => Raft.Spawn(at),
                _ => null,
            };
            if (!e) return null;
            e.markerId = mk.id;
            if (!string.IsNullOrEmpty(mk.text) && mk.text.StartsWith("once")) e.spawnId = mk.id;
            if (e is SleepWatch sw) sw.SetBeat(mk.text);
            if (e is Reach rc) rc.Read(mk.text);
            if (e is LooseJar lj) lj.SetBeat(mk.text);
            if (e is Raft rf) rf.SetBeat(mk.text);
            if (e is Seal sl) sl.SetBeat(mk.text);
            // "hold:FLAG": a clay soldier that stands like the statue it is until the story has that flag
            if (e is ClaySoldier cs && !string.IsNullOrEmpty(mk.text) && mk.text.Contains("hold:"))
                cs.holdFlag = mk.text.Substring(mk.text.IndexOf("hold:") + 5).Split(' ')[0];
            return e;
        }

        /// <summary>After a map loads: enemies from its markers, and the state of shared things.</summary>
        void Populate(Map m)
        {
            // a floor of rooms fills each room as Azar walks into it (World/Rooms.cs)
            if (!Rooms.I)
                foreach (var mk in m.data.markers)
                {
                    if (mk.kind != "enemy") continue;
                    if (!string.IsNullOrEmpty(mk.id) && Story.Has("dead_" + mk.id)) continue;
                    SpawnEnemy(mk);
                }
            var cut = new List<Prop>();
            foreach (var pr in m.props)
            {
                if (!pr) continue;
                switch (pr.Kind)
                {
                    case "chest":
                        if (Story.Has("chest_" + pr.data.id)) pr.SetSprite(pr.data.s + "_open", pr.data.px, pr.data.py);
                        break;
                    case "bigchest":
                        if (Story.Has("chest_" + pr.data.id)) pr.SetSprite("bigchest_open", pr.data.px, pr.data.py);
                        break;
                    case "roots":
                        if (Story.Has("cut_" + pr.data.id)) cut.Add(pr);
                        break;
                    case "lockdoor":
                    case "bigdoor":
                        if (Story.Has("door_" + pr.data.id)) pr.Open();
                        break;
                }
            }
            foreach (var pr in cut) { m.props.Remove(pr); pr.Clear(); }
        }

        /// <summary>Chests, doors and other things every map shares. Returns true if handled.</summary>
        public static bool CommonProp(Prop p)
        {
            var pl = Player.I;
            switch (p.Kind)
            {
                case "chest":
                    if (Story.Has("chest_" + p.data.id)) { Story.Run(Story.Narrate("Empty. You already have what was in it.")); return true; }
                    Story.Run(OpenChest(p));
                    return true;
                case "bigchest":
                    if (Story.Has("chest_" + p.data.id)) { Story.Run(Story.Narrate("Empty. What was in it is yours now.")); return true; }
                    Story.Run(OpenBigChest(p));
                    return true;
                case "roots":
                    Story.Run(Story.Narrate(pl.hasSword ? "Olive roots, as thick as your arm, grown right across the way.^This is what the blade is for."
                                                        : string.IsNullOrEmpty(p.data.text) ? "Roots, grown right across the way." : p.data.text));
                    return true;
                case "rksocket": Story.Run(Story.I.RookSocket()); return true;
                case "rkwall": Story.Run(Story.Narrate("Bricks, put in by somebody in a hurry, in a place where there used to be a door.^You knock. They ring. It would want a much bigger fist than yours.")); return true;
                case "windkey": case "crank":
                    { var w = Works.Of(p); if (w) w.Turn(); }
                    return true;
                case "lockdoor":
                    if (p.data.id != null && p.data.id.StartsWith("vl_"))
                    {
                        // (a door of the Vell: their master key opens it and is not used up. No other key does: a small key is some other place's, and would be missed there)
                        if (!Story.Has("vell_master"))
                        {
                            Story.Run(Story.Narrate("Locked. No keyhole to speak of: a slot the width of a fingernail, very clean.^Whatever opens this was cut by somebody with small, careful hands."));
                            return true;
                        }
                        Story.Set("door_" + p.data.id);
                        foreach (var half in Map.Current.props.ToArray()) if (half && half.Kind == "lockdoor" && half.data.id == p.data.id) half.Open();
                        Sfx.Play("unlock");
                        return true;
                    }
                    if (pl.keys <= 0) { Story.Run(Story.Narrate("Locked. A small bronze keyhole, green with age.")); return true; }
                    pl.keys--;
                    Story.Set("door_" + p.data.id);
                    p.Open();
                    Sfx.Play("unlock");
                    return true;
                case "dreamthing":
                case "dreamlock":
                case "plankgap":
                case "bluelamp":
                case "scale":
                    return Pocket.Look(p);
                case "standard":
                    Story.Run(Story.I.LowerStandard(p));
                    return true;
                case "bigdoor":
                {
                    // every great door has a key that was made for it and for nothing else
                    bool tomb = Game.I.CurrentMap.StartsWith("tomb");
                    if (!Story.Has(tomb ? "ghostkey" : "bigkey"))
                    {
                        Story.Run(Story.Narrate(tomb
                            ? "The king's own door. Where the keyhole ought to be there is only the place where one was.^Whatever key fits this has been dead as long as he has."
                            : "A great door with a lock shaped like a bull's head.^It wants a bigger key than yours."));
                        return true;
                    }
                    Story.Set("door_" + p.data.id);
                    foreach (var pr in Map.Current.props.ToArray())
                        if (pr && pr.Kind == "bigdoor" && pr.data.id == p.data.id) pr.Open();
                    Sfx.Play("gate_open");
                    PixelView.I.Shake(2, 0.5f);
                    if (tomb)
                    {
                        Sfx.Play("ghost_door", 1f, 0f);
                        Story.Run(Story.Narrate("The ghost of a key goes into the ghost of a lock.^Something turns that has not turned in four hundred years.| It is not the door. The door just opens."));
                    }
                    return true;
                }
            }
            return false;
        }

        /// <summary>A great chest: he sets his shoulder to the lid, it goes back on its hinges with a groan,
        /// and whatever is inside lights the room before he has it in his hands.</summary>
        static IEnumerator OpenBigChest(Prop p)
        {
            var pl = Player.I;
            pl.Face(Facing.Up);
            if (pl.anim.model) { pl.SetState(Player.State.ItemGet, "open"); yield return Story.Wait(0.7f); }
            Sfx.Play("bigchest_open", 1f, 0f);
            PixelView.I.Shake(1, 0.3f);
            yield return Story.Wait(0.9f);
            PixelView.I.Shake(2, 0.22f);
            p.SetSprite("bigchest_open", p.data.px, p.data.py);
            Story.Set("chest_" + p.data.id);
            var glow = LightBlob.Create(p.transform, p.basePos + new Vector2(0, 0.6f), 0.5f, new Color(1f, 0.84f, 0.46f), 0.95f, true);
            glow.height = 0.8f;
            for (float t = 0; t < 1.1f; t += Time.deltaTime)
            {
                glow.radius = Mathf.Lerp(0.5f, 5.5f, t / 1.1f);
                if (Random.value < 0.6f) Fx.Sparks(p.basePos + new Vector2(Random.Range(-0.5f, 0.5f), 0.9f), new Color(1f, 0.9f, 0.55f), 1);
                yield return null;
            }
            yield return Story.Wait(0.3f);
            yield return Story.GiveItem(p.data.text ?? "shield");
            glow.radius = 3.2f; glow.intensity = 0.45f;
        }

        static IEnumerator OpenChest(Prop p)
        {
            var pl = Player.I;
            // he bends to it and throws the lid back
            if (pl.anim.model) { pl.SetState(Player.State.ItemGet, "open"); yield return Story.Wait(0.55f); }
            Sfx.Play("chest_open");
            p.SetSprite(p.data.s + "_open", p.data.px, p.data.py);
            Story.Set("chest_" + p.data.id);
            yield return Story.Wait(pl.anim.model ? 0.6f : 0.35f);
            string what = p.data.text ?? "shekels:10";
            if (what.StartsWith("shekels:"))
            {
                int n = int.Parse(what.Substring(8));
                pl.coins += n;
                yield return Story.ItemGet("gold_bar", $"{n} shekels!^Somebody in Ashkel saved up, and then fell asleep.");
            }
            else if (what == "key")
            {
                pl.keys++;
                yield return Story.ItemGet("small_key", "A small bronze key.^It will open one door in this place, and then it's done.");
            }
            else yield return Story.GiveItem(what);
        }
    }

    public partial class Prop
    {
        /// <summary>Doors swing away: the sprite goes, and so does the wall it made.</summary>
        /// <summary>Unlocked: the two leaves of a great door go back on the posts they hang on, and stand there from then on (atOnce: they have
        /// been standing there since he was last here). Whatever has no picture of itself open is out of the way.</summary>
        public void Open(bool atOnce = false)
        {
            if (solid != null) { Solids.Remove(solid); solid = null; }
            data.kind = "open";
            if (!Map.HasSprite(data.s + "_o4")) { sr.enabled = false; if (!atOnce) Fx.Dust(basePos, 6); return; }
            if (atOnce) Ajar(4);
            else StartCoroutine(Swing());
        }

        void Ajar(int k) => SetSprite(data.s + "_o" + k, data.px, data.py);

        System.Collections.IEnumerator Swing()
        {
            Fx.Dust(basePos, 5);
            for (int k = 1; k <= 4; k++)
            {
                Ajar(k);
                yield return new WaitForSeconds(k == 1 ? 0.16f : 0.11f);
            }
            Fx.Dust(basePos + new Vector2(-1f, 0), 2); Fx.Dust(basePos + new Vector2(1f, 0), 2);
        }
    }
}
