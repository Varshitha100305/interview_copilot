import re
import random
import streamlit as st
import PyPDF2

st.set_page_config(page_title="AI Interview Copilot", page_icon="AI", layout="wide")

TRACK_CONFIG = {
    "core": {
        "label": "Core Technical Questions",
        "description": "Core programming fundamentals, OOP, APIs, debugging, testing, and software engineering basics.",
        "accent": "#14532d",
    },
    "dsa": {
        "label": "DSA Questions",
        "description": "Arrays, strings, trees, graphs, recursion, complexity analysis, and interview-style problem solving.",
        "accent": "#1d4ed8",
    },
    "programming": {
        "label": "Programming Questions",
        "description": "Hands-on coding questions from basic logic to implementation-heavy practical problems.",
        "accent": "#7c3aed",
    },
    "aiml": {
        "label": "AI/ML Questions",
        "description": "Machine learning, model evaluation, feature engineering, deep learning, and deployment concepts.",
        "accent": "#b45309",
    },
    "sql": {
        "label": "SQL/Databases Questions",
        "description": "SQL, joins, indexing, normalization, transactions, database design, and performance tuning.",
        "accent": "#0f766e",
    },
}

SKILL_KEYWORDS = [
    "python", "java", "c++", "javascript", "typescript", "react", "node", "django",
    "flask", "fastapi", "sql", "mysql", "postgresql", "mongodb", "aws", "azure",
    "gcp", "docker", "kubernetes", "git", "html", "css", "machine learning",
    "deep learning", "nlp", "data structures", "algorithms", "oop", "api", "rest",
    "microservices", "streamlit", "pandas", "numpy", "tensorflow", "pytorch",
    "power bi", "tableau",
]

ML_SKILLS = {"machine learning", "deep learning", "nlp", "tensorflow", "pytorch", "pandas", "numpy"}
DB_SKILLS = {"sql", "mysql", "postgresql", "mongodb"}


def inject_styles():
    st.markdown(
        """
        <style>
        .stApp {
            background: linear-gradient(180deg, #f8fafc 0%, #eef6ff 100%);
            color: #0f172a;
        }
        .hero-card, .track-card, .metric-card {
            background: rgba(255, 255, 255, 0.88);
            border: 1px solid rgba(148, 163, 184, 0.22);
            border-radius: 20px;
            padding: 1.1rem 1.2rem;
            box-shadow: 0 10px 30px rgba(15, 23, 42, 0.06);
        }
        .hero-title {
            font-size: 2rem;
            font-weight: 700;
            margin-bottom: 0.3rem;
            color: #0f172a;
        }
        .hero-subtitle {
            color: #475569;
            font-size: 1rem;
            line-height: 1.5;
        }
        .section-title {
            font-size: 1.1rem;
            font-weight: 700;
            color: #0f172a;
            margin-bottom: 0.5rem;
        }
        .focus-chip {
            display: inline-block;
            background: #e0f2fe;
            color: #075985;
            border-radius: 999px;
            padding: 0.3rem 0.7rem;
            font-size: 0.84rem;
            margin: 0.15rem 0.2rem 0 0;
        }
        .small-note {
            color: #64748b;
            font-size: 0.92rem;
        }
        div.stButton > button {
            border-radius: 12px;
            border: 1px solid rgba(15, 23, 42, 0.12);
            padding: 0.6rem 1rem;
            font-weight: 600;
            background: linear-gradient(135deg, #0f172a 0%, #1d4ed8 100%);
            color: white;
            box-shadow: 0 10px 24px rgba(29, 78, 216, 0.25);
        }
        div.stButton > button:hover {
            background: linear-gradient(135deg, #1e293b 0%, #2563eb 100%);
            color: white;
            border: 1px solid rgba(255, 255, 255, 0.18);
        }
        div.stButton > button:focus {
            color: white;
            border: 1px solid rgba(255, 255, 255, 0.28);
        }
        div[data-testid="stFileUploader"] {
            background: rgba(255, 255, 255, 0.92);
            border: 1px solid rgba(59, 130, 246, 0.18);
            border-radius: 18px;
            padding: 0.8rem 0.9rem;
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.05);
        }
        div[data-testid="stTextInputRootElement"] > div,
        div[data-testid="stNumberInputContainer"] > div,
        div[data-baseweb="select"] > div,
        div[data-testid="stTextArea"] textarea,
        div[data-testid="stSlider"] {
            border-radius: 14px !important;
        }
        div[data-testid="stTextInputRootElement"] input,
        div[data-testid="stTextArea"] textarea {
            background: #ffffff !important;
            border: 1px solid rgba(59, 130, 246, 0.22) !important;
            box-shadow: 0 4px 14px rgba(59, 130, 246, 0.06);
            color: #0f172a !important;
            -webkit-text-fill-color: #0f172a !important;
            caret-color: #0f172a !important;
        }
        div[data-testid="stTextInputRootElement"] input::placeholder,
        div[data-testid="stTextArea"] textarea::placeholder {
            color: #94a3b8 !important;
            -webkit-text-fill-color: #94a3b8 !important;
        }
        label[data-testid="stWidgetLabel"] p {
            font-weight: 600;
            color: #0f172a;
        }
        .form-card {
            background: linear-gradient(180deg, rgba(255,255,255,0.95), rgba(248,250,252,0.95));
            border: 1px solid rgba(148, 163, 184, 0.22);
            border-radius: 22px;
            padding: 1.2rem;
            box-shadow: 0 14px 36px rgba(15, 23, 42, 0.06);
        }
        .assistant-launcher button {
            background: linear-gradient(135deg, #f97316 0%, #ec4899 100%) !important;
            color: #ffffff !important;
            border: 2px solid rgba(255, 255, 255, 0.55) !important;
            box-shadow: 0 16px 30px rgba(236, 72, 153, 0.28) !important;
            font-size: 1rem !important;
            font-weight: 700 !important;
        }
        .assistant-launcher button:hover {
            background: linear-gradient(135deg, #fb923c 0%, #db2777 100%) !important;
            transform: translateY(-1px);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def extract_resume_text(file):
    reader = PyPDF2.PdfReader(file)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text


def extract_resume_skills(resume_text):
    resume_lower = resume_text.lower()
    matched = [skill for skill in SKILL_KEYWORDS if skill in resume_lower]
    if matched:
        return matched[:12]

    tokens = re.findall(r"[A-Za-z][A-Za-z0-9+#.\-]{2,}", resume_text)
    common_words = {
        "with", "that", "this", "from", "have", "using", "used", "your", "and",
        "for", "the", "are", "you", "build", "built", "project", "projects",
        "experience", "worked", "work", "developed", "application",
    }
    unique = []
    for token in tokens:
        lowered = token.lower()
        if lowered in common_words or lowered in unique:
            continue
        unique.append(lowered)
    return unique[:12]


def choose_primary_skills(skills):
    default_core = next((skill for skill in skills if skill not in ML_SKILLS and skill not in DB_SKILLS), "python")
    default_ml = next((skill for skill in skills if skill in ML_SKILLS), "machine learning")
    default_db = next((skill for skill in skills if skill in DB_SKILLS), "sql")
    return default_core, default_ml, default_db


def make_question(text, category, skills, expected_points, solution):
    return {
        "text": text,
        "category": category,
        "skills": skills,
        "expected_points": expected_points,
        "solution": solution,
    }


def build_dynamic_question_sets(skills, company, role, core_skill, ml_skill, db_skill):
    secondary_core = [skill for skill in skills if skill not in ML_SKILLS and skill not in DB_SKILLS][:4]
    if core_skill not in secondary_core:
        secondary_core.insert(0, core_skill)
    secondary_core = secondary_core[:4] or [core_skill]

    core_dynamic = [
        make_question(
            f"How would you structure a {core_skill} service for {company} so it remains testable and maintainable as the team grows?",
            "Core Technical",
            [core_skill, "architecture"],
            [["modular"], ["separation of concerns"], ["testing"], ["maintainability"]],
            "A strong answer discusses modular boundaries, dependency management, testing strategy, and code ownership so the service can evolve without becoming tightly coupled.",
        ),
        make_question(
            f"What engineering tradeoffs would you consider when choosing between monolith and microservices for a {role} system?",
            "Core Technical",
            ["architecture", "microservices"],
            [["tradeoff"], ["deployment"], ["complexity"], ["scale", "team"]],
            "Compare simplicity and easier debugging in a monolith with team autonomy and scaling flexibility in microservices. Strong answers explain that the right choice depends on complexity, team size, deployment model, and operational maturity.",
        ),
        make_question(
            "How would you secure secrets and configuration values across development, testing, and production environments?",
            "Core Technical",
            ["security"],
            [["environment variables", "secret manager"], ["no hardcoding"], ["access control"], ["rotation", "audit"]],
            "Use environment-specific secret management, avoid hardcoding, restrict access, and rotate secrets regularly. Good answers also mention auditing and secure CI/CD handling.",
        ),
        make_question(
            "How do caching strategies improve system performance, and what can go wrong if caching is designed poorly?",
            "Core Technical",
            ["performance"],
            [["cache"], ["latency"], ["stale data"], ["invalidation"]],
            "Caching reduces latency and load on backing systems, but poor invalidation or consistency design can serve stale data or create correctness issues. Strong answers mention eviction, TTLs, and invalidation strategy.",
        ),
        make_question(
            "What is the difference between horizontal scaling and vertical scaling?",
            "Core Technical",
            ["system design"],
            [["horizontal"], ["vertical"], ["cost", "limit"], ["reliability", "availability"]],
            "Vertical scaling adds more resources to a single machine, while horizontal scaling adds more machines. Strong answers mention limits, fault tolerance, and operational tradeoffs.",
        ),
        make_question(
            "How would you handle backward compatibility when changing a public API used by clients?",
            "Core Technical",
            ["api"],
            [["versioning"], ["deprecation"], ["compatibility"], ["communication", "testing"]],
            "Use API versioning, deprecation windows, compatibility testing, and clear communication with clients. Strong answers avoid breaking consumers abruptly.",
        ),
    ]

    for skill in secondary_core[:3]:
        core_dynamic.append(
            make_question(
                f"What are the most important production concerns when building with {skill} in a {role} environment?",
                "Core Technical",
                [skill],
                [["reliability"], ["testing"], ["performance"], ["maintainability"]],
                f"A strong answer explains reliability, performance, maintainability, and testing concerns specific to {skill}, ideally using a practical example from a real project.",
            )
        )

    dsa_dynamic = [
        make_question(
            "Write code to reverse a linked list iteratively and explain why the pointer updates are safe.",
            "DSA",
            ["linked list"],
            [["prev", "current", "next"], ["iterate"], ["reverse pointers"], ["o(n)", "o(1)"]],
            add_code_block(
                "Track previous, current, and next nodes while iterating once. Reassign pointers safely in sequence so the list is reversed without losing access to the remaining nodes.",
                "def reverse_linked_list(head):\n    prev = None\n    current = head\n    while current:\n        nxt = current.next\n        current.next = prev\n        prev = current\n        current = nxt\n    return prev",
            ),
        ),
        make_question(
            "Write code to check whether a string is a palindrome after removing spaces and punctuation.",
            "DSA",
            ["strings"],
            [["normalize"], ["two pointers"], ["compare"], ["linear"]],
            add_code_block(
                "Normalize the string to alphanumeric lowercase characters, then use two pointers moving inward to compare characters.",
                "def is_palindrome(text):\n    cleaned = ''.join(ch.lower() for ch in text if ch.isalnum())\n    left, right = 0, len(cleaned) - 1\n    while left < right:\n        if cleaned[left] != cleaned[right]:\n            return False\n        left += 1\n        right -= 1\n    return True",
            ),
        ),
        make_question(
            "How would you find the kth largest element in an array, and which approaches would you compare in an interview?",
            "DSA",
            ["arrays", "heap"],
            [["sort", "heap", "quickselect"], ["time complexity"], ["tradeoff"], ["memory"]],
            "Compare sorting, min-heap, and quickselect. A strong answer explains when each approach is acceptable and the related time and space tradeoffs.",
        ),
        make_question(
            "Write code to validate balanced parentheses in an expression.",
            "DSA",
            ["stack"],
            [["stack"], ["push", "pop"], ["mapping"], ["valid when empty"]],
            add_code_block(
                "Use a stack for opening brackets and match each closing bracket against the latest opening bracket.",
                "def is_balanced(expr):\n    pairs = {')': '(', ']': '[', '}': '{'}\n    stack = []\n    for ch in expr:\n        if ch in pairs.values():\n            stack.append(ch)\n        elif ch in pairs:\n            if not stack or stack.pop() != pairs[ch]:\n                return False\n    return not stack",
            ),
        ),
        make_question(
            "How do you detect cycles in a graph using DFS?",
            "DSA",
            ["graph"],
            [["visited"], ["recursion stack", "state"], ["dfs"], ["directed", "cycle"]],
            "Use DFS with visited state tracking and a recursion stack or color-marking approach. A cycle exists if DFS reaches a node currently in the active recursion path.",
        ),
        make_question(
            "What patterns help you recognize a sliding window problem quickly?",
            "DSA",
            ["arrays", "strings"],
            [["contiguous"], ["expand", "shrink"], ["constraint"], ["optimize repeated work"]],
            "Look for contiguous subarray or substring requirements, conditions that can be maintained incrementally, and repeated brute-force scans that can be optimized by expanding and shrinking a window.",
        ),
        make_question(
            "Write code to find the first non-repeating character in a string.",
            "DSA",
            ["strings", "hash map"],
            [["count frequency"], ["second pass"], ["first unique"], ["linear"]],
            add_code_block(
                "Count character frequencies first, then scan the string again to return the first character with count one.",
                "from collections import Counter\n\ndef first_non_repeating_char(text):\n    counts = Counter(text)\n    for ch in text:\n        if counts[ch] == 1:\n            return ch\n    return None",
            ),
        ),
        make_question(
            "How would you approach top-k problems efficiently?",
            "DSA",
            ["heap"],
            [["heap"], ["sorting"], ["streaming"], ["tradeoff"]],
            "A strong answer compares full sorting with heaps and explains when a min-heap is useful for streaming or memory-sensitive top-k scenarios.",
        ),
    ]

    programming_dynamic = [
        make_question(
            "Write code to merge two sorted arrays into one sorted array.",
            "Programming",
            [core_skill],
            [["two pointers"], ["compare"], ["append remaining"], ["linear"]],
            add_code_block(
                "Use two pointers to compare elements from both arrays and append the smaller value until one array is exhausted, then append the rest.",
                "def merge_sorted_arrays(a, b):\n    i = j = 0\n    merged = []\n    while i < len(a) and j < len(b):\n        if a[i] <= b[j]:\n            merged.append(a[i])\n            i += 1\n        else:\n            merged.append(b[j])\n            j += 1\n    merged.extend(a[i:])\n    merged.extend(b[j:])\n    return merged",
            ),
        ),
        make_question(
            "Write code to count the frequency of each word in a paragraph.",
            "Programming",
            [core_skill],
            [["split"], ["normalize"], ["count"], ["dictionary"]],
            add_code_block(
                "Normalize the text, split it into words, and count frequencies using a dictionary or counter.",
                "from collections import Counter\nimport re\n\ndef word_frequencies(text):\n    words = re.findall(r\"\\b\\w+\\b\", text.lower())\n    return dict(Counter(words))",
            ),
        ),
        make_question(
            f"Write code to build a small in-memory cache for repeated {core_skill} computations.",
            "Programming",
            [core_skill],
            [["dictionary"], ["cache key"], ["reuse"], ["return cached result"]],
            add_code_block(
                "Use a dictionary keyed by input parameters so repeated calls can reuse a previously computed result.",
                "cache = {}\n\ndef cached_square(n):\n    if n not in cache:\n        cache[n] = n * n\n    return cache[n]",
            ),
        ),
        make_question(
            "Write code to flatten a nested list of integers.",
            "Programming",
            [core_skill],
            [["recursion", "stack"], ["iterate"], ["collect"], ["return result"]],
            add_code_block(
                "Use recursion to visit each element. If the element is a list, recurse into it; otherwise append the integer to the result.",
                "def flatten_list(items):\n    result = []\n    for item in items:\n        if isinstance(item, list):\n            result.extend(flatten_list(item))\n        else:\n            result.append(item)\n    return result",
            ),
        ),
        make_question(
            "Write code to check whether two strings are anagrams.",
            "Programming",
            [core_skill],
            [["normalize"], ["count frequency"], ["compare"], ["same characters"]],
            add_code_block(
                "Normalize both strings and compare their character counts.",
                "from collections import Counter\n\ndef are_anagrams(a, b):\n    cleaned_a = ''.join(ch.lower() for ch in a if ch.isalnum())\n    cleaned_b = ''.join(ch.lower() for ch in b if ch.isalnum())\n    return Counter(cleaned_a) == Counter(cleaned_b)",
            ),
        ),
        make_question(
            f"Write a reusable input sanitizer for a {core_skill} web service.",
            "Programming",
            [core_skill],
            [["strip"], ["validate"], ["clean"], ["safe defaults"]],
            add_code_block(
                "A simple sanitizer trims whitespace, normalizes empty values, and returns clean input for later validation.",
                "def sanitize_input(value):\n    if value is None:\n        return ''\n    return str(value).strip()",
            ),
        ),
        make_question(
            "How would you refactor a long function into smaller reusable units?",
            "Programming",
            ["refactoring"],
            [["identify responsibilities"], ["extract functions"], ["clear names"], ["test behavior"]],
            "A strong answer explains how to split responsibilities, extract pure helper functions, preserve behavior with tests, and improve readability through naming and smaller units.",
        ),
        make_question(
            "Write code to group records by a key and compute summary counts.",
            "Programming",
            [core_skill],
            [["iterate"], ["dictionary"], ["group"], ["count"]],
            add_code_block(
                "Iterate through records, use the grouping key to organize items, and maintain summary counts in a dictionary.",
                "from collections import defaultdict\n\ndef group_by_key(records, key_name):\n    grouped = defaultdict(list)\n    for record in records:\n        grouped[record[key_name]].append(record)\n    return {key: {'count': len(items), 'items': items} for key, items in grouped.items()}",
            ),
        ),
    ]

    aiml_dynamic = [
        make_question(
            "What is feature leakage, and how can it silently break an ML project?",
            "AI/ML",
            [ml_skill],
            [["future information"], ["leakage"], ["inflated performance"], ["proper split", "pipeline"]],
            "Feature leakage happens when training data includes information unavailable at prediction time. It inflates offline performance and causes poor real-world results. Prevention depends on careful splitting and feature pipeline design.",
        ),
        make_question(
            "How would you choose between logistic regression, random forest, and gradient boosting for a classification problem?",
            "AI/ML",
            [ml_skill],
            [["baseline"], ["interpretability"], ["non-linear"], ["performance", "tradeoff"]],
            "Compare baseline simplicity and interpretability in logistic regression with stronger non-linear modeling from random forests and gradient boosting. Strong answers mention data size, interpretability, and tuning cost.",
        ),
        make_question(
            "Why is cross-validation useful, and when can it still mislead you?",
            "AI/ML",
            [ml_skill],
            [["multiple splits"], ["robust estimate"], ["leakage"], ["wrong split strategy"]],
            "Cross-validation reduces dependence on a single train-validation split, but it can still mislead if leakage exists or the split strategy ignores time order, grouping, or distribution shifts.",
        ),
        make_question(
            "How would you handle class imbalance in a real-world ML problem?",
            "AI/ML",
            [ml_skill],
            [["resampling"], ["class weights"], ["metrics"], ["threshold tuning"]],
            "Common approaches include class weighting, over- or under-sampling, better evaluation metrics like precision-recall, and threshold tuning based on business cost.",
        ),
        make_question(
            "What is the difference between batch inference and real-time inference?",
            "AI/ML",
            [ml_skill],
            [["batch"], ["real-time"], ["latency"], ["throughput", "use case"]],
            "Batch inference processes many predictions together and optimizes throughput, while real-time inference prioritizes low latency for online use cases. The right choice depends on product requirements.",
        ),
        make_question(
            "How do confusion matrices help you analyze classification performance?",
            "AI/ML",
            [ml_skill],
            [["true positive"], ["false positive"], ["true negative"], ["false negative"]],
            "A confusion matrix shows correct and incorrect prediction types, which helps explain errors more clearly than a single aggregate metric.",
        ),
        make_question(
            "Why do we split data into train, validation, and test sets?",
            "AI/ML",
            [ml_skill],
            [["train"], ["validation"], ["test"], ["generalization"]],
            "Training data fits the model, validation data helps tune choices, and the test set estimates final generalization. A strong answer stresses keeping the test set untouched until the end.",
        ),
        make_question(
            f"What practical risks would you watch for when deploying an {ml_skill} model at {company}?",
            "AI/ML",
            [ml_skill],
            [["drift"], ["latency"], ["monitoring"], ["fallback", "retraining"]],
            "A strong answer covers model drift, latency, bad predictions, observability, retraining triggers, and fallback behavior when the model is unreliable.",
        ),
    ]

    sql_dynamic = [
        make_question(
            "Write a query to return the top 3 departments by average salary.",
            "SQL/Databases",
            [db_skill, "sql"],
            [["group by"], ["avg"], ["order by"], ["limit"]],
            "A strong query groups by department, computes AVG(salary), orders descending, and limits the result to three rows.\n\n```sql\nSELECT department_id, AVG(salary) AS avg_salary\nFROM employees\nGROUP BY department_id\nORDER BY avg_salary DESC\nLIMIT 3;\n```",
        ),
        make_question(
            "Write a query to find duplicate email addresses in a users table.",
            "SQL/Databases",
            [db_skill, "sql"],
            [["group by"], ["count"], ["having"], ["duplicate"]],
            "A strong query groups by email and filters groups whose count is greater than one.\n\n```sql\nSELECT email, COUNT(*) AS duplicate_count\nFROM users\nGROUP BY email\nHAVING COUNT(*) > 1;\n```",
        ),
        make_question(
            "How do foreign keys improve data integrity?",
            "SQL/Databases",
            [db_skill],
            [["relationships"], ["referential integrity"], ["invalid references"], ["consistency"]],
            "Foreign keys enforce valid relationships between tables and prevent orphaned or invalid references, improving consistency across the schema.",
        ),
        make_question(
            "What is the difference between clustered and non-clustered indexes?",
            "SQL/Databases",
            [db_skill],
            [["clustered"], ["non-clustered"], ["physical order"], ["lookup tradeoff"]],
            "A clustered index affects the physical order of rows, while a non-clustered index stores a separate searchable structure. Strong answers mention lookup tradeoffs and storage impact.",
        ),
        make_question(
            "How would you model one-to-many and many-to-many relationships in SQL?",
            "SQL/Databases",
            [db_skill],
            [["foreign key"], ["junction table"], ["relationship"], ["normalization"]],
            "One-to-many uses a foreign key on the many side. Many-to-many uses a junction table with foreign keys to both related tables.",
        ),
        make_question(
            "What causes deadlocks in databases, and how would you reduce them?",
            "SQL/Databases",
            [db_skill],
            [["deadlock"], ["locking order"], ["transactions"], ["short transactions"]],
            "Deadlocks occur when transactions wait on each other in a cycle. Reduce them with consistent lock ordering, shorter transactions, smaller lock scope, and retry logic.",
        ),
        make_question(
            "How would you choose partitioning or sharding strategies for large datasets?",
            "SQL/Databases",
            [db_skill],
            [["partition key"], ["query pattern"], ["distribution"], ["tradeoff"]],
            "Choose partitioning based on access patterns, key distribution, and operational complexity. Strong answers explain why poor keys create hotspots or uneven load.",
        ),
        make_question(
            f"What database design decisions would matter most for a high-scale product at {company}?",
            "SQL/Databases",
            [db_skill],
            [["schema"], ["indexing"], ["scale"], ["consistency", "performance"]],
            "A strong answer covers schema shape, indexing, transaction boundaries, read/write patterns, and scaling choices that balance consistency and performance.",
        ),
    ]

    return {
        "core": core_dynamic,
        "dsa": dsa_dynamic,
        "programming": programming_dynamic,
        "aiml": aiml_dynamic,
        "sql": sql_dynamic,
    }


def build_resume_variation_sets(skills, company, role, core_skill, ml_skill, db_skill):
    non_ml_db_skills = [skill for skill in skills if skill not in ML_SKILLS and skill not in DB_SKILLS]
    coding_skills = non_ml_db_skills[:4] or [core_skill]
    ml_resume_skills = [skill for skill in skills if skill in ML_SKILLS][:3] or [ml_skill]
    db_resume_skills = [skill for skill in skills if skill in DB_SKILLS][:3] or [db_skill]

    core_variations = []
    for skill in coding_skills:
        core_variations.extend([
            make_question(
                f"How would you explain the architecture of a {skill}-based project from your resume to an interviewer at {company}?",
                "Core Technical",
                [skill],
                [["architecture"], ["components"], ["tradeoff"], ["impact"]],
                f"A strong answer walks through the project architecture, the major components built with {skill}, the key tradeoffs made, and the measurable impact or engineering value created.",
            ),
            make_question(
                f"What debugging strategy would you use first if a production issue appeared in a {skill} service you built for a {role} workflow?",
                "Core Technical",
                [skill, "debugging"],
                [["reproduce"], ["logs", "metrics"], ["root cause"], ["fix", "validate"]],
                f"Start by reproducing the issue if possible, inspecting logs and metrics around the {skill} service, isolating the root cause, and validating the fix with testing or monitoring.",
            ),
        ])

    dsa_variations = []
    for structure in ["array", "string", "tree", "graph"]:
        dsa_variations.append(
            make_question(
                f"What common interview patterns should you consider first when a {structure}-based DSA problem appears?",
                "DSA",
                [structure],
                [["pattern"], ["data structure"], ["complexity"], ["edge cases"]],
                f"A strong answer names common patterns for {structure} problems, chooses the right supporting data structure, discusses complexity, and covers likely edge cases before coding.",
            )
        )

    programming_variations = []
    for skill in coding_skills:
        programming_variations.extend([
            make_question(
                f"Write code to build a small reusable helper in {skill} that could realistically appear in one of your resume projects.",
                "Programming",
                [skill],
                [["function"], ["reusable"], ["clean code"], ["edge cases"]],
                add_code_block(
                    f"A strong answer should create a focused reusable helper in {skill}, keep the interface clean, and explain how edge cases would be handled in a production codebase.",
                    "def helper(values):\n    cleaned = [value for value in values if value is not None]\n    return cleaned",
                ),
            ),
            make_question(
                f"Write code to validate and transform input data in a {skill} application before it is saved or processed.",
                "Programming",
                [skill],
                [["validate"], ["transform"], ["clean"], ["return safe data"]],
                add_code_block(
                    "A good answer validates required inputs, normalizes the values, and returns safe transformed data for downstream processing.",
                    "def transform_record(record):\n    return {\n        'name': str(record.get('name', '')).strip(),\n        'active': bool(record.get('active', False)),\n    }",
                ),
            ),
        ])

    aiml_variations = []
    for skill in ml_resume_skills:
        aiml_variations.extend([
            make_question(
                f"How would you explain your hands-on experience with {skill} to an interviewer, using one project from your resume?",
                "AI/ML",
                [skill],
                [["project"], ["role"], ["model", "pipeline"], ["result", "impact"]],
                f"A strong answer ties {skill} to one concrete project, explains the problem, the pipeline or model decisions, and the measurable result or learning outcome.",
            ),
            make_question(
                f"What failure modes would you watch for in a {skill}-based model after deployment?",
                "AI/ML",
                [skill],
                [["drift"], ["latency", "quality"], ["monitoring"], ["retraining", "fallback"]],
                f"A strong answer covers model drift, quality degradation, operational latency, monitoring, and how retraining or fallback paths would be triggered for a {skill}-based solution.",
            ),
        ])

    sql_variations = []
    for skill in db_resume_skills:
        sql_variations.extend([
            make_question(
                f"How would you optimize a slow {skill} query that supports a key business workflow at {company}?",
                "SQL/Databases",
                [skill],
                [["explain plan"], ["indexes"], ["query rewrite"], ["measure improvement"]],
                f"Use the execution plan, index analysis, and selective query rewrites to reduce scanned data and improve performance. Strong answers also mention validating the improvement with measurements.",
            ),
            make_question(
                f"What schema design choices matter most when building with {skill} for a {role} application?",
                "SQL/Databases",
                [skill],
                [["tables", "relationships"], ["indexes"], ["consistency"], ["scale", "query pattern"]],
                f"A strong answer covers schema shape, relationships, index strategy, consistency needs, and the expected query patterns when using {skill} in a real application.",
            ),
        ])

    return {
        "core": core_variations,
        "dsa": dsa_variations,
        "programming": programming_variations,
        "aiml": aiml_variations,
        "sql": sql_variations,
    }


def deduplicate_questions(questions):
    seen = set()
    unique_questions = []
    for question in questions:
        key = question["text"].strip().lower()
        if key in seen:
            continue
        seen.add(key)
        unique_questions.append(question)
    return unique_questions


def tokenize_requirements(requirements_text):
    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9+#\-]{2,}", requirements_text.lower())
    stop_words = {
        "with", "that", "this", "from", "into", "their", "there", "should", "would",
        "about", "which", "where", "these", "those", "based", "focus", "questions",
        "question", "need", "want", "more", "like", "have", "using", "used",
    }
    return [token for token in tokens if token not in stop_words]


def score_question_against_requirements(question, requirement_tokens):
    if not requirement_tokens:
        return 0
    haystack = " ".join(
        [question["text"], question["category"], " ".join(question["skills"])]
    ).lower()
    return sum(1 for token in requirement_tokens if token in haystack)


def choose_questions_for_generation(question_bank, question_count, requirements_text=""):
    randomized_bank = {}
    rng = random.SystemRandom()
    requirement_tokens = tokenize_requirements(requirements_text)
    for track, questions in question_bank.items():
        unique_questions = deduplicate_questions(questions)
        ranked_questions = sorted(
            unique_questions,
            key=lambda question: (
                score_question_against_requirements(question, requirement_tokens),
                rng.random(),
            ),
            reverse=True,
        )
        if requirement_tokens:
            high_priority = [
                question for question in ranked_questions
                if score_question_against_requirements(question, requirement_tokens) > 0
            ]
            remaining = [
                question for question in ranked_questions
                if score_question_against_requirements(question, requirement_tokens) == 0
            ]
            selected = high_priority[:question_count]
            if len(selected) < question_count:
                selected.extend(remaining[: question_count - len(selected)])
            randomized_bank[track] = selected
        elif len(unique_questions) <= question_count:
            shuffled = unique_questions[:]
            rng.shuffle(shuffled)
            randomized_bank[track] = shuffled
        else:
            randomized_bank[track] = rng.sample(unique_questions, question_count)
    return randomized_bank


def build_requirement_based_variations(skills, company, role, core_skill, ml_skill, db_skill, requirements_text):
    requirement_tokens = tokenize_requirements(requirements_text)
    if not requirement_tokens:
        return {"core": [], "dsa": [], "programming": [], "aiml": [], "sql": []}

    requirement_phrase = ", ".join(requirement_tokens[:6])
    core_questions = [
        make_question(
            f"For a {role} interview at {company}, how would you answer a core technical question that emphasizes {requirement_phrase}?",
            "Core Technical",
            [core_skill],
            [["core concept"], ["real example"], ["tradeoff"], ["clear explanation"]],
            f"A strong answer should explain the relevant core concepts behind {requirement_phrase}, tie them to a real example, and discuss practical tradeoffs clearly.",
        )
    ]
    dsa_questions = [
        make_question(
            f"What DSA approach would you choose first if the interviewer specifically wants {requirement_phrase}?",
            "DSA",
            ["algorithms"],
            [["pattern"], ["data structure"], ["complexity"], ["edge cases"]],
            f"A strong answer identifies the most likely DSA pattern for {requirement_phrase}, selects a suitable data structure, and explains complexity and edge cases before coding.",
        )
    ]
    programming_questions = [
        make_question(
            f"Write a practical program that demonstrates {requirement_phrase} in a {core_skill} application.",
            "Programming",
            [core_skill],
            [["implementation"], ["clean code"], ["validation"], ["realistic"]],
            add_code_block(
                f"A good answer should show a realistic implementation around {requirement_phrase}, keep the code readable, and handle basic validation.",
                "def requirement_demo(data):\n    cleaned = [item for item in data if item]\n    return cleaned",
            ),
        )
    ]
    aiml_questions = [
        make_question(
            f"How would you answer an AI/ML interview question focused on {requirement_phrase} for {company}?",
            "AI/ML",
            [ml_skill],
            [["ml concept"], ["practical example"], ["metric or tradeoff"], ["deployment or evaluation"]],
            f"A strong answer should connect {requirement_phrase} to an ML concept, give a practical example, and explain the evaluation or deployment tradeoffs involved.",
        )
    ]
    sql_questions = [
        make_question(
            f"What database or SQL interview question would best test {requirement_phrase} in a {role} workflow?",
            "SQL/Databases",
            [db_skill],
            [["schema or query"], ["performance"], ["consistency"], ["use case"]],
            f"A strong answer should connect {requirement_phrase} to realistic schema or query design, then explain performance and consistency tradeoffs.",
        )
    ]
    return {
        "core": core_questions,
        "dsa": dsa_questions,
        "programming": programming_questions,
        "aiml": aiml_questions,
        "sql": sql_questions,
    }


def build_question_bank(resume_text, company_name, role_name, requirements_text=""):
    skills = extract_resume_skills(resume_text)
    company = company_name.strip() or "the target company"
    role = role_name.strip() or "this role"
    core_skill, ml_skill, db_skill = choose_primary_skills(skills)

    core_questions = [
        make_question(
            f"Explain the difference between abstraction and encapsulation, and show where you used them in a {core_skill} project relevant to {role}.",
            "Core Technical",
            [core_skill, "oop"],
            [["abstraction", "hides implementation"], ["encapsulation", "bundles data", "protects state"], ["real project", "example"], ["benefit", "maintainability", "reusability"]],
            "A strong answer defines abstraction as exposing essential behavior while hiding internal details, and encapsulation as keeping data and methods together while controlling access to state. Then connect both ideas to one real project and explain how they improved maintainability or reusability.",
        ),
        make_question(
            f"What happens from the moment a client sends an HTTP request until your backend returns a response in a {core_skill}-based application?",
            "Core Technical",
            [core_skill, "api", "rest"],
            [["request", "route", "controller"], ["validation", "authentication"], ["business logic", "service layer"], ["database", "response", "status code"]],
            "A complete answer walks through request arrival, routing, middleware, validation, authentication or authorization, controller handling, service or business logic, data access, response generation, and HTTP status codes. Strong answers also mention error handling and logging.",
        ),
        make_question(
            "How do you identify and fix a memory leak or performance issue in an application?",
            "Core Technical",
            [core_skill],
            [["measure", "profiling", "monitoring"], ["reproduce", "investigate"], ["root cause"], ["fix", "validate", "test"]],
            "Start with evidence such as monitoring, logs, profiling tools, or load tests. Reproduce the issue, isolate the code path, identify the root cause, apply a fix, and validate with metrics and regression tests.",
        ),
        make_question(
            "What is the difference between unit testing, integration testing, and end-to-end testing, and when would you use each?",
            "Core Technical",
            ["testing"],
            [["unit", "small component"], ["integration", "multiple components"], ["end-to-end", "full workflow"], ["when to use", "tradeoff"]],
            "Unit tests validate isolated logic quickly. Integration tests verify interactions between modules such as API and database. End-to-end tests validate user workflows across the whole system. A strong answer also explains speed, reliability, and cost tradeoffs.",
        ),
        make_question(
            f"How would you design clean error handling and logging for a production service used by {company}?",
            "Core Technical",
            ["api", "debugging"],
            [["structured logging", "context"], ["error types", "exceptions"], ["user-friendly response"], ["monitoring", "alerts"]],
            "A good design uses structured logs with request identifiers, clear exception handling boundaries, useful but safe error messages, and monitoring or alerts for production visibility.",
        ),
        make_question(
            "What is dependency injection, and why does it improve code quality?",
            "Core Technical",
            ["architecture"],
            [["pass dependencies", "inject"], ["loose coupling"], ["testability"], ["maintainability"]],
            "Dependency injection means an object receives its dependencies from outside rather than constructing them internally. That reduces coupling, improves testing, and makes the code easier to maintain.",
        ),
        make_question(
            f"How would you review a pull request for a teammate working on a {role} task?",
            "Core Technical",
            ["git"],
            [["correctness"], ["readability", "maintainability"], ["tests", "edge cases"], ["performance", "security"]],
            "A strong code review checks correctness first, then readability, maintainability, tests, edge cases, performance, and security. Good answers also mention constructive feedback and alignment with team standards.",
        ),
        make_question(
            "What are race conditions, and how would you prevent them in a concurrent system?",
            "Core Technical",
            ["concurrency"],
            [["shared state"], ["timing", "non-deterministic"], ["locks", "synchronization", "atomic"], ["immutable", "queues", "design"]],
            "Race conditions occur when multiple operations access shared state in a timing-dependent way and produce inconsistent results. Prevention methods include synchronization, atomic operations, immutable data, queues, or reducing shared mutable state.",
        ),
        make_question(
            "What is the difference between authentication and authorization?",
            "Core Technical",
            ["security"],
            [["authentication", "who you are"], ["authorization", "what you can access"], ["real example"]],
            "Authentication verifies identity, while authorization controls permissions after identity is known. A strong example is login followed by role-based access to resources.",
        ),
        make_question(
            f"How would you make a {core_skill} codebase easier to maintain over time?",
            "Core Technical",
            [core_skill],
            [["modular design"], ["naming", "readability"], ["testing"], ["documentation", "code review", "refactoring"]],
            "Focus on modular design, separation of concerns, consistent naming, automated tests, documentation, and regular refactoring. Strong answers also mention reducing duplication and enforcing team standards.",
        ),
    ]

    dsa_questions = [
        make_question(
            "How do you decide whether to use an array, hash map, stack, queue, linked list, tree, or graph during an interview problem?",
            "DSA",
            ["data structures", "algorithms"],
            [["access pattern", "lookup"], ["insertion", "deletion"], ["ordering", "hierarchy", "relationships"], ["time complexity", "space complexity"]],
            "Choose based on the required operations. Arrays suit indexed access, hash maps suit fast lookup, stacks suit LIFO, queues suit FIFO, linked lists suit cheap insertions, trees suit hierarchical search, and graphs suit relationships. Strong answers mention time and space tradeoffs.",
        ),
        make_question(
            "Write code to solve Two Sum and explain the time and space complexity.",
            "DSA",
            ["arrays", "hash map"],
            [["hash map", "dictionary"], ["single pass", "iterate"], ["target minus current", "complement"], ["o(n)", "linear"]],
            add_code_block(
                "Use a hash map to store seen values and their indices while iterating once through the array. For each element, check whether target minus current value is already in the map. This gives O(n) time and O(n) extra space.",
                "def two_sum(nums, target):\n    seen = {}\n    for i, num in enumerate(nums):\n        complement = target - num\n        if complement in seen:\n            return [seen[complement], i]\n        seen[num] = i\n    return []",
            ),
        ),
        make_question(
            "How would you detect a cycle in a linked list?",
            "DSA",
            ["linked list"],
            [["slow pointer", "fast pointer"], ["floyd", "two pointers"], ["meet", "cycle exists"], ["o(1)", "constant space"]],
            "Use Floyd's cycle detection algorithm with a slow pointer moving one step and a fast pointer moving two steps. If they meet, a cycle exists. This uses linear time and constant extra space.",
        ),
        make_question(
            "Write code to perform binary search and explain when binary search is valid.",
            "DSA",
            ["arrays"],
            [["sorted"], ["left", "right", "mid"], ["compare", "shrink search space"], ["o(log n)"]],
            add_code_block(
                "Binary search requires sorted data or a monotonic condition. Track left, right, and mid; compare the mid value to the target; and discard half the space each step. The time complexity is O(log n).",
                "def binary_search(nums, target):\n    left, right = 0, len(nums) - 1\n    while left <= right:\n        mid = (left + right) // 2\n        if nums[mid] == target:\n            return mid\n        if nums[mid] < target:\n            left = mid + 1\n        else:\n            right = mid - 1\n    return -1",
            ),
        ),
        make_question(
            "How would you solve a tree traversal problem iteratively and recursively?",
            "DSA",
            ["tree"],
            [["preorder", "inorder", "postorder", "level order"], ["recursion", "call stack"], ["stack", "queue"], ["tradeoff", "space"]],
            "Recursive traversal uses the call stack and mirrors the tree structure naturally. Iterative traversal uses an explicit stack for DFS or a queue for BFS. Strong answers mention preorder, inorder, postorder, and level-order use cases.",
        ),
        make_question(
            "What is the difference between BFS and DFS, and when is each preferable?",
            "DSA",
            ["graph"],
            [["bfs", "queue"], ["dfs", "stack", "recursion"], ["shortest path", "unweighted"], ["deep exploration", "backtracking"]],
            "BFS explores level by level with a queue and is ideal for shortest path in unweighted graphs. DFS explores depth-first using a stack or recursion and is useful for traversal, backtracking, and connectivity analysis.",
        ),
        make_question(
            "How would you analyze the time and space complexity of a recursive algorithm?",
            "DSA",
            ["algorithms"],
            [["work per call"], ["number of calls", "recurrence"], ["call stack"], ["big o"]],
            "Break the problem into work done in each call, the number of calls, and the recurrence relation if needed. Space includes the recursion stack in addition to extra data structures. Then express the result using Big O notation.",
        ),
        make_question(
            "Write code to merge overlapping intervals.",
            "DSA",
            ["sorting"],
            [["sort intervals"], ["compare current with previous"], ["merge overlap"], ["append non-overlap"]],
            add_code_block(
                "Sort intervals by start time, then iterate through them while comparing each interval with the last merged interval. Merge overlapping ranges by updating the end, otherwise append a new interval.",
                "def merge_intervals(intervals):\n    if not intervals:\n        return []\n    intervals.sort(key=lambda x: x[0])\n    merged = [intervals[0]]\n    for start, end in intervals[1:]:\n        last_end = merged[-1][1]\n        if start <= last_end:\n            merged[-1][1] = max(last_end, end)\n        else:\n            merged.append([start, end])\n    return merged",
            ),
        ),
        make_question(
            "How would you solve the longest substring without repeating characters problem?",
            "DSA",
            ["strings", "hash map"],
            [["sliding window"], ["hash map", "set"], ["move left pointer"], ["linear", "o(n)"]],
            add_code_block(
                "Use a sliding window with a hash map to track character positions. Move the left pointer when a repeated character appears inside the current window. Track the maximum window size in O(n) time.",
                "def length_of_longest_substring(s):\n    last_seen = {}\n    left = 0\n    best = 0\n    for right, ch in enumerate(s):\n        if ch in last_seen and last_seen[ch] >= left:\n            left = last_seen[ch] + 1\n        last_seen[ch] = right\n        best = max(best, right - left + 1)\n    return best",
            ),
        ),
        make_question(
            "When would you use dynamic programming instead of greedy or brute force?",
            "DSA",
            ["dynamic programming"],
            [["overlapping subproblems"], ["optimal substructure"], ["memoization", "tabulation"], ["greedy not always optimal"]],
            "Dynamic programming is useful when subproblems repeat and the problem has optimal substructure. Use memoization or tabulation to reuse results. Greedy is only valid when the local best choice always leads to a global optimum.",
        ),
    ]

    programming_questions = [
        make_question(
            "Write a function to validate email and password input before a form is submitted.",
            "Programming",
            [core_skill],
            [["required", "empty"], ["format", "pattern"], ["password length", "rules"], ["return errors", "validation result"]],
            add_code_block(
                "A good solution validates required fields, checks email format, enforces password rules such as length or complexity, and returns clear validation errors instead of a single generic message.",
                "import re\n\ndef validate_form(email, password):\n    errors = {}\n    if not email.strip():\n        errors['email'] = 'Email is required.'\n    elif not re.match(r'^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$', email):\n        errors['email'] = 'Invalid email format.'\n\n    if not password:\n        errors['password'] = 'Password is required.'\n    elif len(password) < 8:\n        errors['password'] = 'Password must be at least 8 characters long.'\n\n    return {\n        'is_valid': len(errors) == 0,\n        'errors': errors,\n    }",
            ),
        ),
        make_question(
            "Write code to read a list of records and return the top 5 entries by score.",
            "Programming",
            [core_skill],
            [["sort", "descending"], ["top 5", "slice"], ["handle fewer than 5"], ["clean readable code"]],
            add_code_block(
                "Sort the records by score in descending order and return the first five items, handling cases where fewer than five records exist.",
                "def top_five_records(records):\n    sorted_records = sorted(records, key=lambda item: item['score'], reverse=True)\n    return sorted_records[:5]",
            ),
        ),
        make_question(
            f"Write code to call an external API, retry on temporary failure, and log useful errors in a {core_skill} service.",
            "Programming",
            [core_skill, "api"],
            [["try", "except", "error handling"], ["retry", "backoff"], ["timeout"], ["logging", "status"]],
            add_code_block(
                "A strong implementation wraps the request in error handling, sets a timeout, retries transient failures with backoff, and logs enough context to debug without leaking sensitive information.",
                "import logging\nimport time\nimport requests\n\nlogger = logging.getLogger(__name__)\n\ndef fetch_with_retry(url, retries=3, timeout=5):\n    for attempt in range(retries):\n        try:\n            response = requests.get(url, timeout=timeout)\n            response.raise_for_status()\n            return response.json()\n        except requests.RequestException as exc:\n            logger.error('API call failed on attempt %s: %s', attempt + 1, exc)\n            if attempt == retries - 1:\n                raise\n            time.sleep(2 ** attempt)",
            ),
        ),
        make_question(
            "Write a function to remove duplicates from a list while preserving the original order.",
            "Programming",
            [core_skill],
            [["seen set", "hash set"], ["preserve order"], ["iterate once"], ["return result"]],
            add_code_block(
                "Iterate once through the list, track seen values in a set, and append unseen values to a result list. This preserves order and runs in linear time.",
                "def remove_duplicates(items):\n    seen = set()\n    result = []\n    for item in items:\n        if item not in seen:\n            seen.add(item)\n            result.append(item)\n    return result",
            ),
        ),
        make_question(
            "Write code to parse a log file and return the most frequent error message.",
            "Programming",
            [core_skill],
            [["read input", "iterate"], ["extract error"], ["count frequency", "dictionary"], ["max", "most frequent"]],
            add_code_block(
                "Read each line, extract the error portion, count frequencies with a dictionary or counter, and return the message with the highest frequency.",
                "from collections import Counter\n\ndef most_frequent_error(lines):\n    counter = Counter()\n    for line in lines:\n        if 'ERROR:' in line:\n            error_message = line.split('ERROR:', 1)[1].strip()\n            counter[error_message] += 1\n    return counter.most_common(1)[0][0] if counter else None",
            ),
        ),
        make_question(
            "Write code to implement a simple rate limiter.",
            "Programming",
            [core_skill],
            [["time window"], ["track requests"], ["allow or reject"], ["cleanup old entries", "efficiency"]],
            add_code_block(
                "A simple solution stores request timestamps per client, removes old timestamps outside the time window, and allows or rejects based on the configured limit.",
                "import time\nfrom collections import defaultdict, deque\n\nclass RateLimiter:\n    def __init__(self, limit, window_seconds):\n        self.limit = limit\n        self.window_seconds = window_seconds\n        self.requests = defaultdict(deque)\n\n    def allow_request(self, user_id):\n        now = time.time()\n        queue = self.requests[user_id]\n        while queue and now - queue[0] > self.window_seconds:\n            queue.popleft()\n        if len(queue) >= self.limit:\n            return False\n        queue.append(now)\n        return True",
            ),
        ),
        make_question(
            "Write code to paginate a list of results and return metadata such as current page and total pages.",
            "Programming",
            [core_skill],
            [["page size", "offset"], ["slice results"], ["total pages"], ["validation", "bounds"]],
            add_code_block(
                "Calculate the start and end index from page number and page size, slice the data, compute total pages, and return metadata such as page, size, and total count.",
                "def paginate(items, page, page_size):\n    total_items = len(items)\n    total_pages = (total_items + page_size - 1) // page_size\n    page = max(1, min(page, max(total_pages, 1)))\n    start = (page - 1) * page_size\n    end = start + page_size\n    return {\n        'page': page,\n        'page_size': page_size,\n        'total_pages': total_pages,\n        'total_items': total_items,\n        'data': items[start:end],\n    }",
            ),
        ),
        make_question(
            "Write code to debounce a search input so the API is not called on every keystroke.",
            "Programming",
            ["javascript", "react"],
            [["delay", "timer"], ["clear previous timer"], ["call after pause"], ["avoid unnecessary requests"]],
            """Debouncing delays execution until the user stops typing for a short interval. Clear the previous timer each time input changes, then trigger the API call only after the delay finishes.

```javascript
function debounce(fn, delay) {
  let timer;
  return function (...args) {
    clearTimeout(timer);
    timer = setTimeout(() => fn.apply(this, args), delay);
  };
}
```""",
        ),
        make_question(
            "Write code to implement user login validation with basic password hashing and session/token generation concepts.",
            "Programming",
            ["security"],
            [["find user"], ["hash compare"], ["token", "session"], ["error handling", "security"]],
            add_code_block(
                "The answer should verify credentials against a stored password hash, avoid plain-text passwords, generate a secure session or token on success, and return safe error responses.",
                "import hashlib\nimport secrets\n\ndef hash_password(password, salt):\n    return hashlib.sha256((password + salt).encode()).hexdigest()\n\ndef login(user_record, password):\n    computed_hash = hash_password(password, user_record['salt'])\n    if computed_hash != user_record['password_hash']:\n        return {'success': False, 'message': 'Invalid credentials'}\n    token = secrets.token_hex(16)\n    return {'success': True, 'token': token}",
            ),
        ),
        make_question(
            f"Write a clean reusable utility in {core_skill} and explain how you would test it.",
            "Programming",
            [core_skill],
            [["function design"], ["readable", "reusable"], ["unit tests"], ["edge cases"]],
            add_code_block(
                "A strong answer shows a small reusable function with clear inputs and outputs, then explains unit tests for expected behavior, invalid input, and edge cases.",
                "def chunk_list(items, chunk_size):\n    if chunk_size <= 0:\n        raise ValueError('chunk_size must be positive')\n    return [items[i:i + chunk_size] for i in range(0, len(items), chunk_size)]",
            ),
        ),
    ]

    aiml_questions = [
        make_question(
            f"What is the difference between supervised, unsupervised, and reinforcement learning, and where would {ml_skill} fit into your resume work?",
            "AI/ML",
            [ml_skill],
            [["supervised", "labeled"], ["unsupervised", "unlabeled"], ["reinforcement", "reward"], ["real example"]],
            "Supervised learning uses labeled data, unsupervised learning discovers patterns in unlabeled data, and reinforcement learning learns through reward signals. A strong answer adds a project example and explains why the chosen approach fit the problem.",
        ),
        make_question(
            "How do you handle overfitting in a machine learning model?",
            "AI/ML",
            [ml_skill],
            [["train validation split", "cross validation"], ["regularization"], ["simpler model", "feature selection"], ["more data", "augmentation", "early stopping"]],
            "You detect overfitting through validation performance and reduce it using proper validation, regularization, simpler models, feature selection, more data, data augmentation, dropout, or early stopping depending on the model type.",
        ),
        make_question(
            "What is the difference between precision, recall, F1-score, and accuracy, and when is accuracy misleading?",
            "AI/ML",
            [ml_skill],
            [["precision", "false positives"], ["recall", "false negatives"], ["f1", "balance"], ["imbalanced data", "accuracy misleading"]],
            "Precision measures correctness among predicted positives, recall measures how many real positives were found, F1 balances both, and accuracy measures overall correctness. Accuracy can be misleading on imbalanced datasets where a trivial model looks good.",
        ),
        make_question(
            "How would you choose features for a machine learning model?",
            "AI/ML",
            [ml_skill],
            [["domain knowledge"], ["correlation", "importance"], ["leakage"], ["scaling", "encoding", "feature engineering"]],
            "Use domain understanding, exploratory analysis, feature importance, and validation results. Avoid leakage, encode and scale data appropriately, and engineer features that reflect real signal rather than noise.",
        ),
        make_question(
            "What is the difference between bagging and boosting?",
            "AI/ML",
            [ml_skill],
            [["bagging", "parallel"], ["boosting", "sequential"], ["variance"], ["bias"]],
            "Bagging trains models independently and combines them to reduce variance, while boosting trains models sequentially to correct previous errors and reduce bias. Examples include random forest and gradient boosting.",
        ),
        make_question(
            "How would you evaluate whether a deployed ML model is degrading over time?",
            "AI/ML",
            [ml_skill],
            [["monitor metrics"], ["data drift", "concept drift"], ["compare with baseline"], ["retraining", "alerts"]],
            "Monitor production metrics, data drift, concept drift, and business outcomes against a baseline. Strong answers mention alerting, retraining triggers, and validating that new data still matches model assumptions.",
        ),
        make_question(
            "What is the role of activation functions in neural networks?",
            "AI/ML",
            ["deep learning"],
            [["non-linearity"], ["relu", "sigmoid", "tanh"], ["without activation", "linear"], ["training impact"]],
            "Activation functions introduce non-linearity so neural networks can learn complex relationships. Without them, stacked layers behave like a linear model. Common functions include ReLU, sigmoid, and tanh.",
        ),
        make_question(
            "How would you explain bias-variance tradeoff to an interviewer?",
            "AI/ML",
            [ml_skill],
            [["bias", "underfitting"], ["variance", "overfitting"], ["tradeoff"], ["balance", "generalization"]],
            "Bias reflects overly simple assumptions that underfit the data, while variance reflects sensitivity to training data that leads to overfitting. Good models balance both so they generalize well.",
        ),
        make_question(
            "What preprocessing steps are commonly needed before training a model on tabular data?",
            "AI/ML",
            [ml_skill],
            [["missing values"], ["encoding categorical"], ["scaling", "normalization"], ["outliers", "split data"]],
            "Typical steps include handling missing values, encoding categorical features, scaling numerical data when needed, managing outliers, and splitting data properly into train and validation or test sets.",
        ),
        make_question(
            "How would you deploy an ML model into a production application?",
            "AI/ML",
            [ml_skill, "api"],
            [["serialize model"], ["serve via api"], ["monitoring", "logging"], ["versioning", "retraining"]],
            "A practical deployment serializes the model, serves it through an API or batch pipeline, monitors latency and accuracy-related signals, logs requests safely, and supports model versioning and retraining workflows.",
        ),
    ]

    sql_questions = [
        make_question(
            "Explain the difference between INNER JOIN, LEFT JOIN, RIGHT JOIN, and FULL OUTER JOIN.",
            "SQL/Databases",
            [db_skill],
            [["inner join", "matching rows"], ["left join", "all left"], ["right join", "all right"], ["full outer join", "all rows"]],
            "INNER JOIN returns only matching rows. LEFT JOIN keeps all rows from the left table plus matches. RIGHT JOIN keeps all rows from the right table plus matches. FULL OUTER JOIN keeps all rows from both tables and fills missing matches with null values.",
        ),
        make_question(
            "What is normalization, and when would you intentionally denormalize a schema?",
            "SQL/Databases",
            [db_skill],
            [["reduce redundancy"], ["normal forms"], ["denormalize for performance"], ["tradeoff", "consistency"]],
            "Normalization reduces redundancy and improves consistency by organizing data into well-structured tables. Denormalization may be used for read performance or reporting at the cost of more duplication and update complexity.",
        ),
        make_question(
            "How do indexes improve query performance, and what are the tradeoffs?",
            "SQL/Databases",
            [db_skill],
            [["faster lookups"], ["extra storage"], ["slower writes"], ["choose columns carefully"]],
            "Indexes speed up reads by reducing scan work, but they consume storage and slow inserts, updates, and deletes. Strong answers explain why index choice depends on query patterns and selectivity.",
        ),
        make_question(
            "Write a query to find the second highest salary in an employee table.",
            "SQL/Databases",
            [db_skill, "sql"],
            [["distinct"], ["order by", "desc"], ["limit", "offset", "subquery"], ["handle duplicates"]],
            "A valid answer uses DISTINCT salaries, sorts in descending order, and picks the second row through a subquery, OFFSET, dense ranking, or equivalent. Strong answers mention duplicate salary handling.",
        ),
        make_question(
            "What is the difference between WHERE and HAVING?",
            "SQL/Databases",
            [db_skill],
            [["where before grouping"], ["having after grouping"], ["aggregate"]],
            "WHERE filters rows before grouping, while HAVING filters groups after aggregation. HAVING is typically used with aggregate conditions such as COUNT or SUM.",
        ),
        make_question(
            "What are ACID properties in databases?",
            "SQL/Databases",
            [db_skill],
            [["atomicity"], ["consistency"], ["isolation"], ["durability"]],
            "ACID stands for Atomicity, Consistency, Isolation, and Durability. A strong answer explains what each means for reliable transactions and data integrity.",
        ),
        make_question(
            "How would you debug a slow SQL query in production?",
            "SQL/Databases",
            [db_skill],
            [["execution plan", "explain"], ["indexes"], ["filtering", "join order"], ["measure", "validate improvement"]],
            "A good approach inspects the execution plan, checks indexes, reviews joins and filters, reduces scanned data, and validates improvements with measurements. Strong answers avoid random query rewriting without evidence.",
        ),
        make_question(
            "What is the difference between DELETE, TRUNCATE, and DROP?",
            "SQL/Databases",
            [db_skill],
            [["delete rows"], ["truncate all rows"], ["drop object"], ["transaction", "logging", "structure"]],
            "DELETE removes selected rows, TRUNCATE quickly removes all rows while keeping the table structure, and DROP removes the object itself. Good answers also mention logging, transaction behavior, and recovery implications.",
        ),
        make_question(
            "How would you design a database schema for an e-commerce order system?",
            "SQL/Databases",
            [db_skill],
            [["users", "products", "orders", "order items"], ["relationships", "foreign keys"], ["indexes"], ["payments", "inventory", "status"]],
            "A solid schema includes users, products, orders, and order_items with clear relationships and foreign keys. Strong answers also discuss payment state, inventory tracking, order status, and indexing based on query patterns.",
        ),
        make_question(
            "When would you choose a relational database instead of a NoSQL database?",
            "SQL/Databases",
            [db_skill, "mongodb"],
            [["structured data"], ["joins", "transactions", "consistency"], ["flexible schema", "scale"], ["use case tradeoff"]],
            "Choose relational databases when structured data, joins, transactions, and consistency matter. Choose NoSQL when schema flexibility, specific scaling patterns, or document-style storage better fit the workload. Strong answers explain tradeoffs rather than saying one is always better.",
        ),
    ]

    dynamic_sets = build_dynamic_question_sets(skills, company, role, core_skill, ml_skill, db_skill)
    resume_variations = build_resume_variation_sets(skills, company, role, core_skill, ml_skill, db_skill)
    requirement_variations = build_requirement_based_variations(
        skills,
        company,
        role,
        core_skill,
        ml_skill,
        db_skill,
        requirements_text,
    )

    return {
        "core": core_questions + dynamic_sets["core"] + resume_variations["core"] + requirement_variations["core"],
        "dsa": dsa_questions + dynamic_sets["dsa"] + resume_variations["dsa"] + requirement_variations["dsa"],
        "programming": programming_questions + dynamic_sets["programming"] + resume_variations["programming"] + requirement_variations["programming"],
        "aiml": aiml_questions + dynamic_sets["aiml"] + resume_variations["aiml"] + requirement_variations["aiml"],
        "sql": sql_questions + dynamic_sets["sql"] + resume_variations["sql"] + requirement_variations["sql"],
    }


def add_code_block(explanation, code):
    return f"{explanation}\n\n```python\n{code}\n```"


def normalize_text(text):
    return re.sub(r"\s+", " ", text.lower()).strip()


def tokenize_text(text):
    return re.findall(r"[a-zA-Z0-9+#]+", normalize_text(text))


def concept_matched(answer, concept):
    answer_tokens = set(tokenize_text(answer))
    concept_tokens = []
    for item in concept:
        concept_tokens.extend(tokenize_text(item))
    if not concept_tokens:
        return False
    matched = sum(1 for token in concept_tokens if token in answer_tokens)
    required = max(1, len(concept_tokens) // 2)
    return matched >= required


def solution_similarity_score(answer, solution):
    answer_tokens = set(tokenize_text(answer))
    solution_tokens = set(tokenize_text(solution))
    if not answer_tokens or not solution_tokens:
        return 0.0
    overlap = len(answer_tokens & solution_tokens)
    return (overlap / len(solution_tokens)) * 100


def evaluate_answer(answer, question):
    cleaned = normalize_text(answer)
    if not cleaned:
        return {
            "score": 0.0,
            "feedback": "No answer provided yet.",
            "focus_areas": ["Write a complete answer before evaluation."],
            "missing_points": ["Provide a structured answer covering the expected concepts."],
        }

    expected_points = question["expected_points"]
    matched_points = [concept for concept in expected_points if concept_matched(cleaned, concept)]
    missing_points = [concept for concept in expected_points if concept not in matched_points]

    coverage_score = (len(matched_points) / len(expected_points)) * 100 if expected_points else 0
    length_bonus = 10 if len(cleaned.split()) >= 45 else 0
    code_bonus = 10 if question["category"] in {"DSA", "Programming"} and any(token in cleaned for token in ["for ", "while ", "if ", "def ", "class ", "{", "return "]) else 0
    solution_score = solution_similarity_score(cleaned, question["solution"])
    score = min(100.0, max(coverage_score + length_bonus + code_bonus, solution_score))

    if score >= 85:
        feedback = "Strong answer with good coverage of the expected technical points."
    elif score >= 65:
        feedback = "Reasonable answer, but it is missing some technical depth or important concepts."
    else:
        feedback = "The answer needs more accuracy and stronger technical coverage."

    focus_areas = []
    for concept in missing_points[:3]:
        focus_areas.append("Add more on: " + ", ".join(concept))

    if not focus_areas:
        focus_areas.append("Polish clarity, examples, and confidence while explaining the same solution.")

    if question["category"] == "DSA":
        focus_areas.append("Always mention time complexity, space complexity, and edge cases for DSA answers.")
    elif question["category"] == "Programming":
        focus_areas.append("Show implementation steps clearly and explain validation, errors, or edge handling.")
    elif question["category"] == "AI/ML":
        focus_areas.append("Tie theory to practical modeling decisions, evaluation metrics, and tradeoffs.")
    elif question["category"] == "SQL/Databases":
        focus_areas.append("Explain correctness first, then performance, indexing, and schema tradeoffs.")
    else:
        focus_areas.append("Use definitions, examples, and practical engineering tradeoffs in the answer.")

    return {
        "score": round(score, 2),
        "feedback": feedback,
        "focus_areas": focus_areas[:4],
        "missing_points": [", ".join(concept) for concept in missing_points[:4]],
    }


def build_dashboard(evaluations):
    completed = list(evaluations.values())
    if not completed:
        return None

    avg_score = sum(item["score"] for item in completed) / len(completed)
    weak_skills = {}
    weak_categories = {}

    for item in completed:
        weak_categories.setdefault(item["category"], []).append(item["score"])
        for skill in item["skills"]:
            weak_skills.setdefault(skill, []).append(item["score"])

    category_scores = {key: sum(val) / len(val) for key, val in weak_categories.items()}
    skill_scores = {key: sum(val) / len(val) for key, val in weak_skills.items()}

    weakest_categories = sorted(category_scores.items(), key=lambda x: x[1])[:3]
    weakest_skills = sorted(skill_scores.items(), key=lambda x: x[1])[:5]

    return {
        "average_score": round(avg_score, 2),
        "completed_count": len(completed),
        "weakest_categories": weakest_categories,
        "weakest_skills": weakest_skills,
        "category_scores": category_scores,
    }


def go_home():
    st.session_state.current_view = "home"


def start_track(track_key):
    st.session_state.active_track = track_key
    st.session_state.current_view = f"{track_key}_page"
    st.session_state.current_question_index = 0


def go_previous():
    st.session_state.current_question_index = max(0, st.session_state.current_question_index - 1)


def go_next(question_count):
    st.session_state.current_question_index = min(question_count - 1, st.session_state.current_question_index + 1)


def find_best_matching_question(user_query, questions):
    query_tokens = set(tokenize_text(user_query))
    best_question = None
    best_score = -1
    for question in questions:
        haystack = " ".join([question["text"], question["category"], " ".join(question["skills"]), question["solution"]])
        haystack_tokens = set(tokenize_text(haystack))
        score = len(query_tokens & haystack_tokens)
        if score > best_score:
            best_score = score
            best_question = question
    return best_question


def get_assistant_scope(track_key=None, question_index=None):
    if track_key is not None and question_index is not None:
        return f"{track_key}_question_{question_index}"
    return track_key or "global"


def get_assistant_message_store(track_key=None, question_index=None):
    if "assistant_messages" not in st.session_state:
        st.session_state.assistant_messages = {}
    scope = get_assistant_scope(track_key, question_index)
    st.session_state.assistant_messages.setdefault(scope, [])
    return st.session_state.assistant_messages[scope]


def detect_question_reference(user_query):
    match = re.search(r"question\s+(\d+)", user_query.lower())
    if match:
        return max(0, int(match.group(1)) - 1)
    return None


def format_question_help_response(question, evaluation=None, mode="general"):
    response = [
        f"Question: {question['text']}",
        f"Category: {question['category']}",
    ]
    if question["skills"]:
        response.append(f"Related skills: {', '.join(question['skills'])}")

    if mode == "hint":
        response.append("Hint:")
        response.append(
            "Start by structuring your answer around these expected ideas: "
            + ", ".join(", ".join(point) for point in question["expected_points"][:3])
        )
    elif mode == "improve" and evaluation:
        response.append("How to improve this answer:")
        response.extend(evaluation.get("focus_areas", ["Add more technical structure and concrete detail."]))
        if evaluation.get("missing_points"):
            response.append("Missing concepts:")
            response.extend(evaluation["missing_points"])
    elif mode == "solution":
        response.append("Suggested answer:")
        response.append(question["solution"])
    else:
        response.append("Suggested answer:")
        response.append(question["solution"])

    return "\n\n".join(response)


def answer_assistant_query(user_query, track_key=None, question_index=None):
    if "question_bank" not in st.session_state:
        return "Generate interview questions first, then I can help with answers, concepts, and practice guidance."

    if track_key and track_key in st.session_state["question_bank"]:
        search_space = st.session_state["question_bank"][track_key]
    else:
        search_space = []
        for questions in st.session_state["question_bank"].values():
            search_space.extend(questions)

    query_lower = user_query.lower()
    requested_index = detect_question_reference(user_query)
    current_question = None
    current_evaluation = None

    if track_key and track_key in st.session_state["question_bank"]:
        track_questions = st.session_state["question_bank"][track_key]
        if requested_index is not None and 0 <= requested_index < len(track_questions):
            current_question = track_questions[requested_index]
            current_evaluation = st.session_state.get("track_evaluations", {}).get(track_key, {}).get(requested_index)
        elif question_index is not None and 0 <= question_index < len(track_questions):
            current_question = track_questions[question_index]
            current_evaluation = st.session_state.get("track_evaluations", {}).get(track_key, {}).get(question_index)

    if current_question and any(word in query_lower for word in ["this question", "current question", "hint", "improve", "my answer", "solution", "explain this", "help me answer"]):
        if any(word in query_lower for word in ["hint", "clue"]):
            return format_question_help_response(current_question, current_evaluation, mode="hint")
        if any(word in query_lower for word in ["improve", "better", "feedback", "my answer"]):
            return format_question_help_response(current_question, current_evaluation, mode="improve")
        if any(word in query_lower for word in ["solution", "answer", "code"]):
            return format_question_help_response(current_question, current_evaluation, mode="solution")
        return format_question_help_response(current_question, current_evaluation, mode="general")

    best_question = find_best_matching_question(user_query, search_space)
    if not best_question:
        return "I could not find a close match. Try asking about a specific topic like binary search, SQL joins, overfitting, or API design."

    if any(word in query_lower for word in ["hint", "clue"]):
        return format_question_help_response(best_question, None, mode="hint")
    if any(word in query_lower for word in ["solution", "answer", "code", "explain"]):
        return format_question_help_response(best_question, None, mode="solution")
    return format_question_help_response(best_question, None, mode="general")


def render_assistant(track_key=None, question_index=None):
    scope_messages = get_assistant_message_store(track_key, question_index)
    container_left, container_right = st.columns([6, 1.6])
    with container_right:
        st.markdown('<div class="assistant-launcher">', unsafe_allow_html=True)
        with st.popover("🤖 Help Bot", use_container_width=True):
            st.caption("Ask for hints, answers, explanations, or feedback for this interview page.")
            for message in scope_messages[-8:]:
                if message["role"] == "user":
                    st.markdown(f"**You:** {message['content']}")
                else:
                    st.markdown(f"**Assistant:** {message['content']}")

            user_query = st.text_input(
                "Chat here",
                key=f"assistant_query_{get_assistant_scope(track_key, question_index)}",
                placeholder="Example: give me a hint for this question, improve my answer, explain question 3...",
            )
            quick_col1, quick_col2, quick_col3 = st.columns(3)
            with quick_col1:
                if st.button("Hint", key=f"assistant_hint_{get_assistant_scope(track_key, question_index)}", use_container_width=True):
                    assistant_reply = answer_assistant_query("Give me a hint for this question", track_key, question_index)
                    scope_messages.append({"role": "assistant", "content": assistant_reply})
            with quick_col2:
                if st.button("Solution", key=f"assistant_solution_{get_assistant_scope(track_key, question_index)}", use_container_width=True):
                    assistant_reply = answer_assistant_query("Show the solution for this question", track_key, question_index)
                    scope_messages.append({"role": "assistant", "content": assistant_reply})
            with quick_col3:
                if st.button("Improve", key=f"assistant_improve_{get_assistant_scope(track_key, question_index)}", use_container_width=True):
                    assistant_reply = answer_assistant_query("How can I improve my answer for this question", track_key, question_index)
                    scope_messages.append({"role": "assistant", "content": assistant_reply})

            if st.button("Send", key=f"assistant_send_{get_assistant_scope(track_key, question_index)}", use_container_width=True):
                if user_query.strip():
                    scope_messages.append({"role": "user", "content": user_query.strip()})
                    assistant_reply = answer_assistant_query(user_query.strip(), track_key, question_index)
                    scope_messages.append({"role": "assistant", "content": assistant_reply})
        st.markdown('</div>', unsafe_allow_html=True)


def regenerate_track_questions(track_key):
    if "resume_text" not in st.session_state:
        return
    question_count = st.session_state.get("question_count", 15)
    requirements_text = st.session_state.get("question_requirements", "")
    all_tracks = build_question_bank(
        st.session_state["resume_text"],
        st.session_state.get("company_name", ""),
        st.session_state.get("role_name", ""),
        requirements_text,
    )
    refreshed = choose_questions_for_generation(all_tracks, question_count, requirements_text)
    st.session_state["question_bank"][track_key] = refreshed[track_key]
    st.session_state["track_answers"][track_key] = {}
    st.session_state["track_evaluations"][track_key] = {}
    st.session_state.current_question_index = 0


def regenerate_all_questions():
    if "resume_text" not in st.session_state:
        return
    question_count = st.session_state.get("question_count", 15)
    requirements_text = st.session_state.get("question_requirements", "")
    all_tracks = build_question_bank(
        st.session_state["resume_text"],
        st.session_state.get("company_name", ""),
        st.session_state.get("role_name", ""),
        requirements_text,
    )
    st.session_state.question_bank = choose_questions_for_generation(
        all_tracks,
        question_count,
        requirements_text,
    )
    st.session_state.track_answers = {track: {} for track in TRACK_CONFIG}
    st.session_state.track_evaluations = {track: {} for track in TRACK_CONFIG}
    st.session_state.current_question_index = 0


def render_home():
    st.markdown(
        """
        <div class="hero-card">
            <div class="hero-title">AI Interview Copilot</div>
            <div class="hero-subtitle">
                Choose a focused interview track, answer one question at a time, and get stable evaluation,
                consistent solutions, and practical improvement guidance.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")
    left, right = st.columns([1.15, 1])

    with left:
        st.markdown(
            """
            <div class="form-card">
                <div class="section-title">Build Your Interview Set</div>
                <div class="small-note">Upload your resume, set the target company and role, and choose how many questions you want per track.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        uploaded_file = st.file_uploader("Upload your resume (PDF)", type="pdf")
        company_name = st.text_input("Target Company", placeholder="Google, Amazon, Microsoft, Infosys...")
        role_name = st.text_input("Target Role", placeholder="Software Engineer, Data Analyst, ML Engineer...")
        question_requirements = st.text_area(
            "Question Requirements",
            placeholder="Example: focus on advanced backend scenarios, SQL joins, Python coding rounds, ML deployment, debugging, company-specific questions...",
            height=120,
        )
        question_count = st.slider("Questions Per Track", min_value=8, max_value=18, value=15, step=1)

    with right:
        st.markdown(
            """
            <div class="track-card">
                <div class="section-title">What Improved</div>
                <div class="small-note">
                    Solutions are now stable, evaluations use fixed rubrics, and each track has its own non-overlapping
                    question bank for better accuracy.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if uploaded_file and st.button("Generate Interview Website", use_container_width=True):
        resume_text = extract_resume_text(uploaded_file)
        st.session_state.resume_text = resume_text
        st.session_state.company_name = company_name
        st.session_state.role_name = role_name
        st.session_state.question_requirements = question_requirements
        st.session_state.question_count = question_count
        all_tracks = build_question_bank(resume_text, company_name, role_name, question_requirements)
        st.session_state.question_bank = choose_questions_for_generation(
            all_tracks,
            question_count,
            question_requirements,
        )
        st.session_state.track_answers = {track: {} for track in TRACK_CONFIG}
        st.session_state.track_evaluations = {track: {} for track in TRACK_CONFIG}
        st.session_state.current_question_index = 0

    if "question_bank" in st.session_state:
        st.write("")
        st.markdown('<div class="section-title">Choose Your Interview Track</div>', unsafe_allow_html=True)
        st.button(
            "Regenerate Entire Interview Set",
            on_click=regenerate_all_questions,
            use_container_width=True,
        )
        cols = st.columns(5)
        for idx, track_key in enumerate(TRACK_CONFIG):
            config = TRACK_CONFIG[track_key]
            with cols[idx]:
                st.markdown(
                    f"""
                    <div class="track-card" style="border-top: 4px solid {config['accent']}; min-height: 185px;">
                        <div class="section-title">{config['label']}</div>
                        <div class="small-note">{config['description']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.button(
                    f"Open {config['label']}",
                    key=f"open_{track_key}",
                    on_click=start_track,
                    args=(track_key,),
                    use_container_width=True,
                )
        st.write("")
        render_assistant()


def render_dashboard(evaluations, total_questions):
    dashboard = build_dashboard(evaluations)
    if not dashboard:
        return

    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Questions Evaluated", dashboard["completed_count"])
    with c2:
        st.metric("Average Score", f"{dashboard['average_score']}%")
    with c3:
        st.metric("Questions In Track", total_questions)

    st.markdown("### Areas To Concentrate")
    if dashboard["weakest_categories"]:
        for category, score in dashboard["weakest_categories"]:
            st.write(f"- {category}: {score:.1f}% average")

    st.markdown("### Skills To Strengthen")
    if dashboard["weakest_skills"]:
        for skill, score in dashboard["weakest_skills"]:
            st.write(f"- {skill.title()}: {score:.1f}% average")
    else:
        st.write("- Build stronger depth in the concepts directly used in this track.")

    st.markdown("### Category Performance")
    st.bar_chart(dashboard["category_scores"])


def render_track_page(track_key):
    config = TRACK_CONFIG[track_key]
    questions = st.session_state["question_bank"][track_key]
    answers = st.session_state["track_answers"][track_key]
    evaluations = st.session_state["track_evaluations"][track_key]
    idx = st.session_state.get("current_question_index", 0)
    question = questions[idx]
    evaluation = evaluations.get(idx)

    top_left, top_mid, top_right = st.columns([1, 1.2, 3])
    with top_left:
        st.button("Back To Home", on_click=go_home, use_container_width=True)
    with top_mid:
        st.button(
            "Regenerate This Track",
            on_click=regenerate_track_questions,
            args=(track_key,),
            use_container_width=True,
        )
    with top_right:
        st.markdown(
            f"""
            <div class="track-card" style="border-top: 4px solid {config['accent']};">
                <div class="section-title">{config['label']}</div>
                <div class="small-note">{config['description']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if st.session_state.get("question_requirements"):
        st.caption(f"Active requirements: {st.session_state['question_requirements']}")

    st.progress((idx + 1) / len(questions))
    st.caption(f"Question {idx + 1} of {len(questions)}")

    chips = "".join([f'<span class="focus-chip">{skill}</span>' for skill in question["skills"]]) or '<span class="focus-chip">general</span>'
    st.markdown(
        f"""
        <div class="hero-card">
            <div class="section-title">{question['text']}</div>
            <div class="small-note">Category: {question['category']}</div>
            <div style="margin-top: 0.4rem;">{chips}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    answer = st.text_area(
        "Your Answer",
        value=answers.get(idx, ""),
        key=f"answer_{track_key}_{idx}",
        height=220,
        placeholder="Write your answer here. For coding questions, explain your logic and include code if needed.",
    )
    answers[idx] = answer

    if st.button("Evaluate Answer", key=f"eval_{track_key}_{idx}", use_container_width=True):
        result = evaluate_answer(answer, question)
        evaluations[idx] = {
            "score": result["score"],
            "feedback": result["feedback"],
            "focus_areas": result["focus_areas"],
            "missing_points": result["missing_points"],
            "solution": question["solution"],
            "skills": question["skills"],
            "category": question["category"],
        }
        evaluation = evaluations[idx]

    if evaluation:
        left, right = st.columns([1.05, 1])
        with left:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.markdown(f"### Score: {evaluation['score']}%")
            st.write(evaluation["feedback"])
            st.markdown("### What To Focus On")
            for item in evaluation["focus_areas"]:
                st.write(f"- {item}")
            if evaluation["missing_points"]:
                st.markdown("### Missing Concepts")
                for item in evaluation["missing_points"]:
                    st.write(f"- {item}")
            st.markdown("</div>", unsafe_allow_html=True)
        with right:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.markdown("### Stable Solution")
            st.write(evaluation["solution"])
            st.markdown("</div>", unsafe_allow_html=True)

    nav1, nav2, nav3 = st.columns(3)
    with nav1:
        st.button("Previous", on_click=go_previous, disabled=idx == 0, use_container_width=True)
    with nav2:
        st.markdown(
            f"""
            <div class="metric-card" style="text-align:center;">
                <div class="small-note">Evaluated</div>
                <div class="section-title">{len(evaluations)}/{len(questions)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with nav3:
        st.button(
            "Continue",
            on_click=go_next,
            args=(len(questions),),
            disabled=idx == len(questions) - 1,
            use_container_width=True,
        )

    st.write("")
    render_dashboard(evaluations, len(questions))
    st.write("")
    render_assistant(track_key, idx)


inject_styles()

if "current_view" not in st.session_state:
    st.session_state.current_view = "home"

if st.session_state.current_view == "home":
    render_home()
else:
    active_track = st.session_state.current_view.replace("_page", "")
    if "question_bank" not in st.session_state or active_track not in TRACK_CONFIG:
        go_home()
        st.rerun()
    render_track_page(active_track)
