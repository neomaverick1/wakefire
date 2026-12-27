// What the god is dreaming of. It walks over the city all night long, the size of a street, and awake there is nothing of it: only when he is asleep on his
// feet does its shadow lie on the roofs, because then he is in the dream it is walking through. It was there before he nodded off and it goes on after he
// wakes; it is never waiting for him. The figure is one of the game's own on the model stage; what is seen is WFGiant.shader.
using UnityEngine;

namespace Wakefire
{
    public class Giants : MonoBehaviour
    {
        public static Giants I;
        struct Kind { public string sheet; public float size, pace; public string step; }
        // the Bull of Heaven, mostly; and once in a while a goat, because the god has met the goat
        static readonly Kind[] Kinds = { new Kind { sheet = "bull", size = 4.6f, pace = 2.1f, step = "god_rumble" }, new Kind { sheet = "goat", size = 7.5f, pace = 1.9f } };

        SpriteAnim anim;
        Transform figure;
        MeshRenderer quad;
        MaterialPropertyBlock mpb;
        Kind kind;
        Vector2 pos;
        float way = 1, rest = 2f;
        static readonly int CellId = Shader.PropertyToID("_Cell"), FlipId = Shader.PropertyToID("_Flip"), DarkId = Shader.PropertyToID("_Dark");

        /// <summary>Is one of them going over just now, where he can see it? (The tests ask.)</summary>
        public bool Passing => quad && quad.enabled;

        public static void Setup(Map map, string name)
        {
            I = null;
            if (!Sky.Open(name)) return;                 // (under a roof there is no telling what is over it)
            I = map.gameObject.AddComponent<Giants>();
        }

        void Begin()
        {
            if (figure) Destroy(figure.gameObject);
            kind = Kinds[Random.value < 0.82f ? 0 : 1];
            way = Random.value < 0.5f ? 1f : -1f;
            var v = PixelView.I;
            float half = v.width / 32f + kind.size * 4f;
            // (somewhere on its way already: it has not been waiting for him)
            pos = v.focus + new Vector2(-way * half * Random.Range(0.35f, 1f), Random.Range(-3.4f, 0.4f));
            var go = new GameObject("Giant");
            go.transform.SetParent(transform, false);
            figure = go.transform;
            var s = new GameObject("Sprite");
            s.transform.SetParent(figure, false);
            var sr = s.AddComponent<SpriteRenderer>();
            sr.enabled = false;
            anim = s.AddComponent<SpriteAnim>();
            anim.sr = sr;
            anim.sheet = SpriteSheet.Load(kind.sheet);
            if (!anim.model) { Destroy(go); figure = null; rest = 9999f; return; }
            anim.model.shadeOverride = Map.ShadeMat(0);             // (nothing on the stage throws a shadow in a fire that is not on the map)
            anim.model.ownVelocity = true;
            anim.Play("walk", Facing.Left);
            anim.FrameChanged += (a, f) => { if (quad && quad.enabled && kind.step != null && (f == 0 || f == anim.FrameCount / 2)) Sfx.Play(kind.step, 0.5f, 0.1f); };
            if (!quad)
            {
                var q = new GameObject("Shadow of it");
                q.transform.SetParent(transform, false);
                q.AddComponent<MeshFilter>().sharedMesh = Map.Quad;
                quad = q.AddComponent<MeshRenderer>();
                quad.sharedMaterial = Resources.Load<Material>("Materials/Giant");
                quad.sortingOrder = 31990;                          // over everything there is
                mpb = new MaterialPropertyBlock();
            }
            quad.enabled = false;
        }

        void LateUpdate()
        {
            var v = PixelView.I;
            if (!v || Game.Paused) return;
            float dt = Time.deltaTime;
            if (!figure)
            {
                if ((rest -= dt) > 0) return;
                Begin();
                if (!figure) return;
            }
            pos.x += way * kind.pace * dt;
            float gone = v.width / 32f + kind.size * 4.4f;
            if (Mathf.Abs(pos.x - v.focus.x) > gone + 6f || (pos.x - v.focus.x) * way > gone || Mathf.Abs(pos.y - v.focus.y) > 13f)
            {
                Destroy(figure.gameObject);
                figure = null;
                quad.enabled = false;
                rest = Random.Range(1.5f, 5f);
                return;
            }
            bool asleep = Dream.I && (Dream.I.Dreaming || Dream.I.Sweeping);
            if (figure.gameObject.activeSelf != asleep) figure.gameObject.SetActive(asleep);
            var cell = asleep && anim.model ? anim.model.Cell : Vector4.zero;
            quad.enabled = asleep && cell.z > 0;
            if (!asleep) return;
            // (it is posed where the picture is, whatever street it is walking over)
            figure.position = v.world.transform.position + new Vector3(0, 0, 20f);
            anim.model.velocity = new Vector2(-kind.pace * 0.55f, 0);
            if (!quad.enabled) return;
            float side = kind.size * ModelStage.Cell / PixelView.PPU * anim.model.def.span;
            quad.transform.position = new Vector3(pos.x, pos.y + side * (0.5f - ModelStage.FeetPx / (float)ModelStage.Cell), 0);
            quad.transform.localScale = new Vector3(side, side, 1);
            mpb.SetVector(CellId, cell);
            mpb.SetFloat(FlipId, way > 0 ? 1f : 0f);
            mpb.SetFloat(DarkId, 0.62f);
            quad.SetPropertyBlock(mpb);
        }
    }
}
