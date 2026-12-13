# Changelog

All notable changes to this project are documented here. Format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versioning follows
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- `samples/`: the copy-paste scripts, compiled in Unity 6000.6.0f1 in batch mode.
- `evals/`: two A/B cases with rubrics and results.
- `tools/unity-audits/`: read-only Editor checks.
- `SYMPTOMS.md`: 45 symptom-to-skill routes.
- `unity-scene-loading` skill.
- `tools/check_skills.py`: validates frontmatter, folder/name agreement, required
  sections, the delivery contract, broken and orphan references, planned markers,
  code fences and size limits. `--self-test` runs its own fixtures.
- `.github/workflows/validate.yml`: runs the validator and the self-test on every
  push and pull request.
- `install.ps1` for Windows.
- `docs/index.md`: public landing page on GitHub Pages.
- `AGENTS.md` and `CONTRIBUTING.md`.

### Changed

- Frontmatter: `category` moved to `metadata.category`, so strict validators do
  not reject an unknown top-level key.
- Delivery contract unified: every skill reports created/changed, location, how to
  edit and what is still manual.
- `unity-visual-first` renamed its report section to `## Delivery`.
- Installation guidance: install the whole pack; one skill leaves its routes dead.

### Fixed

- `UIAudit.cs` did not compile without `com.unity.ugui`; now guarded by an asmdef version define.
- Tunneling now starts with the speed x fixed-step arithmetic, the only rubric item the control answer got right.
- Prefabs: `Apply All` does not move position or rotation; nested applies target the
  outermost Prefab; override listing covers property and object overrides.
- Multi-scene ownership: `EventSystem`, `AudioListener` and global `Volume` are one
  active across the loaded scenes, not one per scene.
- Layers: 23 usable user slots; 3D and 2D share the same Layers.
- Character ground check: sphere at the capsule bottom, not one metre below it.
- `MovePosition` documented as kinematic-only; `CharacterController` blocks but does
  not push rigidbodies.
- Pipeline detection uses the effective `currentRenderPipeline`.
- Animation Events work on any component of the same GameObject.
- Audio pool sets `spatialBlend`, mixer group and rolloff, and stops the voice before
  reuse.
- Empty folders: use `.gitkeep`; a committed `.meta` does not recreate the folder.
- `autoReferenced` only affects the predefined assemblies.
- Planned skills are marked `(planned)`; chapter references replaced by skill names.

## [0.1.0] - 2026-12-13

### Added

- 13 skills across eight chapters plus the `unity-visual-first` contract.
- `INDEX.md` with the chapter map and the rules a new skill must pass.
- MIT license, README and public landing page.
