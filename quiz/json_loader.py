import json, os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def load_questions(subject, file_type="MAIN"):
    """
    Load questions for a subject.
    file_type: "MAIN" -> question.json
               "EXTRA" -> extra_questions.json
    Returns dict with keys: 'easy', 'medium', 'hard'
    """
    filename = "question.json" if file_type.upper() == "MAIN" else "extra_questions.json"
    path = os.path.join(BASE_DIR, filename)

    try:
        with open(path, "r") as f:
            data = json.load(f)

        subject_key = subject.upper()
        subject_data = data.get(subject_key)

        if not subject_data:
            print(f"No questions found for {subject_key} in {filename}")
            return {"easy": [], "medium": [], "hard": []}

        for level in ["easy", "medium", "hard"]:
            if level not in subject_data or not isinstance(subject_data[level], list):
                subject_data[level] = []

        for level in ["easy", "medium", "hard"]:
            for q in subject_data[level]:
                q.setdefault("question", "Unknown question")
                q.setdefault("options", [])
                q.setdefault("answer", "")
                q.setdefault("explanation", "No explanation provided.")

        return subject_data

    except Exception as e:
        print(f"Error loading questions from {filename}:", e)
        return {"easy": [], "medium": [], "hard": []}