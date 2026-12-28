<p align="center"><a href="README.md">English</a> · <a href="README.fa.md"><strong>فارسی</strong></a></p>

<img src="docs/assets/readme-hero.svg" alt="مسیر بازیابی Digitalwrt X28 Flasher از شناسایی USB تا تأیید خواندن دوباره" width="100%">

<div dir="rtl" align="right">

<h1 align="center">Digitalwrt X28 Flasher</h1>
<p align="center">برنامهٔ بازیابی و فلش ZLT X28 DU برای ویندوز ۶۴ بیت و لینوکس x86_64</p>

<p align="center"><a href="https://github.com/Digitalvps-Ir/Digitalwrt-X28-Flasher/releases/latest"><strong>دریافت آخرین نسخه</strong></a> · <a href="docs/USAGE.md">راهنمای کامل</a> · <a href="docs/DU-RECOVERY-EVIDENCE.md">شواهد بازیابی</a></p>

<blockquote><strong>پیش از نوشتن:</strong> برای آزمودن برنامه، مودم سالم را ریست یا دوباره فلش نکنید. بکاپ کامل و تأییدشده باید متعلق به همان دستگاه فیزیکی باشد. اگر بررسی هویت یا سازگاری رد شد، عملیات را متوقف کنید.</blockquote>

<h2>مسیر کار</h2>

<ol>
  <li>شنود USB را پیش از وصل برق مودم فعال کنید</li>
  <li>دستگاه را شناسایی و از همان دستگاه بکاپ بگیرید</li>
  <li>تصویر امضاشدهٔ سازگار را انتخاب کنید یا تصویر را از بکاپ خود دستگاه بسازید</li>
  <li>پارتیشن مقصد و عبارت تأیید را بررسی کنید</li>
  <li>پس از نوشتن، نتیجهٔ خواندن دوباره و تطبیق هش را ببینید</li>
</ol>

<p>برنامه شمارهٔ COM را ثابت فرض نمی‌کند و در هر جست‌وجو شناسهٔ USB دستگاه MediaTek را بررسی می‌کند. گزینه‌های ۱۰، ۲۰ و ۵۰ میلی‌ثانیه فاصلهٔ میان جست‌وجوها هستند؛ زمان قطعی هندشیک نیستند. نوشتن ناموفق خودکار تکرار نمی‌شود.</p>

<h2>دانلود و نصب</h2>

<table>
  <thead><tr><th>سیستم‌عامل</th><th>بسته</th><th>اجرا</th></tr></thead>
  <tbody>
    <tr><td>Windows x64</td><td>نصب‌کننده یا ZIP قابل‌حمل</td><td><code>Digitalwrt X28 Flasher.exe</code></td></tr>
    <tr><td>Debian / Ubuntu x86_64</td><td>بستهٔ <code>.deb</code></td><td>منوی برنامه‌ها یا <code>x28-flasher</code></td></tr>
  </tbody>
</table>

<p>فایل نصب و <code>SHA256SUMS-*.txt</code> متناظر را از <a href="https://github.com/Digitalvps-Ir/Digitalwrt-X28-Flasher/releases/latest">صفحهٔ انتشار</a> بگیرید و پیش از اجرا SHA-256 را تطبیق دهید. در نسخهٔ قابل‌حمل، پوشهٔ <code>_internal</code> باید کنار فایل اجرایی بماند. نصب‌کنندهٔ ویندوز فعلاً امضای دیجیتال ندارد. نسخهٔ macOS منتشر نشده است.</p>

<h2>شروع کار</h2>

<p>کارت <strong>Guided recovery</strong> در صفحهٔ نخست، با توجه به نشست USB و مرحلهٔ خطای اخیر، قدم بعدی را پیشنهاد می‌دهد. خطای میزبان USB، رسیدن موفق به DA همراه با خطای جدول NAND، و توقف انتقال را جدا می‌کند. پس از شناسایی یا بکاپ موفق، نشست USB برای اقدام بعدی باز می‌ماند. این راهنما نوشتن را خودکار شروع نمی‌کند و بررسی‌های ایمنی را کنار نمی‌گذارد. عیب‌یابی اتصال ممکن است سریع باشد، اما زمان بکاپ کامل NAND، ساخت تصویر و نوشتنِ تأییدشده ثابت نیست.</p>

<ol>
  <li>فایل‌های فریمور و بکاپ را در محل خصوصی، بیرون از پوشهٔ برنامه نگه دارید</li>
  <li>کابل USB <strong>دیتا</strong> را مستقیم وصل کنید و برق مودم را خاموش بگذارید؛ در <strong>Overview → Identify device</strong> شروع کنید</li>
  <li>تنها پس از پیام <strong>USB listener ready — power on now</strong> برق مودم را وصل کنید</li>
  <li>هویت دستگاه را بررسی کنید و در صورت امکان، پیش از نوشتن بکاپ کامل بگیرید و تأیید کنید</li>
  <li>تصویر و اسلات مقصد را آگاهانه انتخاب کنید و تا پایان خواندن دوباره منتظر بمانید</li>
</ol>

<p>پیش از فلش، <a href="docs/USAGE.md">راهنمای کامل</a> را بخوانید. نام اسلات A یا B به‌تنهایی ثابت نمی‌کند که اسلات دیگر هنوز فریمور کارخانه‌ای دارد.</p>

<h2>سازگاری و قفل‌های ایمنی</h2>

<table>
  <thead><tr><th>عملیات</th><th>شواهد لازم</th><th>بررسی برنامه</th></tr></thead>
  <tbody>
    <tr><td>نوشتن تصویر در rootfs اسلات A یا B</td><td>بکاپ کامل و تأییدشدهٔ همان دستگاه</td><td>چیدمان، DA، زنجیرهٔ بوت و تصویر ساخته‌شده از همان بکاپ</td></tr>
    <tr><td>دسترسی SSH به فریمور کارخانه‌ای در اسلات B</td><td>برای زنجیرهٔ متفاوت، بکاپ کامل و تازه؛ اسنپ‌شات پنج‌پارتیشنی فقط برای زنجیرهٔ مرجع</td><td>ریشهٔ تصویر، هویت تراشه، تمرین نوشتن و خواندن دوباره</td></tr>
    <tr><td>تغییر ترتیب بوت</td><td>SSH روت به مودمِ روشن</td><td>چهار رکورد یکسان misc، بکاپ کامل misc و خواندن دوبارهٔ هر کپی</td></tr>
  </tbody>
</table>

<p>اگر زنجیرهٔ بوت دستگاه با مرجع فرق دارد، کپی‌های A و B باید برابر باشند و کرنل کارخانه‌ای باید <code>4.19.205</code> باشد. در این حالت تصویر عمومیِ آماده رد می‌شود و باید گزینهٔ <strong>Build from my backup</strong> را با بکاپ همان مودم به‌کار ببرید. صفحهٔ اصلی تغییر بوت از SSH و رکورد misc همان مودم استفاده می‌کند. مسیر جداگانهٔ نوشتن misc از طریق USB آزمایشی است و برای این انتشار تأیید سخت‌افزاری ندارد.</p>

<h2>بخش‌های برنامه</h2>

<table>
  <tbody>
    <tr><td>Overview</td><td>هویت دستگاه و عیب‌یابی USB/COM</td></tr>
    <tr><td>Device backup</td><td>خواندن پارتیشن‌ها و تأیید هش</td></tr>
    <tr><td>Stock SSH access</td><td>ساخت، تمرین و نصب دسترسی مبتنی بر کلید در اسلات B</td></tr>
    <tr><td>Firmware image</td><td>دانلود تصویر امضاشده یا ساخت از بکاپ همان دستگاه</td></tr>
    <tr><td>Install OpenWrt</td><td>نوشتن یا بازگردانی rootfs با خواندن دوباره</td></tr>
    <tr><td>Boot slots</td><td>دیدن و تغییر اولویت بوت از راه SSH</td></tr>
    <tr><td>NAND verification / Serial console</td><td>تطبیق پارتیشن و ثبت خروجی UART</td></tr>
  </tbody>
</table>

<p><img src="docs/preview-digitalwrt-desktop.png" alt="پیش‌نمایش دسکتاپ Digitalwrt X28 Flasher" width="100%"></p>
<p align="center"><a href="docs/preview-digitalwrt-mobile.png">پیش‌نمایش در عرض موبایل</a></p>

<h2>توسعه و مجوز</h2>

<p>رابط در <code>tools/x28-flasher/gui/</code>، API محلی در <code>tools/x28-flasher/gui.py</code> و ابزارهای بازیابی در <code>tools/recovery/</code> هستند. <a href="CONTRIBUTING.md">راهنمای مشارکت</a> و <a href="SECURITY.md">گزارش امنیتی</a> در مخزن قرار دارند. CI آزمون‌های کد، ساخت کانتینر، بسته‌بندی و اجرای برنامهٔ نصب‌شده را بررسی می‌کند؛ این آزمون‌ها سازگاری تمام مودم‌های فیزیکی را ثابت نمی‌کنند. مودم DU بازیابی‌شدهٔ مالک برای آزمون انتشار ریست یا فلش نشد.</p>

<p>این پروژه بر پایهٔ <a href="https://github.com/mralinp/x28-flasher">X28 Flasher اثر mralinp</a> است و رویکرد اتصال زنجیرهٔ بوت به بکاپ را از <a href="https://github.com/mralinp/x28-flasher/pull/155">PR شمارهٔ ۱۵۵</a> گرفته است. کد مشتق‌شده با <a href="LICENSE">GPL-3.0</a> عرضه می‌شود و مجوز اجزای شخص ثالث مستقل است. بکاپ مودم، شناسهٔ دستگاه، رمز و کلید خصوصی را در issue عمومی منتشر نکنید.</p>

</div>
