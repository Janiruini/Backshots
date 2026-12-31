Shader "Hidden/Backrooms/VHS"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" }
        ZWrite Off ZTest Always Cull Off Blend Off
        Pass
        {
            Name "VHS"
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
            float4 _VHS;   // x = strength, y = insanity, z = damage flash, w = glitch burst
            float4 _VHS2;  // x = time, y = fade to black, z = low health, w = underlying brightness
            float H(float2 p) { p = frac(p * float2(123.34, 456.21)); p += dot(p, p + 45.32); return frac(p.x * p.y); }
            float N(float2 p) { float2 i = floor(p), f = frac(p); f = f*f*(3-2*f); return lerp(lerp(H(i), H(i+float2(1,0)), f.x), lerp(H(i+float2(0,1)), H(i+1), f.x), f.y); }
            float3 S(float2 u) { return SAMPLE_TEXTURE2D_X_LOD(_BlitTexture, sampler_LinearClamp, saturate(u), 0).rgb; }
            float4 frag(Varyings i) : SV_Target
            {
                float2 uv = i.texcoord; float T = _VHS2.x, k = _VHS.x, ins = _VHS.y, g = _VHS.w;
                float2 q = uv - 0.5; float r2 = dot(q, q);
                uv = 0.5 + q * (1 + r2 * 0.06 * k - 0.015 * k);
                uv += ins * 0.012 * float2(sin(uv.y * 7 + T * 1.3), cos(uv.x * 6 + T * 1.1));
                uv += ins * ins * q * 0.05 * sin(T * 2.1);
                float ln = floor(uv.y * 270);
                uv.x += (H(float2(ln, floor(T * 24))) - 0.5) * 0.0011 * k;
                float roll = frac(uv.y * 0.8 + T * 0.09);
                float bar = smoothstep(0.985, 1, roll);
                uv.x += bar * (H(float2(ln, floor(T * 30))) - 0.5) * 0.012 * k;
                float gb = step(1 - g * 0.6, H(float2(floor(uv.y * 22), floor(T * 18))));
                uv.x += gb * (H(float2(floor(T * 25), floor(uv.y * 22))) - 0.5) * 0.16 * g;
                float ca = (0.0009 + r2 * 0.0035) * k + g * 0.008 + ins * 0.004;
                float3 c = float3(S(uv + float2(ca, 0)).r, S(uv).g, S(uv - float2(ca, 0)).b);
                // chroma bleed: soft colour, sharp luma
                float3 bl = (S(uv + float2(0.0022, 0)) + S(uv - float2(0.0022, 0)) + S(uv + float2(0.0044, 0)) + S(uv - float2(0.0044, 0))) * 0.25;
                float l = dot(c, float3(0.299, 0.587, 0.114)), lb = dot(bl, float3(0.299, 0.587, 0.114));
                c = lerp(c, l + (bl - lb), 0.55 * k);
                float lum = saturate(l);
                float gr = H(uv * float2(911, 613) + frac(T * 7.13)) - 0.5;
                c = sqrt(max(c, 0)); c += gr * (0.05 + 0.025 * (1 - lum)) * k + bar * 0.03 * k; c = max(c, 0); c *= c;
                c *= 1 - 0.035 * k * (0.5 + 0.5 * sin(uv.y * _ScreenParams.y * 1.5708));
                c = lerp(c, c * float3(1.03, 1.0, 0.93) + float3(0.004, 0.004, 0.007) * k, k);
                c = lerp(c, l * float3(0.85, 0.95, 1.0), ins * 0.45);
                c *= 1 - r2 * (0.5 * k + ins * 1.4);
                float veins = smoothstep(0.2, 0.62, r2 + N(uv * 9 + T * 0.2) * 0.16);
                c = lerp(c, float3(0.33, 0.01, 0.0) * (0.5 + l), saturate(veins * (_VHS.z * 1.2 + _VHS2.z * (0.6 + 0.25 * sin(T * 5)))));
                c *= 1 - _VHS2.y;
                return float4(max(c, 0), 1);
            }
            ENDHLSL
        }
    }
}
