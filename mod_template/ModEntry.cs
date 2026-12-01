using UnityEngine;

namespace Desperados3.ModTemplate
{
    public static class ModEntry
    {
        public static string GetGameSummary()
        {
            return $"Unity {Application.unityVersion} | Platform: {Application.platform}";
        }
    }
}
