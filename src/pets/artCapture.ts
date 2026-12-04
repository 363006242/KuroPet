import { invoke } from '@tauri-apps/api/core';

interface CurrentFrame {
  id: string;
  mode: '2d' | '3d';
  read: () => Promise<string | null>;
}

// Native-window QA only. In releases the debug command always returns false.
export async function startArtCapture(current: () => CurrentFrame) {
  if (!await invoke<boolean>('art_capture_enabled').catch(() => false)) return;
  const captured = new Set<string>();
  const expiry = Date.now() + 90_000;
  const step = async () => {
    if (Date.now() > expiry) return;
    const { id, mode, read } = current();
    const key = `${id}-${mode}`;
    if (!captured.has(key) && (id === 'toy-poodle' || id === 'westie' || id === 'black')) {
      try {
        const image = await read();
        if (image && current().id === id && current().mode === mode) {
          const bytes = Array.from(atob(image.slice(image.indexOf(',') + 1)), (ch) => ch.charCodeAt(0));
          await invoke('save_art_capture', { id, mode, png: bytes });
          captured.add(key);
        }
      } catch (error) {
        console.error('Could not save art capture', error);
      }
    }
    window.setTimeout(step, 900);
  };
  window.setTimeout(step, 1300);
}
