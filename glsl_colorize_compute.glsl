// Per-point random colour (rgb 0..2) and an alpha that re-rolls every 10 frames.
// Replaces the old popto1 -> point1 (tdu.rand expressions, ~16 ms/frame on CPU) -> sopto1 round trip.
// uStep (Vectors page) = floor(absTime.frame * 0.1).

float hash01(uint x) {
	x ^= x >> 16; x *= 0x7feb352dU;
	x ^= x >> 15; x *= 0x846ca68bU;
	x ^= x >> 16;
	return float(x) / 4294967295.0;
}

void main() {
	const uint id = TDIndex();
	if (id >= TDNumElements())
		return;
	vec3 rgb = vec3(hash01(id), hash01(id + 100u), hash01(id + 200u)) * 2.0;
	float alpha = hash01(id + uint(uStep));
	Color[id] = vec4(rgb, alpha);
}
