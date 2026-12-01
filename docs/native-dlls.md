# تحلیل کامل باینری‌ها و DLLهای نیتیو (C / C++)

در کل پوشهٔ نصب‌شدهٔ بازی (`22 GB`)، **۱۲ فایل DLL نیتیو** (فرمت `PE32+ x86-64`، غیر .NET) وجود دارد که **۱۰ فایل یکتا** هستند (دو فایل `steam_api64.dll` و `tobii_gameintegration_x64.dll` با هش SHA-256 یکسان هم در ریشه و هم در `Desperados III_Data/Plugins/` کپی شده‌اند).

> تمامی فایل‌های داخل `Desperados III_Data/Managed/*.dll` با `file` بررسی شدند و **۱۰۰٪ آن‌ها `Mono/.Net assembly`** هستند (هیچ DLL نیتیوی در پوشه `Managed/` وجود ندارد).

---

## جدول کامل DLLهای نیتیو (غیر .NET)

| نام فایل | حجم | SHA-256 | منشأ / سازنده | نقش و دلیل نیتیو بودن |
| :--- | :---: | :--- | :--- | :--- |
| `UnityPlayer.dll` | `23 MB` | `88d70e8f...3b455c51` | Unity Technologies | هستهٔ اصلی موتور Unity (رندرینگ، فیزیک، صدا، مدیریت حافظه) |
| `mono-2.0-bdwgc.dll` | `4.8 MB` | `4478af04...beb7ab957` | Unity / Mono | رانتایم Mono و Garbage Collector برای اجرای کدهای C# |
| `MonoPosixHelper.dll` | `763 KB` | `01aa64ce...7cde397` | Unity / Mono | کتابخانهٔ کمکی رانتایم Mono |
| `lib_burst_generated.dll` | `182 KB` | `35af6811...cdf12efe` | Unity Burst (از C#) | کدهای C# Jobs کامپایل‌شده به کد ماشین نیتیو (`18` تابع + `burst.initialize`) |
| `WindowsVoice.dll` | `288 KB` | `0318495e...7ca7cef` | **Mimimi Games** | پلاگین C++ برای Text-to-Speech ویندوز (`initSpeech`, `addToSpeechQueue`, `getVoiceCount`, `destroySpeech`) |
| `Rewired_DirectInput.dll` | `13 KB` | `9989b282...31858ad` | Guavaman (Rewired) | دسترسی مستقیم به `DINPUT8.dll` ویندوز برای کنترلرها |
| `CSteamworks.dll` | `139 KB` | `ad50bb3a...2af7c57` | Steamworks.NET | لایهٔ رابط C/C++ بین C# و `steam_api64.dll` |
| `steam_api64.dll` | `357 KB` | `f4b49580...e1a023` | Valve (یا شبیه‌ساز) | API رسمی استیم (در ریشه و `Plugins/`) |
| `tobii_gameintegration_x64.dll` | `2.0 MB` | `77e15ae3...daf1187` | Tobii AB | SDK رسمی ردیابی چشم (در ریشه و `Plugins/`) |
| `WinPixEventRuntime.dll` | `42 KB` | `2f84a758...1e70123` | Microsoft | پروفایلر گرافیکی DirectX (PIX) |

---

## بررسی اختصاصی با `REA`

### ۱. `Desperados III.exe` (`650,752` بایت)
* از طریق `inspect_pe_imports` در `REA`:
  * فقط `UnityMain` را از `UnityPlayer.dll` و `65` تابع استاندارد از `KERNEL32.dll` ایمپورت می‌کند (`imphash: 2903938ebca26120e91d0905dbfde587`).
  * صرفاً یک لانچر سبک برای بالا آوردن موتور Unity است.

### ۲. `WindowsVoice.dll` (تنها DLL C++ از تیم سازنده)
* مسیر PDB یافت‌شده در رشته‌های باینری:
  `C:\Users\Mimi\Documents\Skype\Dom\voices\WindowsVoiceDLL\libs\WindowsVoice.pdb`
* خروجی `inspect_pe_imports` در `REA`: ایمپورت از `KERNEL32.dll` و `ole32.dll`.
* خروجی Export Table: فقط ۴ تابع (`initSpeech`، `addToSpeechQueue`، `getVoiceCount`، `destroySpeech`).
* **چرا به C++ نوشته شده؟** رانتایم Mono در Unity دسترسی مستقیم به COM / SAPI ویندوز برای تبدیل متن به گفتار ندارد؛ بنابراین تیم سازنده یک پل ۴-تابعه با C++ ساخته و از فایل `Assembly-CSharp-firstpass/WindowsVoice.cs` با `[DllImport("WindowsVoice")]` آن را صدا می‌زند.

### ۳. `lib_burst_generated.dll` (`186,368` بایت)
* خروجی `inspect_pe_imports` در `REA`: فقط `66` تابع استاندارد از `KERNEL32.dll` ایمپورت می‌کند (`imphash: 132158280e4ba6d16346cf416e567158`).
* این فایل دست‌نویس C++ نیست؛ بلکه خروجی کامپایلر **Burst** روی کدهای C# Jobs است.

### ۴. `Rewired_DirectInput.dll` (`12,800` بایت)
* خروجی `inspect_pe_imports` در `REA`: ایمپورت از `DINPUT8.dll` (`DirectInput8Create`)، `VCRUNTIME140.dll`، `api-ms-win-crt-runtime-l1-1-0.dll` و `KERNEL32.dll`.

### ۵. مرزهای P/Invoke از سمت C# (`DllImport`)
در بررسی `Assembly-CSharp` و `Assembly-CSharp-firstpass`، فراخوانی‌های `[DllImport]` به کتابخانه‌های زیر دیده شد:
* `WindowsVoice` (پلاگین TTS)
* `steam_api64` (استیم)
* `Rewired_DirectInput` (ورودی کنترلرها)
* کتابخانه‌های سیستمی ویندوز (`kernel32.dll`، `user32.dll`، `hid.dll`، `setupapi.dll`، `xinput*.dll`)
* *(یک فایل قدیمی `RenderingPlugin.cs` با `[DllImport("RenderingPlugin")]` نیز در کد وجود دارد که خود `RenderingPlugin.dll` در خروجی نهایی بازی حضور ندارد.)*
