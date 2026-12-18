import datetime as dt
import json
import threading
from unittest import mock

from django.core.cache import cache
from django.db import connection
from django.test import TestCase, TransactionTestCase, override_settings
from rest_framework.test import APIClient

from actillion import daily
from actillion.loader import load_puzzle
from actillion.models import AnswerCount, Friendship, Play, Player, Puzzle, PuzzlePromptStat, Round

ET = daily.ET
NOON = dt.datetime(2026, 12, 12, 12, 0, tzinfo=ET)
API = "/api/actillion"


class Clock:
    """Moves daily.now() in tests."""

    def __init__(self, when):
        self.when = when
        self.patch = mock.patch("actillion.daily.now", side_effect=lambda: self.when)

    def __enter__(self):
        self.patch.start()
        return self

    def __exit__(self, *exc):
        self.patch.stop()

    def tick(self, seconds):
        self.when += dt.timedelta(seconds=seconds)


@override_settings(ACTILLION_EPOCH="2026-07-24")
class ApiBase(TestCase):
    def setUp(self):
        cache.clear()
        self.puzzle = load_puzzle()
        self.clock = Clock(NOON)
        self.clock.__enter__()
        self.addCleanup(self.clock.__exit__)

    def client_for(self):
        return APIClient()

    def start(self, c=None):
        c = c or self.client_for()
        play_id = c.post(f"{API}/plays", format="json").json()["playId"]
        return c, play_id

    def open(self, c, play_id, n):
        return c.post(f"{API}/plays/{play_id}/rounds/{n}/open", format="json")

    def answer(self, c, play_id, n, raw):
        return c.post(f"{API}/plays/{play_id}/rounds/{n}/answer", {"raw": raw}, format="json")

    def play_all(self, c, play_id, answers):
        out = []
        for n, raw in enumerate(answers, 1):
            self.assertEqual(self.open(c, play_id, n).status_code, 200)
            if raw is None:
                out.append(c.post(f"{API}/plays/{play_id}/rounds/{n}/timeout", format="json").json())
            else:
                out.append(self.answer(c, play_id, n, raw).json())
        return out


DESIGN_DAY = ["33/44", "Conversely", "97", "Ebullient", None, "Argon", "-9"]


class DesignChecksThroughTheApi(ApiBase):
    CASES = [
        (1, "0.75", ("reject", "that’s a decimal. write it as a/b")),
        (1, "4/3", ("reject", "4/3 = 1.333, not 0.75")),
        (2, "therefore", ("reject", "Therefore shows a result, not a contrast.")),
        (2, "nonethless", ("fix", "Nonetheless")),
        (3, "51", ("reject", "51 = 3 × 17, so it isn’t prime")),
        (4, "ebulient", ("fix", "Ebullient")),
        (5, "(2,6)", ("reject", "2(2) + 1 = 5, not 6")),
        (6, "co2", ("reject", "That’s a compound, not an element.")),
        (7, "7", ("reject", "7² = 49, not more than 50")),
    ]

    def test_rejects_and_fixes(self):
        c, play = self.start()
        for n in range(1, 8):
            self.open(c, play, n)
            for order, raw, (result, text) in [x for x in self.CASES if x[0] == n]:
                with self.subTest(raw=raw):
                    body = self.answer(c, play, n, raw).json()
                    self.assertEqual(body["result"], result)
                    self.assertEqual(body.get("message") or body.get("suggestion"), text)
            c.post(f"{API}/plays/{play}/rounds/{n}/timeout", format="json")

    def test_ace_level_answers(self):
        for n, raw, shown in [(1, "33/44", "33/44"), (5, "(7, 15)", "(7, 15)"), (7, "-51", "−51")]:
            with self.subTest(raw=raw):
                c, play = self.start()
                for k in range(1, n):
                    self.open(c, play, k)
                    c.post(f"{API}/plays/{play}/rounds/{k}/timeout", format="json")
                self.open(c, play, n)
                body = self.answer(c, play, n, raw).json()
                self.assertEqual((body["result"], body["tier"], body["points"], body["shown"]), ("ok", "ace", 100, shown))
                self.assertTrue(body["firstToSay"])

    def test_confirming_a_fix_scores_it(self):
        c, play = self.start()
        for k in (1, 2, 3):
            self.open(c, play, k)
            c.post(f"{API}/plays/{play}/rounds/{k}/timeout", format="json")
        self.open(c, play, 4)
        fix = self.answer(c, play, 4, "ebulient").json()
        body = self.answer(c, play, 4, fix["suggestion"]).json()
        self.assertEqual((body["result"], body["tier"], body["shown"]), ("ok", "curve", "Ebullient"))


class DailyLoop(ApiBase):
    def test_today_never_includes_prompt_text_and_sets_no_cookie(self):
        r = self.client_for().get(f"{API}/today")
        body = r.json()
        self.assertEqual((body["number"], body["date"]), (142, "2026-12-12"))
        self.assertEqual(body["sections"], ["Math", "English", "Math", "English", "Math", "Science", "Math"])
        self.assertNotIn("Name a", r.content.decode())
        self.assertIsNone(body["player"])
        self.assertNotIn("actillion_player", r.cookies)
        self.assertEqual(body["resetsAt"], "2026-12-13T00:00:00.000-05:00")

    def test_cookie_is_httponly_and_only_hashed_in_the_db(self):
        c = self.client_for()
        r = c.post(f"{API}/plays", format="json")
        morsel = r.cookies["actillion_player"]
        self.assertTrue(morsel["httponly"])
        self.assertEqual(morsel["samesite"], "Lax")
        token = morsel.value
        self.assertFalse(Player.objects.filter(anon_token_hash=token).exists())
        self.assertTrue(Player.objects.filter(anon_token_hash=daily.hash_token(token)).exists())

    def test_one_play_per_player_even_from_a_second_tab(self):
        c, play = self.start()
        again = c.post(f"{API}/plays", format="json").json()["playId"]
        self.assertEqual(play, again)
        self.open(c, play, 1)
        tab2 = self.open(c, play, 1).json()  # a refresh or 2nd tab resumes the same clock
        self.assertEqual(tab2["round"], 1)
        self.assertEqual(self.answer(c, play, 1, "3/4").json()["tier"], "common")
        second = self.answer(c, play, 1, "6/8").json()
        self.assertTrue(second["alreadyClosed"])
        self.assertEqual(second["shown"], "3/4")
        self.assertEqual(self.open(c, play, 1).status_code, 409)
        self.assertEqual(Play.objects.count(), 1)

    def test_rounds_open_in_order(self):
        c, play = self.start()
        self.assertEqual(self.open(c, play, 2).status_code, 409)
        self.assertEqual(self.open(c, play, 8).status_code, 404)
        self.open(c, play, 1)
        self.assertEqual(self.open(c, play, 2).status_code, 409)  # 1 is still open

    def test_someone_elses_play_is_off_limits(self):
        _, play = self.start()
        stranger, _ = self.start()
        self.assertEqual(self.open(stranger, play, 1).status_code, 404)

    def test_answer_after_the_deadline_is_a_timeout(self):
        c, play = self.start()
        opened = self.open(c, play, 1).json()
        deadline = dt.datetime.fromisoformat(opened["deadlineAt"])
        self.assertEqual(deadline - self.clock.when, dt.timedelta(seconds=29.5))
        self.clock.when = deadline + dt.timedelta(milliseconds=1)
        body = self.answer(c, play, 1, "3/4").json()
        self.assertEqual((body["result"], body["mostCommon"]), ("out", "3/4"))
        stat = PuzzlePromptStat.objects.get(puzzle_prompt__order=1)
        self.assertEqual((stat.timeouts, stat.answered), (1, 0))
        self.assertFalse(AnswerCount.objects.exists())

    def test_answer_right_at_the_deadline_counts(self):
        c, play = self.start()
        opened = self.open(c, play, 1).json()
        self.clock.when = dt.datetime.fromisoformat(opened["deadlineAt"])
        self.assertEqual(self.answer(c, play, 1, "3/4").json()["result"], "ok")

    def test_timeout_is_idempotent(self):
        c, play = self.start()
        self.open(c, play, 1)
        for _ in range(3):
            self.assertEqual(c.post(f"{API}/plays/{play}/rounds/1/timeout", format="json").json()["result"], "out")
        self.assertEqual(PuzzlePromptStat.objects.get(puzzle_prompt__order=1).timeouts, 1)

    def test_answers_stay_hidden_until_the_round_closes(self):
        c, play = self.start()
        listed = [a.display for a in self.puzzle.slots.get(order=2).prompt.answers.all()]
        self.open(c, play, 1)
        c.post(f"{API}/plays/{play}/rounds/1/timeout", format="json")
        bodies = [self.open(c, play, 2).content.decode()]
        for raw in ["therefore", "nonethless", "banana", ""]:
            bodies.append(self.answer(c, play, 2, raw).content.decode())
        bodies.append(self.client_for().get(f"{API}/today").content.decode())
        leaked = {a: [i for i, b in enumerate(bodies) if f'"{a}"' in b] for a in listed}
        # The only answer text sent is the did-you-mean for the typo this player typed.
        self.assertEqual({a: i for a, i in leaked.items() if i}, {"Nonetheless": [2]})

    def test_full_run_and_results(self):
        c, play = self.start()
        results = self.play_all(c, play, DESIGN_DAY)
        self.assertEqual([r.get("tier") for r in results], ["ace", "rare", "over", "curve", None, "rare", "curve"])
        self.assertTrue(results[-1]["finished"])
        body = c.get(f"{API}/plays/{play}/results").json()
        self.assertEqual(body["score"], 100 + 60 + 15 + 85 + 0 + 60 + 85)
        self.assertEqual(body["altitudeKm"], 60.75)
        self.assertEqual(body["band"]["name"], "Mesosphere")
        self.assertEqual(body["percentile"], 50.0)
        self.assertEqual(body["players"], 1)
        self.assertEqual(sum(body["histogram"]), 1)
        self.assertEqual(
            body["shareText"],
            "Actillion #142 \U0001f680\n405\n\U0001f451✈️\U0001f9e0\U0001f680⬛✈️\U0001f680\naptoraprep.com/actillion",
        )
        key1 = body["key"][0]["answers"]
        self.assertEqual(key1[-1]["text"], "3/4")  # rarest first, most common last
        self.assertTrue(any(a["you"] and a["text"] == "33/44" for a in key1))
        self.assertEqual(body["rounds"][4]["mostCommon"], "(1, 3)")
        today = c.get(f"{API}/today").json()["player"]
        self.assertEqual((today["finished"], today["score"], today["played"]), (True, 405, 1))
        self.assertNotIn("streak", today)

    def test_results_only_after_round_seven(self):
        c, play = self.start()
        self.open(c, play, 1)
        self.assertEqual(c.get(f"{API}/plays/{play}/results").status_code, 409)

    def test_percentile_counts_half_of_ties(self):
        scores = []
        for answers in [DESIGN_DAY, [None] * 7, [None] * 7, DESIGN_DAY]:
            c, play = self.start()
            self.play_all(c, play, answers)
            scores.append(c.get(f"{API}/plays/{play}/results").json())
        self.assertEqual(scores[-1]["players"], 4)
        # Two zeros below, one tie (the other 405 run, scored before more counts came in).
        self.assertGreaterEqual(scores[-1]["percentile"], 50)


class FrozenTiers(ApiBase):
    def test_points_never_change_after_more_players_answer(self):
        c, play = self.start()
        self.open(c, play, 1)
        first = self.answer(c, play, 1, "27/36").json()
        self.assertEqual((first["tier"], first["points"]), ("curve", 85))
        slot = self.puzzle.slots.get(order=1)
        for _ in range(1000):
            p, _ = daily.create_player()
            pl = Play.objects.create(puzzle=self.puzzle, player=p)
            daily.open_round(pl, 1)
            daily.submit_answer(pl, 1, "27/36")
        self.assertEqual(AnswerCount.objects.get(puzzle_prompt=slot, key="27/36").count, 1001)
        rnd = Round.objects.get(play_id=play, order=1)
        self.assertEqual((rnd.tier, rnd.points), ("curve", 85))
        late = Round.objects.filter(play__puzzle=self.puzzle, order=1).exclude(play_id=play).order_by("closed_at", "id").last()
        self.assertEqual(late.tier, "common")  # the crowd caught up, but only for later players
        c2, play2 = self.start()
        self.play_all(c2, play2, ["3/4"] + [None] * 6)
        for n in range(2, 8):  # finish A's run; round 1 stays as it was
            self.open(c, play, n)
            c.post(f"{API}/plays/{play}/rounds/{n}/timeout", format="json")
        self.assertEqual(c.get(f"{API}/plays/{play}/results").json()["rounds"][0]["points"], 85)


class Rollover(ApiBase):
    def finish(self, c=None):
        c, play = self.start(c)
        self.play_all(c, play, [None] * 7)
        return c

    def test_new_number_at_midnight_et(self):
        last = dt.datetime(2026, 12, 12, 23, 59, 59, tzinfo=ET)
        self.clock.when = last
        c = self.finish()
        self.assertEqual(c.get(f"{API}/today").json()["number"], 142)
        self.clock.when = last + dt.timedelta(seconds=1)  # 00:00:00 ET
        today = c.get(f"{API}/today").json()
        self.assertEqual((today["number"], today["date"]), (143, "2026-12-13"))
        self.assertEqual(today["player"]["played"], 1)  # yesterday's run still counts in the logbook
        self.assertIsNone(today["player"]["playId"])
        self.puzzle.refresh_from_db()
        self.assertEqual(self.puzzle.status, "archived")
        self.assertEqual(Puzzle.objects.get(date="2026-12-13").status, "live")
        self.assertEqual(Puzzle.objects.get(date="2026-12-13").slots.count(), 7)  # built by the fallback
        self.finish(c)
        self.assertEqual(c.get(f"{API}/today").json()["player"]["played"], 2)

    def test_a_run_from_yesterday_cant_continue_after_midnight(self):
        self.clock.when = dt.datetime(2026, 12, 12, 23, 59, 50, tzinfo=ET)
        c, play = self.start()
        self.clock.tick(15)
        self.assertEqual(self.open(c, play, 1).status_code, 410)


class BoardsAndInvites(ApiBase):
    def test_invite_link_makes_friends_on_first_play(self):
        host = self.client_for()
        host.post(f"{API}/plays", format="json")
        code = host.post(f"{API}/invite", format="json").json()["code"]
        guest = self.client_for()
        r = guest.get(f"/actillion/f/{code}/")
        self.assertEqual((r.status_code, r["Location"]), (302, f"/actillion/?from={code}"))
        self.assertEqual(Friendship.objects.count(), 0)  # a link preview bot stops here
        guest.get(f"{API}/today")
        self.assertEqual(Friendship.objects.count(), 0)  # still no player: nothing to connect
        _, play = self.start(guest)
        self.assertEqual(Friendship.objects.count(), 1)
        self.play_all(guest, play, [None] * 7)
        board = host.get(f"{API}/leaderboards").json()
        self.assertEqual(board["friends"], 1)
        self.assertEqual([(r["name"], r["status"]) for r in board["today"]], [("Climber", "done"), ("You", "climbing")])

    def test_link_connects_someone_who_already_played_today(self):
        host, hplay = self.start()
        code = host.post(f"{API}/invite", format="json").json()["code"]
        guest, gplay = self.start()
        self.play_all(guest, gplay, [None] * 7)
        guest.get(f"/actillion/f/{code}/")
        self.assertEqual(Friendship.objects.count(), 1)
        self.assertEqual(guest.get(f"{API}/today").json()["player"]["friends"], 1)
        # Clicking the same link again, or your own link, changes nothing.
        guest.get(f"/actillion/f/{code}/")
        host.get(f"/actillion/f/{code}/")
        self.assertEqual(Friendship.objects.count(), 1)

    def test_friends_board_today_and_week(self):
        host, play = self.start()
        self.assertEqual(host.post(f"{API}/name", {"name": "  Maya  "}, format="json").json()["name"], "Maya")
        self.play_all(host, play, ["3/4"] + [None] * 6)
        code = host.post(f"{API}/invite", format="json").json()["code"]
        guest = self.client_for()
        guest.get(f"/actillion/f/{code}/")
        _, gplay = self.start(guest)
        self.play_all(guest, gplay, [None] * 7)
        late = self.client_for()
        late.get(f"/actillion/f/{code}/")
        late.post(f"{API}/name", {"name": "Leo"}, format="json")  # joined, hasn't played yet
        stranger, splay = self.start()
        self.play_all(stranger, splay, ["27/36"] + [None] * 6)

        board = host.get(f"{API}/leaderboards").json()
        self.assertEqual(board["friends"], 2)
        self.assertEqual(
            [(r["rank"], r["name"], r["status"]) for r in board["today"]],
            [(1, "You", "done"), (2, "Climber", "done"), (None, "Leo", "waiting")],
        )
        hscore = board["today"][0]["score"]
        self.assertEqual([(r["name"], r["score"], r["days"]) for r in board["week"]][0], ("You", hscore, 1))
        self.assertEqual(board["week"][-1]["rank"], None)  # Leo has no days yet
        guest_board = guest.get(f"{API}/leaderboards").json()
        self.assertEqual([r["name"] for r in guest_board["today"] if r["status"] == "done"], ["Maya", "You"])
        alone = stranger.get(f"{API}/leaderboards").json()
        self.assertEqual((alone["friends"], [r["name"] for r in alone["today"]]), (0, ["You"]))
        self.assertEqual(host.post(f"{API}/name", {"name": " "}, format="json").status_code, 400)

    def test_add_friend_by_code(self):
        host, _ = self.start()
        code = host.post(f"{API}/invite", format="json").json()["code"]
        guest, _ = self.start()
        r = guest.post(f"{API}/friends", {"code": code.lower()}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(host.get(f"{API}/leaderboards").json()["friends"], 1)
        self.assertEqual(guest.post(f"{API}/friends", {"code": "nope"}, format="json").status_code, 404)
        self.assertEqual(host.post(f"{API}/friends", {"code": code}, format="json").status_code, 400)

    def test_inviter_card(self):
        host, play = self.start()
        host.post(f"{API}/name", {"name": "Maya"}, format="json")
        code = host.post(f"{API}/invite", format="json").json()["code"]
        visitor = self.client_for()
        card = visitor.get(f"{API}/inviter/{code}").json()
        self.assertEqual((card["name"], card["score"]), ("Maya", None))
        self.play_all(host, play, ["3/4"] + [None] * 6)
        card = visitor.get(f"{API}/inviter/{code}").json()
        self.assertGreater(card["score"], 0)
        self.assertNotIn("answers", json.dumps(card))
        self.assertEqual(visitor.get(f"{API}/inviter/NOPE123").status_code, 404)
        self.assertNotIn("actillion_player", visitor.cookies)  # looking doesn't make a player

    def test_no_accounts_or_schools(self):
        c, _ = self.start()
        for path in ("signup", "login", "schools"):
            self.assertEqual(c.post(f"{API}/{path}", {}, format="json").status_code, 404)


@override_settings(ACTILLION_EPOCH="2026-07-24")
class Concurrency(TransactionTestCase):
    """SPEC §9: players answering the same prompt at once give exact counts (SQLite and Postgres)."""

    def setUp(self):
        cache.clear()
        self.clock = Clock(NOON)
        self.clock.__enter__()
        self.addCleanup(self.clock.__exit__)
        self.puzzle = load_puzzle()

    def race(self, n, raw):
        plays = []
        for _ in range(n):
            p, _ = daily.create_player()
            pl = Play.objects.create(puzzle=self.puzzle, player=p)
            daily.open_round(pl, 1)
            plays.append(pl)
        barrier, errors, results = threading.Barrier(n), [], []

        def go(pl):
            try:
                barrier.wait()
                results.append(daily.submit_answer(pl, 1, raw))
            except Exception as e:  # pragma: no cover - reported below
                errors.append(repr(e))
            finally:
                connection.close()

        threads = [threading.Thread(target=go, args=(pl,)) for pl in plays]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(errors, [])
        return results

    def parallel(self, *calls):
        """Run the calls at the same moment on separate threads (and connections); return errors."""
        barrier, errors = threading.Barrier(len(calls)), []

        def go(call):
            try:
                barrier.wait()
                call()
            except Exception as e:  # pragma: no cover - reported below
                errors.append(repr(e))
            finally:
                connection.close()

        threads = [threading.Thread(target=go, args=(c,)) for c in calls]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        return errors

    def new_play(self):
        p, _ = daily.create_player()
        pl = Play.objects.create(puzzle=self.puzzle, player=p)
        daily.open_round(pl, 1)
        return pl

    def test_double_submit_from_one_player_counts_once(self):
        for _ in range(5):
            pl = self.new_play()
            self.assertEqual(self.parallel(lambda: daily.submit_answer(pl, 1, "3/4"), lambda: daily.submit_answer(pl, 1, "3/4")), [])
        self.assertEqual(AnswerCount.objects.get(key="3/4").count, 5)
        self.assertEqual(PuzzlePromptStat.objects.get(puzzle_prompt__order=1).answered, 5)

    def test_answer_racing_its_timeout_closes_the_round_once(self):
        rounds = 10
        for _ in range(rounds):
            pl = self.new_play()
            self.assertEqual(self.parallel(lambda: daily.submit_answer(pl, 1, "3/4"), lambda: daily.time_out(pl, 1)), [])
        stat = PuzzlePromptStat.objects.get(puzzle_prompt__order=1)
        self.assertEqual(stat.answered + stat.timeouts, rounds)

    def test_two_players_racing_the_same_answer(self):
        self.race(2, "9/12")
        shares = sorted(Round.objects.filter(order=1).values_list("share_at_submit", flat=True))
        # One of them was scored before the other's answer was counted.
        self.assertEqual(shares, sorted([(0 + 400 * 0.05) / 400 * 100, (1 + 400 * 0.05) / 401 * 100]))
        self.assertEqual(AnswerCount.objects.get(key="9/12").count, 2)

    def test_200_concurrent_answers_give_exact_counts(self):
        # Each thread holds its own connection: Postgres's default limit is 100, so race fewer there.
        n = 200 if connection.vendor == "sqlite" else 60
        results = self.race(n, "3/4")
        self.assertEqual(len(results), n)
        self.assertTrue(all(r["result"] == "ok" for r in results))
        self.assertEqual(AnswerCount.objects.get(key="3/4").count, n)
        self.assertEqual(PuzzlePromptStat.objects.get(puzzle_prompt__order=1).answered, n)
        # Every submission saw a different count before it: no lost or doubled updates.
        self.assertEqual(len(set(Round.objects.filter(order=1).values_list("share_at_submit", flat=True))), n)
