Shader "Backrooms/Decal"
{
    Properties
    {
        _BaseMap("Albedo", 2D) = "white" {}
        [Normal] _BumpMap("Normal", 2D) = "bump" {}
        _MaskMap("Metal AO Height Smooth", 2D) = "white" {}
        _PuddleMap("Puddles", 2D) = "black" {}
        _BaseColor("Colour", Color) = (1,1,1,1)
        [HDR] _EmissionColor("Emission", Color) = (0,0,0,1)
        _BumpScale("Normal scale", Float) = 1
        _Smoothness("Smoothness", Float) = 1
        _Metallic("Metallic", Float) = 1
        _Occlusion("Occlusion", Float) = 1
        _Wet("Wetness", Float) = 0
        _EmissionMask("Emission from mask B", Float) = 0
        _Glitch("Glitch", Float) = 1
        _Cutoff("Cutoff", Float) = 0.5
        _Parallax("Relief depth in UV", Float) = 0
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-100" }
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha, Zero One
            ZWrite Off Offset -1, -1
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex vert
            #pragma fragment frag
            #define BR_DECAL 1
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile_fragment _ _LIGHT_COOKIES
            #pragma multi_compile_fragment _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_instancing
            #include "SurfaceForward.hlsl"
            ENDHLSL
        }
    }
}
