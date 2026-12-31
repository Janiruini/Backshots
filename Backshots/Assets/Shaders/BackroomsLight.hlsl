#ifndef BACKROOMS_LIGHT_INCLUDED
#define BACKROOMS_LIGHT_INCLUDED
// Level light grid baked on the CPU by LightGrid.cs.
// R = direct lamp light, G = bounced light, B = distance to the nearest wall (0..1 = 0..1.5 m), A = emergency light.
TEXTURE2D(_BRLight);   SAMPLER(sampler_BRLight);
TEXTURE2D(_BRLampMap); SAMPLER(sampler_BRLampMap);
float4 _BRLightST;     // xy = world origin, zw = 1 / world size
float4 _BRLampColor;   // rgb = colour * intensity
float4 _BRBounceColor;
float4 _BREmergColor;
float4 _BRAmbient;
float4 _BRFog;         // rgb = tint, a = density
float4 _BRFogLow;      // x = extra density at floor, y = falloff height
float4 _BRMisc;        // x = lamp power, y = ceiling height, z = custom time, w = enabled
float  _BRFlick[16];

// More contrast between lit pools and the gaps than the raw map (which the AI also reads) has.
float BRPool(float x) { return x * x / (x * x + 0.8) * 1.25; }
// Bounced light: rooms without a lamp fall off into real darkness, with a long soft tail towards the lit ones.
float BRGlow(float x) { return x * x * x / (x * x * x + 0.35 * x + 0.62) * 1.5; }
float4 BRMap(float2 xz) { return SAMPLE_TEXTURE2D_LOD(_BRLight, sampler_BRLight, (xz - _BRLightST.xy) * _BRLightST.zw, 0); }

// bakedNear = share of the direct light that is shaded per pixel instead (BackroomsShadow.hlsl)
float3 BRIrradianceEx(float3 p, float3 n, float3 geoN, float bakedNear, out float ao)
{
    float4 m = BRMap(p.xz + geoN.xz * 0.22);
    float H = max(_BRMisc.y, 1);
    float up = saturate(n.y), down = saturate(-n.y), side = 1 - abs(n.y);
    float h01 = saturate(p.y / H);
    float direct = up + side * (0.52 + 0.24 * (1 - h01));
    float wallFlat = saturate(abs(geoN.y));
    float aoHoriz = lerp(0.45, 1, smoothstep(0, 0.42, m.b));
    float aoVert = lerp(0.6, 1, smoothstep(0, 0.45, p.y)) * lerp(0.68, 1, smoothstep(0, 0.55, H - p.y));
    ao = lerp(lerp(1, aoVert, 0.85), aoHoriz, wallFlat);
    // bounced light comes from the brighter side of the room, so relief stays visible away from the lamps
    float2 grad = float2(BRMap(p.xz + float2(0.9, 0)).g, BRMap(p.xz + float2(0, 0.9)).g) - BRMap(p.xz).g;
    float dir = 1 + clamp(dot(n.xz - geoN.xz * 0.5, grad / (m.g + 0.03)) * 2.5, -0.35, 0.35);
    float3 e = _BRLampColor.rgb * (BRPool(max(m.r - bakedNear, 0)) * direct + m.r * down * 0.08) + _BRBounceColor.rgb * BRGlow(m.g) * (0.85 + 0.15 * n.y) * dir;
    e *= _BRMisc.x;
    e += _BREmergColor.rgb * m.a * (0.6 + 0.4 * n.y);
    return e + _BRAmbient.rgb;
}

float3 BRIrradiance(float3 p, float3 n, float3 geoN, out float ao) { return BRIrradianceEx(p, n, geoN, 0, ao); }

// Analytic reflection of the ceiling lamps: intersect the reflected ray with the ceiling plane.
float3 BRLampReflection(float3 p, float3 v, float3 n, float smoothness, float3 f0)
{
    float3 r = reflect(-v, n);
    float H = max(_BRMisc.y, 1);
    float fres = pow(1 - saturate(dot(n, v)), 5);
    float3 F = f0 + (max(smoothness.xxx, f0) - f0) * fres;
    float4 m = BRMap(p.xz + n.xz * 0.22);
    float3 env = _BRBounceColor.rgb * m.g * 0.35 * _BRMisc.x + _BREmergColor.rgb * m.a * 0.15;
    if (r.y > 0.03 && p.y < H)
    {
        float t = (H - p.y) / r.y;
        float2 hit = p.xz + r.xz * t;
        float lod = (1 - smoothness) * 6 + saturate(t / 40) * 2;
        float lamp = SAMPLE_TEXTURE2D_LOD(_BRLampMap, sampler_BRLampMap, (hit - _BRLightST.xy) * _BRLightST.zw, lod).r;
        env += _BRLampColor.rgb * lamp * 3.2 * _BRMisc.x * exp(-t * 0.05);
    }
    return env * F * smoothstep(0.1, 0.6, smoothness);
}

float3 BRApplyFog(float3 c, float3 p)
{
    float3 cam = GetCameraPositionWS();
    float d = distance(cam, p);
    float od = _BRFog.a * d;
    if (_BRFogLow.x > 0)
    {
        float h = _BRFogLow.y, a = exp(-max(cam.y, 0) / h), b = exp(-max(p.y, 0) / h);
        float dy = (p.y - cam.y) / h;
        od += _BRFogLow.x * d * (abs(dy) > 0.01 ? (a - b) / dy : a);
    }
    float f = 1 - exp(-od);
    float g = (BRMap(p.xz).g + BRMap(lerp(cam.xz, p.xz, 0.5)).g + BRMap(cam.xz).g) * 0.3333;
    float3 fog = _BRFog.rgb * (_BRBounceColor.rgb * g * _BRMisc.x + _BRAmbient.rgb * 1.3 + _BREmergColor.rgb * BRMap(p.xz).a * 0.3);
    return lerp(c, fog, f);
}

float BRHash(float2 p) { p = frac(p * float2(123.34, 456.21)); p += dot(p, p + 45.32); return frac(p.x * p.y); }
float BRNoise(float2 p)
{
    float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f);
    return lerp(lerp(BRHash(i), BRHash(i + float2(1, 0)), f.x), lerp(BRHash(i + float2(0, 1)), BRHash(i + 1), f.x), f.y);
}
#endif
