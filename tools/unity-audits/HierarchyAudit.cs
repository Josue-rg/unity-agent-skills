// Read-only hierarchy audit. Never modifies the scene.
// Install: copy this folder to Assets/Editor/UnityAgentSkills/ and use Tools > Audit.
using System.Text;
using UnityEditor;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace UnityAgentSkills.Audits
{
    public static class HierarchyAudit
    {
        [MenuItem("Tools/Audit/Hierarchy")]
        private static void Run()
        {
            var scene = SceneManager.GetActiveScene();
            var report = new StringBuilder();
            int issues = 0;

            foreach (var root in scene.GetRootGameObjects())
            {
                if (root.transform.childCount == 0 && !root.name.StartsWith("---"))
                {
                    report.AppendLine($"loose object at the root: {root.name}");
                    issues++;
                }

                foreach (var t in root.GetComponentsInChildren<Transform>(true))
                {
                    if (t.childCount > 0 && !IsUniform(t.localScale))
                    {
                        report.AppendLine($"non-uniform scale on a parent: {Path(t)}");
                        issues++;
                    }

                    if (LooksGenerated(t.name))
                    {
                        report.AppendLine($"generated name: {Path(t)}");
                        issues++;
                    }

                    var flags = GameObjectUtility.GetStaticEditorFlags(t.gameObject);
                    if (flags != 0 && t.TryGetComponent<Rigidbody>(out var body) && !body.isKinematic)
                    {
                        report.AppendLine($"static flags on a dynamic body: {Path(t)}");
                        issues++;
                    }
                }
            }

            if (issues == 0)
                Debug.Log($"[Audit] {scene.name}: no hierarchy issues.");
            else
                Debug.LogWarning($"[Audit] {scene.name}: {issues} issue(s)\n{report}");
        }

        private static bool IsUniform(Vector3 s) =>
            Mathf.Abs(s.x - s.y) < 0.001f && Mathf.Abs(s.y - s.z) < 0.001f;

        private static bool LooksGenerated(string name) =>
            name.Contains("(1)") || name.Contains("(Clone)") || name.EndsWith(" Copy");

        private static string Path(Transform t)
        {
            var path = t.name;
            for (var p = t.parent; p != null; p = p.parent) path = p.name + "/" + path;
            return path;
        }
    }
}
