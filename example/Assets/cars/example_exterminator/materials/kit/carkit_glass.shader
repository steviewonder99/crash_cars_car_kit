// Part of the Crash Cars car kit. This only holds the pictures and numbers of a material and shows a simple preview in the editor.
// In the game Crash Cars replaces it with its own glass material, which does the cracks, reflections and rain. Don't change or rename anything in here.

// HEADER: Description = "Crash Cars kit: glass";

#include "sbox/pass.slangh"

Mode( Forward );
Mode( Depth, S_MODE_DEPTH );
#include "common/features.hlsl"

#define BLEND_MODE_ALREADY_SET 1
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
RenderState( BlendEnable, true );
RenderState( SrcBlend, SRC_ALPHA );
RenderState( DstBlend, INV_SRC_ALPHA );
#define S_TRANSLUCENT 1

#include "common/utils/Material.CommonInputs.hlsl"
#include "common/pixel.hlsl"

RenderState( CullMode, F_RENDER_BACKFACES ? NONE : DEFAULT );

float g_flBlurAmount < Default( 0.0 ); Range( 0.0, 1.0 ); UiGroup( "Glass,10/10" ); >;
float g_flRefractionStrength < Default( 1.005 ); Range( 1.0, 1.1 ); UiGroup( "Glass,10/20" ); >;
float AlbedoAbsorption < Default( 0.0 ); Range( 0.0, 1.0 ); UiGroup( "Glass,10/30" ); >;

[shader( "pixel" )] float4 MainPs( PixelInput i ) : SV_Target0
{
#if ( S_MODE_DEPTH )
	discard;
	return 1;
#endif
	Material m = Material::From( i );
	m.Albedo = g_tColor.Sample( TextureFiltering, i.vTextureCoords.xy ).rgb * g_flTintColor;
	m.Opacity = 0.35;
	return ShadingModelStandard::Shade( m );
}

#endif // PS
