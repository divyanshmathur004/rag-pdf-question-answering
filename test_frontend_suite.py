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
        """Verify all Discourse AI CSS tokens (Warm Graphite Dark & Warm Beige) and Google Fonts are present."""
        code = Path("streamlit_app.py").read_text(encoding="utf-8")
        expected_items = [
            # Google Fonts
            "fonts.googleapis.com/css2?family=Geist",
            "IBM+Plex+Mono",
            "Playfair+Display",
            # Warm Slate/Graphite Dark Mode Tokens (Reference image_036746)
            "--bg-app: #363432",
            "--bg-sidebar: #2E2C2A",
            "--bg-panel: #444240",
            "--bg-panel-hover: #4D4A47",
            "--bg-message-user: #3E3B38",
            "--bg-message-assistant: #444240",
            "--bg-composer: #444240",
            "--border: #565350",
            "--border-strong: #686460",
            "--border-sidebar: #4A4744",
            "--border-accent: #8A847E",
            "--border-dashed: #76726D",
            "--text-primary: #F4F1EC",
            "--text-secondary: #C4BEB6",
            "--text-muted: #9E978E",
            "--text-accent: #E7E2DA",
            "--accent: #E7E2DA",
            "--accent-strong: #262422",
            "--btn-primary-bg: #F4F1EC",
            "--btn-primary-text: #231F1B",
            "--success: #4ADE80",
            "--warning: #FBBF24",
            "--error: #F87171",
            # Warm Sand / Beige Light Mode Tokens
            "--bg-app: #E9DFCE",
            "--bg-sidebar: #DFD3BE",
            "--bg-panel: #F3ECE0",
            "--bg-panel-hover: #EAE0CE",
            "--bg-message-user: #E3D7C2",
            "--bg-message-assistant: #F3ECE0",
            "--bg-composer: #F3ECE0",
            "--border: #CFC2AC",
            "--border-strong: #BCAE96",
            "--border-sidebar: #CFC2AC",
            "--border-accent: #8C7D68",
            "--border-dashed: #A89982",
            "--text-primary: #231F1B",
            "--text-secondary: #4A423A",
            "--text-muted: #6E6459",
            "--accent: #231F1B",
            "--btn-primary-bg: #231F1B",
            "--btn-primary-text: #F6F0E4",
            # Typography & Selectors
            "font-family: 'Playfair Display'",
            "font-family: 'Geist'",
            "font-family: 'IBM Plex Mono'",
            "textarea::placeholder",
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
            "theme_mode",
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
        submit_btn = next(b for b in self.at.button if "Generate answer" in b.label)
        submit_btn.click().run()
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

    def test_14_theme_switcher_and_dark_mode(self):
        """Verify theme switcher radio exists, defaults to dark, and transitions to light beige mode."""
        self.assertEqual(self.at.session_state.theme_mode, "dark")
        theme_radio = self.at.radio(key="theme_mode_radio")
        self.assertIsNotNone(theme_radio)
        self.assertEqual(theme_radio.value, "Dark")

        # Switch to Light (Beige) Mode
        theme_radio.set_value("Light (Beige)").run()
        self.assertEqual(self.at.session_state.theme_mode, "beige")

        # Verify light theme CSS generation & high contrast ink tokens
        beige_css = streamlit_app.get_theme_css("beige")
        self.assertIn("--bg-app: #E9DFCE", beige_css)
        self.assertIn("--text-primary: #231F1B", beige_css)
        self.assertIn("--text-secondary: #4A423A", beige_css)
        self.assertIn("--text-muted: #6E6459", beige_css)
        self.assertIn("--btn-primary-bg: #231F1B", beige_css)
        self.assertIn("--btn-primary-text: #F6F0E4", beige_css)

        # Verify scoped selectors for chat message, expander, caption, slider
        self.assertIn('[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"]', beige_css)
        self.assertIn('color: var(--text-primary) !important;', beige_css)
        self.assertIn('[data-testid="stExpander"]', beige_css)
        self.assertIn('[data-testid="stCaptionContainer"]', beige_css)
        self.assertIn('div[data-testid="stSlider"]', beige_css)

        # Switch back to Dark Mode
        theme_radio.set_value("Dark").run()
        self.assertEqual(self.at.session_state.theme_mode, "dark")
        dark_css = streamlit_app.get_theme_css("dark")
        self.assertIn("--bg-app: #363432", dark_css)
        self.assertIn("--text-primary: #F4F1EC", dark_css)
        self.assertIn("--text-secondary: #C4BEB6", dark_css)
        self.assertIn("--text-muted: #9E978E", dark_css)
        self.assertIn("--btn-primary-bg: #F4F1EC", dark_css)
        self.assertIn("--btn-primary-text: #231F1B", dark_css)

    def test_15_sidebar_and_header_controls_visibility(self):
        """Verify native sidebar controls remain accessible, fallback toggle is removed, and deploy button is eliminated."""
        code = Path("streamlit_app.py").read_text(encoding="utf-8")
        # Native sidebar expand/collapse controls remain intact
        self.assertIn('button[aria-label="Expand sidebar"]', code)
        self.assertIn('[data-testid="stSidebarCollapseButton"]', code)
        self.assertIn('[data-testid="stHeader"]', code)
        self.assertIn('border: none !important;', code)
        self.assertIn('background: transparent !important;', code)

        # 1. Sidebar button near theme change button is eliminated
        self.assertNotIn('btn_toggle_sidebar', code, "btn_toggle_sidebar must be removed from code")
        self.assertNotIn('☰ Sidebar', code, "☰ Sidebar button near theme switcher must be deleted")
        self.assertFalse(any(b.key == "btn_toggle_sidebar" for b in self.at.button), "btn_toggle_sidebar should not be rendered")
        self.assertFalse(any("Sidebar" in (b.label or "") for b in self.at.button), "No Sidebar button should be rendered in main header")

        # 2. Deploy button in top right corner is eliminated
        self.assertIn('[data-testid="stAppDeployButton"]', code, "CSS rule targeting deploy button must be present")
        self.assertIn('display: none !important;', code)
        self.assertNotIn('[data-testid="stHeader"] button {', code, "Broad header button rule must be removed so deploy button is not forced visible")

        # 3. Header title and badge branding
        self.assertIn("Research Desk", code, "Header title must be Research Desk")
        self.assertIn("Grounded RAG", code, "Header badge must contain Grounded RAG")
        self.assertNotIn("Document Intelligence", code, "Document Intelligence must be replaced")
        self.assertNotIn("✦ Discourse AI", code, "✦ Discourse AI badge must be replaced")

    def test_16_sidebar_elements_rendered_in_session(self):
        """Verify sidebar contains brand, knowledge base list, upload form, and status."""
        self.assertGreater(len(self.at.sidebar.markdown), 0, "Sidebar should render markdown elements")
        sidebar_texts = [m.value for m in self.at.sidebar.markdown]
        all_sidebar = " ".join(sidebar_texts)
        self.assertIn("KNOWLEDGE BASE", all_sidebar)
        self.assertIn("UPLOAD DOCUMENTS", all_sidebar)
        self.assertIn("STATUS", all_sidebar)

    def test_17_custom_question_submission_no_widget_error(self):
        """Regression test for Bug #1: submitting custom question must not raise StreamlitWidgetAlreadyInstantiatedError."""
        self.at.text_area(key="last_question").input("what is natural language processing, how is it used in AI")
        submit_btn = next(b for b in self.at.button if "Generate answer" in b.label)
        submit_btn.click().run()

        # Check zero exceptions occurred during query submission
        self.assertEqual(len(self.at.exception), 0, f"Encountered unexpected exception: {self.at.exception}")
        self.assertGreaterEqual(len(self.at.session_state.chat_history), 1)
        self.assertEqual(self.at.session_state.chat_history[0]["content"], "what is natural language processing, how is it used in AI")

        # Verify clear on next run works without widget errors
        self.at.run()
        self.assertEqual(len(self.at.exception), 0)
        self.assertEqual(self.at.text_area(key="last_question").value, "")

    def test_18_suggested_question_click_and_submit_no_widget_error(self):
        """Regression test for Bug #1: clicking suggested question and submitting must not raise StreamlitWidgetAlreadyInstantiatedError."""
        self.at.button(key="btn_sq_1").click().run()
        self.assertEqual(self.at.text_area(key="last_question").value, "What are the key findings?")

        submit_btn = next(b for b in self.at.button if "Generate answer" in b.label)
        submit_btn.click().run()

        self.assertEqual(len(self.at.exception), 0, f"Encountered unexpected exception: {self.at.exception}")
        self.assertGreaterEqual(len(self.at.session_state.chat_history), 1)
        self.assertEqual(self.at.session_state.chat_history[0]["content"], "What are the key findings?")

        # Verify clear on next run works without widget errors
        self.at.run()
        self.assertEqual(len(self.at.exception), 0)
        self.assertEqual(self.at.text_area(key="last_question").value, "")


    def test_19_theme_toggle_preserves_state_and_scopes_selectors(self):
        """Verify switching themes in AppTest preserves chat_history, active_docs, and active settings."""
        # Populate session state with active conversation and document list
        self.at.session_state.chat_history.append({
            "role": "user",
            "content": "Theme preservation test question",
        })
        self.at.session_state.chat_history.append({
            "role": "assistant",
            "content": "Theme preservation answer content.",
            "sources": ["test pdf 1.pdf"],
            "num_contexts": 3,
            "top_k": 5,
        })
        self.at.session_state.active_docs = [
            {"name": "test_active.pdf", "meta": "150 KB · Indexed", "status": "indexed"}
        ]
        self.at.session_state.last_top_k = 7
        self.at.run()

        # Toggle to Beige
        theme_radio = self.at.radio(key="theme_mode_radio")
        theme_radio.set_value("Light (Beige)").run()

        self.assertEqual(self.at.session_state.theme_mode, "beige")
        self.assertEqual(len(self.at.session_state.chat_history), 2)
        self.assertEqual(len(self.at.session_state.active_docs), 1)
        self.assertEqual(self.at.session_state.chat_history[0]["content"], "Theme preservation test question")
        self.assertEqual(self.at.session_state.active_docs[0]["name"], "test_active.pdf")
        self.assertEqual(self.at.session_state.last_top_k, 7)

        # Toggle back to Dark
        theme_radio.set_value("Dark").run()
        self.assertEqual(self.at.session_state.theme_mode, "dark")
        self.assertEqual(len(self.at.session_state.chat_history), 2)
        self.assertEqual(len(self.at.session_state.active_docs), 1)


    def test_20_surgical_ui_elements_contrast_and_fixes(self):
        """Verify surgical CSS fixes for icon ligatures, brand mark, slider, radio pills, and sidebar collapse button."""
        code = Path("streamlit_app.py").read_text(encoding="utf-8")
        dark_css = streamlit_app.get_theme_css("dark")
        beige_css = streamlit_app.get_theme_css("beige")

        # 1. Material Symbols font import and icon ligature styling
        self.assertIn("Material+Symbols+Rounded", dark_css)
        self.assertIn('[data-testid="stIconMaterial"]', code)
        self.assertIn("font-family: 'Material Symbols Rounded'", code)

        # 2. Brand mark high-contrast tokens in both themes
        self.assertIn("--brand-mark-bg: #262422", dark_css)
        self.assertIn("--brand-mark-color: #F4F1EC", dark_css)
        self.assertIn("--brand-mark-bg: #F3ECE0", beige_css)
        self.assertIn("--brand-mark-color: #231F1B", beige_css)
        self.assertIn(".brand-mark", code)

        # 3. React-Aria slider track, thumb, and value contrast
        self.assertIn('div[data-testid="stSliderThumbValue"]', code)
        self.assertIn('div[class*="e13xtgje5"]', code)
        self.assertIn('div[class*="e13xtgje3"]', code)

        # 4. Theme switcher radio pill without native circle artifacts
        self.assertIn('div[class*="ex50key4"]', code)
        self.assertIn('div[data-testid="stRadio"] [data-testid="stRadioGroup"]', code)

        # 5. Sidebar collapse controls wrapper reset (no double-box)
        self.assertIn('[data-testid="stSidebarCollapseButton"]', code)
        self.assertIn('[data-testid="stSidebarCollapseButton"],', code)
        self.assertIn('box-shadow: none !important;', code)

    def test_21_alert_styling_light_and_dark_contrast(self):
        """Verify high-contrast alert styling for Light (Beige) and Dark modes across all 4 alert types."""
        code = Path("streamlit_app.py").read_text(encoding="utf-8")
        dark_css = streamlit_app.get_theme_css("dark")
        beige_css = streamlit_app.get_theme_css("beige")

        # 1. Light (Beige) mode exact color tokens
        self.assertIn("--alert-error-bg: #FDECEC", beige_css)
        self.assertIn("--alert-error-border: #DC2626", beige_css)
        self.assertIn("--alert-error-text: #7F1D1D", beige_css)

        self.assertIn("--alert-warning-bg: #FEF3C7", beige_css)
        self.assertIn("--alert-warning-border: #D97706", beige_css)
        self.assertIn("--alert-warning-text: #78350F", beige_css)

        self.assertIn("--alert-success-bg: #ECFDF5", beige_css)
        self.assertIn("--alert-success-border: #059669", beige_css)
        self.assertIn("--alert-success-text: #064E3B", beige_css)

        self.assertIn("--alert-info-bg: #F3ECE0", beige_css)
        self.assertIn("--alert-info-border: #8C7D68", beige_css)
        self.assertIn("--alert-info-text: #231F1B", beige_css)

        # 2. Dark mode exact color tokens
        self.assertIn("--alert-error-bg: #3B2323", dark_css)
        self.assertIn("--alert-error-border: #F87171", dark_css)
        self.assertIn("--alert-error-text: #FEE2E2", dark_css)

        self.assertIn("--alert-warning-bg: #3A2E1B", dark_css)
        self.assertIn("--alert-warning-border: #FBBF24", dark_css)
        self.assertIn("--alert-warning-text: #FEF3C7", dark_css)

        self.assertIn("--alert-success-bg: #1D3328", dark_css)
        self.assertIn("--alert-success-border: #4ADE80", dark_css)
        self.assertIn("--alert-success-text: #DCFCE7", dark_css)

        self.assertIn("--alert-info-bg: #444240", dark_css)
        self.assertIn("--alert-info-border: #8A847E", dark_css)
        self.assertIn("--alert-info-text: #F4F1EC", dark_css)

        # 3. CSS rules targeting stAlert, stAlertContainer, stAlertContentError, code, svg
        self.assertIn('[data-testid="stAlert"]', code)
        self.assertIn('[data-testid="stAlertContainer"]', code)
        self.assertIn('[data-testid="stAlertContentError"]', code)
        self.assertIn('[data-baseweb="notification"]', code)

    def test_22_failed_run_clears_composer_question(self):
        """Verify failed query sets clear_question_on_next_run, preserves error & user question, and clears textarea without widget error."""
        self.at.text_area(key="last_question").input("how does ai work")
        self.at.session_state.chat_history.append({
            "role": "user",
            "content": "how does ai work",
        })
        failed_payload = "Inngest run Failed: {'status': 'Failed', 'run_id': 'mock-failed-run-123'}"
        self.at.session_state.run_error = failed_payload
        self.at.session_state.clear_question_on_next_run = True
        self.at.run()

        # Check zero exceptions occurred during failed query handling
        self.assertEqual(len(self.at.exception), 0, f"Encountered unexpected exception: {self.at.exception}")
        # User message is recorded in chat history
        self.assertTrue(any(msg.get("content") == "how does ai work" for msg in self.at.session_state.chat_history))
        # Run error is preserved and displayed
        self.assertEqual(self.at.session_state.run_error, failed_payload)
        self.assertEqual(len(self.at.error), 1)
        self.assertIn("Failed", self.at.error[0].value)
        # Composer is cleared on run without StreamlitWidgetAlreadyInstantiatedError
        self.assertEqual(self.at.text_area(key="last_question").value, "")


if __name__ == "__main__":
    unittest.main()
