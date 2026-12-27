// The game is drawn at 180 lines (a whole multiple on 720p, 1080p, 1440p and 4K) and blown up with nearest-
// neighbour filtering. The camera snaps to whole pixels and the leftover sub-pixel offset
// slides the final image so scrolling stays smooth. A light layer (moonlit ambient plus
// torch and lantern rings) is rendered alongside and multiplied in on the display.
// The pixel HUD has its own low-res target, drawn on top without the slide.
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.UI;

namespace Wakefire
{
    public class PixelView : MonoBehaviour
    {
        public static PixelView I;
        /// <summary>Render lines: about 180, picked so the screen is a whole multiple of it (crisp pixels on every phone).</summary>
        public static int Height { get; private set; } = 180;
        public const int Lines = 180;
        public const float PPU = 16f;            // pixels per world unit (one tile)
        public const int PixelUILayer = 6;
        public const int LightLayer = 11;

        public Camera world, light, ui;
        public RenderTexture worldRT, lightRT, uiRT;
        RenderTexture glowRT, glowTemp;          // what burns in the picture, blurred, for the glow
        public RenderTexture weatherRT;          // rain, snow, what the wet ground gives back, clouds going over (WFWeather)
        Material ember, weather;
        static readonly int WxOnId = Shader.PropertyToID("_WF_WxOn"), AirId = Shader.PropertyToID("_WF_Air");
        public int width;
        /// <summary>Notch and corner insets in render pixels: x = left, y = bottom, width = right, height = top.</summary>
        public RectInt safe;
        Rect lastSafe;
        public Canvas pixelCanvas;               // HUD and dialogue, in render pixels
        public RectTransform pixelRoot;
        public Canvas display;
        public RectTransform touchRoot;
        public Color ambient = new Color(0.92f, 0.93f, 1.03f);
        // ---- who has the light of the place for a moment (a Snuffer coming down on it, a treasure held up, lightning). The sky keeps its hands
        // off it as long as somebody has, and takes it back by itself when nobody has: what was borrowed at dusk is not given back at dusk's colour.
        static readonly System.Collections.Generic.HashSet<Component> borrowers = new System.Collections.Generic.HashSet<Component>();
        public static void Borrow(Component who) { if (who) borrowers.Add(who); }
        public static void GiveBack(Component who) { borrowers.Remove(who); }
        public static bool Lent { get { if (borrowers.Count > 0) borrowers.RemoveWhere(b => !b); return borrowers.Count > 0; } }
        public float nightStrength = 1f;

        public Transform target;
        public Vector2 focus;
        public float followSharpness = 10f;
        public Vector2 lookAhead;
        /// <summary>Somewhere the picture leans towards while he stands where he is (something tall he ought to be able to see
        /// the top of): the story's to set, and to put back.</summary>
        public Vector2 bias;
        public Rect? bounds;
        float shakeTime, shakeAmp;
        Vector2 shakePx;
        RawImage worldImage, uiImage;
        Material composite;
        int lastW, lastH;

        public float ScreenScale => Screen.height / (float)Height;

        public static PixelView Create()
        {
            var go = new GameObject("PixelView");
            DontDestroyOnLoad(go);
            var v = go.AddComponent<PixelView>();
            v.Build();
            Shades.Ensure();
            return v;
        }

        Camera MakeCamera(string name, int mask, Color clear, int renderer)
        {
            var go = new GameObject(name);
            go.transform.SetParent(transform, false);
            var c = go.AddComponent<Camera>();
            c.orthographic = true;
            c.orthographicSize = Height / (2f * PPU);
            c.nearClipPlane = 0.1f;
            c.farClipPlane = 100f;
            c.clearFlags = CameraClearFlags.SolidColor;
            c.backgroundColor = clear;
            c.cullingMask = mask;
            c.allowMSAA = false;
            c.allowHDR = false;
            c.transparencySortMode = TransparencySortMode.CustomAxis;
            c.transparencySortAxis = new Vector3(0, 1, 0);
            var d = c.GetUniversalAdditionalCameraData();
            d.renderPostProcessing = false;
            d.antialiasing = AntialiasingMode.None;
            d.SetRenderer(renderer);
            return c;
        }

        void Build()
        {
            I = this;
            world = MakeCamera("WorldCamera", ~((1 << PixelUILayer) | (1 << LightLayer) | (1 << ModelStage.Layer)), new Color(0.03f, 0.03f, 0.06f, 1), 0);
            light = MakeCamera("LightCamera", 1 << LightLayer, ambient, 1);
            light.allowHDR = true;
            light.depth = 5;                     // (after the world: a fire asks the picture what stands where; and the weather is laid over it all when both are there)
            light.transform.SetParent(world.transform, false);
            ui = MakeCamera("PixelUICamera", 1 << PixelUILayer, new Color(0, 0, 0, 0), 1);
            ui.transform.position = new Vector3(0, -5000, -10);
            ui.depth = -10;

            var pc = new GameObject("PixelCanvas");
            pc.layer = PixelUILayer;
            pc.transform.SetParent(ui.transform, false);
            pixelCanvas = pc.AddComponent<Canvas>();
            pixelCanvas.renderMode = RenderMode.ScreenSpaceCamera;
            pixelCanvas.worldCamera = ui;
            pixelCanvas.planeDistance = 5;
            pixelCanvas.pixelPerfect = true;
            var cs = pc.AddComponent<CanvasScaler>();
            cs.uiScaleMode = CanvasScaler.ScaleMode.ConstantPixelSize;
            cs.scaleFactor = 1;
            pixelRoot = pc.GetComponent<RectTransform>();

            var dgo = new GameObject("Display");
            dgo.transform.SetParent(transform, false);
            display = dgo.AddComponent<Canvas>();
            display.renderMode = RenderMode.ScreenSpaceOverlay;
            display.sortingOrder = 0;
            dgo.AddComponent<CanvasScaler>().uiScaleMode = CanvasScaler.ScaleMode.ConstantPixelSize;
            dgo.AddComponent<GraphicRaycaster>();
            worldImage = MakeImage("World", dgo.transform);
            composite = new Material(Shader.Find("Wakefire/Composite"));
            worldImage.material = composite;
            uiImage = MakeImage("PixelUI", dgo.transform);
            var tgo = new GameObject("Touch", typeof(RectTransform));
            tgo.transform.SetParent(dgo.transform, false);
            touchRoot = (RectTransform)tgo.transform;
            Stretch(touchRoot);
            Resize();
        }

        void OnEnable() => UnityEngine.Rendering.RenderPipelineManager.endCameraRendering += AfterCamera;
        void OnDisable() => UnityEngine.Rendering.RenderPipelineManager.endCameraRendering -= AfterCamera;

        /// <summary>Once the world is drawn: pick out what burns and blur it, for the composite to lay over the display.</summary>
        void AfterCamera(UnityEngine.Rendering.ScriptableRenderContext context, Camera cam)
        {
            if (cam != light || !glowRT || !worldRT) return;
            if (!ember)
            {
                var src = Resources.Load<Material>("Materials/Ember");
                if (!src) return;
                ember = new Material(src);
            }
            Graphics.Blit(worldRT, glowTemp, ember, 0);
            Graphics.Blit(glowTemp, glowRT, ember, 1);
            bool on = Sky.InPicture && weatherRT;
            if (on && !weather)
            {
                var src = Resources.Load<Material>("Materials/Weather");
                if (src) weather = new Material(src);
            }
            on &= weather;
            Shader.SetGlobalFloat(WxOnId, on ? 1f : 0f);
            if (!on) return;
            weather.SetTexture("_LightTex", lightRT);
            weather.SetFloat("_Strength", nightStrength);
            Shader.SetGlobalVector(AirId, Sky.Air);
            Graphics.Blit(worldRT, weatherRT, weather, 0);
        }

        static RawImage MakeImage(string name, Transform parent)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(parent, false);
            var img = go.AddComponent<RawImage>();
            img.raycastTarget = false;
            Stretch((RectTransform)go.transform);
            return img;
        }

        public static void Stretch(RectTransform rt)
        {
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.offsetMin = Vector2.zero;
            rt.offsetMax = Vector2.zero;
        }

        static RenderTexture RT(string name, int w, int h, bool hdr = false)
        {
            var fmt = hdr && SystemInfo.SupportsRenderTextureFormat(RenderTextureFormat.ARGBHalf) ? RenderTextureFormat.ARGBHalf : RenderTextureFormat.ARGB32;
            var r = new RenderTexture(w, h, 24, fmt) { filterMode = FilterMode.Point, name = name, antiAliasing = 1 };     // 24: depth with a stencil, which the shadows use
            r.Create();
            return r;
        }

        void Resize()
        {
            lastW = Screen.width;
            lastH = Screen.height;
            int scale = Mathf.Max(1, Mathf.RoundToInt(Screen.height / (float)Lines));
            Height = Mathf.Clamp(Screen.height / scale, 164, 208);
            // pixels stay square on every shape of screen: on narrow ones (4:3 tablets, a fold
            // opened flat) the view grows taller rather than the picture squashing
            float aspect = Screen.width / (float)Mathf.Max(1, Screen.height);
            if (Height * aspect < 256) Height = Mathf.Min(560, Mathf.CeilToInt(256 / aspect));
            if (Height % 2 == 1) Height++;
            width = Mathf.Max(2, Mathf.RoundToInt(Height * aspect));
            if (width % 2 == 1) width++;
            foreach (var (cam, rt) in new[] { (world, worldRT), (light, lightRT), (ui, uiRT) })
                if (rt) { cam.targetTexture = null; rt.Release(); Destroy(rt); }
            foreach (var rt in new[] { glowRT, glowTemp, weatherRT })
                if (rt) { rt.Release(); Destroy(rt); }
            glowRT = new RenderTexture(width + 2, Height + 2, 0, RenderTextureFormat.ARGB32) { filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp, name = "WF Glow" };
            glowTemp = new RenderTexture(width + 2, Height + 2, 0, RenderTextureFormat.ARGB32) { filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp, name = "WF Glow pass" };
            weatherRT = new RenderTexture(width + 2, Height + 2, 0, RenderTextureFormat.ARGB32) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp, name = "WF Weather" };
            worldRT = RT("WF World", width + 2, Height + 2);
            lightRT = RT("WF Light", width + 2, Height + 2, true);
            uiRT = RT("WF PixelUI", width, Height);
            world.targetTexture = worldRT;
            light.targetTexture = lightRT;
            ui.targetTexture = uiRT;
            float ortho = (Height + 2) / (2f * PPU);
            world.orthographicSize = ortho;
            light.orthographicSize = ortho;
            ui.orthographicSize = Height / 2f;
            worldImage.texture = worldRT;
            Shader.SetGlobalTexture("_WF_World", worldRT);
            composite.SetTexture("_LightTex", lightRT);
            composite.SetTexture("_GlowTex", glowRT);
            composite.SetTexture("_WxTex", weatherRT);
            uiImage.texture = uiRT;
            uiImage.uvRect = new Rect(0, 0, 1, 1);
            Insets();
        }

        void Insets()
        {
            var sa = lastSafe = Screen.safeArea;
            float kx = width / (float)Mathf.Max(1, Screen.width), ky = Height / (float)Mathf.Max(1, Screen.height);
            safe = new RectInt(Mathf.CeilToInt(sa.xMin * kx), Mathf.CeilToInt(sa.yMin * ky),
                               Mathf.CeilToInt((Screen.width - sa.xMax) * kx), Mathf.CeilToInt((Screen.height - sa.yMax) * ky));
        }

        const int Fires12 = 12;
        static readonly Vector4[] lightAt = new Vector4[Fires12], lightColour = new Vector4[Fires12];
        static readonly float[] lightScore = new float[Fires12];

        /// <summary>Tells the sprite shader about the twelve fires that matter most to what's on screen,
        /// so stone and brick can catch their light on the faces turned towards them.</summary>
        void Fires()
        {
            int n = 0;
            Vector2 c = focus;
            float halfW = width / (2f * PPU), halfH = Height / (2f * PPU);
            foreach (var l in LightBlob.All)
            {
                if (!l || l.radius < 0.5f || !l.Burning(c)) continue;
                Vector2 p = l.transform.position;
                float dx = Mathf.Max(0, Mathf.Abs(p.x - c.x) - halfW), dy = Mathf.Max(0, Mathf.Abs(p.y - c.y) - halfH);
                if (dx > l.radius || dy > l.radius) continue;                       // can't reach the picture
                float score = l.intensity * l.radius / (1f + dx + dy);
                int slot = n < Fires12 ? n++ : -1;
                if (slot < 0)
                {
                    int worst = 0;
                    for (int i = 1; i < Fires12; i++) if (lightScore[i] < lightScore[worst]) worst = i;
                    if (lightScore[worst] >= score) continue;
                    slot = worst;
                }
                lightScore[slot] = score;
                // exactly what the light layer draws for it: where it shows, how wide its rings are this instant, how high it burns
                lightAt[slot] = new Vector4(p.x, p.y, Mathf.Max(0.01f, l.radius * l.Now), l.height);
                var lc = (l.color * (l.intensity * (0.85f + 0.15f * l.Now) * LightBlob.Boost)).linear;
                lightColour[slot] = new Vector4(lc.r, lc.g, lc.b, 1);
            }
            Shader.SetGlobalVectorArray("_WF_Lights", lightAt);
            Shader.SetGlobalVectorArray("_WF_LightColors", lightColour);
            Shader.SetGlobalVector("_WF_Ambient", (Vector4)ambient.linear);
            Shader.SetGlobalFloat("_WF_LightCount", n);
        }

        public void Shake(float pixels, float seconds)
        {
            if (pixels * seconds < shakeAmp * shakeTime) return;
            shakeAmp = pixels;
            shakeTime = seconds;
        }

        public void SnapTo(Vector2 p) => focus = p;

        /// <summary>Where the middle of the picture comes to rest when it follows a point inside a rectangle:
        /// held inside it, or centred on it if the rectangle is smaller than the picture.</summary>
        public Vector2 Clamp(Vector2 f, Rect b)
        {
            float halfW = width / (2f * PPU), halfH = Height / (2f * PPU);
            f.x = b.width < halfW * 2 ? b.center.x : Mathf.Clamp(f.x, b.xMin + halfW, b.xMax - halfW);
            f.y = b.height < halfH * 2 ? b.center.y : Mathf.Clamp(f.y, b.yMin + halfH, b.yMax - halfH);
            return f;
        }

        void LateUpdate()
        {
            if (Screen.width != lastW || Screen.height != lastH) Resize();
            else if (Screen.safeArea != lastSafe) Insets();
            light.backgroundColor = new Color(ambient.r, ambient.g, ambient.b, 0);      // (its alpha is where the shadows of the fires are written, one fire at a time)
            composite.SetFloat("_Strength", nightStrength);
            Fires();
            if (target)
            {
                var goal = (Vector2)target.position + lookAhead + bias;
                focus = Vector2.Lerp(focus, goal, 1f - Mathf.Exp(-followSharpness * Time.unscaledDeltaTime));
            }
            if (bounds.HasValue)
            {
                focus = Clamp(focus, bounds.Value);
            }
            if (shakeTime > 0)
            {
                shakeTime -= Time.unscaledDeltaTime;
                float a = shakeAmp * Mathf.Clamp01(shakeTime * 6f);
                shakePx = new Vector2(Mathf.Round(Random.Range(-a, a)), Mathf.Round(Random.Range(-a, a)));
            }
            else shakePx = Vector2.zero;

            float s = 1f / PPU;
            Vector2 desired = focus + shakePx * s;
            float xs = Mathf.Round(desired.x / s) * s, ys = Mathf.Round(desired.y / s) * s;
            world.transform.position = new Vector3(xs, ys, -20);
            float ox = (desired.x - xs) / s, oy = (desired.y - ys) / s;
            worldImage.uvRect = new Rect((1 + ox) / (width + 2), (1 + oy) / (Height + 2),
                width / (float)(width + 2), Height / (float)(Height + 2));
            Shader.SetGlobalVector("_WF_RTWorld", new Vector4(xs, ys, (width + 2) / (float)PPU, (Height + 2) / (float)PPU));
            AirBend.Push();
        }

        /// <summary>World point to the pixel HUD (origin bottom-left, render pixels).</summary>
        public Vector2 WorldToPixel(Vector3 p)
        {
            var c = world.transform.position;
            return new Vector2((p.x - c.x) * PPU + width / 2f, (p.y - c.y) * PPU + Height / 2f);
        }
    }
}
