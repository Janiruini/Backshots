Shader "Backrooms/Lamp"
{
    // Vertex colour: r = powered by the level grid (1) or emergency (0), g = flicker channel / 15, b = brightness.
    Properties
    {
        [HDR] _Color("Colour", Color) = (1,1,1,1)
        _OffColor("Off colour", Color) = (0.2,0.2,0.18,1)
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "BackroomsLight.hlsl"
            CBUFFER_START(UnityPerMaterial)
            half4 _Color, _OffColor;
            CBUFFER_END
            struct A { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; half4 c : COLOR; };
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float2 uv : TEXCOORD1; float3 n : TEXCOORD2; half4 c : COLOR; };
            V vert(A i) { V o; o.ws = TransformObjectToWorld(i.p.xyz); o.cs = TransformWorldToHClip(o.ws); o.uv = i.uv; o.n = TransformObjectToWorldNormal(i.n); o.c = i.c; return o; }
            half4 frag(V i) : SV_Target
            {
                float on = i.c.b * lerp(1, _BRMisc.x, i.c.r) * _BRFlick[(int)round(i.c.g * 15)];
                float2 e = abs(i.uv - 0.5) * 2;
                float tube = 0.72 + 0.28 * exp(-pow((abs(i.uv.x - 0.5) - 0.22) * 7, 2));
                float edge = 1 - 0.35 * smoothstep(0.75, 1, max(e.x, e.y));
                float prism = 0.93 + 0.07 * sin(i.uv.x * 190) * sin(i.uv.y * 380);
                float3 v = GetWorldSpaceNormalizeViewDir(i.ws);
                float graz = lerp(0.62, 1, saturate(abs(dot(normalize(i.n), v)) * 1.5));
                float ao; float3 lit = BRIrradiance(i.ws, float3(0,-1,0), float3(0,-1,0), ao);
                float3 c = _OffColor.rgb * lit + _Color.rgb * on * tube * edge * prism * graz;
                return half4(BRApplyFog(c, i.ws), 1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "DepthNormals" Tags { "LightMode"="DepthNormals" }
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            struct V { float4 cs : SV_POSITION; float3 n : TEXCOORD0; };
            V vert(float4 p : POSITION, float3 n : NORMAL) { V o; o.cs = TransformObjectToHClip(p.xyz); o.n = TransformObjectToWorldNormal(n); return o; }
            half4 frag(V i) : SV_Target { return half4(normalize(i.n), 0); }
            ENDHLSL
        }
    }
}
