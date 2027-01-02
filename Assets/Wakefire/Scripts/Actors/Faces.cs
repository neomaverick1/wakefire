// The face on the head. The people are models photographed very small, and a face five pixels wide is not a face: so the head is a
// model and the face on it is a drawing (Art/pixel/faces.py: everybody has his own). The sprite shader lays it over the figure at the
// pixel between the eyes; what is said here is which pixel that is, which way he looks, and whether he is awake, talking, or asleep.
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public static class Faces
    {
        static Texture2D sheet;
        static Dictionary<string, int> rows;
        public static readonly int FaceId = Shader.PropertyToID("_Face"), DeepId = Shader.PropertyToID("_FaceDeep");
        // the cells of a row: to us, and to the left
        const int Open = 0, Shut = 1, Says = 2, Left = 3, Asleep = 6, LeftAsleep = 7;

        static void Load()
        {
            if (rows != null) return;
            rows = new Dictionary<string, int>();
            sheet = Resources.Load<Texture2D>("Textures/" + (Boot.Arg("-wfFaces") ?? "faces"));      // (-wfFaces faces_try1: a sheet to look at, which is a test's business)
            var who = Resources.Load<TextAsset>("Textures/faces_who");
            if (!sheet || !who) { sheet = null; return; }
            sheet.filterMode = FilterMode.Point;
            sheet.wrapMode = TextureWrapMode.Clamp;
            int n = 0;
            foreach (var line in who.text.Split('\n')) { var s = line.Trim(); if (s.Length > 0) rows[s] = n++; }
            Shader.SetGlobalTexture("_WF_Faces", sheet);
            Shader.SetGlobalVector("_WF_FacesSize", new Vector4(sheet.width, sheet.height, 0, 0));
        }

        /// <summary>Whose face it is, as a row of the sheet counted from one; nought for somebody who has none.</summary>
        public static int Row(string who)
        {
            Load();
            return sheet && who != null && rows.TryGetValue(who, out int r) ? r + 1 : 0;
        }

        /// <summary>What the shader has to know just now. at: the pixel of the stage between his eyes.</summary>
        public static Vector4 Now(ModelActor m, Vector2Int at, out float deep)
        {
            deep = 0;
            if (m.face <= 0 || !m.marks.TryGetValue("brow", out var b) || !m.marks.TryGetValue("skull", out var s) || !b.bone) return Vector4.zero;
            Vector3 brow = b.bone.TransformPoint(b.at), d = (brow - s.bone.TransformPoint(s.at)).normalized;         // (which way his face looks: x to the right of the picture, z away from us)
            // (and which way the top of his head points: somebody who lies on his back has his face to the sky, and across the picture)
            Vector3 crown = b.bone.rotation * m.crown;
            int over = Mathf.Abs(crown.x) < 0.70f ? 0 : crown.x > 0 ? 1 : 2;
            bool front = d.z < (over == 0 ? -0.58f : -0.36f) && Mathf.Abs(d.x) < 0.60f, side = over == 0 && !front && Mathf.Abs(d.x) > 0.48f && d.z < 0.40f;
            if (!front && !side) return Vector4.zero;
            deep = 0.5f + 0.5f * Mathf.Clamp01((brow.z - (side ? m.faceHalf : 0f) - ModelStage.Floor) / ModelStage.DepthRange + 0.5f);
            float t = m.life + m.seed;
            bool asleep = m.Current != null && m.Current.asleep, says = m.anim == "talk" || m.anim == "sit_talk";
            bool shut = asleep || m.anim == "hurt" || m.anim == "death" || Mathf.Repeat(t, 2.9f + Mathf.Repeat(m.seed, 1f) * 2.6f) < 0.14f;
            int cell = asleep ? Asleep : shut ? Shut : says && Mathf.PerlinNoise(t * 4.6f, m.seed) > 0.46f ? Says : Open;
            if (side) cell = cell == Asleep ? LeftAsleep : cell + Left;
            return new Vector4(at.x, at.y, m.face, side && d.x > 0 ? -(cell + 1) : cell + 1 + 100 * over);
        }
    }
}
