// Created by: Brennan Meyer with use of Claude Code 12/14/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com

// Guide line to food. Thrive darkens the line colour by 94% to suit its unlit material, which leaves it
// nearly invisible on MITOMA's dark water; this boosts it back up and tints it bone. The line is a wedge whose
// wide end sits on the player's cell, so it fades in just outside the membrane (line_start and cell_radius are
// set every frame by HudLooks).
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;

uniform float boost = 11.0;
uniform vec3 tint : source_color = vec3(0.86, 0.84, 0.78);

instance uniform vec3 line_start = vec3(0.0);
instance uniform float cell_radius = 0.0;

varying vec3 world_pos;

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	ALBEDO = min(COLOR.rgb * boost, vec3(1.0)) * tint;
	float from_cell = distance(world_pos.xz, line_start.xz);
	float fade_in = smoothstep(cell_radius * 1.6, cell_radius * 1.6 + 4.0, from_cell);
	ALPHA = fade_in * fade_in;
}
