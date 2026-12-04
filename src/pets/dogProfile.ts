import type { CatSkinConfig } from '../catSkins';
import data from './dogBreeds.json';

export interface DogSculpt {
  head: number[];
  body: number[];
  muzzle: number[];
  earSize: number[];
  ears: string;
  tail: string;
  coat: string;
  mark: string;
  motion?: { wagSpeed: number; wagRange: number; tiltScale: number };
}

type DogBreed = (typeof data)[number] & DogSculpt;

export type DogProfile = DogBreed & {
  outline: string;
  nose: string;
  tongue: string;
};

export const DOG_BREEDS = new Map(data.map((breed) => [breed.id, breed]));

export const BUILTIN_DOGS: CatSkinConfig[] = data.map((breed) => ({
  id: breed.id, name: breed.name, emoji: '🐶', builtin: true, dogBreed: breed.id,
  furColor: breed.fur, bellyBibColor: breed.cream, earOuterColor: breed.ear,
  eyeColorTop: breed.iris, armColor: breed.fur, pawColor: breed.cream,
  accentColor: breed.fur, accentSideColor: breed.ear, whiskerLength: 0, spots: [],
}));

export function resolveDogProfile(skin?: CatSkinConfig | null): DogProfile | null {
  const breed = DOG_BREEDS.get(skin?.dogBreed ?? skin?.id ?? '');
  if (!skin || !breed) return null;
  return {
    ...breed,
    ...skin.dogSculpt,
    fur: skin.furColor ?? breed.fur,
    cream: skin.bellyBibColor ?? breed.cream,
    ear: skin.earOuterColor ?? breed.ear,
    iris: skin.eyeColorTop ?? breed.iris,
    outline: skin.outlineColor ?? '#58382e',
    nose: skin.noseColor ?? '#33262a',
    tongue: skin.mouthColor ?? '#e77b8c',
  };
}

export const DOG_ACTIONS = ['wag', 'tongue', 'tilt', 'bark', 'celebrate'] as const;
export type DogAction = typeof DOG_ACTIONS[number];

export interface DogInputs {
  sleep: number;
  yawn: number;
  leftTap: boolean;
  rightTap: boolean;
  mouse: boolean;
}

export class DogPerformance {
  private action: DogAction | null = null;
  private started = 0;
  private ends = 0;

  isActive(now: number): boolean { return now < this.ends; }
  readonly pose = { wag: 0, tongue: 0, tilt: 0, bark: 0, closed: 0, gazeX: 0, gazeY: 0, sleep: 0, yawn: 0, leftTap: 0, rightTap: 0, celebrate: 0 };

  start(action: DogAction, now: number): boolean {
    const duration = { wag: 2.1, tongue: 1.9, tilt: 1.65, bark: 0.54, celebrate: 2.25 }[action];
    if (action === 'bark' && this.action === action && this.ends > now) return false;
    this.action = action;
    this.started = now;
    this.ends = now + duration;
    return true;
  }

  reset(): void {
    this.action = null;
    this.ends = 0;
  }

  update(now: number, closed: number, happy: number, gazeX: number, gazeY: number, motion: DogSculpt['motion'], input: DogInputs) {
    const time = now - this.started;
    const strength = Math.max(0, Math.min(1, time * 9, (this.ends - now) * 5));
    const active = this.action;
    const pose = this.pose;
    pose.closed = Math.max(0, Math.min(1, closed));
    pose.gazeX = Math.max(-1, Math.min(1, gazeX));
    pose.gazeY = Math.max(-1, Math.min(1, gazeY));
    pose.sleep = input.sleep;
    pose.yawn = input.yawn;
    const busyFeet = 1 - pose.sleep;
    pose.leftTap += ((Number(input.leftTap || input.mouse) * busyFeet) - pose.leftTap) * .56;
    pose.rightTap += (Number(input.rightTap) * busyFeet - pose.rightTap) * .56;
    pose.celebrate = active === 'celebrate' ? strength * (0.56 + 0.44 * Math.sin(time * 12)) : 0;
    pose.wag = Math.sin(now * (motion?.wagSpeed ?? 13))
      * Math.max(happy * 0.78, active === 'wag' || active === 'celebrate' ? strength : 0)
      * (motion?.wagRange ?? 1) * (1 - pose.sleep);
    pose.tongue = Math.max(happy * 0.62, pose.celebrate, active === 'tongue' ? strength : 0) * (1 - pose.closed * 0.45);
    pose.tilt = active === 'tilt' ? strength * 0.27 * (motion?.tiltScale ?? 1) : 0;
    pose.bark = active === 'bark' && time < 0.54 ? Math.sin(Math.max(0, time) / 0.54 * Math.PI) : 0;
    return pose;
  }
}

export type DogPose = DogPerformance['pose'];
