def next_level(current_level, correct):
    # Simple if-else logic for clarity
    if correct:
        if current_level == "easy":
            return "medium"
        elif current_level == "medium":
            return "hard"
        else:
            return "hard"
    else:
        if current_level == "hard":
            return "medium"
        elif current_level == "medium":
            return "easy"
        else:
            return "easy"
