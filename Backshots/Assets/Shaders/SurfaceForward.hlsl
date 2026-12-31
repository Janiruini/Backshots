#include "SurfaceInput.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
#include "BackroomsLight.hlsl"
#include "BackroomsShadow.hlsl"
// Relief from the height channel of the mask (B, 1 = high).
float2 BRParallax(float2 uv, float3 vt)
{
    float2 dx = ddx(uv), dy = ddy(uv); const int N = 16; float2 st = -vt.xy / max(vt.z, 0.25) * _Parallax / N, u = uv; float h = 1, ph = 1, s = 1;
    [loop] for (int i = 0; i < N; i++) { s = SAMPLE_TEXTURE2D_GRAD(_MaskMap, sampler_MaskMap, u, dx, dy).b; if (s >= h) break; ph = s; h -= 1.0 / N; u += st; }
    if (h > 0.999) return u;
    float a = max(s - h, 0), b = max(h + 1.0 / N - ph, 0); return u - st * saturate(a / max(a + b, 1e-4));
}
struct A { float4 p : POSITION; float3 n : NORMAL; float4 t : TANGENT; float2 uv : TEXCOORD0; half4 c : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
struct V { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; float3 ws : TEXCOORD1; float3 n : TEXCOORD2; float4 t : TEXCOORD3; half4 c : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
V vert(A i)
{
    V o = (V)0; UNITY_SETUP_INSTANCE_ID(i); UNITY_TRANSFER_INSTANCE_ID(i, o);
    o.ws = TransformObjectToWorld(i.p.xyz);
#if defined(BR_NOCLIP)
    float gl = _BRMisc.z;
    o.ws += TransformObjectToWorldNormal(i.n) * (BRNoise(o.ws.xy * 3 + gl * 2) - 0.5) * 0.12 * _Glitch;
#endif
    o.cs = TransformWorldToHClip(o.ws);
    o.n = TransformObjectToWorldNormal(i.n);
    o.t = float4(TransformObjectToWorldDir(i.t.xyz), i.t.w * GetOddNegativeScale());
    o.uv = i.uv * _BaseMap_ST.xy + _BaseMap_ST.zw; o.c = i.c;
    return o;
}
half4 frag(V i, FRONT_FACE_TYPE face : FRONT_FACE_SEMANTIC) : SV_Target
{
    UNITY_SETUP_INSTANCE_ID(i);
    float2 uv = i.uv; float3 glow = 0;
#if defined(BR_NOCLIP)
    float T = _BRMisc.z;
    float band = step(0.72, BRHash(float2(floor(i.ws.y * 14), floor(T * 11))));
    uv.x += band * (BRHash(float2(floor(T * 17), floor(i.ws.y * 14))) - 0.5) * 0.5 * _Glitch;
    uv += (BRNoise(i.ws.xy * 4 + T) - 0.5) * 0.09 * _Glitch;
    float2 e = uv * 1.0;
    float hole = smoothstep(0.35, 0.8, BRNoise(i.ws.xy * 1.7 + float2(i.ws.z, T * 0.6)) * (0.6 + 0.4 * sin(T * 1.7)));
    glow = (float3(0.55, 0.9, 1) * hole * 0.5 + band * float3(0.5, 0.15, 0.6) * 0.35) * _Glitch * (0.6 + 0.4 * BRHash(floor(T * 20).xx));
#endif
    float3 v = GetWorldSpaceNormalizeViewDir(i.ws), gn = normalize(i.n) * IS_FRONT_VFACE(face, 1, -1), bt = i.t.w * cross(gn, i.t.xyz);
    float2 dUx = ddx(uv), dUy = ddy(uv);
    if (_Parallax > 0) { float close = saturate(1.4 - distance(_WorldSpaceCameraPos, i.ws) * 0.14); if (close > 0) uv = lerp(uv, BRParallax(uv, float3(dot(v, i.t.xyz), dot(v, bt), dot(v, gn))), close); }
    half4 b = SAMPLE_TEXTURE2D_GRAD(_BaseMap, sampler_BaseMap, uv, dUx, dUy) * _BaseColor;
#if defined(_ALPHATEST_ON)
    clip(b.a - _Cutoff);
#endif
    half4 m = SAMPLE_TEXTURE2D_GRAD(_MaskMap, sampler_MaskMap, uv, dUx, dUy);
    half3 nt = UnpackNormalScale(SAMPLE_TEXTURE2D_GRAD(_BumpMap, sampler_BumpMap, uv, dUx, dUy), _BumpScale);
    float smooth = saturate(m.a * _Smoothness), metal = saturate(m.r * _Metallic), occ = lerp(1, m.g, _Occlusion);
    half3 albedo = b.rgb;
#if defined(BR_WET)
    float pud = SAMPLE_TEXTURE2D(_PuddleMap, sampler_PuddleMap, i.ws.xz / 8).r * 0.65 + SAMPLE_TEXTURE2D(_PuddleMap, sampler_PuddleMap, i.ws.zx / 21 + 0.37).r * 0.6;
    pud = smoothstep(0.42, 0.7, pud * _Wet);
    float damp = smoothstep(0.1, 0.6, pud * 1.3);
    albedo *= lerp(1, 0.5, damp);
    float2 rip = float2(BRNoise(i.ws.xz * 9 + _BRMisc.z * 0.7), BRNoise(i.ws.zx * 9 - _BRMisc.z * 0.6)) - 0.5;
    nt = lerp(nt, half3(rip * 0.018, 1), pud);
    smooth = lerp(smooth, 0.94, pud); occ = lerp(occ, 1, pud); metal *= 1 - pud;
#endif
    float3 n = normalize(nt.x * i.t.xyz + nt.y * bt + nt.z * gn);
    InputData d = (InputData)0;
    d.positionWS = i.ws; d.positionCS = i.cs; d.normalWS = n; d.viewDirectionWS = v;
    d.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs);
    d.shadowMask = half4(1, 1, 1, 1);
    float ao, baked, open; float3 shine, lampLit = BRNearLamps(i.ws, n, gn, v, smooth, i.cs.xy, baked, open, shine);
    d.bakedGI = BRIrradianceEx(i.ws, n, gn, baked, ao) * ao * lerp(0.62, 1, open);
    SurfaceData s = (SurfaceData)0;
    s.albedo = albedo; s.metallic = metal; s.smoothness = smooth; s.normalTS = nt; s.occlusion = occ; s.alpha = b.a;
    s.emission = _EmissionColor.rgb * lerp(1, m.b, _EmissionMask) + glow;
    s.emission += BRLampReflection(i.ws, v, n, smooth, lerp(0.04, albedo, metal)) * occ * ao;
    half4 c = UniversalFragmentPBR(d, s, false, true, false, false, true, false, false);
    float ssao = 1;
#if defined(_SCREEN_SPACE_OCCLUSION) && !defined(BR_DECAL)
    ssao = lerp(1, GetScreenSpaceAmbientOcclusion(d.normalizedScreenSpaceUV).indirectAmbientOcclusion, 0.45);
#endif
    c.rgb += (lampLit * albedo * (1 - metal) * 0.96 + shine * lerp(0.04, albedo, metal)) * lerp(1, occ, 0.6) * ssao;
    // soft shoulder: a torch at arm's length keeps its colour instead of burning out
    float3 body = max(c.rgb - s.emission, 0); float lum = max(body.r, max(body.g, body.b));
    c.rgb = s.emission + body * (lum > 0.7 ? (0.7 + log(1 + (lum - 0.7) * 1.4) / 2.6) / lum : 1);
    c.rgb = BRApplyFog(c.rgb, i.ws) + BRShafts(i.ws, i.cs.xy);
#if defined(BR_DECAL)
    c.a = b.a * i.c.a;
#else
    c.a = 1;
#endif
    return c;
}
