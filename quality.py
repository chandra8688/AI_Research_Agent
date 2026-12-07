import logging
import re
from dataclasses import dataclass, field
from typing import Set
from research import EvidenceItem

logger = logging.getLogger(__name__)

@dataclass
class ClaimAssessment:
    claim: str
    supported: bool
    confidence: float
    supporting_sources: list[str]
    conflicting_sources: list[str]
    reason: str

@dataclass
class ResearchQualityReport:
    assessments: list[ClaimAssessment]
    overall_grounding_score: float
    unsupported_claims: list[str]
    conflicts_detected: list[str]

# Maximum number of claims assessed per answer. Keeps grounding overhead bounded
# for long research responses without silently dropping high-signal claims.
_MAX_CLAIMS = 20

def _claim_priority(claim: str) -> int:
    """Higher is more important. Uses unique meaningful-token count as a proxy
    for information density so that substantive sentences are preferred over
    short fragments when the cap is applied."""
    tokens = get_meaningful_tokens(claim)
    return len(tokens)

_LATEX_COMMAND = re.compile(r'\\[a-zA-Z]+')
_TABLE_SEPARATOR = re.compile(r'^\|?[\s:|-]*-{3,}[\s:|-]*\|?$')
_LIST_MARKER = re.compile(r'^(?:[-*+]\s+|\d+[.)]\s+|>\s*)+')
_BOLD_ONLY = re.compile(r'^(\*\*|__)[^*_]+(\*\*|__)\s*[:.]?$')


def _content_tokens(text: str) -> tuple[list[str], list[str]]:
    """(words, numbers) that can carry a factual claim, with LaTeX commands and markup removed."""
    text = _LATEX_COMMAND.sub(' ', text)
    text = re.sub(r'[{}\\$^_=*|`]', ' ', text)
    tokens = get_meaningful_tokens(text)
    words = [t for t in tokens if re.search(r'[a-z]{3,}', t)]
    numbers = [t for t in tokens if t not in words and re.search(r'\d', t)]
    return words, numbers


def _is_claim_like(text: str, table_row: bool = False) -> bool:
    """False for bold-only headings, formula-only lines and short fragments.

    A sentence needs three content words, or a number plus a word ("the answer is 19.6 m").
    A table data row needs two content tokens ("| BYD | Unknown |").
    In the baseline eval (eval/baseline, REPORT.md) headings, table headers, formulas and
    fragments were a large share of the "claims" flagged as unsupported: they can never
    keyword-match the evidence, so they pulled correct answers down to "Partly matched".
    """
    stripped = _LIST_MARKER.sub('', text.strip())
    if _BOLD_ONLY.match(stripped):
        return False
    words, numbers = _content_tokens(stripped)
    if table_row:
        return len(words) + len(numbers) >= 2
    return len(words) >= 3 or (len(numbers) >= 1 and len(words) >= 1)


def extract_claims(answer: str) -> list[str]:
    """Lightweight deterministic extraction of claims.

    Sentences and table rows are candidates. Lines that cannot carry a checkable claim are
    skipped: table header rows, bold-only headings, formula-only lines and short fragments
    (see _is_claim_like).
    When the raw candidate list exceeds _MAX_CLAIMS the function selects the
    highest-signal claims (ranked by unique meaningful-token count) so that the
    most information-dense sentences are always retained.
    """
    claims = []

    # Extract table rows explicitly first (skip separator rows and header rows)
    lines = [line.strip() for line in answer.split('\n')]
    for i, line_clean in enumerate(lines):
        if line_clean.startswith('|') and line_clean.endswith('|') and not _TABLE_SEPARATOR.match(line_clean):
            next_line = next((l for l in lines[i + 1:] if l), "")
            if _TABLE_SEPARATOR.match(next_line):
                continue  # header row: column names, not a claim
            if _is_claim_like(line_clean, table_row=True):
                claims.append(line_clean)

    # Remove tables from answer to avoid double-processing
    text_without_tables = re.sub(r'\|.*\|', '', answer)

    # Split by common sentence terminators and newlines
    raw_sentences = re.split(r'(?<=[.!?\n])\s+', text_without_tables)

    ignore_prefixes = (
        "here is", "based on", "the available", "sources disagree",
        "i found", "in summary", "according to", "these results",
        "this could not be verified"
    )

    for sentence in raw_sentences:
        s = sentence.strip()
        if len(s) < 15:
            continue
        if s.startswith('#'):
            continue
        if s.endswith(':'):
            # A short line ending in ':' is a heading ("Key points:"); a long one is a real
            # sentence that introduces a formula or list ("momentum is defined as ...:").
            if len(_content_tokens(s)[0]) < 6:
                continue
            s = s[:-1].rstrip()

        lower_s = s.lower()
        if any(lower_s.startswith(p) for p in ignore_prefixes) and len(s) < 50:
            continue

        # Strip citation blocks e.g. [LOCAL: file] to obtain clean claim text
        s_clean = re.sub(r'\[.*?\]', '', s).strip()
        # Remove trailing punctuation
        s_clean = re.sub(r'[.!?]+$', '', s_clean).strip()
        if len(s_clean) > 15 and _is_claim_like(s_clean):
            claims.append(s_clean)

    # Apply cap: if there are more candidates than _MAX_CLAIMS, keep only the
    # highest-priority ones so that the grounding overhead stays bounded.
    # Deduplication happens implicitly because set-based token scoring favours
    # unique content over repeated fragments.
    if len(claims) > _MAX_CLAIMS:
        claims = sorted(claims, key=_claim_priority, reverse=True)[:_MAX_CLAIMS]

    return claims

def get_meaningful_tokens(text: str) -> Set[str]:
    text = re.sub(r'[^\w\s]', '', text.lower())
    tokens = text.split()
    stop_words = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "is", "are", "was", "were", "it", "this", "that", "by", "as", "from"}
    return {t for t in tokens if t not in stop_words and len(t) > 2}

def extract_numbers(text: str) -> Set[str]:
    return set(re.findall(r'\d+(?:\.\d+)?%?', text))

# "source citation(s)" is a feature being described, not a reference to the documents.
_SOURCE_WORDS = (r"(?:documents?|sources?(?![\s‐-‑-]*citations?)|excerpts?|material|evidence|notes|overview"
                 r"|files?|knowledge base|text)")
# Gap between the source words and the absence verb, within one sentence. A dot only ends
# the sentence when no letter or digit follows it, so "rag_overview.txt", "9.8" and "e.g"
# do not break the match. A "that/which/whether/according" clause or a quotation in the gap
# means the sentence reports a claim FROM the sources ("the documents explain that RAG does
# not ...", 'as the overview states, "does not provide ..."'), which must stay graded.
_GAP_NO_CLAUSE = r"(?:(?!\b(?:that|which|whether|according)\b|\")(?:[^.\n]|\.(?=\w))){0,%d}?"
_GAP = r"(?:[^.\n]|\.(?=\w)){0,%d}?"
_SOURCE_REF = (r"(?:the|your|these|this|those)\s+(?:supplied\s+|provided\s+|local\s+|physics\s+|available\s+"
               r"|retrieved\s+|given\s+|current\s+|two\s+|above\s+)*" + _SOURCE_WORDS)
_ABSENCE = re.compile(
    _SOURCE_WORDS + r"\b" + _GAP_NO_CLAUSE % 200 + r"\b(?:do(?:es)?\s+not|don't|doesn't|never|fails?\s+to)\s+(?:\w+ly\s+)?"
    r"(?:specify|contain|provide|mention|state|include|give|say|identify|offer|list|discuss|explain|cover|define"
    r"|answer|tell|address|name)"
    r"|\bcontains?\s+no\s+(?:statement|mention|information|value|figure|data)"
    r"|\b(?:cannot|can't|can\s+not|unable\s+to|not\s+able\s+to)\s+(?:be\s+)?"
    r"(?:supply|supplied|provide|provided|give|given|determine|determined|extract|extracted|find|found|answer|answered"
    r"|confirm|confirmed|verify|verified|say|tell|identify|identified|establish|established|state|stated)"
    + _GAP % 160 + r"\b(?:from|using|based\s+on|in|within|with)\s+" + _SOURCE_REF +
    r"|\bno\s+(?:information|mention|data|details?|record)\s+(?:about|on|regarding|of)\b" + _GAP % 160 +
    r"\b(?:in|within)\s+" + _SOURCE_REF +
    r"|\bnot\s+(?:present|available|found|mentioned|stated|provided|specified|given|included|covered)\s+(?:in|within)\s+"
    + _SOURCE_REF,
    re.I)
_OFFER = re.compile(r"^(?:if\s+you\s+(?:have|need|want|can|would)|let\s+me\s+know|feel\s+free)\b", re.I)
_SOURCE_ANYWHERE = re.compile(r"\b(?:the|your|these|this|those|local|provided|supplied|available|retrieved)\s+"
                              r"(?:\w+\s+){0,2}" + _SOURCE_WORDS + r"\b", re.I)
_ABSENCE_PHRASE = re.compile(
    r"\bno\s+(?:mention|information|details?|record|data|reference|indication|statement|explanation)\s+"
    r"(?:of|about|on|regarding|concerning|as\s+to)\b"
    r"|\bnothing\s+(?:about|on|regarding|concerning)\b"
    r"|\b(?:is|are|was|were)\s+not\s+(?:mentioned|stated|specified|covered|included|given|provided|present|available"
    r"|found|discussed|addressed|identified|named)\b", re.I)
# Reported claims ("the documents say that ... is not covered by warranty") stay graded.
_REPORTED = re.compile(r"\b(?:that|according\s+to)\b|\"", re.I)


def is_meta_statement(claim: str) -> bool:
    """True for statements about the sources rather than about the subject: "the documents do
    not specify X", "I cannot supply X from the supplied documents", "if you have another
    source, ...". Keyword matching cannot check these (they say something is ABSENT), so
    they are reported separately instead of being graded as unsupported claims."""
    text = _plain(claim).strip()
    if text.startswith('|'):
        return False  # table rows describe the subject; they are graded like any claim
    if _ABSENCE.search(text) or _OFFER.match(text):
        return True
    # Order-independent form: a reference to the sources anywhere in the sentence plus an
    # absence phrase ("Based on the files you provided, there is no mention of X"). The
    # absence phrases are nominal ("no mention of", "no information about") and rarely
    # appear in claims about the subject, unlike a bare "not".
    return bool(_SOURCE_ANYWHERE.search(text) and _ABSENCE_PHRASE.search(text)
                and not _REPORTED.search(text))


def split_meta_statements(claims: list[str]) -> tuple[list[str], list[str]]:
    """(claims to grade against the evidence, statements about the sources' coverage)."""
    graded, meta = [], []
    for c in claims:
        (meta if is_meta_statement(c) else graded).append(c)
    return graded, meta


_NEGATION_CUE = re.compile(r"\b(?:no|not|never|none|cannot|without|neither|nor)\b|n't\b")


def _plain(text: str) -> str:
    """Lower-case text without Markdown emphasis/code markers and with straight quotes,
    so "is **not**" reads as "is not"."""
    text = re.sub(r'[*_`]', '', text.lower())
    return text.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')


def detect_conflict(claim: str, evidence_text: str) -> bool:
    claim_lower = _plain(claim)
    evidence_lower = _plain(evidence_text)
    
    claim_nums = extract_numbers(claim_lower)
    ev_nums = extract_numbers(evidence_lower)
    
    if claim_nums and ev_nums and claim_nums.isdisjoint(ev_nums):
        # Only a contradiction if the evidence is about the same thing. Requiring half
        # of the claim's tokens to match (not just any two) stops unrelated snippets
        # that happen to contain other numbers from being flagged as conflicts.
        c_tok = get_meaningful_tokens(claim_lower)
        e_tok = get_meaningful_tokens(evidence_lower)
        shared = len(c_tok.intersection(e_tok))
        if shared >= 2 and shared / len(c_tok) >= 0.5:
            return True

    # Negation rule, checked one evidence sentence at a time: the negation and the
    # claim's key words must sit in the SAME sentence. Checking the whole chunk let an
    # unrelated "cannot" elsewhere in the chunk turn an exact quote into a "conflict".
    negations = ["does not", "is not", "cannot", "will not"]
    sentences = [s for s in _split_sentences(evidence_lower) if s]
    for neg in negations:
        if neg in claim_lower:
            if neg in evidence_lower:
                continue  # both negate: not a contradiction (unchanged from before)
            # Claim negates, evidence never does; conflict if one evidence sentence states it.
            c_tok = get_meaningful_tokens(claim_lower.replace(neg, ""))
            if c_tok and any(_share(c_tok, s) >= 0.4 for s in sentences):
                return True
        else:
            # Evidence negates; conflict if the negating sentence is about the claim.
            # A claim that is itself negative ("experiences no acceleration") agrees with a
            # negated sentence ("does not accelerate") rather than contradicting it.
            if _NEGATION_CUE.search(claim_lower):
                continue
            c_tok = get_meaningful_tokens(claim_lower)
            if c_tok and any(neg in s and _share(c_tok, s.replace(neg, "")) >= 0.4 for s in sentences):
                return True

    return False


def _split_sentences(text: str) -> list[str]:
    """Sentences and list items: split on . ! ? followed by space, and on line breaks."""
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+|\n+', text)]


def _share(claim_tokens: Set[str], sentence: str) -> float:
    """Fraction of the claim's meaningful tokens that appear in the sentence."""
    return len(claim_tokens & get_meaningful_tokens(sentence)) / len(claim_tokens)

def assess_claims(claims: list[str], evidence: list[EvidenceItem]) -> ResearchQualityReport:
    assessments = []
    all_conflicts = []
    
    if not evidence:
        for claim in claims:
            assessments.append(ClaimAssessment(
                claim=claim, supported=False, confidence=0.0,
                supporting_sources=[], conflicting_sources=[], reason="No evidence provided."
            ))
        return ResearchQualityReport(
            assessments=assessments,
            overall_grounding_score=0.0 if claims else 1.0,
            unsupported_claims=claims,
            conflicts_detected=[]
        )

    for claim in claims:
        claim_tokens = get_meaningful_tokens(claim)
        best_overlap = 0.0  # best overlap among supporting chunks (decides support)
        max_overlap = 0.0   # best overlap with any chunk (reported as confidence)
        supporting = []
        conflicting = []

        for item in evidence:
            ev_tokens = get_meaningful_tokens(item.content)
            if not claim_tokens:
                overlap = 0.0
            else:
                intersection = claim_tokens.intersection(ev_tokens)
                overlap = len(intersection) / len(claim_tokens)
            max_overlap = max(max_overlap, overlap)

            if detect_conflict(claim, item.content):
                conflicting.append(item.source)
                all_conflicts.append(f"Conflict found regarding: '{claim}' in {item.source}")
            elif overlap >= 0.35: # Generous threshold for token overlap
                supporting.append(item.source)
                if overlap > best_overlap:
                    best_overlap = overlap

        if conflicting:
            supported = len(supporting) > 0
            reason = "Conflicting evidence detected." if not supported else "Partial support but has conflicts."
            assessments.append(ClaimAssessment(
                claim=claim, supported=supported, confidence=max_overlap,
                supporting_sources=supporting, conflicting_sources=conflicting, reason=reason
            ))
        else:
            supported = best_overlap >= 0.35
            reason = "Supported by evidence." if supported else "Insufficient overlap with evidence."
            assessments.append(ClaimAssessment(
                claim=claim, supported=supported, confidence=max_overlap,
                supporting_sources=supporting, conflicting_sources=[], reason=reason
            ))
            
    unsupported = [a.claim for a in assessments if not a.supported]
    score = (len(claims) - len(unsupported)) / len(claims) if claims else 1.0
    
    # Check global evidence conflicts
    # Example: one evidence says 80%, another says 65% for the same topic.
    # To keep it lightweight, we can just look for contradictory claims we already mapped
    # But for AI-220, explicit detection is enough.
    
    return ResearchQualityReport(
        assessments=assessments,
        overall_grounding_score=score,
        unsupported_claims=unsupported,
        conflicts_detected=list(set(all_conflicts))
    )

def validate_citations(answer: str, evidence: list[EvidenceItem]) -> list[str]:
    citations = re.findall(r'\[(?:LOCAL|WEB):\s*(.*?)\]', answer)
    valid_sources = {item.source for item in evidence}
    invalid = []
    
    if evidence and not citations:
        invalid.append("No source citations were provided.")
        return invalid

    for cit in citations:
        cit_clean = cit.strip()
        if not any(cit_clean in v or v in cit_clean for v in valid_sources):
            invalid.append(cit_clean)
            
    return invalid

def _chunk_text_with_separators(text: str, max_length: int = 1500) -> list[tuple[str, str]]:
    """Split text into chunks of at most max_length characters.

    Returns (separator, chunk) pairs where `separator` is the exact text that preceded
    the chunk in the original ("" for the first chunk). Joining separator + chunk for
    every pair reproduces the original layout, so a table or list that is split across
    chunks is NOT broken apart by extra blank lines when the answer is reassembled.

    Splitting is hierarchical: paragraphs (blank lines), then single lines inside
    oversized paragraphs, then a hard character split inside oversized lines.
    """
    PARA, LINE = "\n\n", "\n"
    chunks: list[list[str]] = []  # each entry: [separator, chunk]

    def _add(piece: str, delimiter: str):
        if not piece:
            return
        if not chunks:
            chunks.append(["", piece])
        elif len(chunks[-1][1]) + len(delimiter) + len(piece) <= max_length:
            chunks[-1][1] += delimiter + piece
        else:
            chunks.append([delimiter, piece])

    for paragraph in text.split(PARA):
        if len(paragraph) <= max_length:
            _add(paragraph, PARA)
            continue
        first_line = True
        for line in paragraph.split(LINE):
            line_delim = PARA if first_line else LINE
            first_line = False
            if len(line) <= max_length:
                _add(line, line_delim)
                continue
            for i in range(0, len(line), max_length):
                _add(line[i:i + max_length], line_delim if i == 0 else "")

    return [(sep, chunk) for sep, chunk in chunks]


def _chunk_text(text: str, max_length: int = 1500) -> list[str]:
    """Split text into chunks strictly under max_length, gracefully handling newlines."""
    return [chunk for _, chunk in _chunk_text_with_separators(text, max_length)]

def _is_claim_relevant(claim: str, chunk: str) -> bool:
    c_tokens = get_meaningful_tokens(claim)
    ch_tokens = get_meaningful_tokens(chunk)
    if not c_tokens:
        return False
    # Use a generous threshold so we don't miss claims
    overlap = len(c_tokens.intersection(ch_tokens)) / len(c_tokens)
    return overlap >= 0.3

def apply_grounding_gate(answer: str, report: ResearchQualityReport, evidence: list[EvidenceItem] = None,
                         stats: dict | None = None) -> str:
    """Rewrites only the chunks that contain flagged claims.

    If `stats` is given it is filled with counts for the verification summary:
    sections_total, sections_flagged (needed a rewrite) and sections_rewritten
    (the rewrite actually succeeded).
    """
    from config import settings
    if stats is not None:
        stats.update({"sections_total": 0, "sections_flagged": 0, "sections_rewritten": 0})
    if report.overall_grounding_score >= settings.grounding_threshold and not report.unsupported_claims and not report.conflicts_detected:
        return answer
        
    from providers import get_provider
    provider_name = settings.llm_primary_provider or settings.llm_provider
    provider = get_provider(provider_name)
    
    chunks = _chunk_text_with_separators(answer, max_length=1500)
    if stats is not None:
        stats["sections_total"] = len(chunks)
    rewritten_chunks = []  # (separator, text) pairs
    from providers.errors import RetryableProviderError
    from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=2, min=3, max=35),
        retry=retry_if_exception_type(RetryableProviderError)
    )
    def _generate_with_retry(prompt: str) -> str:
        return provider.generate(prompt)

    for separator, chunk in chunks:
        # Find relevant unsupported claims and conflicts for this chunk
        chunk_unsupported = [c for c in report.unsupported_claims if _is_claim_relevant(c, chunk)]
        chunk_conflicts = [c for c in report.conflicts_detected if _is_claim_relevant(c, chunk)]
        
        # If no issues found in this chunk, skip rewriting
        if not chunk_unsupported and not chunk_conflicts:
            rewritten_chunks.append((separator, chunk))
            continue
        if stats is not None:
            stats["sections_flagged"] += 1

        if len(chunk_unsupported) > 3:
            unsupported_str = "\n".join(f"- {c}" for c in chunk_unsupported[:3])
            unsupported_str += f"\n- ... and {len(chunk_unsupported) - 3} more unsupported claims."
        else:
            unsupported_str = "\n".join(f"- {c}" for c in chunk_unsupported)
            
        conflict_str = "\n".join(f"- {c}" for c in chunk_conflicts)
        
        catalog_str = "None"
        if evidence:
            catalog_str = "\n".join(f"- [{item.source_type.upper()}: {item.source}]" for item in evidence)

        prompt = (
            "You are a strict grounding and fact-checking editor. "
            "Your task is to rewrite the provided 'Draft Answer Section' to fix grounding errors based on the provided 'Quality Report'.\n\n"
            "RULES:\n"
            "1. Remove or heavily qualify any unsupported claims.\n"
            "2. For negative claims (e.g., 'X did not do Y') that are unsupported, DO NOT state them as facts. Gracefully omit them rather than repeatedly stating that evidence is missing.\n"
            "3. For conflicting claims, explicitly flag the conflict (e.g., 'Sources disagree on X...'). Do not state a disputed claim as an established fact.\n"
            "4. If a markdown table contains unsupported rows or cells, remove or revise them.\n"
            "5. Preserve citations (e.g., [WEB: url] or [LOCAL: file]) for supported claims.\n"
            "6. Preserve original markdown headings, formatting, and structure as much as possible.\n"
            "7. Output ONLY the rewritten section, do not add introductory text like 'Here is the rewritten section'.\n\n"
            f"AVAILABLE SOURCE CATALOG:\n{catalog_str}\n\n"
            f"QUALITY REPORT:\n"
            f"Unsupported Claims:\n{unsupported_str or 'None'}\n\n"
            f"Conflicts Detected:\n{conflict_str or 'None'}\n\n"
            f"DRAFT ANSWER SECTION:\n{chunk}\n\n"
            "REWRITTEN SECTION:"
        )
        
        try:
            # NOTE: no unconditional sleep here — the tenacity @retry decorator
            # on _generate_with_retry already applies exponential back-off
            # (min=3s, max=35s) whenever a RetryableProviderError is raised.
            rewritten = _generate_with_retry(prompt)
            if rewritten and isinstance(rewritten, str) and rewritten.strip():
                rewritten_chunks.append((separator, rewritten.strip()))
                if stats is not None:
                    stats["sections_rewritten"] += 1
            else:
                rewritten_chunks.append((separator, chunk))
        except Exception as e:
            logger.warning(f"Grounding gate LLM call failed for chunk: {e}")
            rewritten_chunks.append((separator, chunk))

    return "".join(sep + text for sep, text in rewritten_chunks)
