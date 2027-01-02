// Import rules: textures and UI art stay pixel-crisp (point filter, no compression, no mips), except the
// touch buttons, which are drawn large and scaled smoothly;
// models from Blender come in with legacy animations, vertex colours and no materials.
using UnityEditor;
using UnityEngine;

namespace Wakefire.EditorTools
{
    public class Importers : AssetPostprocessor
    {
        public override uint GetVersion() => 10;

        void OnPreprocessAudio()
        {
            if (!assetPath.StartsWith("Assets/Wakefire/Resources/")) return;
            var a = (AudioImporter)assetImporter;
            bool music = assetPath.Contains("/Resources/Music/") || System.IO.Path.GetFileName(assetPath).StartsWith("amb_");
            var s = a.defaultSampleSettings;
            s.loadType = music ? AudioClipLoadType.Streaming : AudioClipLoadType.DecompressOnLoad;
            s.compressionFormat = AudioCompressionFormat.Vorbis;
            s.quality = music ? 0.42f : 0.7f;
            s.sampleRateSetting = AudioSampleRateSetting.PreserveSampleRate;
            s.preloadAudioData = !music;
            a.defaultSampleSettings = s;
            a.forceToMono = !music;
            a.loadInBackground = music;
        }

        /// <summary>The companions of a picture that are data and not colours (a normal with a height, how wet, how deep) end in _lin. (A lintel and a washing line only have it in them.)</summary>
        static bool Data(string path) => System.IO.Path.GetFileNameWithoutExtension(path).EndsWith("_lin");

        void OnPreprocessTexture()
        {
            if (assetPath.StartsWith("Assets/Wakefire/Icon/"))
            {
                var ic = (TextureImporter)assetImporter;
                ic.textureType = TextureImporterType.Default;
                ic.filterMode = FilterMode.Point;
                ic.mipmapEnabled = false;
                ic.textureCompression = TextureImporterCompression.Uncompressed;
                ic.npotScale = TextureImporterNPOTScale.None;
                ic.maxTextureSize = 1024;
                return;
            }
            if (!assetPath.StartsWith("Assets/Wakefire/Resources/")) return;
            var t = (TextureImporter)assetImporter;
            t.filterMode = FilterMode.Point;
            t.mipmapEnabled = false;
            t.textureCompression = TextureImporterCompression.Uncompressed;
            t.npotScale = TextureImporterNPOTScale.None;
            t.alphaIsTransparency = !Data(assetPath);      // normal maps keep the height in alpha: don't let the importer repaint them
            t.maxTextureSize = 8192;
            t.isReadable = assetPath.Contains("/Resources/Fonts/") || assetPath.Contains("/Resources/Menu/") || assetPath.Contains("_deep_lin");      // the menus paint with these; the game asks the last where the snow lies
            if (assetPath.Contains("/Resources/UI/"))
            {
                t.textureType = TextureImporterType.Sprite;
                t.spritePixelsPerUnit = 1;
                t.wrapMode = TextureWrapMode.Clamp;
                if (assetPath.Contains("/UI/Touch/"))
                {
                    // the touch buttons are metalwork drawn large and shown at whatever size the phone needs
                    t.filterMode = FilterMode.Trilinear;
                    t.mipmapEnabled = true;
                    t.streamingMipmaps = false;
                }
            }
            else
            {
                t.textureType = TextureImporterType.Default;
                t.wrapMode = TextureWrapMode.Repeat;
                t.sRGBTexture = !Data(assetPath);
            }
        }

        void OnPreprocessModel()
        {
            if (assetPath.StartsWith("Assets/Wakefire/Models/"))
            {
                // rigged characters and their clips: the game dresses and colours them itself, so
                // nothing but meshes, bones and motion comes in. Loose gear (Models/Gear) is plain mesh.
                var r = (ModelImporter)assetImporter;
                bool gear = assetPath.Contains("/Gear/");
                r.materialImportMode = ModelImporterMaterialImportMode.None;
                r.animationType = gear ? ModelImporterAnimationType.None : ModelImporterAnimationType.Generic;
                if (!gear) r.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
                r.importAnimation = !gear;
                r.importBlendShapes = false;
                r.importCameras = false;
                r.importLights = false;
                r.importVisibility = false;
                r.meshCompression = ModelImporterMeshCompression.Off;
                r.isReadable = true;                 // the game measures and paints the body when it dresses it
                r.importNormals = ModelImporterNormals.Import;
                r.animationCompression = ModelImporterAnimationCompression.KeyframeReduction;
                r.animationRotationError = 0.4f;
                r.animationPositionError = 0.4f;
                r.animationScaleError = 0.5f;
                r.optimizeGameObjects = false;
                r.useFileScale = true;
                r.globalScale = 1f;
                return;
            }
            if (!assetPath.StartsWith("Assets/Wakefire/Resources/Models/")) return;
            var m = (ModelImporter)assetImporter;
            m.materialImportMode = ModelImporterMaterialImportMode.None;
            m.animationType = ModelImporterAnimationType.Legacy;
            m.importAnimation = true;
            m.bakeAxisConversion = true;
            m.globalScale = 1f;
            m.useFileScale = true;
            m.importBlendShapes = false;
            m.importCameras = false;
            m.importLights = false;
            m.meshCompression = ModelImporterMeshCompression.Off;
            m.isReadable = assetPath.Contains("/Terrain/");
            m.importNormals = ModelImporterNormals.Import;
            m.animationCompression = ModelImporterAnimationCompression.Off;
            m.resampleCurves = false;
        }
    }
}
