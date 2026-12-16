"""
Claude 101 - مشروع صغير يوضح اللي اتعلمناه في الكورس.

المشروع ده مش بيحتاج إنترنت ولا API key.
شغله: python3 claude101.py
هيطبع 5 أقسام على الشاشة، وفي الآخر يعمل ملف artifact.html.

الأقسام الخمسة:
1) Prompting   : إزاي نبني برومبت كويس من 3 عناصر.
2) Projects    : إزاي نخزن معرفة ثابتة ونرجّع منها الجزء المهم بس.
3) Skills      : إزاي نخلي مهارة قابلة لإعادة الاستخدام (ملف + دالة).
4) Artifacts   : إزاي نطلع نتيجة في ملف واحد يقدر أي حد يفتحه.
5) Connectors  : إزاي نوصل لأداة خارجية ونحترم صلاحيات المستخدم.
"""

import html
import json
import re


# ---------------------------------------------------------------------------
# 1) PROMPTING
#    البرومبت الفعّال فيه 3 عناصر:
#    - Setting the stage  : مين إنت ومين الجمهور
#    - Defining the task  : المطلوب بالظبط
#    - Specifying rules   : شكل المخرَج والقيود
# ---------------------------------------------------------------------------

def build_prompt(stage, task, rules):
    """بيجمع البرومبت من 3 عناصر بشكل واضح."""
    return (
        "## Setting the stage\n" + stage + "\n\n"
        "## Task\n" + task + "\n\n"
        "## Rules\n" + "\n".join("- " + r for r in rules)
    )


VAGUE_PROMPT = "اكتبلي حاجة عن المذاكرة."

STRUCTURED_PROMPT = build_prompt(
    stage="إنت مساعد دراسي بتتكلم مع طالب سنة أولى كمبيوتر ساينس في مصر.",
    task="اكتب خطة مذاكرة 3 أيام لمادة Data Structures قبل كويز.",
    rules=[
        "اكتب بالعربي المصري البسيط.",
        "قسم الخطة على أيام، وكل يوم ساعتين كحد أقصى.",
        "اذكر تمرين عملي واحد في آخر كل يوم.",
        "ماتكتبش أكتر من 120 كلمة.",
    ],
)


def demo_prompting():
    print("=" * 60)
    print("1) PROMPTING - برومبت غامض مقابل برومبت منظم")
    print("=" * 60)
    print("غامض:\n" + VAGUE_PROMPT)
    print("\nمنظم:\n" + STRUCTURED_PROMPT)
    print("\nالفرق: البرومبت المنظم بيقول مين الجمهور، والمطلوب بالظبط، "
          "وشكل المخرَج. عشان كده النتيجة بتكون أدق.")
    print()


# ---------------------------------------------------------------------------
# 2) PROJECTS
#    المشروع = معرفة ثابتة (ملفات) بنرجع منها الجزء المهم بس.
#    بدل ما نحط كل الملفات في البرومبت، بندور على أقرب أجزاء للسؤال.
# ---------------------------------------------------------------------------

PROJECT_FILES = {
    "cs201_notes.md": "Linked list: كل node فيه data و pointer للـ next. "
                      "Stack: آخر واحد يدخل أول واحد يخرج (LIFO). "
                      "Queue: أول واحد يدخل أول واحد يخرج (FIFO).",
    "study_rules.md": "قاعدة المذاكرة: 50 دقيقة مذاكرة و10 راحة. "
                      "بنبدأ بالمادة الأصعب.",
    "exam_dates.md": "كويز Data Structures يوم 12 ديسمبر. "
                     "تسليم مشروع Software Engineering يوم 20 ديسمبر.",
    "style_guide.md": "أسلوب الكتابة: جمل قصيرة، من غير كلام زيادة، "
                      "وأمثلة من الحياة اليومية.",
}


def retrieve(query, files, top_k=2):
    """بحث بسيط بالكلمات: بيرجع أهم ملفات للسؤال بس."""
    words = set(re.findall(r"\w+", query.lower()))
    scored = []
    for name, text in files.items():
        score = len(words & set(re.findall(r"\w+", (name + " " + text).lower())))
        if score > 0:
            scored.append((score, name, text))
    scored.sort(reverse=True)
    return scored[:top_k]


def demo_projects():
    print("=" * 60)
    print("2) PROJECTS - بنرجّع الجزء المهم من معرفة المشروع")
    print("=" * 60)
    question = "امتى الكويز وازاي أذاكر linked list؟"
    print("السؤال: " + question)
    print("عدد ملفات المشروع: %d (مش كلها بتتحط في البرومبت)" % len(PROJECT_FILES))
    for score, name, text in retrieve(question, PROJECT_FILES):
        print("\n[%s] (تشابه: %d)\n%s" % (name, score, text))
    print("\nالفكرة: Claude بيدور في معرفة المشروع وبيجيب اللي له علاقة بس، "
          "فالمساحة تكفي ملفات أكتر.")
    print()


# ---------------------------------------------------------------------------
# 3) SKILLS
#    المهارة = خطوات جاهزة بنستخدمها كل مرة بدل ما نكتب نفس التعليمات.
# ---------------------------------------------------------------------------

def skill_summarize(text, max_words=25):
    """مهارة: تلخيص نص في عدد كلمات محدد."""
    words = text.split()
    short = " ".join(words[:max_words])
    return short + ("..." if len(words) > max_words else "")


def skill_checklist(topic):
    """مهارة: تعمل checklist للمذاكرة."""
    items = [
        "افتح المحاضرة وراجع العناوين",
        "حل تمرين واحد بنفسك من غير ما تبص",
        "اكتب اللي فهمته في 5 سطور",
        "راجع الأخطاء قبل ما تنام",
    ]
    return "Checklist لـ " + topic + ":\n" + "\n".join(
        "%d. %s" % (i + 1, item) for i, item in enumerate(items)
    )


SKILLS = {
    "summarize": skill_summarize,
    "checklist": skill_checklist,
}


def demo_skills():
    print("=" * 60)
    print("3) SKILLS - مهارات جاهزة بنستخدمها بالاسم")
    print("=" * 60)
    print("المهارات المتاحة: " + ", ".join(SKILLS))
    print()
    print(SKILLS["summarize"](PROJECT_FILES["cs201_notes.md"], 12))
    print()
    print(SKILLS["checklist"]("Data Structures"))
    print("\nالفكرة: المهارة مكتوبة مرة واحدة، وبتتنادى بالاسم في أي محادثة.")
    print()


# ---------------------------------------------------------------------------
# 4) ARTIFACTS
#    الـ artifact ملف واحد (HTML) بيقدر أي حد يفتحه ويشاركه.
# ---------------------------------------------------------------------------

def build_artifact(title, sections, path="artifact.html"):
    """بيعمل ملف HTML واحد فيه النتايج."""
    body = ""
    for heading, text in sections:
        body += "<h2>%s</h2><p>%s</p>\n" % (
            html.escape(heading),
            html.escape(text).replace("\n", "<br>"),
        )
    page = (
        "<!doctype html>\n<html lang=\"ar\" dir=\"rtl\">\n<head>\n"
        "<meta charset=\"utf-8\">\n<title>%s</title>\n"
        "<style>body{font-family:system-ui,sans-serif;max-width:720px;"
        "margin:40px auto;padding:0 16px;line-height:1.7}"
        "h1{color:#c2410c}h2{margin-top:28px}</style>\n</head>\n<body>\n"
        "<h1>%s</h1>\n%s</body>\n</html>\n"
    ) % (html.escape(title), html.escape(title), body)
    with open(path, "w", encoding="utf-8") as f:
        f.write(page)
    return path


def demo_artifacts():
    print("=" * 60)
    print("4) ARTIFACTS - مخرَج في ملف واحد")
    print("=" * 60)
    path = build_artifact(
        "ملخص مذاكرة Data Structures",
        [
            ("Linked List", PROJECT_FILES["cs201_notes.md"]),
            ("خطة المذاكرة", skill_checklist("Data Structures")),
        ],
    )
    print("اتعمل الملف: " + path + " (افتحه في المتصفح وشاركه مع أي حد).")
    print()


# ---------------------------------------------------------------------------
# 5) CONNECTORS
#    الأداة الخارجية بترجع البيانات اللي المستخدم مسموح له بيها بس.
# ---------------------------------------------------------------------------

class NotesConnector:
    """كونيكتور وهمي لملاحظات، بيحترم صلاحية كل مستخدم."""

    def __init__(self):
        self._docs = {
            "notes_public.md": {"owners": ["mark", "sara"], "text": "مواعيد المحاضرات."},
            "notes_private.md": {"owners": ["sara"], "text": "ملاحظات سارة الشخصية."},
        }

    def search(self, user, query):
        results = []
        for name, doc in self._docs.items():
            if user not in doc["owners"]:
                continue  # ممنوع: المستخدم مش من ضمن اللي ليهم صلاحية
            if query.lower() in doc["text"].lower() or query.lower() in name:
                results.append(name)
        return results


def demo_connectors():
    print("=" * 60)
    print("5) CONNECTORS - صلاحيات المستخدم")
    print("=" * 60)
    conn = NotesConnector()
    for user in ["mark", "sara"]:
        print("%s يشوف: %s" % (user, conn.search(user, "notes")))
    print("\nالفكرة: الكونيكتور بيرجع بس اللي المستخدم مسموح له بيه، "
          "مش كل الموجود في الخدمة.")
    print()


def main():
    demo_prompting()
    demo_projects()
    demo_skills()
    demo_artifacts()
    demo_connectors()
    print(json.dumps({"status": "done", "artifact": "artifact.html"},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
