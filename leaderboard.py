import json

FILE = "leaderboard.json"

def load_scores():
    try:
        with open(FILE, "r") as f:
            return json.load(f)
    except:
        return []

def save_score(name, score, accuracy):
    data = load_scores()
    data.append({
        "name": name,
        "score": score,
        "accuracy": round(accuracy, 2)
    })
    data = sorted(data, key=lambda x: (-x["score"], -x["accuracy"]))[:10]

    with open(FILE, "w") as f:
        json.dump(data, f, indent=2)
