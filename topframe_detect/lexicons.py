"""Signal word lists used by the detector.

Plain data, no downloads. The rewrite rules live in the topframe humanizer,
not here.
"""

# Phrases that show up again and again in model output. Counted as a density
# (hits per 100 words) rather than a boolean, because one "delve" is noise but
# three in a paragraph is a fingerprint.
CLICHES = (
    "delve into", "delving into", "it is important to note", "it's important to note",
    "in today's fast-paced world", "ever-evolving landscape", "ever-evolving world",
    "in the ever-evolving", "a testament to", "tapestry of", "unlock the potential",
    "navigating the complexities", "navigate the complexities", "leverage the power",
    "seamlessly integrate", "seamlessly integrates", "robust solution", "game-changer",
    "plays a crucial role", "plays a vital role", "a double-edged sword", "the realm of",
    "embark on a journey", "shed light on", "it is worth noting", "it's worth noting",
    "in conclusion", "in summary", "a wide range of", "a myriad of", "various aspects",
    "cutting-edge", "state-of-the-art", "paradigm shift", "holistic approach",
    "comprehensive understanding", "foster collaboration", "unlock value",
    "at the end of the day", "needless to say", "when it comes to", "that being said",
    "first and foremost", "in the realm of", "pivotal role", "underscores the importance",
    "transformative potential", "rich tapestry", "seamless experience",
    "serves as a", "stands as a", "is paramount", "multifaceted", "intricate",
    "elevate your", "curated", "bespoke", "groundbreaking", "pioneering",
    "it is crucial to", "one of the most important aspects", "the key takeaway",
    "unlock the full potential", "a deeper understanding of", "in the grand scheme",
)

# Sentence-initial connectives that models overuse.
TRANSITIONS = (
    "furthermore", "moreover", "additionally", "consequently", "therefore",
    "however", "nevertheless", "nonetheless", "ultimately", "notably",
    "importantly", "in conclusion", "in summary", "overall", "similarly",
    "likewise", "thus", "hence", "accordingly", "in addition", "as such",
    "indeed", "specifically", "conversely", "subsequently", "meanwhile",
)

# Openers that make a paragraph feel machine-uniform when repeated.
COMMON_OPENERS = (
    "the", "this", "these", "those", "it", "in", "as", "while", "when", "by",
    "for", "if", "there", "however", "that", "with", "their", "its", "they",
    "a", "an", "to", "at", "on", "from", "such", "many", "most", "some",
)
