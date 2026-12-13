// Mirrors the override recipe in unity-prefabs/references/overrides-and-apply.md.
// Editor-only: copy to Assets/Editor/UnityAgentSkills/.
using UnityEditor;
using UnityEngine;

namespace UnityAgentSkills.Samples
{
    public static class PrefabOverrideReport
    {
        [MenuItem("Tools/Audit/Overrides of Selected Instance")]
        private static void Report()
        {
            var selected = Selection.activeGameObject;
            if (selected == null) { Debug.LogWarning("Select a Prefab instance first."); return; }
            if (!PrefabUtility.IsPartOfPrefabInstance(selected)) { Debug.LogWarning($"{selected.name} is not a Prefab instance."); return; }
            if (!PrefabUtility.HasPrefabInstanceAnyOverrides(selected, false)) { Debug.Log($"{selected.name}: no overrides."); return; }

            var root = PrefabUtility.GetOutermostPrefabInstanceRoot(selected);

            // Values: scale, colours, component fields.
            var modifications = PrefabUtility.GetPropertyModifications(root);
            if (modifications != null)
            {
                foreach (var modification in modifications)
                {
                    // Position and rotation are default overrides: Apply All does not touch them.
                    if (PrefabUtility.IsDefaultOverride(modification)) continue;
                    Debug.Log($"Property {modification.propertyPath} = {modification.value}");
                }
            }

            // Structure: added or removed children and components.
            foreach (var objectOverride in PrefabUtility.GetObjectOverrides(root, true))
                Debug.Log($"Structure change on {objectOverride.instanceObject.name}", objectOverride.instanceObject);
        }
    }
}
