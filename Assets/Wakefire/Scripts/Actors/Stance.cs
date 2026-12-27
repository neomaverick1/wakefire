// How everybody stands, and how he holds his head. The clips people stand in were made for a camera at the height of
// their eyes: one foot a stride in front of the other, which from up here is a step that is never finished, and a head
// that looks straight on, which from up here is hair and no face. Laid over the clip, whatever it is: both feet flat on
// the ground under him, a little apart and a little turned out, and his face up towards whoever is looking. And a face is
// five pixels wide, an eye is one of them: his head goes from one whole pixel to the next (Steady), or his eyes run together.
using UnityEngine;

namespace Wakefire
{
    public static class Stance
    {
        /// <summary>His own measure, taken before anything has posed him: arms out, feet flat.</summary>
        class Rest
        {
            public readonly Transform[] thigh = new Transform[2], calf = new Transform[2], foot = new Transform[2], ball = new Transform[2];
            public readonly Quaternion[] flat = new Quaternion[2], toes = new Quaternion[2];
            public Quaternion head;
            public float ankle, half;
        }

        /// <summary>How far his head goes back for a face to be seen from up here (degrees), the neck's part of it, and how far out his toes point.</summary>
        const float Up = 17f, Neck = 0.35f, Out = 7f;

        public static void Put(ModelActor m)
        {
            var r = new Rest();
            var f = m.Frame;
            var back = Quaternion.Inverse(f);
            for (int i = 0; i < 2; i++)
            {
                string s = i == 0 ? "_r" : "_l";
                r.thigh[i] = m.Bone("thigh" + s); r.calf[i] = m.Bone("calf" + s); r.foot[i] = m.Bone("foot" + s); r.ball[i] = m.Bone("ball" + s);
                if (!r.thigh[i] || !r.calf[i] || !r.foot[i]) return;
                r.flat[i] = back * r.foot[i].rotation;
                if (r.ball[i]) r.toes[i] = r.ball[i].localRotation;
                r.ankle += (back * (r.foot[i].position - m.rig.position)).y * 0.5f;
            }
            r.half = (r.thigh[0].position - r.thigh[1].position).magnitude * 0.5f;
            if (m.Bone("Head")) r.head = back * m.Bone("Head").rotation;
            m.Posed += (a, dt) =>
            {
                float stand = a.Share(c => c.stands), awake = a.Share(c => c.faces), still = a.Share(c => c.still);
                if (stand > 0.01f) Feet(a, r, stand * stand * (3f - 2f * stand));
                if (still > 0.01f) Ahead(a, r, still);
                if (awake > 0.01f) Face(a, awake);
                if (a.face > 0 && a.Current != null && a.Current.lies) Aside(a);
            };
        }

        static void Feet(ModelActor m, Rest r, float k)
        {
            var f = m.Frame;
            var root = m.rig.position;
            var hip = Quaternion.Inverse(f) * ((r.thigh[0].position + r.thigh[1].position) * 0.5f - root);      // (x to his right, y up, z the way he faces)
            float leg = (r.calf[0].position - r.thigh[0].position).magnitude + (r.foot[0].position - r.calf[0].position).magnitude, wide = r.half * 1.15f;
            // with his feet under him he stands up to his height
            m.rig.position += f * new Vector3(0, Mathf.Clamp(leg * 0.985f + r.ankle - hip.y, -0.03f, 0.10f * m.def.scale) * k, 0);
            for (int i = 0; i < 2; i++)
            {
                float x = i == 0 ? 1f : -1f;
                var to = root + f * new Vector3(hip.x * 0.7f + x * wide, r.ankle, hip.z + (0.02f + x * 0.022f) * m.def.scale);
                Climb.Reach(r.thigh[i], r.calf[i], r.foot[i], to, f * new Vector3(x * 0.22f, 0, 1f), k);
                r.foot[i].rotation = Quaternion.Slerp(r.foot[i].rotation, f * Quaternion.Euler(0, x * Out, 0) * r.flat[i], k);
                if (r.ball[i]) r.ball[i].localRotation = Quaternion.Slerp(r.ball[i].localRotation, r.toes[i], k);
            }
        }

        /// <summary>The top of his head goes away from whoever is looking: his chin comes up when he faces us, a cheek when he stands sideways,
        /// and with his back to us nothing at all.</summary>
        static void Face(ModelActor m, float k)
        {
            var f = m.Frame;
            Vector3 up = f * Vector3.up, us = Vector3.back - up * Vector3.Dot(Vector3.back, up);
            if (us.sqrMagnitude < 0.0001f) return;
            us.Normalize();
            float to = Vector3.Dot(f * Vector3.forward, us), much = Up * k * Mathf.Clamp01(0.62f + to * 0.38f + Mathf.Min(0, to) * 0.9f);
            var axis = Vector3.Cross(up, -us);
            Turn(m.Bone("neck_01"), axis, much * Neck);
            Turn(m.Bone("Head"), axis, much * (1f - Neck));
        }

        /// <summary>Somebody who lies there has his head turned to whoever is looking, and lying straight: a face on its side, and not a skull from above.</summary>
        static void Aside(ModelActor m)
        {
            var h = m.Bone("Head");
            if (!h || !m.marks.TryGetValue("brow", out var b) || !m.marks.TryGetValue("skull", out var s)) return;
            Vector3 crown = h.rotation * m.crown;
            var along = Mathf.Abs(crown.x) > 0.5f ? new Vector3(Mathf.Sign(crown.x), 0, 0) : crown.normalized;
            h.rotation = Quaternion.FromToRotation(crown, along) * h.rotation;
            var face = Vector3.ProjectOnPlane(b.bone.TransformPoint(b.at) - s.bone.TransformPoint(s.at), along);
            var us = Vector3.ProjectOnPlane(new Vector3(0, 0.12f, -1f), along);
            h.rotation = Quaternion.AngleAxis(Vector3.SignedAngle(face, us, along), along) * h.rotation;
        }

        /// <summary>Somebody who only stands there looks ahead of him, or a good way round to one side when the clip looks that way, and nothing between
        /// the two: a head that turns by a hair's breadth is a face that will not keep still.</summary>
        static void Ahead(ModelActor m, Rest r, float k)
        {
            var h = m.Bone("Head");
            if (!h) return;
            var f = m.Frame;
            var d = Quaternion.Inverse(f) * h.rotation * Quaternion.Inverse(r.head) * Vector3.forward;
            float to = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg;
            h.rotation = Quaternion.Slerp(h.rotation, f * Quaternion.Euler(0, Mathf.Abs(to) < 18f ? 0 : 26f * Mathf.Sign(to), 0) * r.head, k);
        }

        /// <summary>The place between his eyes, written down while he is being dressed: Steady goes by it.</summary>
        public static void Brow(Tailor t, Vector3 at, Vector3 skull)
        {
            var h = t.actor.Bone("Head");
            if (!h) return;
            t.actor.marks["brow"] = (h, h.InverseTransformPoint(t.rig.TransformPoint(t.FromTailor(at))));
            t.actor.crown = Quaternion.Inverse(h.rotation) * (t.actor.Frame * Vector3.up);
            t.actor.marks["skull"] = (h, h.InverseTransformPoint(t.rig.TransformPoint(t.FromTailor(skull))));
        }

        /// <summary>The last thing done to a pose, whatever it is: his head is put on the nearest whole pixel, with one between his eyes, and it stays on
        /// that one until he has really moved.</summary>
        public static void Steady(ModelActor m)
        {
            if (!m.marks.TryGetValue("brow", out var b) || !b.bone) return;
            Vector2 p = (b.bone.TransformPoint(b.at) - m.anchor.position) * PixelView.PPU, s = m.steady;
            if (Mathf.Abs(p.x - s.x) > 0.8f) s.x = Mathf.Floor(p.x) + 0.5f;
            if (Mathf.Abs(p.y - s.y) > 0.8f) s.y = Mathf.Floor(p.y) + 0.5f;
            m.steady = s;
            b.bone.position += (Vector3)((s - p) / PixelView.PPU);
        }

        static void Turn(Transform b, Vector3 axis, float by) { if (b) b.rotation = Quaternion.AngleAxis(by, axis) * b.rotation; }
    }
}
