use super::{
    builtin_cats, builtin_dog, dog_breeds, load_custom_cats, lock_custom_pet_write, sanitize_cat_id,
    upsert_custom_cat_locked, CatSkinConfig,
};
use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", deny_unknown_fields)]
pub struct DogMotion {
    wag_speed: f64,
    wag_range: f64,
    tilt_scale: f64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", deny_unknown_fields)]
pub struct DogSculpt {
    head: [f64; 2],
    body: [f64; 2],
    muzzle: [f64; 2],
    ear_size: [f64; 2],
    ears: String,
    tail: String,
    coat: String,
    mark: String,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    motion: Option<DogMotion>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct PackCredit {
    author: String,
    license: String,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    source: Option<String>,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct PetPack {
    version: u8,
    species: String,
    pet: serde_json::Map<String, serde_json::Value>,
    credit: PackCredit,
}

fn valid_range(number: f64, min: f64, max: f64) -> bool {
    number.is_finite() && (min..=max).contains(&number)
}

pub(super) fn validate_dog_sculpt(sculpt: &DogSculpt) -> Result<(), String> {
    if [
        sculpt.head,
        sculpt.body,
        sculpt.muzzle,
        sculpt.ear_size,
    ].iter().flatten().any(|&n| !valid_range(n, 0.60, 1.40)) {
        return Err("Dog proportions must be within 0.60–1.40.".into());
    }
    if !matches!(sculpt.ears.as_str(), "prick" | "drop" | "fold")
        || !matches!(sculpt.tail.as_str(), "curl" | "stub" | "plume" | "saber" | "pom" | "sickle" | "otter")
        || !matches!(sculpt.coat.as_str(), "smooth" | "cheeks" | "ruff" | "feather" | "curly" | "cloud" | "tuft" | "mane")
        || !matches!(sculpt.mark.as_str(), "solid" | "urajiro" | "blaze" | "mask" | "saddle")
    {
        return Err("Unsupported dog geometry style. See get_pet_schema.".into());
    }
    if let Some(motion) = &sculpt.motion {
        if !valid_range(motion.wag_speed, 6.0, 20.0)
            || !valid_range(motion.wag_range, 0.45, 1.40)
            || !valid_range(motion.tilt_scale, 0.45, 1.40)
        {
            return Err("Dog motion is outside the supported ranges.".into());
        }
    }
    Ok(())
}

pub(super) fn validate_credit(credit: &PackCredit) -> Result<(), String> {
    let label = |s: &str, max| !s.trim().is_empty() && s.chars().count() <= max
        && !s.chars().any(char::is_control);
    if !label(&credit.author, 100) || !label(&credit.license, 100)
        || credit.source.as_ref().is_some_and(|s| !label(s, 300) || !s.starts_with("https://"))
    {
        return Err("A pet pack needs valid author and license text. Use an HTTPS source URL if provided.".into());
    }
    Ok(())
}

pub fn guide() -> serde_json::Value {
    serde_json::json!({
        "version": 1,
        "species": "dog",
        "templates": dog_breeds().iter().map(|dog| &dog.id).collect::<Vec<_>>(),
        "requiredPetFields": ["id", "name", "dogBreed"],
        "optionalPalette": ["furColor", "bellyBibColor", "earOuterColor", "eyeColorTop",
            "noseColor", "mouthColor", "outlineColor", "armColor", "pawColor", "accentColor", "accentSideColor"],
        "optionalDogSculpt": {
            "head": [1.0, 1.0], "body": [1.0, 1.0], "muzzle": [1.0, 1.0], "earSize": [1.0, 1.0],
            "proportionRange": [0.60, 1.40],
            "ears": ["prick", "drop", "fold"],
            "tail": ["curl", "stub", "plume", "saber", "pom", "sickle", "otter"],
            "coat": ["smooth", "cheeks", "ruff", "feather", "curly", "cloud", "tuft", "mane"],
            "mark": ["solid", "urajiro", "blaze", "mask", "saddle"],
            "motionRanges": {"wagSpeed": [6, 20], "wagRange": [0.45, 1.40], "tiltScale": [0.45, 1.40]}
        },
        "credit": {"author": "Required in a pack", "license": "Required in a pack", "source": "Optional HTTPS URL"}
    })
}

fn build_dog_template(pet: &serde_json::Map<String, serde_json::Value>) -> Result<CatSkinConfig, String> {
    let raw_id = pet.get("id").and_then(serde_json::Value::as_str).unwrap_or_default();
    let id = sanitize_cat_id(raw_id);
    if id.is_empty() || id != raw_id || builtin_dog(&id).is_some() || builtin_cats().iter().any(|cat| cat.id == id) {
        return Err("Use a new lowercase ID containing ASCII letters, digits, hyphens or underscores.".into());
    }
    if pet.get("name").and_then(serde_json::Value::as_str).is_none_or(|s| s.trim().is_empty()) {
        return Err("A pet display name is required.".into());
    }
    let template = pet.get("dogBreed").and_then(serde_json::Value::as_str)
        .and_then(builtin_dog).ok_or("An existing dogBreed template is required.")?;
    let mut value = serde_json::to_value(template).map_err(|err| err.to_string())?;
    let obj = value.as_object_mut().expect("skin serializes to object");
    for (key, field) in pet {
        if !matches!(key.as_str(), "id" | "name" | "dogBreed" | "dogSculpt" |
            "furColor" | "bellyBibColor" | "earOuterColor" | "eyeColorTop" |
            "noseColor" | "mouthColor" | "outlineColor" | "armColor" | "pawColor" |
            "accentColor" | "accentSideColor")
        {
            return Err(format!("Unsupported dog field: {key}"));
        }
        obj.insert(key.clone(), field.clone());
    }
    if pet.contains_key("furColor") && !pet.contains_key("armColor") {
        obj.insert("armColor".into(), pet["furColor"].clone());
    }
    if pet.contains_key("bellyBibColor") && !pet.contains_key("pawColor") {
        obj.insert("pawColor".into(), pet["bellyBibColor"].clone());
    }
    serde_json::from_value(value).map_err(|err| err.to_string())
}

pub fn upsert_template(pet: &serde_json::Map<String, serde_json::Value>) -> Result<CatSkinConfig, String> {
    save_dog(build_dog_template(pet)?)
}

fn save_dog(mut pet: CatSkinConfig) -> Result<CatSkinConfig, String> {
    let _guard = lock_custom_pet_write()?;
    if let Some(previous) = load_custom_cats().into_iter().find(|saved| saved.id == pet.id) {
        if previous.dog_breed.is_none() {
            return Err("This ID belongs to an existing custom cat. Choose a new ID.".into());
        }
        if pet.pack_credit.is_none() {
            pet.pack_credit = previous.pack_credit;
        }
    }
    upsert_custom_cat_locked(pet)
}

fn parse_pack(raw: &str) -> Result<CatSkinConfig, String> {
    if raw.len() > 32 * 1024 { return Err("Pet pack exceeds 32 KiB.".into()); }
    let pack: PetPack = serde_json::from_str(raw).map_err(|err| format!("Invalid pet pack: {err}"))?;
    if pack.version != 1 || pack.species != "dog" { return Err("Expected version 1 and species dog.".into()); }
    validate_credit(&pack.credit)?;
    let mut pet = build_dog_template(&pack.pet)?;
    pet.pack_credit = Some(pack.credit);
    super::sanitize_and_validate_cat(&mut pet)?;
    Ok(pet)
}

pub fn import(raw: &str) -> Result<CatSkinConfig, String> {
    save_dog(parse_pack(raw)?)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn pack_example_resolves_and_preserves_credit() {
        let example = include_str!("../../examples/pet-pack-v1.json");
        let pet = parse_pack(example).unwrap();
        assert_eq!(pet.id, "maple-teddy");
        assert_eq!(pet.dog_breed.as_deref(), Some("toy-poodle"));
        assert!(pet.dog_sculpt.is_some());
        assert_eq!(pet.pack_credit.unwrap().license, "MIT");
    }

    #[test]
    fn pack_rejects_invalid_shape_paths_species_and_builtin_ids() {
        let example = include_str!("../../examples/pet-pack-v1.json");
        for invalid in [
            example.replace("maple-teddy", "black"),
            example.replace("maple-teddy", "../dog"),
            example.replace(r#""species": "dog""#, r#""species": "other""#),
            example.replace(r#""version": 1"#, r#""version": 2"#),
            example.replace("1.18, 0.90", "18, 0.90"),
            example.replace(r#""license": "MIT""#, r#""license": "MIT", "source": "file:///local""#),
            example.replace(r#""furColor""#, r#""scriptUrl""#),
        ] {
            assert!(parse_pack(&invalid).is_err(), "invalid pack was accepted");
        }
        assert!(parse_pack(&"x".repeat(32 * 1024 + 1)).is_err());
    }
}
