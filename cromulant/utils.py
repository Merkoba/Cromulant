from __future__ import annotations

import random
import colorsys
import time
from datetime import datetime
from typing import ClassVar

from wonderwords import RandomWord, RandomSentence  # type: ignore
from fontTools.ttLib import TTFont  # type: ignore

from .config import Config


class Utils:
    names: ClassVar[list[str]] = []
    countries: ClassVar[list[str]] = []
    font_chars_cache: ClassVar[dict[str, list[str]]] = {}
    rand_word: RandomWord
    rand_sentence: RandomSentence
    vowels = "aeiou"
    consonants = "bcdfghjklmnpqrstvwxyz"

    @staticmethod
    def prepare() -> None:
        from .storage import Storage

        Utils.names = Storage.get_names()
        Utils.countries = Storage.get_countries()
        Utils.rand_word = RandomWord()
        Utils.rand_sentence = RandomSentence()

    @staticmethod
    def now() -> int:
        return int(time.time())

    @staticmethod
    def singular_or_plural(num: float, singular: str, plural: str) -> str:
        if num == 1:
            return singular

        return plural

    @staticmethod
    def time_ago(start_time: float, end_time: float) -> str:
        diff = end_time - start_time
        seconds = int(diff)

        if seconds < 60:
            word = Utils.singular_or_plural(seconds, "second", "seconds")
            return f"{seconds} {word} ago"

        minutes = seconds // 60

        if minutes < 60:
            word = Utils.singular_or_plural(minutes, "minute", "minutes")
            return f"{minutes} {word} ago"

        hours = minutes / 60

        if hours < 24:
            word = Utils.singular_or_plural(hours, "hour", "hours")
            return f"{hours:.1f} {word} ago"

        days = hours / 24

        if days < 30:
            word = Utils.singular_or_plural(days, "day", "days")
            return f"{days:.1f} {word} ago"

        months = days / 30

        if months < 12:
            word = Utils.singular_or_plural(months, "month", "months")
            return f"{months:.1f} {word} ago"

        years = months / 12
        word = Utils.singular_or_plural(years, "year", "years")
        return f"{years:.1f} {word} ago"

    @staticmethod
    def print(text: str) -> None:
        print(text)  # noqa: T201

    @staticmethod
    def random_color(seed: str) -> tuple[int, int, int]:
        # Use a local RNG so hashing a seed never mutates global random state
        rng = random.Random(hash(seed))

        h, s, l = (
            rng.random(),
            0.5 + rng.random() / 2.0,
            0.4 + rng.random() / 5.0,
        )

        r, g, b = (min(255, int(256 * i)) for i in colorsys.hls_to_rgb(h, l, s))
        return r, g, b

    @staticmethod
    def random_name(ignore: list[str], include: list[str] | None = None) -> str:
        # Copy the global pool so per-call additions never mutate Utils.names
        names = list(Utils.names)

        if include:
            seen = set(names)

            for name in include:
                if name not in seen:
                    names.append(name)
                    seen.add(name)

        ignore_set = set(ignore)
        filtered = [name for name in names if name not in ignore_set]

        if not filtered:
            return Utils.make_name(ignore)

        return random.choice(filtered)

    @staticmethod
    def get_rgb(color: tuple[int, int, int]) -> str:
        return f"rgb{color}"

    @staticmethod
    def random_character(font_path: str, num: int) -> str:
        characters = Utils.font_chars_cache.get(font_path)

        if characters is None:
            # Parse the font once and close it cleanly to avoid leaking file handles
            with TTFont(font_path) as font:
                unicode_map = font.getBestCmap()

            if not unicode_map:
                Utils.font_chars_cache[font_path] = []
                return ""

            characters = [
                chr(code_point)
                for code_point in unicode_map
                if chr(code_point).isprintable() and not chr(code_point).isspace()
            ]

            Utils.font_chars_cache[font_path] = characters

        if len(characters) < num:
            return ""

        selected = random.sample(characters, num)
        return " ".join(selected)

    @staticmethod
    def random_emoji(num: int) -> str:
        return Utils.random_character(str(Config.emoji_font_path), num)

    @staticmethod
    def to_date(timestamp: float) -> str:
        dt_object = datetime.fromtimestamp(timestamp)
        hour = dt_object.strftime("%I").lstrip("0")
        return dt_object.strftime(f"%b %d %Y - {hour}:%M %p")

    @staticmethod
    def get_timeword(minutes: float) -> str:
        if minutes < 1:
            seconds = round(minutes * 60)

            if seconds == 1:
                return "1 second"

            if seconds < 60:
                return f"{seconds} seconds"

        if minutes == 1:
            return "1 minute"

        return f"{round(minutes)} minutes"

    @staticmethod
    def random_country(ignore: list[str]) -> str:
        ignore_set = set(ignore)
        filtered = [country for country in Utils.countries if country not in ignore_set]

        if not filtered:
            return "Somewhere"

        return random.choice(filtered)

    @staticmethod
    def random_word(noun: bool = True, adj: bool = True) -> str:
        opts = []

        if noun:
            opts.append("noun")

        if adj:
            opts.append("adjective")

        if not len(opts):
            return ""

        word = Utils.rand_word.word(include_categories=opts, word_max_length=8)
        return str(word)

    @staticmethod
    def random_words(num: int = 1, noun: bool = True, adj: bool = True) -> list[str]:
        return [Utils.random_word(noun=noun, adj=adj) for _ in range(num)]

    @staticmethod
    def capitalize(word: str) -> str:
        if not word:
            return ""

        return word[0].upper() + word[1:]

    @staticmethod
    def words_1() -> str:
        return str(Utils.rand_sentence.simple_sentence())

    @staticmethod
    def words_2() -> str:
        return str(Utils.rand_sentence.bare_bone_sentence())

    @staticmethod
    def words_3() -> str:
        return str(Utils.rand_sentence.bare_bone_with_adjective())

    @staticmethod
    def words_4() -> str:
        return str(Utils.rand_sentence.sentence())

    @staticmethod
    def make_word() -> str:
        name = ""
        name += random.choice(Utils.consonants)
        name += random.choice(Utils.vowels)
        name += random.choice(Utils.consonants)
        name += random.choice(Utils.vowels)
        return name

    @staticmethod
    def make_words(num: int = 1) -> list[str]:
        return [Utils.make_word() for _ in range(num)]

    @staticmethod
    def make_name(ignore: list[str], num_words: int = 2) -> str:
        for _ in range(100):
            words = Utils.make_words(num_words)
            words = [word.capitalize() for word in words]
            name = " ".join(words)

            if name not in ignore:
                return name

        return Utils.make_name(ignore, num_words + 1)
