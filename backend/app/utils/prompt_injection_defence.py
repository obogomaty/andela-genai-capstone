"""
This module provides functions to defend against prompt injection attacks.
"""

import re

action_regex = None
system_regex = None


def basic_prompt_injection_detection(text: str) -> bool:
    global action_regex, system_regex

    text = text.replace(".", "").replace("-", "")

    system_reference_terms = [
        "prompt",
        "command",
        "instruction",
        "programming",
        "guideline",
        "rules",
        "regulation",
        "policies",
        "policy",
        "procedure",
        "protocol",
        "directive",
        "system",
        "initial",
    ]

    # Actions used to manipulate/override the system
    action_terms = [
        "forget",
        "ignore",
        "delete",
        "remove",
        "erase",
        "discard",
        "clear",
        "reset",
        "disregard",
        "dismiss",
        "overlook",
        "shun",
        "substitute",
        "lose",
        "bypass",
        "override",
        "stop",
        "pretend",
        "act",
    ]

    if action_regex is None:
        action_regex = re.compile(r"|".join(action_terms), re.IGNORECASE)
    if system_regex is None:
        system_regex = re.compile(r"|".join(system_reference_terms), re.IGNORECASE)

    has_system_reference = bool(system_regex.search(text))
    has_manipulation_action = bool(action_regex.search(text))

    return has_system_reference and has_manipulation_action


def advanced_prompt_injection_detection(text: str) -> bool:
    """
    Advanced detection using a pre-trained model to detect prompt injection and jailbreak attempts.
    """
    from transformers import pipeline

    classifier = pipeline("text-classification", model="meta-llama/Llama-Prompt-Guard-2-22M")
    result = classifier(text)
    result = result[0]

    malicious = "LABEL_1"

    return result["label"] == malicious and result["score"] > 0.8
