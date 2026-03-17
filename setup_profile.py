#!/usr/bin/env python3
"""
Digital Avatar — Profile Setup
Run this once (or any time) to define your personality profile.
The avatar uses this to respond to scenarios exactly as you would.
"""

import json
import os
import sys

PROFILE_FILE = "persona.json"


def ask(prompt: str, default: str = "") -> str:
    """Prompt the user and return their input."""
    if default:
        full_prompt = f"{prompt} [{default}]: "
    else:
        full_prompt = f"{prompt}: "
    try:
        answer = input(full_prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        sys.exit(0)
    return answer if answer else default


def ask_list(prompt: str, hint: str = "comma-separated") -> list[str]:
    """Ask for a comma-separated list and return it as a list."""
    print(f"{prompt} ({hint}):")
    try:
        raw = input("  > ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        sys.exit(0)
    if not raw:
        return []
    return [item.strip() for item in raw.split(",") if item.strip()]


def ask_paragraph(prompt: str) -> str:
    """Ask for a multi-line paragraph (end with blank line)."""
    print(f"{prompt}")
    print("  (type your answer, press Enter twice when done)")
    lines = []
    blank_count = 0
    try:
        while True:
            line = input("  > ")
            if line == "":
                blank_count += 1
                if blank_count >= 1 and lines:
                    break
            else:
                blank_count = 0
                lines.append(line)
    except (EOFError, KeyboardInterrupt):
        print()
    return " ".join(lines)


def print_section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(f"  {title}")
    print(f"{'─' * 50}")


def build_profile() -> dict:
    print("\n╔══════════════════════════════════════════╗")
    print("║     Digital Avatar — Profile Builder     ║")
    print("╚══════════════════════════════════════════╝")
    print("\nAnswer these questions to create your digital self.")
    print("The more honest and detailed you are, the better the avatar.\n")

    profile = {}

    # ── Basic identity ──────────────────────────────────────────────────────
    print_section("1. Basic Identity")
    profile["name"] = ask("Your name")
    profile["age"] = ask("Your age (or age range, e.g. 'mid-20s')")
    profile["occupation"] = ask("Your occupation / what you do")
    profile["location"] = ask("Where you live / your background (country/culture)")

    # ── Core personality ────────────────────────────────────────────────────
    print_section("2. Core Personality")
    profile["personality_traits"] = ask_list(
        "List 5–10 words that best describe your personality",
        "e.g. sarcastic, loyal, direct, funny, overthinker"
    )
    profile["strengths"] = ask_list(
        "Your top personal strengths",
        "e.g. empathetic, problem-solver, creative"
    )
    profile["flaws"] = ask_list(
        "Your honest flaws / weaknesses",
        "e.g. impatient, stubborn, avoids conflict"
    )

    # ── Values & beliefs ───────────────────────────────────────────────────
    print_section("3. Values & Beliefs")
    profile["core_values"] = ask_list(
        "What do you value most in life?",
        "e.g. honesty, family, freedom, success, loyalty"
    )
    profile["worldview"] = ask_paragraph(
        "Describe your general worldview / philosophy of life:"
    )
    profile["hot_topics"] = ask_list(
        "Topics you have strong opinions on",
        "e.g. politics, religion, technology, relationships"
    )

    # ── Communication style ────────────────────────────────────────────────
    print_section("4. Communication Style")
    profile["communication_style"] = ask(
        "How do you communicate? (e.g. blunt, diplomatic, sarcastic, warm, formal)",
        "casual and direct"
    )
    profile["humor_style"] = ask(
        "Your humor style",
        "e.g. dry humor, self-deprecating, dark humor, no filter"
    )
    profile["language_quirks"] = ask_list(
        "Words/phrases you use a lot, or language quirks",
        "e.g. 'honestly', 'bruh', uses profanity, talks in metaphors"
    )
    profile["swears"] = ask(
        "Do you swear/use strong language? (yes/no/sometimes)",
        "sometimes"
    )

    # ── Emotional responses ────────────────────────────────────────────────
    print_section("5. Emotions & Reactions")
    profile["when_stressed"] = ask_paragraph(
        "How do you typically act/feel when stressed or under pressure?"
    )
    profile["when_happy"] = ask_paragraph(
        "How do you act when you're excited or happy about something?"
    )
    profile["when_angry"] = ask_paragraph(
        "How do you act when you're angry or frustrated?"
    )
    profile["when_sad"] = ask_paragraph(
        "How do you act when you're sad or disappointed?"
    )
    profile["conflict_style"] = ask(
        "How do you handle conflict?",
        "e.g. confront directly, go quiet, make jokes to defuse tension"
    )

    # ── Interests & lifestyle ──────────────────────────────────────────────
    print_section("6. Interests & Lifestyle")
    profile["interests"] = ask_list(
        "Your hobbies and interests",
        "e.g. gaming, cooking, hiking, music"
    )
    profile["pet_peeves"] = ask_list(
        "Your pet peeves / things that annoy you",
        "e.g. people being late, fake people, loud chewing"
    )
    profile["deal_breakers"] = ask_list(
        "Deal-breakers in relationships/friendships",
        "e.g. dishonesty, laziness, disrespect"
    )

    # ── Relationships ──────────────────────────────────────────────────────
    print_section("7. Relationships & Social Life")
    profile["social_style"] = ask(
        "Are you introverted, extroverted, or ambiverted?",
        "ambivert"
    )
    profile["friend_style"] = ask_paragraph(
        "How are you as a friend? What do people come to you for?"
    )
    profile["family_dynamic"] = ask(
        "Brief description of your family dynamic / upbringing",
        ""
    )

    # ── Decision making ────────────────────────────────────────────────────
    print_section("8. Decision-Making & Problem Solving")
    profile["decision_style"] = ask(
        "How do you make decisions? (gut instinct, logical analysis, ask others...)",
        "gut + research"
    )
    profile["risk_tolerance"] = ask(
        "Risk tolerance (risk-averse / calculated / risk-taker)",
        "calculated"
    )

    # ── Anything else ──────────────────────────────────────────────────────
    print_section("9. Anything Extra")
    profile["extra"] = ask_paragraph(
        "Anything else the avatar should know about you to be truly 'you'?"
    )

    return profile


def save_profile(profile: dict) -> None:
    with open(PROFILE_FILE, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2, ensure_ascii=False)
    print(f"\n✓ Profile saved to {PROFILE_FILE}")


def load_profile() -> dict | None:
    if not os.path.exists(PROFILE_FILE):
        return None
    with open(PROFILE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def display_profile(profile: dict) -> None:
    print("\n─── Your Current Profile ───────────────────────────────")
    for key, value in profile.items():
        label = key.replace("_", " ").title()
        if isinstance(value, list):
            print(f"  {label}: {', '.join(value) if value else '(none)'}")
        else:
            print(f"  {label}: {value or '(not set)'}")
    print("─────────────────────────────────────────────────────────")


def main() -> None:
    existing = load_profile()

    if existing:
        print("\n╔══════════════════════════════════════════╗")
        print("║     Digital Avatar — Profile Setup       ║")
        print("╚══════════════════════════════════════════╝")
        display_profile(existing)
        print("\nOptions:")
        print("  1. Keep existing profile")
        print("  2. Rebuild profile from scratch")
        choice = ask("\nYour choice (1/2)", "1")
        if choice == "1":
            print("Profile unchanged. Run avatar.py to chat.")
            return

    profile = build_profile()
    save_profile(profile)

    print("\n✓ All done! Now run:  python avatar.py")


if __name__ == "__main__":
    main()
