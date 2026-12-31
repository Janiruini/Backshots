using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace Backrooms
{
    /// <summary>Tells the shaders which URP light index belongs to which lamp slot, and where the player's torch is.</summary>
    public class LampShadowFeature : ScriptableRendererFeature
    {
        static readonly int IndexId = Shader.PropertyToID("_BRSlotLight"), TP = Shader.PropertyToID("_BRTorchPos"), TD = Shader.PropertyToID("_BRTorchDir"), TC = Shader.PropertyToID("_BRTorchColor");
        readonly float[] index = new float[NearLamps.Max + 1];
        public override void Create() { }
        public override void AddRenderPasses(ScriptableRenderer renderer, ref RenderingData data)
        {
            for (int i = 0; i < index.Length; i++) index[i] = -1;
            var N = NearLamps.I; var torch = PlayerController.I ? PlayerController.I.ViewLamp : null; bool lit = torch && torch.isActiveAndEnabled;
            var vl = data.lightData.visibleLights; int main = data.lightData.mainLightIndex;
            for (int i = 0, k = 0; i < vl.Length; i++)
            {
                if (i == main) continue; var l = vl[i].light;
                if (l) { if (lit && l == torch) index[NearLamps.Max] = k; else if (N) for (int s = 0; s < NearLamps.Max; s++) if (N.lights[s] == l) index[s] = k; }
                k++;
            }
            Shader.SetGlobalFloatArray(IndexId, index);
            if (!lit) { Shader.SetGlobalVector(TC, Vector4.zero); return; }
            var t = torch.transform; Vector4 p = t.position, d = t.forward; p.w = Mathf.Cos(torch.spotAngle * .5f * Mathf.Deg2Rad); d.w = Mathf.Cos(torch.innerSpotAngle * .5f * Mathf.Deg2Rad); Color c = torch.color.linear * torch.intensity;
            Shader.SetGlobalVector(TP, p); Shader.SetGlobalVector(TD, d); Shader.SetGlobalVector(TC, new Vector4(c.r, c.g, c.b, 1));
        }
    }
}
