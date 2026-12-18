"""#62 review follow-ups: extended time in the form overview and DX pacing, and tools limited to the open section."""
from learning import act_dx
from learning.act_diagnostic_scoring import Diagnostic
from learning.models import Attempt
from learning.tests_t2 import ToolsBase


class ExtendedTimeShownTests(ToolsBase):
    def minutes(self):
        forms = self.client.get("/api/learning/act-tests/").json()["forms"]
        return {s["key"]: s["minutes"] for s in next(f for f in forms if f["code"] == "A01")["sections"]}

    def test_the_form_overview_shows_the_students_own_limit(self):
        standard = self.minutes()
        self.extended()
        self.assertEqual(self.minutes(), {k: int(m * 60 * 1.5) // 60 for k, m in standard.items()})
        self.extended(False)
        self.assertEqual(self.minutes(), standard)

    def test_dx_pacing_allows_the_extended_time(self):
        dx = Diagnostic.from_db()
        responses = []
        standard = {m["module"]: m["seconds_allowed"] for m in dx.score(responses)["pacing"]["modules"]}
        extended = {m["module"]: m["seconds_allowed"] for m in dx.score(responses, time_multiplier=1.5)["pacing"]["modules"]}
        self.assertTrue(standard)
        self.assertEqual(extended, {k: int(v * 1.5) for k, v in standard.items()})

    def test_a_finished_extended_dx_stores_the_extended_allowance(self):
        self.extended()
        attempt, _ = act_dx.start(type(self.user).objects.get(pk=self.user.pk))  # fresh: the pref was saved by the API
        self.assertTrue(attempt.extended_time)
        while attempt.status == Attempt.Status.IN_PROGRESS:
            attempt = act_dx.submit_module(attempt, include_science=False, expected=attempt.current_module or None)
        dx = Diagnostic.from_db()
        for m in attempt.results["pacing"]["modules"]:
            self.assertEqual(m["seconds_allowed"], int(dx.modules[m["module"]]["time_minutes"] * 60 * 1.5))


class ToolsPayloadScopeTests(ToolsBase):
    def test_eliminations_from_an_earlier_section_are_not_sent(self):
        pk = self.client.post("/api/learning/act-tests/start/", {"form": "A01"}, content_type="application/json").json()["id"]
        first = self.client.post(f"/api/learning/act-tests/{pk}/begin/").json()
        q = first["questions"][0]["id"]
        r = self.tools(pk, {"tool": "eliminated", "question": q, "choices": [1]})
        self.assertEqual(r.json()["tools"]["eliminated"], {str(q): [1]})
        self.client.post(f"/api/learning/act-tests/{pk}/submit-section/", {"section": first["section"]["slug"]},
                         content_type="application/json")
        second = self.client.post(f"/api/learning/act-tests/{pk}/begin/").json()
        self.assertNotEqual(second["section"]["slug"], first["section"]["slug"])
        self.assertEqual(second["tools"]["eliminated"], {})
        q2 = second["questions"][0]["id"]
        r = self.tools(pk, {"tool": "eliminated", "question": q2, "choices": [0]})
        self.assertEqual(r.json()["tools"]["eliminated"], {str(q2): [0]})  # the update's answer is scoped too
        self.assertIn(str(q), Attempt.objects.get(pk=pk).tools["eliminated"])  # still stored

    def test_dx_sends_only_the_open_modules_eliminations(self):
        attempt, _ = act_dx.start(self.user)
        act_dx.begin_module(attempt)
        attempt.refresh_from_db()
        q = act_dx._questions(act_dx._module(act_dx.active_dx(), attempt.current_module))[0]
        act_dx.save_tools(attempt, {"tool": "eliminated", "question": q.id, "choices": [2]})
        attempt = act_dx.submit_module(Attempt.objects.get(pk=attempt.pk), expected=attempt.current_module)
        act_dx.begin_module(attempt)
        attempt.refresh_from_db()
        self.assertEqual(act_dx.state_payload(attempt)["tools"]["eliminated"], {})


class ToolsSequenceTests(ToolsBase):
    """One tab's slow write the browser gave up on must not undo that tab's newer one; other tabs always write."""

    LAPTOP, PHONE = "laptop-tab-0001", "phone-tab-0002"

    def elim(self, pk, q, choices, tab=None, seq=None):
        body = {"tool": "eliminated", "question": q, "choices": choices}
        if tab is not None:
            body |= {"tab": tab, "seq": seq}
        return self.tools(pk, body)

    def test_an_older_write_from_the_same_tab_is_ignored(self):
        pk, state = self.sitting("math")
        q = state["questions"][0]["id"]
        self.assertEqual(self.elim(pk, q, [2], self.LAPTOP, 2).json()["tools"]["eliminated"], {str(q): [2]})
        late = self.elim(pk, q, [0, 1], self.LAPTOP, 1)
        self.assertEqual(late.status_code, 200, late.content)
        self.assertEqual(late.json()["tools"]["eliminated"], {str(q): [2]})  # the server keeps the newer write
        self.assertEqual(self.elim(pk, q, [3], self.LAPTOP, 2).json()["tools"]["eliminated"], {str(q): [2]})  # equal is old
        self.assertEqual(self.elim(pk, q, [3], self.LAPTOP, 3).json()["tools"]["eliminated"], {str(q): [3]})
        self.assertNotIn("seq", self.client.get(f"/api/learning/act-tests/{pk}/").json()["tools"])

    def test_two_tabs_with_skewed_clocks_never_lock_each_other_out(self):
        # The laptop's clock is hours fast and its counter is high; the phone's is low. Ordering never compares
        # them: each tab's write applies, last writer wins.
        pk, state = self.sitting("math")
        q = state["questions"][0]["id"]
        self.elim(pk, q, [1], self.LAPTOP, 9_000_000_000_000)
        for n, choices in enumerate(([2], [2, 3], [0]), start=1):
            r = self.elim(pk, q, choices, self.PHONE, n)
            self.assertEqual(r.json()["tools"]["eliminated"], {str(q): choices})
        self.assertEqual(self.elim(pk, q, [1], self.LAPTOP, 9_000_000_000_001).json()["tools"]["eliminated"], {str(q): [1]})
        # A reloaded tab is a new tab id whose counter starts over: it applies too.
        self.assertEqual(self.elim(pk, q, [3], "laptop-reloaded-3", 1).json()["tools"]["eliminated"], {str(q): [3]})

    def test_keys_are_ordered_separately_and_old_clients_always_write(self):
        pk, state = self.sitting("math")
        a, b = state["questions"][0]["id"], state["questions"][1]["id"]
        self.elim(pk, a, [1], self.LAPTOP, 500)
        r = self.elim(pk, b, [1], self.LAPTOP, 5)
        self.assertEqual(r.json()["tools"]["eliminated"], {str(a): [1], str(b): [1]})
        r = self.elim(pk, a, [0])  # no tab or seq
        self.assertEqual(r.json()["tools"]["eliminated"][str(a)], [0])

    def test_highlights_are_ordered_too_and_validated_first(self):
        pk, state = self.sitting("reading")
        ref = state["passages"][0]["ref"]
        hl = lambda ranges, seq: self.tools(pk, {"tool": "highlights", "passage": ref, "ranges": ranges,  # noqa: E731
                                                 "tab": self.LAPTOP, "seq": seq})
        hl([[0, 0, 5]], 9)
        self.assertEqual(hl([[0, 1, 3]], 8).json()["tools"]["highlights"], {ref: [[0, 0, 5]]})
        self.assertEqual(hl([[0, 5, 1]], 8).status_code, 400)  # an invalid range is refused even when stale

    def test_bad_tab_or_sequence_values_are_refused(self):
        pk, state = self.sitting("math")
        q = state["questions"][0]["id"]
        bad = [{"seq": 1}, {"tab": self.LAPTOP}, {"tab": "short", "seq": 1}, {"tab": "has space here", "seq": 1},
               {"tab": 12345678, "seq": 1}] + [{"tab": self.LAPTOP, "seq": v} for v in (-1, True, "5", 1.5, 2**53)]
        for extra in bad:
            body = {"tool": "eliminated", "question": q, "choices": [0], **extra}
            self.assertEqual(self.tools(pk, body).status_code, 400, extra)

    def test_a_late_write_is_ignored_even_after_another_tab_wrote(self):
        # Laptop saves #5, the phone writes, then the laptop's slow #4 lands: still the laptop's own older write.
        pk, state = self.sitting("math")
        q = state["questions"][0]["id"]
        self.elim(pk, q, [1], self.LAPTOP, 5)
        self.elim(pk, q, [2], self.PHONE, 1)
        self.assertEqual(self.elim(pk, q, [0], self.LAPTOP, 4).json()["tools"]["eliminated"], {str(q): [2]})
        self.assertEqual(self.elim(pk, q, [3], self.LAPTOP, 6).json()["tools"]["eliminated"], {str(q): [3]})
        self.assertEqual(self.elim(pk, q, [0], self.PHONE, 1).json()["tools"]["eliminated"], {str(q): [3]})

    def test_each_key_remembers_its_last_four_tabs(self):
        pk, state = self.sitting("math")
        q = state["questions"][0]["id"]
        tabs = [f"tab-number-{n}" for n in range(5)]
        for t in tabs:  # tab 0 is the least recent, so the fifth tab drops it
            self.elim(pk, q, [1], t, 10)
        attempt = Attempt.objects.get(pk=pk)
        self.assertEqual([t for t, _ in attempt.tools["seq"][f"e:{q}"]], tabs[1:])
        self.assertEqual(self.elim(pk, q, [2], tabs[1], 9).json()["tools"]["eliminated"], {str(q): [1]})  # remembered
        self.assertEqual(self.elim(pk, q, [3], tabs[0], 9).json()["tools"]["eliminated"], {str(q): [3]})  # forgotten

    def test_the_older_single_pair_record_still_orders(self):
        from learning import test_tools

        tools = {"seq": {"e:1": ["laptop-tab-0001", 5]}}  # how #136 stored it
        self.assertTrue(test_tools.stale(tools, "e:1", ("laptop-tab-0001", 5)))
        self.assertFalse(test_tools.stale(tools, "e:1", ("phone-tab-0002", 1)))
        self.assertEqual(tools["seq"]["e:1"], [["laptop-tab-0001", 5], ["phone-tab-0002", 1]])
        self.assertTrue(test_tools.stale(tools, "e:1", ("laptop-tab-0001", 4)))


class GraphSequenceTests(ToolsBase):
    """The calculator graph save is ordered the same way: one tab's late save can't undo its newer graph."""

    TAB = "graph-tab-0001"

    def graph(self, pk, q, graph, seq=None, tab=TAB):
        body = {"question": q, "graph": graph} | ({"tab": tab, "seq": seq} if seq is not None else {})
        return self.client.put(f"/api/learning/act-tests/{pk}/graph/", body, content_type="application/json")

    def saved(self, pk, q):
        return next(x for x in self.client.get(f"/api/learning/act-tests/{pk}/").json()["questions"] if x["id"] == q)["graph"]

    def test_a_late_graph_save_from_the_same_tab_is_ignored(self):
        pk, state = self.sitting("math")
        q, other = state["questions"][0]["id"], state["questions"][1]["id"]
        self.assertEqual(self.graph(pk, q, {"v": 2}, 2).status_code, 200)
        self.assertEqual(self.graph(pk, q, {"v": 1}, 1).status_code, 200)  # late: ignored, not an error
        self.assertEqual(self.saved(pk, q), {"v": 2})
        self.assertEqual(self.graph(pk, q, None, 2).status_code, 200)  # equal is old, even a clear
        self.assertEqual(self.saved(pk, q), {"v": 2})
        self.graph(pk, q, {"v": 3}, 1, tab="graph-tab-0002")  # another tab always writes
        self.assertEqual(self.saved(pk, q), {"v": 3})
        self.graph(pk, other, {"w": 1}, 1)  # each question is its own key
        self.assertEqual(self.saved(pk, other), {"w": 1})
        self.graph(pk, q, {"v": 0})  # an old client without tab or seq
        self.assertEqual(self.saved(pk, q), {"v": 0})
        self.assertNotIn("seq", self.client.get(f"/api/learning/act-tests/{pk}/").json()["tools"])

    def test_bad_graph_order_values_are_refused(self):
        pk, state = self.sitting("math")
        q = state["questions"][0]["id"]
        for extra in ({"seq": 1}, {"tab": self.TAB}, {"tab": "short", "seq": 1}, {"tab": self.TAB, "seq": -1}):
            r = self.client.put(f"/api/learning/act-tests/{pk}/graph/", {"question": q, "graph": {"v": 1}, **extra},
                                content_type="application/json")
            self.assertEqual(r.status_code, 400, extra)
        self.assertIsNone(self.saved(pk, q))
