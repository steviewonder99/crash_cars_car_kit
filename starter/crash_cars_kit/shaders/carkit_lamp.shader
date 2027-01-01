// Part of the Crash Cars car kit. This only holds the pictures and numbers of a material and shows a simple preview in the editor.
// In the game Crash Cars replaces it with its own lamp material, which does the dents, dirt and rain. Don't change or rename anything in here.

// HEADER: Description = "Crash Cars kit: lamp";

#include "sbox/pass.slangh"

Mode( Forward );
Mode( Depth, S_MODE_DEPTH );
#include "common/features.hlsl"

#include "common/shared.hlsl"

struct VertexInput
{
	#include "common/vertexinput.hlsl"
};

struct PixelInput
{
	#include "common/pixelinput.hlsl"
};

StaticCombo( S_MODE_DEPTH, 0..1, Sys( ALL ) );

#if ( PROGRAM == VFX_PROGRAM_VS )
#include "common/vertex.hlsl"

[shader( "vertex" )] PixelInput MainVs( VertexInput i )
{
	return FinalizeVertex( ProcessVertex( i ) );
}

#endif // VS

#if ( PROGRAM == VFX_PROGRAM_PS )
#include "common/pixel.hlsl"
#include "common/utils/normal.hlsl"

RenderState( CullMode, F_RENDER_BACKFACES ? NONE : DEFAULT );

CreateInputTexture2D( TextureColor, Srgb, 8, "", "_color", "Paint,10/10", Default3( 1.0, 1.0, 1.0 ) );
CreateInputTexture2D( TextureNormal, Linear, 8, "NormalizeNormals", "_normal", "Paint,10/20", Default3( 0.5, 0.5, 1.0 ) );
CreateInputTexture2D( TextureAmbientOcclusion, Linear, 8, "", "_ao", "Paint,10/30", Default( 1.0 ) );
CreateInputTexture2D( TextureRoughness, Linear, 8, "", "_rough", "Trim,20/10", Default( 0.5 ) );
CreateInputTexture2D( TextureMetalness, Linear, 8, "", "_ao", "Trim,20/20", Default( 1.0 ) );
CreateInputTexture2D( TextureGlowMask, Linear, 8, "", "_mask", "Glow,30/60", Default3( 0.0, 0.0, 0.0 ) );
CreateInputTexture2D( TextureGlowMarkers, Linear, 8, "", "_mask", "Glow,30/61", Default( 0.0 ) );

Texture2D g_tColor < Channel( RGB, Box( TextureColor ), Srgb ); OutputFormat( BC7 ); SrgbRead( true ); >;
Texture2D g_tOcclusion < Channel( R, Box( TextureAmbientOcclusion ), Linear ); OutputFormat( BC7 ); SrgbRead( false ); >;
Texture2D g_tNormal < Channel( RGB, Box( TextureNormal ), Linear ); OutputFormat( BC7 ); SrgbRead( false ); >;
Texture2D g_tRough < Channel( R, Box( TextureRoughness ), Linear ); OutputFormat( BC7 ); SrgbRead( false ); >;
Texture2D g_tMetal < Channel( R, Box( TextureMetalness ), Linear ); OutputFormat( BC7 ); SrgbRead( false ); >;
Texture2D g_tGlowMask < Channel( RGB, Box( TextureGlowMask ), Linear ); Channel( A, Box( TextureGlowMarkers ), Linear ); OutputFormat( BC7 ); SrgbRead( false ); >;

TextureAttribute( RepresentativeTexture, g_tColor );

float3 g_vColorTint < UiType( Color ); Default3( 1.0, 1.0, 1.0 ); UiGroup( "Paint,10/40" ); >;
float g_flModelTintAmount < Default( 1.0 ); Range( 0.0, 1.0 ); UiGroup( "Paint,10/50" ); >;
float g_flMetalness < Default( 0.2 ); Range( 0.0, 1.0 ); UiGroup( "Paint,10/60" ); >;
float g_flRoughnessScaleFactor < Default( 1.0 ); Range( 0.0, 2.0 ); UiGroup( "Paint,10/70" ); >;
float3 g_vGlowColor < UiType( Color ); Default3( 1.0, 1.0, 1.0 ); UiGroup( "Glow,30/10" ); >;
float g_flGlowRun < Default( 0.0 ); Range( 0.0, 30.0 ); UiGroup( "Glow,30/20" ); >;
float g_flGlowHead < Default( 0.0 ); Range( 0.0, 30.0 ); UiGroup( "Glow,30/30" ); >;
float g_flGlowBrake < Default( 0.0 ); Range( 0.0, 30.0 ); UiGroup( "Glow,30/40" ); >;
float g_flGlowReverse < Default( 0.0 ); Range( 0.0, 30.0 ); UiGroup( "Glow,30/50" ); >;
float g_flGlowMasked < Default( 0.0 ); Range( 0.0, 1.0 ); UiGroup( "Glow,30/70" ); >;
float3 g_vGlowHeadColor < UiType( Color ); Default3( 1.0, 1.0, 1.0 ); UiGroup( "Glow,30/80" ); >;
float3 g_vGlowReverseColor < UiType( Color ); Default3( 1.0, 1.0, 0.97 ); UiGroup( "Glow,30/90" ); >;
float g_flGlowMarkerRun < Default( 0.0 ); Range( 0.0, 30.0 ); UiGroup( "Glow,30/100" ); >;
float g_flGlowMarkerHead < Default( 0.0 ); Range( 0.0, 30.0 ); UiGroup( "Glow,30/110" ); >;
float g_flGlowPattern < Default( 0.0 ); Range( 0.0, 1.0 ); UiGroup( "Glow,30/120" ); >;
float g_flGlowBaked < Default( 0.0 ); Range( 0.0, 1.0 ); UiGroup( "Glow,30/130" ); >;

SamplerState g_sKit < Filter( ANISOTROPIC ); MaxAniso( 8 ); >;

[shader( "pixel" )] float4 MainPs( PixelInput i ) : SV_Target0
{
#if ( S_MODE_DEPTH )
	return 1;
#endif
	Material m = Material::Init( i );
	float2 uv = i.vTextureCoords.xy;
	m.Normal = TransformNormal( DecodeNormal( g_tNormal.Sample( g_sKit, uv ).xyz ), i.vNormalWs, i.vTangentUWs, i.vTangentVWs );
	m.Albedo = g_tColor.Sample( g_sKit, uv ).rgb * lerp( float3( 1.0, 1.0, 1.0 ), i.vVertexColor.rgb, g_flModelTintAmount ) * SrgbGammaToLinear( g_vColorTint );
	m.AmbientOcclusion = g_tOcclusion.Sample( g_sKit, uv ).r;
	// Shown a little, so the glow picture is kept with the material
	m.Emission = g_tGlowMask.Sample( g_sKit, uv ).rgb * 0.02;
	m.Metalness = g_flMetalness * g_tMetal.Sample( g_sKit, uv ).r;
	m.Roughness = pow( g_tRough.Sample( g_sKit, uv ).r, g_flRoughnessScaleFactor );
	m.Opacity = 1.0;
	return ShadingModelStandard::Shade( m );
}

#endif // PS
