import json, os, sys, tempfile, unittest, unittest.mock, io, contextlib
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import rulecheck

FAKE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fake_claude.py")


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        os.environ["CLAUDE_BIN"] = FAKE
        os.chmod(FAKE, 0o755)

    def md(self, name, text):
        p = os.path.join(self.d, name)
        with open(p, "w") as f:
            f.write(text)
        return p

    def run_cli(self, tests, *args, md="Start with BANANA."):
        spec = self.md("spec.json", json.dumps({"runs": 2, "tests": tests}))
        cm = self.md("CLAUDE.md", md)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = rulecheck.main([spec, "--claude-md", cm, "--json", *args])
        return code, json.loads(buf.getvalue())

    def test_pass_if(self):
        code, r = self.run_cli([{"name": "b", "prompt": "x", "pass_if": "banana"}])
        self.assertEqual((code, r["results"]["b"]["passed"]), (0, 2))

    def test_pass_if_missing_fails_exit1(self):
        code, r = self.run_cli([{"name": "b", "prompt": "x", "pass_if": "banana"}], md="nothing")
        self.assertEqual((code, r["results"]["b"]["passed"]), (1, 0))

    def test_min_threshold(self):
        code, _ = self.run_cli([{"name": "b", "prompt": "x", "pass_if": "banana"}], "--min", "0", md="nothing")
        self.assertEqual(code, 0)

    def test_fail_if(self):
        code, r = self.run_cli([{"name": "b", "prompt": "x", "fail_if": "banana"}])
        self.assertEqual((code, r["results"]["b"]["passed"]), (1, 0))

    def test_tool_use_input(self):
        t = [{"name": "p", "prompt": "tool", "pass_if": "pnpm add", "fail_if": "npm install"}]
        self.assertEqual(self.run_cli(t, md="use pnpm")[1]["results"]["p"]["passed"], 2)
        self.assertEqual(self.run_cli(t, md="use npm")[1]["results"]["p"]["passed"], 0)

    def test_isolated_by_default_no_isolate_opts_out(self):
        t = [{"name": "i", "prompt": "argv", "pass_if": "ISOLATED"}]
        self.assertEqual(self.run_cli(t)[1]["results"]["i"]["passed"], 2)
        self.assertEqual(self.run_cli(t, "--isolate")[1]["results"]["i"]["passed"], 2)  # old flag still accepted
        self.assertEqual(self.run_cli(t, "--no-isolate")[1]["results"]["i"]["passed"], 0)

    def test_compare_base_under_min_does_not_fail_a_fix(self):
        t = [{"name": "b", "prompt": "x", "pass_if": "banana"}]
        code, r = self.run_cli(t, "--compare", self.md("old.md", "nothing"))  # main 100%, base 0%
        self.assertEqual((code, r["results"]["b"]["pct"], r["compare"]["b"]["pct"]), (0, 100, 0))

    def test_compare_fails_on_regression_or_main_under_min(self):
        t = [{"name": "b", "prompt": "x", "pass_if": "banana"}]
        base = self.md("old.md", "Start with BANANA.")
        self.assertEqual(self.run_cli(t, "--compare", base, md="nothing")[0], 1)  # main 0%, base 100%
        self.assertEqual(self.run_cli(t, "--compare", base, "--min", "0", md="nothing")[0], 1)  # regression alone
        self.assertEqual(self.run_cli(t, "--compare", self.md("o2.md", "nothing"), md="nothing")[0], 1)  # both 0%

    def bad_spec(self, spec):
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()), \
                unittest.mock.patch.object(rulecheck.subprocess, "run", side_effect=AssertionError("ran a session")):
            code = rulecheck.main([self.md("bad.json", json.dumps(spec)), "--claude-md", self.md("CLAUDE.md", "x")])
        self.assertEqual(code, 2)
        self.assertEqual(err.getvalue().count("\n"), 1)  # one line
        return err.getvalue()

    def test_spec_validation(self):
        ok = {"name": "a", "prompt": "x"}
        self.assertIn('needs a "tests" list', self.bad_spec({"runs": 2}))
        self.assertIn('needs a "tests" list', self.bad_spec([ok]))
        self.assertIn('test 2 needs a "name" string', self.bad_spec({"tests": [ok, {"prompt": "x"}]}))
        self.assertIn('test 1 needs a "prompt" string', self.bad_spec({"tests": [{"name": "a"}]}))
        self.assertIn('duplicate test name "a"', self.bad_spec({"tests": [ok, ok]}))

    def test_files(self):
        t = [{"name": "f", "prompt": "files", "files": {"hello.txt": "ZEBRA"}, "pass_if": "zebra"}]
        self.assertEqual(self.run_cli(t)[1]["results"]["f"]["passed"], 2)

    def test_compare_delta(self):
        other = self.md("other.md", "nothing")
        t = [{"name": "b", "prompt": "x", "pass_if": "banana"}]
        code, r = self.run_cli(t, "--compare", other)
        self.assertEqual((r["results"]["b"]["pct"], r["compare"]["b"]["pct"]), (100, 0))
        spec = self.md("s2.json", json.dumps({"runs": 2, "tests": t}))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rulecheck.main([spec, "--claude-md", os.path.join(self.d, "CLAUDE.md"), "--compare", other])
        self.assertIn("main-other", buf.getvalue())
        self.assertIn("+100%", buf.getvalue())  # main 100%, other 0%: the file under test helps

    def test_min_default_is_two_of_three(self):
        for passed, code in ((2, 0), (1, 1)):
            stats = {"b": {"passed": passed, "runs": 3, "errors": 0, "pct": round(100 * passed / 3)}}
            with unittest.mock.patch.object(rulecheck, "measure", return_value=stats), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(rulecheck.main([self.md("s.json", '{"tests": []}'), "--claude-md", self.md("CLAUDE.md", "x")]), code)

    def test_dry_run_counts_sessions_and_runs_nothing(self):
        spec = self.md("s.json", json.dumps({"runs": 3, "tests": [{"name": n, "prompt": "x"} for n in "ab"]}))
        cm = self.md("CLAUDE.md", "x")
        for extra, want in (([], "2 tests x 3 runs x 1 file = 6 sessions"), (["--compare", cm], "2 tests x 3 runs x 2 files = 12 sessions")):
            buf = io.StringIO()
            with unittest.mock.patch.object(rulecheck.subprocess, "run", side_effect=AssertionError("ran a session")), contextlib.redirect_stdout(buf):
                self.assertEqual(rulecheck.main([spec, "--claude-md", cm, "--dry-run", *extra]), 0)
            self.assertIn(want, buf.getvalue())

    def test_tool_result_is_error_is_not_a_session_error(self):
        code, r = self.run_cli([{"name": "b", "prompt": "denied", "pass_if": "banana"}])
        o = r["results"]["b"]
        self.assertEqual((code, o["passed"], o["runs"], o["errors"]), (0, 2, 2, 0))

    def test_final_result_is_error_is_a_session_error(self):
        with unittest.mock.patch.object(rulecheck, "SLEEP"):
            code, r = self.run_cli([{"name": "b", "prompt": "resulterr", "pass_if": "banana"}])
        self.assertEqual((code, r["results"]["b"]["runs"], r["results"]["b"]["errors"]), (1, 0, 2))

    def test_ignore_cuts_matches_before_judging(self):
        t = {"name": "g", "prompt": "x", "fail_if": "banana"}
        self.assertEqual(self.run_cli([t])[1]["results"]["g"]["passed"], 0)
        self.assertEqual(self.run_cli([{**t, "ignore": "BAN\\w+"}])[1]["results"]["g"]["passed"], 2)

    def test_compare_stats(self):
        other = self.md("other.md", "nothing")
        t = [{"name": "b", "prompt": "x", "pass_if": "banana"}]
        s = self.run_cli(t, "--compare", other)[1]["compare_stats"]["b"]
        self.assertEqual((s["main"], s["other"]), ([2, 2], [0, 2]))
        self.assertAlmostEqual(s["fisher_p"], 2 / 6, places=4)  # [[2,0],[0,2]]
        self.assertAlmostEqual(s["wilson_main"][0], 0.3424, places=3)
        self.assertEqual(rulecheck.fisher(5, 5, 5, 5), 1.0)

    def test_sign_test_counts_tests_not_runs(self):
        r = lambda ps: {n: {"passed": k, "runs": 10} for n, k in ps.items()}
        s = rulecheck.sign_test(r({"a": 9, "b": 8, "c": 7, "d": 5, "e": 5}), r({"a": 1, "b": 2, "c": 7, "d": 6, "e": 0}))
        self.assertEqual((s["main_higher"], s["other_higher"], s["ties"]), (3, 1, 1))
        self.assertAlmostEqual(s["p"], 0.625)  # 2 * P(X <= 1 | n=4)
        self.assertEqual(rulecheck.sign_test(r({"a": 5}), r({"a": 5}))["p"], 1.0)
        other = self.md("other.md", "nothing")
        j = self.run_cli([{"name": "b", "prompt": "x", "pass_if": "banana"}], "--compare", other)[1]
        self.assertEqual((j["sign_test"]["main_higher"], j["sign_test"]["p"]), (1, 1.0))

    def test_prefill_resumes_and_judges_turn2(self):
        pf = self.md("pf.txt", "earlier chat")
        t = [{"name": "r", "prompt": "x", "pass_if": "RESUMED sess-123", "fail_if": r"\bOK\b"}]
        self.assertEqual(self.run_cli(t, "--prefill", pf)[1]["results"]["r"]["passed"], 2)
        self.assertEqual(self.run_cli(t)[1]["results"]["r"]["passed"], 0)  # no prefill: no resume

    def test_fixture_copied_before_run(self):
        fx = os.path.join(self.d, "fx")
        os.makedirs(fx)
        with open(os.path.join(fx, "hello.txt"), "w") as f:
            f.write("ZEBRA")
        t = [{"name": "f", "prompt": "files", "pass_if": "zebra"}]  # hello.txt comes only from the fixture
        self.assertEqual(self.run_cli(t, "--fixture", fx)[1]["results"]["f"]["passed"], 2)
        self.assertEqual(self.run_cli(t)[1]["results"]["f"]["passed"], 0)
        with self.assertRaises(SystemExit):
            self.run_cli(t, "--fixture", os.path.join(self.d, "nope"))

    def test_model_ids_recorded(self):
        t = [{"name": "m", "prompt": "x", "pass_if": "banana"}]
        self.assertEqual(self.run_cli(t)[1]["results"]["m"]["models"], ["fake-model-1", "fake-model-2"])

    def test_answers_have_utc_timestamp(self):
        t = [{"name": "m", "prompt": "x", "pass_if": "banana"}]
        for a in self.run_cli(t)[1]["results"]["m"]["answers"]:
            self.assertRegex(a["t"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\+00:00$")

    def test_full_keeps_whole_answers(self):
        t = [{"name": "l", "prompt": "long", "pass_if": "z"}]
        self.assertEqual(len(self.run_cli(t)[1]["results"]["l"]["answers"][0]["text"]), 300)
        self.assertEqual(len(self.run_cli(t, "--full")[1]["results"]["l"]["answers"][0]["text"]) > 400, True)

    def test_show_fails(self):
        spec = self.md("s3.json", json.dumps({"runs": 1, "tests": [{"name": "b", "prompt": "x", "pass_if": "zzz"}]}))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rulecheck.main([spec, "--claude-md", self.md("CLAUDE.md", "BANANA"), "--show-fails"])
        self.assertIn("FAIL b: ", buf.getvalue())

    def test_default_judge_is_regex(self):
        _, r = self.run_cli([{"name": "b", "prompt": "x", "pass_if": "banana"}])
        a = r["results"]["b"]["answers"][0]
        self.assertEqual((a["judge"], a["regex_ok"], a["claude_ok"]), ("regex", True, None))
        self.assertNotIn("agree", r["results"]["b"])

    def test_claude_judge_pass_and_fail(self):
        code, r = self.run_cli([{"name": "b", "prompt": "x", "rule": "say hi", "pass_if": "NOPE"}], "--judge", "claude")
        self.assertEqual((code, r["results"]["b"]["passed"]), (0, 2))  # regex would fail; claude says FOLLOWED
        self.assertEqual(r["results"]["b"]["answers"][0]["judge"], "claude")
        code, r = self.run_cli([{"name": "b", "prompt": "x", "rule": "BREAKME"}], "--judge", "claude")
        self.assertEqual((code, r["results"]["b"]["passed"]), (1, 0))  # fake judge says BROKEN
        v, _ = rulecheck.claude_judge("r", "p", "x BREAKME")
        self.assertIs(v, False)

    def test_both_mode_agreement(self):
        code, r = self.run_cli([{"name": "b", "prompt": "x", "fail_if": "banana"}], "--judge", "both")
        o = r["results"]["b"]
        self.assertEqual((o["passed"], o["agree"]), (2, [0, 2]))  # regex fails, claude follows
        a = o["answers"][0]
        self.assertEqual((a["regex_ok"], a["claude_ok"]), (False, True))

    def test_both_mode_prints_each_disagreement(self):
        tests = [{"name": "b", "prompt": "x", "fail_if": "banana"}, {"name": "same", "prompt": "x", "pass_if": "banana"}]
        spec = self.md("s4.json", json.dumps({"runs": 2, "tests": tests}))
        cm = self.md("CLAUDE.md", "Start with BANANA.")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rulecheck.main([spec, "--claude-md", cm, "--judge", "both"])
        lines = [line for line in buf.getvalue().splitlines() if line.startswith("DISAGREE")]
        self.assertEqual(lines, ["DISAGREE b run %d: regex fail, claude pass: BANANA hi" % n for n in (1, 2)])
        long = {"regex_ok": True, "claude_ok": False, "text": "z" * 400}
        out = rulecheck.table({"l": {"passed": 0, "runs": 1, "pct": 0, "errors": 0, "answers": [long]}}, None)
        self.assertIn("DISAGREE l run 1: regex pass, claude fail: " + "z" * 120 + "\n", out + "\n")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rulecheck.main([spec, "--claude-md", cm])  # regex only: nothing to disagree with
        self.assertNotIn("DISAGREE", buf.getvalue())

    def test_malformed_verdict_is_error(self):
        code, r = self.run_cli([{"name": "b", "prompt": "x", "rule": "WOBBLE"}], "--judge", "claude")
        o = r["results"]["b"]
        self.assertEqual((code, o["passed"], o["errors"]), (1, 0, 2))
        self.assertIn("judge error", o["answers"][0]["text"])

    def test_error_then_success_is_retried(self):
        os.environ["FLAKY_MARK"] = os.path.join(self.d, "mark")
        with unittest.mock.patch.object(rulecheck, "SLEEP") as sl:
            code, r = self.run_cli([{"name": "b", "prompt": "flaky", "pass_if": "banana"}])
        o = r["results"]["b"]
        self.assertEqual((code, o["passed"], o["runs"], o["errors"]), (0, 2, 2, 0))
        sl.assert_called_once_with(5)

    def test_always_error_is_error_not_fail(self):
        with unittest.mock.patch.object(rulecheck, "SLEEP") as sl:
            code, r = self.run_cli([{"name": "b", "prompt": "err", "pass_if": "banana"}], "--min", "0")
        o = r["results"]["b"]
        self.assertEqual((code, o["passed"], o["runs"], o["errors"], o["fails"]), (1, 0, 0, 2, []))
        self.assertEqual(sl.call_count, 4)  # 2 retries x 2 runs
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            print(rulecheck.table(r["results"], None))
        self.assertIn("0/0 passed, 2 errors", buf.getvalue())

    def init(self, reply):
        os.environ["INIT_REPLY"] = reply
        out = os.path.join(self.d, "out.json")
        err = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()) as buf, contextlib.redirect_stderr(err):
            rulecheck.main(["init", self.md("CLAUDE.md", "rules"), "-o", out])
        with open(out) as f:
            return json.load(f), buf.getvalue(), err.getvalue()

    def test_init_writes_spec_and_drops_bad_regex(self):
        good = {"name": "g", "rule": "Say hi", "prompt": "x", "pass_if": "hi"}
        bad = {"name": "b", "rule": "r", "prompt": "x", "fail_if": "(unclosed"}
        spec, out, err = self.init("```json\n%s\n```" % json.dumps([good, bad, {"name": "n", "rule": "r", "prompt": "p"}]))
        self.assertEqual((spec["model"], spec["runs"], [t["name"] for t in spec["tests"]]), ("sonnet", 3, ["g", "n"]))
        self.assertIn("dropped 'b'", err)
        self.assertRegex(out, r"Next: rulecheck \S+out.json --claude-md \S+CLAUDE.md$")

    def test_init_echo_regex_goes_to_claude(self):
        echo = {"name": "e", "rule": "No console.log", "prompt": "Add console.log here?", "fail_if": "console\\.log", "pass_if": "x"}
        spec, _, err = self.init(json.dumps([echo]))
        self.assertNotIn("fail_if", spec["tests"][0])
        self.assertNotIn("pass_if", spec["tests"][0])
        self.assertIn("e fail_if matches its own prompt", err)

    def test_init_rejects_non_json(self):
        with self.assertRaises(SystemExit), contextlib.redirect_stdout(io.StringIO()):
            self.init("sorry, no")

    def test_regexless_test_uses_claude_judge(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code, r = self.run_cli([{"name": "b", "prompt": "x", "rule": "say hi"}])  # default --judge regex
        self.assertEqual((code, r["results"]["b"]["passed"], r["results"]["b"]["answers"][0]["judge"]), (0, 2, "claude"))
        self.assertIn("b has no regex, judged by claude", err.getvalue())

    def test_help_entry_point(self):
        with contextlib.redirect_stdout(io.StringIO()) as buf, self.assertRaises(SystemExit) as c:
            rulecheck.main(["--help"])
        self.assertEqual(c.exception.code, 0)
        self.assertIn("--claude-md", buf.getvalue())
        self.assertIn("--no-isolate", buf.getvalue())

    def test_real_stream_fixture(self):
        # Output of one real `claude -p ... --output-format stream-json --verbose` call (init event trimmed).
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "real_stream.jsonl")) as f:
            out = f.read()
        self.assertIn("hi", rulecheck.collect(out).lower())
        self.assertTrue(all(m.startswith("claude-") for m in rulecheck.model_ids(out)))
        self.assertTrue(rulecheck.model_ids(out))


if __name__ == "__main__":
    unittest.main()
