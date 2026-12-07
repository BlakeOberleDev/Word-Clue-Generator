import json, math

BOARD_WORDS = {
    # Classic dual-meaning & high-association deduction nouns
    "agent", "air", "alien", "alps", "amazon", "ambulance", "america", "angel",
    "antarctica", "apple", "arm", "atlantis", "australia", "aztec", "back",
    "ball", "band", "bank", "bar", "bark", "bat", "battery", "beach", "bear",
    "beat", "bed", "beijing", "bell", "belt", "berlin", "bermuda", "berry",
    "bill", "block", "board", "bolt", "bomb", "bond", "boom", "boot", "bottle",
    "bow", "box", "bridge", "brush", "buck", "buffalo", "bug", "bugle",
    "button", "calf", "canada", "cap", "capital", "car", "card", "carrot",
    "casino", "cast", "castle", "cat", "cell", "centaur", "center", "chair",
    "change", "charge", "check", "chest", "chick", "china", "chocolate",
    "church", "circle", "cliff", "cloak", "club", "code", "cold", "comic",
    "compound", "concert", "conductor", "contract", "cook", "copper", "cotton",
    "court", "cover", "crane", "crash", "cricket", "cross", "crown", "cycle",
    "czech", "dance", "date", "day", "death", "deck", "degree", "diamond",
    "dice", "dinosaur", "disease", "doctor", "dog", "draft", "dragon", "dress",
    "drill", "drop", "duck", "dwarf", "eagle", "earth", "egypt", "embassy",
    "engine", "england", "europe", "eye", "face", "fair", "fall", "fan",
    "fence", "field", "fighter", "figure", "file", "film", "fire", "fish",
    "flute", "fly", "foot", "force", "forest", "fork", "france", "game", "gas",
    "genius", "germany", "ghost", "giant", "glass", "glove", "gold", "grace",
    "grass", "greece", "green", "ground", "ham", "hand", "hawk", "head",
    "heart", "helicopter", "himalayas", "hole", "hollywood", "honey", "hood",
    "hook", "horn", "horse", "horseshoe", "hospital", "hotel", "ice", "india",
    "iron", "ivory", "jack", "jam", "jet", "jupiter", "kangaroo", "ketchup",
    "key", "kid", "king", "kiwi", "knife", "knight", "lab", "lap", "laser",
    "lawyer", "lead", "lemon", "leprechaun", "life", "light", "limousine",
    "line", "link", "lion", "litter", "loch", "lock", "log", "london", "luck",
    "mail", "mammoth", "maple", "marble", "march", "mass", "match", "mercury",
    "mexico", "microscope", "millionaire", "mine", "mint", "missile", "model",
    "mole", "moon", "moscow", "mount", "mouse", "mouth", "mug", "nail",
    "needle", "net", "new", "york", "night", "ninja", "note", "novel", "nurse",
    "nut", "octopus", "oil", "olive", "olympus", "opera", "orange", "organ",
    "palm", "pan", "pants", "paper", "parachute", "park", "part", "pass",
    "paste", "penguin", "phoenix", "piano", "pie", "pilot", "pin", "pipe",
    "pirate", "pistol", "pit", "pitch", "plane", "plastic", "plate", "platypus",
    "play", "plot", "point", "poison", "pole", "police", "pool", "port",
    "post", "pound", "press", "princess", "pumpkin", "pupil", "pyramid",
    "queen", "rabbit", "racket", "ray", "revolution", "ring", "robin", "robot",
    "rock", "rome", "root", "rose", "roulette", "round", "row", "ruler",
    "satellite", "saturn", "scale", "school", "scientist", "scorpion",
    "screen", "scuba", "seal", "server", "shadow", "shakespeare", "shark",
    "ship", "shoe", "shop", "shot", "sink", "skyscraper", "slip", "slug",
    "smuggler", "snow", "snowman", "sock", "soldier", "soul", "sound", "space",
    "spell", "spider", "spike", "spine", "spot", "spring", "spy", "square",
    "stadium", "staff", "star", "state", "stick", "stock", "straw", "stream",
    "strike", "string", "sub", "suit", "superhero", "swing", "switch", "table",
    "tablet", "tag", "tail", "tap", "teacher", "telescope", "temple", "theater",
    "thief", "thumb", "tick", "tie", "time", "tokyo", "tooth", "torch",
    "tower", "track", "train", "triangle", "trip", "trunk", "tube", "turkey",
    "undertaker", "unicorn", "vacuum", "van", "vet", "wake", "wall", "war",
    "washer", "washington", "watch", "water", "wave", "web", "well", "whale",
    "whip", "wind", "witch", "worm", "yard",

    # Abstract & evocative Decrypto-style keywords
    "echo", "cipher", "horizon", "velvet", "anchor", "mirage", "compass",
    "rust", "amber", "prism", "static", "orbit", "vault", "lantern", "relic",
    "summit", "canyon", "harbor", "beacon", "pendulum", "fossil", "spark",
    "quartz", "labyrinth", "phantom", "volt", "copper", "frost", "ember",
    "atlas", "sonnet", "vortex", "monolith", "bronze", "canvas", "ivory",
    "signal", "trench", "cipher", "mirage", "alchemy", "oracle", "glacier"
}

STOPWORDS = {
    "the", "and", "for", "that", "with", "you", "this", "but", "his", "from",
    "they", "say", "her", "she", "will", "one", "all", "would", "there",
    "their", "what", "out", "about", "who", "get", "which", "when", "make",
    "can", "like", "time", "just", "him", "know", "take", "into", "year",
    "your", "some", "could", "them", "see", "other", "than", "then", "now",
    "look", "only", "come", "its", "over", "think", "also", "back", "after",
    "use", "two", "how", "our", "work", "first", "well", "way", "even", "new",
    "want", "because", "any", "these", "give", "day", "most", "was", "are",
    "were", "been", "has", "had", "have", "does", "did", "not", "more", "very"
}

MAX_ADDITIONAL_CLUE_VOCAB = 9000
vectors = {}
additional_clue_count = 0

with open("glove.6B.50d.txt", "r", encoding="utf-8") as f:
    for line in f:
        parts = line.rstrip().split(" ")
        word = parts[0]

        is_additional_clue = (
            additional_clue_count < MAX_ADDITIONAL_CLUE_VOCAB
            and word.isalpha()
            and len(word) >= 3
            and word not in BOARD_WORDS
            and word not in STOPWORDS
        )

        if word in BOARD_WORDS or is_additional_clue:
            vec = [float(x) for x in parts[1:]]
            norm = math.sqrt(sum(x * x for x in vec))
            if norm > 0:
                vectors[word] = [round(x / norm, 3) for x in vec]
                if is_additional_clue:
                    additional_clue_count += 1

        if (
            additional_clue_count >= MAX_ADDITIONAL_CLUE_VOCAB
            and BOARD_WORDS.issubset(vectors)
        ):
            break

missing_board_words = BOARD_WORDS - vectors.keys()
if missing_board_words:
    raise ValueError(
        f"Missing vectors for board words: {', '.join(sorted(missing_board_words))}"
    )

with open("vectors.json", "w", encoding="utf-8") as out:
    json.dump(vectors, out, indent=2)

print(
    f"Exported {len(BOARD_WORDS)} board words and "
    f"{additional_clue_count} additional clue vectors "
    f"({len(vectors)} total)."
)