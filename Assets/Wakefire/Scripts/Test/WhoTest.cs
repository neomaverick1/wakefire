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
        static void Register() => AutoTest.Scenes["who"] = Run;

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
            yield return new WaitForSeconds(0.5f);
            // (a plain floor under them, so that nothing but the figures is to be looked at)
            var white = new Texture2D(1, 1) { filterMode = FilterMode.Point }; white.SetPixel(0, 0, Color.white); white.Apply();
            var floor = new GameObject("Floor").AddComponent<SpriteRenderer>();
            floor.sprite = Sprite.Create(white, new Rect(0, 0, 1, 1), new Vector2(0.5f, 0.5f), 1f, 0, SpriteMeshType.FullRect);
            floor.sharedMaterial = new Material(Map.SpriteMat); floor.color = new Color(0.36f, 0.38f, 0.46f); floor.sortingOrder = 15000;
            floor.transform.position = mid; floor.transform.localScale = new Vector3(40, 30, 1);
            var who = ModelDefs.All();
            int shot = 0;
            for (int i = 0; i < who.Count; i += 4)
            {
                var made = new List<GameObject>();
                for (int k = 0; k < 4 && i + k < who.Count; k++)
                {
                    float x = mid.x - 7.2f + k * 4.8f;
                    int c = 0;
                    foreach (var (anim, f) in new[] { ("idle", Facing.Down), ("idle", Facing.Left), ("walk", Facing.Right), ("idle", Facing.Up) })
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
    }
}
