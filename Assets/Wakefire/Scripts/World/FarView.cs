// Over the south parapet of the summit: the coast of Ashkel a long way down, in the night, and the gold light under
// the harbour, going slowly round. The pictures are made by Art/pixel/far_view.py out of the map page's own picture
// of the land, so it is the same land. They hang under the summit's map, where the eye only goes when the story
// takes it there (the opening of chapter three).
using UnityEngine;

namespace Wakefire
{
    public class FarView : MonoBehaviour
    {
        [System.Serializable] class Cut { public int w, h, x, y, fw, fh, frames, cols, sunx, suny, rx, ry; }
        Cut cut;
        SpriteRenderer sun;
        Material sunMat;
        Sprite[] frames;
        LightBlob lamp;
        Vector2 corner;                 // the top left of the picture, in the world
        float clock;
        /// <summary>How long the light takes to go once round.</summary>
        const float Round = 9f;
        /// <summary>How much of the light is on (0: the coast lies in the dark).</summary>
        public float glow;

        /// <summary>How far below the map it goes, in tiles.</summary>
        public float Depth => cut.h / 16f;
        /// <summary>Where the eye stops to look at it: the top of the screen just under the map's foot (so that nothing of the
        /// summit is in the picture), and the light's round in the middle of it.</summary>
        public Vector2 Look(Rect map) => new Vector2(corner.x + (cut.sunx + 12) / 16f, map.yMin - 6 / 16f - PixelView.Height / 32f);

        /// <summary>Hang it under this map, if this map has one. Null if it has not.</summary>
        public static FarView Make(Map m)
        {
            if (!m || m.data == null) return null;
            string name = "Far/" + m.data.name;            // (its own folder: everything under Maps is a map)
            var json = Resources.Load<TextAsset>(name + "_cut");
            var sheet = Resources.Load<Texture2D>(name + "_sun");
            var still = Map.GetSprite(name, 0, 0);
            if (!json || !sheet || !still) return null;
            var go = new GameObject("FarView");
            go.transform.SetParent(m.transform, false);
            var v = go.AddComponent<FarView>();
            v.cut = JsonUtility.FromJson<Cut>(json.text);
            v.corner = new Vector2(m.bounds.xMin, m.bounds.yMin);
            go.transform.position = v.corner;
            var sr = go.AddComponent<SpriteRenderer>();
            sr.sprite = still;
            sr.sharedMaterial = Map.SpriteMat;
            sr.sortingOrder = -32002;
            // the piece of it the light shines on, once for every place the light gets to on its round
            sheet.filterMode = FilterMode.Point;
            var c = v.cut;
            v.frames = new Sprite[c.frames];
            for (int f = 0; f < c.frames; f++)
                v.frames[f] = Sprite.Create(sheet, new Rect((f % c.cols) * c.fw, sheet.height - (f / c.cols + 1) * c.fh, c.fw, c.fh), new Vector2(0, 1), 16f, 0, SpriteMeshType.FullRect);
            var sg = new GameObject("sun");
            sg.transform.SetParent(go.transform, false);
            sg.transform.position = v.corner + new Vector2(c.x / 16f, -c.y / 16f);
            v.sun = sg.AddComponent<SpriteRenderer>();
            v.sun.sprite = v.frames[0];
            v.sunMat = new Material(Map.SpriteMat);
            v.sun.sharedMaterial = v.sunMat;
            v.sun.sortingOrder = -32001;
            // and a little real light where it is, so that the middle of it burns the way a fire in this world does
            v.lamp = LightBlob.Create(go.transform, v.corner, 1.9f, new Color(1f, 0.80f, 0.40f), 0f, false);
            v.lamp.height = 0f;
            v.Show();
            return v;
        }

        void OnDestroy() { if (sunMat) Destroy(sunMat); }

        void Update()
        {
            clock += Time.deltaTime;
            Show();
        }

        void Show()
        {
            float turn = Mathf.Repeat(clock / Round, 1f);
            int f = Mathf.Min(cut.frames - 1, Mathf.FloorToInt(turn * cut.frames));
            sun.sprite = frames[f];
            // (it comes on through a dither, like everything that fades in this picture)
            sunMat.SetFloat("_Dissolve", glow >= 0.999f ? 0f : glow <= 0.001f ? 1.05f : 1f - glow);
            float an = f / (float)cut.frames * Mathf.PI * 2f;
            lamp.transform.position = corner + new Vector2((cut.sunx + cut.rx * Mathf.Cos(an)) / 16f, -(cut.suny + cut.ry * Mathf.Sin(an)) / 16f);
            lamp.intensity = 0.55f * glow;
        }
    }
}
