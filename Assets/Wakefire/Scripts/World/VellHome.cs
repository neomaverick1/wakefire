// Two things of the Vell's that are not always there.
//   shade           shadow fog over the Sunken Gate. It lies on the drop and on everything past it until a warden's lamp is lit (the flag in its "id"): then it backs away
//                   from the lamp, the nearest of it first, and goes into the far wall
//   vlgap, vlslab   the stair into the Hour Room, step by step ("id": 0 is the lowest): what is missing from the wall, and what lies on the floor. It comes down behind him the first
//                   time he has come down it, and goes back up when the big glass is turned (flag vl_steps_down; Story.StairWaits, Story.TalkHalfPast)
//   vl_curtain      the curtain at the lane's end, which has been saying that it is not a shop: shut, and for whoever has the key that opens every small door, drawn aside for good (flag
//                   vl_curtain; Story.VellCurtain). Behind it are their doors into the other towns (Art/pixel/vell_doors.py)
// The pictures are Art/pixel/vell_kit.py (shade_bank, fallen_stair, curtain_aside).
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public class ShadowFog : MonoBehaviour
    {
        public static readonly List<ShadowFog> All = new List<ShadowFog>();
        public Prop prop;
        Vector2 home;
        float lag, gone;
        int k;
        /// <summary>It is there, and it is not on its way out.</summary>
        public bool Lies => prop && prop.sr.enabled && !Story.Has(prop.data.id);
        public bool Shown => prop && prop.sr.enabled;

        void OnEnable() => All.Add(this);
        void OnDisable() => All.Remove(this);

        public static void Setup(Map m)
        {
            int k = 0; float west = 1e9f; var here = new List<ShadowFog>();
            foreach (var p in m.props)
            {
                if (!p || p.Kind != "shade" || p.GetComponent<ShadowFog>()) continue;
                var s = p.gameObject.AddComponent<ShadowFog>();
                s.prop = p; s.home = p.transform.position; s.k = k++;
                west = Mathf.Min(west, s.home.x); here.Add(s);
                p.sr.enabled = !Story.Has(p.data.id);
            }
            foreach (var s in here) s.lag = (s.home.x - west) * 0.07f;
        }

        void Update()
        {
            if (!Shown || Game.Paused) return;
            float t = Time.time;
            var at = home + new Vector2(Mathf.Round(Mathf.Sin(t * 0.5f + k * 1.7f) * 4f) / 16f, Mathf.Round(Mathf.Sin(t * 0.73f + k * 2.3f) * 2f) / 16f);
            if (Story.Has(prop.data.id))
            {
                gone += Time.deltaTime;
                float q = Mathf.Clamp01((gone - lag) / 1.2f);
                at.x += Mathf.Round(q * q * 6f * 16f) / 16f;
                var c = prop.sr.color; c.a = 1f - q; prop.sr.color = c;
                if (q >= 1f) { prop.sr.enabled = false; return; }
            }
            prop.transform.position = at;
        }
    }

    public static class Curtain
    {
        static Prop shut, aside;
        public static bool Is(Prop p) => p && p == shut;
        /// <summary>He is on the side of it where the doors are: in by one of those, before it has ever been drawn aside.</summary>
        public static bool Within => shut && Player.I && Player.I.pos.y > shut.basePos.y + 0.3f;

        public static void Setup(Map m)
        {
            Prop a = null, b = null;
            foreach (var p in m.props) if (p) { if (p.data.s == "vl_curtain_aside") b = p; else if (p.data.s.StartsWith("vl_curtain")) a = p; }
            if (!b) return;
            shut = a; aside = b; aside.sr.enabled = false;
            if (Story.Has("vl_curtain")) Open();
            else if ((Game.I.CurrentSpawn ?? "").StartsWith("vl_door_")) Story.Set("vl_inside");
        }

        public static void Open()
        {
            if (aside) aside.sr.enabled = true;
            if (shut) { Map.Current.props.Remove(shut); shut.Clear(); }
            shut = null;
        }
    }

    public class Steps : MonoBehaviour
    {
        public static Steps I;
        readonly Prop[] gap = new Prop[4], slab = new Prop[4];
        readonly Vector2[] lies = new Vector2[4];
        Solid rubble;
        /// <summary>Where one stands who has just come down it.</summary>
        public Vector2 Foot { get; private set; }
        /// <summary>How many of its steps are not in the wall.</summary>
        public int Missing { get { int n = 0; foreach (var g in gap) if (g && g.sr.enabled) n++; return n; } }

        public static void Setup(Map m)
        {
            Steps s = null;
            foreach (var p in m.props)
            {
                if (!p || (p.Kind != "vlgap" && p.Kind != "vlslab")) continue;
                if (!s) { s = m.GetComponent<Steps>(); if (!s) s = m.gameObject.AddComponent<Steps>(); I = s; }
                int k = int.Parse(p.data.id);
                if (p.Kind == "vlgap") s.gap[k] = p; else { s.slab[k] = p; s.lies[k] = p.transform.position; }
            }
            if (!s) return;
            s.Foot = s.gap[0].basePos + new Vector2(0, -0.75f);
            bool down = Story.Has("vl_steps_down");
            for (int k = 0; k < 4; k++) s.Show(k, down);
            Vector2 wall = s.gap[0].basePos;
            s.rubble = Solids.Add(new Rect(wall.x - 1.5f, wall.y - 1.75f, 3f, 2.1f), WorldLayer.Both, s);
            s.rubble.enabled = down;
        }

        void OnDestroy() { if (I == this) I = null; }

        void Show(int k, bool down) { gap[k].sr.enabled = down; slab[k].sr.enabled = down; slab[k].transform.position = lies[k]; }

        /// <summary>Along the way between the wall and the floor: 0 in the wall, 1 lying.</summary>
        Vector2 Along(int k, float t)
        {
            Vector2 a = gap[k].basePos + new Vector2(0, -0.1f);
            return Vector2.Lerp(a, lies[k], t) + new Vector2(0, 0.55f * 4f * t * (1f - t));
        }

        IEnumerator Go(int k, bool down)
        {
            float time = down ? 0.30f : 0.34f;
            slab[k].sr.enabled = true;
            for (float t = 0; t < 1f;)
            {
                yield return null;
                if (Game.Paused) continue;
                t = Mathf.Min(1f, t + Time.deltaTime / time);
                var at = Along(k, down ? t * t : 1f - t * t);
                slab[k].transform.position = new Vector2(Mathf.Round(at.x * 16f) / 16f, Mathf.Round(at.y * 16f) / 16f);
            }
        }

        /// <summary>One lets go, and then, as if it had thought about it, the rest.</summary>
        public IEnumerator Fall()
        {
            rubble.enabled = true;
            for (int k = 3; k >= 0; k--)
            {
                gap[k].sr.enabled = true;
                yield return Go(k, true);
                Show(k, true);
                Sfx.Play("vell_step_down", 0.9f, 0.06f);
                PixelView.I.Shake(k == 0 ? 2 : 1, 0.12f);
                Fx.Dust(lies[k] + new Vector2(-0.5f, 0.1f), 2); Fx.Dust(lies[k] + new Vector2(0.5f, 0.1f), 2);
                yield return Hold(k == 3 ? 0.55f : 0.05f);
            }
        }

        /// <summary>The last to fall is the first to get up.</summary>
        public IEnumerator Mend()
        {
            for (int k = 0; k < 4; k++)
            {
                Sfx.Play("vell_step_up", 0.9f, 0.04f);
                yield return Go(k, false);
                Show(k, false);
                yield return Hold(0.06f);
            }
            rubble.enabled = false;
        }

        static IEnumerator Hold(float s) { for (float w = 0; w < s; w += Time.deltaTime) yield return null; }
    }
}
