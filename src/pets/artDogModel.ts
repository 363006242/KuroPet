import * as THREE from 'three';
import { artReference } from './artReferences';
import type { DogPose } from './dogProfile';

function releaseModel(root: THREE.Object3D) {
  const geometries = new Set<THREE.BufferGeometry>();
  const materials = new Set<THREE.Material>();
  root.traverse((object) => {
    if (!(object instanceof THREE.Mesh)) return;
    geometries.add(object.geometry);
    const list = Array.isArray(object.material) ? object.material : [object.material];
    for (const material of list) materials.add(material);
  });
  for (const geometry of geometries) geometry.dispose();
  for (const material of materials) material.dispose();
}

const proxyGeometry = new THREE.SphereGeometry(1, 14, 9);
const proxyMaterial = new THREE.MeshBasicMaterial({ visible: false });

const jointNames = ['Body', 'Chest', 'Head', 'PawL', 'PawR', 'Tail', 'EyesL', 'EyesR'] as const;
type Joint = typeof jointNames[number];

export class ArtDogModel {
  readonly body = new THREE.Group();
  readonly bodyHits: THREE.Mesh[] = [];
  private asset: THREE.Group | null = null;
  private disposed = false;
  readonly ready: Promise<boolean>;
  private phase = 0;
  private readonly baseScale: number;
  private readonly westie: boolean;
  private readonly joints = new Map<Joint, { bone: THREE.Object3D; rest: THREE.Quaternion; origin: THREE.Vector3 }>();
  private readonly orientation = new THREE.Quaternion();
  private readonly angles = new THREE.Euler();
  private lips: THREE.Object3D | undefined;
  private tongue: THREE.Object3D | undefined;
  private smile: THREE.Object3D | undefined;
  private readonly groom: THREE.Object3D[] = [];
  private frameCap = 0;
  private previousLow = false;

  constructor(id: string, fur: string, onReady: () => void) {
    const look = artReference(id);
    if (!look) throw new Error(`No sculpt for ${id}`);
    this.baseScale = look.artScale;
    this.westie = id === 'westie';

    const teddy = id === 'toy-poodle';
    const head = new THREE.Mesh(proxyGeometry, proxyMaterial);
    head.position.set(0, 1.64, 0.06);
    head.scale.set(teddy ? 0.67 : 0.53, 0.52, 0.56);
    const torso = new THREE.Mesh(proxyGeometry, proxyMaterial);
    torso.position.set(0, 0.62, 0.01);
    torso.scale.set(teddy ? 0.48 : 0.43, 0.67, 0.48);
    this.body.add(head, torso);
    this.bodyHits.push(head, torso);

    this.ready = import('three/addons/loaders/GLTFLoader.js')
      .then(({ GLTFLoader }) => new GLTFLoader().loadAsync(look.model))
      .then((gltf) => {
        if (this.disposed) {
          releaseModel(gltf.scene);
          return false;
        }
        this.asset = gltf.scene;
        for (const name of jointNames) {
          const bone = gltf.scene.getObjectByName(name);
          if (bone) this.joints.set(name, { bone, rest: bone.quaternion.clone(), origin: bone.position.clone() });
        }
        if (this.joints.size !== jointNames.length) {
          throw new Error('Missing KuroPet skeleton bindings');
        }
        this.lips = gltf.scene.getObjectByName('ExpressionOpen');
        this.tongue = gltf.scene.getObjectByName('ExpressionTongue');
        this.smile = gltf.scene.getObjectByName('MuzzleSmile');
        this.asset.traverse((node) => {
          if (node instanceof THREE.SkinnedMesh) node.frustumCulled = false;
          if (/^Groom/.test(node.name) && node instanceof THREE.Mesh) {
            this.groom.push(node);
            // Blend fine ribbon coverage with the articulated undercoat.
            const mat = node.material;
            if (mat instanceof THREE.MeshStandardMaterial) {
              mat.alphaToCoverage = true;
              mat.transparent = false;
              mat.alphaTest = 0.14;
            }
          }
        });
        if (this.lips) this.lips.visible = false;
        if (this.tongue) this.tongue.visible = false;
        this.setFrameCap(this.frameCap);
        if (fur.toLowerCase() !== look.baseFur) {
          const scale = new THREE.Color(fur);
          const base = new THREE.Color(look.baseFur);
          scale.setRGB(
            THREE.MathUtils.clamp(scale.r / Math.max(0.10, base.r), 0.28, 1.3),
            THREE.MathUtils.clamp(scale.g / Math.max(0.10, base.g), 0.28, 1.3),
            THREE.MathUtils.clamp(scale.b / Math.max(0.10, base.b), 0.28, 1.3),
          );
          this.asset.traverse((node) => {
            if (!(node instanceof THREE.Mesh) || !/^(Coat|Groom)/.test(node.name)) return;
            if (node.material instanceof THREE.MeshStandardMaterial) node.material.color.copy(scale);
          });
        }
        this.body.add(this.asset);
        onReady();
        return true;
      })
      .catch((error) => {
        if (!this.disposed) console.error('KuroPet sculpt could not be loaded', error);
        return false;
      });
  }

  setFrameCap(cap: number) {
    this.frameCap = cap;
    this.refreshGroom(cap === 30);
  }

  private refreshGroom(low: boolean) {
    this.previousLow = low;
    for (const part of this.groom) {
      part.visible = !low && (!part.name.includes('HighDetail') || this.frameCap === 60);
    }
  }

  private rotate(name: Joint, x: number, y: number, z: number) {
    const joint = this.joints.get(name);
    if (!joint) return;
    this.angles.set(x, y, z, 'YXZ');
    this.orientation.setFromEuler(this.angles);
    joint.bone.quaternion.copy(joint.rest).multiply(this.orientation);
  }

  update(pose: DogPose, dt: number, automaticEco = false) {
    this.phase += dt;
    const low = this.frameCap === 30 || (automaticEco && this.frameCap === 0);
    if (low !== this.previousLow) this.refreshGroom(low);
    if (!this.asset) return;
    const ease = 1 - pose.sleep;
    const breathe = Math.sin(this.phase * 2.9) * (pose.sleep > .8 ? .003 : .009);
    this.body.scale.setScalar(this.baseScale);
    this.body.position.y = pose.celebrate * .085;
    this.rotate('Chest', pose.sleep * .47 - pose.celebrate * .13 + breathe - (pose.leftTap + pose.rightTap) * .043, 0, 0);
    const chest = this.joints.get('Chest');
    if (chest) chest.bone.position.copy(chest.origin).addScaledVector(THREE.Object3D.DEFAULT_UP, -pose.sleep * .24);
    const idleRoll = this.westie ? pose.gazeX * .10 : pose.gazeX * .035;
    this.rotate('Head',
      (-pose.gazeY * .18 - pose.yawn * .15) * ease - pose.sleep * .32,
      pose.gazeX * .34 * ease,
      (-pose.tilt * 1.22 + idleRoll) * ease,
    );
    this.rotate('Tail', 0, pose.wag * .56, pose.wag * .18);
    this.rotate('PawL', -pose.leftTap * .34 - pose.sleep * .39 + pose.celebrate * .17, pose.leftTap * .055, 0);
    this.rotate('PawR', -pose.rightTap * .34 - pose.sleep * .39 + pose.celebrate * .17, -pose.rightTap * .055, 0);
    for (const name of ['EyesL', 'EyesR'] as const) {
      const eye = this.joints.get(name);
      if (!eye) continue;
      eye.bone.position.copy(eye.origin);
      eye.bone.position.x += pose.gazeX * .032 * ease;
      eye.bone.position.y += pose.gazeY * .014 * ease;
      eye.bone.scale.y = Math.max(.09, 1 - Math.max(pose.closed, pose.sleep) * .96);
    }
    const mouthOpen = ease > .65 && Math.max(pose.yawn, pose.tongue, pose.bark) > .36;
    if (this.lips) this.lips.visible = mouthOpen;
    if (this.tongue) this.tongue.visible = mouthOpen && pose.tongue > .34 && pose.yawn < .42;
    if (this.smile) this.smile.visible = !mouthOpen;
  }

  dispose() {
    this.disposed = true;
    this.body.removeFromParent();
    if (this.asset) releaseModel(this.asset);
    this.body.clear();
  }
}

/** A tiny procedural HDR light dome for eye reflections and a soft coat fill. */
export function makeArtLightDome(): THREE.DataTexture {
  const width = 96;
  const height = 48;
  const colors = new Float32Array(width * height * 4);
  const key = new THREE.Vector3(-0.48, 0.61, 0.63).normalize();
  const fill = new THREE.Vector3(0.52, 0.34, 0.78).normalize();
  const d = new THREE.Vector3();
  for (let y = 0; y < height; y++) {
    const lat = ((y + 0.5) / height - 0.5) * Math.PI;
    for (let x = 0; x < width; x++) {
      const lon = ((x + 0.5) / width - 0.5) * Math.PI * 2;
      d.set(Math.cos(lon) * Math.cos(lat), Math.sin(lat), Math.sin(lon) * Math.cos(lat));
      const softbox = 5.7 * Math.max(0, d.dot(key)) ** 72 + 2.6 * Math.max(0, d.dot(fill)) ** 95;
      const sky = 0.12 + (d.y + 1) * 0.14;
      const i = (y * width + x) * 4;
      colors[i] = sky + softbox;
      colors[i + 1] = sky * 0.96 + softbox * 0.92;
      colors[i + 2] = sky * 1.05 + softbox * 0.80;
      colors[i + 3] = 1;
    }
  }
  const texture = new THREE.DataTexture(colors, width, height, THREE.RGBAFormat, THREE.FloatType);
  texture.mapping = THREE.EquirectangularReflectionMapping;
  texture.colorSpace = THREE.LinearSRGBColorSpace;
  texture.needsUpdate = true;
  return texture;
}
