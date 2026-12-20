import os
import time
import random
import sqlite3
import requests
import re
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("BALE_TOKEN")
BASE_URL = f"https://tapi.bale.ai/bot{TOKEN}/" if TOKEN else ""
DB = os.getenv("DB_PATH", "yahyavi.db")
POLL_TIMEOUT = 25

BIO = """تذکرةالاحوال حضرت مستطاب، جناب اجلّ اکرم، آقای یحیوی

حکیم‌الحکمای عصر، قطب‌الاقطاب علوم نامکشوف، صاحب‌منصب عالی‌رتبهٔ دیوان امور غیرضروری و آخرین بازماندهٔ مکتب فلسفی سبیل‌محوران

باب اول: ولادت و نسب شریف
حضرت آقای یحیوی فرزند معونی و افغانی، در عهدی نامعلوم و در مکانی که جغرافی‌دانان هنوز بر سر وجود خارجی آن اختلاف دارند، دیده به جهان گشودند. از همان کودکی، به جای پرسیدن از ماهیت اشیاء، دربارهٔ علت گرد بودن بشقاب و بی‌ثباتی سیاسی قاشق‌ها تحقیق می‌فرمودند. گفته‌اند نخستین واژهٔ ایشان «چرا» و دومین واژه‌شان «پس تکلیف سماور چه می‌شود؟» بوده است.

باب دوم: در بیان هیئت ظاهری و راز اعضای ثلاثه
نخست، یک چشم مبارک دارند. روایت انجمن بین‌المللی چشم‌پزشکان بی‌کار حاکی است که ایشان در جوانی، هنگام مطالعهٔ هم‌زمان دو کتاب، به این نتیجه رسیدند که وجود دو چشم موجب پراکندگی تمرکز است؛ لذا یکی را از حیث کارکرد معرفتی بازنشسته اعلام نمودند.
دوم، سبیل معظم‌له است که چنان استقلالی یافته که گاه پیش از صاحبش وارد مجلس می‌شود و مذاکرات را آغاز می‌کند.
سوم، ریش مبارک ایشان است؛ بایگانی موقت اندیشه‌های ناتمام. هرگاه در مسئله‌ای دشوار گرفتار آیند، چند تار از آن را به نشانهٔ تأمل مرتب می‌فرمایند.

باب سوم: در مراتب علمی
تخصص‌های ایشان عبارت‌اند از:
۱. متافیزیک نیمرو و تأثیر زرده بر مناسبات قدرت.
۲. دیالکتیک دمپایی و نقش آن در فروپاشی تمدن‌های پیشاصنعتی.
۳. اقتصاد سیاسی خیارشور و نوسانات بازار ترشیجات.
۴. اخترشناسی سماور و مدار بیضوی قوری در منظومهٔ چای.
۵. روان‌شناسی بادمجان در مواجهه با بحران هویت پس از سرخ‌شدن.
۶. مدیریت بحران قاشق، با تأکید بر جلوگیری از شورش در کشوی آشپزخانه.
۷. آینده‌پژوهی ماست و بررسی امکان مهاجرت آن به طبقهٔ بالای یخچال.

باب چهارم: در باب تألیفات
از آثار برجستهٔ آن جناب «تأملاتی در باب سکوت پرهیاهوی هندوانه»، «نسبت دیالکتیکی دمپایی با مفهوم زمان در عصر پساسنجابی» و «رساله‌ای ناتمام در باب چرایی گم‌شدن جوراب دوم» است. کتاب دوم در ۷۴۰ صفحه نگاشته شد؛ اما مؤلف پس از مطالعهٔ صفحهٔ نخست، باقی صفحات را به احترام سکوت کیهانی سفید باقی گذاشت.

باب پنجم: در اخلاق و سلوک
ایشان در برابر هر پرسش، نخست سکوت اختیار نموده، سپس سبیل مبارک را سه مرتبه نوازش می‌فرمایند و نهایتاً پاسخی صادر می‌کنند که پرسشگر را به فکر فرو می‌برد؛ عمدتاً دربارهٔ اینکه چرا اصلاً سؤال کرده است. با این حال، در امور مهمی چون احترام، انصاف و حفظ آبروی دیگران، برخلاف سایر حوزه‌ها کاملاً جدی‌اند.

باب ششم: در ذکر بانیان و صاحبان ایده
ایده‌پردازی و شکل‌گیری طرح شخصیت و دیوان طنزآمیز آقای یحیوی به شنتیا معینی و مهدی کرمانی بازمی‌گردد. این دو، بذر نخستین این دستگاه عظیمِ حکمت‌های مشکوک را کاشتند تا جهانیان بدانند حتی امور بی‌ربط نیز می‌توانند صاحب تشکیلات، آیین‌نامه و سخنگوی رسمی باشند.

باب هفتم: وصیت‌نامهٔ فلسفی
«جهان بر سه اصل استوار است: نخست، چشم که ناظر بر حقیقت است؛ دوم، سبیل که حافظ وقار است؛ و سوم، ریش که بایگانی حکمت‌های فراموش‌شده است. هرگاه در زندگی به بن‌بست رسیدید، اندکی به سمت چپ متمایل شوید؛ زیرا ممکن است حقیقت پشت ظرف ماست، در یخچال پنهان شده باشد.»

والسلام علی من اتبع الپفک و رحمةالله و برکاته."""

GUIDE = """درود بر حضار محترم.
اینجانب آقای یحیوی، با یک چشم ناظر، سبیلی مستقل و ریشی مملو از اسناد طبقه‌بندی‌شده، برای خدمت‌رسانی حاضر شده‌ام.

راهنمای دیوان یحیوی؛ دستورها را در گروه بنویسید:
۱) «زندگی نامه یحیوی» یا «راهنما» : شرح احوالات و راهنمای امکانات.
۲) «جوک» : لطیفه از خزانهٔ دیوان؛ مجموعهٔ جوک‌ها بیش از بیست مورد است.
۳) «لقب من» : دیدن لقب اختصاصی و ذخیره‌شدهٔ شما.
۴) «لقب جدید» : گرفتن لقب تصادفی تازه.
۵) «تنظیم لقب وزیر اعظم قوری» : انتخاب لقب دلخواه؛ «حذف لقب» : بازگشت به لقب تصادفی.
۶) «وقتی گفتم سلام بگو درود» : ثبت واکنش خودکار؛ «حذف واکنش سلام» : حذف آن.
۷) «آمار گروه» : آمار پیام‌های ثبت‌شده و اعضای فعال.
۸) «بازی حدس کلمه» : شروع بازی؛ حدس را در پیام بعدی بنویسید.
۹) «اعتراف ناشناس متن اعتراف» : انتشار متن بدون نام؛ اطلاعات خصوصی یا توهین‌آمیز نفرستید.
۱۰) «نظرسنجی سؤال | گزینه اول | گزینه دوم» : ساخت نظرسنجی؛ «رای ۱» و «نتیجه نظرسنجی».
۱۱) با ورود عضو تازه، یحیوی خوشامد می‌گوید و برایش لقب ثبت می‌کند.
۱۲) «معرفی من متن معرفی» و سپس «پروفایل من» : ثبت و دیدن معرفی‌نامه.
۱۳) «حقیقت یا جرئت» : پرسش یا چالش بی‌خطر.
۱۴) «انتخاب کن چای یا قهوه» : انتخاب تصادفی؛ گزینه‌ها را با «یا» جدا کنید.
۱۵) «سنگ»، «کاغذ» یا «قیچی» : بازی با یحیوی.
۱۶) «معما» و «مسابقه اطلاعات عمومی» : پرسش و پاسخ؛ جواب را در پیام بعدی بنویسید.
۱۷) «امتیاز من» و «جدول امتیاز» : امتیاز فعالیت و رتبه‌بندی.
۱۸) «یادآوری ۱۰ دقیقه دیگر جلسه» : یادآوری گروهی؛ ساعت نیز قابل استفاده است.
۱۹) «ثبت خاطره متن» و «خاطرات گروه» : دفتر خاطرات جمعی.
۲۰) «مناسبت» و «جمله روز» : پیام و حکمت روزانه.

ده قابلیت تازه:
۲۱) «تاس» یا «تاس ۲۰» : پرتاب تاس با تعداد وجه دلخواه از ۲ تا ۱۰۰.
۲۲) «شیر یا خط» : پرتاب سکه.
۲۳) «قرعه کشی علی | رضا | سارا» : انتخاب تصادفی یک گزینه؛ «قرعه کشی از اعضا» : انتخاب از اعضای فعال ثبت‌شده.
۲۴) «تیم بندی علی | رضا | سارا | مریم» : تقسیم تصادفی افراد به دو تیم.
۲۵) «فال یحیوی» : دریافت یک فال طنزآمیز و کاملاً ساختگی.
۲۶) «شروع داستان»؛ سپس «ادامه داستان متن» و «داستان گروه» : ساخت داستان اشتراکی.
۲۷) «پیشنهاد ناشناس متن» و «آخرین پیشنهادها» : ثبت و نمایش پیشنهادهای گروه.
۲۸) «چالش روز» و پس از انجامش «انجام دادم» : دریافت چالش و پنج امتیاز روزانه.
۲۹) «زنجیره کلمات»؛ سپس هر نفر کلمه‌ای بگوید که با حرف آخر کلمهٔ قبلی شروع شود؛ برای توقف: «پایان زنجیره»، «توقف زنجیره» یا «استاپ».
۳۰) «هدف گروه ۵۰۰» و «وضعیت هدف» : تعیین و مشاهدهٔ هدف تعداد پیام‌های گروه.

برای لغو بازی جاری: «پایان بازی».
تذکر دیوان: لقب‌ها شوخی‌اند؛ توهین، افشای اطلاعات خصوصی و مزاحمت برای اعضا در مرام یحیوی جایی ندارد."""

JOKES = [
    "یه روز بادمجون رفت دکتر. دکتر گفت چی شده؟ گفت احساس می‌کنم سرخ شدم!",
    "به سماور گفتن چرا همیشه جوش می‌زنی؟ گفت از دست این جامعه به نقطهٔ جوش رسیدم.",
    "چرا کتاب ریاضی ناراحت بود؟ چون پر از مسئله بود و هیچ‌کس هم حلش نمی‌کرد.",
    "گوجه به دوستش گفت بیا بریم. گفت کجا؟ گفت آب‌گوجه‌گیری؛ آینده‌مون اونجاست.",
    "جناب یحیوی فرمودند: سکوت طلاست، ولی من ترجیح می‌دهم با نقره معامله کنم؛ بازار طلا بی‌ثبات است.",
    "از دمپایی پرسیدند هدفت در زندگی چیست؟ گفت رسیدن به پایگاه اجتماعی مناسب.",
    "خیارشور چرا وارد سیاست نشد؟ چون از همان ابتدا درگیر ترشی اوضاع بود.",
    "قوری به سماور گفت: تو فقط آب را گرم می‌کنی؛ من به زندگی رنگ می‌دهم. سماور گفت: بدون من تو فقط یک ظرف سردرگمی.",
    "به ساعت گفتند چرا عجله داری؟ گفت وقت ندارم توضیح بدهم.",
    "جوراب گمشده در مصاحبه گفت: من دنبال هویت مستقل خودم هستم، نه جفت‌شدن اجباری.",
    "بادمجان از آینه پرسید: من واقعاً این‌قدر براقم؟ آینه گفت: نه، روغن روی صورته.",
    "کتاب تاریخ به تقویم گفت: تو هر سال تکرار می‌شی؛ من حداقل اتفاقات تازه دارم.",
    "چرا کامپیوتر چای نمی‌خورد؟ چون از هنگ‌کردن می‌ترسید.",
    "یک قاشق استعفا داد؛ گفت دیگر تحمل هم‌زدن اوضاع را ندارم.",
    "به یحیوی گفتند چرا یک چشم داری؟ گفت برای دیدن حقیقت کافی است؛ برای دیدن قیمت‌ها دو چشم هم کم است.",
    "نیمرو به املت گفت: تو زیادی پیچیده‌ای؛ من ترجیح می‌دهم ساده و زرده‌محور باشم.",
    "یخچال از فریزر شکایت کرد: همیشه سرد برخورد می‌کنی.",
    "به ماست گفتند چرا ترش شدی؟ گفت از بس در جامعه شیرین‌زبانی دیدم.",
    "مداد گفت من آینده‌ام روشن است؛ پاک‌کن گفت تا وقتی من هستم هیچ‌چیز قطعی نیست.",
    "سماور به کتری گفت: تو هنوز در ابتدای راهی؛ من سال‌هاست در فشارم.",
    "هندوانه وارد کتابخانه شد؛ کتابدار گفت اینجا جای سکوت است. گفت نگران نباشید، من از بیرون هم پر سر و صدا نیستم.",
    "چرا پله‌ها اهل بحث نیستند؟ چون همیشه کوتاه می‌آیند.",
    "به بالش گفتند شغل آینده‌ات چیست؟ گفت مشاور خواب و رؤیا؛ ولی فعلاً زیر فشارم.",
    "قلم از کاغذ پرسید: رابطه‌مان چیست؟ کاغذ گفت فعلاً چیزی بین ما نوشته نشده.",
    "یحیوی به آینه گفت: حقیقت را بگو. آینه گفت: اول خودت را معرفی کن، من فقط تصویر می‌دهم.",
    "یک لیمو به دیگری گفت: زندگی را سخت نگیر؛ ما ذاتاً ترشیم.",
    "به پنکه گفتند چرا دور خودت می‌چرخی؟ گفت دارم دنبال راه خروج از این وضعیت می‌گردم.",
    "کتاب آشپزی را باز کردند؛ همهٔ دستورها حاضر بودند، جز دستورِ زندگی.",
    "به چای گفتند چرا دیر دم کشیدی؟ گفت داشتم به عمق وجودم فکر می‌کردم.",
    "دمپایی در انتخابات شرکت کرد؛ شعارش این بود: هر قدم، یک وعده؛ هر وعده، یک قدم عقب‌تر!"
]

TITLES = [
    "وزیر اعظم بادمجان‌شناسی", "سلطان دیالکتیک سماور", "پروفسور ارشد امور نامربوط",
    "مستشار عالی‌رتبه دمپایی", "نگهبان اسرار خیارشور", "فیلسوف اعظم نیمرو",
    "دبیرکل سکوت‌های معنادار", "بازرس عالی قوری و متعلقات", "رئیس ستاد هماهنگی جوراب‌های گمشده",
    "سفیر کبیر چای و تمدن", "فرمانده عالی کشوی قاشق‌ها", "محقق ارشد حیات بادمجان",
    "قاضی‌القضات دعوای کتری و سماور", "مدیرکل امور ماست‌های مشکوک", "مشاور راهبردی هندوانه",
    "صدر اعظم سیب‌زمینی‌های پخته", "وزیر موقت امور بالش", "رئیس شورای عالی پفک‌شناسی",
    "دبیر کل سازمان جهانی دمپایی", "استاد ممتاز فلسفهٔ یخچال", "حافظ‌الاسرار قاشق چای‌خوری",
    "فرمانروای بلامنازع زرده", "مفتش کل سکوت و سر و صدا", "معمار ارشد تمدن ترشیجات",
    "رئیس ادارهٔ امور بی‌ربط", "سخنگوی رسمی قابلمه‌ها", "پژوهشگر ارشد ابرهای داخل سماور",
    "امین دفتر خاطرات پیاز", "سردار سپاه بالش‌های خسته", "ناظر عالی‌رتبهٔ نظم کیهانی"
]

RIDDLES = [
    ("آن چیست که هرچه از آن برداری بزرگ‌تر می‌شود؟", "چاله"),
    ("چه چیزی دندان دارد ولی غذا نمی‌خورد؟", "شانه"),
    ("چه چیزی همیشه می‌آید ولی هیچ‌وقت نمی‌رسد؟", "فردا"),
    ("چه چیزی کلید دارد اما قفل باز نمی‌کند؟", "پیانو"),
    ("چه چیزی دست دارد اما چیزی را نمی‌گیرد؟", "ساعت"),
    ("چه چیزی هرچه خشک کند، خودش خیس‌تر می‌شود؟", "حوله"),
    ("چه چیزی بالا می‌رود اما پایین نمی‌آید؟", "سن"),
    ("چه چیزی شهر دارد اما خانه ندارد، رود دارد اما آب ندارد؟", "نقشه"),
    ("چه چیزی مال توست اما دیگران بیشتر از تو از آن استفاده می‌کنند؟", "نام"),
    ("چه چیزی بدون پا سفر می‌کند و بدون دهان خبر می‌دهد؟", "نامه"),
    ("چه چیزی پر از سوراخ است اما آب را نگه می‌دارد؟", "اسفنج"),
    ("چه چیزی هر روز جلوی توست ولی نمی‌توانی آن را ببینی؟", "آینده"),
    ("چه چیزی با شکستن آن می‌توانی از آن استفاده کنی؟", "تخم مرغ"),
    ("چه چیزی هرچه بیشتر باشد، کمتر می‌بینی؟", "تاریکی"),
    ("چه چیزی گردن دارد اما سر ندارد؟", "بطری"),
    ("چه چیزی برگ دارد اما درخت نیست؟", "کتاب"),
    ("چه چیزی می‌دود اما پا ندارد؟", "آب"),
    ("چه چیزی می‌خوابد اما تخت ندارد؟", "رود"),
    ("چه چیزی می‌تواند اتاق را پر کند ولی جا نمی‌گیرد؟", "نور"),
    ("چه چیزی یک چشم دارد اما نمی‌بیند؟", "سوزن"),
    ("چه چیزی هرچه بیشتر از آن برداری، کمتر می‌شود؟", "عمر"),
    ("چه چیزی صدای تو را تکرار می‌کند اما زبان ندارد؟", "پژواک"),
    ("چه چیزی همیشه همراه توست اما در تاریکی ناپدید می‌شود؟", "سایه"),
    ("چه چیزی بدون بال پرواز می‌کند؟", "زمان"),
    ("چه چیزی می‌شکند اما صدایی ندارد؟", "قول")
]

WORDS = ["سماور", "بادمجان", "خیارشور", "دمپایی", "هندوانه", "قوری", "کتاب", "پنجره", "مداد", "باران", "آسمان", "چراغ", "دوچرخه", "آینه", "پرتقال", "انار", "دریا", "کوه", "ستاره", "فنجان", "بالش", "گلدان", "پروانه", "مدرسه", "آفتاب", "نقاشی", "کامپیوتر", "ماست", "قاشق", "زرافه"]

TRIVIA = [
    ("بزرگ‌ترین سیارهٔ منظومهٔ شمسی کدام است؟", "مشتری"),
    ("پایتخت ژاپن چیست؟", "توکیو"),
    ("نویسندهٔ شاهنامه کیست؟", "فردوسی"),
    ("عدد پی تقریباً چند است؟", "۳٫۱۴"),
    ("کدام سیاره به سیارهٔ سرخ معروف است؟", "مریخ"),
    ("بزرگ‌ترین اقیانوس زمین کدام است؟", "آرام"),
    ("نماد شیمیایی طلا چیست؟", "au"),
    ("کدام گاز بیشترین سهم را در هوای زمین دارد؟", "نیتروژن"),
    ("پایتخت ایتالیا چیست؟", "رم"),
    ("کدام جانور به‌عنوان بزرگ‌ترین پستاندار شناخته می‌شود؟", "نهنگ آبی"),
    ("سیاره‌ای که حلقه‌های بسیار مشهور دارد کدام است؟", "زحل"),
    ("نویسندهٔ گلستان و بوستان کیست؟", "سعدی"),
    ("واحد اندازه‌گیری شدت جریان برق چیست؟", "آمپر"),
    ("کدام قاره از همه بزرگ‌تر است؟", "آسیا"),
    ("نزدیک‌ترین ستاره به زمین چیست؟", "خورشید"),
    ("پایتخت مصر چیست؟", "قاهره"),
    ("کدام اندام خون را در بدن پمپاژ می‌کند؟", "قلب"),
    ("فرمول شیمیایی آب چیست؟", "h2o"),
    ("کدام فلز در دمای اتاق مایع است؟", "جیوه"),
    ("کدام دانشمند نظریهٔ نسبیت را ارائه کرد؟", "اینشتین"),
    ("بزرگ‌ترین قارهٔ جهان از نظر مساحت چیست؟", "آسیا"),
    ("پایتخت ترکیه چیست؟", "آنکارا"),
    ("کدام سیاره به زمین نزدیک‌ترین اندازه را دارد؟", "زهره"),
    ("واحد اندازه‌گیری نیرو چیست؟", "نیوتن"),
    ("کدام بخش گیاه بیشتر عمل فتوسنتز را انجام می‌دهد؟", "برگ"),
    ("رنگ حاصل از ترکیب آبی و زرد چیست؟", "سبز"),
    ("کدام پرنده نماد صلح شناخته می‌شود؟", "کبوتر"),
    ("پایتخت کانادا چیست؟", "اتاوا"),
    ("کدام گاز برای تنفس انسان ضروری است؟", "اکسیژن"),
    ("سریع‌ترین جانور خشکی کدام است؟", "یوزپلنگ")
]

TRUTHS = [
    "حقیقت: آخرین باری که از ته دل خندیدی، چه زمانی بود؟",
    "حقیقت: چه مهارتی را دوست داری یاد بگیری؟",
    "جرئت: یک جملهٔ کاملاً رسمی دربارهٔ یک قاشق بنویس.",
    "جرئت: از یک عضو گروه بابت یک کار خوب تشکر کن.",
    "جرئت: در یک جمله از یحیوی تعریف کن؛ مبالغه آزاد است.",
    "حقیقت: کدام عادت کوچک روزت را بهتر می‌کند؟",
    "حقیقت: اگر یک روز آزاد کامل داشتی، چه می‌کردی؟",
    "جرئت: اسم سه خوراکی را طوری بگو که انگار نام سه دانشمندند.",
    "حقیقت: چه موضوعی را می‌توانی ساعت‌ها درباره‌اش حرف بزنی؟",
    "جرئت: برای دمپایی یک شعار انتخاباتی بساز.",
    "حقیقت: آخرین چیزی که یاد گرفتی چه بود؟",
    "حقیقت: ترجیح می‌دهی در چه کاری حرفه‌ای شوی؟",
    "جرئت: یک خبر فوری دربارهٔ شورش قاشق‌ها اعلام کن.",
    "حقیقت: چه چیزی بیشتر از همه تمرکزت را به هم می‌زند؟",
    "جرئت: یک تعریف محترمانه و واقعی از نفر بعدی بنویس.",
    "حقیقت: اگر می‌توانستی یک قانون عجیب وضع کنی، چه بود؟",
    "حقیقت: کدام فیلم یا کتاب را دوباره تجربه می‌کنی؟",
    "جرئت: یک جملهٔ انگیزشی برای یک سیب‌زمینی بگو.",
    "حقیقت: از چه موفقیت کوچکی خوشحال شدی؟",
    "جرئت: در سه کلمه وضعیت فعلی گروه را توصیف کن.",
    "حقیقت: چه چیزی را دوست داری دیگران درباره‌ات بدانند؟",
    "جرئت: برای یحیوی یک عنوان دانشگاهی تازه اختراع کن.",
    "حقیقت: صبح‌ها بیشتر اهل برنامه‌ای یا بداهه‌کاری؟",
    "جرئت: یک جمله بساز که در آن سماور، ماه و هندوانه حضور داشته باشند."
]

QUOTES = [
    "حکمت امروز: هر سکوتی نشانهٔ دانایی نیست؛ گاهی طرف هنوز سؤال را نشنیده است.",
    "اگر راه را گم کردی، ابتدا مطمئن شو که اصلاً مقصدی داشته‌ای.",
    "چای هرچه سردتر شود، فلسفهٔ سماور عمیق‌تر می‌گردد.",
    "گاهی بهترین پاسخ، یک لیوان آب و پنج دقیقه فکر نکردن است.",
    "آدم عاقل پیش از قضاوت، هر دو طرف ماجرا را می‌شنود؛ آدم عجول فقط صدای خودش را.",
    "قرار نیست همه‌چیز امروز حل شود؛ حتی رشتهٔ هندزفری هم زمان می‌خواهد.",
    "نظم یعنی هرچیز سر جای خودش باشد؛ حتی بهانه‌ها.",
    "اگر چیزی ارزش شروع‌کردن دارد، ارزش تمرین‌کردن هم دارد.",
    "دانایی با پرسیدن آغاز می‌شود و با پذیرفتن اشتباه ادامه پیدا می‌کند.",
    "گاهی یک قدم کوچک از ده نقشهٔ بزرگ جلوتر است.",
    "هرکس برای خودش فلسفه‌ای دارد؛ یحیوی برای قوری هم فلسفه دارد.",
    "بهترین بحث آن است که پس از پایانش، احترام دو طرف بیشتر شده باشد.",
    "هیچ برنامه‌ای با نگاه‌کردن به آن اجرا نمی‌شود؛ حتی برنامهٔ چای.",
    "اشتباه، پایان راه نیست؛ گاهی فقط تابلوِ تغییر مسیر است.",
    "وقت را نمی‌توان ذخیره کرد؛ اما می‌توان بیهوده خرجش نکرد.",
    "فکر بزرگ، از سؤال ساده نمی‌ترسد.",
    "آرامش همیشه در سکوت نیست؛ گاهی در خاموش‌کردن اعلان‌هاست.",
    "هرچه بیشتر یاد می‌گیریم، بهتر می‌فهمیم چه چیزهایی را نمی‌دانیم.",
    "به جای کامل‌بودن، پیوسته بهتر شو؛ حتی سماور هم یک‌باره جوش نمی‌آید.",
    "اعتماد با حرف ساخته نمی‌شود؛ با رفتارهای کوچک و تکرارشونده ساخته می‌شود.",
    "اگر همه موافق‌اند، شاید هنوز سؤال درستی مطرح نشده باشد.",
    "یک روز خوب لزوماً بی‌مشکل نیست؛ روزی است که از پس مشکلاتش برآمده‌ای.",
    "شوخی وقتی ارزشمند است که کسی را کوچک نکند.",
    "پیشرفت آهسته هم پیشرفت است؛ فقط نباید آن را با توقف اشتباه گرفت.",
    "در زندگی، گاهی لازم است به جای جواب‌دادن، بهتر گوش بدهیم."
]

SEASONAL = [
    "دیوان یحیوی برای شما روزی آرام، دل خوش و چای به‌اندازهٔ کافی داغ آرزو می‌کند.",
    "پیام مناسبتی دیوان: مناسبت‌ها بهانه‌اند؛ احترام و مهربانی باید برنامهٔ روزانه باشند.",
    "از طرف جناب یحیوی: ایام بر شما مبارک؛ باشد که مشکلاتتان کمتر از تعداد تارهای ریش بنده باشد.",
    "دیوان یحیوی فرا رسیدن این روز را تبریک می‌گوید و برایتان خبرهای خوب آرزو می‌کند.",
    "امروز را با حوصله، لبخند و اندکی احتیاط در مصرف خیارشور آغاز کنید.",
    "باشد که در روزهای پیش رو، دل‌ها آرام و کارها روبه‌راه باشند.",
    "از سوی دفتر تشریفات یحیوی، برای همهٔ شما سلامتی و روزگاری خوش آرزو می‌شود.",
    "مناسبت امروز یادآور این است که مهربانی تاریخ انقضا ندارد.",
    "روزتان مبارک؛ چای‌تان تازه‌دم و اینترنت‌تان پایدار باد.",
    "دیوان یحیوی برای شما روزی پر از اتفاق‌های خوب و دور از حاشیه آرزو دارد.",
    "امید که سهم امروزتان از دنیا، آرامش و خبرهای خوش باشد.",
    "در این روز فرخنده، سبیل دیوان به نشانهٔ احترام اندکی خم می‌شود.",
    "روزگار بر وفق مراد و قوری‌ها همیشه پرآب باد.",
    "این مناسبت را بهانه‌ای برای قدردانی از آدم‌های خوب اطرافتان قرار دهید.",
    "از طرف یحیوی: شادی شما، تنها آماری است که دیوان از افزایشش خسته نمی‌شود.",
    "برای همهٔ اعضای گروه روزی خوش، گفت‌وگویی محترمانه و خنده‌ای سالم آرزو می‌کنیم.",
    "باشد که امروز یک قدم به هدف‌های خوبتان نزدیک‌تر شوید.",
    "دیوان یحیوی اعلام می‌دارد که امروز، روز مناسبی برای مهربان‌تر بودن است.",
    "روزتان روشن؛ حتی اگر هوا ابری باشد و سماور در مرخصی.",
    "تبریکات رسمی دیوان همراه با مهر، احترام و یک استکان چای تقدیم می‌شود."
]

FORTUNES = [
    "فال یحیوی: کاری که عقب انداخته‌ای با یک قدم کوچک شروع می‌شود؛ لازم نیست اول وزیر شوی.",
    "فال یحیوی: به‌زودی با انتخابی روبه‌رو می‌شوی؛ گزینه‌ای را بردار که بعداً مجبور نباشی برایش رساله بنویسی.",
    "فال یحیوی: امروز زمان خوبی برای مرتب‌کردن یک گوشه از زندگی است؛ حتی کشوی قاشق‌ها.",
    "فال یحیوی: یک گفت‌وگوی صادقانه می‌تواند سوءتفاهمی قدیمی را کم‌رنگ کند.",
    "فال یحیوی: فرصت تازه‌ای با تمرین و پیگیری بهتر می‌شود؛ فال به‌تنهایی کاری انجام نمی‌دهد.",
    "فال یحیوی: امروز از مقایسه فاصله بگیر و مسیر خودت را بررسی کن.",
    "فال یحیوی: خبری خوب ممکن است از جایی معمولی برسد؛ پیام‌هایت را بخوان، اما نه هر پنج ثانیه.",
    "فال یحیوی: برای تصمیم مهم عجله نکن؛ حتی سماور هم پیش از جوشیدن گرم می‌شود.",
    "فال یحیوی: یک کار ناتمام منتظر توجه توست. پرونده‌اش را از بایگانی بیرون بکش.",
    "فال یحیوی: امروز فرصت مناسبی برای یادگرفتن چیزی تازه است.",
    "فال یحیوی: اگر راهی بسته شد، پیش از ناامیدی مسیرهای دیگر را بررسی کن.",
    "فال یحیوی: یک تشکر ساده می‌تواند روز کسی را بهتر کند.",
    "فال یحیوی: مراقب قول‌هایی باش که به خودت می‌دهی؛ آن‌ها هم اعتبار دارند.",
    "فال یحیوی: موفقیت امروز شاید کوچک باشد، اما کوچک‌بودن با بی‌ارزش‌بودن فرق دارد.",
    "فال یحیوی: وقت آن رسیده که از یک اشتباه، نکته‌ای کاربردی استخراج کنی.",
    "فال یحیوی: جواب بعضی سؤال‌ها با کمی استراحت روشن‌تر می‌شود.",
    "فال یحیوی: امروز یک کار را کامل کن، به‌جای آنکه پنج کار را نیمه‌کاره رها کنی.",
    "فال یحیوی: دوستی خوب با شنیدن و احترام زنده می‌ماند.",
    "فال یحیوی: ممکن است ایده‌ای ساده، بهترین راه‌حل امروزت باشد.",
    "فال یحیوی: از پرسیدن نترس؛ پرسش دقیق نصف حل مسئله است.",
    "فال یحیوی: برنامه‌ها را سبک و قابل اجرا نگه دار؛ فهرست آرزوها جای برنامه را نمی‌گیرد.",
    "فال یحیوی: امروز برای یک قدم بیرون از منطقهٔ راحتی مناسب است، نه برای شیرجه در اقیانوس.",
    "فال یحیوی: به‌زودی بابت صبری که به خرج داده‌ای، نتیجه‌ای کوچک می‌بینی.",
    "فال یحیوی: با خودت منصف باش؛ رشد، مسابقهٔ سرعت نیست.",
    "فال یحیوی: قوری می‌گوید اول آب را بجوشان، بعد دربارهٔ آینده تصمیم بگیر."
]

DAILY_CHALLENGES = [
    "امروز یک نکتهٔ تازه یاد بگیر و در یک جمله برای گروه بنویس.",
    "از یک نفر بابت کمک یا رفتار خوبش تشکر کن.",
    "یک وسیلهٔ اطرافت را مرتب کن و از نتیجه‌اش راضی باش.",
    "یک سؤال جالب بپرس که جوابش را واقعاً نمی‌دانی.",
    "یک جملهٔ بامزه دربارهٔ قوری یا سماور بساز.",
    "پنج دقیقه روی کاری تمرکز کن که مدام عقبش می‌اندازی.",
    "یک خاطرهٔ خوش و کوتاه از این هفته تعریف کن.",
    "یک حقیقت علمی جالب پیدا کن و با گروه به اشتراک بگذار.",
    "امروز در یک گفت‌وگو، بیشتر گوش بده و کمتر وسط حرف بپر.",
    "یک هدف کوچک برای فردا مشخص کن.",
    "یک تعریف محترمانه و واقعی از یکی از اعضای گروه بگو.",
    "یک کلمهٔ فارسی کمتر استفاده‌شده پیدا کن و معنایش را بگو.",
    "یک ایده برای بهترشدن گروه مطرح کن.",
    "یک معمای تازه برای اعضای گروه طرح کن.",
    "یک کار ناتمام کوچک را به پایان برسان.",
    "یک جمله با سه واژهٔ «سماور»، «ماه» و «بادمجان» بساز.",
    "یک کتاب، فیلم یا بازی خوب معرفی کن و دلیلش را بگو.",
    "امروز قبل از ارسال یک پیام تند، یک بار دیگر آن را بخوان.",
    "یک مهارت را که دوست داری یاد بگیری نام ببر.",
    "یک خاطرهٔ کوتاه خنده‌دار تعریف کن، بدون اینکه کسی را مسخره کنی.",
    "یک سؤال اطلاعات عمومی از گروه بپرس.",
    "یک نکتهٔ کاربردی دربارهٔ موبایل یا کامپیوتر آموزش بده.",
    "برای یک مشکل روزمره، یک راه‌حل خلاقانه پیشنهاد کن.",
    "یک دقیقه به برنامهٔ فردایت فکر کن و فقط مهم‌ترین کار را انتخاب کن.",
    "امروز یک کار خوب انجام بده، حتی اگر کسی متوجه نشود."
]

YAHYAVI_LINES = [
    "بله؟ یک چشمم به شماست و چشم دیگرم درگیر مسائل هستی‌شناسی است.",
    "احضار شدم؟ امیدوارم موضوع مربوط به بادمجان نباشد.",
    "حاضر هستم. سبیل من آماده و ریش من در حالت تأمل است.",
    "سخن بگویید؛ دیوان امور غیرضروری امروز تا اطلاع ثانوی دایر است.",
    "بنده شنونده‌ام؛ البته اگر بحث به قوری برسد، به سخنران تبدیل می‌شوم.",
    "درود بر شما. صورت‌جلسه را بنویسید؛ حافظهٔ ریشم محدود است.",
    "یک لحظه سکوت؛ باید با سبیل مشورت کنم.",
    "حضور بنده ثبت شد. لطفاً از ازدحام در راهروی فلسفه خودداری کنید.",
    "چه خبر است؟ آیا باز هم دمپایی‌ها اعلام استقلال کرده‌اند؟",
    "بفرمایید. امروز پاسخ‌ها با چاشنی منطق و اندکی خیارشور ارائه می‌شوند.",
    "صدایم کردید؟ گوشم سالم است؛ فقط گاهی افکارم در ترافیک می‌مانند.",
    "اینجانب آمادهٔ حل مسائل هستم؛ به‌جز مسائل حل‌نشدهٔ کتاب ریاضی.",
    "حاضر شدم تا سطح گفت‌وگو را بالا ببرم؛ یا دست‌کم سماور را.",
    "لطفاً پرسش را واضح بفرمایید. چشم من یکی است، اما توقعات شما دو برابر.",
    "دیوان یحیوی پاسخ‌گوست؛ واحد شکایات قاشق‌ها امروز تعطیل است.",
    "در خدمتیم. موضوع را بگویید تا بی‌جهت عمیقش کنیم.",
    "بنده به‌عنوان کارشناس ارشد امور نامربوط، اعلام آمادگی می‌کنم.",
    "حضور دارم؛ لطفاً از من انتظار پاسخ کوتاه نداشته باشید.",
    "سلام بر اهل مجلس. آیا چای آماده است یا هنوز در مرحلهٔ نظریه‌ایم؟",
    "فرمان صادر فرمایید؛ البته پس از تأیید کمیتهٔ سبیل و ریش."
]


def connect():
    con = sqlite3.connect(DB, timeout=20)
    con.row_factory = sqlite3.Row
    con.executescript("""
    CREATE TABLE IF NOT EXISTS chats(
        chat_id INTEGER PRIMARY KEY,
        title TEXT,
        guide_sent INTEGER DEFAULT 0
    );
    CREATE TABLE IF NOT EXISTS users(
        chat_id INTEGER,
        user_id INTEGER,
        name TEXT,
        messages INTEGER DEFAULT 0,
        last_seen INTEGER DEFAULT 0,
        PRIMARY KEY(chat_id,user_id)
    );
    CREATE TABLE IF NOT EXISTS bios(
        chat_id INTEGER,
        user_id INTEGER,
        name TEXT,
        bio TEXT,
        PRIMARY KEY(chat_id,user_id)
    );
    CREATE TABLE IF NOT EXISTS reactions(
        chat_id INTEGER,
        trigger TEXT,
        answer TEXT,
        PRIMARY KEY(chat_id,trigger)
    );
    CREATE TABLE IF NOT EXISTS scores(
        chat_id INTEGER,
        user_id INTEGER,
        points INTEGER DEFAULT 0,
        PRIMARY KEY(chat_id,user_id)
    );
    CREATE TABLE IF NOT EXISTS reminders(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id INTEGER,
        text TEXT,
        due INTEGER,
        created_by TEXT
    );
    CREATE TABLE IF NOT EXISTS games(
        chat_id INTEGER PRIMARY KEY,
        kind TEXT,
        answer TEXT,
        question TEXT
    );
    CREATE TABLE IF NOT EXISTS polls(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id INTEGER,
        question TEXT,
        options TEXT,
        active INTEGER DEFAULT 1
    );
    CREATE TABLE IF NOT EXISTS votes(
        poll_id INTEGER,
        user_id INTEGER,
        option_no INTEGER,
        PRIMARY KEY(poll_id,user_id)
    );
    CREATE TABLE IF NOT EXISTS diary(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id INTEGER,
        user_name TEXT,
        entry TEXT,
        created_at INTEGER
    );
    CREATE TABLE IF NOT EXISTS confessions(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id INTEGER,
        entry TEXT,
        created_at INTEGER
    );
    CREATE TABLE IF NOT EXISTS user_titles(
        chat_id INTEGER,
        user_id INTEGER,
        title TEXT,
        custom INTEGER DEFAULT 0,
        PRIMARY KEY(chat_id,user_id)
    );
    CREATE TABLE IF NOT EXISTS suggestions(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id INTEGER,
        entry TEXT,
        created_at INTEGER
    );
    CREATE TABLE IF NOT EXISTS story_entries(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id INTEGER,
        user_name TEXT,
        entry TEXT,
        created_at INTEGER
    );
    CREATE TABLE IF NOT EXISTS daily_challenges(
        chat_id INTEGER,
        challenge_date TEXT,
        challenge TEXT,
        PRIMARY KEY(chat_id,challenge_date)
    );
    CREATE TABLE IF NOT EXISTS daily_claims(
        chat_id INTEGER,
        user_id INTEGER,
        challenge_date TEXT,
        PRIMARY KEY(chat_id,user_id,challenge_date)
    );
    CREATE TABLE IF NOT EXISTS word_chains(
        chat_id INTEGER PRIMARY KEY,
        last_word TEXT,
        used_words TEXT
    );
    CREATE TABLE IF NOT EXISTS group_goals(
        chat_id INTEGER PRIMARY KEY,
        target INTEGER
    );
    """)
    con.commit()
    return con


def normalize(value):
    value = str(value or "").replace("ي", "ی").replace("ك", "ک")
    value = value.replace("\u200c", " ").replace("‌", " ")
    value = re.sub(r"\s+", " ", value)
    return value.strip().lower()


def send(chat_id, text):
    if not TOKEN:
        print("Cannot send: BALE_TOKEN is missing")
        return False
    try:
        response = requests.post(
            BASE_URL + "sendMessage",
            json={"chat_id": chat_id, "text": str(text)[:4000]},
            timeout=15
        )
        data = response.json()
        if not data.get("ok"):
            print("Send API error:", data)
            return False
        return True
    except (requests.RequestException, ValueError) as exc:
        print("Send error:", exc)
        return False


def remember_chat(chat):
    con = connect()
    con.execute(
        "INSERT INTO chats(chat_id,title) VALUES(?,?) "
        "ON CONFLICT(chat_id) DO UPDATE SET title=excluded.title",
        (chat.get("id"), chat.get("title") or chat.get("first_name") or "گفتگو")
    )
    con.commit()
    row = con.execute("SELECT guide_sent FROM chats WHERE chat_id=?", (chat.get("id"),)).fetchone()
    con.close()
    return bool(row and row["guide_sent"])


def mark_guide_sent(chat_id):
    con = connect()
    con.execute("UPDATE chats SET guide_sent=1 WHERE chat_id=?", (chat_id,))
    con.commit()
    con.close()


def send_guide(chat_id):
    send(chat_id, GUIDE)
    mark_guide_sent(chat_id)


def ensure_user_title(chat_id, user_id):
    con = connect()
    row = con.execute(
        "SELECT title FROM user_titles WHERE chat_id=? AND user_id=?",
        (chat_id, user_id)
    ).fetchone()
    if row:
        title = row["title"]
    else:
        title = random.choice(TITLES)
        con.execute(
            "INSERT INTO user_titles(chat_id,user_id,title,custom) VALUES(?,?,?,0)",
            (chat_id, user_id, title)
        )
        con.commit()
    con.close()
    return title


def get_user_title(chat_id, user_id):
    return ensure_user_title(chat_id, user_id)


def set_user_title(chat_id, user_id, title, custom=1):
    con = connect()
    con.execute(
        "INSERT INTO user_titles(chat_id,user_id,title,custom) VALUES(?,?,?,?) "
        "ON CONFLICT(chat_id,user_id) DO UPDATE SET title=excluded.title,custom=excluded.custom",
        (chat_id, user_id, title, custom)
    )
    con.commit()
    con.close()


def add_points(chat_id, user_id, name=None, points=1):
    """فقط امتیاز را تغییر می‌دهد؛ پیام اضافی در آمار ثبت نمی‌کند."""
    con = connect()
    con.execute(
        "INSERT INTO scores(chat_id,user_id,points) VALUES(?,?,?) "
        "ON CONFLICT(chat_id,user_id) DO UPDATE SET points=points+excluded.points",
        (chat_id, user_id, points)
    )
    con.commit()
    con.close()


def record_activity(chat_id, user_id, name):
    """هر پیام واقعی کاربر را یک‌بار در آمار و امتیاز پایه ثبت می‌کند."""
    now = int(time.time())
    con = connect()
    con.execute(
        "INSERT INTO users(chat_id,user_id,name,messages,last_seen) VALUES(?,?,?,1,?) "
        "ON CONFLICT(chat_id,user_id) DO UPDATE SET "
        "name=excluded.name,messages=messages+1,last_seen=excluded.last_seen",
        (chat_id, user_id, name, now)
    )
    con.execute(
        "INSERT INTO scores(chat_id,user_id,points) VALUES(?,?,1) "
        "ON CONFLICT(chat_id,user_id) DO UPDATE SET points=points+1",
        (chat_id, user_id)
    )
    con.commit()
    con.close()


def save_reaction(chat_id, trigger, answer):
    con = connect()
    con.execute("INSERT OR REPLACE INTO reactions VALUES(?,?,?)",
                (chat_id, normalize(trigger), answer[:300]))
    con.commit()
    con.close()


def delete_reaction(chat_id, trigger):
    con = connect()
    cur = con.execute("DELETE FROM reactions WHERE chat_id=? AND trigger=?",
                      (chat_id, normalize(trigger)))
    con.commit()
    deleted = cur.rowcount
    con.close()
    return deleted > 0


def get_reaction(chat_id, message):
    con = connect()
    rows = con.execute("SELECT trigger,answer FROM reactions WHERE chat_id=?", (chat_id,)).fetchall()
    con.close()
    normalized = normalize(message)
    for row in rows:
        if row["trigger"] and row["trigger"] in normalized:
            return row["answer"]
    return None


def set_game(chat_id, kind, answer, question=""):
    con = connect()
    con.execute("INSERT OR REPLACE INTO games VALUES(?,?,?,?)",
                (chat_id, kind, normalize(answer), question))
    con.commit()
    con.close()


def get_game(chat_id):
    con = connect()
    row = con.execute("SELECT kind,answer,question FROM games WHERE chat_id=?", (chat_id,)).fetchone()
    con.close()
    return row


def clear_game(chat_id):
    con = connect()
    con.execute("DELETE FROM games WHERE chat_id=?", (chat_id,))
    con.commit()
    con.close()


def process_reminders():
    now = int(time.time())
    con = connect()
    rows = con.execute("SELECT id,chat_id,text,created_by FROM reminders WHERE due<=?", (now,)).fetchall()
    for row in rows:
        send(row["chat_id"], f"⏰ یادآوری دیوان یحیوی:\n{row['text']}\nثبت‌کننده: {row['created_by']}")
        con.execute("DELETE FROM reminders WHERE id=?", (row["id"],))
    con.commit()
    con.close()


def parse_minutes(text):
    match = re.search(r"یادآوری\s+(\d+)\s*(دقیقه|ساعت)\s+دیگر\s+(.+)", text)
    if not match:
        return None
    amount = int(match.group(1))
    unit = match.group(2)
    note = match.group(3).strip()
    if amount < 1 or amount > 10080 or not note:
        return None
    seconds = amount * (60 if unit == "دقیقه" else 3600)
    return seconds, note


def safe_public_text(text):
    text = text.strip()
    if len(text) < 3 or len(text) > 500:
        return False
    if re.search(r"(https?://|www\.|@\w+|\b\d{10,}\b)", text, re.I):
        return False
    return True


def start_poll(chat_id, text):
    parts = [part.strip() for part in text.split("|")]
    if len(parts) < 3 or len(parts) > 7 or not parts[0]:
        return "ساختار درست: نظرسنجی سؤال | گزینه اول | گزینه دوم"
    question, options = parts[0], parts[1:]
    if any(not option for option in options) or len(question) > 180 or any(len(x) > 100 for x in options):
        return "پرسش یا گزینه‌ها ناقص‌اند یا بیش از حد طولانی‌اند."
    con = connect()
    con.execute("UPDATE polls SET active=0 WHERE chat_id=? AND active=1", (chat_id,))
    cur = con.execute("INSERT INTO polls(chat_id,question,options) VALUES(?,?,?)",
                      (chat_id, question[:180], "\n".join(options)))
    poll_id = cur.lastrowid
    con.commit()
    con.close()
    menu = "\n".join(f"{i+1}) {option}" for i, option in enumerate(options))
    return f"📊 نظرسنجی شمارهٔ {poll_id}\n{question}\n{menu}\nبرای رأی دادن بنویسید: رای ۱"


def cast_vote(chat_id, user_id, text):
    match = re.fullmatch(r"رای\s*(\d+)", normalize(text))
    if not match:
        return None
    choice = int(match.group(1))
    con = connect()
    poll = con.execute(
        "SELECT id,options FROM polls WHERE chat_id=? AND active=1 ORDER BY id DESC LIMIT 1",
        (chat_id,)
    ).fetchone()
    if not poll:
        con.close()
        return "در حال حاضر نظرسنجی فعالی وجود ندارد."
    options = poll["options"].split("\n")
    if choice < 1 or choice > len(options):
        con.close()
        return f"شمارهٔ گزینه باید بین ۱ تا {len(options)} باشد."
    con.execute("INSERT OR REPLACE INTO votes VALUES(?,?,?)", (poll["id"], user_id, choice))
    con.commit()
    con.close()
    return "رأی شما در صندوق دیوان ثبت شد."


def handle_new_members(message):
    chat_id = message.get("chat", {}).get("id")
    for member in message.get("new_chat_members", []):
        if member.get("is_bot") or not member.get("id"):
            continue
        name = member.get("first_name", "میهمان تازه‌وارد")
        title = ensure_user_title(chat_id, member["id"])
        send(chat_id, f"به نام نظم و انضباط دیوان! ورود {name} گرامی را خوشامد می‌گوییم. لقب دیوانی شما از این لحظه «{title}» است. برای آشنایی با اختیارات اینجانب، عبارت «راهنما» را بنویسید.")


def daily_challenge_for(chat_id):
    today = datetime.now().strftime("%Y-%m-%d")
    con = connect()
    row = con.execute(
        "SELECT challenge FROM daily_challenges WHERE chat_id=? AND challenge_date=?",
        (chat_id, today)
    ).fetchone()
    if row:
        challenge = row["challenge"]
    else:
        challenge = random.choice(DAILY_CHALLENGES)
        con.execute("INSERT INTO daily_challenges(chat_id,challenge_date,challenge) VALUES(?,?,?)",
                    (chat_id, today, challenge))
        con.commit()
    con.close()
    return today, challenge


def claim_daily_challenge(chat_id, user_id):
    today, _ = daily_challenge_for(chat_id)
    con = connect()
    cur = con.execute(
        "INSERT OR IGNORE INTO daily_claims(chat_id,user_id,challenge_date) VALUES(?,?,?)",
        (chat_id, user_id, today)
    )
    con.commit()
    claimed = cur.rowcount == 1
    con.close()
    return claimed


def clean_word(text):
    text = normalize(text)
    return re.sub(r"[^\wآ-ی]", "", text).strip()


def start_word_chain(chat_id):
    con = connect()
    con.execute("INSERT OR REPLACE INTO word_chains(chat_id,last_word,used_words) VALUES(?,?,?)",
                (chat_id, "", ""))
    con.commit()
    con.close()


def process_word_chain(chat_id, text, user_name, user_id):
    # اول بررسی کن زنجیره واقعاً فعال است؛ پیام‌های عادی نباید اعتبارسنجی شوند.
    con = connect()
    row = con.execute(
        "SELECT last_word,used_words FROM word_chains WHERE chat_id=?",
        (chat_id,)
    ).fetchone()
    if not row:
        con.close()
        return False

    word = clean_word(text)
    if len(word) < 2 or len(word) > 30:
        con.close()
        send(chat_id, "در زنجیرهٔ کلمات، واژه باید بین ۲ تا ۳۰ حرف داشته باشد.")
        return True
    used = set(filter(None, row["used_words"].split("\n")))
    last_word = row["last_word"]
    if word in used:
        con.close()
        send(chat_id, "این کلمه قبلاً در زنجیره آمده؛ دیوان حافظه دارد، برخلاف بعضی وزیران.")
        return True
    if last_word and word[0] != last_word[-1]:
        con.close()
        send(chat_id, f"کلمه باید با «{last_word[-1]}» شروع شود. دوباره تلاش کن.")
        return True
    used.add(word)
    con.execute("UPDATE word_chains SET last_word=?,used_words=? WHERE chat_id=?",
                (word, "\n".join(sorted(used)), chat_id))
    con.commit()
    con.close()
    add_points(chat_id, user_id, user_name, 2)
    send(chat_id, f"ثبت شد، {user_name}! «{word}» پذیرفته شد؛ ۲ امتیاز گرفتی. کلمهٔ بعدی با «{word[-1]}» شروع شود.")
    return True


def handle(message):
    chat = message.get("chat", {})
    sender = message.get("from", {})
    chat_id = chat.get("id")
    user_id = sender.get("id")
    raw_text = (message.get("text") or "").strip()

    if not chat_id:
        return

    remember_chat(chat)
    command = raw_text.split(maxsplit=1)[0].split("@")[0].lower() if raw_text else ""
    if command == "/start":
        send_guide(chat_id)
        return

    if normalize(raw_text) in ("راهنما", "راهنمای یحیوی"):
        send_guide(chat_id)
        return

    if message.get("new_chat_members"):
        handle_new_members(message)

    if not user_id or not raw_text or sender.get("is_bot"):
        return

    name = sender.get("first_name", "رفیق")
    t = normalize(raw_text)
    title = ensure_user_title(chat_id, user_id)

    # فعالیت و امتیاز پایه؛ پیام‌های واقعی جدا از پاداش بازی‌ها شمرده می‌شوند.
    record_activity(chat_id, user_id, name)

    if t in ("راهنما", "راهنمای یحیوی", "کمک", "چه کارهایی بلدی", "قابلیت ها"):
        send_guide(chat_id)
        return

    if "زندگی نامه یحیوی" in t:
        send(chat_id, BIO)
        return

    # شوخی و گپ
    if t in ("جوک", "یه جوک", "لطیفه"):
        send(chat_id, random.choice(JOKES))
        return

    if t in ("سلام یحیوی", "یحیوی", "آقای یحیوی", "جناب یحیوی", "حاضر یحیوی"):
        send(chat_id, random.choice(YAHYAVI_LINES))
        return

    if t in ("جمله روز", "حکمت امروز"):
        send(chat_id, random.choice(QUOTES))
        return

    if t in ("مناسبت", "پیام مناسبتی"):
        send(chat_id, random.choice(SEASONAL))
        return

    if t in ("فال یحیوی", "فال"):
        send(chat_id, random.choice(FORTUNES))
        return

    if t in ("حقیقت یا جرئت", "حقیقت", "جرئت"):
        send(chat_id, random.choice(TRUTHS))
        return

    # لقب اختصاصی و قابل تنظیم
    if t in ("لقب", "لقب من", "لقبم چیه", "لقب من چیست"):
        send(chat_id, f"{name}، لقب رسمی و اختصاصی شما در این گروه:\n«{title}»\nبرای تغییرش بنویس: تنظیم لقب عنوان دلخواه\nبرای لقب تصادفی تازه: لقب جدید")
        return

    if t == "لقب جدید":
        new_title = random.choice([x for x in TITLES if x != title] or TITLES)
        set_user_title(chat_id, user_id, new_title, 0)
        send(chat_id, f"پس از شور و مشورت با کمیتهٔ سبیل، لقب تازهٔ شما شد: «{new_title}»")
        return

    if t.startswith("تنظیم لقب "):
        custom_title = raw_text[len("تنظیم لقب "):].strip()
        if len(custom_title) < 2 or len(custom_title) > 40 or re.search(r"https?://|www\.|@", custom_title, re.I):
            send(chat_id, "لقب باید ۲ تا ۴۰ نویسه باشد و شامل لینک یا شناسهٔ کاربری نباشد.")
        else:
            set_user_title(chat_id, user_id, custom_title, 1)
            send(chat_id, f"به موجب فرمان شخصی شما، لقب دیوانی‌تان به «{custom_title}» تغییر یافت.")
        return

    if t == "حذف لقب":
        new_title = random.choice(TITLES)
        set_user_title(chat_id, user_id, new_title, 0)
        send(chat_id, f"لقب دلخواه حذف شد. لقب تازهٔ تصادفی شما: «{new_title}»")
        return

    # واکنش‌های خودکار
    if t.startswith("وقتی گفتم ") and " بگو " in t:
        rest = raw_text[len("وقتی گفتم "):]
        if " بگو " not in rest:
            send(chat_id, "قالب درست: وقتی گفتم سلام بگو درود")
            return
        trigger, answer = rest.split(" بگو ", 1)
        if len(trigger.strip()) < 2 or len(trigger) > 60 or not answer.strip() or len(answer) > 300:
            send(chat_id, "عبارت محرک باید ۲ تا ۶۰ و پاسخ حداکثر ۳۰۰ نویسه باشد.")
        else:
            save_reaction(chat_id, trigger, answer)
            send(chat_id, "به دیدهٔ منت. این فرمان در دفتر وقایع یحیوی ثبت شد.")
        return

    if t.startswith("حذف واکنش "):
        trigger = raw_text[len("حذف واکنش "):].strip()
        send(chat_id, "واکنش حذف شد." if delete_reaction(chat_id, trigger) else "چنین واکنشی در بایگانی نبود.")
        return

    # آمار گروه
    if t == "آمار گروه":
        con = connect()
        total = con.execute("SELECT COALESCE(SUM(messages),0) n FROM users WHERE chat_id=?", (chat_id,)).fetchone()["n"]
        people = con.execute("SELECT COUNT(*) n FROM users WHERE chat_id=?", (chat_id,)).fetchone()["n"]
        top = con.execute("SELECT name,messages FROM users WHERE chat_id=? ORDER BY messages DESC LIMIT 1", (chat_id,)).fetchone()
        con.close()
        leader = f"{top['name']} با {top['messages']} پیام" if top else "هنوز آماری نداریم"
        send(chat_id, f"📊 گزارش دیوان\nپیام‌های ثبت‌شده: {total}\nاعضای دارای فعالیت ثبت‌شده: {people}\nپرتلاش‌ترین عضو در آمار بات: {leader}")
        return

    # حدس کلمه
    if t in ("بازی حدس کلمه", "حدس کلمه"):
        word = random.choice(WORDS)
        set_game(chat_id, "word", word)
        send(chat_id, f"🎯 یک کلمه انتخاب کردم. موضوع: اشیاء و خوراکی‌های مورد علاقهٔ دیوان. تعداد حروف: {len(word)}\nحدس خود را بنویسید. برای انصراف: «پایان بازی»")
        return

    # اعتراف ناشناس
    if t.startswith("اعتراف ناشناس "):
        confession = raw_text[len("اعتراف ناشناس "):].strip()
        if not safe_public_text(confession):
            send(chat_id, "این متن برای انتشار مناسب نیست یا طول آن خارج از محدوده است. نام اشخاص و اطلاعات خصوصی را وارد نکن.")
        else:
            con = connect()
            con.execute("INSERT INTO confessions(chat_id,entry,created_at) VALUES(?,?,?)",
                        (chat_id, confession, int(time.time())))
            con.commit()
            con.close()
            send(chat_id, f"🎭 اعتراف ناشناس:\n«{confession}»")
        return

    # نظرسنجی
    if t.startswith("نظرسنجی "):
        send(chat_id, start_poll(chat_id, raw_text[len("نظرسنجی "):]))
        return

    if re.fullmatch(r"رای\s*\d+", t):
        send(chat_id, cast_vote(chat_id, user_id, t) or "رأی ثبت نشد.")
        return

    if t == "نتیجه نظرسنجی":
        con = connect()
        poll = con.execute("SELECT id,question,options FROM polls WHERE chat_id=? ORDER BY id DESC LIMIT 1", (chat_id,)).fetchone()
        if not poll:
            con.close()
            send(chat_id, "هنوز نظرسنجی‌ای در بایگانی ثبت نشده است.")
            return
        options = poll["options"].split("\n")
        counts = con.execute("SELECT option_no,COUNT(*) AS total FROM votes WHERE poll_id=? GROUP BY option_no", (poll["id"],)).fetchall()
        con.close()
        totals = {row["option_no"]: row["total"] for row in counts}
        result_lines = [f"{i+1}) {option}: {totals.get(i+1, 0)} رأی" for i, option in enumerate(options)]
        send(chat_id, f"نتیجهٔ نظرسنجی: {poll['question']}\n" + "\n".join(result_lines))
        return

    # معرفی و پروفایل
    if t.startswith("معرفی من "):
        bio = raw_text[len("معرفی من "):].strip()
        if len(bio) > 500 or len(bio) < 2:
            send(chat_id, "معرفی‌نامه باید بین ۲ تا ۵۰۰ نویسه باشد.")
            return
        con = connect()
        con.execute("INSERT OR REPLACE INTO bios VALUES(?,?,?,?)", (chat_id, user_id, name, bio))
        con.commit()
        con.close()
        send(chat_id, "زندگی‌نامهٔ شما در بایگانی عمومی گروه ثبت شد. هر زمان خواستی با معرفی تازه جایگزینش کن.")
        return

    if t == "پروفایل من":
        con = connect()
        row = con.execute("SELECT name,bio FROM bios WHERE chat_id=? AND user_id=?", (chat_id, user_id)).fetchone()
        con.close()
        send(chat_id, f"👤 {row['name']}\n{row['bio']}\nلقب دیوانی: {title}" if row else f"هنوز معرفی‌نامه‌ای ثبت نکرده‌ای. بنویس: معرفی من ...\nلقب دیوانی: {title}")
        return

    # انتخاب تصادفی
    if t.startswith("انتخاب کن "):
        options = [x.strip() for x in raw_text[len("انتخاب کن "):].split(" یا ") if x.strip()]
        if 2 <= len(options) <= 8 and all(len(x) <= 80 for x in options):
            send(chat_id, "پس از بررسی‌های عمیق کیهانی، انتخاب شد: " + random.choice(options))
        else:
            send(chat_id, "دست‌کم دو گزینه را با «یا» جدا کن؛ حداکثر هشت گزینه.")
        return

    # سنگ، کاغذ، قیچی
    if t in ("سنگ", "کاغذ", "قیچی"):
        bot_choice = random.choice(["سنگ", "کاغذ", "قیچی"])
        if t == bot_choice:
            result = "مساوی شدیم. حتی سرنوشت هم فعلاً تصمیم نگرفته."
        elif (t, bot_choice) in (("سنگ", "قیچی"), ("کاغذ", "سنگ"), ("قیچی", "کاغذ")):
            result = "این دور را شما بردید. دیوان درخواست تجدیدنظر دارد."
            add_points(chat_id, user_id, name, 3)
        else:
            result = "این دور را یحیوی برد. لطفاً شکست را در دفتر تأملات ثبت کنید."
        send(chat_id, f"انتخاب شما: {t}\nانتخاب یحیوی: {bot_choice}\n{result}")
        return

    if t == "بیا بازی کنیم":
        send(chat_id, "سنگ، کاغذ یا قیچی را بنویس تا بازی کنیم.")
        return

    # معما و مسابقه اطلاعات عمومی
    if t in ("معما", "معمای روز"):
        question, answer = random.choice(RIDDLES)
        set_game(chat_id, "riddle", answer, question)
        send(chat_id, "🧩 معمای یحیوی:\n" + question + "\nپاسخ را در پیام بعدی بنویس.")
        return

    if t in ("مسابقه اطلاعات عمومی", "سوال اطلاعات عمومی"):
        question, answer = random.choice(TRIVIA)
        set_game(chat_id, "trivia", answer, question)
        send(chat_id, "🏛 مسابقهٔ اطلاعات عمومی:\n" + question + "\nپاسخ را در پیام بعدی بنویس.")
        return

    # امتیاز و جدول
    if t == "امتیاز من":
        con = connect()
        row = con.execute("SELECT points FROM scores WHERE chat_id=? AND user_id=?", (chat_id, user_id)).fetchone()
        con.close()
        send(chat_id, f"امتیاز شما: {row['points'] if row else 0}\nلقب: {title}\nهر پیام ثبت‌شده یک امتیاز دارد؛ برد بازی‌ها امتیاز اضافه می‌آورد.")
        return

    if t in ("جدول امتیاز", "برترین ها", "برترین‌های گروه"):
        con = connect()
        rows = con.execute(
            "SELECT u.name,s.points FROM scores s LEFT JOIN users u "
            "ON u.chat_id=s.chat_id AND u.user_id=s.user_id "
            "WHERE s.chat_id=? ORDER BY s.points DESC LIMIT 10", (chat_id,)
        ).fetchall()
        con.close()
        if not rows:
            send(chat_id, "هنوز امتیازی ثبت نشده است.")
        else:
            lines = [f"{i+1}. {r['name'] or 'عضو گروه'}: {r['points']}" for i, r in enumerate(rows)]
            send(chat_id, "🏆 جدول افتخارات دیوان\n" + "\n".join(lines))
        return

    # یادآوری
    if t.startswith("یادآوری "):
        parsed = parse_minutes(raw_text)
        if not parsed:
            send(chat_id, "قالب درست: یادآوری ۱۰ دقیقه دیگر جلسه\nیا: یادآوری ۲ ساعت دیگر شروع بازی")
        else:
            seconds, note = parsed
            con = connect()
            con.execute("INSERT INTO reminders(chat_id,text,due,created_by) VALUES(?,?,?,?)",
                        (chat_id, note[:300], int(time.time()) + seconds, name))
            con.commit()
            con.close()
            send(chat_id, "یادآوری در دفتر دیوان ثبت شد. اگر برنامه روشن بماند، سر موعد خبر می‌دهم.")
        return

    # دفتر خاطرات
    if t.startswith("ثبت خاطره "):
        entry = raw_text[len("ثبت خاطره "):].strip()
        if len(entry) < 3 or len(entry) > 500:
            send(chat_id, "خاطره باید بین ۳ تا ۵۰۰ نویسه باشد.")
        else:
            con = connect()
            con.execute("INSERT INTO diary(chat_id,user_name,entry,created_at) VALUES(?,?,?,?)",
                        (chat_id, name, entry, int(time.time())))
            con.commit()
            con.close()
            send(chat_id, "این خاطره در دفتر جمعی گروه ثبت شد.")
        return

    if t == "خاطرات گروه":
        con = connect()
        rows = con.execute("SELECT user_name,entry FROM diary WHERE chat_id=? ORDER BY id DESC LIMIT 5", (chat_id,)).fetchall()
        con.close()
        if not rows:
            send(chat_id, "دفتر خاطرات هنوز سفید است؛ اتفاقی تاریخی رخ نداده؟")
        else:
            send(chat_id, "📖 پنج خاطرهٔ اخیر گروه:\n\n" + "\n\n".join(f"از {r['user_name']}:\n{r['entry']}" for r in rows))
        return

    # قابلیت ۲۱: تاس
    if t == "تاس" or t.startswith("تاس "):
        parts = t.split()
        sides = 6
        if len(parts) == 2 and parts[1].isdigit():
            sides = int(parts[1])
        if len(parts) > 2 or not 2 <= sides <= 100:
            send(chat_id, "قالب درست: تاس یا تاس ۲۰؛ تعداد وجه باید بین ۲ تا ۱۰۰ باشد.")
        else:
            result = random.randint(1, sides)
            send(chat_id, f"🎲 تاس دیوان با {sides} وجه پرتاب شد: {result}")
        return

    # قابلیت ۲۲: شیر یا خط
    if t in ("شیر یا خط", "سکه", "پرتاب سکه"):
        send(chat_id, "🪙 نتیجهٔ پرتاب سکه: " + random.choice(["شیر", "خط"]))
        return

    # قابلیت ۲۳: قرعه‌کشی
    if t == "قرعه کشی از اعضا":
        con = connect()
        rows = con.execute("SELECT name FROM users WHERE chat_id=? AND last_seen>? ORDER BY RANDOM() LIMIT 1",
                           (chat_id, int(time.time()) - 30 * 24 * 3600)).fetchall()
        con.close()
        send(chat_id, f"برندهٔ قرعه‌کشی اعضای فعال: {rows[0]['name']} 🎉" if rows else "هنوز عضو فعالی در دفتر آمار ثبت نشده است.")
        return

    if t.startswith("قرعه کشی "):
        options = [x.strip() for x in raw_text[len("قرعه کشی "):].split("|") if x.strip()]
        if 2 <= len(options) <= 30 and all(len(x) <= 80 for x in options):
            send(chat_id, "🎟 پس از چرخش گوی بلورین دیوان، انتخاب شد: " + random.choice(options))
        else:
            send(chat_id, "حداقل دو و حداکثر ۳۰ گزینه را با | جدا کن. نمونه: قرعه کشی چای | قهوه | آب")
        return

    # قابلیت ۲۴: تیم‌بندی
    if t.startswith("تیم بندی ") or t.startswith("تیم‌بندی "):
        payload = raw_text.split(" ", 1)[1] if " " in raw_text else ""
        people = [x.strip() for x in payload.split("|") if x.strip()]
        if not 4 <= len(people) <= 20 or len(set(people)) != len(people):
            send(chat_id, "۴ تا ۲۰ نامِ غیرتکراری را با | جدا کن. نمونه: تیم بندی علی | مریم | رضا | سارا")
        else:
            random.shuffle(people)
            mid = (len(people) + 1) // 2
            team_a, team_b = people[:mid], people[mid:]
            send(chat_id, "⚔️ تقسیم‌بندی رسمی دیوان:\nتیم اول: " + "، ".join(team_a) + "\nتیم دوم: " + "، ".join(team_b))
        return

    # قابلیت ۲۵: فال طنزآمیز
    if t in ("فال یحیوی", "فال"):
        send(chat_id, random.choice(FORTUNES))
        return

    # قابلیت ۲۶: داستان اشتراکی
    if t == "شروع داستان":
        con = connect()
        con.execute("INSERT INTO story_entries(chat_id,user_name,entry,created_at) VALUES(?,?,?,?)",
                    (chat_id, name, "در روزگاری که سماورها حق رأی داشتند، اتفاق عجیبی رخ داد...", int(time.time())))
        con.commit()
        con.close()
        send(chat_id, "📚 داستان گروه شروع شد! برای افزودن جمله بنویس: ادامه داستان متن داستان")
        return

    if t.startswith("ادامه داستان "):
        entry = raw_text[len("ادامه داستان "):].strip()
        if len(entry) < 3 or len(entry) > 300:
            send(chat_id, "جملهٔ داستان باید بین ۳ تا ۳۰۰ نویسه باشد.")
        else:
            con = connect()
            con.execute("INSERT INTO story_entries(chat_id,user_name,entry,created_at) VALUES(?,?,?,?)",
                        (chat_id, name, entry, int(time.time())))
            con.commit()
            con.close()
            send(chat_id, "جمله ثبت شد. تاریخ ادبیات گروه از این بابت سپاسگزار است.")
        return

    if t == "داستان گروه":
        con = connect()
        rows = con.execute("SELECT user_name,entry FROM story_entries WHERE chat_id=? ORDER BY id DESC LIMIT 20", (chat_id,)).fetchall()
        con.close()
        rows = list(reversed(rows))
        if not rows:
            send(chat_id, "هنوز داستانی نداریم. با «شروع داستان» آغازش کن.")
        else:
            send(chat_id, "📚 داستان مشترک گروه:\n" + "\n".join(f"{r['user_name']}: {r['entry']}" for r in rows))
        return

    # قابلیت ۲۷: صندوق پیشنهاد ناشناس
    if t.startswith("پیشنهاد ناشناس "):
        suggestion = raw_text[len("پیشنهاد ناشناس "):].strip()
        if not safe_public_text(suggestion):
            send(chat_id, "پیشنهاد باید ۳ تا ۵۰۰ نویسه باشد و شامل لینک، شناسه یا اطلاعات تماس نباشد.")
        else:
            con = connect()
            con.execute("INSERT INTO suggestions(chat_id,entry,created_at) VALUES(?,?,?)",
                        (chat_id, suggestion, int(time.time())))
            con.commit()
            con.close()
            send(chat_id, "پیشنهاد بدون نام در صندوق دیوان ثبت شد.")
        return

    if t == "آخرین پیشنهادها":
        con = connect()
        rows = con.execute("SELECT entry FROM suggestions WHERE chat_id=? ORDER BY id DESC LIMIT 5", (chat_id,)).fetchall()
        con.close()
        if not rows:
            send(chat_id, "صندوق پیشنهادها فعلاً خالی است.")
        else:
            send(chat_id, "📮 پنج پیشنهاد اخیر (بدون نام):\n" + "\n\n".join(f"{i+1}) {r['entry']}" for i, r in enumerate(rows)))
        return

    # قابلیت ۲۸: چالش روزانه
    if t == "چالش روز":
        _, challenge = daily_challenge_for(chat_id)
        send(chat_id, "🏁 چالش امروز دیوان:\n" + challenge + "\nپس از انجام، بنویس: انجام دادم")
        return

    if t == "انجام دادم":
        claimed = claim_daily_challenge(chat_id, user_id)
        if claimed:
            add_points(chat_id, user_id, name, 5)
            send(chat_id, f"ثبت شد، {name}! پنج امتیاز بابت انجام چالش روز دریافت کردی.")
        else:
            send(chat_id, "پاداش چالش امروز را قبلاً گرفته‌ای. دیوان برای هر نفر روزی یک بار امتیاز می‌دهد.")
        return

    # قابلیت ۲۹: زنجیره کلمات
    if t in ("زنجیره کلمات", "شروع زنجیره"):
        start_word_chain(chat_id)
        send(chat_id, "🔗 زنجیرهٔ کلمات آغاز شد! یک کلمهٔ دوحرفی یا بیشتر بفرستید. هر کلمه باید با حرف آخر کلمهٔ قبلی شروع شود. برای توقف: پایان زنجیره")
        return

    if t in ("پایان زنجیره", "توقف زنجیره", "لغو زنجیره", "استاپ"):
        con = connect()
        cur = con.execute("DELETE FROM word_chains WHERE chat_id=?", (chat_id,))
        con.commit()
        con.close()
        if cur.rowcount:
            send(chat_id, "زنجیرهٔ کلمات متوقف شد. از این پس پیام‌های عادی بررسی نمی‌شوند.")
        else:
            send(chat_id, "زنجیرهٔ فعالی وجود نداشت؛ دیوان چیزی برای متوقف‌کردن پیدا نکرد.")
        return

    # قابلیت ۳۰: هدف گروه
    if t.startswith("هدف گروه "):
        match = re.fullmatch(r"هدف گروه\s+(\d+)", t)
        if not match or not 10 <= int(match.group(1)) <= 1000000:
            send(chat_id, "هدف باید عددی بین ۱۰ تا ۱٬۰۰۰٬۰۰۰ باشد. نمونه: هدف گروه ۵۰۰")
        else:
            target = int(match.group(1))
            con = connect()
            con.execute("INSERT INTO group_goals(chat_id,target) VALUES(?,?) ON CONFLICT(chat_id) DO UPDATE SET target=excluded.target", (chat_id, target))
            con.commit()
            con.close()
            send(chat_id, f"🎯 هدف گروه روی {target} پیام ثبت شد. هر پیام ثبت‌شده یک قدم به هدف نزدیک‌ترمان می‌کند.")
        return

    if t == "وضعیت هدف":
        con = connect()
        goal = con.execute("SELECT target FROM group_goals WHERE chat_id=?", (chat_id,)).fetchone()
        total = con.execute("SELECT COALESCE(SUM(messages),0) AS n FROM users WHERE chat_id=?", (chat_id,)).fetchone()["n"]
        con.close()
        if not goal:
            send(chat_id, "هنوز هدفی ثبت نشده. نمونه: هدف گروه ۵۰۰")
        else:
            target = goal["target"]
            percent = min(100, int(total * 100 / target))
            send(chat_id, f"🎯 پیشرفت هدف گروه: {total} از {target} پیام\nپیشرفت: {percent}%\nباقی‌مانده: {max(0, target-total)} پیام")
        return

    # پاسخ به بازی‌های فعال
    game = get_game(chat_id)
    if game:
        if t in ("پایان بازی", "لغو بازی"):
            clear_game(chat_id)
            send(chat_id, "بازی به درخواست شما مختومه شد. پرونده به بایگانی رفت.")
            return
        if game["kind"] == "word":
            if t == game["answer"]:
                clear_game(chat_id)
                add_points(chat_id, user_id, name, 5)
                send(chat_id, f"درست حدس زدی، {name}! پنج امتیاز به حس ششم شما تعلق گرفت.")
            else:
                send(chat_id, "نه، این کلمه نیست. دوباره حدس بزن.")
            return
        if game["kind"] in ("riddle", "trivia"):
            answer = normalize(game["answer"])
            accepted = {answer}
            if answer == "۳٫۱۴":
                accepted.update({"3.14", "3/14", "۳.۱۴"})
            if t in accepted:
                clear_game(chat_id)
                add_points(chat_id, user_id, name, 5)
                send(chat_id, "پاسخ درست است! پنج امتیاز به حساب شما افزوده شد.")
            else:
                send(chat_id, "پاسخ درست نیست. یک بار دیگر فکر کن؛ ریش بنده هم برای همین مواقع است.")
            return

    # اگر زنجیرهٔ کلمات فعال است، پیام عادی به‌عنوان کلمه بررسی می‌شود.
    if process_word_chain(chat_id, raw_text, name, user_id):
        return

    # واکنش‌های ثبت‌شده
    answer = get_reaction(chat_id, raw_text)
    if answer:
        send(chat_id, answer)
        return

    # پاسخ‌های معمولی و ظهور گاه‌به‌گاه
    if random.random() < 0.008:
        send(chat_id, random.choice(YAHYAVI_LINES))


def main():
    if not TOKEN:
        raise RuntimeError("BALE_TOKEN در فایل .env پیدا نشد.")

    connect().close()
    print("Yahyavi is alive...")

    offset = None
    last_reminder_check = 0

    while True:
        try:
            if time.time() - last_reminder_check >= 5:
                process_reminders()
                last_reminder_check = time.time()

            params = {"timeout": POLL_TIMEOUT}
            if offset is not None:
                params["offset"] = offset

            response = requests.get(
                BASE_URL + "getUpdates",
                params=params,
                timeout=POLL_TIMEOUT + 10
            )
            response.raise_for_status()
            data = response.json()

            if not data.get("ok"):
                print("Bale API error:", data)
                time.sleep(3)
                continue

            for update in data.get("result", []):
                offset = update["update_id"] + 1
                message = update.get("message")
                if message:
                    handle(message)

        except KeyboardInterrupt:
            print("Yahyavi stopped.")
            break
        except (requests.RequestException, ValueError) as exc:
            print("Network/API error:", exc)
            time.sleep(5)
        except Exception as exc:
            print("Error:", repr(exc))
            time.sleep(3)


if __name__ == "__main__":
    main()
