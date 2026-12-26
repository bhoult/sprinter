// What lies round the van, for the reflections in paint, chrome and glass: the land without the sky (alpha tells where there is land), seen from the middle of the van.
// The sky itself comes from the environment map, which follows every change of light at once; this picture is taken again when a change is over.
import * as THREE from 'three';
import { shared } from './lighting';

export const vista = { uVista: { value: null as THREE.CubeTexture | null }, uVistaOn: { value: 0 }, uVistaMips: { value: 8 } };
/** Reads the sky's reflection and lays the land over it. Used by engine/lighting.ts for materials with `vista`. */
export const VISTA_GLSL = /* glsl */`
uniform samplerCube uVista; uniform float uVistaOn, uVistaMips;
vec3 vistaRadiance( vec3 viewDir, vec3 n, float rough ) {
  vec3 e = getIBLRadiance( viewDir, n, rough ); if ( uVistaOn <= 0.0 ) return e;
  vec3 r = transformDirectionByInverseViewMatrix( reflect( - viewDir, n ), viewMatrix );
  vec4 v = textureLod( uVista, vec3( r.x, r.yz ), uVistaMips * sqrt( rough ) * 0.86 ); return mix( e, v.rgb / max( v.a, 1e-3 ), clamp( v.a, 0.0, 1.0 ) * uVistaOn );
}`;
export class Vista {
  private rt = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); private cam = new THREE.CubeCamera(0.3, 4000, this.rt); private face = 6; /** faces that are still to be drawn */ get pending() { return this.face < 6; }
  constructor(private r: THREE.WebGLRenderer) { vista.uVista.value = this.rt.texture; vista.uVistaMips.value = Math.log2(this.rt.width); }
  request() { this.face = 0; }
  /** One face of the cube. `hide`: the sky, the van and everything that stands by it. */
  step(scene: THREE.Scene, hide: THREE.Object3D[]) {
    if (!this.pending) return; const r = this.r; this.cam.position.set(0, 1.35, 0); this.cam.updateMatrixWorld(true); if (this.cam.coordinateSystem !== r.coordinateSystem) { this.cam.coordinateSystem = r.coordinateSystem; this.cam.updateCoordinateSystem(); this.cam.updateMatrixWorld(true); }
    const target = r.getRenderTarget(), tm = r.toneMapping, sh = r.shadowMap.autoUpdate, on = vista.uVistaOn.value, old = new THREE.Color(), a = r.getClearAlpha(), hid = hide.filter(o => o.visible), ind = shared.indoor.value; r.getClearColor(old);
    r.toneMapping = THREE.NoToneMapping; r.shadowMap.autoUpdate = false; vista.uVistaOn.value = 0; shared.indoor.value = 0; r.setClearColor(0x000000, 0); for (const o of hid) o.visible = false; this.rt.texture.generateMipmaps = this.face === 5;
    r.setRenderTarget(this.rt, this.face); r.clear(); r.render(scene, this.cam.children[this.face] as THREE.PerspectiveCamera); this.face++;
    for (const o of hid) o.visible = true; r.setClearColor(old, a); r.toneMapping = tm; r.shadowMap.autoUpdate = sh; shared.indoor.value = ind; vista.uVistaOn.value = this.face === 6 ? 1 : on; r.setRenderTarget(target);
  }
  /** Another place: the old picture is wrong there. */
  forget() { vista.uVistaOn.value = 0; this.request(); }
}
