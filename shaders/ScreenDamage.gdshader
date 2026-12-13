shader_type canvas_item;

uniform vec4 damageColor : source_color = vec4(0.85f, 0, 0, 0.65f);

// Used to fade effect in and out
uniform float fade : hint_range(0, 1) = 0;

// Increase to extend color further towards screen center
uniform float extent : hint_range(-1, 1) = 0.15;

// MITOMA: veins and clots creeping in from the edges instead of a smooth glow.
float mitomaHash(vec2 p) {
    return fract(sin(dot(p, vec2(127.1f, 311.7f))) * 43758.5453f);
}

float mitomaNoise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0f - 2.0f * f);
    return mix(mix(mitomaHash(i), mitomaHash(i + vec2(1, 0)), f.x),
        mix(mitomaHash(i + vec2(0, 1)), mitomaHash(i + vec2(1, 1)), f.x), f.y);
}

void fragment() {
    float center = 1.f - length(UV - vec2(0.5f, 0.5f));

    // Ridged noise makes thin branching vein lines; slow drift keeps them alive.
    vec2 p = UV * vec2(18.0f, 10.0f) + vec2(0.0f, TIME * 0.05f);
    float n = mitomaNoise(p) * 0.6f + mitomaNoise(p * 2.3f) * 0.4f;
    float veins = 1.0f - smoothstep(0.0f, 0.035f, abs(n - 0.5f));
    float clots = smoothstep(0.6f, 0.85f, mitomaNoise(UV * 7.0f + 3.0f));

    // Only the outer part of the screen bleeds; the middle stays readable.
    float edge = smoothstep(0.25f, 0.6f, length(UV - vec2(0.5f, 0.5f)));
    veins *= edge;
    clots *= edge;

    float cutout  = damageColor.a - center + extent + (veins * 0.25f + clots * 0.12f);
    float alpha = clamp(cutout * fade, 0, damageColor.a);
    vec3 colour = damageColor.rgb * (0.65f + 0.45f * veins) * (1.0f - 0.35f * clots);
    COLOR = vec4(colour, (damageColor.a * alpha));
}

