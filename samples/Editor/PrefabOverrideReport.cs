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
            if (selected == null) { Debug.LogWarning("Select a Prefab instance or one of its children."); return; }
            if (!PrefabUtility.IsPartOfPrefabInstance(selected)) { Debug.LogWarning($"{selected.name} is not part of a Prefab instance."); return; }

            // Resolve the root first: selecting a child must still report the root's overrides.
            var root = PrefabUtility.GetOutermostPrefabInstanceRoot(selected);
            if (root == null) { Debug.LogWarning("Could not resolve the outermost Prefab root."); return; }

            if (!PrefabUtility.HasPrefabInstanceAnyOverrides(root, false))
            {
                Debug.Log($"{root.name}: no overrides.");
                return;
            }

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
