// Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com
//
// MITOMA cell-to-cell connection (multicellular). Replaces Thrive's pale
// capsule look: the joint reads as the cells' own membrane stretched and
// fused, wet, rounded like a tube, with a raw red core. Same uniforms Thrive
// sets (mainTexture = capsule outline, tint = species colour) plus tissue
// detail borrowed from the MITOMA membrane texture.
shader_type spatial;

// With cavity cells the connectors are no longer horizontal and can be seen from the back
render_mode cull_disabled;

uniform sampler2D mainTexture;
uniform sampler2D normalTexture : hint_normal;
uniform vec3 tint = vec3(1.0f);

uniform sampler2D tissueTexture : source_color, filter_linear_mipmap;
uniform sampler2D tissueNormal : hint_normal, filter_linear_mipmap;
uniform vec3 rawColour = vec3(0.36f, 0.05f, 0.07f);

void fragment() {
    // Thrive's capsule: one flat colour, shape held in alpha (>0 = inside).
    float inside = smoothstep(0.0f, 0.08f, texture(mainTexture, UV).a);

    // 0 along the centre line, 1 at the long edges.
    float across = abs(UV.x - 0.5f) * 2.0f;

    // Tissue detail from the middle of the membrane disc, stretched along
    // the joint so it looks pulled taut.
    vec2 tissueUV = vec2(0.35f + UV.x * 0.3f, 0.15f + UV.y * 0.7f);
    vec3 tissue = texture(tissueTexture, tissueUV).rgb;
    // Stretch the grain lengthwise into fibres and push its contrast, so
    // the joint looks pulled tissue rather than smooth rubber.
    float fibre = texture(tissueTexture, vec2(tissueUV.x * 3.0f, tissueUV.y * 0.25f)).r;
    float grain = clamp((dot(tissue, vec3(0.333f)) - 0.25f) * 2.5f, 0.0f, 1.0f);
    grain = mix(grain, fibre * 1.6f, 0.5f);

    float core = 1.0f - smoothstep(0.0f, 0.75f, across);
    vec3 membrane = tissue * tint * (0.6f + 0.5f * grain);
    vec3 raw = rawColour * (0.35f + 1.3f * grain);
    ALBEDO = mix(membrane, raw, core * 0.7f);

    // Solid in the middle, thinning to see-through at the edges like the
    // membranes' own rims.
    ALPHA = inside * mix(0.92f, 0.45f, smoothstep(0.55f, 1.0f, across));

    // Round it like a tube across its width, plus the membrane's bumps.
    vec3 bumps = texture(tissueNormal, tissueUV).rgb * 2.0f - 1.0f;
    vec3 n = normalize(vec3((UV.x - 0.5f) * 2.2f + bumps.x * 0.5f, bumps.y * 0.5f, 1.0f));
    NORMAL_MAP = n * 0.5f + 0.5f;

    // Wet, like the membranes (Membrane.gdshader uses 0.22).
    ROUGHNESS = 0.22f;
    SPECULAR = 0.5f;
}
