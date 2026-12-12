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
  // Level 0 districts (lobby v2)
  carpet_wet: { variant: 'floor', albedo: 'textures/l0_carpet_albedo.jpg', normal: 'textures/l0_carpet_normal.jpg', tile: 1.6, tint: [0.74, 0.72, 0.66] },
  carpet_long: { variant: 'floor', albedo: 'textures/l0_carpet_albedo.jpg', normal: 'textures/l0_carpet_normal.jpg', tile: 1.6, tint: [1.0, 0.93, 0.82] },
  wall_stripe: {
    variant: 'wall', albedo: 'textures/l0_wall_stripe_albedo.jpg', normal: 'textures/l0_wall_normal.jpg', tile: 1.2,
    base: [0.20, 0.11, 0.05], baseH: 0.14,
  },
  wall_wet: {
    variant: 'wall', albedo: 'textures/l0_wall_albedo.jpg', normal: 'textures/l0_wall_normal.jpg', tile: 1.2,
    base: [0.5, 0.44, 0.24], baseH: 0.1, damp: [1.8, 1.0, 0.62], tint: [0.94, 0.92, 0.86],
  },
  wall_white: { variant: 'wall', albedo: 'textures/white_wall_albedo.jpg', tile: 1.2, base: [0.02, 0.02, 0.02], baseH: 0.1, damp: [0.35, 0, 0] },
  lino: { variant: 'generic', albedo: 'textures/lino_albedo.jpg', normal: 'textures/lino_normal.jpg', tile: 1.2 },
  vct: { variant: 'generic', albedo: 'textures/vct_albedo.jpg', normal: 'textures/vct_normal.jpg', tile: 1.2 },
  wood: { variant: 'generic', albedo: 'textures/wood_albedo.jpg', tile: 1.2 },
  laminate: { variant: 'generic', albedo: 'textures/laminate_albedo.jpg', tile: 1.2 },
  counter: { variant: 'generic', albedo: 'textures/counter_albedo.jpg', tile: 0.9 },
  // generic (flat colour until a texture is assigned)
  wood_trim: { variant: 'generic', albedo: 'textures/wood_albedo.jpg', tile: 1.2, tint: [0.8, 0.8, 0.8] },
  concrete: { variant: 'generic', tint: [0.42, 0.41, 0.39] },
  // fire stair: painted block walls, bare concrete treads and soffits
  cmu: { variant: 'generic', albedo: 'textures/cmu_albedo.jpg', normal: 'textures/cmu_normal.jpg', tile: 1.2, grime: 0.7 },
  stair_concrete: { variant: 'generic', albedo: 'textures/l1_floor_albedo.jpg', normal: 'textures/l1_floor_normal.jpg', tile: 2.4, tint: [0.86, 0.86, 0.84], grime: 0.6 },
  concrete_soffit: { variant: 'generic', albedo: 'textures/l1_wall_albedo.jpg', normal: 'textures/l1_wall_normal.jpg', tile: 2.4, tint: [0.98, 0.97, 0.94], grime: 0.35 },
  paint: { variant: 'generic' },
  // the store (prologue)
  carpet_store: { variant: 'generic', albedo: 'textures/carpet_store_albedo.jpg', normal: 'textures/carpet_store_normal.jpg', tile: 1.2, grime: 0.3 },
  ceiling_store: { variant: 'ceiling', albedo: 'textures/l0_ceiling_albedo.jpg', grid: true, tint: [1.08, 1.1, 1.14] },
  // the cellar and the white gallery (under the writing room)
  // the house's hall runners and doormat: a woven carpet, dyed
  // (tints are linear: the tan carpet times these gives the bake colours)
  runner: { variant: 'generic', albedo: 'textures/l0_carpet_albedo.jpg', normal: 'textures/l0_carpet_normal.jpg', tile: 0.8, tint: [0.68, 0.25, 0.41], grime: 0.2 },
  doormat: { variant: 'generic', albedo: 'textures/l0_carpet_albedo.jpg', normal: 'textures/l0_carpet_normal.jpg', tile: 0.4, tint: [0.22, 0.16, 0.27], grime: 0.4 },
  carpet_brown: { variant: 'floor', albedo: 'textures/l0_carpet_albedo.jpg', normal: 'textures/l0_carpet_normal.jpg', tile: 1.6, tint: [0.62, 0.47, 0.34] },
  panel: { variant: 'wall', albedo: 'textures/panel_albedo.jpg', normal: 'textures/panel_normal.jpg', tile: 1.2, base: [0.10, 0.065, 0.04], baseH: 0.09, damp: [0.6, 0, 0] },
  concrete_floor: { variant: 'generic', albedo: 'textures/l1_floor_albedo.jpg', normal: 'textures/l1_floor_normal.jpg', tile: 2.4, tint: [0.6, 0.63, 0.58], grime: 0.7 },
  oak: { variant: 'generic', albedo: 'textures/oak_floor_albedo.jpg', normal: 'textures/oak_floor_normal.jpg', tile: 1.2, grime: 0.18 },
  oak_z: { variant: 'generic', albedo: 'textures/oak_floor_albedo.jpg', normal: 'textures/oak_floor_normal.jpg', tile: 1.2, grime: 0.18, uvRot: 1 },
  plaster: { variant: 'generic', albedo: 'textures/white_wall_albedo.jpg', tile: 2.4, tint: [1.0, 1.0, 0.985] },
  wall_ext: { variant: 'generic', albedo: 'textures/white_wall_albedo.jpg', tile: 2.4, tint: [0.9, 0.89, 0.86], grime: 0.55 },
  paver: { variant: 'generic', albedo: 'textures/paver_albedo.jpg', normal: 'textures/paver_normal.jpg', tile: 1.2, grime: 0.45 },
  // an overcast sky: self-lit, no texture (seen through a courtyard's roof opening)
  sky: { variant: 'generic', tint: [0, 0, 0], emit: [2.9, 3.0, 3.2] },
  // the house (A3): beige plaster over a white skirting, beige carpet, the
  // pale corridor behind the keyhole door
  wall_beige: { variant: 'wall', albedo: 'textures/white_wall_albedo.jpg', tile: 2.4, tint: [0.95, 0.85, 0.68], base: [0.84, 0.83, 0.8], baseH: 0.1 },
  carpet_beige: { variant: 'floor', albedo: 'textures/l0_carpet_albedo.jpg', normal: 'textures/l0_carpet_normal.jpg', tile: 1.6, tint: [0.98, 0.84, 0.62] },
  wall_pale: { variant: 'wall', albedo: 'textures/white_wall_albedo.jpg', tile: 2.4, tint: [0.93, 0.93, 0.9], base: [0.4, 0.28, 0.19], baseH: 0.08 },
  // the pool: glazed tiles; the basin walls carry a scum line at the water
  pool_wall: { variant: 'wall', albedo: 'textures/pool_tile_albedo.jpg', normal: 'textures/pool_tile_normal.jpg', tile: 1.2, damp: [0, 0.75, 1.15] },
  pool_tile: { variant: 'generic', albedo: 'textures/pool_tile_albedo.jpg', normal: 'textures/pool_tile_normal.jpg', tile: 1.2, grime: 0.35 },
  deck_tile: { variant: 'generic', albedo: 'textures/pool_tile_albedo.jpg', normal: 'textures/pool_tile_normal.jpg', tile: 1.2, tint: [0.84, 0.88, 0.88], grime: 0.6 },
  pool_floor: { variant: 'generic', albedo: 'textures/pool_tile_albedo.jpg', normal: 'textures/pool_tile_normal.jpg', tile: 1.2, tint: [0.62, 0.7, 0.62], grime: 0.8 },
  // the pits and the offices (A4): grey-blue carpet tiles, drywall over a
  // dark vinyl base, a dropped ceiling; the street's asphalt and its sky, a
  // dark red ceiling that gives off a little light of its own
  carpet_tile: { variant: 'generic', albedo: 'textures/carpet_tile_albedo.jpg', normal: 'textures/carpet_tile_normal.jpg', tile: 1.5, grime: 0.25 },
  wall_office: { variant: 'wall', albedo: 'textures/white_wall_albedo.jpg', tile: 2.4, tint: [0.86, 0.85, 0.8], base: [0.07, 0.07, 0.075], baseH: 0.1 },
  ceiling_office: { variant: 'ceiling', albedo: 'textures/l0_ceiling_albedo.jpg', grid: true, tint: [1.02, 1.04, 1.06] },
  asphalt: { variant: 'generic', albedo: 'textures/asphalt_albedo.jpg', normal: 'textures/asphalt_normal.jpg', tile: 4.8, grime: 0.3 },
  sky_red: { variant: 'generic', tint: [0, 0, 0], emit: [0.24, 0.022, 0.015] },
  // the copy (A5): the inside of a galvanised duct, common brick
  duct: { variant: 'generic', albedo: 'textures/duct_albedo.jpg', normal: 'textures/duct_normal.jpg', tile: 1.2, grime: 0.3 },
  brick: { variant: 'generic', albedo: 'textures/brick_albedo.jpg', normal: 'textures/brick_normal.jpg', tile: 0.9, grime: 0.4 },
  // the room that went wrong: the same paper, pulled sideways (2.4 m repeat)
  wall_stretch: {
    variant: 'wall', albedo: 'textures/l0_wall_stretch_albedo.jpg', normal: 'textures/l0_wall_stretch_normal.jpg', tile: 2.4,
    base: [0.5, 0.44, 0.24], baseH: 0.1, damp: [1.4, 0.8, 0.5],
  },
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
  if (k.variant === 'generic' && !k.tint && !k.albedo && surface.bake) k.tint = srgbToLinear(surface.bake);
  if (surface.tint) k.tint = surface.tint;
  if (surface.tile) k.tile = surface.tile;
  return k;
}
