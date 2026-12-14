// Created by: Brennan Meyer with use of Claude Code 12/14/2026 Santa Clarita, CA
// brennanmmeyer@gmail.com

// Guide line to food. Thrive darkens the line colour by 94% to suit its unlit material, which leaves it
// nearly invisible on MITOMA's dark water; this boosts it back up and tints it bone.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;

uniform float boost = 11.0;
uniform vec3 tint : source_color = vec3(0.86, 0.84, 0.78);

void fragment() {
	ALBEDO = min(COLOR.rgb * boost, vec3(1.0)) * tint;
}
