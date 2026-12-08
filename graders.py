HEADINGS = ("## Summary", "## Action Items", "## Next Steps")


def sections(summary):
    found, current = {}, None
    for line in summary.splitlines():
        if line.strip() in HEADINGS:
            current = line.strip()
            found[current] = []
        elif current:
            found[current].append(line)
    return {heading: "\n".join(lines).strip() for heading, lines in found.items()}


def three_headings(summary):
    return list(sections(summary)) == list(HEADINGS)


def sections_filled(summary):
    return all(sections(summary).get(heading) for heading in HEADINGS)


def under_120_words(summary):
    return len(summary.split()) < 120


CODE_GRADERS = {
    "three_headings": three_headings,
    "sections_filled": sections_filled,
    "under_120_words": under_120_words,
}
