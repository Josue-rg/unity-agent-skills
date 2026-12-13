// Read-only Prefab audit for the active scene. Never modifies anything.
// Install: copy this folder to Assets/Editor/UnityAgentSkills/ and use Tools > Audit.
using System.Text;
using UnityEditor;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace UnityAgentSkills.Audits
{
    public static class PrefabAudit
    {
        [MenuItem("Tools/Audit/Prefabs")]
        private static void Run()
        {
            var scene = SceneManager.GetActiveScene();
            var report = new StringBuilder();
            int issues = 0;

            foreach (var root in scene.GetRootGameObjects())
            {
                foreach (var mb in root.GetComponentsInChildren<MonoBehaviour>(true))
                {
                    if (mb != null) continue;
                    report.AppendLine($"missing script under: {root.name}");
                    issues++;
                }

                foreach (var t in root.GetComponentsInChildren<Transform>(true))
                {
                    var status = PrefabUtility.GetPrefabInstanceStatus(t.gameObject);
                    if (status == PrefabInstanceStatus.MissingAsset)
                    {
                        report.AppendLine($"missing Prefab asset: {t.name}");
                        issues++;
                    }

                    if (!PrefabUtility.IsAnyPrefabInstanceRoot(t.gameObject)) continue;

                    int depth = PrefabDepth(t);
                    if (depth > 2)
                    {
                        report.AppendLine($"Prefab nested {depth} levels deep: {t.name}");
                        issues++;
                    }
                }
            }

            if (issues == 0)
                Debug.Log($"[Audit] {scene.name}: no Prefab issues.");
            else
                Debug.LogWarning($"[Audit] {scene.name}: {issues} issue(s)\n{report}");
        }

        [MenuItem("Tools/Audit/Selected Prefab Root Transform")]
        private static void CheckSelectedRoot()
        {
            var go = Selection.activeGameObject;
            if (go == null) { Debug.LogWarning("[Audit] Select a Prefab asset or instance."); return; }

            var t = go.transform;
            bool identity = t.localPosition == Vector3.zero
                            && t.localRotation == Quaternion.identity
                            && t.localScale == Vector3.one;

            if (identity) Debug.Log($"[Audit] {go.name}: root is at identity.");
            else Debug.LogWarning($"[Audit] {go.name}: root transform is not at identity ({t.localPosition}, {t.localEulerAngles}, {t.localScale}).");
        }

        private static int PrefabDepth(Transform t)
        {
            int depth = 0;
            for (var current = t; current != null; current = current.parent)
            {
                if (PrefabUtility.IsAnyPrefabInstanceRoot(current.gameObject)) depth++;
            }
            return depth;
        }
    }
}
