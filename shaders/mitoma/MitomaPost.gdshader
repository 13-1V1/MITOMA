// Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com
//
// MITOMA full-screen look for the microbe stage: color grade, vignette,
// drifting caustic light and film grain, in one pass. Drawn under the HUD.
// Values are set by src/mitoma/MitomaPostFX.cs (per biome + player toggles).
shader_type canvas_item;

uniform sampler2D screenTexture : hint_screen_texture, filter_linear_mipmap;

// Grade
uniform bool gradeEnabled = true;
uniform vec3 tint = vec3(0.85, 1.0, 0.95);
uniform vec3 shadowTint = vec3(0.015, 0.035, 0.03);
uniform float exposure : hint_range(0.2, 2.0) = 0.85;
uniform float saturation : hint_range(0.0, 1.5) = 0.72;
uniform float contrast : hint_range(0.5, 2.0) = 1.15;

// Lens / film
uniform float vignette : hint_range(0.0, 1.0) = 0.45;
uniform float grain : hint_range(0.0, 0.3) = 0.045;
uniform float caustics : hint_range(0.0, 0.3) = 0.05;
uniform float causticScale = 6.0;

float hash(vec2 p)
{
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

// Cheap caustic pattern: folded sine waves, sharpened into bright filaments.
float causticPattern(vec2 uv, float t)
{
    vec2 p = uv * causticScale;
    float c = 0.0;
    for (int i = 0; i < 3; i++)
    {
        float fi = float(i);
        p += vec2(sin(p.y * 1.3 + t * (0.21 + fi * 0.05)), cos(p.x * 1.1 - t * (0.17 + fi * 0.04)));
        c += abs(sin(p.x + p.y));
    }
    c = 1.0 - c / 3.0;
    return pow(clamp(c, 0.0, 1.0), 6.0);
}

void fragment()
{
    vec3 col = texture(screenTexture, SCREEN_UV).rgb;

    if (gradeEnabled)
    {
        col *= exposure;
        float luma = dot(col, vec3(0.2126, 0.7152, 0.0722));
        col = mix(vec3(luma), col, saturation);
        // Pivot low: the scene is mostly dark, so a mid-gray pivot would crush it.
        col = (col - 0.18) * contrast + 0.18;
        col = max(col, 0.0) * tint;
        // Lift the deepest shadows toward murky teal instead of pure black.
        col += shadowTint * (1.0 - smoothstep(0.0, 0.25, luma));
    }

    if (caustics > 0.0)
    {
        float luma = dot(col, vec3(0.333));
        // Light lands on lit things, not on the void.
        col += vec3(0.75, 0.9, 0.8) * causticPattern(SCREEN_UV * vec2(1.78, 1.0), TIME)
            * caustics * smoothstep(0.02, 0.3, luma);
    }

    if (vignette > 0.0)
    {
        vec2 d = (SCREEN_UV - 0.5) * vec2(1.6, 1.0);
        col *= 1.0 - vignette * smoothstep(0.35, 1.05, length(d));
    }

    if (grain > 0.0)
    {
        float n = hash(SCREEN_UV * 1000.0 + fract(TIME * 13.7)) - 0.5;
        col += n * grain;
    }

    COLOR = vec4(clamp(col, 0.0, 1.0), 1.0);
}
