#ifndef BACKROOMS_SHADOW_INCLUDED
#define BACKROOMS_SHADOW_INCLUDED
// Per-pixel light, soft area shadows and light shafts for the lamps nearest to the camera (NearLamps.cs).
// Needs URP Lighting.hlsl and BackroomsLight.hlsl first.
#define BR_SLOTS 6
#define BR_CONE 3.732        // tan(half cone) of the shadow lights
TEXTURE2D(_BRVisA); TEXTURE2D(_BRVisB); TEXTURE2D(_BRVisHighA); TEXTURE2D(_BRVisHighB);
float4 _BRSlotPos[BR_SLOTS];   // xyz, w = brightness
float4 _BRSlotInfo[BR_SLOTS];  // x = radius, y = fade, w = mounting height
float4 _BRSlotSize[BR_SLOTS];  // xy = half extents of the lamp
float  _BRSlotLight[BR_SLOTS + 1]; // URP light index, last one = torch
float4 _BRQuality;             // x = shadow taps, y = blocker taps, z = shaft steps
float4 _BRTorchPos, _BRTorchDir, _BRTorchColor; // w: cos outer, cos inner, on

float BRIgn(float2 p) { return frac(52.9829189 * frac(dot(p, float2(0.06711056, 0.00583715)))); }
float2 BRVogel(int i, float n, float a) { float t = i * 2.39996 + a; return sqrt((i + 0.5) / n) * float2(cos(t), sin(t)); }

int BRSlice(int light)
{
#if defined(_ADDITIONAL_LIGHT_SHADOWS)
    return light < 0 ? -1 : (int)_AdditionalShadowParams[light].w;
#else
    return -1;
#endif
}

float BRHardShadow(int slice, float3 p)
{
    float4 c = mul(_AdditionalLightsWorldToShadow[max(slice, 0)], float4(p, 1));
    return SAMPLE_TEXTURE2D_SHADOW(_AdditionalLightsShadowmapTexture, sampler_LinearClampCompare, c.xyz / c.w);
}

// Contact-hardening shadow of a rectangular lamp that looks straight down. 'fallback' = baked wall visibility.
float BRAreaShadow(int light, float3 p, float3 gn, float3 lamp, float2 hs, float angle, float fallback)
{
    int s = BRSlice(light); if (s < 0) return fallback;
    float3 rel = lamp - p; float edge = max(abs(rel.x), abs(rel.z)) / max(rel.y, 0.01) / BR_CONE;
    if (rel.y < 0.12 || edge > 0.97) return fallback;
    float4x4 M = _AdditionalLightsWorldToShadow[max(s, 0)];
    float4 c = mul(M, float4(p + gn * 0.025, 1)), mid = mul(M, float4(lamp - float3(0, 1, 0), 1));
    float2 half_ = length(float2(M[0][0], M[1][0])) * BR_CONE * 0.985, lo = mid.xy / mid.w - half_, hi = mid.xy / mid.w + half_;
    float a = -M[2][1], b = c.z - a * c.w;      // stored depth = a + b / distance
    float2 dim; _AdditionalLightsShadowmapTexture.GetDimensions(dim.x, dim.y);
    // moving a sample across the lamp slides it over the receiving surface along the light ray, also on walls
    float3 ray = normalize(rel); ray /= max(dot(ray, gn), 0.2);
    int nb = (int)_BRQuality.y, nt = (int)_BRQuality.x; float sum = 0, hits = 0;
    for (int i = 0; i < nb; i++)
    {
        float2 o = BRVogel(i, nb, angle) * hs * 0.8; float3 d = float3(o.x, 0, o.y); d -= ray * dot(d, gn);
        float4 q = c + mul(M, float4(d, 0)); float z = LOAD_TEXTURE2D(_AdditionalLightsShadowmapTexture, clamp(q.xy / q.w, lo, hi) * dim).r;
        float w = b / (z - a); if (w < q.w - 0.05) { sum += w; hits++; }
    }
    float sh = 1;
    if (hits > 0)
    {
        float t = saturate((c.w - sum / hits) / c.w); float2 r = max(hs * min(t / max(1 - t, 0.2), 1.4), 0.018); sh = 0;
        for (int k = 0; k < nt; k++)
        {
            float2 o = BRVogel(k, nt, angle) * r; float3 d = float3(o.x, 0, o.y); d -= ray * dot(d, gn);
            float4 q = c + mul(M, float4(d, 0));
            sh += SAMPLE_TEXTURE2D_SHADOW(_AdditionalLightsShadowmapTexture, sampler_LinearClampCompare, float3(clamp(q.xy / q.w, lo, hi), q.z / q.w));
        }
        sh /= nt;
    }
    return lerp(sh, fallback, smoothstep(0.6, 0.97, edge));
}

void BRVis(float2 xz, out float v[BR_SLOTS])
{
    float2 uv = (xz - _BRLightST.xy) * _BRLightST.zw; float4 a = SAMPLE_TEXTURE2D_LOD(_BRVisA, sampler_BRLight, uv, 0), b = SAMPLE_TEXTURE2D_LOD(_BRVisB, sampler_BRLight, uv, 0);
    v[0] = a.x; v[1] = a.y; v[2] = a.z; v[3] = a.w; v[4] = b.x; v[5] = b.y;
}

// The same for points close to the ceiling, outside the cone of the shadow maps: doorways do not let light through up there.
void BRVisHigh(float2 xz, out float v[BR_SLOTS])
{
    float2 uv = (xz - _BRLightST.xy) * _BRLightST.zw; float4 a = SAMPLE_TEXTURE2D_LOD(_BRVisHighA, sampler_BRLight, uv, 0), b = SAMPLE_TEXTURE2D_LOD(_BRVisHighB, sampler_BRLight, uv, 0);
    v[0] = a.x; v[1] = a.y; v[2] = a.z; v[3] = a.w; v[4] = b.x; v[5] = b.y;
}

// 'open' = how much of it gets through, also used to dim the bounced light in shadows.
// Direct light of the near lamps. 'baked' returns what the grid already contains for them. 'spec' is a soft highlight.
float3 BRNearLamps(float3 p, float3 n, float3 gn, float3 v, float smoothness, float2 pixel, out float baked, out float open, out float3 spec)
{
    baked = 0; float e = 0, e0 = 0.05, sp = 0; float vis[BR_SLOTS], high[BR_SLOTS]; float2 q = p.xz + gn.xz * 0.22; BRVis(q, vis); BRVisHigh(q, high); float above = smoothstep(1.7, 2.2, p.y);
    float angle = BRIgn(pixel) * 6.2832, rough = max(1 - smoothness, 0.12), a2 = pow(rough, 4);
    for (int i = 0; i < BR_SLOTS; i++)
    {
        float fade = _BRSlotInfo[i].y; if (fade <= 0) continue;
        float3 lp = _BRSlotPos[i].xyz; float R = _BRSlotInfo[i].x, H2 = _BRSlotInfo[i].w * _BRSlotInfo[i].w; float2 g = lp.xz - q; float g2 = dot(g, g); if (g2 > R * R) continue;
        float fall = 1 - g2 / (R * R); fall *= fall; float k = H2 / (g2 + H2);
        baked += _BRSlotPos[i].w * fade * vis[i] * k * sqrt(k) * fall;
        float3 L = lp - p; float d2 = dot(L, L); L /= sqrt(d2); float nl = saturate(dot(n, L) * 0.9 + 0.1) * saturate(dot(gn, L) * 8); 
        float c = _BRSlotPos[i].w * fade * fall * 1.2 * sqrt(k) * H2 / max(d2, 0.7) * saturate(L.y * 1.15 + 0.02);
        if (c * nl < 0.004) continue;
        e0 += c * nl; c *= BRAreaShadow((int)_BRSlotLight[i], p, gn, lp, _BRSlotSize[i].xy * 0.6, angle, lerp(vis[i], high[i], above));
        e += c * nl; float nh = saturate(dot(n, normalize(L + v))); float dn = nh * nh * (a2 - 1) + 1; sp += c * nl * min(a2 / (3.14 * dn * dn), 8);
    }
    open = saturate((e + 0.05) / e0);
    float3 col = _BRLampColor.rgb * _BRMisc.x; spec = col * sp * 0.25; return col * e;
}

// Light shafts: a short march through the haze between camera and surface.
float3 BRShafts(float3 p, float2 pixel)
{
    int N = (int)_BRQuality.z; if (N <= 0) return 0;
    float3 cam = GetCameraPositionWS(), ray = p - cam; float len = length(ray); ray /= len; len = min(len, 15);
    float dt = len / N, t = dt * BRIgn(pixel + 17.3), lamp = 0, torch = 0; int ts = BRSlice((int)_BRSlotLight[BR_SLOTS]);
    int slice[BR_SLOTS]; for (int s = 0; s < BR_SLOTS; s++) slice[s] = _BRSlotInfo[s].y > 0 ? BRSlice((int)_BRSlotLight[s]) : -1;
    for (int k = 0; k < N; k++, t += dt)
    {
        float3 x = cam + ray * t; float dust = 0.7 + 0.6 * BRNoise(x.xz * 1.3 + x.y * 0.9 + _BRMisc.z * 0.12);
        for (int i = 0; i < BR_SLOTS; i++)
        {
            if (slice[i] < 0) continue; float3 L = _BRSlotPos[i].xyz - x; float d2 = dot(L, L), R = _BRSlotInfo[i].x; if (L.y < 0.12 || d2 > R * R || max(abs(L.x), abs(L.z)) > L.y * BR_CONE * 0.96) continue;
            float f = 1 - d2 / (R * R), c = _BRSlotPos[i].w * _BRSlotInfo[i].y * f * f * L.y / sqrt(d2) / (d2 + 0.5);
            lamp += c * dust * BRHardShadow(slice[i], x);
        }
        if (_BRTorchColor.w > 0)
        {
            float3 L = x - _BRTorchPos.xyz; float d2 = dot(L, L), cs = dot(L / sqrt(d2), _BRTorchDir.xyz), c = smoothstep(_BRTorchPos.w, lerp(_BRTorchPos.w, 1, 0.75), cs);
            if (c > 0) torch += c * c * dust / (d2 + 1.2) * (ts >= 0 ? BRHardShadow(ts, x) : 1);
        }
    }
    float haze = 0.35 + _BRFog.a * 28;
    return (_BRLampColor.rgb * _BRMisc.x * lamp * 0.028 + _BRTorchColor.rgb * torch * 0.00042) * haze * dt;
}
#endif
