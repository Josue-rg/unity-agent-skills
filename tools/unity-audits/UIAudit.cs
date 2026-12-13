// Read-only uGUI audit. Reports, never modifies the scene.
// Install: copy this folder to Assets/Editor/UnityAgentSkills/ and use Tools > Audit.
// Compiled only when com.unity.ugui is present (see the asmdef version define).
#if UGUI_PRESENT
using System.Text;
using UnityEditor;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace UnityAgentSkills.Audits
{
    public static class UIAudit
    {
        [MenuItem("Tools/Audit/UI")]
        private static void Run()
        {
            var report = new StringBuilder();
            int issues = 0;

            var eventSystems = FindAll<EventSystem>();
            if (eventSystems.Length == 0)
            {
                report.AppendLine("no EventSystem in the loaded scenes");
                issues++;
            }
            else if (eventSystems.Length > 1)
            {
                report.AppendLine($"{eventSystems.Length} EventSystems active; only one should be");
                issues++;
            }

            foreach (var canvas in FindAll<Canvas>())
            {
                if (canvas.renderMode == RenderMode.WorldSpace) continue;
                if (!canvas.TryGetComponent<CanvasScaler>(out _))
                {
                    report.AppendLine($"Canvas without CanvasScaler: {canvas.name}");
                    issues++;
                }
            }

            int blocking = 0;
            foreach (var graphic in FindAll<Graphic>())
            {
                if (!graphic.raycastTarget) continue;
                if (graphic.GetComponentInParent<Selectable>() != null) continue;
                blocking++;
            }

            if (blocking > 0)
                report.AppendLine($"{blocking} decorative graphics still have Raycast Target on");

            if (issues == 0)
                Debug.Log("[Audit] UI: no structural issues.");
            else
                Debug.LogWarning($"[Audit] UI: {issues} issue(s)\n{report}");
        }

        private static T[] FindAll<T>() where T : Object
        {
#if UNITY_2023_1_OR_NEWER
            return Object.FindObjectsByType<T>(FindObjectsSortMode.None);
#else
            return Object.FindObjectsOfType<T>();
#endif
        }
    }
}
#endif
