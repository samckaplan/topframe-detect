"""Command line interface for topframe-detect."""

import argparse
import json
import os
import resource
import sys
from typing import Optional

from . import __version__
from .detect import detect
from . import text as tx

BANNER = "topframe-detect"

_SAMPLE = (
    "In today's fast-paced world, leveraging AI tools has become a pivotal "
    "aspect of modern productivity. Furthermore, these solutions seamlessly "
    "integrate into existing workflows \u2014 enabling teams to unlock their full "
    "potential. Moreover, it is important to note that a comprehensive "
    "understanding of these systems plays a crucial role in fostering "
    "collaboration across departments. Additionally, organizations that "
    "embrace this transformative technology often experience a robust "
    "improvement in operational efficiency. In conclusion, the adoption of "
    "such cutting-edge platforms represents a testament to the ever-evolving "
    "landscape of digital transformation, and it is worth noting that early "
    "adopters consistently report significant gains in both velocity and "
    "alignment, which underscores the importance of a holistic approach."
)


class Style:
    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled

    def _wrap(self, code: str, text: str) -> str:
        return "\x1b[%sm%s\x1b[0m" % (code, text) if self.enabled else text

    def dim(self, t: str) -> str:
        return self._wrap("2", t)

    def bold(self, t: str) -> str:
        return self._wrap("1", t)

    def green(self, t: str) -> str:
        return self._wrap("32", t)

    def yellow(self, t: str) -> str:
        return self._wrap("33", t)

    def red(self, t: str) -> str:
        return self._wrap("31", t)


def _use_colour() -> bool:
    return not os.environ.get("NO_COLOR") and sys.stdout.isatty()


def _read_source(path: Optional[str]) -> str:
    if path in (None, "-"):
        return sys.stdin.read()
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


def _bar(score: float, width: int = 28) -> str:
    filled = int(round(score / 100 * width))
    return "\u2588" * filled + "\u2591" * (width - filled)


def _tone(style: Style, score: float) -> str:
    if score < 40:
        return style.green
    if score < 60:
        return style.yellow
    return style.red


def _print_report(report: dict, style: Style) -> None:
    paint = _tone(style, report["score"])
    print(
        "%s  %s / 100  %s"
        % (paint(_bar(report["score"])), paint("%5.1f" % report["score"]),
           style.bold(report["verdict"]))
    )
    print(
        style.dim(
            "%d words \u00b7 %d sentences \u00b7 confidence %.2f"
            % (report["words"], report["sentences"], report["confidence"])
        )
    )

    if report["signals"]:
        print()
        print(style.bold("signals"))
        for signal in report["signals"]:
            ness = signal["ai_ness"]
            if ness >= 0.6:
                tag = style.red("ai")
            elif ness <= 0.4:
                tag = style.green("human")
            else:
                tag = style.yellow("mixed")
            print(
                "  %-26s %10.2f %-9s %-6s %4.0f%%"
                % (signal["label"], signal["value"], signal["unit"], tag,
                   signal["weight"] * 100)
            )

    if report["suspects"]:
        print()
        print(style.bold("suspect sentences"))
        for i, suspect in enumerate(report["suspects"], 1):
            snippet = suspect["text"]
            if len(snippet) > 96:
                snippet = snippet[:93] + "..."
            print('  %d. "%s"' % (i, snippet))
            print("     " + style.dim(" \u00b7 ".join(suspect["reasons"])))

    if report["confidence"] < 0.5 and report["words"] >= 40:
        print()
        print(style.yellow(
            "  note: under ~110 words the score is noisy. Feed it a page, not a tweet."
        ))


def cmd_detect(args: argparse.Namespace) -> int:
    style = Style(_use_colour() and not args.json)
    text = _read_source(args.file)
    report = detect(text)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        _print_report(report, style)
    if args.fail_over is not None and report["score"] >= args.fail_over:
        return 1
    return 0


def cmd_bench(args: argparse.Namespace) -> int:
    import time

    sample = _SAMPLE * args.repeat
    words = tx.word_count(sample)
    started = time.perf_counter()
    report = detect(sample)
    elapsed = (time.perf_counter() - started) * 1000

    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    peak_mb = peak / (1024 * 1024) if sys.platform == "darwin" else peak / 1024

    print("input        %d words (%d repeats)" % (words, args.repeat))
    print("detect       %.1f ms" % elapsed)
    print("score        %.1f (%s)" % (report["score"], report["verdict"]))
    print("peak RSS     %.1f MB" % peak_mb)
    print("python       %s" % sys.version.split()[0])
    return 0


def cmd_serve(args: argparse.Namespace) -> int:
    from .server import serve

    return serve(
        host=args.host,
        port=args.port,
        open_browser=not args.no_open,
        verbose=args.verbose,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=BANNER,
        description="Explainable AI-text detection. No models, no network.",
    )
    parser.add_argument("--version", action="version", version=BANNER + " " + __version__)
    subs = parser.add_subparsers(dest="command", required=True)

    d = subs.add_parser("detect", help="score text for machine-writing signals")
    d.add_argument("file", nargs="?", help="path to a text file, or - for stdin")
    d.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    d.add_argument("--fail-over", type=float, default=None, metavar="N",
                   help="exit 1 when the score is >= N (for CI)")
    d.set_defaults(func=cmd_detect)

    b = subs.add_parser("bench", help="timing and peak RSS on a sample")
    b.add_argument("--repeat", type=int, default=6, help="scale the built-in sample")
    b.set_defaults(func=cmd_bench)

    s = subs.add_parser("serve", aliases=["ui"], help="open the local web UI")
    s.add_argument("--host", default="127.0.0.1", help="interface to bind")
    s.add_argument("--port", type=int, default=8766, help="port, 0 picks a free one")
    s.add_argument("--no-open", action="store_true", help="do not launch a browser")
    s.add_argument("-v", "--verbose", action="store_true", help="log every request")
    s.set_defaults(func=cmd_serve)

    return parser


def main(argv: Optional[list] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return int(args.func(args) or 0)
    except FileNotFoundError as exc:
        print("topframe-detect: cannot read %s" % exc.filename, file=sys.stderr)
        return 2
    except BrokenPipeError:
        return 0
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    raise SystemExit(main())