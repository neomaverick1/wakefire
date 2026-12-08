// The HUD in render pixels, laid out like the classic games: the Drowsiness meter where the
// magic meter sits, the item box, coin and key counters, and LIFE as a row of flames.
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace Wakefire
{
    public class Hud : MonoBehaviour
    {
        static float pulse;
        /// <summary>The item box swells for a moment: what is in it has changed.</summary>
        public static void Pulse() => pulse = 1f;

        public static Hud I;
        RectTransform root;
        Image meterFill;
        GameObject meterBox, itemBox;
        readonly List<Image> flames = new List<Image>();
        Image[] coinDigits, keyDigits;
        Sprite[] digits;
        Sprite flameFull, flameHalf, flameEmpty;
        RectInt shownSafe = new RectInt(-1, -1, -1, -1);
        Image item;
        string shownItem;
        PixelCanvas actCv;
        Player.Act shownAct = (Player.Act)(-1);
        int shownLife = -1, shownMax = -1, shownCoins = -1, shownKeys = -1;

        public static Sprite UISprite(string name)
        {
            var t = Resources.Load<Texture2D>("UI/" + name);
            if (!t) return null;
            t.filterMode = FilterMode.Point;
            return Sprite.Create(t, new Rect(0, 0, t.width, t.height), new Vector2(0, 1), 1f);
        }

        public static Image Pixel(Transform parent, Sprite s, float x, float y, string name = "img")
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.layer = PixelView.PixelUILayer;
            go.transform.SetParent(parent, false);
            var img = go.AddComponent<Image>();
            img.sprite = s;
            img.raycastTarget = false;
            var rt = (RectTransform)go.transform;
            rt.anchorMin = rt.anchorMax = new Vector2(0, 1);
            rt.pivot = new Vector2(0, 1);
            rt.sizeDelta = s ? new Vector2(s.rect.width, s.rect.height) : Vector2.one;
            rt.anchoredPosition = new Vector2(x, -y);
            return img;
        }

        /// <summary>A scene that wants the whole picture (a long look at something far off) asks it to step aside; it comes
        /// back by itself when no scene is running.</summary>
        public static bool Aside;
        CanvasGroup group;

        public static Hud Create()
        {
            var go = new GameObject("Hud", typeof(RectTransform));
            go.layer = PixelView.PixelUILayer;
            go.transform.SetParent(PixelView.I.pixelRoot, false);
            PixelView.Stretch((RectTransform)go.transform);
            I = go.AddComponent<Hud>();
            I.group = go.AddComponent<CanvasGroup>();
            I.group.interactable = false; I.group.blocksRaycasts = false;
            I.Build();
            return I;
        }

        void Build()
        {
            root = (RectTransform)transform;
            digits = new Sprite[10];
            for (int i = 0; i < 10; i++) digits[i] = UISprite("digit_" + i);
            flameFull = UISprite("life_full");
            flameEmpty = UISprite("life_empty");
            flameHalf = UISprite("life_half");
            meterBox = Pixel(root, UISprite("meter"), 7, 5, "meter").gameObject;
            var fillGo = new GameObject("fill", typeof(RectTransform));
            fillGo.layer = PixelView.PixelUILayer;
            fillGo.transform.SetParent(root, false);
            meterFill = fillGo.AddComponent<Image>();
            meterFill.color = new Color(0.31f, 0.47f, 0.82f);
            var frt = (RectTransform)fillGo.transform;
            frt.anchorMin = frt.anchorMax = new Vector2(0, 1);
            frt.pivot = new Vector2(0, 0);
            frt.anchoredPosition = new Vector2(11, -35);
            frt.sizeDelta = new Vector2(4, 24);
            itemBox = Pixel(root, UISprite("itembox"), 22, 6, "itembox").gameObject;
            item = Pixel(root, Items.Icon(Items.Current) ?? UISprite("icon_lantern"), 25, 9, "item");
            shownItem = Items.Current == null ? null : Items.Current.id + ":" + Items.Current.Art;
            // what the action button would do this moment, as a word
            actCv = new PixelCanvas(44, 13);
            var ago = new GameObject("action", typeof(RectTransform));
            ago.layer = PixelView.PixelUILayer;
            ago.transform.SetParent(root, false);
            var ari = ago.AddComponent<RawImage>();
            ari.raycastTarget = false;
            ari.texture = actCv.tex;
            var art = (RectTransform)ago.transform;
            art.anchorMin = art.anchorMax = new Vector2(0, 1);
            art.pivot = new Vector2(0, 1);
            art.sizeDelta = new Vector2(44, 13);
            art.anchoredPosition = new Vector2(92, -7);
            Pixel(root, UISprite("coin"), 50, 5, "coin");
            coinDigits = new[] { Pixel(root, digits[0], 48, 14), Pixel(root, digits[0], 54, 14), Pixel(root, digits[0], 60, 14) };
            Pixel(root, UISprite("key"), 76, 4, "key");
            keyDigits = new[] { Pixel(root, digits[0], 74, 14), Pixel(root, digits[0], 80, 14) };
        }

        /// <summary>How many rows of flames his life takes up (what is shown under them moves down to make room).</summary>
        public static int Rows { get; private set; } = 1;

        void Layout(int max)
        {
            foreach (var f in flames) if (f) Destroy(f.gameObject);
            flames.Clear();
            var label = transform.Find("life_label");
            if (label) Destroy(label.gameObject);
            int n = max / 2;
            // (ten to a row: a man with every vessel in two chapters has seventeen, and a row of seventeen runs into the purse)
            const int PerRow = 10;
            int wide = Mathf.Min(n, PerRow);
            Rows = Mathf.Max(1, (n + PerRow - 1) / PerRow);
            float W = PixelView.I.width - PixelView.I.safe.x - PixelView.I.safe.width;
            float x0 = W - 10 - 12 * wide;
            var word = UISprite("life_label");
            Pixel(root, word, wide <= 5 ? x0 - 6 : Mathf.Round(x0 + (12 * wide - word.rect.width) * 0.5f), 3, "life_label");
            for (int i = 0; i < n; i++) flames.Add(Pixel(root, flameFull, x0 + (i % PerRow) * 12, 13 + (i / PerRow) * 12, "flame"));
        }

        void Update()
        {
            if (Aside && !(Story.I && Story.I.Running)) Aside = false;
            if (group) group.alpha = Mathf.MoveTowards(group.alpha, Aside ? 0f : 1f, Time.unscaledDeltaTime * 2.5f);
            var p = Player.I;
            if (!p) return;
            var h = p.health;
            // keep clear of notches and rounded corners
            var sa = PixelView.I.safe;
            if (!sa.Equals(shownSafe))
            {
                shownSafe = sa;
                root.offsetMin = new Vector2(sa.x, 0);
                root.offsetMax = new Vector2(-sa.width, -sa.height);
                shownMax = -1;
            }
            if (h.max != shownMax) { Layout(h.max); shownMax = h.max; shownLife = -1; }
            if (h.hp != shownLife)
            {
                for (int i = 0; i < flames.Count; i++)
                    flames[i].sprite = h.hp >= (i + 1) * 2 ? flameFull : h.hp == i * 2 + 1 ? flameHalf : flameEmpty;
                shownLife = h.hp;
            }
            if (p.coins != shownCoins)
            {
                int c = Mathf.Clamp(p.coins, 0, 999);
                coinDigits[0].sprite = digits[c / 100]; coinDigits[1].sprite = digits[(c / 10) % 10]; coinDigits[2].sprite = digits[c % 10];
                shownCoins = p.coins;
            }
            if (p.keys != shownKeys)
            {
                int k = Mathf.Clamp(p.keys, 0, 99);
                keyDigits[0].sprite = digits[k / 10]; keyDigits[1].sprite = digits[k % 10];
                shownKeys = p.keys;
            }
            var cur = Items.Current;
            string showing = cur == null ? null : cur.id + ":" + cur.Art;
            if (showing != shownItem)
            {
                shownItem = showing;
                var sp = Items.Icon(cur);
                if (sp) { item.sprite = sp; item.rectTransform.sizeDelta = new Vector2(sp.rect.width, sp.rect.height); }
            }
            // nothing to show for a flame he has not found yet, or a sleep he does not dare
            bool lamp = p.hasLantern;
            if (meterBox.activeSelf != lamp) { meterBox.SetActive(lamp); meterFill.gameObject.SetActive(lamp); itemBox.SetActive(lamp); }
            if (item.gameObject.activeSelf != (cur != null)) item.gameObject.SetActive(cur != null);
            if (pulse > 0)
            {
                // something has just gone into the box, or come out of it
                pulse = Mathf.Max(0, pulse - Time.unscaledDeltaTime * 2.6f);
                item.rectTransform.localScale = Vector3.one * (1f + 0.7f * pulse * pulse);
            }
            var act = p.state == Player.State.Free || p.state == Player.State.Guard ? p.Action : Player.Act.None;
            if (act != shownAct)
            {
                shownAct = act;
                actCv.Clear(new Color32(0, 0, 0, 0));
                if (act != Player.Act.None)
                {
                    string word = act.ToString();
                    var f = PixelFont.Main;
                    var dark = new Color32(6, 4, 12, 255);
                    for (int ox = -1; ox <= 1; ox++)
                        for (int oy = -1; oy <= 1; oy++)
                            if (ox != 0 || oy != 0) f.DrawString(actCv, 2 + ox, 2 + oy, word, dark);
                    f.DrawString(actCv, 2, 2, word, new Color32(246, 200, 90, 255));
                }
                actCv.Apply();
            }
            float lvl = Dream.I ? Dream.I.Drowsiness : 1;
            var frt = meterFill.rectTransform;
            frt.sizeDelta = new Vector2(4, Mathf.Round(24 * lvl));
            meterFill.color = Dream.I && Dream.I.Dreaming ? new Color(0.95f, 0.75f, 0.32f) : new Color(0.31f, 0.47f, 0.82f);
        }
    }
}
