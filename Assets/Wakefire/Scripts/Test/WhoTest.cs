// Everybody the game can draw, in rows, on a plain floor: for looking at the figures side by side.
// Run with -wfScene who (six to a picture, standing, then going, then doing what they do).
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public static class WhoTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() { AutoTest.Scenes["sizes"] = Sizes; AutoTest.Scenes["heads"] = Heads; AutoTest.Scenes["show"] = Show; AutoTest.Scenes["real1"] = t => RealSheet(t, "real1", Foes1); AutoTest.Scenes["real2"] = t => RealSheet(t, "real2", Foes2); AutoTest.Scenes["real3"] = t => RealSheet(t, "real3", Foes3); AutoTest.Scenes["real4"] = t => RealSheet(t, "real4", Foes4); AutoTest.Scenes["foes1"] = t => FoeSheet(t, "foes1", Foes1); AutoTest.Scenes["foes2"] = t => FoeSheet(t, "foes2", Foes2); AutoTest.Scenes["foes3"] = t => FoeSheet(t, "foes3", Foes3); AutoTest.Scenes["foes4"] = t => FoeSheet(t, "foes4", Foes4); AutoTest.Scenes["foes"] = t => Together(t, "foes", FoesA, FoesB, FoesC); AutoTest.Scenes["who"] = Run; AutoTest.Scenes["everybody"] = t => Together(t, "everybody", Front, Second, Third, Back); AutoTest.Scenes["neighbours"] = t => Together(t, "neighbours", Near, Next, Far); AutoTest.Scenes["hero"] = Hero; }

        class Turn : MonoBehaviour { public SpriteAnim anim; void Update() { anim.Tick(Time.deltaTime); } }

        static SpriteAnim Figure(string look, string anim, Vector2 at, Facing f)
        {
            var go = new GameObject("Who " + look);
            go.transform.position = at;
            var srGo = new GameObject("Sprite");
            srGo.transform.SetParent(go.transform, false);
            var sr = srGo.AddComponent<SpriteRenderer>();
            sr.sharedMaterial = new Material(Map.SpriteMat);
            sr.sortingOrder = 20000 - Mathf.RoundToInt(at.y * 16f);
            var a = srGo.AddComponent<SpriteAnim>();
            a.sr = sr; a.modelAs = look;
            var sheet = Resources.Load<Texture2D>("Sprites/" + look) ? look : "sleeper_a";
            a.sheet = SpriteSheet.Load(sheet);
            a.Play(anim, f, true);
            go.AddComponent<Turn>().anim = a;
            return a;
        }

        static IEnumerator Run(AutoTest t)
        {
            Game.I.EnterMap("zig_3");
            Fade.Set(0);
            var v = PixelView.I;
            foreach (var n in new List<Npc>(Npc.All)) if (n) n.gameObject.SetActive(false);
            foreach (var e in new List<Enemy>(Enemy.All)) if (e) e.gameObject.SetActive(false);
            Player.I.SetState(Player.State.Cutscene, "idle"); Player.I.pos += new Vector2(0, -60);
            v.target = null; v.bounds = null; v.ambient = Color.white;
            var mid = Map.ToWorld(240, 210);
            v.SnapTo(mid);
            if (Hud.I) Hud.I.gameObject.SetActive(false);
            yield return new WaitForSeconds(0.5f);
            // (a plain floor under them, so that nothing but the figures is to be looked at)
            var white = new Texture2D(1, 1) { filterMode = FilterMode.Point }; white.SetPixel(0, 0, Color.white); white.Apply();
            var floor = new GameObject("Floor").AddComponent<SpriteRenderer>();
            floor.sprite = Sprite.Create(white, new Rect(0, 0, 1, 1), new Vector2(0.5f, 0.5f), 1f, 0, SpriteMeshType.FullRect);
            floor.sharedMaterial = new Material(Map.SpriteMat); floor.color = new Color(0.36f, 0.38f, 0.46f); floor.sortingOrder = 15000;
            floor.transform.position = mid; floor.transform.localScale = new Vector3(40, 30, 1);
            var who = ModelDefs.All();
            int shot = 0;
            // (-wfAnims talk,sleep,lie,sit : those four of everybody, in place of standing, walking and his back)
            var views = new[] { ("idle", Facing.Down), ("idle", Facing.Left), ("walk", Facing.Right), ("idle", Facing.Up) };
            var args = System.Environment.GetCommandLineArgs();
            int ask = System.Array.IndexOf(args, "-wfAnims");
            if (ask >= 0) { var want = args[ask + 1].Split(','); for (int i = 0; i < 4 && i < want.Length; i++) views[i] = (want[i].TrimEnd('<', '>'), want[i].EndsWith("<") ? Facing.Left : want[i].EndsWith(">") ? Facing.Right : Facing.Down); }
            for (int i = 0; i < who.Count; i += 4)
            {
                var made = new List<GameObject>();
                for (int k = 0; k < 4 && i + k < who.Count; k++)
                {
                    float x = mid.x - 7.2f + k * 4.8f;
                    int c = 0;
                    foreach (var (anim, f) in views)
                    {
                        var a = Figure(who[i + k], anim, new Vector2(x - 1.1f + (c % 2) * 2.2f, mid.y + 1.2f - (c / 2) * 3.6f), f);
                        made.Add(a.transform.parent.gameObject); c++;
                    }
                }
                yield return new WaitForSeconds(0.55f);
                yield return t.Shot($"{shot++:00}-" + string.Join("-", who.GetRange(i, Mathf.Min(4, who.Count - i))), 0f);
                foreach (var g in made) Object.Destroy(g);
                yield return null;
            }
        }

        static readonly string[] FoesA = { "snuffer", "wick", "dragnet", "stayup", "watchman", "debt", "seal", "print", "lead", "crab", "jackal" },
            FoesB = { "sentinel", "medusa", "thurifer", "glass", "shade", "ushabti", "clay_red", "clay_blue", "scarab", "bearer", "warden" },
            FoesC = { "holdfast", "loosejar", "moth", "vulture", "reach", "net" };
        static readonly string[] Foes1 = { "snuffer", "wick", "dragnet", "stayup", "watchman", "debt", "seal", "print" },
            Foes2 = { "lead", "crab", "jackal", "sentinel", "medusa", "thurifer", "glass", "shade" },
            Foes3 = { "ushabti", "clay_red", "clay_blue", "scarab", "bearer", "warden", "moth", "vulture" },
            Foes4 = { "holdfast", "loosejar", "reach", "net", "raft", "azar" };

        /// <summary>Eight enemies to a picture, each from the front and from the side, with room round it.</summary>
        static IEnumerator FoeSheet(AutoTest t, string name, string[] who)
        {
            Game.I.EnterMap("ashkel");
            Fade.Set(0);
            var v = PixelView.I;
            foreach (var n in new List<Npc>(Npc.All)) if (n) n.gameObject.SetActive(false);
            foreach (var e in new List<Enemy>(Enemy.All)) if (e) e.gameObject.SetActive(false);
            Player.I.SetState(Player.State.Cutscene, "idle"); Player.I.pos += new Vector2(0, -60);
            v.target = null; v.bounds = null;
            var mid = Map.ToWorld(480, 172);
            v.SnapTo(mid);
            if (Hud.I) Hud.I.gameObject.SetActive(false);
            yield return new WaitForSeconds(0.5f);
            for (int i = 0; i < who.Length; i++)
            {
                int col = i % 4, row = i / 4;
                var at = new Vector2(mid.x + (col - 1.5f) * 4.6f, mid.y + 1.4f - row * 4.8f);
                Figure(who[i], "idle", at + new Vector2(-1.05f, 0), Facing.Down);
                Figure(who[i], "idle", at + new Vector2(1.05f, 0), Facing.Left);
            }
            yield return new WaitForSeconds(0.8f);
            yield return t.Shot(name, 0f);
        }

        /// <summary>Eight enemies to a picture, made the way the game makes them (a marker each), standing where they were put.</summary>
        static IEnumerator RealSheet(AutoTest t, string name, string[] who)
        {
            Game.I.EnterMap("ashkel");
            Fade.Set(0);
            var v = PixelView.I;
            foreach (var n in new List<Npc>(Npc.All)) if (n) n.gameObject.SetActive(false);
            foreach (var e in new List<Enemy>(Enemy.All)) if (e) e.gameObject.SetActive(false);
            Player.I.SetState(Player.State.Cutscene, "idle"); Player.I.pos += new Vector2(0, -60);
            v.target = null; v.bounds = null;
            var mid = Map.ToWorld(480, 172);
            v.SnapTo(mid);
            if (Hud.I) Hud.I.gameObject.SetActive(false);
            yield return new WaitForSeconds(0.5f);
            for (int i = 0; i < who.Length; i++)
            {
                int col = i % 4, row = i / 4;
                string kind = who[i] == "watchman" ? "watch" : who[i] == "shade" ? "unremembered" : who[i];
                var mk = new MarkerJson { kind = "enemy", who = kind, id = "sheet" + i, x = 480 + Mathf.RoundToInt((col - 1.5f) * 74f), y = 172 - Mathf.RoundToInt((1.2f - row * 4.8f) * 16f) };
                var e = Game.SpawnEnemy(mk);
                if (!e) { Figure(who[i], "idle", Map.ToWorld(mk.x, mk.y), Facing.Down); Debug.Log("sheet: no enemy of the name " + kind + ", its figure stands in"); }
            }
            // (as they stand: nobody hunts anybody for a picture, and nothing is said over them)
            yield return new WaitForSeconds(0.35f);
            foreach (var e in new List<Enemy>(Enemy.All)) if (e) e.enabled = false;
            for (int q = 0; q < 4; q++)
            {
                if (Story.I && Story.I.Running) { Story.Abort(); Player.I.SetState(Player.State.Cutscene, "idle"); }
                yield return new WaitForSeconds(0.25f);
            }
            yield return t.Shot(name, 0f);
        }

        /// <summary>-wfShow "snuffer,wick,debt": up to six enemies as the game makes them (three to a row), standing where they were put, on a plain floor in a plain light
        /// (-wfShowAt "zig_3:240,210": where; "ashkel:480,172:night" leaves the place as it is, for what is only to be seen out of doors at night).</summary>
        static IEnumerator Show(AutoTest t)
        {
            var at = (Boot.Arg("-wfShowAt") ?? "zig_3:240,210").Split(':');
            var xy = at[1].Split(',');
            bool plain = at.Length < 3;
            Game.I.EnterMap(at[0]);
            Fade.Set(0);
            var v = PixelView.I;
            foreach (var n in new List<Npc>(Npc.All)) if (n) n.gameObject.SetActive(false);
            foreach (var e in new List<Enemy>(Enemy.All)) if (e) e.gameObject.SetActive(false);
            Player.I.SetState(Player.State.Cutscene, "idle"); Player.I.pos += new Vector2(0, -60);
            v.target = null; v.bounds = null;
            int mx = int.Parse(xy[0]), my = int.Parse(xy[1]);
            var mid = Map.ToWorld(mx, my);
            v.SnapTo(mid);
            if (Hud.I) Hud.I.gameObject.SetActive(false);
            if (plain)
            {
                v.ambient = Color.white;
                var white = new Texture2D(1, 1) { filterMode = FilterMode.Point }; white.SetPixel(0, 0, Color.white); white.Apply();
                var floor = new GameObject("Floor").AddComponent<SpriteRenderer>();
                floor.sprite = Sprite.Create(white, new Rect(0, 0, 1, 1), new Vector2(0.5f, 0.5f), 1f, 0, SpriteMeshType.FullRect);
                floor.sharedMaterial = new Material(Map.SpriteMat); floor.color = new Color(0.40f, 0.42f, 0.50f); floor.sortingOrder = -30000;
                floor.transform.position = mid; floor.transform.localScale = new Vector3(40, 30, 1);
                foreach (var pr in Map.Current.props) if (pr) pr.gameObject.SetActive(false);
            }
            yield return new WaitForSeconds(0.5f);
            var who = (Boot.Arg("-wfShow") ?? "snuffer").Split(',');
            for (int i = 0; i < who.Length && i < 6; i++)
            {
                int col = i % 3, row = i / 3;
                var facing = Facing.Down; string doing = "idle";      // ("name*:r": facing right; ":l", ":u"; ":walk", ":talk", ":sleep": what it is doing)
                foreach (var act in new[] { "walk", "talk", "sleep", "ring", "stone", "wake", "still" }) if (who[i].Contains(":" + act)) { doing = act; who[i] = who[i].Replace(":" + act, ""); }
                foreach (var tag in new[] { (":r", Facing.Right), (":l", Facing.Left), (":u", Facing.Up) }) if (who[i].Contains(tag.Item1)) { facing = tag.Item2; who[i] = who[i].Replace(tag.Item1, ""); }
                if (who[i].StartsWith("~"))       // ("~vell_orb": somebody who is a sheet of drawn pictures, put into the world as the game puts him)
                {
                    Npc.Create("show" + i, Map.ToWorld(mx + (col - 1) * 96, my - 22 + row * 84), who[i].Substring(1), doing, WorldLayer.Both, facing, false);
                    continue;
                }
                bool figure = who[i].EndsWith("*");             // ("lead*": its figure only, for what lives in the dream and would not be seen awake)
                string name = who[i].TrimEnd('*'), kind = name == "watchman" ? "watch" : name == "shade" ? "unremembered" : name;
                var mk = new MarkerJson { kind = "enemy", who = kind, id = "show" + i, x = mx + (col - 1) * 96, y = my - 22 + row * 84 };
                var e = figure ? null : Game.SpawnEnemy(mk);
                if (!e) { Figure(name, doing, Map.ToWorld(mk.x, mk.y), facing); if (!figure) Debug.Log("show: no enemy of the name " + kind + ", its figure stands in"); }
            }
            // (as they stand: nobody hunts anybody for a picture, and nothing is said over them; -wfShowRuns 2.5 lets them live that long first, for what is only seen moving)
            float runs = 0.35f;
            if (float.TryParse(Boot.Arg("-wfShowRuns") ?? "", System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out float asked)) runs = asked;
            yield return new WaitForSeconds(runs);
            if (runs < 1f) foreach (var e in new List<Enemy>(Enemy.All)) if (e) e.enabled = false;
            for (int q = 0; q < 4; q++)
            {
                if (Story.I && Story.I.Running) { Story.Abort(); Player.I.SetState(Player.State.Cutscene, "idle"); }
                yield return new WaitForSeconds(0.25f);
            }
            yield return t.Shot("show", 0f);
            // (-wfShowMore 3: that many more pictures, each two thirds of a second after the last: what moves is seen to move)
            for (int more = 1; more <= int.Parse(Boot.Arg("-wfShowMore") ?? "0"); more++) yield return t.Shot("show_" + more, 0.67f);
        }

        /// <summary>A row of people and the watchman, from the front and from the side, for looking at a size of head (-wfHeads) with the faces drawn for it (-wfFaces).</summary>
        static IEnumerator Heads(AutoTest t)
        {
            Game.I.EnterMap("ashkel");
            Fade.Set(0);
            var v = PixelView.I;
            foreach (var n in new List<Npc>(Npc.All)) if (n) n.gameObject.SetActive(false);
            foreach (var e in new List<Enemy>(Enemy.All)) if (e) e.gameObject.SetActive(false);
            Player.I.SetState(Player.State.Cutscene, "idle"); Player.I.pos += new Vector2(0, -60);
            v.target = null; v.bounds = null;
            var mid = Map.ToWorld(480, 172);
            v.SnapTo(mid);
            if (Hud.I) Hud.I.gameObject.SetActive(false);
            yield return new WaitForSeconds(0.5f);
            var who = new[] { ("baker", 0), ("azar", 0), ("captain", 0), ("priest", 0), ("oracle", 0), ("captain_child", 0), ("gran", 0), ("azar", 1), ("priest", 1), ("baker", 1) };
            for (int i = 0; i < who.Length; i++)
                Figure(who[i].Item1, "idle", new Vector2(mid.x + (i - (who.Length - 1) * 0.5f) * 1.85f, mid.y + 0.7f), who[i].Item2 == 0 ? Facing.Down : Facing.Left);
            yield return new WaitForSeconds(0.8f);
            yield return t.Shot("heads", 0f);
        }

        static readonly string[] Front = { "gran", "belu", "potter", "baker", "captain", "azar", "captain_child", "oracle", "priest", "herald", "poet", "fisher" },
            Second = { "sleeper_a", "servant", "docker_a", "customs", "sailor", "merchant", "landlady", "teller", "wrestler_a", "fishwife", "ropewalker", "sleeper_c", "raindancer" },
            Third = { "t_watchman", "t_sweeper", "t_shepherd", "t_wife", "t_husband", "t_rich", "t_scribe", "t_listener", "t_proud", "t_knocker", "robber", "pr_master", "pr_mate", "pr_cook" },
            Back = { "sentinel", "general_a", "ushabti", "clay_red", "medusa", "king", "thurifer", "clay_blue", "warden", "general_b", "sentinel" };

        /// <summary>Three sizes beside the one they have now, each with Azar's helm as it is (above) and as big as the others' heads (below): for choosing,
        /// and nothing in the game is changed by it. -wfSizes "0.9,0.8,0.7" says which three.</summary>
        static IEnumerator Sizes(AutoTest t)
        {
            Game.I.EnterMap("ashkel");
            Fade.Set(0);
            var v = PixelView.I;
            foreach (var n in new List<Npc>(Npc.All)) if (n) n.gameObject.SetActive(false);
            foreach (var e in new List<Enemy>(Enemy.All)) if (e) e.gameObject.SetActive(false);
            Player.I.SetState(Player.State.Cutscene, "idle"); Player.I.pos += new Vector2(0, -60);
            v.target = null; v.bounds = null;
            var mid = Map.ToWorld(480, 172);
            v.SnapTo(mid);
            if (Hud.I) Hud.I.gameObject.SetActive(false);
            var sizes = new List<float> { 1f };
            foreach (var s in (Boot.Arg("-wfSizes") ?? "0.9,0.8,0.7").Split(','))
                if (float.TryParse(s, System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out float f)) sizes.Add(f);
            // (two to a row: as they are and the first size above, the second and the third below. In each: the baker, Azar with his helm as it is,
            //  Azar with a helm as big as their heads, the priest)
            string[] who = { "baker", "azar", "azar", "priest" };
            float step = 1.3f, half = 0.7f + who.Length * step * 0.5f;
            yield return new WaitForSeconds(0.5f);
            for (int c = 0; c < sizes.Count && c < 4; c++)
            {
                string after = c == 0 ? "" : "@" + c;
                if (c > 0) ModelDefs.Also(sizes[c], after);
                float cx = mid.x + (c % 2 == 0 ? -half : half), y = mid.y + (c < 2 ? 0.6f : -3.6f);
                for (int i = 0; i < who.Length; i++)
                {
                    var a = Figure(who[i] + after, "idle", new Vector2(cx + (i - (who.Length - 1) * 0.5f) * step, y), Facing.Down);
                    yield return null; yield return null;
                    if (i != 2) continue;
                    var m = a.GetComponentInChildren<ModelActor>() ?? a.transform.parent.GetComponentInChildren<ModelActor>();
                    if (!m) { Debug.LogError("Azar has no model here"); continue; }
                    float k = 1.32f / sizes[c];
                    var head = m.Bone("Head"); m.Posed += (x, dt) => head.localScale = Vector3.one * k;
                }
            }
            yield return new WaitForSeconds(0.8f);
            yield return t.Shot("sizes", 0f);
        }

        /// <summary>Azar among the others, as he is (above) and with a helm as big as their heads (below): for choosing, and nothing in the game is changed by it.</summary>
        static IEnumerator Hero(AutoTest t)
        {
            Game.I.EnterMap("ashkel");
            Fade.Set(0);
            var v = PixelView.I;
            foreach (var n in new List<Npc>(Npc.All)) if (n) n.gameObject.SetActive(false);
            foreach (var e in new List<Enemy>(Enemy.All)) if (e) e.gameObject.SetActive(false);
            Player.I.SetState(Player.State.Cutscene, "idle"); Player.I.pos += new Vector2(0, -60);
            v.target = null; v.bounds = null;
            var mid = Map.ToWorld(480, 172);
            v.SnapTo(mid);
            if (Hud.I) Hud.I.gameObject.SetActive(false);
            yield return new WaitForSeconds(0.5f);
            for (int row = 0; row < 2; row++)
            {
                var who = new[] { "baker", "azar", "captain", "azar", "priest" };
                for (int i = 0; i < who.Length; i++)
                {
                    var a = Figure(who[i], "idle", new Vector2(mid.x + (i - 2) * 2.4f, mid.y + (row == 0 ? 0.6f : -3.6f)), i == 3 ? Facing.Left : Facing.Down);
                    yield return null; yield return null;
                    if (row == 0 || who[i] != "azar") continue;
                    var m = a.GetComponentInChildren<ModelActor>() ?? a.transform.parent.GetComponentInChildren<ModelActor>();
                    if (!m) { Debug.LogError("Azar has no model here"); continue; }
                    var head = m.Bone("Head"); m.Posed += (x, dt) => head.localScale = Vector3.one * 1.32f;
                }
            }
            yield return new WaitForSeconds(0.8f);
            yield return t.Shot("hero", 0f);
        }

        static readonly string[] Near = { "son", "daughter", "boy_a", "boy_b", "boy_c", "flourboy", "potboy", "pr_lookout", "granny", "shipboy", "captain_child" },
            Next = { "alewife", "drinker_a", "drinker_b", "roof_drinker", "urbau", "figman", "lampseller", "sister_a", "sister_b", "clerk", "client", "prisoner" },
            Far = { "kuri", "hadad", "bunk", "ilubani", "footman", "belit", "schoolmaster", "ilta", "taxman", "lover", "oldfisher", "dudu" };

        /// <summary>The whole company on the gate square, in rows, as for a picture on a wall.</summary>
        static IEnumerator Together(AutoTest t, string name, params string[][] rows)
        {
            Game.I.EnterMap("ashkel");
            Fade.Set(0);
            var v = PixelView.I;
            foreach (var n in new List<Npc>(Npc.All)) if (n) n.gameObject.SetActive(false);
            foreach (var e in new List<Enemy>(Enemy.All)) if (e) e.gameObject.SetActive(false);
            Player.I.SetState(Player.State.Cutscene, "idle"); Player.I.pos += new Vector2(0, -60);
            v.target = null; v.bounds = null;
            var mid = Map.ToWorld(480, 172);
            v.SnapTo(mid);
            if (Hud.I) Hud.I.gameObject.SetActive(false);
            yield return new WaitForSeconds(0.5f);
            int row = 0;
            foreach (var who in rows)
            {
                float y = mid.y - 5.1f + row * 2.2f, wide = who.Length > 12 ? 1.38f : 1.5f;
                for (int i = 0; i < who.Length; i++) Figure(who[i], "idle", new Vector2(mid.x + (i - (who.Length - 1) * 0.5f) * wide, y), Facing.Down);
                row++;
            }
            yield return new WaitForSeconds(0.8f);
            yield return t.Shot(name, 0f);
        }
    }
}
