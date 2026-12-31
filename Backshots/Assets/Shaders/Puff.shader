Shader "Backrooms/Puff"
{
    Properties { _Tint("Tint", Color) = (1,1,1,1) _Glow("Self light", Float) = 0 _Soft("Soft depth", Float) = 0.4 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha, Zero One
            ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _CLUSTER_LIGHT_LOOP
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "BackroomsLight.hlsl"
            CBUFFER_START(UnityPerMaterial)
            half4 _Tint; float _Glow, _Soft;
            CBUFFER_END
            struct A { float4 p : POSITION; float2 uv : TEXCOORD0; half4 c : COLOR; };
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float2 uv : TEXCOORD1; half4 c : COLOR; };
            V vert(A i) { V o; o.ws = TransformObjectToWorld(i.p.xyz); o.cs = TransformWorldToHClip(o.ws); o.uv = i.uv; o.c = i.c * _Tint; return o; }
            half4 frag(V i) : SV_Target
            {
                float2 q = i.uv * 2 - 1; float r = dot(q, q);
                float n = BRNoise(i.uv * 3 + i.c.rg * 9 + _BRMisc.z * 0.3) * 0.6 + BRNoise(i.uv * 7 - _BRMisc.z * 0.2) * 0.4;
                float a = saturate(1 - r) * saturate(0.35 + n * 0.9);
                float2 suv = GetNormalizedScreenSpaceUV(i.cs);
                float scene = LinearEyeDepth(SampleSceneDepth(suv), _ZBufferParams);
                a *= saturate((scene - i.cs.w) / _Soft) * saturate((i.cs.w - 0.15) * 2);
                float ao; float3 lit = BRIrradiance(i.ws, float3(0, 1, 0), 0, ao);
            #if defined(_ADDITIONAL_LIGHTS)
                InputData inputData = (InputData)0; inputData.positionWS = i.ws; inputData.normalizedScreenSpaceUV = suv;
                uint pixelLightCount = GetAdditionalLightsCount();
                LIGHT_LOOP_BEGIN(pixelLightCount)
                    Light l = GetAdditionalLight(lightIndex, i.ws);
                    lit += l.color * min(l.distanceAttenuation, 1.5) * 0.3;
                LIGHT_LOOP_END
            #endif
                float3 c = i.c.rgb * (lit + _Glow);
                return half4(BRApplyFog(c, i.ws), a * i.c.a);
            }
            ENDHLSL
        }
    }
}
