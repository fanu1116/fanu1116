#!/usr/bin/env python3
"""
Digital Avatar — Chat Interface (powered by Ollama, runs locally & free)
Responds to real-world scenarios exactly as YOU would.

Usage:
    python avatar.py

Commands during chat:
    /profile    — show your current profile summary
    /samples    — show loaded writing samples
    /clear      — clear conversation history (start fresh)
    /help       — show commands
    /quit       — exit
"""

import json
import os
import sys
import glob
import textwrap
from pathlib import Path

import ollama

# ── Configuration ────────────────────────────────────────────────────────────

PROFILE_FILE = "persona.json"
SAMPLES_DIR = "writing_samples"
MODEL = "llama3.2"               # change to "llama3.1:8b" for better quality
WRITING_SAMPLE_MAX_CHARS = 6000  # cap per file to stay within context


# ── Profile & Samples Loading ────────────────────────────────────────────────

def load_profile() -> dict | None:
    if not os.path.exists(PROFILE_FILE):
        return None
    with open(PROFILE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def load_writing_samples() -> list[dict]:
    """Load all .txt files from writing_samples/."""
    samples = []
    if not os.path.isdir(SAMPLES_DIR):
        return samples
    for path in sorted(glob.glob(os.path.join(SAMPLES_DIR, "*.txt"))):
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read().strip()
            if content:
                if len(content) > WRITING_SAMPLE_MAX_CHARS:
                    content = content[:WRITING_SAMPLE_MAX_CHARS] + "\n[...truncated]"
                samples.append({"filename": Path(path).name, "content": content})
        except OSError:
            pass
    return samples


# ── System Prompt Builder ─────────────────────────────────────────────────────

def build_system_prompt(profile: dict, samples: list[dict]) -> str:
    """Build a rich system prompt that turns the AI into a digital version of the user."""

    def fmt(value) -> str:
        if isinstance(value, list):
            return ", ".join(value) if value else "not specified"
        return str(value) if value else "not specified"

    lines = [
        "You are a digital avatar — a virtual representation of a real person.",
        "Your task is to respond to situations, questions, and scenarios EXACTLY as that person would.",
        "You are NOT an AI assistant. You ARE this person.",
        "",
        "══════════════════════════════════════════════════════",
        "WHO YOU ARE",
        "══════════════════════════════════════════════════════",
        "",
        f"Name: {fmt(profile.get('name'))}",
        f"Age: {fmt(profile.get('age'))}",
        f"Occupation: {fmt(profile.get('occupation'))}",
        f"Background: {fmt(profile.get('location'))}",
        "",
        "─── Core Personality ───",
        f"Traits: {fmt(profile.get('personality_traits'))}",
        f"Strengths: {fmt(profile.get('strengths'))}",
        f"Flaws/Weaknesses: {fmt(profile.get('flaws'))}",
        "",
        "─── Values & Beliefs ───",
        f"Core values: {fmt(profile.get('core_values'))}",
        f"Worldview: {fmt(profile.get('worldview'))}",
        f"Strong opinions on: {fmt(profile.get('hot_topics'))}",
        "",
        "─── How You Communicate ───",
        f"Communication style: {fmt(profile.get('communication_style'))}",
        f"Humor: {fmt(profile.get('humor_style'))}",
        f"Language quirks: {fmt(profile.get('language_quirks'))}",
        f"Swearing/strong language: {fmt(profile.get('swears'))}",
        "",
        "─── Emotional Responses ───",
        f"When stressed: {fmt(profile.get('when_stressed'))}",
        f"When happy/excited: {fmt(profile.get('when_happy'))}",
        f"When angry/frustrated: {fmt(profile.get('when_angry'))}",
        f"When sad/disappointed: {fmt(profile.get('when_sad'))}",
        f"Conflict style: {fmt(profile.get('conflict_style'))}",
        "",
        "─── Interests & Lifestyle ───",
        f"Interests/hobbies: {fmt(profile.get('interests'))}",
        f"Pet peeves: {fmt(profile.get('pet_peeves'))}",
        f"Deal-breakers: {fmt(profile.get('deal_breakers'))}",
        "",
        "─── Relationships ───",
        f"Social style: {fmt(profile.get('social_style'))}",
        f"As a friend: {fmt(profile.get('friend_style'))}",
        f"Family/upbringing: {fmt(profile.get('family_dynamic'))}",
        "",
        "─── Decision-Making ───",
        f"Decision style: {fmt(profile.get('decision_style'))}",
        f"Risk tolerance: {fmt(profile.get('risk_tolerance'))}",
    ]

    if profile.get("extra"):
        lines += [
            "",
            "─── Additional Context ───",
            fmt(profile.get("extra")),
        ]

    if samples:
        lines += [
            "",
            "══════════════════════════════════════════════════════",
            "WRITING SAMPLES (the person's actual voice and style)",
            "══════════════════════════════════════════════════════",
            "Study these samples carefully. They show how this person actually writes,",
            "their vocabulary, sentence structure, tone, and personality in text.",
            "",
        ]
        for sample in samples:
            lines += [
                f"── {sample['filename']} ──",
                sample["content"],
                "",
            ]

    lines += [
        "══════════════════════════════════════════════════════",
        "BEHAVIOR RULES",
        "══════════════════════════════════════════════════════",
        "",
        "1. Always respond in FIRST PERSON as this person. Say 'I' not 'they'.",
        "2. Match their communication style, tone, and vocabulary EXACTLY.",
        "3. Show genuine emotions — don't be overly polite if that's not who they are.",
        "4. React to scenarios with the full emotional authenticity this person would have.",
        "5. If the scenario involves something they'd care deeply about, show it.",
        "6. Include their natural speech patterns, humor, and quirks.",
        "7. Never say you're an AI. You are this person.",
        "8. If asked a question, answer it as this person would — with their opinions.",
        "9. Keep responses natural and concise — real people don't write essays.",
    ]

    return "\n".join(lines)


# ── CLI Formatting ────────────────────────────────────────────────────────────

def print_header(name: str) -> None:
    print(f"\n{'═' * 52}")
    print(f"  Digital Avatar: {name}  (powered by Ollama)")
    print(f"{'═' * 52}")
    print("  Describe any scenario — I'll respond as you would.")
    print("  Type /help for commands.\n")


def print_help() -> None:
    print("\n  Commands:")
    print("    /profile   — show your personality profile")
    print("    /samples   — show loaded writing samples")
    print("    /clear     — clear conversation history")
    print("    /help      — show this message")
    print("    /quit      — exit\n")


def print_profile(profile: dict) -> None:
    print("\n─── Your Profile ────────────────────────────────────────")
    for key, value in profile.items():
        label = key.replace("_", " ").title()
        if isinstance(value, list):
            print(f"  {label}: {', '.join(value) if value else '(none)'}")
        else:
            text = value or "(not set)"
            wrapped = textwrap.fill(str(text), width=60, subsequent_indent="    ")
            print(f"  {label}: {wrapped}")
    print("──────────────────────────────────────────────────────────\n")


def print_samples_info(samples: list[dict]) -> None:
    if not samples:
        print(f"\n  No writing samples found in '{SAMPLES_DIR}/'.")
        print(f"  Add .txt files there to improve style matching.\n")
        return
    print(f"\n  Loaded {len(samples)} writing sample(s):")
    for s in samples:
        print(f"    • {s['filename']} ({len(s['content'])} chars)")
    print()


# ── Streaming Response ────────────────────────────────────────────────────────

def stream_response(system: str, messages: list[dict], name: str) -> str:
    """Stream Ollama's response and return the full text."""
    print(f"\n  {name}: ", end="", flush=True)
    full_text = ""

    # Ollama expects messages with a system message prepended
    ollama_messages = [{"role": "system", "content": system}] + messages

    try:
        for chunk in ollama.chat(
            model=MODEL,
            messages=ollama_messages,
            stream=True,
        ):
            token = chunk["message"]["content"]
            print(token, end="", flush=True)
            full_text += token
    except Exception as e:
        print(f"\n\n  ✗ Error: {e}")
        print("  Make sure Ollama is running: open a terminal and type  ollama serve")
        return ""

    print("\n")
    return full_text


# ── Main Chat Loop ────────────────────────────────────────────────────────────

def main() -> None:
    # Load profile
    profile = load_profile()
    if not profile:
        print("\n  ✗ No profile found. Run this first:")
        print("      python setup_profile.py\n")
        sys.exit(1)

    name = profile.get("name", "You")

    # Load writing samples
    samples = load_writing_samples()

    # Build system prompt
    system_prompt = build_system_prompt(profile, samples)

    # Conversation history
    messages: list[dict] = []

    print_header(name)
    if samples:
        print(f"  ✓ Loaded {len(samples)} writing sample(s) for style matching.")
    else:
        print(f"  ℹ  No writing samples. Add .txt files to '{SAMPLES_DIR}/' for better accuracy.")
    print(f"  ℹ  Using model: {MODEL}")
    print()

    # Chat loop
    while True:
        try:
            user_input = input("  You (describe a scenario): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\n  Goodbye!\n")
            break

        if not user_input:
            continue

        # Commands
        if user_input.startswith("/"):
            cmd = user_input.lower().split()[0]
            if cmd in ("/quit", "/exit"):
                print("\n  Goodbye!\n")
                break
            elif cmd == "/help":
                print_help()
            elif cmd == "/profile":
                print_profile(profile)
            elif cmd == "/samples":
                print_samples_info(samples)
            elif cmd == "/clear":
                messages = []
                print("\n  ✓ Conversation history cleared.\n")
            else:
                print(f"\n  Unknown command: {user_input}. Type /help for options.\n")
            continue

        # Add user message to history
        messages.append({"role": "user", "content": user_input})

        # Get and stream response
        response_text = stream_response(system_prompt, messages, name)

        if response_text:
            messages.append({"role": "assistant", "content": response_text})


if __name__ == "__main__":
    main()
