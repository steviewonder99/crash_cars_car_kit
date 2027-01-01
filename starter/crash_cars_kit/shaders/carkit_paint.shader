// Part of the Crash Cars car kit. This only holds the pictures and numbers of a material and shows a simple preview in the editor.
// In the game Crash Cars replaces it with its own paint material, which does the dents, dirt and rain. Don't change or rename anything in here.

// HEADER: Description = "Crash Cars kit: paint";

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

Texture2D g_tColor < Channel( RGB, Box( TextureColor ), Srgb ); Channel( A, Box( TextureAmbientOcclusion ), Linear ); OutputFormat( BC7 ); SrgbRead( true ); >;
Texture2D g_tNormal < Channel( RGB, Box( TextureNormal ), Linear ); OutputFormat( BC7 ); SrgbRead( false ); >;

TextureAttribute( RepresentativeTexture, g_tColor );

float3 g_vColorTint < UiType( Color ); Default3( 1.0, 1.0, 1.0 ); UiGroup( "Paint,10/40" ); >;
float g_flModelTintAmount < Default( 1.0 ); Range( 0.0, 1.0 ); UiGroup( "Paint,10/50" ); >;
float g_flTintFromU < Default( 0.0 ); Range( 0.0, 1.0 ); UiGroup( "Paint,10/55" ); >;
float g_flSecondPaint < Default( 0.0 ); Range( 0.0, 1.0 ); UiGroup( "Paint,10/57" ); >;
float g_flMetalness < Default( 0.2 ); Range( 0.0, 1.0 ); UiGroup( "Paint,10/60" ); >;
float g_flRoughness < Default( 0.45 ); Range( 0.0, 1.0 ); UiGroup( "Paint,10/70" ); >;
float g_flTakesFinish < Default( 0.0 ); Range( 0.0, 1.0 ); UiGroup( "Paint,10/80" ); >;
float g_flPaintMaskBase < Default( 0.0 ); Range( 0.0, 1.0 ); UiGroup( "Paint,10/85" ); >;
float g_flStripeBase < Default( 0.08 ); Range( 0.001, 1.0 ); UiGroup( "Paint,10/86" ); >;
float g_flMaskTrimRoughness < Default( 0.5 ); Range( 0.0, 1.0 ); UiGroup( "Paint,10/87" ); >;
float g_flCrumpleTiling < Default( 1.0 ); Range( 0.1, 16.0 ); UiGroup( "Damage,20/30" ); >;
float g_flCrumpleStrength < Default( 1.0 ); Range( 0.0, 2.0 ); UiGroup( "Damage,20/40" ); >;
float g_flDamageBoxSize < Default( 0.0 ); Range( 0.0, 200.0 ); UiGroup( "Damage,20/70" ); >;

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
	m.AmbientOcclusion = g_tColor.Sample( g_sKit, uv ).a;
	m.Metalness = g_flMetalness;
	m.Roughness = g_flRoughness;
	m.Opacity = 1.0;
	return ShadingModelStandard::Shade( m );
}

#endif // PS
