// Something that hangs in the air over the bed of the sea: a ship, where the water held her, with
// the water gone. There is nothing of it on the ground, so he can walk under it; and north of the
// place it would come down he is behind it, which for a man with a whole ship over his head would
// mean not being seen at all. So there it thins, in a ring about him, and he can be.
using UnityEngine;

namespace Wakefire
{
    public class Hanging : MonoBehaviour
    {
        public Prop prop;
        float shown = -1f;
        static int frame = -1;

        void Update()
        {
            var p = Player.I;
            if (!p || !prop || !prop.sr) return;
            if (frame != Time.frameCount)
            {
                frame = Time.frameCount;
                Shader.SetGlobalVector("_WF_Peek", new Vector4(p.pos.x, p.pos.y + 0.7f, 1.9f, 1f));
            }
            var b = prop.sr.bounds;
            bool behind = p.pos.y > prop.basePos.y - 0.05f && p.pos.x > b.min.x - 0.6f && p.pos.x < b.max.x + 0.6f && p.pos.y < b.max.y + 0.6f;
            float want = behind ? 1f : 0f;
            if (want == shown) return;
            shown = want;
            prop.sr.material.SetFloat("_Peek", want);
        }
    }
}
