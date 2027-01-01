// Part of the Crash Cars car kit. This only holds the pictures and numbers of a material and shows a simple preview in the editor.
// In the game Crash Cars replaces it with its own wheel material, which does the dents, dirt and rain. Don't change or rename anything in here.

// HEADER: Description = "Crash Cars kit: wheel";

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

CreateInputTexture2D( TextureColor, Srgb, 8, "", "_color", "Wheel,10/10", Default3( 1.0, 1.0, 1.0 ) );
CreateInputTexture2D( TextureNormal, Linear, 8, "NormalizeNormals", "_normal", "Wheel,10/20", Default3( 0.5, 0.5, 1.0 ) );
CreateInputTexture2D( TextureAmbientOcclusion, Linear, 8, "", "_ao", "Wheel,10/30", Default( 1.0 ) );
CreateInputTexture2D( TextureRoughness, Linear, 8, "", "_rough", "Wheel,20/10", Default( 0.5 ) );

Texture2D g_tColor < Channel( RGB, Box( TextureColor ), Srgb ); OutputFormat( BC7 ); SrgbRead( true ); >;
Texture2D g_tOcclusion < Channel( R, Box( TextureAmbientOcclusion ), Linear ); OutputFormat( BC7 ); SrgbRead( false ); >;
Texture2D g_tNormal < Channel( RGB, Box( TextureNormal ), Linear ); OutputFormat( BC7 ); SrgbRead( false ); >;
Texture2D g_tRough < Channel( R, Box( TextureRoughness ), Linear ); OutputFormat( BC7 ); SrgbRead( false ); >;

TextureAttribute( RepresentativeTexture, g_tColor );

float3 g_vColorTint < UiType( Color ); Default3( 1.0, 1.0, 1.0 ); UiGroup( "Wheel,10/40" ); >;
float g_flModelTintAmount < Default( 1.0 ); Range( 0.0, 1.0 ); UiGroup( "Wheel,10/50" ); >;
float g_flMetalness < Default( 0.2 ); Range( 0.0, 1.0 ); UiGroup( "Wheel,10/60" ); >;
float g_flRoughnessScaleFactor < Default( 1.0 ); Range( 0.0, 2.0 ); UiGroup( "Wheel,10/70" ); >;
float g_flRimBase < Default( 1.0 ); Range( 0.001, 1.0 ); UiGroup( "Paint,30/10" ); >;
float4 g_vRimAreaA < Default4( 0.0, 0.0, 0.0, 0.0 ); UiGroup( "Paint,30/20" ); >;
float4 g_vRimAreaB < Default4( 0.0, 0.0, 0.0, 0.0 ); UiGroup( "Paint,30/30" ); >;
float4 g_vRimAreaC < Default4( 0.0, 0.0, 0.0, 0.0 ); UiGroup( "Paint,30/35" ); >;
float g_flRimRound < Default( 0.0 ); Range( 0.0, 1.0 ); UiGroup( "Paint,30/40" ); >;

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
	m.Metalness = g_flMetalness;
	m.Roughness = pow( g_tRough.Sample( g_sKit, uv ).r, g_flRoughnessScaleFactor );
	m.Opacity = 1.0;
	return ShadingModelStandard::Shade( m );
}

#endif // PS
