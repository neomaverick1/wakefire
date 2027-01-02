// The thing he has just been given, held up for him to look at: it comes up out of his hands turning, the room goes dark round him,
// and there is light behind it. The great ones (what the whole game turns on) come up slowly, to a fanfare, and the light is wider.
using UnityEngine;

namespace Wakefire
{
    public class ItemShown : MonoBehaviour
    {
        public const float SlowRise = 2.1f, QuickRise = 0.45f;
        static Sprite[] rays;

        string art;
        bool great;
        float age, leaving = -1f;
        Color night, light;
        SpriteRenderer thing, burst;
        LightBlob glow;
        Vector2 hands;
        float tallAs = 1f;          // how big he is beside the Azar these heights were measured on (ModelDef.sized)

        public static ItemShown Create(Player p, string art, bool great)
        {
            var s = new GameObject("ItemShown").AddComponent<ItemShown>();
            s.art = art;
            s.great = great;
            s.hands = p.pos;
            if (p.anim && p.anim.model && p.anim.model.def != null && p.anim.model.def.sized > 0f) s.tallAs = p.anim.model.def.sized;
            s.night = PixelView.I.ambient;
            // what is light by itself has its own colour of light
            s.light = art == "ghost_key" ? new Color(0.55f, 1f, 0.86f) : art.StartsWith("pocket_") || art == "night_oil" ? new Color(0.60f, 0.78f, 1f) : new Color(1f, 0.84f, 0.48f);
            s.burst = Bit(s.transform, "Light", Fx.Glow, Map.Order(p.pos.y) - 2);
            s.thing = Bit(s.transform, "Thing", Map.SpriteMat, Map.Order(p.pos.y) + 4);
            s.glow = LightBlob.Create(s.transform, p.pos, 1f, s.light, 0.95f, true);
            s.glow.height = 2.4f;
            PixelView.Borrow(s);
            s.Draw();
            return s;
        }

        static SpriteRenderer Bit(Transform parent, string name, Material mat, int order)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            var sr = go.AddComponent<SpriteRenderer>();
            sr.sharedMaterial = mat;
            sr.sortingOrder = order;
            return sr;
        }

        /// <summary>Where the middle of it is.</summary>
        public Vector2 At => thing.transform.position;

        /// <summary>Put it away: the light goes, and the room comes back.</summary>
        public void Away() { if (leaving < 0) leaving = 0; }

        void OnDestroy() { if (PixelView.I) PixelView.I.ambient = night; }

        void Update()
        {
            age += Time.deltaTime;
            if (leaving >= 0 && (leaving += Time.deltaTime / 0.35f) >= 1f) { Destroy(gameObject); return; }
            Draw();
        }

        static float Ease(float x) { x = Mathf.Clamp01(x); return x * x * (3f - 2f * x); }

        void Draw()
        {
            float up = Ease(age / (great ? SlowRise : QuickRise)), stay = leaving < 0 ? 1f : 1f - leaving;
            var at = hands + new Vector2(0, Mathf.Lerp(2.2f, great ? 3.85f : 3.65f, up) * tallAs + (up >= 1f ? Mathf.Round(Mathf.Sin(age * 2.1f) * 1.4f) / 16f : 0f));
            at = new Vector2(Mathf.Round(at.x * 16f) / 16f, Mathf.Round(at.y * 16f) / 16f);
            thing.sprite = Relief.Held(art, age) ?? Map.GetSprite("Items/" + art, 8, 8);
            thing.transform.position = at;
            thing.enabled = stay > 0.4f;
            if (rays == null || !rays[0])
            {
                var t = Resources.Load<Texture2D>("Items/burst");
                int n = t ? t.width / t.height : 0;
                rays = new Sprite[Mathf.Max(1, n)];
                for (int i = 0; i < n; i++) rays[i] = Sprite.Create(t, new Rect(i * t.height, 0, t.height, t.height), new Vector2(0.5f, 0.5f), 16f, 0, SpriteMeshType.FullRect);
            }
            burst.sprite = rays[(int)(age * 7f) % rays.Length];
            burst.transform.position = at;
            burst.color = new Color(light.r, light.g, light.b, (great ? 0.95f : 0.62f) * up * stay * (0.92f + 0.08f * Mathf.Sin(age * 9f)));
            glow.transform.position = (Vector3)hands;
            glow.radius = Mathf.Lerp(1.6f, great ? 6.5f : 4.6f, up);
            glow.intensity = 0.95f * stay;
            // and the rest of the place stands back
            PixelView.I.ambient = Color.Lerp(night, night * (great ? 0.30f : 0.50f), up * stay);
        }
    }
}
