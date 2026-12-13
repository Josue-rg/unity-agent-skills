// Read-only Layers audit. Reports, never changes project settings.
// Install: copy this folder to Assets/Editor/UnityAgentSkills/ and use Tools > Audit.
using System.Collections.Generic;
using System.Text;
using UnityEditor;
using UnityEngine;

namespace UnityAgentSkills.Audits
{
    public static class LayersAudit
    {
        private const int FirstUserLayer = 8;
        private const int LastUserLayer = 30;
        private const int ReservedLayer = 31;

        [MenuItem("Tools/Audit/Layers")]
        private static void Run()
        {
            var report = new StringBuilder();
            var seen = new Dictionary<string, int>();
            int used = 0;

            for (int i = FirstUserLayer; i < 32; i++)
            {
                var name = LayerMask.LayerToName(i);

                if (i == ReservedLayer)
                {
                    if (!string.IsNullOrEmpty(name))
                        report.AppendLine($"layer {ReservedLayer} is reserved and should stay empty (found '{name}')");
                    continue;
                }

                if (string.IsNullOrEmpty(name))
                {
                    report.AppendLine($"layer {i} is free");
                    continue;
                }

                used++;

                if (seen.TryGetValue(name, out int first))
                    report.AppendLine($"duplicate layer name '{name}' on {first} and {i}");
                else
                    seen[name] = i;
            }

            int free = 23 - used;
            var header = $"[Audit] user layers: {used}/23 used, {free} free";

            if (report.Length == 0)
                Debug.Log($"{header}. Nothing to report.");
            else
                Debug.LogWarning($"{header}\n{report}");
        }
    }
}
