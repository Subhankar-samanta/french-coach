# content.py — Built-in French lesson content (A1–C1), TCF Canada focused

LESSONS = {
    "A1": [
        {
            "id": "A1_01",
            "title": "Le présent de l'indicatif — verbes réguliers",
            "level": "A1",
            "topic": "Grammar",
            "objectives": "Learn to conjugate regular -er, -ir, -re verbs in the present tense.",
            "explanation": (
                "In French, regular verbs are grouped into three families based on their infinitive ending: "
                "-ER (parler), -IR (finir), and -RE (vendre).\n\n"
                "• -ER verbs: je parle, tu parles, il/elle parle, nous parlons, vous parlez, ils/elles parlent\n"
                "• -IR verbs: je finis, tu finis, il/elle finit, nous finissons, vous finissez, ils/elles finissent\n"
                "• -RE verbs: je vends, tu vends, il/elle vend, nous vendons, vous vendez, ils/elles vendent"
            ),
            "examples": [
                "Je parle français. (I speak French.)",
                "Tu finis tes devoirs. (You finish your homework.)",
                "Elle vend des fleurs. (She sells flowers.)",
            ],
            "tags": ["present tense", "verbs", "conjugation"],
        },
        {
            "id": "A1_02",
            "title": "Les articles définis et indéfinis",
            "level": "A1",
            "topic": "Grammar",
            "objectives": "Understand and use definite (le, la, les) and indefinite (un, une, des) articles.",
            "explanation": (
                "French nouns have a gender (masculine or feminine) and a number (singular or plural).\n\n"
                "Definite articles (the): le (masc. sing.), la (fem. sing.), l' (before vowel), les (plural)\n"
                "Indefinite articles (a/an/some): un (masc. sing.), une (fem. sing.), des (plural)\n\n"
                "Examples:\n"
                "• le livre (the book), la maison (the house), les enfants (the children)\n"
                "• un chat (a cat), une pomme (an apple), des amis (some friends)"
            ),
            "examples": [
                "Je lis le livre. (I read the book.)",
                "Elle mange une pomme. (She eats an apple.)",
                "Nous avons des amis. (We have some friends.)",
            ],
            "tags": ["articles", "gender", "nouns"],
        },
        {
            "id": "A1_03",
            "title": "Se présenter — Vocabulaire de base",
            "level": "A1",
            "topic": "Vocabulary / Communication",
            "objectives": "Introduce yourself and ask basic personal information questions.",
            "explanation": (
                "Key phrases for introductions:\n"
                "• Je m'appelle... (My name is...)\n"
                "• J'ai ... ans. (I am ... years old.)\n"
                "• Je suis de... / J'habite à... (I am from... / I live in...)\n"
                "• Je parle... (I speak...)\n"
                "• Quelle est votre profession? / Je suis étudiant(e) / professeur / médecin.\n\n"
                "Questions:\n"
                "• Comment vous appelez-vous? (What is your name?)\n"
                "• D'où venez-vous? (Where are you from?)\n"
                "• Quel âge avez-vous? (How old are you?)"
            ),
            "examples": [
                "Je m'appelle Marie. J'ai 25 ans.",
                "J'habite à Paris. Je suis étudiante.",
                "Je parle français et anglais.",
            ],
            "tags": ["introduction", "vocabulary", "communication"],
        },
    ],
    "A2": [
        {
            "id": "A2_01",
            "title": "Le passé composé",
            "level": "A2",
            "topic": "Grammar",
            "objectives": "Form and use the passé composé to talk about past events.",
            "explanation": (
                "The passé composé is formed with an auxiliary verb (avoir or être) + past participle.\n\n"
                "With AVOIR: j'ai parlé, tu as fini, il a vendu...\n"
                "With ÊTRE (mainly movement/state verbs + reflexive): je suis allé(e), tu es parti(e)...\n\n"
                "Past participle formation:\n"
                "• -ER verbs → -é (parler → parlé)\n"
                "• -IR verbs → -i (finir → fini)\n"
                "• -RE verbs → -u (vendre → vendu)\n\n"
                "Irregular: faire → fait, prendre → pris, voir → vu, être → été, avoir → eu"
            ),
            "examples": [
                "J'ai mangé une pizza hier. (I ate a pizza yesterday.)",
                "Elle est allée au cinéma. (She went to the cinema.)",
                "Nous avons fini le projet. (We finished the project.)",
            ],
            "tags": ["past tense", "passé composé", "auxiliary"],
        },
        {
            "id": "A2_02",
            "title": "Les prépositions de lieu",
            "level": "A2",
            "topic": "Grammar / Vocabulary",
            "objectives": "Use prepositions to describe location and direction.",
            "explanation": (
                "Common prepositions of place:\n"
                "• à (at/in/to): Je suis à Paris.\n"
                "• dans (in/inside): Le chat est dans la boîte.\n"
                "• sur (on): Le livre est sur la table.\n"
                "• sous (under): Les chaussures sont sous le lit.\n"
                "• devant (in front of): Il attend devant la porte.\n"
                "• derrière (behind): Le jardin est derrière la maison.\n"
                "• entre (between): L'école est entre la banque et la poste.\n"
                "• près de (near): L'hôtel est près de la gare."
            ),
            "examples": [
                "Le supermarché est près de chez moi.",
                "Mets le sac sous la chaise.",
                "La pharmacie est entre le café et la boulangerie.",
            ],
            "tags": ["prepositions", "location", "vocabulary"],
        },
    ],
    "B1": [
        {
            "id": "B1_01",
            "title": "L'imparfait",
            "level": "B1",
            "topic": "Grammar",
            "objectives": "Use the imparfait to describe past habits, states, and ongoing actions.",
            "explanation": (
                "The imparfait is used for:\n"
                "1. Habitual past actions: Quand j'étais enfant, je jouais au foot.\n"
                "2. Descriptions in the past: Il faisait beau ce jour-là.\n"
                "3. Ongoing actions interrupted by another: Je lisais quand il est arrivé.\n\n"
                "Formation: Take the nous form of the present tense, remove -ons, add endings:\n"
                "-ais, -ais, -ait, -ions, -iez, -aient\n\n"
                "Example with 'parler' (nous parlons → parl-):\n"
                "je parlais, tu parlais, il parlait, nous parlions, vous parliez, ils parlaient\n\n"
                "Exception: être → j'étais, tu étais, il était..."
            ),
            "examples": [
                "Quand j'étais jeune, j'habitais à Lyon.",
                "Il pleuvait quand nous sommes sortis.",
                "Elle lisait un roman tous les soirs.",
            ],
            "tags": ["imparfait", "past tense", "description"],
        },
        {
            "id": "B1_02",
            "title": "Le futur simple",
            "level": "B1",
            "topic": "Grammar",
            "objectives": "Use the futur simple to talk about future plans and predictions.",
            "explanation": (
                "The futur simple is formed by adding endings to the infinitive (drop final -e for -RE verbs):\n"
                "-ai, -as, -a, -ons, -ez, -ont\n\n"
                "Regular: parler → je parlerai, finir → je finirai, vendre → je vendrai\n\n"
                "Irregular stems (must memorize):\n"
                "• être → ser- (je serai)\n"
                "• avoir → aur- (j'aurai)\n"
                "• aller → ir- (j'irai)\n"
                "• faire → fer- (je ferai)\n"
                "• pouvoir → pourr- (je pourrai)\n"
                "• vouloir → voudr- (je voudrai)\n"
                "• venir → viendr- (je viendrai)"
            ),
            "examples": [
                "Demain, je parlerai à mon professeur.",
                "L'année prochaine, nous irons au Canada.",
                "Elle sera médecin dans cinq ans.",
            ],
            "tags": ["future tense", "futur simple", "predictions"],
        },
        {
            "id": "B1_03",
            "title": "Exprimer son opinion — TCF Communication",
            "level": "B1",
            "topic": "Communication / TCF Canada",
            "objectives": "Express opinions, agree, disagree, and justify a point of view.",
            "explanation": (
                "Expressing opinion:\n"
                "• Je pense que... / Je crois que... / À mon avis...\n"
                "• Il me semble que... / Selon moi...\n\n"
                "Agreeing:\n"
                "• Je suis d'accord. / Tout à fait. / Exactement.\n\n"
                "Disagreeing:\n"
                "• Je ne suis pas d'accord. / Au contraire. / Pas forcément.\n\n"
                "Justifying:\n"
                "• Parce que... / Car... / En effet... / C'est pourquoi...\n\n"
                "TCF tip: In the oral production section, always give your opinion AND justify it with at least one reason."
            ),
            "examples": [
                "À mon avis, apprendre une langue étrangère est très important.",
                "Je pense que le télétravail a des avantages, car il réduit le temps de trajet.",
                "Je ne suis pas d'accord avec cette idée parce qu'elle ignore les besoins sociaux.",
            ],
            "tags": ["opinion", "communication", "TCF", "oral"],
        },
    ],
    "B2": [
        {
            "id": "B2_01",
            "title": "Le subjonctif présent",
            "level": "B2",
            "topic": "Grammar",
            "objectives": "Understand and use the present subjunctive after expressions of doubt, emotion, and necessity.",
            "explanation": (
                "The subjunctive is used after:\n"
                "• Necessity: Il faut que, il est nécessaire que\n"
                "• Emotion: Je suis content(e) que, j'ai peur que\n"
                "• Doubt/opinion: Je doute que, il est possible que\n"
                "• Wish/desire: Je veux que, je souhaite que\n"
                "• Conjunctions: bien que, pour que, avant que, à moins que\n\n"
                "Formation: Take the ils/elles present form, remove -ent, add:\n"
                "-e, -es, -e, -ions, -iez, -ent\n\n"
                "Irregular: être (soit), avoir (ait), aller (aille), faire (fasse), pouvoir (puisse), savoir (sache)"
            ),
            "examples": [
                "Il faut que tu finisses tes devoirs.",
                "Je suis contente qu'il soit là.",
                "Bien qu'il fasse froid, nous sortons.",
            ],
            "tags": ["subjunctive", "subjonctif", "mood", "grammar"],
        },
        {
            "id": "B2_02",
            "title": "Le conditionnel présent",
            "level": "B2",
            "topic": "Grammar",
            "objectives": "Use the conditional to express hypothetical situations, polite requests, and advice.",
            "explanation": (
                "The conditional is formed with the futur simple stem + imparfait endings:\n"
                "-ais, -ais, -ait, -ions, -iez, -aient\n\n"
                "Uses:\n"
                "1. Hypothetical (with si + imparfait): Si j'avais de l'argent, j'achèterais une maison.\n"
                "2. Polite requests: Je voudrais un café, s'il vous plaît.\n"
                "3. Advice: Tu devrais étudier davantage.\n"
                "4. Unverified information: Le président serait malade.\n\n"
                "Key irregular stems (same as futur): être→ser-, avoir→aur-, aller→ir-, faire→fer-"
            ),
            "examples": [
                "Si j'étais riche, je voyagerais partout dans le monde.",
                "Pourriez-vous m'aider, s'il vous plaît?",
                "Il devrait consulter un médecin.",
            ],
            "tags": ["conditional", "conditionnel", "hypothesis", "politeness"],
        },
    ],
    "C1": [
        {
            "id": "C1_01",
            "title": "Les connecteurs logiques avancés",
            "level": "C1",
            "topic": "Writing / Communication",
            "objectives": "Use advanced logical connectors to structure complex arguments.",
            "explanation": (
                "Advanced connectors for written and oral production:\n\n"
                "Addition: de plus, en outre, par ailleurs, qui plus est\n"
                "Opposition: cependant, néanmoins, toutefois, or, en revanche, malgré cela\n"
                "Cause: étant donné que, vu que, puisque, du fait que\n"
                "Consequence: ainsi, donc, par conséquent, c'est pourquoi, de ce fait\n"
                "Concession: bien que (+subj.), quoique (+subj.), même si, certes... mais\n"
                "Illustration: notamment, en particulier, à titre d'exemple, tel que\n\n"
                "TCF tip: Using varied connectors in the written production section significantly improves your score."
            ),
            "examples": [
                "Le projet est ambitieux; néanmoins, il reste réalisable.",
                "Étant donné que les ressources sont limitées, il faut prioriser.",
                "Bien qu'il soit difficile, cet objectif est atteignable.",
            ],
            "tags": ["connectors", "writing", "argumentation", "TCF", "C1"],
        },
        {
            "id": "C1_02",
            "title": "Le discours indirect et la concordance des temps",
            "level": "C1",
            "topic": "Grammar",
            "objectives": "Master reported speech and sequence of tenses.",
            "explanation": (
                "Reported speech (discours indirect) shifts tenses:\n\n"
                "Direct → Indirect (when main verb is past):\n"
                "• présent → imparfait: 'Je travaille' → Il a dit qu'il travaillait.\n"
                "• passé composé → plus-que-parfait: 'J'ai fini' → Il a dit qu'il avait fini.\n"
                "• futur simple → conditionnel présent: 'Je viendrai' → Il a dit qu'il viendrait.\n"
                "• impératif → de + infinitif: 'Viens!' → Il m'a demandé de venir.\n\n"
                "Pronouns and time expressions also change:\n"
                "• aujourd'hui → ce jour-là, demain → le lendemain, hier → la veille"
            ),
            "examples": [
                "Elle a dit: 'Je suis fatiguée.' → Elle a dit qu'elle était fatiguée.",
                "Il a demandé: 'Viendras-tu?' → Il a demandé si je viendrais.",
                "Le prof a dit: 'Finissez l'exercice.' → Le prof nous a demandé de finir l'exercice.",
            ],
            "tags": ["reported speech", "discours indirect", "tenses", "C1"],
        },
    ],
}

LEVELS = ["A1", "A2", "B1", "B2", "C1"]

LEVEL_DESCRIPTIONS = {
    "A1": "Beginner — Basic phrases and everyday expressions",
    "A2": "Elementary — Simple sentences on familiar topics",
    "B1": "Intermediate — Main points on familiar matters",
    "B2": "Upper-Intermediate — Complex texts and abstract topics",
    "C1": "Advanced — Fluent, spontaneous, flexible use of French",
}


def get_lessons_for_level(level: str):
    return LESSONS.get(level.upper(), [])


def get_lesson_by_id(lesson_id: str):
    for level_lessons in LESSONS.values():
        for lesson in level_lessons:
            if lesson["id"] == lesson_id:
                return lesson
    return None


def get_first_lesson(level: str):
    lessons = get_lessons_for_level(level)
    return lessons[0] if lessons else None


def get_next_lesson(current_lesson_id: str):
    all_lessons = []
    for level in LEVELS:
        all_lessons.extend(LESSONS.get(level, []))
    for i, lesson in enumerate(all_lessons):
        if lesson["id"] == current_lesson_id and i + 1 < len(all_lessons):
            return all_lessons[i + 1]
    return None


def format_lesson(lesson: dict) -> str:
    text = (
        f"📚 *{lesson['title']}*\n"
        f"🎯 Level: {lesson['level']} | Topic: {lesson['topic']}\n\n"
        f"*Objectives:* {lesson['objectives']}\n\n"
        f"*Explanation:*\n{lesson['explanation']}\n\n"
        f"*Examples:*\n"
    )
    for ex in lesson["examples"]:
        text += f"  • {ex}\n"
    return text
