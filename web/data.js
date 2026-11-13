// Every value below was produced by actually running marja's real pipeline against the real,
// committed SQU PDF (see scripts/record_gif.py and tests/test_evaluate.py) -- nothing here is
// illustrative or hand-typed to look plausible. `roles` is this repo's own light_stem()
// decomposed character-by-character; `snippet`/`match_word` are real substrings of real pages,
// found by locating the exact token whose stem matches the query's stem.
const MARJA_DEMO = [
  {
    query: "والتأجيل",
    gloss: "“and the deferral” -- two stacked prefixes",
    roles: {
      chars: ["و", "ا", "ل", "ت", "أ", "ج", "ي", "ل"],
      roles: ["prefix", "prefix", "prefix", "stem", "stem", "stem", "stem", "stem"],
      stem: "تاجيل", prefix: "وال", suffix: ""
    },
    page: 30,
    snippet: "وقد يطلب من الطالب تقديم الوثائق التي تساند طلب التأجيل من بعض الجهات",
    matchWord: "التأجيل",
    hits: [30, 41, 27, 49]
  },
  {
    query: "وانسحابها",
    gloss: "“and her withdrawal” -- prefix + possessive suffix",
    roles: {
      chars: ["و", "ا", "ن", "س", "ح", "ا", "ب", "ه", "ا"],
      roles: ["prefix", "stem", "stem", "stem", "stem", "stem", "stem", "suffix", "suffix"],
      stem: "انسحاب", prefix: "و", suffix: "ها"
    },
    page: 31,
    snippet: "وفي بعض الظروف الخاصة قد تطلب الجامعة انسحاب الطالب إجبارياً",
    matchWord: "انسحاب",
    hits: [31, 32]
  },
  {
    query: "بالممانعة",
    gloss: "“with the no-objection [letter]” -- prefix + feminine suffix",
    roles: {
      chars: ["ب", "ا", "ل", "م", "م", "ا", "ن", "ع", "ة"],
      roles: ["prefix", "prefix", "prefix", "stem", "stem", "stem", "stem", "stem", "suffix"],
      stem: "ممانع", prefix: "بال", suffix: "ة"
    },
    page: 17,
    snippet: "إحضار رسالة عدم الممانعة من الجهات التي يدرسون فيها وعلى الطلبة الحاصلين على منحة دراسية",
    matchWord: "الممانعة",
    hits: [17]
  }
];
