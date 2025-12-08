"""
Bias and Sensitive Content Analyzer Service

Analyzes text content for:
- Political bias (left/right/neutral) with intensity (mild/strong/extreme)
- Sensitive topics (depression, eating disorders, self-harm, etc.)
- Provides counterbalancing article suggestions

This integrates patterns from the research modules:
- __V1/_RESEARCH_MODULES/anti-siloing-api/ for bias detection
- __V1/_RESEARCH_MODULES/unhealthy_words_detector/ for sensitive content
"""

import re
from typing import Literal
from dataclasses import dataclass


# Type definitions
PoliticalLeaning = Literal["left", "right", "neutral"]
BiasIntensity = Literal["mild", "strong", "extreme"]


@dataclass
class BiasAnalysisSuggestion:
    title: str
    url: str
    description: str | None = None
    leaning: PoliticalLeaning | None = None


@dataclass
class BiasAnalysisResult:
    political_leaning: PoliticalLeaning
    intensity: BiasIntensity
    explanation: str
    sensitive_topics: list[str]
    suggestion: BiasAnalysisSuggestion | None = None


# Political keywords and phrases for bias detection
# These are simplified patterns - the full research module uses ML models
LEFT_INDICATORS = {
    # Policy positions
    "climate change", "climate crisis", "green new deal", "universal healthcare",
    "medicare for all", "wealth inequality", "income inequality", "social justice",
    "systemic racism", "institutional racism", "reproductive rights", "gun control",
    "gun safety", "assault weapons ban", "defund police", "police reform",
    "immigration reform", "path to citizenship", "dreamers", "undocumented",
    "workers rights", "union", "labor rights", "living wage", "minimum wage increase",
    "corporate greed", "wall street", "billionaire tax", "wealth tax",
    "progressive", "equity", "marginalized communities",
    # Sources/figures often cited
    "bernie sanders", "aoc", "alexandria ocasio", "elizabeth warren",
    "the squad", "democratic socialism",
}

RIGHT_INDICATORS = {
    # Policy positions
    "illegal immigration", "illegal aliens", "border security", "build the wall",
    "second amendment", "gun rights", "pro-life", "unborn", "sanctity of life",
    "traditional values", "family values", "religious freedom", "free market",
    "deregulation", "tax cuts", "small government", "limited government",
    "personal responsibility", "law and order", "back the blue", "thin blue line",
    "critical race theory", "woke", "cancel culture", "political correctness",
    "socialist", "socialism", "radical left", "far left", "leftist agenda",
    "mainstream media", "fake news", "deep state", "election integrity",
    "voter id", "conservative", "patriot", "freedom",
    # Sources/figures often cited
    "trump", "desantis", "heritage foundation", "federalist",
}

# Sensitive topic detection (adapted from unhealthy_words_detector)
DEPRESSION_INDICATORS = {
    "depressed", "depression", "hopeless", "worthless", "empty inside",
    "no point", "nothing matters", "give up", "can't go on", "overwhelmed",
    "tired of living", "want to disappear", "why bother", "lost all hope",
    "suicidal", "end my life", "kill myself",
}

EATING_DISORDER_INDICATORS = {
    "anorexia", "bulimia", "binge eating", "purging", "body dysmorphia",
    "starving myself", "not eating", "hate my body", "too fat", "counting calories",
    "thinspo", "pro-ana", "fasting", "restrict", "restricting",
}

SELF_HARM_INDICATORS = {
    "self harm", "cutting", "hurt myself", "self-injury", "burn myself",
    "scratch myself", "hitting myself", "pulling hair out",
}

ANXIETY_INDICATORS = {
    "anxiety", "anxious", "panic attack", "can't breathe", "heart racing",
    "constant worry", "overthinking", "nervous breakdown", "phobia",
}

SUBSTANCE_INDICATORS = {
    "addiction", "addicted", "substance abuse", "alcoholic", "drug abuse",
    "overdose", "withdrawal", "rehab", "sober", "relapse",
}

# Counterbalancing sources database (simplified - in production this would be a real database)
COUNTERBALANCE_SOURCES = {
    "left": [
        BiasAnalysisSuggestion(
            title="NPR: Balanced News Coverage",
            url="https://www.npr.org/",
            description="Non-profit news organization known for balanced reporting on current events.",
            leaning="neutral"
        ),
        BiasAnalysisSuggestion(
            title="The Wall Street Journal: Analysis",
            url="https://www.wsj.com/",
            description="Business-focused journalism with center-right editorial perspective.",
            leaning="right"
        ),
        BiasAnalysisSuggestion(
            title="Reuters: Fact-Based Reporting",
            url="https://www.reuters.com/",
            description="International news agency known for factual, unbiased reporting.",
            leaning="neutral"
        ),
    ],
    "right": [
        BiasAnalysisSuggestion(
            title="NPR: Balanced News Coverage",
            url="https://www.npr.org/",
            description="Non-profit news organization known for balanced reporting on current events.",
            leaning="neutral"
        ),
        BiasAnalysisSuggestion(
            title="The Atlantic: Long-form Analysis",
            url="https://www.theatlantic.com/",
            description="Magazine covering politics, culture, and current affairs with center-left perspective.",
            leaning="left"
        ),
        BiasAnalysisSuggestion(
            title="AP News: Fact-Based Reporting",
            url="https://apnews.com/",
            description="Non-profit news agency known for factual, unbiased reporting.",
            leaning="neutral"
        ),
    ],
    "neutral": [
        BiasAnalysisSuggestion(
            title="AllSides: Multi-perspective News",
            url="https://www.allsides.com/",
            description="Shows news from left, center, and right perspectives side by side.",
            leaning="neutral"
        ),
    ]
}


def normalize_text(text: str) -> str:
    """Normalize text for analysis."""
    text = text.lower()
    text = re.sub(r'https?://\S+', ' ', text)  # Remove URLs
    text = re.sub(r'[^\w\s]', ' ', text)  # Remove punctuation
    text = re.sub(r'\s+', ' ', text).strip()  # Normalize whitespace
    return text


def count_phrase_matches(text: str, phrases: set[str]) -> int:
    """Count how many phrases from the set appear in the text."""
    normalized = normalize_text(text)
    count = 0
    for phrase in phrases:
        if phrase.lower() in normalized:
            count += 1
    return count


def detect_political_bias(text: str) -> tuple[PoliticalLeaning, BiasIntensity, str]:
    """
    Detect political leaning and intensity from text.
    Returns (leaning, intensity, explanation).
    """
    left_count = count_phrase_matches(text, LEFT_INDICATORS)
    right_count = count_phrase_matches(text, RIGHT_INDICATORS)
    
    total_indicators = left_count + right_count
    
    # Determine leaning
    if total_indicators == 0:
        return "neutral", "mild", "No significant political bias indicators detected in this content."
    
    if left_count > right_count * 1.5:
        leaning: PoliticalLeaning = "left"
        dominant_count = left_count
    elif right_count > left_count * 1.5:
        leaning = "right"
        dominant_count = right_count
    else:
        leaning = "neutral"
        return "neutral", "mild", "Content contains roughly balanced political perspectives."
    
    # Determine intensity based on indicator density
    text_length = len(text.split())
    indicator_density = dominant_count / max(text_length / 100, 1)
    
    if indicator_density > 3 or dominant_count > 10:
        intensity: BiasIntensity = "extreme"
        explanation = f"Content shows extreme {leaning}-leaning bias with {dominant_count} strong indicators. This represents a highly one-sided perspective that may benefit from counterbalancing viewpoints."
    elif indicator_density > 1.5 or dominant_count > 5:
        intensity = "strong"
        explanation = f"Content shows strong {leaning}-leaning bias with {dominant_count} indicators. Consider seeking alternative perspectives for a more balanced view."
    else:
        intensity = "mild"
        explanation = f"Content shows mild {leaning}-leaning tendencies with {dominant_count} indicators. The bias is present but not overwhelming."
    
    return leaning, intensity, explanation


def detect_sensitive_topics(text: str) -> list[str]:
    """Detect sensitive topics in the text."""
    topics = []
    
    if count_phrase_matches(text, DEPRESSION_INDICATORS) > 0:
        topics.append("Depression / Mental Health")
    
    if count_phrase_matches(text, EATING_DISORDER_INDICATORS) > 0:
        topics.append("Eating Disorders")
    
    if count_phrase_matches(text, SELF_HARM_INDICATORS) > 0:
        topics.append("Self-Harm")
    
    if count_phrase_matches(text, ANXIETY_INDICATORS) > 0:
        topics.append("Anxiety")
    
    if count_phrase_matches(text, SUBSTANCE_INDICATORS) > 0:
        topics.append("Substance Use")
    
    return topics


def get_counterbalance_suggestion(leaning: PoliticalLeaning) -> BiasAnalysisSuggestion | None:
    """Get a counterbalancing article suggestion based on detected bias."""
    suggestions = COUNTERBALANCE_SOURCES.get(leaning, [])
    if suggestions:
        # Return the first suggestion (in production, this could be randomized or personalized)
        return suggestions[0]
    return None


def analyze_bias(text: str) -> BiasAnalysisResult:
    """
    Main entry point for bias analysis.
    Analyzes text for political bias, intensity, and sensitive topics.
    """
    if not text or not text.strip():
        return BiasAnalysisResult(
            political_leaning="neutral",
            intensity="mild",
            explanation="No content provided for analysis.",
            sensitive_topics=[],
            suggestion=None
        )
    
    # Detect political bias
    leaning, intensity, explanation = detect_political_bias(text)
    
    # Detect sensitive topics
    sensitive_topics = detect_sensitive_topics(text)
    
    # Get counterbalancing suggestion (only for biased content)
    suggestion = None
    if leaning != "neutral" and intensity in ("strong", "extreme"):
        suggestion = get_counterbalance_suggestion(leaning)
    
    return BiasAnalysisResult(
        political_leaning=leaning,
        intensity=intensity,
        explanation=explanation,
        sensitive_topics=sensitive_topics,
        suggestion=suggestion
    )


def result_to_dict(result: BiasAnalysisResult) -> dict:
    """Convert BiasAnalysisResult to dictionary for JSON response."""
    return {
        "politicalLeaning": result.political_leaning,
        "intensity": result.intensity,
        "explanation": result.explanation,
        "sensitiveTopics": result.sensitive_topics,
        "suggestion": {
            "title": result.suggestion.title,
            "url": result.suggestion.url,
            "description": result.suggestion.description,
            "leaning": result.suggestion.leaning,
        } if result.suggestion else None
    }

