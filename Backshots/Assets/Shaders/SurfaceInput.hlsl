#ifndef BR_SURFACE_INPUT
#define BR_SURFACE_INPUT
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
TEXTURE2D(_BumpMap); SAMPLER(sampler_BumpMap);
TEXTURE2D(_MaskMap); SAMPLER(sampler_MaskMap);
TEXTURE2D(_PuddleMap); SAMPLER(sampler_PuddleMap);
CBUFFER_START(UnityPerMaterial)
float4 _BaseMap_ST;
half4 _BaseColor;
half4 _EmissionColor;
half _BumpScale, _Smoothness, _Metallic, _Occlusion, _Wet, _EmissionMask, _Glitch, _Cutoff, _Parallax;
CBUFFER_END
#endif
