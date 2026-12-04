// Stage-one snapshots are opt-in and available only in a debug desktop build.
use std::path::PathBuf;

fn capture_dir() -> Option<PathBuf> {
    if !cfg!(debug_assertions) {
        return None;
    }
    std::env::var_os("KUROPET_ART_CAPTURE_DIR")
        .map(PathBuf::from)
        .filter(|path| path.is_absolute())
}

#[tauri::command]
pub fn art_capture_enabled() -> bool {
    capture_dir().is_some()
}

#[tauri::command]
pub fn save_art_capture(id: String, mode: String, png: Vec<u8>) -> Result<(), String> {
    let directory = capture_dir().ok_or("Art capture is disabled")?;
    if !matches!(id.as_str(), "toy-poodle" | "westie" | "black")
        || !matches!(mode.as_str(), "2d" | "3d")
        || png.len() > 8 * 1024 * 1024
        || !png.starts_with(b"\x89PNG\r\n\x1a\n")
    {
        return Err("Invalid pose capture".to_string());
    }
    std::fs::create_dir_all(&directory).map_err(|error| error.to_string())?;
    std::fs::write(directory.join(format!("{id}-{mode}.png")), png).map_err(|error| error.to_string())
}
