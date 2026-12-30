#!/usr/bin/env python3
"""Build the Time Travel Mechanics Atlas dataset from the curated list.

Source of truth for titles, descriptions and links: ../README.md (32 entries).
Classifications are editorial, carry a confidence level, and cite the entry
link as source. Fields not verified in the list stay null, never guessed.
"""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"

# category, timeline_model, who_remembers, what_persists, reset_trigger,
# loop_span, mechanic_tags, free, browser, confidence, notes
E = [
    # Loops
    ("deathloop", "DEATHLOOP", "https://bethesda.net/en/game/deathloop", "loops", "loop", "both",
     ["knowledge", "infused equipment"], "death or day end", "1 day",
     ["loop", "schedule", "assassination"], None, None, "high",
     "Colt retains memories across loops; the rival Julianna remembers too."),
    ("elsinore", "Elsinore", "https://store.steampowered.com/app/512890", "loops", "loop", "both",
     ["knowledge"], "story", "4 days",
     ["loop", "social simulation", "tragedy"], None, None, "high",
     "Ophelia relives the four days and can share what she learned."),
    ("the-forgotten-city", "The Forgotten City", "https://store.steampowered.com/app/874260/The_Forgotten_City/", "loops", "loop", "both",
     ["knowledge"], "story", "1 day, 2,000 years in the past",
     ["loop", "investigation", "moral choice"], None, None, "high", ""),
    ("in-stars-and-time", "In Stars and Time", "https://store.steampowered.com/app/1677310/In_Stars_And_Time/", "loops", "loop", "one-character",
     ["knowledge"], "death or story", "2 days",
     ["loop", "rpg", "emotional cost"], None, None, "high",
     "Only one party member remembers the loops; the rest of the party does not."),
    ("majoras-mask", "The Legend of Zelda: Majora's Mask", "https://www.nintendo.com/en-gb/Games/Nintendo-64/The-Legend-of-Zelda-Majora-s-Mask-269525.html", "loops", "loop", "both",
     ["knowledge", "masks and key items"], "manual or day end", "3 days",
     ["loop", "schedule", "intervention"], None, None, "high",
     "Most progress resets; masks, songs and key items persist."),
    ("minit", "Minit", "https://store.steampowered.com/app/609490/Minit/", "loops", "loop", "both",
     ["knowledge", "items", "shortcuts and story flags"], "timer", "60 seconds",
     ["loop", "route planning", "curse"], None, None, "medium",
     "Death every sixty seconds; collected items persist between runs."),
    ("outer-wilds", "Outer Wilds", "https://store.steampowered.com/app/753640", "loops", "loop", "both",
     ["knowledge", "ship log"], "timer", "22 minutes",
     ["loop", "exploration", "knowledge gating"], None, None, "high",
     "The protagonist remembers every loop in the fiction, and the ship log carries over. In play, progress is gated by what the player has learned."),
    ("returnal", "Returnal", "https://direct.playstation.com/en-us/buy-games/returnal-ps5", "loops", "loop", "both",
     ["knowledge", "permanent unlocks"], "death", "one crash cycle",
     ["loop", "roguelike", "shooter"], None, None, "high",
     "Selene remembers previous cycles; the planet reshapes between them."),
    ("the-sexy-brutale", "The Sexy Brutale", "https://store.steampowered.com/app/552590", "loops", "loop", "both",
     ["knowledge", "masks"], "day end", "12 hours",
     ["loop", "murder prevention", "simultaneous events"], None, None, "high", ""),
    ("twelve-minutes", "Twelve Minutes", "https://store.steampowered.com/app/1097200", "loops", "loop", "both",
     ["knowledge"], "death or loop end", "12 minutes",
     ["loop", "thriller", "foreknowledge"], None, None, "high", ""),
    # Branching and era-hopping
    ("13-sentinels", "13 Sentinels: Aegis Rim", "https://atlus.com/13sentinels/", "branching", "era-hopping", "not-applicable",
     [], None, None,
     ["non-linear chronology", "multiple eras", "reconstruction"], None, None, "medium",
     "Time is mainly narrative structure: five periods told out of order."),
    ("5d-chess", "5D Chess With Multiverse Time Travel", "https://store.steampowered.com/app/1349230/5D_Chess_With_Multiverse_Time_Travel/", "branching", "branching", "player",
     ["board states"], "manual", None,
     ["branching timelines", "chess", "multiverse"], None, None, "high",
     "Moving a piece into the past branches instead of rewriting."),
    ("chrono-trigger", "Chrono Trigger", "https://store.steampowered.com/app/613830/CHRONO_TRIGGER/", "branching", "era-hopping", "both",
     ["party", "items", "changed future"], None, None,
     ["era-hopping", "rpg", "prevent the future"], None, None, "high", ""),
    ("day-of-the-tentacle", "Day of the Tentacle Remastered", "https://store.steampowered.com/app/388210/", "branching", "era-hopping", "both",
     ["objects passed between eras"], None, None,
     ["era-hopping", "cooperation across eras", "puzzle"], None, None, "high", ""),
    ("into-the-breach", "Into the Breach", "https://store.steampowered.com/app/590380/Into_the_Breach/", "branching", "branching", "both",
     ["one surviving pilot", "knowledge"], "timeline lost", "one timeline",
     ["branching timelines", "roguelike", "tactics"], None, None, "high",
     "A lost timeline is abandoned; one pilot carries over to the next."),
    ("radiant-historia", "Radiant Historia: Perfect Chronology", "https://atlus.com/radianthistoria/system.html", "branching", "branching", "both",
     ["knowledge", "chronicle"], "manual", None,
     ["branching histories", "time nodes", "redo decisions"], None, None, "high", ""),
    ("steins-gate", "Steins;Gate", "https://store.steampowered.com/app/412830/STEINSGATE/", "branching", "mutable", "both",
     ["knowledge", "reading steiner"], "message to the past", None,
     ["world lines", "visual novel", "messages to the past"], None, None, "high",
     "Sending mail to the past shifts the world line; Okabe retains memories of previous lines."),
    ("virtues-last-reward", "Zero Escape: Virtue's Last Reward", "https://store.steampowered.com/app/477740/Zero_Escape_The_Nonary_Games/", "branching", "branching", "both",
     ["knowledge across branches"], "manual", None,
     ["flowchart", "branch knowledge", "multiple endings"], None, None, "high",
     "Sold in The Nonary Games bundle. Knowledge crosses branches by design."),
    # Rewind
    ("braid", "Braid, Anniversary Edition", "https://store.steampowered.com/app/499180/Braid_Anniversary_Edition/", "rewind", "rewind", "both",
     ["knowledge"], "manual", "seconds to minutes",
     ["unlimited rewind", "rule-changing worlds", "puzzle"], None, None, "high",
     "Some objects are immune to rewinding; later worlds tie time to movement."),
    ("ghost-trick", "Ghost Trick: Phantom Detective", "https://store.steampowered.com/app/1967430/Ghost_Trick_Phantom_Detective/", "rewind", "rewind", "both",
     ["knowledge"], "manual", "4 minutes before a death",
     ["rewind to before death", "possession", "fate change"], None, None, "high", ""),
    ("life-is-strange", "Life is Strange, Episode 1", "https://store.steampowered.com/app/319630/Life_is_Strange_Episode_1/", "rewind", "rewind", "both",
     ["knowledge"], "manual", "minutes",
     ["rewind conversations", "redo choices"], True, None, "high",
     "Max keeps what she learned while redoing conversations and choices."),
    ("prince-of-persia-sands-of-time", "Prince of Persia: The Sands of Time", "https://store.steampowered.com/app/13600/Prince_of_Persia_The_Sands_of_Time/", "rewind", "rewind", "both",
     ["knowledge"], "manual, limited resource", "seconds",
     ["limited rewind", "erase mistakes", "action"], None, None, "medium", ""),
    # Interactive fiction and browser
    ("all-roads", "All Roads", "https://ifdb.org/viewgame?id=4s7uohdncurgqb0h", "interactive-fiction", "era-hopping", "unknown",
     ["knowledge"], None, None,
     ["parser if", "identity jumps", "reconstruction"], True, None, "medium",
     "The puzzle is reconstructing what happened across time and identity."),
    ("all-things-devours", "All Things Devours", "https://ifdb.org/viewgame?id=5e23lnq25gon9tp3", "interactive-fiction", "self-cooperation", "both",
     ["knowledge"], "manual", "9 minutes",
     ["parser if", "paradox avoidance", "meet yourself"], True, None, "high", ""),
    ("chronotron", "Chronotron", "https://kbhgames.com/game/chronotron", "interactive-fiction", "self-cooperation", "player",
     ["recorded past selves"], "manual", None,
     ["cooperate with past selves", "paradox"], True, True, "high",
     "Third-party host; the original host is gone."),
    ("the-company-of-myself", "The Company of Myself", "https://www.kongregate.com/en/games/2darray/the-company-of-myself", "interactive-fiction", "self-cooperation", "player",
     ["recorded past selves"], "manual", None,
     ["recordings as past selves", "puzzle platformer"], None, True, "high", ""),
    ("cursor-10", "Cursor*10", "https://kbhgames.com/game/cursor-10", "interactive-fiction", "self-cooperation", "player",
     ["recorded cursors"], "timer", None,
     ["recorded inputs", "cooperation with past selves"], True, True, "high",
     "Third-party host; the original host is gone."),
    ("jigsaw", "Jigsaw", "https://ifdb.org/viewgame?id=28uhmejlntcbccqm", "interactive-fiction", "fixed", "both",
     ["knowledge"], None, None,
     ["parser if", "keep history on course", "era-hopping"], True, None, "high",
     "The goal is preserving history, including Sarajevo in 1914."),
    ("save-the-date", "Save the Date", "http://paperdino.com/save-the-date/", "interactive-fiction", "loop", "both",
     ["knowledge", "unlocked dialogue"], "death or replay", "one date",
     ["visual novel", "replay", "foreknowledge"], True, None, "high",
     "Replay dialogue reflects the player character awareness of previous runs; Felicia does not remember."),
    ("trinity", "Trinity", "https://ifdb.org/viewgame?id=j18kjz80hxjtyayw", "interactive-fiction", "era-hopping", "both",
     ["knowledge"], None, None,
     ["parser if", "doors into history", "infocom"], None, None, "medium", ""),
    ("vicious-cycles", "Vicious Cycles", "https://ifdb.org/viewgame?id=abbys81jz2sigdeu", "interactive-fiction", "loop", "both",
     ["knowledge"], "death or loop end", "moments before a train bombing",
     ["parser if", "failed loops", "prevention"], True, True, "high", ""),
    # Maintainer
    ("change-nothing-episode-1", "Change Nothing, Episode 1: The Café", "https://divergencearchive.com/change-nothing/", "maintainer", "branching", "both",
     ["knowledge"], None, None,
     ["branching layers", "field agent", "abandoned realities"], True, True, "high",
     "Maintainer's own work, declared. Also on itch.io: https://brcv26.itch.io/change-nothing"),
]

EXTRA_SOURCES = {
    "outer-wilds": ["https://outerwilds.fandom.com/wiki/The_protagonist"],
    "save-the-date": ["https://en.wikipedia.org/wiki/Save_the_Date_(video_game)"],
    "minit": ["https://en.wikipedia.org/wiki/Minit"],
}

DESCRIPTIONS = {
    "deathloop": "Kill eight targets before the day resets, learning the island schedule across loops.",
    "elsinore": "Ophelia relives the last four days of Hamlet, changing what characters know.",
    "the-forgotten-city": "Relive the final day of a cursed Roman city 2,000 years in the past.",
    "in-stars-and-time": "A party repeats the same two days and only one member remembers.",
    "majoras-mask": "Link relives the same three days before the moon falls.",
    "minit": "A curse kills you every sixty seconds; route planning is the puzzle.",
    "outer-wilds": "A solar system in a time loop where only what you learn carries over.",
    "returnal": "Every death loops a scout back to her crash on a shape-shifting planet.",
    "the-sexy-brutale": "Prevent murders across a simultaneous 12-hour loop.",
    "twelve-minutes": "Use foreknowledge to break a twelve-minute loop.",
    "13-sentinels": "Thirteen stories across five periods, told out of order.",
    "5d-chess": "Moving a piece back in time branches the timeline; play several boards at once.",
    "chrono-trigger": "Journey between eras to prevent a ruined future.",
    "day-of-the-tentacle": "Three friends in different eras cooperate across time.",
    "into-the-breach": "When a timeline is lost, one pilot travels back to fight in another.",
    "radiant-historia": "Return to Time Nodes and move between Standard, Alternate and Possible Histories.",
    "steins-gate": "Change the past by sending mail through a modified microwave.",
    "virtues-last-reward": "A flowchart lets you revisit decisions and carry knowledge across branches.",
    "braid": "Unlimited rewind is the basic verb; each world changes the rules of time.",
    "ghost-trick": "Travel back to four minutes before a death and rearrange the scene.",
    "life-is-strange": "Rewind to redo conversations and choices while keeping what you learned.",
    "prince-of-persia-sands-of-time": "The Dagger of Time rewinds a short stretch of action as a limited resource.",
    "all-roads": "An assassin jumps through time and identity; reconstruct what happened.",
    "all-things-devours": "Sabotage your own time travel research inside nine minutes without a paradox.",
    "chronotron": "A robot cooperates with past selves; interfering creates a paradox.",
    "the-company-of-myself": "Recordings of previous attempts become past selves you cooperate with.",
    "cursor-10": "Ten cursors replay your exact earlier movements while you control the next.",
    "jigsaw": "Visit sixteen twentieth-century events to keep history on course.",
    "save-the-date": "Your date keeps dying; each replay unlocks dialogue from what you remember.",
    "trinity": "Escape a nuclear strike through doors into moments in atomic history.",
    "vicious-cycles": "Relive the moments before a train bombing, using failed loops to prevent it.",
    "change-nothing-episode-1": "Vienna, 1932. A woman at table 14 knows your name, and every choice branches into a layer the Archive may abandon.",
}


def main() -> None:
    entries = []
    for (slug, title, url, category, model, remembers, persists, reset,
         span, tags, free, browser, confidence, notes) in E:
        entries.append({
            "id": slug,
            "title": title,
            "url": url,
            "category": category,
            "timeline_model": model,
            "who_remembers": remembers,
            "what_persists": persists,
            "reset_trigger": reset,
            "loop_span": span,
            "mechanic_tags": tags,
            "free": free,
            "browser": browser,
            "maintainer_work": category == "maintainer",
            "description": DESCRIPTIONS[slug],
            "sources": [url] + EXTRA_SOURCES.get(slug, []),
            "classification_confidence": confidence,
            "notes": notes,
        })

    assert len(entries) == 32, len(entries)
    assert len({e["id"] for e in entries}) == 32
    DATA.mkdir(parents=True, exist_ok=True)
    payload = {
        "name": "Time Travel Mechanics Atlas",
        "version": "0.1.0",
        "license": "CC0-1.0",
        "generated_from": "awesome-time-travel-games curated list (32 entries)",
        "entry_count": len(entries),
        "entries": entries,
    }
    (DATA / "atlas.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    fields = ["id", "title", "url", "category", "timeline_model", "who_remembers",
              "what_persists", "reset_trigger", "loop_span", "mechanic_tags",
              "free", "browser", "maintainer_work", "description",
              "classification_confidence", "notes"]
    with (DATA / "atlas.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for e in entries:
            row = {k: e[k] for k in fields}
            row["what_persists"] = "; ".join(e["what_persists"])
            row["mechanic_tags"] = "; ".join(e["mechanic_tags"])
            for k in ("free", "browser", "maintainer_work"):
                row[k] = "" if e[k] is None else str(e[k]).lower()
            writer.writerow(row)
    print(f"wrote {len(entries)} entries")


if __name__ == "__main__":
    main()
