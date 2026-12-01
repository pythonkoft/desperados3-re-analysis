# Desperados III — Compact Agent Context

- **Game Engine:** Unity (MonoBleedingEdge, `.NET v4.0.30319` CIL — NO IL2CPP, NO obfuscation).
- **Extracted Game:** `/nonexistent/Desperados3/game_extracted/` (`22 GB`)
- **Decompiled C# Source:** `/nonexistent/Desperados3/decompiled_cs/` (`4,663` `.cs` files across `10` assemblies)
  - Main gameplay: `Assembly-CSharp/` (`2,121` files, `3,740` types, `28,373` methods)
  - Plugins/Wrappers: `Assembly-CSharp-firstpass/` (`1,519` files)
  - Input: `Rewired_Core/`, `Rewired_Windows/`
  - Mimimi libs: `MiAnimationMetaData/`, `MiExcelShared/`, `MiExcelUtility/`
- **Native C/C++ DLLs:** `UnityPlayer.dll` (engine), `mono-2.0-bdwgc.dll`, `lib_burst_generated.dll` (Unity Burst C# Jobs), `WindowsVoice.dll` (Mimimi 4-export SAPI TTS plugin), plus 3rd-party SDKs (`steam_api64.dll`, `CSteamworks.dll`, `tobii_gameintegration_x64.dll`, `Rewired_DirectInput.dll`, `WinPixEventRuntime.dll`).
- **Unity Assets:** `Desperados III_Data/` (`398` asset files, `67,545` AudioClips, `4,442` AnimationClips, `96,443` Meshes, `6,260` Textures, `226` Shaders). Summary: `/nonexistent/Desperados3/asset_inventory/summary.json`.
- **.NET SDK:** `/nonexistent/.dotnet/dotnet` (`10.0.404`)
- **GitHub Docs Repo:** `https://github.com/pythonkoft/desperados3-re-analysis`

## Token-Saving Rules for All Agents
1. **Use `desperados3-index` MCP first** (`find_symbol`, `read_symbol`, `search_code`) — NEVER read whole multi-thousand-line `.cs` files.
2. **Mod via BepInEx 5 + Harmony** instead of recompiling `Assembly-CSharp.dll`.
3. **Filter command output** (`| tail -n 30` or `grep -i error`) so logs never flood context.
4. **One task per short session**, or run `/compact` between phases.
