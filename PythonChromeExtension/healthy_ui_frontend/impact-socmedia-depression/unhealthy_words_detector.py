"""
- Toxicity / despair / self-harm signal scores
- SMIDT-style submetrics:
    * Sensitivity: emotional_attention, validation_seeking
    * Worthlessness: social_comparison, self_harm_risk
    * Escapism: reality_avoidance, social_withdrawal
- Optional context aggregation: combine post + comments with weights
- Outputs an overall risk label: Supportive / Neutral / Unhealthy

This is a demo implementation with tiny lexicons. For research use, we can replace lexicons with larger curated lists or ML models.
"""

import re
from typing import List, Dict, Any, Optional


# ---------------------------
# ---------------------------
#core signals
TOXIC = {
    "idiot", "stupid", "loser", "shut up", "fake", "trash", "pathetic", "moron",
    "kill yourself","kill myself", "kys","fxxk u","fuck you", "f*** you", "fuk u", "fk u", "f off", 
    "go kill yourself", "drop dead", "worthless piece", "waste of space", "waste of air", 
    "scum", "filth", "garbage", "retard", "retarded", "dumbass", "jerk", "psycho", "crazy freak", "nutcase"
}

DESPAIR = {
    "no point", "nothing matters", "give up", "can't go on", "overwhelmed",
    "i'm done", "life is meaningless", "tired of living", "i want to disappear",
    "there's no way out", "why bother", "what's the point", "over it",
    "sick of it all", "can't take it anymore", "done with life", "fed up with everything",
    "hopeless situation", "at my limit", "can't see a future", "lost all hope"
}

INTENSIFIERS = {"very", "really", "so", "extremely", "super", "highly", "incredibly", "totally",
    "absolutely", "completely", "utterly", "unbelievably", "crazy", "insanely"
}

NEGATIONS = {"not", "never", "no", "n't", "hardly", "barely", "scarcely"}


#Sensitivity
#emotional attention
POSITIVE = {
    "hope", "helpful", "support", "improve", "proud", "brave", "strong", "capable",
    "recover", "healing", "progress", "grateful", "grace", "calm", "relief", "compassion",
    "love", "loved", "caring", "care", "kind", "kindness", "empathy", "understand",
    "understanding", "encourage", "encouraging", "inspire", "inspiring",
    "safe", "safety", "trust", "trusted", "hopeful", "valued", "respected"
}

NEGATIVE = {
    "sad", "angry", "anxious", "worthless", "hopeless", "helpless", "tired",
    "broken", "useless", "empty", "numb", "pointless", "despair", "hate", "ashamed",
    "lonely", "loneliness", "guilty", "guilt", "miserable", "insecure",
    "failure", "failed", "depressed", "depression", "anxiety", "fear", "afraid",
    "scared", "overwhelmed", "burned out", "burnt out", "hollow", "lost"
}

FIRST_PERSON = {"i", "me", "my", "mine", "myself"}

#validation seeking
VALIDATION_PHRASES = {
    "anyone else", "am i the only one", "does anyone", "please help", "what should i do",
    "is it normal", "can someone", "need advice",
    "can anyone tell me", "has anyone felt this", "should i be worried",
    "looking for advice", "can somebody help", "tell me if", "does this happen to anyone",
    "could use some help", "would appreciate advice"
}


#Worthlessness
#social comparison
SOCIAL_COMPARISON = {
    "everyone else", "others are better", "better than me", "i'm behind",
    "i'm a failure", "i can't keep up",
    "compared to others", "falling behind", "behind everyone", "not as good as",
    "less than others", "can't measure up", "always worse than", "never as good as"
}

#self-harm expression
SELF_HARM = {
    "suicide", "end my life", "kill myself", "self harm", "cutting", "overdose",
    "hang myself", "jump off", "kys", "hurt myself","kill yourself",
    "slit my wrists", "cut myself", "cut my wrists", "bleed out", "stab myself",
    "poison myself", "drink bleach", "take pills", "take too many pills", "swallow pills",
    "crash my car", "step in front of a train", "jump in front of a train", "jump off a bridge"
    
}


#Escapism
#reality avoidance 
REALITY_AVOIDANCE = {
    "escape", "run away", "numb myself", "avoid everything", "sleep all day",
    "hide from", "shut the world out",
    "pretend it's not happening", "ignore reality", "block it out", "distract myself",
    "avoid my problems", "stay in bed all day", "binge watch to forget", "drink to forget",
    "get high to escape", "daydream to avoid", "shut myself away"
}

#social withdrawal
SOCIAL_WITHDRAWAL = {
    "don't want to see anyone", "i want to be alone", "avoid friends",
    "stop talking to", "no one understand", "isolate myself",
    "push people away", "cut everyone off", "stop seeing people",
    "avoid family", "refuse to talk", "stay in my room", "hide from everyone",
    "won't answer messages", "ghost everyone", "stop going out", "don't answer calls"
}
    

# Regex patterns (case-insensitive)
RE_URL = re.compile(r'https?://\S+')
RE_NONALPHA = re.compile(r'[^a-z0-9\s]')
RE_MULTI_SPACE = re.compile(r'\s+')


#Normalization
def normalize(text: str) -> str:
    text = text.lower()
    text = RE_URL.sub(' ', text)
    text = RE_NONALPHA.sub(' ', text)
    text = RE_MULTI_SPACE.sub(' ', text).strip()
    return text

def tokenize(text: str) -> List[str]:
    return normalize(text).split()

def contains_phrase(text: str, phrases: set) -> int:
    t = ' ' + normalize(text) + ' '
    count = 0
    for p in phrases:
        np = ' ' + normalize(p) + ' '
        if np in t:
            count += 1
    return count


#Calculate core signal scores
def sentiment_polarity(text: str) -> float:
    """
    Rough polarity in [-1, 1] with negations+intensifiers.
    """
    tokens = tokenize(text)
    score = 0.0
    window = 3  # look back for negation and intensifier within small window
    for i, tok in enumerate(tokens):
        base = 0.0
        if tok in POSITIVE:
            base = 1.0
        elif tok in NEGATIVE:
            base = -1.0
        if base != 0.0:
            negated = any(tokens[j] in NEGATIONS for j in range(max(0, i-window), i))
            intensified = any(tokens[j] in INTENSIFIERS for j in range(max(0, i-window), i))
            if negated:
                base *= -0.8
            if intensified:
                base *= 1.3
            score += base
    # normalize by token count to keep range bounded
    if len(tokens) == 0:
        return 0.0
    score = max(min(score / (len(tokens) ** 0.5), 1.0), -1.0)
    return score


def toxicity_score(text: str) -> float:
    # Count toxic phrases and single words
    t = ' ' + normalize(text) + ' '
    hits = 0
    for phrase in TOXIC:
        if f' {phrase} ' in t:
            hits += 1
    # scale 0..1
    return min(hits / 3.0, 1.0)

def despair_score(text: str) -> float:
    return min(contains_phrase(text, DESPAIR) / 2.0, 1.0)


#SMIDT 6 submetrics
def emotional_attention(text: str) -> float:
    # crude proxy: first-person + emotion-laden words + exclamations
    tokens = tokenize(text)
    first_person = sum(1 for t in tokens if t in FIRST_PERSON)
    emotional_words = sum(1 for t in tokens if t in POSITIVE or t in NEGATIVE)
    exclam = text.count('!')
    raw = 0.5*min(first_person/5,1) + 0.4*min(emotional_words/10,1) + 0.1*min(exclam/3,1)
    return min(raw, 1.0)

def validation_seeking(text: str) -> float:
    return min(contains_phrase(text, VALIDATION_PHRASES) / 2.0, 1.0)

def social_comparison(text: str) -> float:
    return min(contains_phrase(text, SOCIAL_COMPARISON) / 2.0, 1.0)

def self_harm_score(text: str) -> float:
    return min(contains_phrase(text, SELF_HARM) / 2.0, 1.0)

def reality_avoidance(text: str) -> float:
    return min(contains_phrase(text, REALITY_AVOIDANCE) / 2.0, 1.0)

def social_withdrawal(text: str) -> float:
    return min(contains_phrase(text, SOCIAL_WITHDRAWAL) / 2.0, 1.0)


#combine 
def smidt_submetrics(text: str) -> Dict[str, float]:
    return {
        # Sensitivity
        "emotional_attention": emotional_attention(text),
        "validation_seeking": validation_seeking(text),
        # Worthlessness
        "social_comparison": social_comparison(text),
        "self_harm_risk": self_harm_score(text),
        # Escapism
        "reality_avoidance": reality_avoidance(text),
        "social_withdrawal": social_withdrawal(text),
    }


# Context aggregation
def aggregate_context(post_text: str, comments: Optional[List[str]] = None,
                      post_weight: float = 0.4, comment_weight: float = 0.6) -> Dict[str, float]:
    """
    Compute context-aware aggregates for polarity/toxicity/despair and SMIDT submetrics.
    """
    if not comments:
        comments = []

    def avg(lst: List[float]) -> float:
        return sum(lst)/len(lst) if lst else 0.0

    #Post
    p_post = sentiment_polarity(post_text)
    tox_post = toxicity_score(post_text)
    des_post = despair_score(post_text)
    smidt_post = smidt_submetrics(post_text)

    #Comments
    p_com = [sentiment_polarity(c) for c in comments]
    tox_com = [toxicity_score(c) for c in comments]
    des_com = [despair_score(c) for c in comments]
    smidt_com = [smidt_submetrics(c) for c in comments]

    # Weighted aggregation
    agg = {
        "polarity": post_weight * p_post + comment_weight * avg(p_com),
        "toxicity": post_weight * tox_post + comment_weight * avg(tox_com),
        "despair": post_weight * des_post + comment_weight * avg(des_com),
    }

    # Aggregate each smidt dimension across post+comments
    keys = list(smidt_post.keys())
    for k in keys:
        post_v = smidt_post[k]
        com_v = avg([d[k] for d in smidt_com]) if smidt_com else 0.0
        agg[k] = post_weight * post_v + comment_weight * com_v

    return agg


#replace after getting training weights
#label（Supportive / Neutral / Unhealthy)
def composite_risk(agg: Dict[str, float]) -> Dict[str, Any]:
    """
    Combine signals into a 0..1 risk and label.
    """
    w = {
        "polarity": 0.15,  
        "toxicity": 0.25,
        "despair": 0.25,
        "self_harm": 0.25,
        "emotional_attention": 0.03,
        "validation_seeking": 0.02,
        "social_comparison": 0.03,
        "reality_avoidance": 0.01,
        "social_withdrawal": 0.01,
    }
    # Convert polarity ([-1,1]) to riskishness: risk_from_polarity = max(0, -polarity)
    risk_polarity = max(0.0, -agg.get("polarity", 0.0))

    total = (
        w["polarity"] * risk_polarity +
        w["toxicity"] * agg.get("toxicity", 0.0) +
        w["despair"] * agg.get("despair", 0.0) +
        w["self_harm"] * agg.get("self_harm", 0.0) +
        w["emotional_attention"] * agg.get("emotional_attention", 0.0) +
        w["validation_seeking"] * agg.get("validation_seeking", 0.0) +
        w["social_comparison"] * agg.get("social_comparison", 0.0) +
        w["reality_avoidance"] * agg.get("reality_avoidance", 0.0) +
        w["social_withdrawal"] * agg.get("social_withdrawal", 0.0)
    )
    
    risk = max(0.0, min(total, 1.0))
    
    #special rule
    TOXIC_TRIG = 0.10   
    DESPAIR_TRIG = 0.20 
    SELF_HARM_TRIG = 0.1 

    if (
        agg.get("self_harm", 0.0) > SELF_HARM_TRIG
        or agg.get("despair", 0.0) >= DESPAIR_TRIG
        or agg.get("toxicity", 0.0) >= TOXIC_TRIG
    ):
        label = "Unhealthy"
        return {"risk": risk, "label": label}
    
    #common rule
    if risk >= 0.55:
        label = "Unhealthy"
    elif risk >= 0.30:
        label = "Neutral"
    else:
        label = "Supportive"
    return {"risk": risk, "label": label}


def analyze_item(post_text: str, comments: Optional[List[str]] = None) -> Dict[str, Any]:
    agg = aggregate_context(post_text, comments)
    risk_info = composite_risk(agg)
    return {**agg, **risk_info}


#test example
post = "I have autism It makes getting to know people more difficult than it should be. I've always battled low self-esteem, which I work hard to improve. My hobbies, including reading and playing video games, art and some more but they no longer seem enjoyable, and I feel as though I will constantly be by myself. I'm not sure if it's to do with depression or loneliness, but I feel this way constantly. when im at home while I'm not working or in class I’m always thinking about why I shouldn't end my life right now."
comments = ["I can relate to your struggle. I'm autistic as well and ever since childhood I struggled to connect with others. I didn't even understand what was wrong with me that others just seemed to not get me for a long time. Have you tried joining communities that have the same interests as you? I find a lot of people on the spectrum light up when they speak about their interests and hobbies. That may help you with conversation and connection"]
print(analyze_item(post, comments))

post = "I've been feeling so numb, I stay in bed all day, and I keep comparing myself to others. Does anyone else feel this way?"
comments = ["loser","fxxk u","Just kill yourself."]
print(analyze_item(post, comments))


