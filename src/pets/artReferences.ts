import teddyModel from '../assets/pets/cream-teddy.glb?url';
import westieModel from '../assets/pets/white-westie.glb?url';
import teddyAtlas from '../assets/pets/cream-teddy.webp?url';
import westieAtlas from '../assets/pets/white-westie.webp?url';

export const ART_REFERENCES = {
  'toy-poodle': { model: teddyModel, atlas: teddyAtlas, baseFur: '#e0b575', artScale: 0.96 },
  westie: { model: westieModel, atlas: westieAtlas, baseFur: '#eee6d7', artScale: 1.00 },
} as const;

export function artReference(id: string) {
  if (id === 'toy-poodle' || id === 'westie') return ART_REFERENCES[id];
  return null;
}
