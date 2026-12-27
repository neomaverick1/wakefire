// Smoke: what comes out of a chimney, a kiln, the hole in the top of the oracle's dome. The map
// marks where ("smoke"; who = "fig" for whatever it is she burns), and it rises from there for as
// long as the map is up, forty nights after anybody last fed the fire: one round cloud after another,
// opening as it climbs, leaning the way the wind goes, and gone a couple of roofs up.
using UnityEngine;

namespace Wakefire
{
    public class Smoke : MonoBehaviour
    {
        public Vector2 at;
        public Color tint = new Color(0.52f, 0.51f, 0.60f);
        const int Frames = 6;
        class Cloud { public SpriteRenderer sr; public float age = 99f, life, x, lean, turn; public int shown = -1; }
        readonly Cloud[] clouds = new Cloud[10];
        float clock;

        /// <summary>How many clouds of it there are to be seen just now (the tests ask).</summary>
        public int Showing { get { int n = 0; foreach (var c in clouds) if (c != null && c.age < c.life && c.sr.color.a > 0.05f) n++; return n; } }

        /// <summary>All of it out of the picture, or back in it (the tests compare the two).</summary>
        public void Hide(bool gone) { foreach (var c in clouds) if (c != null) c.sr.enabled = !gone && c.age < c.life; }

        public static void Setup(Map m)
        {
            foreach (var mk in m.data.markers)
            {
                if (mk.kind != "smoke" || !Map.Wanted(mk.need)) continue;
                var s = m.gameObject.AddComponent<Smoke>();
                s.at = Map.ToWorld(mk.x, mk.y);
                if (mk.who == "fig") s.tint = new Color(0.62f, 0.42f, 0.78f);
                s.clock = Random.value * 0.5f;
            }
        }

        void Update()
        {
            if (Game.Paused) return;
            float dt = Time.deltaTime, wind = Sky.I && Sky.Outdoors ? Sky.I.windNow : 0f, rain = Sky.I ? Sky.I.rain : 0f;
            if ((clock -= dt) <= 0)
            {
                clock = Random.Range(0.36f, 0.62f);
                for (int i = 0; i < clouds.Length; i++)
                {
                    var c = clouds[i];
                    if (c != null && c.age < c.life) continue;
                    if (c == null)
                    {
                        var go = new GameObject("smoke");
                        go.transform.SetParent(transform, false);
                        c = clouds[i] = new Cloud { sr = go.AddComponent<SpriteRenderer>() };
                        c.sr.sharedMaterial = Fx.Veil;
                    }
                    c.age = 0; c.life = Random.Range(3.0f, 4.4f) * (1f - 0.4f * rain); c.x = Random.Range(-0.06f, 0.06f); c.lean = Random.Range(0.10f, 0.26f); c.turn = Random.value * 6f; c.shown = -1;
                    c.sr.flipX = Random.value < 0.5f; c.sr.enabled = true;
                    break;
                }
            }
            foreach (var c in clouds)
            {
                if (c == null || c.age >= c.life) continue;
                c.age += dt;
                if (c.age >= c.life) { c.sr.enabled = false; continue; }
                float k = c.age / c.life;
                int f = Mathf.Min(Frames - 1, (int)(k * Frames));
                if (f != c.shown) { c.shown = f; c.sr.sprite = Map.GetSprite("smoke_" + f, 12, 12); }
                // (the higher it is, the more the wind has of it)
                c.x += (c.lean + wind * 1.5f * k + Mathf.Sin(c.age * 1.7f + c.turn) * 0.10f) * dt;
                float up = (0.95f - 0.38f * k) * c.age;
                float a = Mathf.Min(1f, c.age * 4f) * (1f - k) * 0.62f;
                c.sr.color = new Color(tint.r, tint.g, tint.b, Mathf.Round(a * 12f) / 12f);
                c.sr.transform.position = new Vector3(Mathf.Round((at.x + c.x) * 16f) / 16f, Mathf.Round((at.y + 0.1f + up) * 16f) / 16f, 0);
                c.sr.sortingOrder = Map.Order(at.y) + 60;
            }
        }
    }
}
