<!-- THIRD-PARTY: founder-skills (page structure, rewritten). See THIRD_PARTY_NOTICES.md. -->
<p align="center">
  <img src="assets/header.png" alt="רמזור להסכמי פיילוט. מה לקבל, על מה לנהל משא ומתן, ואיפה לעצור. סקיל למייסדים." />
</p>

[![CI](https://github.com/Nimrod-Zemel/pilot-agreement-traffic-light/actions/workflows/ci.yml/badge.svg)](https://github.com/Nimrod-Zemel/pilot-agreement-traffic-light/actions/workflows/ci.yml)
[![Twin](https://github.com/Nimrod-Zemel/pilot-agreement-traffic-light/actions/workflows/twin.yml/badge.svg)](https://github.com/Nimrod-Zemel/pilot-agreement-traffic-light/actions/workflows/twin.yml)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/downloads/)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-compatible-3FB27F.svg)](https://agentskills.io)
[![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-D97757?logo=claude&logoColor=fff)](https://code.claude.com/docs/en/plugins)
[![Python packages: none](https://img.shields.io/badge/python_packages-none-3FB27F.svg)](SECURITY.md)
[![Network: none](https://img.shields.io/badge/network-none-3FB27F.svg)](SECURITY.md)

**סקיל שעוזר למייסד בהסכם פיילוט מהצד העסקי, לא המשפטי, ומסמן אותו בירוק, צהוב או אדום, כדי לדעת מה לקבל, על מה לנהל משא ומתן ואיפה לעצור.** מאת [נמרוד זמל](https://github.com/Nimrod-Zemel), על בסיס מדריך הרמזור להסכם פיילוט עם Design Partner ש-[Dan Launchpad](https://www.danlaunchpad.co.il/), תוכנית ה-venture enhancement של אוניברסיטת תל אביב, נותנת למייסדים שלה.

לקוח ראשון שולח הסכם פיילוט, והמייסד קורא אותו לבד, בלילה שלפני השיחה. שואלים בינה מלאכותית ומקבלים דעה בטוחה בעצמה שאין מתחתיה כלום. הסקיל הזה עובד הפוך. הוא קורא את הטקסט מול ארבעה עשר הסעיפים של המדריך, וצבע נחשב רק עם המשפט מההסכם שהוא נשען עליו. המודל קורא ומצטט. הקוד בודק שכל ציטוט נמצא בטקסט, ומחשב את הצבע מטבלה שאפשר לקרוא.

כל צבע הוא המלצה. ההחלטה נשארת אצל המייסד, והניסוח נשאר אצל עורך הדין.

גרסה 0.1.0. [English](README.md)

## תוכן

- [מה הוא עושה](#מה-הוא-עושה)
  - [הכרטיס](#הכרטיס)
  - [הרשימה למשא ומתן](#הרשימה-למשא-ומתן)
  - [הדף לעורך הדין](#הדף-לעורך-הדין)
  - [טיוטה מול טיוטה](#טיוטה-מול-טיוטה)
  - [טבלת הצבעים](#טבלת-הצבעים)
- [איך מתחילים](#איך-מתחילים)
  - [באפליקציות של Claude](#באפליקציות-של-claude)
  - [בתוך Claude Code](#בתוך-claude-code)
  - [סוכנים אחרים](#סוכנים-אחרים)
  - [למה לצפות בפעם הראשונה](#למה-לצפות-בפעם-הראשונה)
- [איך זה עובד](#איך-זה-עובד)
- [פיתוח](#פיתוח)
- [תודות](#תודות)
- [קשר](#קשר)
- [רישיון](#רישיון)

## מה הוא עושה

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/the-card.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/the-card-light.png">
  <img alt="" src="assets/the-card.png">
</picture>

### הכרטיס

כל סעיף של המדריך, עם צבע, עם הציטוט שהצבע נשען עליו ועם פעולה מומלצת.

**מה הוא עושה:**
- קורא את הטקסט מול ארבעה עשר סעיפים בשלוש רמות: חובה, רצוי וג'קפוט
- עונה על שאלות סגורות על כל סעיף, ומגבה כל תשובה במילים של הטקסט
- דוחה תשובה שהציטוט שלה לא נמצא בטקסט, מילה במילה
- מחשב צבע לכל סעיף ולהסכם כולו, מטבלה
- סופר כמה סעיפים מכל רמה ירוקים
- מסיים במה שנבדק ובמה שאף אחד לא אימת

**מה נותנים:** הטיוטה שהלקוח שלח, סיכום תנאים בכתב, או מה שסוכם בשיחה, במילים שלך.

**מה מקבלים:** כרטיס: הצבע הכולל כהמלצה, טבלה של ארבעה עשר הסעיפים, וכל סעיף עם הציטוטים שלו ועם מה שהטקסט לא אומר.

**דוגמאות לבקשות:**
- "קיבלנו מ-Acme הסכם פיילוט. מה לקבל, על מה לנהל משא ומתן, ואיפה לעצור?"
- "זה מה שסיכמנו אתמול בשיחה. חסר משהו?"
- "מהצד העסקי, אפשר לחתום על הסכם הפיילוט הזה?"

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/negotiation-list.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/negotiation-list-light.png">
  <img alt="" src="assets/negotiation-list.png">
</picture>

### הרשימה למשא ומתן

אותם סעיפים בסדר של המדריך: מה לבקש קודם, מה לנסות להשיג, ולאן לכוון.

**מה הוא עושה:**
- שם קודם את נקודות העצירה המומלצות, אחריהן את סעיפי החובה שחסרים, אחריהם את הרצוי, ובסוף את הג'קפוט
- אומר לכל סעיף מה בדיוק לבקש שיהיה כתוב
- נותן את הסיבה של המדריך לכל סעיף כטיעון
- עובד גם לפני שיש טקסט: הרשימה שמגיעים איתה לשיחה ראשונה עם Design Partner
- משאיר את המשא ומתן לך. הוא לא כותב לך תסריט, ולא אומר על מה לוותר

**מה נותנים:** שום דבר, לפני שיחה ראשונה. אחר כך, הטקסט שנקרא בשביל הכרטיס.

**מה מקבלים:** רשימה אחת, הדחוף קודם, ובסופה הסעיפים שכבר בטקסט.

**דוגמאות לבקשות:**
- "בשבוע הבא יש לנו פגישה עם Design Partner. מה צריך להיות בהסכם פיילוט?"
- "מה לבקש לפני שאני חותם על זה?"
- "על מה מכל אלה שווה להתעקש?"

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/lawyer-brief.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/lawyer-brief-light.png">
  <img alt="" src="assets/lawyer-brief.png">
</picture>

### הדף לעורך הדין

דף אחד שמביא את הצד העסקי לעורך הדין של המיזם, כדי שהשעה המשפטית תושקע במשפט.

**מה הוא עושה:**
- אומר מה חשוב למיזם בכל סעיף, במילים של המדריך
- מראה מה הטקסט אומר, בציטוט, ומה עוד פתוח
- נושא את השאלות שלך לעורך הדין
- לא מחזיק ניסוח של סעיפים, ואומר את זה בראש הדף

**מה נותנים:** הטקסט שנקרא בשביל הכרטיס, וכל שאלה שרוצים שעורך הדין יענה עליה.

**מה מקבלים:** דף Markdown שאפשר לשלוח כמו שהוא.

**דוגמאות לבקשות:**
- "תכין לי מה שאני מביא לעורך הדין שלנו על ההסכם הזה."
- "תוסיף שאלה לעורך הדין: האם הרישיון שהלקוח מקבל מגביל אותנו מול לקוחות אחרים?"

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/what-moved.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/what-moved-light.png">
  <img alt="" src="assets/what-moved.png">
</picture>

### טיוטה מול טיוטה

כשמגיעה הטיוטה הבאה: אילו סעיפים זזו, ולאיזה כיוון.

**מה הוא עושה:**
- שומר כל טיוטה כסבב, עם התשובות והציטוטים שלה
- משווה שני סבבים סעיף אחרי סעיף: השתפר, הורע או בלי שינוי
- רושם איפה סעיף עומד מול הלקוח, כפי שדיווחת: ביקשת, הלקוח הסכים או הלקוח סירב

**מה נותנים:** הטיוטה החדשה.

**מה מקבלים:** כרטיס חדש, ושורה אחת לכל סעיף שזז.

**דוגמאות לבקשות:**
- "שלחו טיוטה שנייה. מה השתנה?"
- "סירבו להגביל את האחריות שלנו. איפה זה משאיר אותנו?"

### טבלת הצבעים

המדריך ממיין סעיפים לרמות. הסקיל שם צבע על הטקסט שלך. הרמה ומה שהטקסט אומר נותנים את הצבע:

| מה הטקסט אומר על הסעיף | חובה | רצוי | ג'קפוט |
|---|---|---|---|
| הסעיף בטקסט | 🟢 אפשר לקבל | 🟢 אפשר לקבל | 🟢 הושג |
| חלק ממנו בטקסט, או שום דבר | 🟡 לבקש לפני שחותמים | 🟡 לנסות להשיג | ⚪ לכוון אליו |
| ההפך, או שהלקוח סירב | 🔴 נקודת עצירה מומלצת | 🟡 לנסות להשיג | ⚪ לכוון אליו |

הצבע הכולל הוא הצבע החמור ביותר בכרטיס. סעיף ג'קפוט שחסר הוא בלי צבע, ואף פעם לא מוריד את הצבע הכולל. הטבלה היא [נתונים](skills/pilot-agreement-traffic-light/data/tables.json), לא קוד.

> ההוראות של הסוכן עצמו נמצאות בקובץ [`skills/pilot-agreement-traffic-light/SKILL.md`](skills/pilot-agreement-traffic-light/SKILL.md), למי שסקרן.

## איך מתחילים

### באפליקציות של Claude

1. מורידים את **`pilot-agreement-traffic-light.zip`** מ-[הגרסה האחרונה](https://github.com/Nimrod-Zemel/pilot-agreement-traffic-light/releases/latest). לא את קובצי "Source code" ש-GitHub מוסיף לבד.
2. פותחים ב-Claude את **Customize**, ואז **Skills**.
3. לוחצים **+**, בוחרים **Create skill**, ואז **Upload a skill**, ובוחרים את הקובץ.
4. מוודאים שהרצת קוד מופעלת, תחת **Settings** ואז **Capabilities**.

> אם Claude אומר שכבר יש סקיל בשם הזה, מסירים קודם את הגרסה הישנה. התפריטים זזים מדי פעם, ולכן [המדריך של Anthropic לסקילים](https://support.claude.com/en/articles/12512180) הוא המקור.

### בתוך Claude Code

```text
/plugin marketplace add Nimrod-Zemel/pilot-agreement-traffic-light
/plugin install pilot-agreement-traffic-light@venture-engineer-pilot-light
```

צריך Python 3.9 ומעלה. אין חבילות להתקין, והמנוע לא פותח חיבור לרשת אף פעם.

### סוכנים אחרים

הסקיל בנוי לפי הפורמט הפתוח [Agent Skills](https://agentskills.io) והוא תיקייה אחת שעומדת לבדה. סוכן שטוען סקילים ומריץ Python אמור להיות מסוגל להשתמש בו: פורסים את חבילת הגרסה לתיקיית הסקילים של אותו סוכן.

**הסקיל נבנה ל-Claude ועוד לא נוסה בסוכנים אחרים, ולכן אנחנו לא מבטיחים לגביהם דבר.** מי שמנסה, [שיספר איך הלך](https://github.com/Nimrod-Zemel/pilot-agreement-traffic-light/issues).

אותו סקיל נמצא גם בתוך [bizdev-cbo](https://github.com/Nimrod-Zemel/bizdev-cbo), החבילה המלאה לפיתוח עסקי. את הריפו הזה לוקחים בשביל הסקיל האחד, ואת ההוא בשביל כולם.

### למה לצפות בפעם הראשונה

- **נותנים לו את הטקסט.** מדביקים את הטיוטה או מצרפים את הקובץ, בעברית או באנגלית. גם סיכום של שיחה עובד, והוא מסומן כתיאור שלך.
- **קוראים לו בשם אם הוא שותק.** אם הסוכן עונה מידע כללי, אומרים "תשתמש בסקיל pilot-agreement-traffic-light".
- **כל צבע מגיע עם ציטוט.** אם ציטוט נראה לך לא נכון, אומרים את זה. הסוכן קורא שוב, והכרטיס משתנה.
- **הוא ממליץ, ואתה מחליט.** אדום הוא נקודת עצירה מומלצת, לא הוראה. את הלקוח ואת מה שמונח על הכף מכיר רק מי שיושב מולו.
- **הוא לא עורך דין.** הוא לא כותב סעיפים ולא שופט ניסוח. הוא מכין את הדף שמביאים לעורך הדין.
- **ההסכם נשאר אצלך.** המנוע עובד על קבצים בתיקייה שלך ולא פותח חיבור לרשת.

## איך זה עובד

| המודל | הקוד |
|---|---|
| קורא את ההסכם, בשפה שבה הוא כתוב | מחזיק את ארבעה עשר הסעיפים ואת השאלות הסגורות על כל אחד |
| עונה על כל שאלה: כתוב, כתוב ההפך, או לא כתוב | דוחה תשובה שהציטוט שלה לא נמצא בטקסט, מילה במילה |
| מעתיק את המשפט שמכריע | מחשב את המצב של כל סעיף מהתשובות |
| מדבר איתך על הכרטיס | מחשב את הצבעים מטבלה, ואת הצבע הכולל מהצבעים |
| שואל מה ידוע לך שהטקסט לא מראה | מדפיס את הכרטיס, הרשימה והדף, במשפטים שהם נתונים |

המודל אף פעם לא קובע צבע, והקוד אף פעם לא קורא את ההסכם. כל משפט המלצה שהקוד מדפיס עובר את הבדיקה העצמית של הקוד: הוא צריך להיקרא כהמלצה, אין בו הוראה, ומשפט על אדום משאיר את ההחלטה אצל המייסד.

<details>
<summary><b>כרטיס אמיתי</b></summary>

הפלט של המנוע עצמו לדוגמה מומצאת: Claimly, מיזם, והטיוטה הראשונה של הסכם פיילוט מ-Acme Insurance. הדפים המלאים נמצאים בתיקייה [docs/examples](docs/examples).

```text
# כרטיס רמזור: Acme Insurance

סבב R1 (draft 1): טיוטה שהלקוח שלח, 2026-12-17.

**בסך הכול: 🔴 אדום.** ההמלצה: לעצור ולחשוב לפני שממשיכים, וההחלטה שלך. נקודות עצירה מומלצות: 3. לבקש לפני שחותמים: 2. לנסות להשיג: 5.

ציון: חובה 0 מתוך 5 בירוק, רצוי 0 מתוך 5, ג'קפוט 0 מתוך 4.

### 🔴 רישיון לשימוש בתובנות ובקוד (Feedback / IP)

הטקסט אומר את ההפך ממה שהמדריך ממליץ. זו נקודת עצירה מומלצת: שווה לעצור ולשקול אם להמשיך כל עוד זה כתוב כך, ומה מקבלים בתמורה. לקוח, יחסים ומה שמונח על הכף מוכרים לך ולא לסקיל, ולכן ההחלטה שלך.

- למה זה חשוב: מבהיר מראש שהזכויות בתוצרים, ברעיונות ובתובנות שנולדו במהלך הפיילוט הן של המיזם, בלי מגבלות. ללקוח אפשר לתת רישיון שימוש לפי הצורך.
- כתוב ההפך (התוצרים והתובנות שייכים למיזם): "shall be owned exclusively by Customer"
- לא כתוב: שימוש של המיזם בלי מגבלות
```

סבב אחד של משא ומתן אחר כך, [הכרטיס השני](docs/examples/card-draft-2.he.md) צהוב, ו-[שמונה סעיפים השתפרו](docs/examples/what-moved.he.md).

</details>

התכנון, ומה שהושאר בחוץ בכוונה: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). השיטה בעמוד אחד: [references/method.md](skills/pilot-agreement-traffic-light/references/method.md).

## פיתוח

אין מה להתקין. מספיק Python 3.9 ומעלה.

```bash
git clone https://github.com/Nimrod-Zemel/pilot-agreement-traffic-light.git
cd pilot-agreement-traffic-light
python3 tools/build.py     # self-check the tables, write the examples, run the tests
python3 tools/mutate.py    # change the engine in small ways, and see that a test notices each
```

רוב השינויים הם שינוי בטבלה או במשפט, ושניהם JSON:

1. עורכים את `data/tables.json` (הסעיפים, הבדיקות, טבלת הצבעים, מילות הטון) או את `data/strings.json` (כל המשפטים, בעברית ובאנגלית).
2. מריצים `python3 tools/build.py`. הבדיקה העצמית אומרת מה השינוי שבר, ודפי הדוגמה נכתבים מחדש.
3. עושים את אותו שינוי בעותק שבתוך bizdev-cbo. הפקודה `python3 tools/twin.py --against <that copy>` אומרת אם שני העותקים זהים.

```text
skills/pilot-agreement-traffic-light/
  SKILL.md                  the method, as the model reads it
  data/tables.json          the clauses, the checks, the color table, the tone words
  data/strings.json         every sentence the engine prints, in two languages
  scripts/light.py          the entry script
  scripts/light_engine/     the engine: evidence, verdict, render, store, tables, cli
  references/method.md      the method in one page
docs/                       architecture, assumptions, releasing, the guide, the example pages
tests/                      unittest suite, standard library only
tools/                      build, package, the mutation run, the twin check, the picture generator
evals/                      behavior cases for a run with a model
licenses/                   the license text of every source, unmodified
```

עוד: [CONTRIBUTING.md](CONTRIBUTING.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/RELEASING.md](docs/RELEASING.md).

## תודות

כל קרדיט הוא על מה שבאמת הגיע מהמקור. חומר שעובד, עם commit וטקסט רישיון, נמצא ב-[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). רעיונות נמצאים ב-[ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md).

- **התוכנית [Dan Launchpad](https://www.danlaunchpad.co.il/)**, אוניברסיטת תל אביב: מדריך הרמזור להסכם פיילוט עם Design Partner, שהסקיל הזה בנוי עליו.

## קשר

- **סעיף, בדיקה או משפט שגויים, ובאגים:** [GitHub Issues](https://github.com/Nimrod-Zemel/pilot-agreement-traffic-light/issues)
- **בעיות אבטחה:** [דיווח פרטי](https://github.com/Nimrod-Zemel/pilot-agreement-traffic-light/security/advisories/new), לפי [SECURITY.md](SECURITY.md)
- **התוכנית Dan Launchpad:** [danlaunchpad.co.il](https://www.danlaunchpad.co.il/)

## רישיון

רישיון [Apache 2.0](LICENSE) לתוכנה ולתיעוד. שני עותקי הקריאה של המדריך שבתיקייה [docs/guide](docs/guide) אינם קוד פתוח, ו-[ההערה שלצידם](docs/guide/README.md) אומרת את זה.
