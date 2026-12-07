"""Regression tests for bugs found during the v1.1 audit.

Each test pins a specific failure that previously crashed or misbehaved.
All tests run offline (providers and tools are mocked).
"""
import os
import unittest
from unittest.mock import patch, MagicMock

from config import settings
settings.gemini_api_key = "test_key"

from graph import execute_agent_graph
from planning import ResearchPlan, create_research_plan, is_simple_query
from providers import AgentResponse, ToolCall
from providers.errors import RetryableProviderError
from research import EvidenceItem

LOCAL_RESULT = "[Evidence 1]\nSource: rag_overview.txt (Chunk 0)\nDistance: 0.1\nText: RAG retrieves documents."
WEB_RESULT = "[Result 1]\nTitle: RAG News\nURL: https://example.com/rag\nSnippet: RAG is evolving quickly."


def _multi_source_plan(query):
    return ResearchPlan(
        original_query=query, intent="comparative_research",
        requires_web=True, requires_local_knowledge=True,
        requires_calculation=False, requires_multi_source_research=True,
    )


def _tool_call(name, query, call_id=None):
    return ToolCall(name=name, args={"query": query}, id=call_id)


@patch("providers.get_provider")
@patch("graph.extract_claims", return_value=[])
@patch("graph.evaluate_evidence")
class TestGraphRegressions(unittest.TestCase):

    @patch("graph.create_research_plan", side_effect=_multi_source_plan)
    @patch("graph.TOOL_REGISTRY")
    def test_multi_source_partial_evidence_does_not_crash(self, mock_registry, _plan, mock_eval, _extract, mock_get_provider):
        """Previously collect_evidence referenced an undefined `res_mod` (NameError)
        whenever multi-source research had only collected one channel."""
        provider = MagicMock()
        mock_get_provider.return_value = provider
        mock_eval.return_value = MagicMock(sufficient=True, reason="ok")
        provider.generate_agent_step.side_effect = [
            AgentResponse(text=None, function_calls=[_tool_call("search_local_knowledge", "rag")], model_message={"role": "model"}),
            AgentResponse(text=None, function_calls=[_tool_call("search_web", "rag")], model_message={"role": "model"}),
            AgentResponse(text="Final [LOCAL: rag_overview.txt]", function_calls=[], model_message={"role": "model"}),
        ]
        tools = {"search_local_knowledge": MagicMock(return_value=LOCAL_RESULT),
                 "search_web": MagicMock(return_value=WEB_RESULT)}
        mock_registry.get.side_effect = tools.get

        answer, state = execute_agent_graph("Compare my local documents with the latest web news on RAG")

        self.assertIn("Final", answer)
        self.assertEqual({e.source_type for e in state.multi_source_evidence}, {"local", "web"})
        # Reflection only runs once both channels are present.
        self.assertEqual(mock_eval.call_count, 1)

    @patch("graph.TOOL_REGISTRY")
    def test_parallel_tool_calls_all_executed_and_answered(self, mock_registry, mock_eval, _extract, mock_get_provider):
        """Previously only function_calls[0] ran, but the model turn contained every call,
        so providers rejected the next request (call/response count mismatch)."""
        provider = MagicMock()
        mock_get_provider.return_value = provider
        mock_eval.return_value = MagicMock(sufficient=True, reason="ok")
        provider.generate_agent_step.side_effect = [
            AgentResponse(text=None, function_calls=[
                _tool_call("search_local_knowledge", "rag", "call_a"),
                _tool_call("search_web", "rag", "call_b"),
            ], model_message={"role": "model"}),
            AgentResponse(text="Done [WEB: RAG News (https://example.com/rag)]", function_calls=[], model_message={"role": "model"}),
        ]
        tools = {"search_local_knowledge": MagicMock(return_value=LOCAL_RESULT),
                 "search_web": MagicMock(return_value=WEB_RESULT)}
        mock_registry.get.side_effect = tools.get

        _, state = execute_agent_graph("Explain RAG")

        self.assertEqual([c["name"] for c in state.tool_calls], ["search_local_knowledge", "search_web"])
        responses = [m for m in state.contents if "function_responses" in m]
        self.assertEqual(len(responses), 1)
        parts = responses[0]["function_responses"]
        self.assertEqual([p["id"] for p in parts], ["call_a", "call_b"])

    @patch("planning.is_simple_query", return_value=True)
    def test_fast_path_provider_error_is_raised_cleanly(self, _simple, mock_eval, _extract, mock_get_provider):
        """Previously the fast path always continued to quality_check, which crashed
        with a KeyError instead of surfacing the provider error (e.g. a 429)."""
        provider = MagicMock()
        mock_get_provider.return_value = provider
        provider.generate.side_effect = RetryableProviderError("429 RESOURCE_EXHAUSTED")

        with self.assertRaises(RetryableProviderError):
            execute_agent_graph("What is the capital of France?")

    @patch("planning.is_simple_query", return_value=True)
    def test_fast_path_includes_conversation_history(self, _simple, mock_eval, _extract, mock_get_provider):
        from memory import create_session
        provider = MagicMock()
        mock_get_provider.return_value = provider
        provider.generate.side_effect = ["Ada Lovelace wrote the first program.", "She was born in 1815."]

        session = create_session()
        execute_agent_graph("Who is Ada Lovelace?", session=session)
        execute_agent_graph("When was she born?", session=session)

        second_prompt = provider.generate.call_args_list[1][0][0]
        self.assertIn("Ada Lovelace wrote the first program.", second_prompt)
        self.assertIn("When was she born?", second_prompt)

    @patch("graph.TOOL_REGISTRY")
    def test_iteration_limit_with_evidence_synthesises_instead_of_failing(self, mock_registry, mock_eval, _extract, mock_get_provider):
        """Hitting max_iterations after evidence was gathered used to return HTTP 500
        and throw the research away. It now synthesises from the collected evidence."""
        provider = MagicMock()
        mock_get_provider.return_value = provider
        mock_eval.return_value = MagicMock(sufficient=True, reason="ok")
        provider.generate_agent_step.return_value = AgentResponse(
            text=None, function_calls=[_tool_call("search_web", "rag")], model_message={"role": "model"})
        provider.generate.return_value = "Synthesised [WEB: RAG News (https://example.com/rag)]"
        mock_registry.get.return_value = MagicMock(return_value=WEB_RESULT)

        answer, state = execute_agent_graph("Explain RAG", max_iterations=2)

        self.assertIn("Synthesised", answer)
        self.assertIn("iteration_limit_reached", [t.event_type for t in state.trace])

    @patch("graph.TOOL_REGISTRY")
    def test_reflection_failure_does_not_fail_request(self, mock_registry, mock_eval, _extract, mock_get_provider):
        provider = MagicMock()
        mock_get_provider.return_value = provider
        mock_eval.side_effect = RuntimeError("judge returned invalid JSON")
        provider.generate_agent_step.side_effect = [
            AgentResponse(text=None, function_calls=[_tool_call("search_web", "rag")], model_message={"role": "model"}),
            AgentResponse(text="Answer [WEB: RAG News (https://example.com/rag)]", function_calls=[], model_message={"role": "model"}),
        ]
        mock_registry.get.return_value = MagicMock(return_value=WEB_RESULT)

        answer, state = execute_agent_graph("Explain RAG")

        self.assertIn("Answer", answer)
        self.assertIn("reflection_error", [t.event_type for t in state.trace])

    def test_long_research_loop_does_not_hit_langgraph_recursion_limit(self, mock_eval, _extract, mock_get_provider):
        """Older LangGraph releases default to a 25-step recursion limit, which is lower
        than what our iteration limits allow. The graph now sets an explicit limit so
        our own guardrails, not the library default, decide when to stop."""
        provider = MagicMock()
        mock_get_provider.return_value = provider
        mock_eval.return_value = MagicMock(sufficient=False, reason="more")
        provider.generate_agent_step.return_value = AgentResponse(
            text=None, function_calls=[ToolCall(name="calculate_product", args={"a": 2, "b": 3})],
            model_message={"role": "model"})

        with self.assertRaises(RuntimeError) as ctx:
            execute_agent_graph("Calculate 2 * 3", max_iterations=12)
        self.assertIn("did not produce a final answer", str(ctx.exception))

    @patch("graph.TOOL_REGISTRY")
    @patch("quality.apply_grounding_gate", side_effect=lambda text, *a, **k: text)
    def test_no_debug_file_written(self, _gate, mock_registry, mock_eval, mock_extract, mock_get_provider):
        mock_extract.return_value = ["An unsupported claim about something else entirely"]
        provider = MagicMock()
        mock_get_provider.return_value = provider
        mock_eval.return_value = MagicMock(sufficient=True, reason="ok")
        provider.generate_agent_step.side_effect = [
            AgentResponse(text=None, function_calls=[_tool_call("search_web", "rag")], model_message={"role": "model"}),
            AgentResponse(text="Draft [WEB: RAG News (https://example.com/rag)]", function_calls=[], model_message={"role": "model"}),
            AgentResponse(text="Revised [WEB: RAG News (https://example.com/rag)]", function_calls=[], model_message={"role": "model"}),
        ]
        mock_registry.get.return_value = MagicMock(return_value=WEB_RESULT)
        if os.path.exists("debug_answers.txt"):
            os.remove("debug_answers.txt")

        execute_agent_graph("Explain RAG")

        self.assertFalse(os.path.exists("debug_answers.txt"))


@patch("providers.get_provider")
@patch("graph.evaluate_evidence")
@patch("graph.TOOL_REGISTRY")
class TestForcedResearch(unittest.TestCase):
    """With FORCE_RESEARCH on, factual answers must be backed by retrieved evidence."""

    def setUp(self):
        self._orig = settings.force_research
        settings.force_research = True

    def tearDown(self):
        settings.force_research = self._orig

    def test_general_question_retrieves_evidence_before_answering(self, mock_registry, _eval, mock_get_provider):
        provider = MagicMock()
        mock_get_provider.return_value = provider
        search = MagicMock(return_value=WEB_RESULT)
        mock_registry.get.side_effect = {"search_web": search}.get
        provider.generate_agent_step.return_value = AgentResponse(
            text="RAG is evolving quickly. [WEB: RAG News (https://example.com/rag)]",
            function_calls=[], model_message={"role": "model"})

        answer, state = execute_agent_graph("Explain retrieval augmented generation")

        search.assert_called_once()
        self.assertEqual(provider.generate_agent_step.call_count, 1)  # no wasted draft
        self.assertEqual(len(state.multi_source_evidence), 1)
        self.assertIsNotNone(state.research_quality)  # answer was grounded
        self.assertNotIn("grounding_skipped", [t.event_type for t in state.trace])
        first_prompt = provider.generate_agent_step.call_args_list[0][0][0]
        self.assertIn("Evidence was retrieved automatically", first_prompt[-1]["content"])

    @patch("graph.create_research_plan")
    def test_answer_without_tools_is_rejected_once(self, mock_plan, mock_registry, _eval, mock_get_provider):
        """For web/local intents the model is expected to search; if it answers from memory
        instead, the graph retrieves evidence and asks again (only once)."""
        mock_plan.side_effect = lambda q: ResearchPlan(
            original_query=q, intent="web_research", requires_web=True,
            requires_local_knowledge=False, requires_calculation=False,
            requires_multi_source_research=False)
        provider = MagicMock()
        mock_get_provider.return_value = provider
        search = MagicMock(return_value=WEB_RESULT)
        mock_registry.get.side_effect = {"search_web": search}.get
        provider.generate_agent_step.side_effect = [
            AgentResponse(text="From memory.", function_calls=[], model_message={"role": "model"}),
            AgentResponse(text="Grounded. [WEB: RAG News (https://example.com/rag)]", function_calls=[], model_message={"role": "model"}),
        ]

        answer, state = execute_agent_graph("What is the latest news on RAG?")

        self.assertIn("Grounded", answer)
        search.assert_called_once()
        self.assertIn("answer_without_evidence_rejected", [t.event_type for t in state.trace])

    def test_calculations_are_not_forced_to_search(self, mock_registry, _eval, mock_get_provider):
        provider = MagicMock()
        mock_get_provider.return_value = provider
        calc = MagicMock(return_value=714)
        search = MagicMock(return_value=WEB_RESULT)
        mock_registry.get.side_effect = {"calculate_product": calc, "search_web": search}.get
        provider.generate_agent_step.side_effect = [
            AgentResponse(text=None, function_calls=[ToolCall(name="calculate_product", args={"a": 42, "b": 17})],
                          model_message={"role": "model"}),
            AgentResponse(text="42 multiplied by 17 is 714.", function_calls=[], model_message={"role": "model"}),
        ]

        answer, _ = execute_agent_graph("Calculate 42 multiplied by 17")

        self.assertIn("714", answer)
        search.assert_not_called()

    def test_empty_search_falls_back_to_unverified_answer(self, mock_registry, _eval, mock_get_provider):
        provider = MagicMock()
        mock_get_provider.return_value = provider
        mock_registry.get.side_effect = {"search_web": MagicMock(return_value="No results found for the given query.")}.get
        provider.generate_agent_step.return_value = AgentResponse(
            text="A careful general answer.", function_calls=[], model_message={"role": "model"})

        answer, state = execute_agent_graph("Explain an obscure topic")

        self.assertEqual(answer, "A careful general answer.")
        events = [t.event_type for t in state.trace]
        self.assertIn("forced_research_empty", events)
        self.assertIn("grounding_skipped", events)
        self.assertEqual(provider.generate_agent_step.call_count, 1)

    @patch("planning.is_simple_query", return_value=True)
    def test_greetings_never_search(self, _simple, mock_registry, _eval, mock_get_provider):
        provider = MagicMock()
        mock_get_provider.return_value = provider
        provider.generate.return_value = "Hello!"
        search = MagicMock()
        mock_registry.get.side_effect = {"search_web": search}.get

        execute_agent_graph("Hii !")

        search.assert_not_called()


SUPPORTED = "RAG is evolving quickly according to recent reports [WEB: RAG News (https://example.com/rag)]."
INVENTED = "RAG was invented by NASA engineers in 1998 for satellites [WEB: RAG News (https://example.com/rag)]."


@patch("providers.get_provider")
@patch("graph.evaluate_evidence")
@patch("graph.TOOL_REGISTRY")
class TestVerificationSummary(unittest.TestCase):
    """The verification summary the UI shows must reflect what the checks found."""

    def _run(self, mock_registry, mock_eval, mock_get_provider, drafts, rewrite=None, prompt="Explain RAG"):
        provider = MagicMock()
        mock_get_provider.return_value = provider
        mock_eval.return_value = MagicMock(sufficient=True, reason="ok")
        mock_registry.get.return_value = MagicMock(return_value=WEB_RESULT)
        provider.generate_agent_step.side_effect = [
            AgentResponse(text=None, function_calls=[_tool_call("search_web", "rag")], model_message={"role": "model"}),
            *[AgentResponse(text=d, function_calls=[], model_message={"role": "model"}) for d in drafts],
        ]
        if rewrite is not None:
            provider.generate.return_value = rewrite
        return execute_agent_graph(prompt)

    def test_fully_supported_answer_is_verified(self, mock_registry, mock_eval, mock_get_provider):
        _, state = self._run(mock_registry, mock_eval, mock_get_provider, [SUPPORTED])
        v = state.verification
        self.assertEqual(v["status"], "verified")
        self.assertEqual(v["claims_checked"], 1)
        self.assertEqual(v["claims_supported"], 1)
        self.assertEqual(v["claims_flagged"], 0)
        self.assertEqual(v["citations_found"], 1)
        self.assertEqual(v["invalid_citations"], 0)
        self.assertFalse(v["revision_requested"])
        self.assertEqual(v["sections_rewritten"], 0)
        self.assertIsNone(v["score_after_rewrite"])

    @patch.object(settings, "grounding_rewrite_enabled", True)
    def test_rewritten_answer_is_rechecked(self, mock_registry, mock_eval, mock_get_provider):
        """Previously the score shown described the draft BEFORE the rewrite and the
        rewritten text was never re-checked. (Rewrite mode, switched on explicitly.)"""
        draft = SUPPORTED + "\n\n" + INVENTED
        answer, state = self._run(mock_registry, mock_eval, mock_get_provider, [draft, draft], rewrite=SUPPORTED)
        v = state.verification
        self.assertEqual(answer, SUPPORTED)
        self.assertEqual(v["status"], "rewritten")
        self.assertTrue(v["revision_requested"])
        self.assertEqual(v["claims_checked"], 2)
        self.assertEqual(v["claims_flagged"], 1)
        self.assertEqual(v["sections_rewritten"], 1)
        self.assertAlmostEqual(v["score_first_draft"], 0.5)
        self.assertAlmostEqual(v["score_before_rewrite"], 0.5)
        self.assertAlmostEqual(v["score_after_rewrite"], 1.0)
        self.assertIn("grounding_recheck", [t.event_type for t in state.trace])

    def test_flag_only_is_the_default(self, mock_registry, mock_eval, mock_get_provider):
        from config import Settings
        self.assertFalse(Settings().grounding_rewrite_enabled)

    def test_flag_only_keeps_the_answer_and_reports_findings(self, mock_registry, mock_eval, mock_get_provider):
        """Flag-only mode: unsupported claims are reported, the answer is NOT rewritten,
        and no rewrite LLM call is made."""
        draft = SUPPORTED + "\n\n" + INVENTED
        with patch.object(settings, "grounding_rewrite_enabled", False):
            answer, state = self._run(mock_registry, mock_eval, mock_get_provider, [draft, draft],
                                      rewrite="SHOULD NOT APPEAR")
        v = state.verification
        self.assertEqual(answer, draft)
        self.assertNotIn("SHOULD NOT APPEAR", answer)
        mock_get_provider.return_value.generate.assert_not_called()
        self.assertEqual(v["status"], "flagged")
        self.assertEqual(v["reason"], "flag_only")
        self.assertEqual(v["claims_checked"], 2)
        self.assertEqual(v["claims_supported"], 1)
        self.assertEqual(v["claims_flagged"], 1)
        self.assertEqual(v["sections_rewritten"], 0)
        self.assertIsNone(v["score_after_rewrite"])
        events = [t.event_type for t in state.trace]
        self.assertIn("grounding_rewrite_skipped", events)
        self.assertNotIn("grounding_gate_triggered", events)

    def test_honest_not_in_documents_answer_is_not_covered(self, mock_registry, mock_eval, mock_get_provider):
        """Baseline A06/B18-B20: correct declines were shown as "Partly verified, 0 supported"."""
        decline = ("The documents you have shared do not specify who invented RAG or the year it was introduced "
                   "[WEB: RAG News (https://example.com/rag)].")
        answer, state = self._run(mock_registry, mock_eval, mock_get_provider, [decline])
        v = state.verification
        self.assertEqual(answer, decline)
        self.assertEqual(v["status"], "not_covered")
        self.assertEqual(v["coverage_notes"], 1)
        self.assertEqual(v["claims_checked"], 0)
        self.assertFalse(v["revision_requested"])  # nothing to revise: no extra LLM call

    def test_partial_decline_keeps_its_status_and_counts_the_note(self, mock_registry, mock_eval, mock_get_provider):
        mixed = SUPPORTED + "\n\nThe sources do not mention who funded this research."
        _, state = self._run(mock_registry, mock_eval, mock_get_provider, [mixed])
        v = state.verification
        self.assertEqual(v["status"], "verified")
        self.assertEqual(v["claims_checked"], 1)
        self.assertEqual(v["coverage_notes"], 1)
        self.assertEqual(v["unmatched_claims"], [])

    def test_flag_only_lists_the_unmatched_claims(self, mock_registry, mock_eval, mock_get_provider):
        draft = SUPPORTED + "\n\n" + INVENTED
        with patch.object(settings, "grounding_rewrite_enabled", False):
            _, state = self._run(mock_registry, mock_eval, mock_get_provider, [draft, draft])
        unmatched = state.verification["unmatched_claims"]
        self.assertEqual(len(unmatched), 1)
        self.assertIn("NASA engineers in 1998", unmatched[0])

    def test_answer_with_nothing_checkable_is_not_reported_as_matched(self, mock_registry, mock_eval, mock_get_provider):
        """Baseline B02 (after the claim filter): only a formula is left to check. Zero claims
        must not read as "all supported"."""
        formula_only = "\\[\n\\mathbf{p}=m\\,\\mathbf{v}\n\\]\n\n[WEB: RAG News (https://example.com/rag)]"
        answer, state = self._run(mock_registry, mock_eval, mock_get_provider, [formula_only])
        v = state.verification
        self.assertEqual(answer, formula_only)
        self.assertEqual(v["status"], "unverified")
        self.assertEqual(v["reason"], "no_claims")
        self.assertEqual(v["claims_checked"], 0)
        self.assertEqual(v["citations_found"], 1)

    def test_invalid_citation_without_rewrite_is_flagged(self, mock_registry, mock_eval, mock_get_provider):
        bad = "RAG is evolving quickly according to recent reports [WEB: Fake Source (https://fake.example)]."
        _, state = self._run(mock_registry, mock_eval, mock_get_provider, [bad, bad])
        v = state.verification
        self.assertEqual(v["status"], "flagged")
        self.assertEqual(v["invalid_citations"], 1)
        self.assertEqual(v["claims_flagged"], 0)
        self.assertEqual(v["sections_rewritten"], 0)

    @patch("planning.is_simple_query", return_value=True)
    def test_fast_path_is_unverified(self, _simple, mock_registry, mock_eval, mock_get_provider):
        provider = MagicMock()
        mock_get_provider.return_value = provider
        provider.generate.return_value = "Hello!"
        _, state = execute_agent_graph("Hii !")
        self.assertEqual(state.verification["status"], "unverified")
        self.assertEqual(state.verification["reason"], "simple_question")


class TestGroundingGateStats(unittest.TestCase):

    @patch("providers.get_provider")
    def test_gate_reports_flagged_and_rewritten_sections(self, mock_get_provider):
        from quality import apply_grounding_gate, ResearchQualityReport
        mock_get_provider.return_value.generate.return_value = "Rewritten section."
        answer = "Clean paragraph about bananas and fruit.\n\nThe moon is made of green cheese entirely."
        report = ResearchQualityReport(assessments=[], overall_grounding_score=0.5,
                                       unsupported_claims=["The moon is made of green cheese entirely"],
                                       conflicts_detected=[])
        stats = {}
        # max_length forces one chunk per paragraph
        with patch("quality._chunk_text_with_separators",
                   return_value=[("", "Clean paragraph about bananas and fruit."),
                                 ("\n\n", "The moon is made of green cheese entirely.")]):
            result = apply_grounding_gate(answer, report, stats=stats)
        self.assertEqual(stats, {"sections_total": 2, "sections_flagged": 1, "sections_rewritten": 1})
        self.assertEqual(result, "Clean paragraph about bananas and fruit.\n\nRewritten section.")

    def test_gate_skipped_reports_zero(self):
        from quality import apply_grounding_gate, ResearchQualityReport
        report = ResearchQualityReport(assessments=[], overall_grounding_score=1.0,
                                       unsupported_claims=[], conflicts_detected=[])
        stats = {}
        self.assertEqual(apply_grounding_gate("Fine.", report, stats=stats), "Fine.")
        self.assertEqual(stats["sections_rewritten"], 0)


class TestCitationNormalisation(unittest.TestCase):

    def test_fullwidth_citation_brackets_are_normalised(self):
        """gpt-oss models answer with 【WEB: ...】, which the validator and UI ignored."""
        from graph import normalize_citation_brackets
        text = "Born in 1815【WEB: Ada Lovelace - Wikipedia (https://en.wikipedia.org/wiki/Ada_Lovelace)】."
        self.assertEqual(
            normalize_citation_brackets(text),
            "Born in 1815[WEB: Ada Lovelace - Wikipedia (https://en.wikipedia.org/wiki/Ada_Lovelace)].")
        self.assertEqual(normalize_citation_brackets("See 【LOCAL: rag_overview.txt】"), "See [LOCAL: rag_overview.txt]")
        self.assertEqual(normalize_citation_brackets("no citations"), "no citations")


class TestProviderMessageConversion(unittest.TestCase):

    def test_openai_messages_keep_history_and_map_parallel_ids(self):
        from providers._openai_compat import to_openai_messages
        messages = [
            {"role": "user", "content": "Who is Ada?"},
            {"role": "model", "content": "Ada Lovelace was a mathematician."},
            {"role": "user", "content": "Search more"},
            {"role": "model", "raw_message": {"role": "assistant", "content": None, "tool_calls": [
                {"id": "c1", "type": "function", "function": {"name": "search_web", "arguments": "{}"}},
                {"id": "c2", "type": "function", "function": {"name": "search_local_knowledge", "arguments": "{}"}},
            ]}},
            {"role": "user", "function_responses": [
                {"name": "search_web", "response": {"result": "a"}},
                {"name": "search_local_knowledge", "response": {"result": "b"}},
            ]},
        ]
        out = to_openai_messages(messages)
        self.assertEqual(out[1], {"role": "assistant", "content": "Ada Lovelace was a mathematician."})
        tool_msgs = [m for m in out if m["role"] == "tool"]
        self.assertEqual([m["tool_call_id"] for m in tool_msgs], ["c1", "c2"])

    def test_gemini_keeps_plain_model_history(self):
        from providers.gemini import GeminiProvider
        provider = GeminiProvider()
        captured = {}

        class FakeModels:
            def generate_content(self, model, contents, config):
                captured["contents"] = contents
                resp = MagicMock()
                resp.function_calls = None
                resp.text = "ok"
                resp.candidates = []
                return resp

        with patch("providers.gemini.genai.Client") as client_cls:
            client_cls.return_value.models = FakeModels()
            provider.generate_agent_step([
                {"role": "user", "content": "Who is Ada?"},
                {"role": "model", "content": "Ada Lovelace was a mathematician."},
                {"role": "user", "content": "When was she born?"},
            ], [])

        roles = [c.role for c in captured["contents"]]
        self.assertEqual(roles, ["user", "model", "user"])


class TestGroundingGateLayout(unittest.TestCase):

    @patch("providers.get_provider")
    def test_table_split_across_chunks_is_not_broken_apart(self, mock_get_provider):
        """Chunks used to be re-joined with blank lines, splitting a long markdown
        table into two (the second without a header, so it no longer rendered)."""
        from quality import apply_grounding_gate, ResearchQualityReport
        rows = "\n".join(f"| Company {i} | supported value number {i} |" for i in range(120))
        answer = "| Company | Value |\n|---|---|\n" + rows
        report = ResearchQualityReport(assessments=[], overall_grounding_score=0.0,
                                       unsupported_claims=["completely unrelated zebra claim"], conflicts_detected=[])
        result = apply_grounding_gate(answer, report)
        self.assertEqual(result, answer)
        mock_get_provider.return_value.generate.assert_not_called()


class TestPlannerKeywordMatching(unittest.TestCase):

    def test_hyphens_and_slashes_are_not_calculations(self):
        self.assertFalse(create_research_plan("Explain state-of-the-art RAG pipelines").requires_calculation)
        self.assertFalse(create_research_plan("Summarise input/output handling").requires_calculation)
        self.assertFalse(create_research_plan("What is the address of the API?").requires_calculation)

    def test_real_arithmetic_is_still_detected(self):
        self.assertTrue(create_research_plan("What is 42 * 17?").requires_calculation)
        self.assertTrue(create_research_plan("Multiply 12 by 9").requires_calculation)

    def test_substrings_do_not_trigger_keywords(self):
        self.assertFalse(create_research_plan("What is the currency of Japan?").requires_web)
        self.assertTrue(is_simple_query("What is a canvas element?"))

    def test_greetings_use_the_fast_path(self):
        """'Hii !' previously ran the full research + grounding pipeline."""
        for greeting in ["Hii !", "hi", "Hello there!", "thanks", "Thank you.", "good morning", "ok"]:
            self.assertTrue(is_simple_query(greeting), greeting)
        self.assertFalse(is_simple_query("Hi, what are the latest AI agent frameworks?"))

    def test_time_sensitive_questions_skip_the_fast_path(self):
        self.assertFalse(is_simple_query("Who is the current CEO of OpenAI?"))
        self.assertFalse(is_simple_query("Who is the president of France?"))
        self.assertFalse(is_simple_query("What happened in AI in 2025?"))


class TestConflictDetection(unittest.TestCase):

    def test_unrelated_numbers_are_not_conflicts(self):
        from quality import detect_conflict
        self.assertFalse(detect_conflict(
            "Toyota plans solid-state batteries by 2027",
            "QuantumScape raised 100 million for solid-state batteries"))

    def test_same_topic_different_number_is_conflict(self):
        from quality import detect_conflict
        self.assertTrue(detect_conflict(
            "Toyota plans solid-state batteries by 2027",
            "Toyota plans to launch solid-state batteries in 2028"))

    # Negation rule: real false positives from the Phase A baseline eval
    # (evaluation/results/baseline on eval/baseline; the judge labelled each "not a real conflict").
    # A negation elsewhere in the chunk must not turn a supported claim into a conflict.

    FT_CHUNK_1 = ('ain-specific behavior.\n- Requires a curated, labeled dataset and significant compute (GPUs).\n'
                  '- Once trained, the model cannot easily "forget" or update specific facts.\n'
                  '- Does not provide source citations — the model answers from parametric memory.\n'
                  '- Re-training is required every time the underlying knowledge needs to change.')
    FT_CHUNK_2 = ('ability (e.g., code generation in a proprietary language, customer-service tone) rather than '
                  'access to a specific knowledge base.\n\nWhen to choose fine-tuning over RAG:\n'
                  '- The task is well-defined and unlikely to change frequently.\n- The dataset is static and curated.\n'
                  '- Inference latency is critical and real-time retrieval is not acceptable.')
    # Excerpt from Wikipedia, "Newton's laws of motion" (CC BY-SA 4.0), as chunked in the eval corpus.
    NEWTON_CHUNK = ('xerts a force on a second body, the second body is also exerting a force on the first body, of '
                    'equal magnitude in the opposite direction. Overly brief paraphrases of the third law, like '
                    '"action equals reaction" might have caused confusion among generations of students: the '
                    '"action" and "reaction" apply to different bodies. For example, consider a book at rest on a '
                    'table. The Earth\'s gravity pulls down upon the book. The "reaction" to that "action" is not '
                    'the support force from the table holding')

    def test_exact_quote_is_not_conflict_when_negation_is_in_another_sentence(self):
        # Baseline A03: the claim quotes the chunk word for word; "cannot" / "does not" are in other bullets.
        from quality import detect_conflict
        self.assertFalse(detect_conflict(
            "Requires a curated, labeled dataset and significant compute (GPUs)", self.FT_CHUNK_1))
        self.assertFalse(detect_conflict(
            "A curated, labeled dataset that is specific to the target task or domain", self.FT_CHUNK_1))

    def test_heading_fragment_is_not_conflict(self):
        # Baseline A05: a heading fragment vs a chunk whose last bullet says "is not acceptable".
        from quality import detect_conflict
        self.assertFalse(detect_conflict("**Choosing fine‑tuning vs", self.FT_CHUNK_2))

    def test_third_law_is_not_conflict_with_unrelated_negated_sentence(self):
        # Baseline B03: correct statement of Newton's third law vs "... is not the support force ...".
        from quality import detect_conflict
        self.assertFalse(detect_conflict(
            "Newton’s third law states that whenever two bodies interact, each exerts a force on the other "
            "that has the same magnitude but opposite direction", self.NEWTON_CHUNK))

    def test_negation_in_the_same_sentence_is_still_a_conflict(self):
        # The rule is tightened, not removed: same-sentence contradictions are still caught.
        from quality import detect_conflict
        self.assertTrue(detect_conflict(
            "Fine-tuning provides source citations for its answers", self.FT_CHUNK_1))
        self.assertTrue(detect_conflict(
            "Real-time retrieval is acceptable when inference latency is critical", self.FT_CHUNK_2))

    # Excerpts below: Wikipedia, "Newton's laws of motion" (CC BY-SA 4.0), as chunked in the eval corpus.
    REACTION_SENTENCE = ('The "reaction" to that "action" is not the support force from the table holding up the '
                         'book, but the gravitational pull of the book acting on the Earth.')
    EQUILIBRIUM_SENTENCE = ("If the net force is zero, then by Newton's second law, the body does not accelerate, "
                            "and it is said to be in mechanical equilibrium.")

    def test_markdown_inside_a_negation_is_not_a_conflict(self):
        # Baseline B12: a verbatim quote with "is **not**" was flagged against "is not".
        from quality import detect_conflict
        self.assertFalse(detect_conflict(
            "The ‘reaction’ to that ‘action’ is **not** the support force from the table holding the book, "
            "but the **gravitational pull of the book acting on the Earth**", self.REACTION_SENTENCE))

    def test_negative_paraphrase_is_not_a_conflict(self):
        # Baseline B05: "experiences no acceleration" agrees with "does not accelerate".
        from quality import detect_conflict
        self.assertFalse(detect_conflict(
            "Mechanical equilibrium is the condition in which the net force acting on a body is zero, so "
            "according to Newton’s second law the body experiences no acceleration", self.EQUILIBRIUM_SENTENCE))

    def test_positive_claim_against_negated_sentence_is_still_a_conflict(self):
        from quality import detect_conflict
        self.assertTrue(detect_conflict(
            "When the net force is zero the body still accelerates by Newton's second law", self.EQUILIBRIUM_SENTENCE))


class TestClaimExtraction(unittest.TestCase):
    """Lines that cannot carry a checkable claim are not graded (baseline eval: headings,
    table headers and formulas were a large share of the claims flagged as unsupported)."""

    def test_table_header_row_is_not_a_claim(self):
        from quality import extract_claims
        answer = ("| Aspect | Fine-tuning | Retrieval-Augmented Generation (RAG) |\n|---|---|---|\n"
                  "| Data requirements | Needs a curated, labeled dataset | Requires an indexable corpus |")
        claims = extract_claims(answer)
        self.assertNotIn("| Aspect | Fine-tuning | Retrieval-Augmented Generation (RAG) |", claims)
        self.assertIn("| Data requirements | Needs a curated, labeled dataset | Requires an indexable corpus |", claims)

    def test_bold_heading_and_fragment_are_not_claims(self):
        from quality import extract_claims
        answer = "**Data requirements**\n\n**Choosing fine‑tuning vs\n\nFine-tuning requires a curated, labeled dataset."
        self.assertEqual(extract_claims(answer), ["Fine-tuning requires a curated, labeled dataset"])

    def test_formula_only_line_is_not_a_claim_but_a_numeric_result_is(self):
        from quality import extract_claims
        answer = "\\[ \\mathbf{p}=m\\,\\mathbf{v} \\]\n\nThe maximum height reached is 19.6 m."
        self.assertEqual(extract_claims(answer), ["The maximum height reached is 19.6 m"])

    def test_short_table_rows_with_content_are_kept(self):
        from quality import extract_claims
        claims = extract_claims("| Company | Status |\n|---|---|\n| Toyota | 2027 |\n| BYD | Unknown |")
        self.assertEqual(claims, ["| Toyota | 2027 |", "| BYD | Unknown |"])

    def test_statements_about_the_sources_are_meta_statements(self):
        # Real sentences from the baseline drafts (A06, B18, B19, B20, A02).
        from quality import is_meta_statement
        for text in [
            "The local documents you’ve shared do not specify who invented Retrieval‑Augmented Generation (RAG)",
            "The documents you have in the local knowledge base mention a generic friction coefficient \\(k\\) when "
            "discussing car‑skid calculations, but they do **not** provide a specific numeric value",
            "Consequently, I cannot supply that coefficient from the supplied physics documents",
            "The material you shared discusses the gravitational acceleration at Earth’s surface ( g ≈ 9.8 m s⁻²) "
            "but does not contain any explicit statement, derivation, or numerical value for the escape velocity",
            "If you have another source (e.g., a textbook), please provide it or let me know to look it up",
            "but it contains no statement about citing sources",
            # Live A06 answer on 7 Dec 2026, missed by the first version of the detector:
            "Consequently, I cannot answer that part of your question from the available evidence",
            "I am unable to confirm the inventor based on the provided documents",
            "There is no information about the year in the retrieved excerpts",
            # Live A06 answer on 7 Dec 2026 after PR #9: file names (dots) inside the sentence.
            "The local documents you provided ( rag_overview.txt and fine_tuning_overview.txt ) explain "
            "what Retrieval‑Augmented Generation (RAG) is and its benefits, but they do **not** contain any "
            "information about who invented RAG or the year it was introduced",
            "Consequently, based on the available evidence, the inventor and the year of invention cannot be "
            "determined from these documents",
            # Live A06 answer on 7 Dec 2026 after PR #10: the source words come first.
            "Based on the local files you provided (`rag_overview.txt` and `fine_tuning_overview.txt`), there is no "
            "mention of who originally invented Retrieval‑Augmented Generation (RAG) or the year it was first introduced",
            "In the provided excerpts, the inventor is not mentioned",
        ]:
            self.assertTrue(is_meta_statement(text), text)

    def test_ordinary_claims_are_not_meta_statements(self):
        from quality import is_meta_statement
        for text in [
            "RAG does not require fine-tuning of the model weights",
            "The documents describe RAG as retrieving relevant passages before generation",
            "Fine-tuning cannot easily forget specific facts once trained",
            "The magnetic force does no work because it is perpendicular to the velocity",
            "A model cannot answer questions about events after its training data",
            "There is no information loss in lossless compression of the files",
            # A claim reported FROM the sources stays graded:
            "The documents explain that fine-tuning does not provide source citations",
            "According to rag_overview.txt, RAG does not require retraining the model",
            # Phase B runs (A04, A05): claims about fine-tuning, not about the documents.
            "| **Source citation** | The model **does not provide citations**; answers come from its internal memory |",
            "- **When source citations are not required** – Fine‑tuned models answer from parametric memory and, "
            "as the overview states, “does not provide source citations”",
            "The provided documents say that the retrieval step is not needed for fine-tuned models",
            "In this text, energy is not created or destroyed, only transformed",
        ]:
            self.assertFalse(is_meta_statement(text), text)

    def test_confidence_reports_best_overlap_even_when_unsupported(self):
        from quality import assess_claims
        from research import EvidenceItem
        ev = [EvidenceItem(content="Solid-state batteries store energy densely.", source="s", source_type="web")]
        a = assess_claims(["Solid-state batteries power every satellite launched since 1990 worldwide"], ev).assessments[0]
        self.assertFalse(a.supported)
        self.assertGreater(a.confidence, 0.0)


class TestEmbedderCaching(unittest.TestCase):

    def test_model_loaded_once(self):
        import numpy as np
        from rag import embedder
        from rag.loader import Document
        embedder._get_model.cache_clear()
        fake_model = MagicMock()
        fake_model.encode.side_effect = lambda texts, convert_to_numpy: np.zeros((len(texts), 384))
        with patch.object(embedder, "SentenceTransformer", return_value=fake_model) as ctor:
            embedder.embed_chunks([Document(content="a")])
            embedder.embed_chunks([Document(content="b")])
        self.assertEqual(ctor.call_count, 1)
        embedder._get_model.cache_clear()


if __name__ == "__main__":
    unittest.main()
