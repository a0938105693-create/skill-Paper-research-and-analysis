"""Command-line interface for ResearchCritic."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .agent import ResearchCriticAgent
from .arxiv_client import search_arxiv
from .discovery import default_since_year, discover_papers, flatten_top_venues, load_discovery_record
from .llm import get_deepseek_api_key, read_api_key_file, run_openai_compatible_chat
from .models import PaperMemory
from .paper_parser import build_evidence_cards, digest_markdown, parse_paper_file
from .prompts import assembled_system_prompt, read_prompt, strip_outer_code_fence
from .router import route_user_text
from .sectioned import generate_sectioned_analysis
from .tools import load_paper, save_markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="researchcritic")
    parser.add_argument("--workspace", default=".", help="Workspace for .researchcritic/state.json")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("welcome", help="Print the startup message")

    prompt = sub.add_parser("prompt", help="Print prompt assets")
    prompt.add_argument(
        "--kind",
        choices=["system", "single", "survey", "assembled"],
        default="assembled",
    )

    route = sub.add_parser("route", help="Classify a user request")
    route.add_argument("text")

    frame = sub.add_parser("frame", help="Manage the research frame")
    frame_sub = frame.add_subparsers(dest="frame_command", required=True)
    frame_set = frame_sub.add_parser("set", help="Set the research frame")
    frame_set.add_argument("--domain", required=True)
    frame_set.add_argument("--question", required=True)
    frame_set.add_argument("--scenario", required=True)
    frame_set.add_argument("--goal", required=True)
    frame_set.add_argument("--constraints", default="")
    frame_sub.add_parser("show", help="Show the current research frame")

    analyze = sub.add_parser("analyze-request", help="Build an LLM request for paper analysis")
    analyze.add_argument("--paper", required=True, help="Trusted paper text file path")
    analyze.add_argument("--base-dir", default=".", help="Allowed base directory for paper path")
    analyze.add_argument("--out", help="Optional JSON output file")

    survey = sub.add_parser("survey-request", help="Build an LLM request for survey generation")
    survey.add_argument("--out", help="Optional JSON output file")

    memory = sub.add_parser("memory", help="Manage paper memory cards")
    memory_sub = memory.add_subparsers(dest="memory_command", required=True)
    memory_add = memory_sub.add_parser("add-minimal", help="Add a minimal paper memory card")
    memory_add.add_argument("--title", required=True)
    memory_add.add_argument("--problem", default="")
    memory_add.add_argument("--method", default="")
    memory_add.add_argument("--evidence", default="")
    memory_add.add_argument("--weaknesses", default="")
    memory_sub.add_parser("list", help="List paper memory cards")

    save = sub.add_parser("save-markdown", help="Safely save Markdown content from a file")
    save.add_argument("--content-file", required=True)
    save.add_argument("--filename", required=True)
    save.add_argument("--directory", default="reports")
    save.add_argument("--overwrite", action="store_true")

    arxiv = sub.add_parser("arxiv-search", help="Search arXiv and print paper metadata")
    arxiv.add_argument("query")
    arxiv.add_argument("--max-results", type=int, default=5)
    arxiv.add_argument("--timeout", type=int, default=60)
    arxiv.add_argument("--out-dir", help="Optional directory to save abstract Markdown files")

    discover = sub.add_parser(
        "discover",
        help="Discover recent papers, download open PDFs, extract full text, and build digests",
    )
    discover.add_argument("query", help="Research direction or paper search query")
    discover.add_argument("--out-dir", required=True, help="Output folder for metadata, abstracts, PDFs")
    discover.add_argument("--since-year", type=int, default=default_since_year())
    discover.add_argument("--max-results", type=int, default=30)
    discover.add_argument("--sources", default="arxiv,semantic_scholar")
    discover.add_argument(
        "--venue-profiles",
        default="all",
        help="all, ai_ml, nlp, cv, data_ir, systems, security, pl_se, hci_graphics, or comma-separated custom venues",
    )
    discover.add_argument("--no-download-pdfs", action="store_true")
    discover.add_argument("--timeout", type=int, default=90)
    discover.add_argument("--list-venues", action="store_true")

    digest = sub.add_parser("paper-digest", help="Parse paper text into sections and evidence cards")
    digest.add_argument("--paper", required=True)
    digest.add_argument("--out", help="Optional Markdown digest output file")
    digest.add_argument("--json-out", help="Optional JSON digest output file")

    deepseek = sub.add_parser("deepseek-run", help="Run a prepared request with DeepSeek")
    deepseek.add_argument("--request-json", required=True)
    deepseek.add_argument("--out", help="Optional Markdown output file")
    deepseek.add_argument("--model", default="deepseek-v4-pro")
    deepseek.add_argument("--base-url", default="https://api.deepseek.com")
    deepseek.add_argument("--api-key-file", help="Read API key from a local file without printing it")
    deepseek.add_argument("--reasoning-effort", default="high")
    deepseek.add_argument("--thinking", action="store_true")
    deepseek.add_argument("--max-tokens", type=int)

    sectioned = sub.add_parser(
        "deepseek-sectioned-analysis",
        help="Generate a single-paper report with one model call per section",
    )
    sectioned.add_argument("--paper", required=True)
    sectioned.add_argument("--base-dir", default=".")
    sectioned.add_argument("--digest", help="Optional paper digest/evidence-card file")
    sectioned.add_argument("--out", required=True)
    sectioned.add_argument("--model", default="deepseek-v4-pro")
    sectioned.add_argument("--base-url", default="https://api.deepseek.com")
    sectioned.add_argument("--api-key-file", help="Read API key from a local file without printing it")
    sectioned.add_argument("--reasoning-effort", default="high")
    sectioned.add_argument("--thinking", action="store_true")
    sectioned.add_argument("--max-tokens-per-section", type=int, default=2500)
    sectioned.add_argument("--context-chars", type=int, default=9000)
    sectioned.add_argument(
        "--sections",
        help="Optional comma-separated section numbers, for example 0,4,7,10",
    )

    discovered = sub.add_parser(
        "deepseek-analyze-discovered",
        help="Run full-text sectioned analysis from discovery metadata, extracted text, and digest",
    )
    discovered.add_argument("--discovery-dir", required=True)
    discovered.add_argument("--paper-index", type=int, default=1)
    discovered.add_argument("--out", required=True)
    discovered.add_argument("--model", default="deepseek-v4-pro")
    discovered.add_argument("--base-url", default="https://api.deepseek.com")
    discovered.add_argument("--api-key-file", help="Read API key from a local file without printing it")
    discovered.add_argument("--reasoning-effort", default="high")
    discovered.add_argument("--thinking", action="store_true")
    discovered.add_argument("--max-tokens-per-section", type=int, default=4500)
    discovered.add_argument("--context-chars", type=int, default=12000)
    discovered.add_argument("--sections", help="Optional comma-separated section numbers, for example 0,4,7,10")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    agent = ResearchCriticAgent(workspace=args.workspace)

    if args.command == "welcome":
        print(agent.welcome())
        return 0

    if args.command == "prompt":
        if args.kind == "assembled":
            print(assembled_system_prompt())
        else:
            print(strip_outer_code_fence(read_prompt(args.kind)))
        return 0

    if args.command == "route":
        print(route_user_text(args.text).value)
        return 0

    if args.command == "frame":
        if args.frame_command == "set":
            frame = agent.set_research_frame(
                domain=args.domain,
                core_scientific_question=args.question,
                scenario_characteristics=args.scenario,
                user_goal=args.goal,
                constraints_or_preferences=args.constraints,
            )
            print(json.dumps(frame.to_dict(), ensure_ascii=False, indent=2))
        elif args.frame_command == "show":
            print(json.dumps(agent.state_summary().get("research_frame"), ensure_ascii=False, indent=2))
        return 0

    if args.command == "analyze-request":
        paper_text = load_paper(args.paper, args.base_dir)
        payload = {"messages": agent.analysis_messages(paper_text)}
        _write_or_print_json(payload, args.out)
        return 0

    if args.command == "survey-request":
        payload = {"messages": agent.survey_messages()}
        _write_or_print_json(payload, args.out)
        return 0

    if args.command == "memory":
        if args.memory_command == "add-minimal":
            paper = PaperMemory(
                paper_id=agent.state.next_paper_id(),
                title=args.title,
                problem=args.problem,
                core_method=args.method,
                key_evidence=args.evidence,
                main_weaknesses=args.weaknesses,
            )
            agent.add_paper_memory(paper)
            print(json.dumps(paper.to_dict(), ensure_ascii=False, indent=2))
        elif args.memory_command == "list":
            print(json.dumps([paper.to_dict() for paper in agent.state.papers], ensure_ascii=False, indent=2))
        return 0

    if args.command == "save-markdown":
        content = Path(args.content_file).read_text(encoding="utf-8")
        path = save_markdown(content, args.filename, args.directory, overwrite=args.overwrite)
        print(path)
        return 0

    if args.command == "arxiv-search":
        papers = search_arxiv(args.query, max_results=args.max_results, timeout=args.timeout)
        if args.out_dir:
            out_dir = Path(args.out_dir)
            out_dir.mkdir(parents=True, exist_ok=True)
            for index, paper in enumerate(papers, start=1):
                safe_title = "".join(
                    char if char.isalnum() else "_" for char in paper.title.lower()
                ).strip("_")
                filename = f"{index:02d}_{safe_title[:80]}.md"
                (out_dir / filename).write_text(paper.to_markdown(), encoding="utf-8")
        print(json.dumps([asdict(paper) for paper in papers], ensure_ascii=False, indent=2))
        return 0

    if args.command == "discover":
        if args.list_venues:
            print(json.dumps(flatten_top_venues(args.venue_profiles), ensure_ascii=False, indent=2))
            return 0
        papers = discover_papers(
            args.query,
            out_dir=args.out_dir,
            since_year=args.since_year,
            max_results=args.max_results,
            sources=args.sources,
            venue_profiles=args.venue_profiles,
            download_pdfs=not args.no_download_pdfs,
            timeout=args.timeout,
        )
        print(json.dumps([paper.to_dict() for paper in papers], ensure_ascii=False, indent=2))
        return 0

    if args.command == "paper-digest":
        sections = parse_paper_file(args.paper)
        cards = build_evidence_cards(sections)
        digest_text = digest_markdown(sections, cards)
        if args.out:
            Path(args.out).write_text(digest_text, encoding="utf-8")
        else:
            print(digest_text)
        if args.json_out:
            payload = {
                "sections": [section.to_dict() for section in sections],
                "evidence_cards": [card.to_dict() for card in cards],
            }
            Path(args.json_out).write_text(
                json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        return 0

    if args.command == "deepseek-run":
        api_key = read_api_key_file(args.api_key_file) if args.api_key_file else get_deepseek_api_key()
        if not api_key:
            raise SystemExit("DEEPSEEK_API_KEY is not set.")
        payload = json.loads(Path(args.request_json).read_text(encoding="utf-8"))
        messages = payload.get("messages")
        if not isinstance(messages, list):
            raise SystemExit("request JSON must contain a messages list.")
        result = run_openai_compatible_chat(
            messages=messages,
            api_key=api_key,
            base_url=args.base_url,
            model=args.model,
            reasoning_effort=args.reasoning_effort,
            extra_body={"thinking": {"type": "enabled"}} if args.thinking else None,
            max_tokens=args.max_tokens,
        )
        if args.out:
            Path(args.out).write_text(result.content, encoding="utf-8")
        else:
            print(result.content)
        return 0

    if args.command == "deepseek-sectioned-analysis":
        api_key = read_api_key_file(args.api_key_file) if args.api_key_file else get_deepseek_api_key()
        if not api_key:
            raise SystemExit("DEEPSEEK_API_KEY is not set.")

        def log_section(section, text):
            print(f"[ok] {section.number} {section.heading} ({len(text)} chars)")

        path = generate_sectioned_analysis(
            agent=agent,
            paper_path=args.paper,
            base_dir=args.base_dir,
            api_key=api_key,
            base_url=args.base_url,
            model=args.model,
            out_path=args.out,
            reasoning_effort=args.reasoning_effort,
            thinking=args.thinking,
            max_tokens_per_section=args.max_tokens_per_section,
            context_chars=args.context_chars,
            sections=_parse_sections(args.sections),
            digest_path=args.digest,
            on_section=log_section,
        )
        print(path)
        return 0

    if args.command == "deepseek-analyze-discovered":
        api_key = read_api_key_file(args.api_key_file) if args.api_key_file else get_deepseek_api_key()
        if not api_key:
            raise SystemExit("DEEPSEEK_API_KEY is not set.")
        record, text_path, digest_path = load_discovery_record(args.discovery_dir, args.paper_index)
        metadata_text = json.dumps(
            {
                "title": record.get("title"),
                "authors": record.get("authors"),
                "year": record.get("year"),
                "venue": record.get("venue"),
                "source": record.get("source"),
                "url": record.get("url"),
                "pdf_url": record.get("pdf_url"),
            },
            ensure_ascii=False,
            indent=2,
        )

        def log_discovered_section(section, text):
            print(f"[ok] {section.number} {section.heading} ({len(text)} chars)")

        path = generate_sectioned_analysis(
            agent=agent,
            paper_path=text_path,
            base_dir="/",
            api_key=api_key,
            base_url=args.base_url,
            model=args.model,
            out_path=args.out,
            reasoning_effort=args.reasoning_effort,
            thinking=args.thinking,
            max_tokens_per_section=args.max_tokens_per_section,
            context_chars=args.context_chars,
            sections=_parse_sections(args.sections),
            digest_path=digest_path,
            paper_metadata=metadata_text,
            on_section=log_discovered_section,
        )
        print(path)
        return 0

    parser.error(f"unknown command: {args.command}")
    return 2


def _write_or_print_json(payload: dict, out: str | None) -> None:
    text = json.dumps(payload, ensure_ascii=False, indent=2)
    if out:
        Path(out).write_text(text + "\n", encoding="utf-8")
    else:
        print(text)


def _parse_sections(value: str | None) -> set[str] | None:
    if not value:
        return None
    return {item.strip() for item in value.split(",") if item.strip()}


if __name__ == "__main__":
    raise SystemExit(main())
