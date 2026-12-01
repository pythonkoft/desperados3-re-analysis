# تحلیل اسمبلی‌های C# / .NET (Unity Mono)

بازی **Desperados III** از مدل **Unity Mono** استفاده می‌کند و به **IL2CPP** کامپایل **نشده** است (`GameAssembly.dll` وجود ندارد). تمام کدهای گیم‌پلی در پوشه `Desperados III_Data/Managed/` به شکل اسمبلی‌های استاندارد `.NET / CIL` ذخیره شده‌اند.

---

## بررسی `Assembly-CSharp.dll` با `REA` (`inspect_managed_artifact`)

* **مسیر:** `Desperados III_Data/Managed/Assembly-CSharp.dll`
* **حجم:** `7,318,016` بایت (`~7.0 MiB`)
* **SHA-256:** `81cadc625d36da0d22226cb83d032fba343e19e29fe69aa70b693f2e467ddc0a`
* **طبقه‌بندی `REA`:**
  * `status`: `managed`
  * `runtime_family`: `unity-mono`
  * `implementation`: `cil` (`il-only`)
  * `managed_architecture`: `anycpu`
  * `metadata.version`: `v4.0.30319`
* **آمار متادیتا:**
  * `TypeDef` (کلاس‌ها/انواع): **`3,740`**
  * `MethodDef` (متدها): **`28,373`**
  * `Field` (فیلدها): **`43,268`**
  * `Property`: `4,228`
  * `Event`: `65`
  * `ImplMap` (P/Invoke): `9`
  * `ModuleRef`: `2` (`RenderingPlugin`, `kernel32.dll`)

---

## نتیجه دیکامپایل کامل با `ilspycmd`

تمامی ۱۰ اسمبلی اصلی و اختصاصی بازی بدون هیچ‌گونه خطا یا Obfuscation دیکامپایل شدند (مجموعاً **`4,663`** فایل `.cs`):

| اسمبلی | تعداد فایل `.cs` | حجم سورس | توضیح |
| :--- | :---: | :---: | :--- |
| `Assembly-CSharp.dll` | `2,121` | `23 MB` | کل منطق اصلی گیم‌پلی، هوش مصنوعی، مراحل، دوربین و UI |
| `Assembly-CSharp-firstpass.dll` | `1,519` | `8.5 MB` | پلاگین‌های C# (Steamworks، Tobii، WindowsVoice و غیره) |
| `Rewired_Core.dll` | `483` | `8.4 MB` | هسته سیستم ورودی Rewired |
| `Rewired_Windows.dll` | `391` | `3.1 MB` | درایورهای ویندوزی Rewired |
| `SonyNP.dll` | `60` | `548 KB` | کتابخانه شبکه سونی (بخش مشترک کد بیس) |
| `SonyPS4SaveData.dll` | `38` | `244 KB` | کتابخانه ذخیره داده PS4 (بخش مشترک کد بیس) |
| `MiExcelShared.dll` | `34` | `152 KB` | کتابخانه اشتراکی خواندن داده‌های اکسل/تنظیمات (Mimimi) |
| `MiExcelUtility.dll` | `12` | `80 KB` | ابزار کمکی اکسل (Mimimi) |
| `MiAnimationMetaData.dll` | `4` | `40 KB` | متادیتای کمکی انیمیشن‌ها در C# (Mimimi) |
| `AmplifyColor.dll` | `1` | `16 KB` | پلاگین اصلاح رنگ تصویر |
| **جمع کل** | **`4,663`** | **~`44 MB`** | **۱۰۰٪ خوانا و بدون Obfuscation** |
