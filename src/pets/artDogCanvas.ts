import { artReference } from './artReferences';
import type { DogPose } from './dogProfile';

const TILE = 384;
const FRAME_COUNT = 5;

// The sheet is rendered from the exact Blender source used to export the GLB.
export class ArtDogCanvas {
  private readonly atlas = new Image();

  constructor(id: string, wake: () => void) {
    const look = artReference(id);
    if (!look) return;
    this.atlas.onload = wake;
    this.atlas.src = look.atlas;
  }

  isReady(): boolean {
    return this.atlas.complete && this.atlas.naturalWidth === TILE * FRAME_COUNT && this.atlas.naturalHeight === TILE * 3;
  }

  draw(ctx: CanvasRenderingContext2D, x: number, foot: number, pose: DogPose, breath: number) {
    if (!this.isReady()) return;
    let frame = Math.round((pose.gazeX + 1) * 2);
    if (pose.sleep > .53) frame = 9;
    else if (pose.yawn > .50) frame = 12;
    else if (pose.closed > .65) frame = 5;
    else if (pose.leftTap > .38) frame = 7;
    else if (pose.rightTap > .38) frame = 8;
    else if (Math.abs(pose.tilt) > .08) frame = 6;
    else if (pose.tongue > .22 || pose.bark > .36) frame = 10;
    else if (Math.abs(pose.wag) > .35) frame = 11;
    const size = 261;
    ctx.save();
    ctx.translate(x, foot - pose.celebrate * 8);
    ctx.scale(1, 1 + breath * 0.0035);
    ctx.drawImage(this.atlas, (frame % FRAME_COUNT) * TILE, Math.floor(frame / FRAME_COUNT) * TILE, TILE, TILE, -size / 2, -size * 0.935, size, size);
    ctx.restore();
  }

  dispose() {
    this.atlas.onload = null;
    this.atlas.removeAttribute('src');
  }
}
