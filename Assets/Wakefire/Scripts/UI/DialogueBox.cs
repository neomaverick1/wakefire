// The text box: dark night-blue panel in a bronze frame, the speaker's name on a tab, words
// typed out in the speaker's voice. Markup: {g}gold{/} {r}red {t}dream-teal {w}white,
// '|' holds for a beat, '^' starts a new box, '\n' breaks the line.
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace Wakefire
{
    public class DialogueBox : MonoBehaviour
    {
        public static DialogueBox I;
        public bool Busy { get; private set; }
        /// <summary>The page in the box is all there, and waiting to be turned.</summary>
        public bool PageShown { get; private set; }
        /// <summary>Test and attract mode: pages turn by themselves after a beat.</summary>
        public static float AutoAdvance = 0;

        struct Ch { public char c; public Color32 col; public float hold; }

        const int Lines = 3, PadX = 9, PadY = 7;
        static readonly Color32 Ink = PixelCanvas.Hex("#f4ead8"), Shadow = PixelCanvas.Hex("#07040c"), Gold = PixelCanvas.Hex("#f6c85a"),
            Red = PixelCanvas.Hex("#ff6a58"), Teal = PixelCanvas.Hex("#7ee0e0"), Fill = PixelCanvas.Hex("#161228"), Fill2 = PixelCanvas.Hex("#1d1834"),
            Outline = PixelCanvas.Hex("#0a0610"), Bronze = PixelCanvas.Hex("#bc7a34"), BronzeL = PixelCanvas.Hex("#ffd88a"),
            BronzeD = PixelCanvas.Hex("#6a3a18"), Clear = new Color32(0, 0, 0, 0);

        RawImage boxImg, tabImg;
        PixelCanvas box, tab;
        int boxW, boxH;
        List<List<List<Ch>>> pages;
        string voice;
        bool dream;

        public static DialogueBox Ensure()
        {
            if (I) return I;
            var go = new GameObject("Dialogue", typeof(RectTransform));
            go.layer = PixelView.PixelUILayer;
            go.transform.SetParent(PixelView.I.pixelRoot, false);
            PixelView.Stretch((RectTransform)go.transform);
            I = go.AddComponent<DialogueBox>();
            I.boxImg = MakeImage(go.transform, "box");
            I.tabImg = MakeImage(go.transform, "tab");
            I.boxImg.enabled = I.tabImg.enabled = false;
            return I;
        }

        static RawImage MakeImage(Transform parent, string name)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.layer = PixelView.PixelUILayer;
            go.transform.SetParent(parent, false);
            var img = go.AddComponent<RawImage>();
            img.raycastTarget = false;
            var rt = (RectTransform)go.transform;
            rt.anchorMin = rt.anchorMax = new Vector2(0, 1);
            rt.pivot = new Vector2(0, 1);
            return img;
        }

        /// <summary>Close the box at once, mid-sentence if need be.</summary>
        public static void Reset()
        {
            if (!I) return;
            I.StopAllCoroutines();
            I.options = null;
            I.boxImg.enabled = I.tabImg.enabled = false;
            I.Busy = false;
        }

        /// <summary>Whoever wants to know what is being said (the tests).</summary>
        public static System.Action<string> Spoken;

        /// <summary>Show text and wait until the player has read every box.</summary>
        public static IEnumerator Say(string speaker, string text, string voice = "narrator", bool dreamVoice = false)
        {
            var b = Ensure();
            b.options = null;
            Spoken?.Invoke(text);
            yield return b.Run(speaker, text, voice, dreamVoice);
        }

        /// <summary>Text with a choice on its last box; the answer lands in Choice (0 or 1).</summary>
        public static IEnumerator Ask(string speaker, string text, string a, string b, string voice = "narrator", bool dreamVoice = false)
        {
            var box = Ensure();
            box.options = new[] { a, b };
            yield return box.Run(speaker, text, voice, dreamVoice);
            box.options = null;
        }

        public static int Choice;
        /// <summary>Test runs line up their answers here; each question takes the next one.</summary>
        public static readonly Queue<int> Answers = new Queue<int>();
        string[] options;
        int optSel;

        IEnumerator Run(string speaker, string text, string v, bool dreamVoice)
        {
            Busy = true;
            voice = v;
            dream = dreamVoice;
            Layout();
            pages = Paginate(text, boxW - PadX * 2);
            DrawTab(speaker);
            boxImg.enabled = true;
            yield return null;   // the press that opened this box must not skip it
            foreach (var page in pages)
            {
                int total = 0;
                foreach (var line in page) total += line.Count;
                float shown = 0;
                int last = -1;
                bool done = false;
                PageShown = false;
                while (!done)
                {
                    float speed = Controls.Held(Controls.Interact) || Controls.Held(Controls.Attack) || Controls.FingerDown ? 90f : 42f;
                    if (Advance()) shown = total;
                    int before = (int)shown;
                    shown += Clock.Real * speed;
                    // honour holds: stop at a held character until its beat passes
                    int n = Mathf.Min((int)shown, total);
                    for (int i = before; i < n; i++)
                    {
                        var ch = CharAt(page, i);
                        if (ch.hold > 0 && shown < total)
                        {
                            shown = i + 1;
                            n = i + 1;
                            Draw(page, n, false);
                            Blip(ch.c);
                            yield return Wait(ch.hold);
                            break;
                        }
                        if (i % 2 == 0) Blip(ch.c);
                    }
                    if (n != last) { Draw(page, n, false); last = n; }
                    if (n >= total) done = true;
                    yield return null;
                }
                // wait for the reader, with the bronze arrow bobbing (or a choice on the last box)
                PageShown = true;
                float t = 0;
                bool lastPage = page == pages[pages.Count - 1];
                if (lastPage && options != null)
                {
                    optSel = Answers.Count > 0 ? Answers.Dequeue() : 0;
                    yield return null;
                    while (true)
                    {
                        t += Clock.Real;
                        var mv = Controls.MoveVector;
                        if (Controls.Move.WasPerformedThisFrame() && Mathf.Abs(mv.x) + Mathf.Abs(mv.y) > 0.5f) { optSel = 1 - optSel; Sfx.Play("menu_move", 0.5f, 0); }
                        DrawOptions(page, total, t);
                        if (Controls.Tapped)
                        {
                            // a finger chooses by touching the answer itself; a tap anywhere else chooses nothing
                            var at = Controls.FingerAt - new Vector2(boxImg.rectTransform.anchoredPosition.x, -boxImg.rectTransform.anchoredPosition.y);
                            int hit = -1;
                            for (int i = 0; i < 2; i++) if (optRect[i].Contains(at)) hit = i;
                            if (hit >= 0) { optSel = hit; DrawOptions(page, total, 0); Choice = optSel; Sfx.Play("menu_ok", 0.7f, 0); break; }
                        }
                        else if (Confirmed() || (AutoAdvance > 0 && t > AutoAdvance)) { Choice = optSel; Sfx.Play("menu_ok", 0.7f, 0); break; }
                        yield return null;
                    }
                    break;
                }
                while (true)
                {
                    t += Clock.Real;
                    Draw(page, total, ((int)(t * 2.5f)) % 2 == 0);
                    if (Advance() || (AutoAdvance > 0 && t > AutoAdvance)) break;
                    yield return null;
                }
                Sfx.Play("text_next");
                yield return null;
            }
            boxImg.enabled = tabImg.enabled = false;
            Busy = false;
        }

        static IEnumerator Wait(float s)
        {
            float t = 0;
            while (t < s)
            {
                if (Controls.Down(Controls.Interact) || Controls.Down(Controls.Attack) || Controls.Tapped) yield break;
                t += Clock.Real;
                yield return null;
            }
        }

        static bool Confirmed() => Controls.Down(Controls.Interact) || Controls.Down(Controls.Attack) || Controls.Down(Controls.Confirm);
        static bool Advance() => Confirmed() || Controls.Tapped;
        readonly Rect[] optRect = new Rect[2];

        /// <summary>Where an answer is on the screen, in screen pixels (test runs touch it there).</summary>
        public Vector2 OptionCentre(int i)
        {
            var c = optRect[i].center + new Vector2(boxImg.rectTransform.anchoredPosition.x, -boxImg.rectTransform.anchoredPosition.y);
            float k = PixelView.I.ScreenScale;
            return new Vector2(c.x * k, (PixelView.Height - c.y) * k);
        }

        void Blip(char c)
        {
            if (char.IsLetterOrDigit(c)) Voice.Blip(voice, c, dream);
        }

        static Ch CharAt(List<List<Ch>> page, int i)
        {
            foreach (var line in page)
            {
                if (i < line.Count) return line[i];
                i -= line.Count;
            }
            return default;
        }

        void Layout()
        {
            int W = PixelView.I.width, H = PixelView.Height;
            boxW = Mathf.Min(W - 20, 372);
            boxH = Lines * PixelFont.Main.Line - 2 + PadY * 2;
            if (box == null || box.W != boxW)
            {
                box = new PixelCanvas(boxW, boxH);
                boxImg.texture = box.tex;
                boxImg.rectTransform.sizeDelta = new Vector2(boxW, boxH);
            }
            // keep the box off Azar and off whoever he is talking to: the bottom of the screen,
            // unless more of the two of them is standing down there than up at the top
            float x = Mathf.Round((W - boxW) / 2f);
            int top = 46, bottom = H - boxH - 8;
            float y = Hidden(bottom, x, H) <= Hidden(top, x, H) ? bottom : top;
            boxImg.rectTransform.anchoredPosition = new Vector2(x, -y);
            tabImg.rectTransform.anchoredPosition = new Vector2(x + 8, -(y - 11));
        }

        /// <summary>How many pixels of Azar and of the one he is speaking with a box whose top edge
        /// is y0 pixels down the screen would cover, name tab included.</summary>
        float Hidden(float y0, float x, int H)
        {
            float sum = 0;
            void Figure(Vector2 at, float tall)
            {
                var px = PixelView.I.WorldToPixel(at);
                float feet = H - px.y;
                // the name tab stands on the box's left shoulder only
                bool underTab = px.x > x && px.x < x + 130;
                float a = Mathf.Max(feet - tall, y0 - (underTab ? 11 : 0)), b = Mathf.Min(feet + 2, y0 + boxH);
                if (b > a && px.x > x - 8 && px.x < x + boxW + 8) sum += b - a;
            }
            if (Player.I) Figure(Player.I.pos, 28);
            if (Story.I && Story.I.Speaker) Figure(Story.I.Speaker.pos, 28);
            if (SleeplessKing.I) Figure(SleeplessKing.I.pos, 46);
            return sum;
        }

        void DrawTab(string speaker)
        {
            if (string.IsNullOrEmpty(speaker)) { tabImg.enabled = false; return; }
            var f = PixelFont.Main;
            int w = f.Measure(speaker) + 12, h = 13;
            tab = new PixelCanvas(w, h);
            tab.Clear(Clear);
            tab.Rect(0, 0, w, h, Outline);
            tab.Rect(1, 1, w - 2, h - 1, Bronze);
            tab.HLine(1, 1, w - 2, BronzeL);
            tab.Rect(2, 2, w - 4, h - 2, Fill);
            f.DrawString(tab, 6, 3, speaker, Gold, Shadow);
            tab.Apply();
            tabImg.texture = tab.tex;
            tabImg.rectTransform.sizeDelta = new Vector2(w, h);
            tabImg.enabled = true;
            tabImg.transform.SetAsLastSibling();
        }

        void Frame()
        {
            int w = boxW, h = boxH;
            box.Clear(Clear);
            box.Rect(0, 0, w, h, Outline);
            box.Rect(1, 1, w - 2, h - 2, Bronze);
            box.HLine(1, 1, w - 2, BronzeL);
            box.VLine(1, 1, h - 2, BronzeL);
            box.HLine(1, h - 2, w - 2, BronzeD);
            box.VLine(w - 2, 1, h - 2, BronzeD);
            box.Rect(3, 3, w - 6, h - 6, Outline);
            // night-blue fill with a faint dithered lift towards the top
            for (int y = 4; y < h - 4; y++)
                for (int x = 4; x < w - 4; x++)
                {
                    bool lift = y < 4 + (h - 8) / 3 && ((x + y) & 1) == 0 && y < 4 + (h - 8) / 3 - (x & 1);
                    box.Set(x, y, lift ? Fill2 : Fill);
                }
            // bronze rivets in the corners
            foreach (var (cx, cy) in new[] { (5, 5), (w - 7, 5), (5, h - 7), (w - 7, h - 7) })
            {
                box.Set(cx, cy, BronzeL); box.Set(cx + 1, cy, Bronze); box.Set(cx, cy + 1, Bronze); box.Set(cx + 1, cy + 1, BronzeD);
            }
        }

        void Draw(List<List<Ch>> page, int count, bool arrow)
        {
            Frame();
            var f = PixelFont.Main;
            int y = PadY;
            int left = count;
            foreach (var line in page)
            {
                int x = PadX;
                foreach (var ch in line)
                {
                    if (left-- <= 0) break;
                    x += f.Draw(box, x, y, ch.c, ch.col, Shadow);
                }
                y += f.Line;
            }
            if (arrow) f.Draw(box, boxW - PadX - 4, boxH - PadY - 2, '▼', Gold, Shadow);
            box.Apply();
        }

        void DrawOptions(List<List<Ch>> page, int count, float t)
        {
            Draw(page, count, false);
            var f = PixelFont.Main;
            int y = boxH - PadY - f.Line + 2;
            int x = boxW - PadX - f.Measure(options[0]) - f.Measure(options[1]) - 34;
            for (int i = 0; i < 2; i++)
            {
                bool on = i == optSel;
                if (on && ((int)(t * 3f)) % 2 == 0) f.Draw(box, x - 8, y, '>', Gold, Shadow);
                int x0 = x;
                x = f.DrawString(box, x, y, options[i], on ? Gold : Ink, Shadow) + 16;
                optRect[i] = new Rect(x0 - 12, y - 9, x - 16 - x0 + 22, f.Line + 18);      // a thumb's worth of room round each answer
            }
            box.Apply();
        }

        // ---------------------------------------------------------------- text layout
        /// <summary>How many pages a text takes in a box as wide as a view of this many game pixels (for checks).</summary>
        public static int PageCount(string text, int viewWidth = 320) => Paginate(text, Mathf.Min(viewWidth - 20, 372) - PadX * 2).Count;

        static List<List<List<Ch>>> Paginate(string text, int width)
        {
            var pages = new List<List<List<Ch>>>();
            foreach (var pageText in text.Split('^'))
            {
                var chars = Parse(pageText.Trim());
                // (what goes into one box goes into one box. What does not goes on in another, and a box ends where a sentence does)
                for (int at = 0; at < chars.Count;)
                {
                    int to = at;
                    List<List<Ch>> fits = null;
                    while (to < chars.Count)
                    {
                        int end = SentenceEnd(chars, to);
                        var l = Lay(chars.GetRange(at, end - at), width);
                        if (l.Count > Lines) break;
                        fits = l;
                        to = end;
                    }
                    if (fits == null)
                    {
                        // one sentence that is longer than a box: as full as it will go
                        fits = Lay(chars.GetRange(at, chars.Count - at), width);
                        if (fits.Count > Lines) fits = fits.GetRange(0, Lines);
                        int n = 0;
                        foreach (var l in fits) foreach (var ch in l) if (ch.c != ' ') n++;
                        for (to = at; to < chars.Count && (n > 0 || chars[to].c == ' ' || chars[to].c == '\n'); to++) if (chars[to].c != ' ' && chars[to].c != '\n') n--;
                    }
                    if (fits.Count > 0) pages.Add(fits);
                    at = to;
                }
            }
            return pages;
        }

        /// <summary>Where the sentence that i stands in is over: the place of the first letter of the next one. "Mr." ends none, and neither do three dots before a small letter.</summary>
        static int SentenceEnd(List<Ch> c, int i)
        {
            for (int k = i; k < c.Count; k++)
            {
                if (c[k].c != '.' && c[k].c != '!' && c[k].c != '?') continue;
                int e = k + 1;
                while (e < c.Count && ".!?'\")".IndexOf(c[e].c) >= 0) e++;
                if (e < c.Count && c[e].c != ' ' && c[e].c != '\n') { k = e - 1; continue; }
                int next = e;
                while (next < c.Count && (c[next].c == ' ' || c[next].c == '\n')) next++;
                if (next >= c.Count) return c.Count;
                bool title = c[k].c == '.' && k >= 2 && c[k - 1].c == 'r' && (c[k - 2].c == 'M' || c[k - 2].c == 'D') && (k == 2 || c[k - 3].c == ' ');
                if (!title && !char.IsLower(c[next].c)) return next;
                k = next - 1;
            }
            return c.Count;
        }

        /// <summary>The boxes a text comes in, as plain words (for checks).</summary>
        public static List<string> Boxes(string text, int viewWidth)
        {
            var all = new List<string>();
            foreach (var page in Paginate(text, Mathf.Min(viewWidth - 20, 372) - PadX * 2))
            {
                var s = new System.Text.StringBuilder();
                foreach (var l in page) { if (s.Length > 0) s.Append(' '); foreach (var ch in l) s.Append(ch.c); }
                all.Add(s.ToString());
            }
            return all;
        }

        /// <summary>Letters laid out in lines of this width, as many as it takes.</summary>
        static List<List<Ch>> Lay(List<Ch> chars, int width)
        {
            var f = PixelFont.Main;
            var lines = new List<List<Ch>>();
            var line = new List<Ch>();
            int lineW = 0;
            int i = 0;
            while (i < chars.Count)
            {
                if (chars[i].c == '\n')
                {
                    lines.Add(line); line = new List<Ch>(); lineW = 0; i++;
                    continue;
                }
                // next word (including trailing space)
                int j = i;
                int ww = 0;
                while (j < chars.Count && chars[j].c != ' ' && chars[j].c != '\n') { ww += f.Advance(chars[j].c); j++; }
                if (lineW > 0 && lineW + ww - f.Space > width)
                {
                    // drop the trailing space of the previous line
                    if (line.Count > 0 && line[line.Count - 1].c == ' ') line.RemoveAt(line.Count - 1);
                    lines.Add(line); line = new List<Ch>(); lineW = 0;
                }
                for (int k = i; k < j; k++) line.Add(chars[k]);
                lineW += ww;
                if (j < chars.Count && chars[j].c == ' ')
                {
                    if (lineW > 0) { line.Add(chars[j]); lineW += f.Advance(' '); }
                    j++;
                }
                i = j;
            }
            if (line.Count > 0 && line[line.Count - 1].c == ' ') line.RemoveAt(line.Count - 1);
            if (line.Count > 0) lines.Add(line);
            return lines;
        }

        static List<Ch> Parse(string s)
        {
            var list = new List<Ch>();
            Color32 col = Ink;
            for (int i = 0; i < s.Length; i++)
            {
                char c = s[i];
                if (c == '{')
                {
                    int e = s.IndexOf('}', i);
                    if (e > i)
                    {
                        string tag = s.Substring(i + 1, e - i - 1);
                        col = tag switch { "g" => Gold, "r" => Red, "t" => Teal, _ => Ink };
                        i = e;
                        continue;
                    }
                }
                if (c == '|')
                {
                    if (list.Count > 0) { var last = list[list.Count - 1]; last.hold += 0.32f; list[list.Count - 1] = last; }
                    continue;
                }
                if (c == '…' || (c == '.' && i + 2 < s.Length && s[i + 1] == '.' && s[i + 2] == '.'))
                {
                    // an ellipsis types out slowly: three beats
                    for (int k = 0; k < 3; k++) list.Add(new Ch { c = '.', col = col, hold = 0.16f });
                    if (c == '.') i += 2;
                    continue;
                }
                list.Add(new Ch { c = c, col = col });
            }
            return list;
        }
    }
}
