// The fog itself: rows of strips hung across whatever map has sky over it (see WFFog.shader).
// Sky owns how much there is (the story's flag sky_fog, eased; none by day, none under a roof);
// this only hangs the rows when a map loads. A row is sorted by where it stands, like a tree.
using UnityEngine;

namespace Wakefire
{
    public static class Fog
    {
        static Material mat;
        static Mesh quad;
        const float Step = 2f, Tall = 1.6f;

        public static void Hang(Map map, string name)
        {
            if (!map || !Sky.Open(name)) return;
            if (!mat) mat = Resources.Load<Material>("Materials/Fog");
            if (!mat) return;
            if (!quad)
            {
                quad = new Mesh { name = "fog strip" };
                quad.vertices = new[] { new Vector3(0, 0, 0), new Vector3(1, 0, 0), new Vector3(1, 1, 0), new Vector3(0, 1, 0) };
                quad.uv = new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, 1), new Vector2(0, 1) };
                quad.triangles = new[] { 0, 2, 1, 0, 3, 2 };
            }
            var root = new GameObject("Fog").transform;
            root.SetParent(map.transform, false);
            var b = map.bounds;
            int n = 0;
            for (float y = b.yMax - 1f; y > b.yMin; y -= Step, n++)
            {
                var go = new GameObject("Fog row " + n);
                go.transform.SetParent(root, false);
                go.transform.position = new Vector3(b.xMin, y - 0.25f, 0);
                go.transform.localScale = new Vector3(b.width, Tall, 1);
                go.AddComponent<MeshFilter>().sharedMesh = quad;
                var r = go.AddComponent<MeshRenderer>();
                var m = new Material(mat);
                m.SetFloat("_Seed", n * 1.7f + 3f);
                m.SetFloat("_Drift", 0.08f + 0.05f * ((n * 7) % 5));
                m.SetFloat("_Thick", 0.5f + 0.12f * ((n * 3) % 4));
                r.sharedMaterial = m;
                r.sortingOrder = Map.Order(y) + 1;
            }
        }
    }
}
