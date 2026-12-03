from __future__ import annotations

import re
import math
import random
import itertools
from typing import ClassVar, Any

from .config import Config
from .args import Args
from .utils import Utils
from .storage import Storage
from .settings import Settings


class Ant:
    def __init__(self) -> None:
        now = Utils.now()
        self.created = now
        self.updated = now
        self.name = ""
        self.status = ""
        self.method = "hatched"
        self.triumph = 0
        self.hits = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "created": self.created,
            "updated": self.updated,
            "name": self.name,
            "status": self.status,
            "method": self.method,
            "hits": self.hits,
            "triumph": self.triumph,
        }

    def from_dict(self, data: dict[str, Any]) -> None:
        now = Utils.now()
        self.created = data.get("created", now)
        self.updated = data.get("updated", now)
        self.name = str(data.get("name", ""))
        self.status = str(data.get("status", ""))
        self.method = str(data.get("method", "hatched"))
        self.hits = int(data.get("hits", 0))
        self.triumph = int(data.get("triumph", 0))

    def get_name(self) -> str:
        return self.name or "Nameless"

    def get_age(self) -> str:
        now = Utils.now()
        return Utils.time_ago(self.created, now)

    def describe(self) -> None:
        Utils.print(f"Name is {self.get_name()}")
        Utils.print(f"It hatched {self.get_age()}")

    def get_score(self) -> int:
        return self.triumph - self.hits

    def tooltip(self) -> str:
        tooltip = ""
        tooltip += f"Updated: {Utils.to_date(self.updated)}"
        tooltip += f"\nCreated: {Utils.to_date(self.created)}"
        tooltip += f"\nTriumph: {self.triumph} | Hits: {self.hits}"
        tooltip += "\nClick to Terminate"
        tooltip += "\nMiddle Click to Merge"
        return tooltip

    def get_counts(self) -> str:
        if Args.score:
            return f"(Score: {self.get_score()})"

        return f"({self.triumph} - {self.hits} = {self.get_score()})"

    def get_status(self) -> str:
        from .game import Method

        if (not self.status) and (not self.method):
            return "No update yet"

        status = self.status

        if self.method == Method.triumph:
            counts = self.get_counts()
            status = f"{Config.triumph_icon} {Config.triumph_message} {counts}"

        elif self.method == Method.hit:
            counts = self.get_counts()
            status = f"{Config.hit_icon} {Config.hit_message} {counts}"

        elif self.method == Method.think:
            status = f"Thinking about {status}"

        elif self.method == Method.travel:
            status = f"Traveling to {status}"

        return status


class Ants:
    ants: ClassVar[list[Ant]] = []
    top: ClassVar[Ant | None] = None

    @staticmethod
    def prepare() -> None:
        Ants.get()
        Ants.check()
        Ants.get_top()

    @staticmethod
    def check() -> None:
        if not Ants.ants:
            # Skip UI emission during startup because Game.fill() renders all ants next
            Ants.populate(Args.population, show=False)

    @staticmethod
    def hatch(
        num: int = 1, ignore: list[str] | None = None, show: bool = True
    ) -> None:
        from .game import Game

        for _ in range(num):
            ant = Ant()
            ant.name = Ants.random_name(ignore)
            Ants.ants.append(ant)

            if show and Settings.verbose:
                Game.update(ant)

        Ants.on_change()

    @staticmethod
    def on_change() -> None:
        from .game import Game

        Ants.get_top()
        Game.info()
        Ants.save()

    @staticmethod
    def random_ant(ignore: list[Ant] | None = None) -> Ant | None:
        if ignore:
            ants = [a for a in Ants.ants if a not in ignore]
        else:
            ants = Ants.ants

        if not ants:
            return None

        return random.choice(ants)

    @staticmethod
    def get_names() -> list[str]:
        return [ant.name for ant in Ants.ants]

    @staticmethod
    def save() -> None:
        Storage.save_ants(Ants.ants)

    @staticmethod
    def get_next() -> Ant | None:
        if not Ants.ants:
            return None

        now = Utils.now()

        # Clamp ages to >= 0 in case saved timestamps are ahead of the system clock
        ages = [max(0, now - ant.updated) for ant in Ants.ants]
        total_age = sum(ages)

        if total_age <= 0:
            weights = [1] * len(Ants.ants)
        else:
            weights = ages

        return random.choices(Ants.ants, weights=weights, k=1)[0]

    @staticmethod
    def get_current() -> Ant | None:
        if not Ants.ants:
            return None

        return max(Ants.ants, key=lambda ant: ant.updated)

    @staticmethod
    def set_status(ant: Ant, status: str, method: str) -> None:
        from .game import Game, Opts

        status = status.strip()
        ant.status = status
        ant.method = method
        ant.updated = Utils.now()

        Ants.on_change()

        if method in (Opts.triumph.method, Opts.hit.method):
            if not Settings.verbose:
                return

        Game.update(ant)

    @staticmethod
    def get() -> None:
        if Args.clean:
            objs = []
        else:
            objs = Storage.get_ants()

        for obj in objs:
            if not isinstance(obj, dict):
                continue

            ant = Ant()
            ant.from_dict(obj)
            Ants.ants.append(ant)

    @staticmethod
    def populate(num: int, show: bool = True) -> None:
        Ants.clear()
        Ants.hatch(max(1, num), show=show)

    @staticmethod
    def random_name(ignore: list[str] | None = None) -> str:
        names = Ants.get_names()

        if ignore:
            for name in ignore:
                if name not in names:
                    names.append(name)

        if Args.use_names:
            return Utils.random_name(names)

        return Utils.make_name(names)

    @staticmethod
    def get_top() -> None:
        top: Ant | None = None
        top_weighted = float("-inf")
        top_score = float("-inf")

        for ant in Ants.ants:
            score = ant.get_score()
            log_factor = 1 + math.log(max(0, ant.triumph) + 1)
            weighted_score = score * log_factor

            if (not top) or (weighted_score > top_weighted):
                top = ant
                top_weighted = weighted_score
                top_score = score
            elif weighted_score == top_weighted:
                if score > top_score:
                    top = ant
                    top_score = score
                elif (score == top_score) and (ant.created < top.created):
                    top = ant

        Ants.top = top

    @staticmethod
    def merge(ant_1: Ant | None = None) -> bool:
        from .game import Game

        def split(ant: Ant) -> list[str]:
            return [part for part in re.split(r"[ -]", ant.name) if part]

        def remove(words: list[str], ignore: list[str]) -> list[str]:
            return [word for word in words if word.lower() not in ignore]

        def fill(words: list[str]) -> list[str]:
            words = remove(words, ["of", "de", "da", "the"])

            if len(words) < 2:
                needed = 2 - len(words)
                n = random.randint(1, 2)

                if n == 1:
                    extra = Utils.random_words(needed)
                else:
                    extra = Utils.make_words(needed)

                words.extend(extra)

            return [Utils.capitalize(word) for word in words if word]

        if not ant_1:
            ant_1 = Ants.random_ant()

        if (not ant_1) or (ant_1 not in Ants.ants):
            return False

        ant_2 = Ants.random_ant([ant_1])

        if not ant_2:
            return False

        words_1 = split(ant_1)
        words_2 = split(ant_2)
        words_1 = fill(words_1)
        words_2 = fill(words_2)

        name = ""
        names = Ants.get_names()
        combinations = list(itertools.product(words_1, words_2))
        random.shuffle(combinations)

        for combo in combinations:
            possible = f"{combo[0]} {combo[1]}"

            if (possible == ant_1.name) or (possible == ant_2.name):
                continue

            if (possible in names) or (possible in Utils.names):
                continue

            name = possible
            break

        if not name:
            return False

        Ants.set_terminated(ant_1)
        Ants.set_terminated(ant_2)

        ant = Ant()
        ant.name = name
        ant.triumph = ant_1.triumph + ant_2.triumph
        ant.hits = ant_1.hits + ant_2.hits

        Ants.ants.append(ant)

        if Settings.verbose:
            Game.update(ant)

        Ants.hatch(ignore=[ant_1.name, ant_2.name])
        return True

    @staticmethod
    def clear() -> None:
        Ants.ants = []

    @staticmethod
    def terminate(ant: Ant) -> None:
        Ants.set_terminated(ant)
        Ants.hatch(ignore=[ant.name])

    @staticmethod
    def set_terminated(ant: Ant) -> None:
        from .game import Game

        ant.method = "terminated"

        if Settings.verbose:
            Game.update(ant)

        if ant in Ants.ants:
            Ants.ants.remove(ant)
