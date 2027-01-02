// One of the stone people, a long way from home: on a roof, a wall or a post in every town, stone by any light, and never twice running in the same place.
// Nobody has ever seen one arrive. When it rains its eyes are open.
// (Who they are, and where there are more of them: World/Roofs.cs, Story/StoryRook.cs.)
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public class Sitter : MonoBehaviour
    {
        /// <summary>Where one may sit, in the map's pixels: which of them it is there; the spot on the ground he has to stand at to look at it (or the perch itself, on a
        /// roof he can walk on); how far above that spot its feet are; and, for a low wall he looks down over from behind, the wall's own foot: it is drawn in front of that.</summary>
        public static readonly Dictionary<string, (string kind, int x, int y, int up, int front)[]> Perches = new Dictionary<string, (string, int, int, int, int)[]>
        {
            ["ashkel"] = new[] { ("monk", 862, 201, 55, 0), ("warden", 58, 431, 53, 0), ("monk", 577, 446, 53, 0), ("warden", 825, 440, 47, 0), ("brute", 424, 473, 3, 518) },
            ["temple_yard"] = new[] { ("warden", 286, 568, 8, 575), ("monk", 358, 568, 8, 575) },
            ["terraces"] = new[] { ("brute", 110, 633, 5, 639), ("monk", 752, 633, 5, 639) },
            ["lowtown"] = new[] { ("monk", 381, 336, 0, 0), ("warden", 183, 339, 0, 0), ("monk", 177, 559, 0, 0), ("warden", 541, 385, 53, 0) },
            ["necro_road"] = new[] { ("monk", 151, 167, 42, 0), ("warden", 386, 693, 5, 703) },
            ["necropolis"] = new[] { ("warden", 149, 381, 45, 0), ("monk", 640, 630, 6, 639), ("brute", 290, 630, 6, 639) },
            ["harbour"] = new[] { ("monk", 255, 176, 57, 0), ("warden", 454, 173, 41, 0), ("monk", 612, 176, 51, 0) },
        };

        static readonly Dictionary<string, int> last = new Dictionary<string, int>();
        static readonly Color Amber = new Color(1f, 0.66f, 0.26f);

        public static Sitter I;
        /// <summary>The tests say which place it is to be. (-1: as it likes.)</summary>
        public static int Want = -1;
        public Npc n;
        public int perch;
        LightBlob eyes;
        bool open;
        float clock;

        public static void Begin(Map m)
        {
            if (!Perches.TryGetValue(m.data.name, out var all) || all.Length == 0) return;
            int k = Random.Range(0, all.Length);
            if (all.Length > 1 && last.TryGetValue(m.data.name, out int was) && was == k) k = (k + 1) % all.Length;
            if (Want >= 0 && Want < all.Length) k = Want;
            last[m.data.name] = k;
            var s = m.gameObject.AddComponent<Sitter>();
            I = s; s.perch = k;
            var c = all[k];
            s.n = Npc.Create("rook_sitter", Map.ToWorld(c.x, c.y), "rook_" + c.kind, "stone", WorldLayer.Waking, Facing.Down, c.up == 0);
            if (c.up != 0)
            {
                s.n.lift = c.up / 16f;
                if (c.front != 0) s.n.orderBias = c.front - c.y;
                foreach (var sr in s.n.GetComponentsInChildren<SpriteRenderer>()) if (sr != s.n.anim.sr) Destroy(sr.gameObject);      // (what shadow it has falls on the roof)
            }
            s.n.snore = null; s.n.statue = true;
            s.n.talk = () => Story.I.SitterLooked(s.open);
        }

        void OnDestroy() { if (I == this) I = null; }

        void Update()
        {
            if (!n || Game.Paused) return;
            if (clock > 0 && (clock -= Time.deltaTime) <= 0 && open) n.Settle("idle");
            if (Sky.Raining == open) return;
            open = !open;
            if (open)
            {
                n.anim.Play("wake", Facing.Down, true); clock = 0.55f;
                if (!eyes) { eyes = LightBlob.Create(n.transform, n.pos + new Vector2(0, 0.95f + n.lift), 1.3f, Amber, 0.45f, false); eyes.height = 0.9f; }
            }
            else
            {
                n.Settle("stone"); clock = 0;
                if (eyes) { Destroy(eyes.gameObject); eyes = null; }
            }
        }
    }
}
