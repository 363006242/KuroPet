# Third-party notices

| Material | Source and terms |
| --- | --- |
| Original desktop app, cat rig, other illustrations, audio and assets inherited from the upstream tree | [qianyiai/KuroCat at the pinned base revision](https://github.com/qianyiai/KuroCat/tree/8aaf8d45ccbfd3127971415a0691b4a7666cebec). The upstream [MIT text and copyright notice](LICENSE) remain in the source and both installers. Asset-by-asset credits beyond those stated upstream remain an upstream provenance dependency. The fork distributes no additional copies of these assets outside the app/source. |
| DaFeiYu runtime sprites | [PC2005-cloud/dsh-pet](https://github.com/PC2005-cloud/dsh-pet), derived from [QCYTSN/dsh-dafeiyu](https://github.com/QCYTSN/dsh-dafeiyu). Preserve the separate [MIT notice](src/assets/dafeiyu/LICENSE-MIT.txt). |
| KuroCat-Puppy | [Reference implementation](https://github.com/Kreston8/KuroCat-Puppy/tree/cd0905d8e68a5d64a3e5fabd273ab56759b9bed5). No code, sprites or sound files from this reference ship in KuroPet. |
| KuroPet dogs and icon | Original geometry in `art/pets/`, original SVG icon in `docs/kuropet-icon.svg`, and original synthesized bark in `src/audio.ts`. Covered by the project's MIT terms. Preview media was captured from the running renderer. |
| Tauri, Rust crates, Three.js, browser tooling | Included versions and texts appear in [dependency notices](licenses/dependency-notices.txt). Lockfiles pin upstream source versions. MPL-2.0 crates are unmodified, with their names, versions and source URLs in the dependency notices. |
| Web engine | macOS uses the system WebKit. Windows uses Microsoft's WebView2 runtime under the [Microsoft distribution terms](https://developer.microsoft.com/microsoft-edge/webview2/). |

Community packs must keep their own license and attribution. Use the pack credit fields and include any full license text required for redistribution. The application reads credit as data and does not fetch its source URL.


## Appearance review assets

The Cream Teddy and White Westie meshes, groom ribbons, PBR color data, bib and original scene renders were made in the project and use its MIT terms. The reference photos were viewed for design guidance and are excluded from this repository, the 3D assets, and the packaged app. Preview sheets containing the photos are for local review.

The build-time art pipeline uses [Blender](https://www.blender.org/about/license/), [NumPy](https://numpy.org/doc/stable/license.html), [SciPy](https://scipy.org/), [scikit-image](https://scikit-image.org/) and [Pillow](https://python-pillow.org/). These authoring tools are installed separately from KuroPet.
