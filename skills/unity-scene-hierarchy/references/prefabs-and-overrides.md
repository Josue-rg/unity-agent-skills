# Prefabs and overrides

Reference for `unity-scene-hierarchy`. Read it when you must choose a Prefab's shape or resolve an override.

---

## 1. Decision tree

```
Is it used in more than one place, or more than once?
├── No  → plain scene object. Done.
└── Yes → Does an existing Prefab already do 80% of it?
          ├── No  → new Prefab.
          └── Yes → Is the difference a value (colour, health, speed)?
                    ├── Yes, and just a few values → instance with overrides
                    │   (or a data ScriptableObject, if there are many)
                    └── Yes, with different structure or children → Prefab Variant
```

A **Prefab Variant** is the answer when two entities share shape and differ in content: `Chest_Normal`, `Chest_Rare`, `Chest_Legendary` are Variants of `Chest_Base`.

---

## 2. What counts as an override

Any difference between an instance and its base Prefab:

| Override type | Example | Acceptable? |
|---|---|---|
| Transform | position, rotation | Yes, the normal use |
| Reference | a unique target `Transform` | Yes |
| Component value | health 150 instead of 100 | Yes, if deliberate |
| Child added or removed | an extra shield on one enemy | Only in a Variant |
| Component added | an extra `Rigidbody` | Only in a Variant |

Rule: **if the override changes shape, it is not an override, it is another Prefab.**

---

## 3. Apply and Revert

| Action | What it does | When |
|---|---|---|
| **Apply All** | Copies every instance override into the asset | Never blindly on a shared Prefab |
| **Apply (property)** | Copies that property into the asset | When the value should become the new default |
| **Revert All** | Discards the instance's overrides | To return to the asset's state |
| **Revert (property)** | Discards one override | To remove an accidental change |

Real danger: `Apply All` on an instance also pushes that instance's **position** and unique values. Every other instance moves. Always review the override list before applying.

---

## 4. Prefab Mode

Double-click the asset. It is an isolated scene; nothing from the level is visible.

- The correct place for structural changes.
- Changes save on exit (or with `Ctrl+S`).
- Turn `Auto Save` off on a team: avoids half-done commits.
- If you edit in Prefab Mode and see level objects, you are not in Prefab Mode.

---

## 5. Nested Prefabs

Supported since Unity 2018.3. The problem is not nesting itself, it is depth:

| Level | Verdict |
|---|---|
| 1 (Prefab with shared children) | Normal |
| 2 (Prefab inside a Prefab) | Acceptable if the child is a real piece (`Door`, `Turret`) |
| 3+ | Restructure: flatten it or use a Variant |

Warning sign: to change one value you must open three Prefabs and guess which wins. If that happens, the hierarchy is wrong.

A Prefab that exists only to group things adds nothing: use a container `GameObject` inside the parent Prefab.

---

## 6. Prefab Variant: how it is created and what it inherits

**Editor:** drag an instance of the base Prefab into the Project window. That creates a Variant.

**Inheritance:**

- Changes in the base → propagate to the Variant, except what the Variant overrides.
- Changes in the Variant → never touch the base.
- A Variant can be the base of another Variant, but do not do it without a reason.

Clear cases for a Variant:

- Enemies with the same rig and different looks or values.
- Props with the same shape and different materials.
- UI variants with the same layout and different content.

Cases where a Variant is worse than a new Prefab:

- The Variant overrides 70% of the base. Nothing useful is inherited.
- The Variant removes half the children. Inheritance is in the way.

---

## 7. Instantiating without breaking the link

```csharp
// Right: keeps the link to the asset
var instance = (GameObject)PrefabUtility.InstantiatePrefab(prefabAsset, scene);
Undo.RegisterCreatedObjectUndo(instance, "Instantiate " + prefabAsset.name);

// Wrong: creates a clone with no link, invisible to overrides
var clone = Object.Instantiate(prefabAsset);
```

`Object.Instantiate` is fine at runtime, where the link does not matter. In the Editor, almost never.

---

## 8. Quick diagnosis

| Symptom | Likely cause |
|---|---|
| Object name in bold in the Hierarchy | It is an instance with overrides |
| Name in blue | A Prefab asset (in the Project window) |
| `Missing Prefab` in red | The base asset was deleted or moved |
| A change does not appear on other instances | It was made as an override, not in Prefab Mode |
| An `Apply` moved objects in another scene | The instance's position was applied |
