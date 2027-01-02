// Something somebody holds out to one side, a light most of all: when he turns round it goes over to the other.
// (The three peoples are one picture each, which looks one way; the other way is the same picture turned over: Actors/SpriteAnim.cs.)
using UnityEngine;

namespace Wakefire
{
    public class Sided : MonoBehaviour
    {
        SpriteRenderer of;
        float x;

        public static void By(Npc n, Component thing)
        {
            var s = thing.gameObject.AddComponent<Sided>();
            s.of = n.anim.sr; s.x = thing.transform.localPosition.x;
        }

        void LateUpdate()
        {
            if (!of) return;
            var p = transform.localPosition; float want = of.flipX ? -x : x;
            if (p.x != want) { p.x = want; transform.localPosition = p; }
        }
    }
}
