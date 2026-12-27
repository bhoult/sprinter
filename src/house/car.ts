// The materials of the van itself: paint under clear lacquer, grained plastic, rubber, lamps, chrome, glass. The models only name them (car_paint, car_trim ...); how they look is written here.
import * as THREE from 'three';
import type { LitOptions } from '../engine/lighting';

type Look = { color?: number; rough: number; metal?: number; coat?: number; coatRough?: number; /** what lies on it */ skin?: 'paint' | 'plastic' | 'tyre'; /** reflects the land round the van */ vista?: boolean; glow?: number };
const LOOKS: Record<string, Look> = {
  car_paint: { rough: 0.42, coat: 1, coatRough: 0.035, skin: 'paint', vista: true }, car_gloss: { color: 0x060708, rough: 0.05, vista: true }, car_trim: { color: 0x1d1f20, rough: 0.58, skin: 'plastic', vista: true }, car_dark: { color: 0x08090a, rough: 0.8 },
  car_tyre: { color: 0x151515, rough: 0.86, skin: 'tyre' }, car_rubber: { color: 0x0c0d0d, rough: 0.55 }, car_rim: { color: 0xa9adb0, rough: 0.26, metal: 0.85, coat: 0.7, coatRough: 0.08, vista: true }, car_disc: { color: 0x6f7376, rough: 0.34, metal: 1, vista: true },
  car_rimdark: { color: 0x17191b, rough: 0.32, metal: 0.6, coat: 0.6, coatRough: 0.1, vista: true }, car_rimsteel: { color: 0x8f9496, rough: 0.42, metal: 0.55, coat: 0.3, coatRough: 0.2, vista: true }, car_rimbronze: { color: 0x6d5130, rough: 0.34, metal: 0.8, coat: 0.5, coatRough: 0.12, vista: true },
  car_chrome: { color: 0xdfe2e4, rough: 0.07, metal: 1, vista: true }, car_steel: { color: 0x55585a, rough: 0.45, metal: 0.9, skin: 'plastic', vista: true }, car_tail: { color: 0x5a0305, rough: 0.22, coat: 1, coatRough: 0.02, vista: true }, car_amber: { color: 0xa8480c, rough: 0.2, coat: 1, coatRough: 0.03, vista: true },
  car_light: { color: 0xe9edf0, rough: 0.12, metal: 0.4, coat: 1, coatRough: 0.03, vista: true }, car_plate: { color: 0xd3d3cd, rough: 0.35, vista: true },
};
const NOISE = /* glsl */`
float carHash( vec3 p ) { p = fract( p * 0.3183099 + vec3( 0.71, 0.113, 0.419 ) ); p *= 17.0; return fract( p.x * p.y * p.z * ( p.x + p.y + p.z ) ); }
float carNoise( vec3 x ) { vec3 i = floor( x ), f = fract( x ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( mix( carHash( i ), carHash( i + vec3( 1, 0, 0 ) ), f.x ), mix( carHash( i + vec3( 0, 1, 0 ) ), carHash( i + vec3( 1, 1, 0 ) ), f.x ), f.y ), mix( mix( carHash( i + vec3( 0, 0, 1 ) ), carHash( i + vec3( 1, 0, 1 ) ), f.x ), mix( carHash( i + vec3( 0, 1, 1 ) ), carHash( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z ); }
/** Dust of the road: most of it low down, thrown up behind the wheels, thinner where rain has run. 0 to 1. */
float carDust( vec3 p, vec3 n ) { float h = p.y; float low = smoothstep( 0.95, 0.22, h ), cloud = carNoise( p * 3.1 ) * 0.6 + carNoise( p * 11.0 ) * 0.4; float runs = carNoise( vec3( p.x * 16.0, p.y * 0.9, p.z * 16.0 ) ); return clamp( ( low * low * 0.75 + 0.045 + 0.10 * max( n.y, 0.0 ) ) * ( 0.35 + 1.1 * cloud ) * ( 0.72 + 0.5 * runs ), 0.0, 0.8 ); }
`;
const DUST: Record<string, [amount: number, rough: number]> = { paint: [0.42, 0.7], plastic: [0.38, 0.85], tyre: [0.17, 0.95] };
/** Dust, the grain of plastic and the fine waves of lacquer, worked out from the place on the van: the models need no pictures for it. */
const skin = (kind: 'paint' | 'plastic' | 'tyre') => (s: THREE.WebGLProgramParametersWithUniforms) => {
  const [much, rough] = DUST[kind]; s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', /* glsl */`#include <map_fragment>
    float carD = carDust( vWp, normalize( vWn ) ) * ${much.toFixed(2)}; diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.235, 0.195, 0.150 ), carD );`)
    .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\nroughnessFactor = mix( roughnessFactor, ${rough.toFixed(2)}, min( carD * 1.6, 1.0 ) );`)
    .replace('#include <clearcoat_normal_fragment_maps>', /* glsl */`#include <clearcoat_normal_fragment_maps>
    ${kind === 'paint' ? `#ifdef USE_CLEARCOAT
      { vec3 q = vWp * 95.0; float w = 1.0 - smoothstep( 0.15, 0.6, length( fwidth( q ) ) ); if ( w > 0.0 ) { vec3 g = vec3( carNoise( q + 7.0 ), carNoise( q + 19.0 ), carNoise( q + 41.0 ) ) - 0.5; clearcoatNormal = normalize( clearcoatNormal + ( viewMatrix * vec4( g, 0.0 ) ).xyz * 0.012 * w ); } }
    #endif` : `{ vec3 q = vWp * ${kind === 'plastic' ? '700.0' : '420.0'}; float w = 1.0 - smoothstep( 0.2, 0.9, length( fwidth( q ) ) ); if ( w > 0.0 ) { vec3 g = vec3( carNoise( q + 7.0 ), carNoise( q + 19.0 ), carNoise( q + 41.0 ) ) - 0.5; normal = normalize( normal + ( viewMatrix * vec4( g, 0.0 ) ).xyz * ${kind === 'plastic' ? '0.22' : '0.16'} * w ); } }`}`)
    .replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>\n#ifdef USE_CLEARCOAT\nmaterial.clearcoat *= 1.0 - min( carD * 1.3, 0.9 ); material.clearcoatRoughness = clamp( material.clearcoatRoughness + carD * 0.35, 0.0525, 1.0 );\n#endif`)
    .replace('#include <common>', `#include <common>\n${NOISE}`);
};
const made = new Map<string, THREE.MeshPhysicalMaterial>();
/** `own`: the colour somebody chose (paint), else that of the table. Undefined for materials that have nothing to do with the van's skin. */
export function carMaterial(m: THREE.Material): { base: THREE.MeshPhysicalMaterial; opt: LitOptions } | null {
  const kind = m.name.replace(/\.\d+$/, '').split('@')[0], k = LOOKS[kind]; if (!k) return null; const key = m.uuid; let b = made.get(key);
  if (!b) { b = new THREE.MeshPhysicalMaterial({ name: m.name, color: kind === 'car_paint' ? (m as THREE.MeshStandardMaterial).color : k.color, roughness: k.rough, metalness: k.metal ?? 0, clearcoat: k.coat ?? 0, clearcoatRoughness: k.coatRough ?? 0 }); made.set(key, b); }
  return { base: b, opt: { key: kind, vista: k.vista, extra: k.skin ? skin(k.skin) : undefined } };
}
