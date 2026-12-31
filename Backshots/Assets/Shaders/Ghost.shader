Shader "Backrooms/Ghost"
{
    // Small apparition floating in front of the camera: glowing rim, fades out towards the feet, never hidden by walls.
    Properties { [HDR] _Tint("Tint", Color) = (0.6,0.85,1,1) _Fade("Fade", Range(0,1)) = 1 _Low("Feet height", Float) = 0 _High("Head height", Float) = 1 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+200" }
        HLSLINCLUDE
        #pragma target 4.5
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
        half4 _Tint; float _Fade, _Low, _High;
        CBUFFER_END
        struct A { float4 p : POSITION; float3 n : NORMAL; };
        struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; };
        V vert(A i)
        {
            V o; o.ws = TransformObjectToWorld(i.p.xyz); float h = saturate((o.ws.y - _Low) / max(.001, _High - _Low));
            o.ws.xz += sin(_Time.y * 3.1 + h * 9) * (1 - h) * (_High - _Low) * .05; o.n = TransformObjectToWorldNormal(i.n); o.cs = TransformWorldToHClip(o.ws); return o;
        }
        half4 frag(V i) : SV_Target
        {
            float h = saturate((i.ws.y - _Low) / max(.001, _High - _Low)), rim = 1 - saturate(dot(normalize(i.n), GetWorldSpaceNormalizeViewDir(i.ws)));
            float a = smoothstep(.12, .62, h) * _Fade; return half4(_Tint.rgb * (.22 + 1.5 * rim * rim) , saturate(.3 + rim * .7) * a);
        }
        ENDHLSL
        Pass
        {
            Name "Glow" Tags { "LightMode"="UniversalForward" }
            Blend SrcAlpha One, Zero One ZWrite Off ZTest Always Cull Back
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            ENDHLSL
        }
    }
}
