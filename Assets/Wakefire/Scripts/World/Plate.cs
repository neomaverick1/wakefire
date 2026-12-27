// A button let into a floor. It stands a little proud of the stones round it. Under a man it gives, with a click, and comes up
// again when he steps off: that is how it says that it wants something heavier. Under a stone (or the Anchor, or a Debt) it goes
// all the way down, and what is let into it burns; from there the light runs along the bronze in the floor (World/Inlay.cs) to
// whatever it opens. Its four pictures are one after another: up, dipped, down, burning (Art/pixel/puzzle.py).
using UnityEngine;

namespace Wakefire
{
    public class Plate : MonoBehaviour
    {
        public Prop prop;
        /// <summary>0 up, 1 dipped, 2 down, 3 down and burning.</summary>
        public int Depth { get; private set; }
        /// <summary>Somebody is standing on it who does not weigh enough.</summary>
        public bool Underfoot { get; private set; }

        string look;
        float clock;

        public static Plate Of(Prop p) => p ? p.GetComponent<Plate>() : null;

        public static void Setup(Map m)
        {
            foreach (var pr in m.props)
            {
                if (!pr || pr.Kind != "plate" || pr.GetComponent<Plate>()) continue;
                var pl = pr.gameObject.AddComponent<Plate>();
                pl.prop = pr;
                pl.look = pr.data.s.EndsWith("_0") ? pr.data.s.Substring(0, pr.data.s.Length - 2) : null;
                pr.sr.sortingOrder = -31996;               // (it is part of the floor: everybody and everything is drawn over it)
                var block = new MaterialPropertyBlock();
                pr.sr.GetPropertyBlock(block);
                block.SetFloat("_Lies", 1f);               // (and a polished floor does not stand it on its head)
                pr.sr.SetPropertyBlock(block);
                if (!string.IsNullOrEmpty(pr.data.id) && Story.Has("on_" + pr.data.id))
                {
                    pr.lit = true;                         // it went down on an earlier visit, and has stayed down
                    pl.Show(3);
                    pl.Burn();
                }
            }
        }

        /// <summary>The ground a foot has to be on for it to feel one.</summary>
        public Rect Top => new Rect(prop.basePos + new Vector2(-0.62f, -0.14f), new Vector2(1.24f, 1.0f));

        void Show(int depth)
        {
            Depth = depth;
            if (look != null) prop.SetSprite(look + "_" + depth, prop.data.px, prop.data.py);
        }

        void Burn()
        {
            bool cold = look == "plate_star";
            var l = LightBlob.Create(transform, prop.basePos + new Vector2(0, 0.42f), 2.5f, cold ? new Color(0.60f, 0.78f, 1f) : new Color(1f, 0.74f, 0.34f), 0.75f, true);
            l.height = 0.3f;
        }

        void Update()
        {
            if (Game.Paused) return;
            float dt = Time.deltaTime;
            if (prop.lit)
            {
                if (Depth >= 3) return;
                clock += dt;
                if (Depth < 2 && clock > 0.05f) { clock = 0; Show(Depth + 1); }
                else if (Depth == 2 && clock > 0.16f)
                {
                    Show(3);
                    Burn();
                    var c = look == "plate_star" ? new Color(0.7f, 0.86f, 1f) : new Color(1f, 0.82f, 0.42f);
                    for (int i = 0; i < 4; i++)
                        Fx.Sparks(prop.basePos + new Vector2(i % 2 == 0 ? -0.62f : 0.62f, i < 2 ? 0f : 0.85f), c, 3);
                }
                return;
            }
            bool foot = false;
            var top = Top;
            var p = Player.I;
            if (p && p.state != Player.State.Dead && top.Contains(p.pos)) foot = true;
            if (!foot) foreach (var e in Enemy.All) if (e && e.Present && e.Treads && top.Contains(e.pos)) { foot = true; break; }
            if (foot == Underfoot) return;
            Underfoot = foot;
            Show(foot ? 1 : 0);
            Sfx.Play(foot ? "plate_dip" : "plate_up", 0.8f, 0.05f);
        }
    }
}
