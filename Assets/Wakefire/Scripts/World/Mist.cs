// Mist: what lies on the Hill of Sleepers at night, and in the bottom of anything dug. Long low banks of it, a few at a
// time, drifting the way the wind goes and coming apart, always round wherever he is. The map asks for it ("mist"; who =
// "hill" or "low" for how much of it there is and what colour), and it touches nothing: it is only there to be walked
// through, and it parts for him and closes again behind.
using UnityEngine;

namespace Wakefire
{
    public class Mist : MonoBehaviour
    {
        class Bank { public SpriteRenderer sr; public Vector2 pos; public float speed, age, life, thick; }
        Bank[] banks;
        static Material mat;
        Color tint;
        Rect land;
        float wind;
        Vector2 wake;
        static readonly int WalkId = Shader.PropertyToID("_WF_Walk");

        /// <summary>How many banks there are to be seen just now (the tests ask).</summary>
        public int Showing { get { int n = 0; if (banks != null) foreach (var b in banks) if (b.sr && b.sr.color.a > 0.03f) n++; return n; } }

        /// <summary>All of it out of the picture, or back in it (the tests compare the two).</summary>
        public void Hide(bool gone) { if (banks != null) foreach (var b in banks) if (b.sr) b.sr.enabled = !gone; }

        public static void Setup(Map m)
        {
            foreach (var mk in m.data.markers)
            {
                if (mk.kind != "mist" || !Map.Wanted(mk.need)) continue;
                var s = m.gameObject.AddComponent<Mist>();
                s.land = new Rect(0, -m.data.h / 16f, m.data.w / 16f, m.data.h / 16f);
                bool low = mk.who == "low";
                s.tint = low ? new Color(0.62f, 0.74f, 0.78f, 0.24f) : new Color(0.74f, 0.80f, 1f, 0.42f);
                s.wind = low ? 0.10f : 0.34f;
                s.Make(low ? 9 : 15);
                return;
            }
        }

        void Make(int n)
        {
            // (its own material: the one the game's sprites are drawn with cuts away anything under half strength, and mist is all under it)
            if (!mat) mat = Resources.Load<Material>("Materials/Mist");
            banks = new Bank[n];
            for (int i = 0; i < n; i++)
            {
                var go = new GameObject("mist");
                go.transform.SetParent(transform, false);
                var sr = go.AddComponent<SpriteRenderer>();
                sr.sprite = Map.GetSprite("mist_" + i % 4, 88, 20);
                if (mat) sr.sharedMaterial = mat;
                sr.color = Color.clear;
                sr.flipX = Random.value < 0.5f;
                banks[i] = new Bank { sr = sr };
                Put(banks[i]);
                banks[i].age = Random.value * banks[i].life;      // (they do not all begin at once)
            }
        }

        static Vector2 Eye()
        {
            var c = Camera.main;
            return c ? (Vector2)c.transform.position : Player.I ? Player.I.pos : Vector2.zero;
        }

        void Put(Bank b)
        {
            var eye = Eye();
            b.pos = new Vector2(Mathf.Clamp(eye.x + Random.Range(-15f, 12f), land.xMin, land.xMax), Mathf.Clamp(eye.y + Random.Range(-7f, 7f), land.yMin, land.yMax));
            b.speed = wind * Random.Range(0.6f, 1.5f);
            b.life = Random.Range(7f, 13f);
            b.thick = Random.Range(0.55f, 1f);
            b.age = 0;
        }

        void LateUpdate()
        {
            if (banks == null || Game.Paused) return;
            var eye = Eye();
            var him = Player.I ? Player.I.pos : eye;
            wake = (him - wake).sqrMagnitude > 25f ? him : Vector2.Lerp(wake, him, 1f - Mathf.Exp(-1.7f * Time.deltaTime));
            Shader.SetGlobalVector(WalkId, new Vector4(him.x, him.y, wake.x, wake.y));
            foreach (var b in banks)
            {
                b.age += Time.deltaTime;
                b.pos.x += b.speed * Time.deltaTime;
                // one that has run its time, or been left behind, is let go and begins again near him
                if (b.age >= b.life || Mathf.Abs(b.pos.x - eye.x) > 26f || Mathf.Abs(b.pos.y - eye.y) > 15f) Put(b);
                float k = Mathf.Clamp01(b.age / 2.4f) * Mathf.Clamp01((b.life - b.age) / 2.8f);
                var c = tint; c.a *= Mathf.Round(k * b.thick * 10f) / 10f;
                b.sr.color = c;
                b.sr.transform.position = new Vector3(Mathf.Round(b.pos.x * 16f) / 16f, Mathf.Round(b.pos.y * 16f) / 16f, 0);
                b.sr.sortingOrder = Map.Order(b.pos.y) + 4;
            }
        }
    }
}
