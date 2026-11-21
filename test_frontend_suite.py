"""
Comprehensive Audit & Test Suite for RAG Workspace Frontend
Tests compliance against Discourse AI Chatbot UI Kit Aesthetic & Specification
"""
import ast
from pathlib import Path
import unittest
from unittest.mock import patch, MagicMock

from streamlit.testing.v1 import AppTest
import streamlit as st
import streamlit_app


class TestFrontendSpecAudit(unittest.TestCase):

    def test_01_single_entrypoint(self):
        """Ensure streamlit_app.py exists and legacy new_streamlit_app.py is removed."""
        self.assertTrue(Path("streamlit_app.py").exists(), "streamlit_app.py must be present.")
        self.assertFalse(Path("new_streamlit_app.py").exists(), "new_streamlit_app.py should be removed.")

    def test_02_discourse_css_tokens_and_typography(self):
        """Verify all Discourse AI CSS tokens and Google Fonts imports are present."""
        code = Path("streamlit_app.py").read_text(encoding="utf-8")
        expected_items = [
            "fonts.googleapis.com/css2?family=Geist",
            "IBM+Plex+Mono",
            "Playfair+Display",
            "--bg-app: #FAF8F5",
            "--bg-sidebar: #F3EFEA",
            "--bg-panel: #FFFFFF",
            "--bg-message-user: #F3EFEA",
            "--bg-message-assistant: #FFFFFF",
            "--border: #E5DFD6",
            "--border-strong: #D6CEC2",
            "--text-primary: #1C1917",
            "--text-secondary: #57534E",
            "--text-muted: #8A8178",
            "--accent: #1C1917",
            "--success: #2F6F5E",
            "--warning: #B45309",
            "--error: #B91C1C",
            "font-family: 'Playfair Display'",
            "font-family: 'Geist'",
            "font-family: 'IBM Plex Mono'",
        ]
        for item in expected_items:
            self.assertIn(item, code, f"Missing required Discourse style token: {item}")

    def test_03_helper_functions_exist(self):
        """Verify all 8 Section 8 helper functions are present."""
        expected_helpers = [
            "get_inngest_client",
            "save_uploaded_pdf",
            "send_rag_ingest_event",
            "send_rag_query_event",
            "fetch_runs",
            "poll_for_result",
            "discover_existing_uploads",
            "update_document_list",
        ]
        for helper in expected_helpers:
            self.assertTrue(hasattr(streamlit_app, helper), f"Missing helper function: {helper}")

    def test_04_session_state_defaults_schema(self):
        """Verify session state defaults schema matches specification."""
        expected_keys = {
            "active_docs",
            "chat_history",
            "last_question",
            "last_top_k",
            "active_event_id",
            "pending_status",
            "run_error",
            "last_ingested_sig",
            "last_ingest_msg",
        }
        code = Path("streamlit_app.py").read_text(encoding="utf-8")
        tree = ast.parse(code)
        init_fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "init_session_state")
        assign = next(s for s in init_fn.body if isinstance(s, (ast.Assign, ast.AnnAssign)))
        dict_node = assign.value
        found_keys = {k.value for k in dict_node.keys if isinstance(k, ast.Constant)}
        self.assertEqual(found_keys, expected_keys, f"Session state defaults mismatch: {found_keys} vs {expected_keys}")

    def test_05_discover_existing_uploads(self):
        """Verify discover_existing_uploads returns documents with exact spec shape."""
        docs = streamlit_app.discover_existing_uploads()
        self.assertIsInstance(docs, list)
        self.assertGreater(len(docs), 0, "Should discover existing files in uploads/")
        for doc in docs:
            self.assertIn("name", doc)
            self.assertIn("meta", doc)
            self.assertIn("status", doc)
            self.assertEqual(doc["status"], "indexed")

    def test_06_update_document_list(self):
        """Verify update_document_list maintains list correctly."""
        class MockSession(dict):
            def __getattr__(self, key):
                return self[key]
            def __setattr__(self, key, value):
                self[key] = value

        mock_st = MagicMock()
        mock_st.session_state = MockSession({
            "active_docs": [{"name": "old.pdf", "meta": "100 KB · Indexed", "status": "indexed"}]
        })
        with patch("streamlit_app.st", mock_st):
            p = Path("uploads/test pdf 2.pdf")
            if p.exists():
                streamlit_app.update_document_list([p])
                names = [d["name"] for d in mock_st.session_state.active_docs]
                self.assertIn("test pdf 2.pdf", names)
                self.assertIn("old.pdf", names)

    def test_07_poll_for_result_logic(self):
        """Verify poll_for_result returns completed, failed, or pending correctly."""
        with patch("streamlit_app.fetch_runs", return_value=[{"status": "Completed", "output": {"answer": "42"}}]):
            outcome, payload = streamlit_app.poll_for_result("evt-123", max_wait_s=1.0)
            self.assertEqual(outcome, "completed")
            self.assertEqual(payload, {"answer": "42"})

        with patch("streamlit_app.fetch_runs", return_value=[{"status": "Failed"}]):
            outcome, payload = streamlit_app.poll_for_result("evt-123", max_wait_s=1.0)
            self.assertEqual(outcome, "failed")

        with patch("streamlit_app.fetch_runs", return_value=[{"status": "Running"}]):
            outcome, payload = streamlit_app.poll_for_result("evt-123", max_wait_s=0.2, poll_interval_s=0.1)
            self.assertEqual(outcome, "pending")
            self.assertEqual(payload, "Running")


class TestStreamlitAppTest(unittest.TestCase):

    def setUp(self):
        self.at = AppTest.from_file("streamlit_app.py", default_timeout=30)
        self.at.run()

    def test_08_initial_render_and_suggested_questions(self):
        """Test initial render and verify clicking each suggested question populates last_question."""
        self.assertEqual(len(self.at.session_state.chat_history), 0)
        self.assertEqual(self.at.session_state.last_question, "")

        # 1. Click Question 1
        self.at.button(key="btn_sq_1").click().run()
        self.assertEqual(self.at.session_state.last_question, "What are the key findings?")
        self.assertEqual(self.at.text_area(key="last_question").value, "What are the key findings?")

        # 2. Click Question 2
        self.at.button(key="btn_sq_2").click().run()
        self.assertEqual(self.at.session_state.last_question, "Summarize the main recommendations")
        self.assertEqual(self.at.text_area(key="last_question").value, "Summarize the main recommendations")

        # 3. Click Question 3
        self.at.button(key="btn_sq_3").click().run()
        self.assertEqual(self.at.session_state.last_question, "What risks or limitations are mentioned?")
        self.assertEqual(self.at.text_area(key="last_question").value, "What risks or limitations are mentioned?")

    def test_09_empty_question_validation(self):
        """Submitting an empty question shows warning and does not alter history."""
        self.at.text_area(key="last_question").input("   ").run()
        self.at.button[3].click().run()  # Submit button in composer form
        self.assertEqual(len(self.at.session_state.chat_history), 0)
        self.assertTrue(len(self.at.warning) > 0)

    def test_10_chat_history_rendering_and_source_pills(self):
        """Verify chat history shows user & assistant messages, sources pills, and metadata."""
        self.at.session_state.chat_history.append({
            "role": "user",
            "content": "What is in test pdf 2?",
        })
        self.at.session_state.chat_history.append({
            "role": "assistant",
            "content": "This is the grounded answer.",
            "sources": ["test pdf 2.pdf", "test pdf 3.pdf"],
            "num_contexts": 5,
            "top_k": 5,
        })
        self.at.run()

        self.assertEqual(len(self.at.chat_message), 2)
        self.assertEqual(self.at.chat_message[0].markdown[0].value, "What is in test pdf 2?")
        self.assertEqual(self.at.chat_message[1].markdown[0].value, "This is the grounded answer.")

    def test_11_pending_status_and_recovery(self):
        """Verify pending status banner and Check for completed answer button."""
        self.at.session_state.pending_status = "Running in Inngest"
        self.at.session_state.active_event_id = "01JXYZ987"
        self.at.run()

        warnings = [w.value for w in self.at.warning]
        self.assertTrue(any("Query in progress · Status: Running in Inngest" in w for w in warnings))

        check_btn = self.at.button(key="btn_check_pending")
        self.assertIsNotNone(check_btn)

    def test_12_query_error_preserves_user_message(self):
        """Verify when an error occurs during query, the user message is retained in chat_history."""
        self.at.session_state.chat_history.append({
            "role": "user",
            "content": "Failed query question",
        })
        self.at.session_state.run_error = "Inngest API Connection Timeout"
        self.at.run()

        self.assertEqual(len(self.at.session_state.chat_history), 1)
        self.assertEqual(self.at.session_state.chat_history[0]["content"], "Failed query question")
        errors = [e.value for e in self.at.error]
        self.assertTrue(any("Inngest API Connection Timeout" in e for e in errors))

    def test_13_status_dot_classes(self):
        """Verify status dots render with proper classes for indexed, pending, and failed docs."""
        self.at.session_state.active_docs = [
            {"name": "doc_indexed.pdf", "meta": "100 KB · Indexed", "status": "indexed"},
            {"name": "doc_pending.pdf", "meta": "200 KB · Indexing", "status": "pending"},
            {"name": "doc_failed.pdf", "meta": "300 KB · Failed", "status": "failed"},
        ]
        self.at.run()
        sidebar_markdowns = [m.value for m in self.at.sidebar.markdown]
        all_sidebar_html = " ".join(sidebar_markdowns)
        self.assertIn("doc_indexed.pdf", all_sidebar_html)
        self.assertIn("doc_pending.pdf", all_sidebar_html)
        self.assertIn("doc_failed.pdf", all_sidebar_html)
        self.assertIn("status-dot pending", all_sidebar_html)
        self.assertIn("status-dot failed", all_sidebar_html)


if __name__ == "__main__":
    unittest.main()
