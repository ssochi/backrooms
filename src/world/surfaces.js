// Surface kits: what a material name in a zone's chunk models looks like in
// the game. A zone script names each surface's kit (tools/zones/zonekit.py
// `surface(name, bake, tier, kit=...)`); the kit picks a shader variant and
// its textures.
//
//   floor / wall / ceiling  v1's procedural looks (carpet stains, wallpaper
//                           damp and baseboard, ceiling tiles + troffer
//                           lenses), with their own albedo per kit
//   generic                 a texture on the model's own uv (metres / tile),
//                           tinted; a flat colour if no texture
export const KITS = {
  // Level 0
  carpet_l0: { variant: 'floor', albedo: 'textures/l0_carpet_albedo.jpg', normal: 'textures/l0_carpet_normal.jpg', tile: 1.6 },
  wall_l0: { variant: 'wall', albedo: 'textures/l0_wall_albedo.jpg', normal: 'textures/l0_wall_normal.jpg', tile: 1.2, base: [0.62, 0.55, 0.3], baseH: 0.1 },
  ceiling_l0: { variant: 'ceiling', albedo: 'textures/l0_ceiling_albedo.jpg', grid: true },
  ceiling_plain: { variant: 'ceiling', albedo: 'textures/l0_ceiling_albedo.jpg', grid: false },
  // generic (flat colour until a texture is assigned)
  wood_trim: { variant: 'generic', tint: [0.42, 0.29, 0.17] },
  concrete: { variant: 'generic', tint: [0.42, 0.41, 0.39] },
  paint: { variant: 'generic' },
};

/** sRGB 0-255 -> linear 0-1 */
export function srgbToLinear(c) {
  return c.map((v) => {
    const s = v / 255;
    return s <= 0.04045 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
  });
}

/** the kit for one zone surface record {kit, bake, ...} */
export function kitFor(surface) {
  const base = KITS[surface.kit] || KITS.paint;
  const k = { ...base };
  // a generic kit with no tint takes the surface's bake colour
  if (k.variant === 'generic' && !k.tint && surface.bake) k.tint = srgbToLinear(surface.bake);
  if (surface.tint) k.tint = surface.tint;
  if (surface.tile) k.tile = surface.tile;
  return k;
}
