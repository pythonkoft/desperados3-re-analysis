# تحلیل فنی و مهندسی معکوس بازی Desperados III

این مخزن شامل مستندات، نتایج بررسی باینری‌ها با **REA (Reverse Engineer Anything)**، تحلیل اسمبلی‌های **.NET / C#** و فهرست‌برداری کامل **Assetهای Unity** بازی **Desperados III (Digital Deluxe Edition MULTi10)** است.

> **توجه حقوقی:** در این مخزن هیچ‌گونه فایل باینری تجاری بازی، فایل نصبی یا سورس‌کد دیکامپایل‌شده دارای کپی‌رایت قرار داده **نشده** است و فقط نتایج تحلیل فنی، متادیتای آماری و اسکریپت‌های بررسی منتشر شده است.

---

## خلاصه اجرایی (در یک نگاه)

| سؤال کلیدی | پاسخ قطعی (بر اساس شواهد باینری) |
| :--- | :--- |
| **موتور بازی چیست؟** | **Unity** (رانتایم **MonoBleedingEdge** — بدون IL2CPP) |
| **منطق و گیم‌پلی با چه زبانی است؟** | **C# (.NET v4.0.30319 / CIL)** در `Assembly-CSharp.dll` (`3,740` کلاس، `28,373` متد) |
| **آیا کد C# مبهم‌سازی (Obfuscation) شده؟** | **خیر.** با `REA` و `ilspycmd` به‌صورت ۱۰۰٪ خوانا و تمیز قابل دیکامپایل است (`4,663` فایل `.cs`) |
| **خود موتور Unity با چه زبانی است؟** | **C++** (`UnityPlayer.dll` با حجم `23 MB` و رانتایم `mono-2.0-bdwgc.dll`) |
| **آیا تیم سازنده (Mimimi Games) کد C++ اختصاصی دارد؟** | **فقط ۱ فایل کوچک:** `WindowsVoice.dll` (`288 KB`, `4` تابع) برای Text-to-Speech ویندوز |
| **فایل `lib_burst_generated.dll` چیست؟** | کدهای **C# Jobs** خود بازی که توسط **Unity Burst Compiler** به کد ماشین نیتیو کامپایل شده‌اند |
| **انیمیشن‌ها و صداها چطور ساخته شده‌اند؟** | فایل‌های Asset باینری Unity (`67,545` کلیپ صوتی و `4,442` کلیپ انیمیشن)، نه با C# |

---

## معماری کلی بازی

```mermaid
flowchart TD
    EXE["Desperados III.exe (650 KB) - Launcher"] --> UP["UnityPlayer.dll (23 MB) - موتور C++ Unity"]
    UP --> MONO["mono-2.0-bdwgc.dll (4.8 MB) - رانتایم Mono"]
    MONO --> CS["Assembly-CSharp.dll (7.3 MB) - گیم‌پلی C#"]
    CS -->|"P/Invoke (DllImport)"| WV["WindowsVoice.dll (288 KB) - پلاگین C++ Mimimi"]
    CS -->|"Burst AOT"| BURST["lib_burst_generated.dll (182 KB) - C# Jobs کامپایل‌شده"]
    CS -->|"P/Invoke"| SDK["SDKهای آماده C/C++: Steamworks, Tobii, Rewired, PIX"]
    UP --> ASSETS["Desperados III_Data (18 GB) - 7,722,975 آبجکت Unity"]
```

---

## ساختار مستندات این مخزن

* 📄 **[راهنمای تیم‌محور، صرفه‌جویی توکن و QA](docs/team-workflow.md)** — نحوهٔ راه‌اندازی MCP اختصاصی `desperados3-index`، قالب Mod سی‌شارپ (`mod_template/`) و تقسیم کار بین ۴ اکانت.
* 🔌 **[MCP اختصاصی `desperados3-index`](mcp/desperados3_index_mcp.py)** — جستجو و خواندن دقیق `43,904` سمبل C# با حداقل مصرف توکن (همراه با `scripts/build_index.py` و `scripts/setup_env.sh`).
* 🧩 **[قالب آماده Mod سی‌شارپ (`mod_template/`)](mod_template/Desperados3.ModTemplate.csproj)** — آمادهٔ بیلد مستقیم با `dotnet build` روی DLLهای بازی.
* 📄 **[تحلیل کامل DLLهای نیتیو C / C++](docs/native-dlls.md)** — بررسی تمام `12` فایل DLL نیتیو (`10` فایل یکتا)، هش SHA-256، ایمپورت‌ها و اکسپورت‌ها با `REA` و ارتباط `DllImport`ها.
* 📄 **[تحلیل اسمبلی‌های C# / .NET](docs/managed-assemblies.md)** — آمار کامل `10` اسمبلی دیکامپایل‌شده، خروجی `REA inspect_managed_artifact` و ساختار کدهای بازی.
* 📄 **[فهرست‌برداری کامل Assetهای Unity (صدا، انیمیشن، مدل)](docs/unity-assets.md)** — نتایج اسکن `398` فایل Asset (`18 GB`) و `7,722,975` آبجکت با `UnityPy 1.25.4` بدون خطا.
* 📊 **[داده خام آمار Assetها (`asset_summary.json`)](data/asset_summary.json)** — خروجی JSON کامل فهرست‌برداری Assetها.
* 🐍 **[اسکریپت اسکن Assetها (`audit_unity_assets.py`)](scripts/audit_unity_assets.py)** — اسکریپت پایتون استفاده‌شده برای اسکن Assetهای Unity.

---

## روش‌شناسی و ابزارهای استفاده‌شده

1. **استخراج ایمیج و نصب‌کننده:** بررسی ایمیج UDF (`7.5 GB`) با `7z` و `innoextract` و استخراج کامل فایل‌های نصب‌شده (`22 GB`) در محیط `Wine 11.23` (`wow64`).
2. **تحلیل باینری‌ها با REA:** استفاده از ابزارهای `open_binary`، `binary_overview`، `inspect_pe_imports`، `inspect_managed_artifact`، `inspect_managed_members` و `inspect_managed_native_boundaries`.
3. **دیکامپایل C#:** استفاده از `ilspycmd` برای استخراج `4,663` فایل `.cs` از `10` اسمبلی .NET بازی.
4. **تحلیل Assetها:** استفاده از `UnityPy 1.25.4` برای اسکن تمام فایل‌های `level*`، `sharedassets*` و `StreamingAssets/aa/`.
