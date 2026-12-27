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
        static void Register() { AutoTest.Scenes["who"] = Run; AutoTest.Scenes["everybody"] = t => Together(t, "everybody", Front, Second, Third, Back); AutoTest.Scenes["neighbours"] = t => Together(t, "neighbours", Near, Next, Far); AutoTest.Scenes["hero"] = Hero; }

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

        static readonly string[] Front = { "gran", "belu", "potter", "baker", "captain", "azar", "captain_child", "oracle", "priest", "herald", "poet", "fisher" },
            Second = { "sleeper_a", "servant", "docker_a", "customs", "sailor", "merchant", "landlady", "teller", "wrestler_a", "fishwife", "ropewalker", "sleeper_c", "raindancer" },
            Third = { "t_watchman", "t_sweeper", "t_shepherd", "t_wife", "t_husband", "t_rich", "t_scribe", "t_listener", "t_proud", "t_knocker", "robber", "pr_master", "pr_mate", "pr_cook" },
            Back = { "sentinel", "general_a", "ushabti", "clay_red", "medusa", "king", "thurifer", "clay_blue", "warden", "general_b", "sentinel" };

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
